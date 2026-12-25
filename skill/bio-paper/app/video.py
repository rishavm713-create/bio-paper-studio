"""Turns a video solution into text a checker can read: a timed transcript, and the fullest board picture before each change.

Uses ffmpeg and whisper-cli when they are installed (fast on a Mac), else the Python packages av and faster-whisper.
`python video.py setup` installs those packages and yt-dlp for this user. Everything runs on this computer.
"""
import glob, importlib.util, os, shutil, subprocess, sys, threading

KINDS = (".mp4", ".mkv", ".mov", ".webm", ".m4v", ".avi", ".mp3", ".m4a", ".wav")
STEP, W, H = 3, 64, 36
SETUP = "Checking videos needs a one-time setup on this computer. Ask Claude Code: set up video checking for Paper Studio."


class Problem(Exception):
    """Something the teacher can act on."""


def has(module):
    return importlib.util.find_spec(module) is not None


def whisper_model():
    """A model file for whisper-cli: BIO_WHISPER_MODEL, or a Hinglish or general one in the usual folders."""
    if os.environ.get("BIO_WHISPER_MODEL"):
        return os.environ["BIO_WHISPER_MODEL"]
    for name in ("*hinglish-swift*", "*hinglish*", "*large-v3-turbo*", "*large*", "*medium*", "*small*"):
        for d in ("~/.config/bio-paper/models", "~/reel-tools/models", "/opt/homebrew/share/whisper-cpp", "~/.cache/whisper-cpp"):
            hit = sorted(glob.glob(os.path.join(os.path.expanduser(d), f"ggml-{name}.bin")))
            if hit:
                return hit[0]
    return None


def fast():
    return bool(shutil.which("ffmpeg") and shutil.which("whisper-cli") and whisper_model())


def stamp(t):
    return f"{int(t) // 60:02d}:{int(t) % 60:02d}"


def download(link, out):
    cmd = [shutil.which("yt-dlp")] if shutil.which("yt-dlp") else [sys.executable, "-m", "yt_dlp"] if has("yt_dlp") else None
    if not cmd:
        raise Problem(SETUP)
    path = os.path.join(out, "video.mp4")
    r = subprocess.run(cmd + ["-q", "--no-playlist", "--max-filesize", "2G", "-f", "b[height<=720][ext=mp4]/b[height<=720]/b",
                              "-o", path, "--", link], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode or not os.path.isfile(path):
        raise Problem("The video link could not be opened. Download the video and use the file instead")
    return path


def sound(src):
    """The sound as 16 kHz mono numbers (read here, because faster-whisper's own reader breaks with newer versions of av)."""
    import av
    import numpy as np
    parts, to = [], av.AudioResampler(format="s16", layout="mono", rate=16000)
    with av.open(src) as c:
        for f in c.decode(audio=0):
            f.pts = None
            parts += [r.to_ndarray().reshape(-1) for r in to.resample(f)]
        parts += [r.to_ndarray().reshape(-1) for r in to.resample(None)]
    return np.concatenate(parts).astype(np.float32) / 32768.0


def speech(src, out):
    """transcript.txt with one timed line per sentence."""
    lines = []
    if fast():
        wav = os.path.join(out, "sound.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-ar", "16000", "-ac", "1", wav], check=True, capture_output=True)
        subprocess.run(["whisper-cli", "-m", whisper_model(), "-l", "en" if "hinglish" in whisper_model() else "auto", "-f", wav,
                        "-ocsv", "-of", os.path.join(out, "sound"), "-np", "-ml", "160", "-sow"], check=True, capture_output=True)
        import csv
        with open(os.path.join(out, "sound.csv"), encoding="utf-8", errors="replace", newline="") as f:
            lines = [(int(r["start"]) / 1000, r["text"]) for r in csv.DictReader(f)]
    elif has("faster_whisper"):
        from faster_whisper import WhisperModel
        parts, _ = WhisperModel(os.environ.get("BIO_WHISPER_SIZE", "small"), compute_type="int8").transcribe(sound(src), vad_filter=True)
        lines = [(p.start, p.text) for p in parts]
    else:
        raise Problem(SETUP)
    with open(os.path.join(out, "transcript.txt"), "w", encoding="utf-8") as f:
        f.write("".join(f"[{stamp(t)}] {x.strip()}\n" for t, x in lines if x.strip()))


