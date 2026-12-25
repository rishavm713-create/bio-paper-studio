"""Gets the newest checking rules from GitHub, before each mock. Only the files listed in chat/latest.json change;
the NCERT chapters and my-lessons.md are never touched. Any problem keeps the version that is here."""
import hashlib, json, os, shutil, subprocess, sys, urllib.request

BASE = "https://raw.githubusercontent.com/rishavm713-create/bio-paper-studio/main/chat/"
ALLOWED = {"SKILL.md", "lessons.md", "place.py", "ncert-pages.json", "update.py", "find_video.py", "THIRD-PARTY.md",
           "render.py", "figures.py", "sme_tools.py", "sme-jobs.md", "question-craft.md"}
HERE = os.path.dirname(os.path.abspath(__file__))


def get(name):
    try:
        with urllib.request.urlopen(BASE + name, timeout=15) as r:
            return r.read(2_000_000)
    except OSError:
        return subprocess.run(["curl", "-fsS", "--proto", "=https", "--max-time", "15", BASE + name], capture_output=True, check=True).stdout


def version(folder):
    try:
        with open(os.path.join(folder, "chat-version.txt"), encoding="utf-8") as f:
            return int(f.read())
    except (OSError, ValueError):
        return 0


def same(folder, new):
    """True if every file here is the published one: a fix can arrive under the same version number."""
    for n, sha in new["files"].items():
        if n in ALLOWED:
            try:
                with open(os.path.join(folder, n), "rb") as f:
                    if hashlib.sha256(f.read()).hexdigest() != sha:
                        return False
            except OSError:
                return False
    return True


def update(folder=HERE):
    have = version(folder)
    try:
        new = json.loads(get("latest.json"))
        if int(new["version"]) < have or (int(new["version"]) == have and same(folder, new)):
            return f"LATEST version {have}"
        files = {n: get(n) for n in new["files"] if n in ALLOWED}
        if any(hashlib.sha256(d).hexdigest() != new["files"][n] for n, d in files.items()) or not files["SKILL.md"].startswith(b"---\nname: paper-studio"):
            return f"KEPT version {have}: the new files did not arrive complete"
        if not os.access(folder, os.W_OK):  # an uploaded skill can be read-only
            copy = os.path.expanduser("~/paper-studio-latest")
            if version(copy) >= int(new["version"]) and same(copy, new):
                return f"UPDATED to version {version(copy)}. Read {os.path.join(copy, 'SKILL.md')} again and follow it."
            shutil.copytree(folder, copy, dirs_exist_ok=True, copy_function=shutil.copyfile)
            for d, _, _ in os.walk(copy):
                os.chmod(d, 0o755)
            folder = copy
        for n, d in files.items():
            with open(os.path.join(folder, n + ".new"), "wb") as f:
                f.write(d)
        for n in files:
            os.replace(os.path.join(folder, n + ".new"), os.path.join(folder, n))
        with open(os.path.join(folder, "chat-version.txt"), "w", encoding="utf-8") as f:
            f.write(str(int(new["version"])))
        return f"UPDATED to version {new['version']}. Read {os.path.join(folder, 'SKILL.md')} again and follow it."
    except Exception as e:  # noqa: BLE001 - offline or blocked: carry on
        return f"KEPT version {have}: GitHub could not be reached ({type(e).__name__})"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # a Windows window cannot print every symbol
    print(update())
