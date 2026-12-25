"""End-to-end check of the installed app with a fake local model: no Claude account, no cost.
Usage: python tests/e2e.py <installed skill folder>"""
import base64, importlib.util, io, json, os, re, sys, threading, time, urllib.error, urllib.request, zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
skill = os.path.abspath(sys.argv[1])
CALLS = []
os.environ["BIO_NO_DOWNLOAD"] = "1"


def reply_for(prompt):
    """(path, json text) the fake model should save, or None."""
    m = re.search(r"Save ONLY this JSON to (.+?\.json): \{", prompt)
    if m:
        n, kind = re.search(r"Write exactly (\d+) (\w+) questions", prompt).groups()
        ans = re.search(r"in order, must be: ([A-D, ]+)\.", prompt)
        ans = ans.group(1).split(", ") if ans else ["A"] * int(n)
        tag = os.path.basename(m.group(1))
        return m.group(1), json.dumps({"questions": [
            {"type": kind, "marks": 4, "q": f"Test {tag} number {i}: which organelle of *Homo sapiens* makes ATP → β-form?",
             "options": [f"Choice {tag} {i} {x}" for x in "wxyz"], "answer": a, "solution": f"Mitochondria, reason {i}."}
            for i, a in enumerate(ans)]}, ensure_ascii=False)
    m = re.search(r"Do not ask questions\. (.+?changed\.json) is a finished paper", prompt)
    if m:
        with open(m.group(1), encoding="utf-8") as f:
            p = json.load(f)
        p["sections"][0]["questions"][0]["solution"] = "Short."
        return m.group(1), json.dumps(dict(p, preference="Keep solutions to two lines"), ensure_ascii=False)
    m = re.search(r"questions\. (.+?claims\.json) lists errors.*?Save only a JSON list to (.+?\.json), one entry", prompt, re.S)
    if m:
        with open(m.group(1), encoding="utf-8") as f:
            c = json.load(f)
        return m.group(2), json.dumps([{"id": x["id"], "verdict": "false" if "false alarm" in x["claim"]["problem"] else "real",
                                        "right": "B", "why": "Judged", "fix": "Change the key to B", "severity": "critical", "plain": "The options are fine. A student can say B is right.", "topic": "aerobic respiration",
                                        "latex": "(B) Mitochondria", "source": "not in NCERT: Campbell, ch 10", "url": "https://example.org/cell"} for x in c])
    m = re.search(r"Save only a JSON object to (.+?\.json), question number", prompt)
    if m:
        return m.group(1), '{"1": "B"}'
    m = re.search(r"Save only a JSON list to (.+?\.json): \[", prompt)
    if m:
        return m.group(1), json.dumps([{"q": "1", "type": "key", "problem": "wrong key", "fix": "B", "source": "NCERT",
                                        "right": "B", "sure": True},
                                       {"q": "1", "type": "fact", "problem": "false alarm here", "fix": "none", "sure": True},
                                       {"q": "2", "type": "ok", "source": "NCERT XI Ch 10"}, {"q": "3", "type": "ok", "source": "not in NCERT: Griffiths", "url": "https://example.org/x y"},
                                       {"q": "1", "type": "spelling", "problem": "tiny spelling point", "fix": "x", "sure": True}])
    m = re.search(r"((?:[A-Za-z]:\\|/)[^\n\"]*?paper\.json)", prompt)
    if m:
        return m.group(1), json.dumps({"title": "T", "sections": [{"name": "S", "questions": [
            {"no": "1", "type": "MCQ", "marks": 4, "q": "Powerhouse of the cell?",
             "options": ["Nucleus", "Mitochondria", "Ribosome", "Golgi"], "answer": "A", "solution": ""},
            {"no": "2", "type": "MCQ", "marks": 4, "q": "Crossing over?", "options": ["Leptotene", "Zygotene", "Pachytene", "Diplotene"], "answer": "C", "solution": ""},
            {"no": "3", "type": "MCQ", "marks": 4, "q": "Which enzyme cuts at GAATTC?", "options": ["HindIII", "EcoRI", "BamHI", "SalI"], "answer": "B", "solution": ""}]}]})
    return None


