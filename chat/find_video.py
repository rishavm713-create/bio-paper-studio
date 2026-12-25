"""One short and one long YouTube video per topic, only from real search results.
Usage: python3 find_video.py "Meselson Stahl experiment" "carbon dioxide transport blood" ..."""
import json, math, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

PKG = os.path.expanduser("~/.cache/paper-studio/packages")
TRUSTED = ("ncert", "khan academy", "khanacademy", "bozeman science", "amoeba sisters", "crashcourse", "professor dave", "ninja nerd", "biointeractive",
           "ted-ed", "cognito", "physics wallah", "competition wallah", "unacademy", "vedantu", "biology at ease", "yourekascience", "osmosis",
           "nature video", "mit opencourseware", "armando hasudungan", "byte size med", "aakash", "allen", "shomu")
SKIP = {"the", "and", "for", "class", "ncert", "biology", "with", "shorts"}


def tool():
    env = dict(os.environ, PYTHONPATH=PKG)
    cmd = [sys.executable, "-m", "yt_dlp"]
    if subprocess.run(cmd + ["--version"], capture_output=True, env=env).returncode:
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--target", PKG, "yt-dlp"], capture_output=True, timeout=90)
        except subprocess.TimeoutExpired:
            pass
    return cmd, env


def words(t):
    return {w[:6] for w in re.findall(r"[a-z0-9]{3,}", t.lower()) if w not in SKIP}


def search(cmd, env, query):
    try:
        r = subprocess.run(cmd + ["--flat-playlist", "-j", f"ytsearch12:{query}"], capture_output=True, text=True, encoding="utf-8", timeout=40, env=env)
        return [json.loads(x) for x in r.stdout.splitlines() if x.startswith("{")]
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return []


def best(found, topic, low, high):
    want, top = words(topic), None
    for v in found:
        length, title, by = v.get("duration") or 0, v.get("title") or "", v.get("channel") or ""
        same = len(want & words(title))
        if not low <= length <= high or same < min(2, len(want)):
            continue
        score = same * 2 + math.log10((v.get("view_count") or 0) + 1) + (4 if any(t in by.lower() for t in TRUSTED) else 0)
        if top is None or score > top[0]:
            top = (score, f"{title} | {by} | {int(length) // 60}:{int(length) % 60:02d} | https://www.youtube.com/watch?v={v['id']}")
    return top[1] if top else "none found"


def one(args):
    cmd, env, topic = args
    with ThreadPoolExecutor(2) as ex:
        a, b = ex.map(lambda q: search(cmd, env, q), (topic, topic + " shorts"))
    return f"TOPIC {topic}\nSHORT {best(a + b, topic, 15, 240)}\nLONG {best(a, topic, 241, 3600)}"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # a Windows window cannot print every symbol
    cmd, env = tool()
    with ThreadPoolExecutor(6) as ex:
        print("\n".join(ex.map(one, [(cmd, env, t) for t in sys.argv[1:9]])))
