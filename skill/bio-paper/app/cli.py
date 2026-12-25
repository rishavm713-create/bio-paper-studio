#!/usr/bin/env python3
"""Runs the Bio Paper Studio engine (parallel writers, blind solver, reviewer) without opening the app.

    cli.py generate --exam IAT --type Mock --level Mixed [--count 15] [--chapters "A; B"] [--format pdf|tex|both]
                    [--student] [--notes "..."] [--source chapter.pdf]
    cli.py proofread --file paper.pdf [--notes "..."] [--full] [--video FILE_OR_LINK]
                         reports major errors only; --full adds spelling, format and repeats
    cli.py ncert --source "NCERT XI Ch 14" --line "WORDS FROM NCERT"   the page, section and link
    cli.py video-setup   installs what video checking needs, once
    cli.py revise --file PAPER.pdf --change "..."   changes a finished paper into a new file and learns the taste behind it
    cli.py prefer "..."  remembers one general rule for every later paper
    cli.py learned       saves and prints the report of what the app has learned from earlier papers
    cli.py wait JOB      waits up to 9 minutes, then prints the state; run it again while it says "running"

The first two start a job in the background and print its id.
"""
import argparse, json, os, subprocess, sys, threading, time, uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import server as app

RUNS = os.path.join(app.OUT, ".jobs")


def state_file(jid):
    return os.path.join(RUNS, os.path.basename(jid) + ".json")


def save(jid, data):
    tmp = state_file(jid) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    for _ in range(20):  # Windows refuses the swap while `wait` is reading the file
        try:
            return os.replace(tmp, state_file(jid))
        except PermissionError:
            time.sleep(0.1)


def load(jid):
    for _ in range(20):
        try:
            with open(state_file(jid), encoding="utf-8") as f:
                return json.load(f)
        except PermissionError:
            time.sleep(0.1)
    raise OSError("job file is busy")


def run(jid, kind, d):
    """Do the job in this process, saving its state every 2 seconds."""
    job = app.JOBS[jid] = {"id": jid, "kind": kind, "status": "running", "stage": "Starting", "log": [], "parts": [],
                           "result": "", "files": [], "start": time.time(), "pid": os.getpid()}

    def work():
        try:
            if not app.has_restricted():
                job.update(status="error", result=app.UPDATE_MSG)
            elif not app.signed_in():
                job.update(status="error", result="NOT SIGNED IN: the claude command is not signed in on this computer.")
            else:
                {"generate": app.generate, "proofread": app.proofread, "revise": app.revise}[kind](jid, d)
        except Exception as e:  # noqa: BLE001 - the caller only sees this file
            job.update(status="error", stage="Failed", result=f"{type(e).__name__}: {e}")
        if job["status"] == "running":
            job["status"] = "error"

    t = threading.Thread(target=work)
    t.start()
    while t.is_alive():
        t.join(2)
        if t.is_alive():
            save(jid, dict(job, status="running"))
    save(jid, job)
    return job


def start(kind, d):
    os.makedirs(RUNS, exist_ok=True)
    if kind != "revise":
        app.learn.used("make" if kind == "generate" else "proof", d)
    app.updater.update(daily=True)  # the job below runs in a new process, so it uses the new version
    jid = uuid.uuid4().hex[:10]
    save(jid, {"status": "running", "stage": "Starting", "parts": [], "files": [], "result": "", "start": time.time(),
               "kind": kind, "spec": d})
    flags = {"creationflags": 0x08000000 | 0x00000200} if os.name == "nt" else {"start_new_session": True}
    subprocess.Popen([sys.executable, os.path.abspath(__file__), "_run", jid], stdin=subprocess.DEVNULL,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=app.OUT, **flags)
    print(f"JOB {jid}")