class Fake(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if "count_tokens" in self.path:
            return self.out(json.dumps({"input_tokens": 1}).encode(), "application/json")
        texts, results = [], []
        for m in body["messages"]:
            for c in ([{"type": "text", "text": m["content"]}] if isinstance(m["content"], str) else m["content"]):
                if c.get("type") == "text" and m["role"] == "user":
                    texts.append(c["text"])
                if c.get("type") == "tool_result":
                    results.append(c)
        job = reply_for("\n".join(texts))
        CALLS.append({"path": job and job[0], "results": results, "text": "\n".join(texts),
                      "tools": [t.get("name") for t in body.get("tools") or []]})
        if job and not results and body.get("tools"):
            block = {"type": "tool_use", "id": "toolu_1", "name": "Write", "input": {}}
            delta = {"type": "input_json_delta", "partial_json": json.dumps({"file_path": job[0], "content": job[1]})}
            stop = "tool_use"
        else:
            block, delta, stop = {"type": "text", "text": ""}, {"type": "text_delta", "text": "DONE"}, "end_turn"
        ev = [("message_start", {"message": {"id": "msg_1", "type": "message", "role": "assistant", "model": body["model"],
                                             "content": [], "stop_reason": None, "stop_sequence": None,
                                             "usage": {"input_tokens": 1, "output_tokens": 1}}}),
              ("content_block_start", {"index": 0, "content_block": block}),
              ("content_block_delta", {"index": 0, "delta": delta}), ("content_block_stop", {"index": 0}),
              ("message_delta", {"delta": {"stop_reason": stop, "stop_sequence": None}, "usage": {"output_tokens": 1}}),
              ("message_stop", {})]
        self.out("".join(f"event: {k}\ndata: {json.dumps(dict(v, type=k))}\n\n" for k, v in ev).encode(), "text/event-stream")

    def out(self, b, ctype):
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)


fake = ThreadingHTTPServer(("127.0.0.1", 0), Fake)
threading.Thread(target=fake.serve_forever, daemon=True).start()
os.environ["ANTHROPIC_API_KEY"] = "fake-key-for-local-test"
spec = importlib.util.spec_from_file_location("server", os.path.join(skill, "app", "server.py"))
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)
real_env = app.clean_env
app.clean_env = lambda: dict(real_env(), ANTHROPIC_BASE_URL=f"http://127.0.0.1:{fake.server_port}")
os.makedirs(app.OUT, exist_ok=True)
os.makedirs(app.MY_STYLE, exist_ok=True)
srv = ThreadingHTTPServer(("127.0.0.1", 0), app.H)
app.PORT = srv.server_port
threading.Thread(target=srv.serve_forever, daemon=True).start()


def call(path, data=None):
    r = urllib.request.Request(f"http://127.0.0.1:{app.PORT}{path}", None if data is None else json.dumps(data).encode(),
                               {"Cookie": f"bps={app.TOKEN}"})
    try:
        with urllib.request.urlopen(r, timeout=120) as x:
            return x.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"FAIL {path}: {e.code} {e.read().decode()}")


def run(path, data):
    jid = json.loads(call(path, data))["id"]
    for _ in range(300):
        job = json.loads(call(f"/api/job/{jid}"))
        if job["status"] != "running":
            break
        time.sleep(1)
    print(path, job["status"], "|", job["stage"], "|", [(p["label"], p["status"]) for p in job["parts"]], "|", job["files"])
    if job["status"] != "done" or any(p["status"] != "done" for p in job["parts"]):
        print(json.dumps(job, indent=1)[:4000])
        print(json.dumps(CALLS[-3:], indent=1)[:4000])
        sys.exit("FAIL " + path)
    return job


print("claude:", app.CLAUDE, "| exams:", list(app.EXAMS))
exam = next(e for e in app.EXAMS if "IAT" in e)
job = run("/api/generate", {"exam": exam, "type": "Mock", "level": "Mixed", "count": 15, "format": "both", "student": True})
paths = [os.path.join(app.OUT, os.path.basename(f if isinstance(f, str) else f.get("name") or f.get("path"))) for f in job["files"]]
for p in paths:
    print("  ", os.path.basename(p), os.path.getsize(p))