def choose(small):
    """Indexes to keep from small grey pictures: the last one before the board changes, and one every 90 seconds."""
    def diff(a, b):
        return sum(abs(p - q) for p, q in zip(a, b)) / (W * H)
    keep, last = [], None
    for i, x in enumerate(small):
        end = i == len(small) - 1 or diff(x, small[i + 1]) > 6 or i - (keep[-1] if keep else 0) >= 90 // STEP
        if end and (last is None or diff(x, last) > 1.5):
            keep.append(i)
            last = x
    return keep if len(keep) <= 80 else [keep[int(k * len(keep) / 80)] for k in range(80)]


def pictures(src, out):
    folder = os.path.join(out, "frames")
    os.makedirs(folder, exist_ok=True)

    def name(t):
        return os.path.join(folder, stamp(t).replace(":", "m") + "s.jpg")
    if shutil.which("ffmpeg"):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", f"fps=1/{STEP}:round=down,scale={W}:{H},format=gray", "-f", "rawvideo", "-"],
                             capture_output=True).stdout
        n = W * H
        for i in choose([raw[k:k + n] for k in range(0, len(raw) - n + 1, n)]):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(i * STEP), "-i", src, "-frames:v", "1", "-vf", "scale='min(960,iw)':-2",
                            "-q:v", "4", name(i * STEP)], capture_output=True)
        return
    if not (has("av") and has("PIL")):
        raise Problem(SETUP)
    import av
    small, times = [], []
    with av.open(src) as c:
        if not c.streams.video:
            return
        for f in c.decode(video=0):
            if f.time is not None and f.time >= len(small) * STEP:
                small.append(f.to_image(width=W, height=H).convert("L").tobytes())
                times.append(f.time)
    want = [times[i] for i in choose(small)]
    with av.open(src) as c:
        for t in want:
            c.seek(int(t * av.time_base))
            for f in c.decode(video=0):
                if f.time is not None and f.time >= t - 0.05:
                    img = f.to_image()
                    img.thumbnail((960, 960))
                    img.save(name(t), quality=80)
                    break


def prepare(src, out):
    """Fill `out` with transcript.txt and frames/. `src` is a file on this computer or an https link."""
    os.makedirs(out, exist_ok=True)
    if src.lower().startswith("https://"):
        src = download(src, out)
    src = os.path.abspath(os.path.expanduser(src))
    if not os.path.isfile(src) or not src.lower().endswith(KINDS):
        raise Problem("The video was not found. Give a video file or an https link")
    if not fast() and not has("faster_whisper"):
        raise Problem(SETUP)
    errors = []

    def go(f):
        try:
            f(src, out)
        except Exception as e:  # noqa: BLE001 - reported below
            errors.append((f, e))
    ts = [threading.Thread(target=go, args=(f,)) for f in (speech, pictures)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    for f, e in errors:
        if isinstance(e, Problem):
            raise e
        if f is speech:
            raise Problem(f"The speech in the video could not be read ({type(e).__name__})")
    return out


def setup():
    r = subprocess.run([sys.executable, "-m", "pip", "install", "--user", "--upgrade", "faster-whisper", "av", "pillow", "yt-dlp"])
    print("Video checking is ready. The first video also downloads a speech model, about 500 MB." if r.returncode == 0
          else "The setup did not finish. See the message above.")
    return r.returncode


if __name__ == "__main__":
    if sys.argv[1:] == ["setup"]:
        sys.exit(setup())
    if len(sys.argv) == 3:
        print(prepare(sys.argv[1], sys.argv[2]))
    else:
        sys.exit("usage: video.py setup | video.py VIDEO_OR_LINK OUTPUT_FOLDER")
