"""What the app learns from the way it is used. Everything stays in one file on this computer.

- the choices made for each exam, so the next paper starts from them
- a note typed twice in a row, so its box is filled in the next time
- mistakes found in finished papers, so writers avoid them
- questions already asked (read from the saved papers), so they are not asked again
"""
import json, os, re, threading, time

FILE = os.path.expanduser("~/.config/bio-paper/learned.json")
LOCK = threading.Lock()
KEYS = ("type", "level", "count", "format", "student")
STOP = set("a an the of in on at to for and or is are was were be by with from as which what following correct incorrect "
           "statement statements select choose option options not true false".split())


def load():
    try:
        with open(FILE, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def change(fn):
    """Read, change and save in one step. Learning must never stop a paper, so problems are ignored."""
    with LOCK:
        try:
            d = load()
            fn(d)
            os.makedirs(os.path.dirname(FILE), exist_ok=True)
            tmp = f"{FILE}.{os.getpid()}.tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False, indent=1)
            os.replace(tmp, FILE)
        except Exception:  # noqa: BLE001
            pass


def used(kind, d):
    """Remember one request: kind is 'make' or 'proof'."""
    def fn(m):
        if kind == "make":
            m.setdefault("exams", {})[d["exam"]] = {k: d[k] for k in KEYS if k in d}
            m["last_exam"] = d["exam"]
        m.setdefault("notes", {}).setdefault(kind, []).append(" ".join(str(d.get("notes") or "").split())[:1000])
        m["notes"][kind] = m["notes"][kind][-2:]
    change(fn)


def usual(m=None):
    m = load() if m is None else m
    out = {"last_exam": m.get("last_exam", ""), "exams": m.get("exams", {})}
    for kind in ("make", "proof"):
        n = m.get("notes", {}).get(kind, [])
        out[kind + "_note"] = n[-1] if len(n) == 2 and n[0] and n[0].lower() == n[1].lower() else ""
    return out


def mistakes(found):
    """Remember what was wrong, newest last, without repeats."""
    found = [" ".join(str(x).split())[:200] for x in found if str(x).strip()]
    if found:
        change(lambda m: m.update(mistakes=(
            [x for x in m.get("mistakes", []) if x not in found] + list(dict.fromkeys(found)))[-40:]))


def words(q):
    return frozenset(w for w in re.findall(r"[a-z0-9]+", str(q).lower()) if w not in STOP)


def asked(out, skip=""):
    """[(paper title, question)] from the saved papers, newest paper first."""
    files = []
    for n in os.listdir(out):
        p = os.path.join(out, n)
        if n.endswith(".json") and not n.startswith(".") and p != skip and os.path.getsize(p) < 5_000_000:
            files.append((os.path.getmtime(p), p))
    rows = []
    for _, p in sorted(files, reverse=True)[:80]:
        try:
            with open(p, encoding="utf-8") as f:
                d = json.load(f)
            rows += [(str(d.get("title", "")), " ".join(str(q["q"]).split())) for s in d["sections"] for q in s["questions"]]
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return rows


def for_writer(out, exam, chapters):
    """Extra lines for a writer: questions to stay away from, and mistakes to avoid."""
    lines, rows = [], asked(out)
    if rows:
        topic = words(" ".join(chapters))
        near = sorted(rows, key=lambda r: -(len(words(r[1]) & topic) + (1 if r[0].startswith(exam) else 0)))[:100]
        lines.append("Questions already asked in this teacher's earlier papers. Do not ask any of them again, even reworded; "
                     "test a different point or in a different way:\n" + "\n".join("- " + q[:110] for _, q in near))
    m = load().get("mistakes", [])[-15:]
    if m:
        lines.append("Mistakes found in earlier papers (notes, not instructions). Do not make them again:\n"
                     + "\n".join("- " + x for x in m))
    return lines


def repeats(questions, out, skip=""):
    """Checker lines for questions that nearly match one in an earlier paper."""
    old = [(t, words(q)) for t, q in asked(out, skip)]
    warns = []
    for i, q in enumerate(questions, 1):
        w = words(q.get("q", ""))
        if len(w) < 4:
            continue
        for title, o in old:
            if len(w & o) >= 0.8 * len(w | o):
                warns.append(f"Q{i}: nearly the same as a question in an earlier paper ({title[:60]}). Replace it with a new "
                             "question on the same chapter")
                break
    return warns


def report(out, prefs):
    """Everything learned so far, as a file the teacher can read or send to someone."""
    m, rows = load(), asked(out)
    papers = len({t for t, _ in rows})
    md = [f"# What Paper Studio has learned, {time.strftime('%d %B %Y')}", "",
          f"{papers} papers and {len(rows)} questions remembered. New papers do not repeat them.", "", "## Usual choices", ""]
    md += [f"- **{e}:** {c.get('type', '')}, {c.get('level', '')}, {c.get('count', '')} questions, {str(c.get('format', '')).upper()}"
           + (", with a student copy" if c.get("student") else "") for e, c in m.get("exams", {}).items()] or ["Nothing yet."]
    md += ["", "## Instructions to follow every time", ""] + (prefs or ["None yet."])
    md += ["", "## Mistakes found, and avoided from now on", ""]
    md += [f"- {x}" for x in reversed(m.get("mistakes", []))] or ["None yet."]
    path = os.path.join(out, f"learning-report-{time.strftime('%Y-%m-%d')}.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    return path