pdfs = [p for p in paths if p.endswith(".pdf")]
assert len(pdfs) == 2 and any(p.endswith(".tex") for p in paths), paths
for p in pdfs:
    with open(p, "rb") as f:
        assert f.read(5) == b"%PDF-" and os.path.getsize(p) > 10000, p
assert sum(1 for c in CALLS if c["results"]) >= 3, "Claude Code wrote no files"

# a change makes a new file, leaves the old one alone, and is learned
first = app.paper_json(job["files"][0])
with open(first, encoding="utf-8") as f:
    before = f.read()
job = run("/api/revise", {"file": job["files"][0], "change": "make the solutions shorter"})
changed = app.paper_json(job["files"][0])
with open(first, encoding="utf-8") as f:
    assert f.read() == before and changed != first, "the original paper was altered"
assert len(job["files"]) == 3 and "Remembered for next time" in job["result"], job
assert any("Keep solutions to two lines" in x for x in app.read_prefs())
run("/api/generate", {"exam": exam, "type": "DPP", "level": "Hard", "count": 5, "chapters": ["Cell"], "notes": "more diagrams"})
w = [c["text"] for c in CALLS if "Save ONLY this JSON" in c["text"]][-1]
assert "Keep solutions to two lines" in w, "the learned rule did not reach the writers"
assert "Questions already asked" in w and "which organelle" in w, "earlier questions did not reach the writers"
learned = json.loads(call("/api/learned"))
assert learned["last_exam"] == exam and learned["exams"][exam]["type"] == "DPP" and learned["questions"] >= 15, learned
r = json.loads(call("/api/report", {}))["file"]
assert "Keep solutions to two lines" in call("/files/" + r).decode(), "learning report is incomplete"

b = io.BytesIO()
with zipfile.ZipFile(b, "w") as z:
    z.writestr("word/document.xml",
               '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>'
               '1. Powerhouse of the cell? (A) Nucleus (B) Mitochondria (C) Ribosome (D) Golgi. Ans: A'
               '</w:t></w:r></w:p></w:body></w:document>')
MARK = "major errors only, look hard at Q1"
run("/api/proofread", {"notes": MARK, "filename": "my paper.docx", "filedata": "data:x;base64," + base64.b64encode(b.getvalue()).decode()})
report = max((os.path.join(app.OUT, n) for n in os.listdir(app.OUT) if n.startswith("proofread-") and n.endswith(".md")),
             key=os.path.getmtime)
with open(report, encoding="utf-8") as f:
    text = f.read()
print(text[:900])
assert "| 1 | Critical |" in text and "1 Critical, 0 Serious, 0 Moderate" in text, "the wrong key was not reported"
assert "Not in NCERT. Campbell, ch 10 [Open page](https://example.org/cell)" in text, "the outside source is missing"
assert "**Q1.** The options are fine. A student can say B is right." in text, "no plain explanation"
assert "```latex\n% Q1\n(B) Mitochondria\n```" in text, "no LaTeX lines"
assert "example.org/x" not in text, "a broken web address got through"
assert MARK in text, "the instructions are not in the report"
assert "| B | A ✗ |" in text and "Change the key to B" in text, text
# with the NCERT text installed, a claim that quotes no line from it must not pass as proof
has_ncert = any(f.endswith(".md") for f in os.listdir(os.path.join(app.REFS, "ncert"))) if os.path.isdir(os.path.join(app.REFS, "ncert")) else False
assert ("check missing, look at these yourself:** Q2" if has_ncert else "Q2 (NCERT XI Ch 10)") in text and "outside NCERT:** Q3 (Griffiths)" in text, text
assert "found fine" in text and text.count("false alarm") == 0 and "tiny spelling" not in text, "false alarms or small points were reported"
seen = [c["text"] for c in CALLS if MARK in c["text"]]
assert seen and all("Save only a JSON list" in t for t in seen), "instructions must reach the proofreaders, and never the blind solver"