def show(jid, limit=540):
    if not os.path.isfile(state_file(jid)):
        sys.exit(f"No job {jid}")
    end = time.time() + limit
    while True:
        job = load(jid)
        stale = time.time() - os.path.getmtime(state_file(jid)) > 120
        if job["status"] != "running" or stale or time.time() > end:
            break
        time.sleep(3)
    print("STATUS", "error" if stale and job["status"] == "running" else job["status"], "|", job.get("stage", ""))
    if stale and job["status"] == "running":
        print("The job stopped unexpectedly. Start it again.")
    for p in job.get("parts", []):
        print(" -", p["label"] + ":", p["status"])
    for f in job.get("files", []):
        print("FILE", os.path.join(app.OUT, f))
    if job["status"] != "running" and job.get("result"):
        print(job["result"])


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate")
    g.add_argument("--exam", required=True, choices=list(app.EXAMS))
    g.add_argument("--type", default="Mock", choices=sorted(app.TYPES))
    g.add_argument("--level", default="Mixed", choices=sorted(app.LEVELS))
    g.add_argument("--count", type=int)
    g.add_argument("--chapters", default="", help="separate with ;")
    g.add_argument("--format", default="pdf", choices=sorted(app.FORMATS))
    g.add_argument("--student", action="store_true")
    g.add_argument("--notes", default="")
    g.add_argument("--source")
    r = sub.add_parser("proofread")
    r.add_argument("--file", required=True, nargs="+", help="the paper, then its key and solutions if they are separate files")
    r.add_argument("--notes", default="")
    r.add_argument("--full", action="store_true")
    r.add_argument("--video", default="")
    sub.add_parser("video-setup")
    r = sub.add_parser("ncert")
    r.add_argument("--source", default="")
    r.add_argument("--line", required=True)
    v = sub.add_parser("revise")
    v.add_argument("--file", required=True)
    v.add_argument("--change", required=True)
    sub.add_parser("prefer").add_argument("text")
    sub.add_parser("learned")
    for name in ("wait", "_run"):
        sub.add_parser(name).add_argument("job")
    a = p.parse_args()
    for folder in (app.OUT, app.MY_STYLE, app.INBOX):
        os.makedirs(folder, exist_ok=True)

    if a.cmd == "ncert":
        spot = app.place.find(app.REFS, a.source, a.line)
        print(f"{spot['where']}\n{spot['url']}" if spot else "That line is not in the NCERT text here.")
        return
    if a.cmd == "video-setup":
        sys.exit(app.video.setup())
    if a.cmd == "prefer":
        print("Remembered" if app.save_pref(a.text) else "Already known")
        return
    if a.cmd == "revise":
        paper = app.paper_json(a.file)
        if not paper:
            sys.exit("That paper was not made here, so it has no saved questions to change")
        return start("revise", {"paper": paper, "change": app.clean(a.change, 1000)})
    if a.cmd == "learned":
        path = app.learn.report(app.OUT, app.read_prefs())
        print("FILE", path)
        with open(path, encoding="utf-8") as f:
            print(f.read())
        return
    if a.cmd == "wait":
        return show(a.job)
    if a.cmd == "_run":
        spec = load(a.job)
        return run(a.job, spec["kind"], spec["spec"])

    def upload(path):
        """Same checks and Word-to-text step as a file added in the app."""
        import base64
        path = os.path.abspath(os.path.expanduser(path))
        if not os.path.isfile(path):
            sys.exit(f"File not found: {path}")
        with open(path, "rb") as f:
            data = "data:;base64," + base64.b64encode(f.read()).decode()
        try:
            return app.save_upload(data, os.path.basename(path), "")
        except ValueError as e:
            sys.exit(str(e))

    if a.cmd == "proofread":
        return start("proofread", {"path": upload(a.file[0]), "more": [upload(f) for f in a.file[1:5]], "notes": app.clean(a.notes, 1000), "full": a.full, "video": a.video})
    count = a.count or (sum(x[3] for x in app.EXAMS[a.exam]["layout"]) if a.type == "Mock" else 15)
    if not 1 <= count <= 200:
        sys.exit("questions must be 1 to 200")
    chapters = [app.clean(c, 80) for c in a.chapters.split(";") if c.strip()][:20]
    source = upload(a.source) if a.source else None
    if a.type == "DPP" and not chapters:
        if not source:
            sys.exit("pick at least one chapter for a DPP")
        chapters = ["the chapter in the teacher's file"]
    start("generate", {"exam": a.exam, "type": a.type, "level": a.level, "count": count, "chapters": chapters,
                       "format": a.format, "student": a.student, "notes": app.clean(a.notes, 600), "source": source})


if __name__ == "__main__":
    main()
