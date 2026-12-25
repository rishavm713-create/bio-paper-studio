"""Updates the installed skill and app from the latest GitHub release.

Runs when the app opens, and at most once a day when the skill is used from Claude Code. Papers, the PIN, preferences,
NCERT chapters and past papers are never touched. Any problem leaves the installed version as it is.
Turn it off by setting BIO_NO_UPDATE=1.
"""
import hashlib, io, json, os, re, shutil, socket, subprocess, tempfile, time, urllib.request, zipfile

REPO = "rishavm713-create/bio-paper-studio"
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_ZIP = 50_000_000
NEEDED = ("SKILL.md", "VERSION", "render.py", "figures.py", "app/server.py", "app/cli.py", "app/update.py", "app/learn.py", "app/video.py", "app/place.py", "app/ncert-pages.json", "app/index.html",
          "sme_tools.py", "find_video.py", "lessons.md", "sme-jobs.md", "question-craft.md")
# files of older versions that must go when a newer one is installed
REMOVED = ("references/exams/neet-chemistry.json", "references/profiles/neet-chemistry.md", "references/subjects/chemistry/subject.json")


def version(skill=SKILL):
    try:
        with open(os.path.join(skill, "VERSION"), encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return ""


def number(v):
    return tuple(int(x) for x in re.findall(r"\d+", v)[:3])


def get(url, timeout, limit):
    req = urllib.request.Request(url, headers={"User-Agent": "bio-paper-studio-updater"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = r.read(limit + 1)
    except OSError as e:
        if "CERTIFICATE_VERIFY_FAILED" not in str(e):
            raise
        # Some Python installs have no certificates. curl checks the site against the system's own.
        data = subprocess.run(["curl", "-fsSL", "--proto", "=https", "--max-time", str(timeout * 2), "--max-filesize", str(limit), url],
                              capture_output=True, check=True).stdout
    if len(data) > limit:
        raise ValueError("too large")
    return data


def latest():
    """(version, download link, sha256 or None) of the newest release."""
    d = json.loads(get(f"https://api.github.com/repos/{REPO}/releases/latest", 4, 1_000_000))
    a = next(x for x in d["assets"] if x["name"] == "BioPaperStudio.zip")
    url = a["browser_download_url"]
    if not url.startswith(f"https://github.com/{REPO}/releases/download/"):
        raise ValueError("unexpected download address")
    digest = a.get("digest") or ""
    return d["tag_name"].lstrip("v"), url, digest[7:] if digest.startswith("sha256:") else None


def files_in(data, new):
    """{path inside the skill folder: bytes} from the release zip, checked before anything is written."""
    out = {}
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if sum(i.file_size for i in z.infolist()) > 4 * MAX_ZIP:
            raise ValueError("too large")
        for i in z.infolist():
            name = i.filename.split("/", 1)[-1]
            if i.is_dir():
                continue
            if name.startswith("skill/bio-paper/"):
                name = name[len("skill/bio-paper/"):]
            elif not name.startswith("references/") or re.match(r"references/(ncert|papers|raw)/|references/bundled", name):
                continue
            if "\\" in name or ":" in name or ".." in name.split("/") or name.startswith("/"):
                raise ValueError("bad path in the update")
            out[name] = z.read(i)
    if any(n not in out for n in NEEDED) or out["VERSION"].decode().strip() != new:
        raise ValueError("the update is incomplete")
    for n, b in out.items():
        if n.endswith(".py"):
            compile(b, n, "exec")
        elif n.endswith(".json"):
            json.loads(b)
    return out


def install(files, skill):
    """Replace the files; if one cannot be written, put every old one back."""
    old = {}
    try:
        for n, b in files.items():
            p = os.path.join(skill, *n.split("/"))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            old[p] = None
            if os.path.isfile(p):
                with open(p, "rb") as f:
                    old[p] = f.read()
            fd, tmp = tempfile.mkstemp(dir=os.path.dirname(p))
            with os.fdopen(fd, "wb") as f:
                f.write(b)
            if old[p] is not None:
                shutil.copymode(p, tmp)
            else:
                os.chmod(tmp, 0o644)
            os.replace(tmp, p)
        for n in REMOVED:
            p = os.path.join(skill, *n.split("/"))
            if n not in files and os.path.isfile(p):
                with open(p, "rb") as f:
                    old[p] = f.read()
                os.remove(p)
    except BaseException:
        for p, b in old.items():
            try:
                if b is None:
                    if os.path.isfile(p):
                        os.remove(p)
                else:
                    with open(p, "wb") as f:
                        f.write(b)
            except OSError:
                pass
        raise


def app_open(port=8765):
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0


def update(skill=SKILL, daily=False):
    """New version number if one was installed, else ''. Never raises."""
    try:
        have = version(skill)
        if os.environ.get("BIO_NO_UPDATE") == "1" or not have or not os.path.isdir(os.path.join(skill, "references", "exams")):
            return ""  # switched off, or a developer's copy of the repository
        stamp = os.path.join(skill, ".update-check")
        if daily and os.path.isfile(stamp) and time.time() - os.path.getmtime(stamp) < 86400:
            return ""
        if app_open():  # never change files under an app that is running
            return ""
        with open(stamp, "w") as f:
            f.write(have)
        new, url, sha = latest()
        mark = os.path.join(skill, ".release")  # which build of this version is installed: a fix can keep the same number
        built = open(mark, encoding="utf-8").read().strip() if os.path.isfile(mark) else ""
        if number(new) < number(have) or (number(new) == number(have) and (not sha or sha == built)):
            return ""
        print(f"Updating Bio Paper Studio {have} to {new} ...", flush=True)
        data = get(url, 30, MAX_ZIP)
        if sha and hashlib.sha256(data).hexdigest() != sha:
            raise ValueError("the download was damaged")
        install(files_in(data, new), skill)
        with open(mark, "w", encoding="utf-8") as f:
            f.write(sha or "")
        print(f"Updated to {new}.", flush=True)
        return new
    except Exception as e:  # noqa: BLE001 - offline or a bad download: keep working with what is installed
        print(f"No update this time ({type(e).__name__}). Using the installed version.", flush=True)
        return ""