# paper, Word solutions and Excel key as separate files
x = io.BytesIO()
with zipfile.ZipFile(x, "w") as z:
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    z.writestr("xl/sharedStrings.xml", f"<sst {ns}><si><t>Question</t></si><si><t>Key</t></si><si><t>C</t></si></sst>")
    z.writestr("xl/worksheets/sheet1.xml", f'<worksheet {ns}><sheetData><row><c t="s"><v>0</v></c><c t="s"><v>1</v></c></row>'
               '<row><c><v>1</v></c><c t="s"><v>2</v></c></row><row><c><v>2</v></c><c t="inlineStr"><is><t>A</t></is></c></row></sheetData></worksheet>')
assert "Question | Key\n1 | C\n2 | A" in app.xlsx_text(x.getvalue())
for bad in (b"not a zip", b.getvalue()):
    try:
        app.xlsx_text(bad)
        sys.exit("FAIL a broken Excel file was accepted")
    except ValueError:
        pass
f64 = lambda raw: "data:x;base64," + base64.b64encode(raw).decode()
before = len(CALLS)
run("/api/proofread", {"filename": "paper.docx", "filedata": f64(b.getvalue()), "morefiles": [
    {"filename": "solutions.docx", "filedata": f64(b.getvalue())}, {"filename": "key.xlsx", "filedata": f64(x.getvalue())}]})
assert any("Match them by question number" in c["text"] and "key.xlsx.txt" in c["text"] and "solutions.docx.txt" in c["text"] for c in CALLS[before:]), "the other files did not reach the reader"
# searching the web is for checking a paper only, and nobody gets to run commands or open pages
for c in CALLS:
    checks = "lists errors that other" in c["text"] or "holds some questions copied" in c["text"]
    if c["tools"]:
        assert ("WebSearch" in c["tools"]) == checks, (c["tools"], c["text"][:200])
        assert not {"Bash", "WebFetch", "PowerShell"} & set(c["tools"]), c["tools"]
assert any("WebSearch" in c["tools"] for c in CALLS), "the checkers cannot search the web"
assert app.videos_for({}, [{"q": "1", "severity": "critical", "topic": "x"}]) == []

# a video solution is checked too (its speech and pictures are tested apart), and a video that cannot be read does not stop the report
def watched(src, out):
    os.makedirs(os.path.join(out, "frames"))
    with open(os.path.join(out, "transcript.txt"), "w") as f:
        f.write("[00:10] the answer is C")


prepare, app.video.prepare = app.video.prepare, watched
job = run("/api/proofread", {"text": "1. Q", "video": "lecture.mp4"})
assert "Video: " in job["result"] and any(p["label"] == "Video solution" for p in job["parts"]), job["result"]
app.video.prepare = prepare
j = json.loads(call("/api/proofread", {"text": "1. Q", "video": "missing.mp4"}))["id"]
while json.loads(call(f"/api/job/{j}"))["status"] == "running":
    time.sleep(1)
assert "The video was not checked" in json.loads(call(f"/api/job/{j}"))["result"]

# a quoted NCERT line is found with its page, and an invented one is not
import tempfile
with tempfile.TemporaryDirectory() as d:
    os.makedirs(os.path.join(d, "ncert"))
    with open(os.path.join(d, "ncert", "c11-ch08-cell.md"), "w", encoding="utf-8") as f:
        f.write("8.1 WHAT IS A CELL\nCells are units.\n\f\n8.2 MITOCHONDRIA\nThis organelle is the site of aerobic\nrespiration in the cell.\n")
    spot = app.place.find(d, "NCERT XI Ch 8", "is the site of aerobic respiration")
    assert spot and spot["url"].endswith("kebo108.pdf#page=2") and "section 8.2" in spot["where"], spot
    assert app.place.find(d, "NCERT XI Ch 8", "chlorophyll boils at midnight on Tuesdays") is None

# the background skill's command line: same engine, then a detached start and wait
sys.modules["server"] = app
spec = importlib.util.spec_from_file_location("cli", os.path.join(skill, "app", "cli.py"))
cli = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cli)
started = []
cli.start = lambda kind, d: started.append((kind, d))
paper = os.path.join(app.OUT, "cli paper.docx")
with open(paper, "wb") as f:
    f.write(b.getvalue())
for argv in (["generate", "--exam", exam], ["proofread", "--file", paper]):
    sys.argv = ["cli.py"] + argv
    cli.main()
    os.makedirs(cli.RUNS, exist_ok=True)
    kind, d = started[-1]
    job = cli.run("test" + kind, kind, d)
    cli.show("test" + kind)
    assert job["status"] == "done" and all(p["status"] == "done" for p in job["parts"]), job
env = {k: v for k, v in os.environ.items() if not k.startswith("ANTHROPIC_")}
env["BIO_NO_UPDATE"] = "1"
env["PATH"] = ""  # no Claude to be found: the detached job must still start, fail cleanly and report
env["USERPROFILE"] = env["HOME"] = os.path.join(app.OUT, "nohome")
os.makedirs(env["HOME"], exist_ok=True)
import subprocess
c = [sys.executable, os.path.join(skill, "app", "cli.py")]
out = subprocess.run(c + ["generate", "--exam", exam], env=env, capture_output=True, text=True, timeout=60)
print(out.stdout, out.stderr)
t0 = time.time()
out = subprocess.run(c + ["wait", out.stdout.split()[1]], env=env, capture_output=True, text=True, timeout=200)
print(out.stdout, out.stderr)
assert out.stdout.startswith("STATUS error") and time.time() - t0 < 110, "detached job did not report"

if os.name == "nt":  # the sign-in window opens (with a stand-in for Claude, which closes it at once)
    real, app.CLAUDE = app.CLAUDE, sys.executable
    assert json.loads(call("/api/signin", {}))["ok"]
    app.CLAUDE = real

# automatic update, from a made-up release
import hashlib, shutil, tempfile
up = app.updater
copy = os.path.join(tempfile.mkdtemp(), "paper studio")
shutil.copytree(skill, copy)
keep = os.path.join(copy, "references", "ncert", "mine.md")
os.makedirs(os.path.dirname(keep), exist_ok=True)
with open(keep, "w") as f:
    f.write("my chapter")
now = up.version(skill)


def release(ver, broken=False):
    m = io.BytesIO()
    with zipfile.ZipFile(m, "w") as z:
        for root, _, names in os.walk(skill):
            for n in names:
                rel = os.path.relpath(os.path.join(root, n), skill).replace(os.sep, "/")
                if "__pycache__" in rel or rel.startswith((".", "references/raw")):
                    continue
                with open(os.path.join(root, n), "rb") as f:
                    d = f.read()
                d = ver.encode() if rel == "VERSION" else d + b"\n# new" if rel == "render.py" else d
                if broken and rel == "app/server.py":
                    d = b"def ("
                z.writestr("BioPaperStudio/" + ("" if rel.startswith("references/") else "skill/bio-paper/") + rel, d)
        z.writestr("BioPaperStudio/references/ncert/mine.md", "overwritten")
    return m.getvalue()


def offer(ver, data, sha=None):
    up.app_open = lambda: False
    up.latest = lambda: (ver, "x", sha or hashlib.sha256(data).hexdigest())
    up.get = lambda *a: data
    return up.update(copy)


def read(*p):
    with open(os.path.join(copy, *p), "rb") as f:
        return f.read()


assert offer("99.0", release("99.0"), "0" * 64) == "" and up.version(copy) == now, "damaged download was installed"
assert offer("99.0", release("99.0", broken=True)) == "" and up.version(copy) == now, "broken update was installed"
assert offer("0.1", release("0.1")) == "" and up.version(copy) == now, "went back to an older version"
assert offer("99.0", release("99.0")) == "99.0" and up.version(copy) == "99.0" and read("render.py").endswith(b"# new")
assert read("references", "ncert", "mine.md") == b"my chapter", "the user's chapter was replaced"
again = release("99.0")
assert offer("99.0", again) in ("", "99.0") and offer("99.0", again) == "", "the same build was installed twice"
z2 = io.BytesIO(again)
with zipfile.ZipFile(z2, "a") as z:
    z.comment = b"a later fix of the same version"
assert offer("99.0", z2.getvalue()) == "99.0" and offer("99.0", z2.getvalue()) == "", "a fix with the same number did not arrive"
print("update test ok")
print("ALL PASSED")
