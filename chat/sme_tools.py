"""Small tools for a biology subject expert's other jobs. Packages install themselves on first use.

  python3 sme_tools.py intake paper.pdf solutions.docx key.xlsx       match questions, solutions and key by number (any order, any of them)
  python3 sme_tools.py done matched.json 1-20 "Q4: key is C" ...        save what was checked in a long paper; without numbers it shows what is left
  python3 sme_tools.py repeats mock1.txt mock2.txt paper.json ...     same or nearly the same question, within and across papers
  python3 sme_tools.py bank paper.json [--bank question-bank.csv]     add a paper's questions and tags to the question bank
  python3 sme_tools.py word paper.json [--no-key]                     Word file of a paper, with key and solutions
  python3 sme_tools.py latex paper.tex                                check LaTeX (a whole file or pasted lines) by really compiling it
  python3 sme_tools.py icon "mitochondrion"                           free biology icons (SVG) with their licence and credit
  python3 sme_tools.py cards cards.json                               Anki flashcards: {"title": "...", "cards": [["front", "back"], ...]}
  python3 sme_tools.py results answers.csv                            find suspicious questions from student answers
  python3 sme_tools.py scan file.pdf                                  text of a scan or messy PDF (large download the first time)
"""
import csv, hashlib, importlib, io, itertools, json, os, platform, re, shutil, subprocess, sys, tarfile, urllib.parse, urllib.request, zipfile, zlib

HOME = os.path.expanduser("~/.cache/paper-studio")
PKG = os.path.join(HOME, "packages")
STOP = set("which of the following is are was were a an and or in on to for with by from that this these those it its as at be not correct incorrect "
           "statement statements true false option options choose select best describes regarding about given below".split())


def need(module, package, timeout=120):
    os.makedirs(PKG, exist_ok=True)  # Python forgets a folder that was not there when it first looked
    if PKG not in sys.path:
        sys.path.insert(0, PKG)
    try:
        return __import__(module)
    except ImportError:
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--target", PKG, package], capture_output=True, timeout=timeout)
            importlib.invalidate_caches()
            return __import__(module)
        except (ImportError, subprocess.TimeoutExpired):
            return None


def paper(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def words_in(path):
    """Plain text of a PDF, Word, LaTeX or text file."""
    kind = path.lower().rsplit(".", 1)[-1]
    if kind == "pdf":
        if not need("pypdf", "pypdf"):
            sys.exit("pypdf could not be installed: read the PDF pages directly instead.")
        from pypdf import PdfReader
        pages = [p.extract_text() or "" for p in PdfReader(path).pages]
        thin = [i for i, p in enumerate(pages, 1) if len(p.strip()) < 40]
        if thin:
            print(f"WARN {os.path.basename(path)}: no text on page(s) {thin}: scans or pictures, look at them")
        return "\n".join(f"[[page {i}]]\n{p}" for i, p in enumerate(pages, 1))
    if kind == "docx":
        if not need("docx", "python-docx"):
            sys.exit("python-docx could not be installed: read the Word file directly instead.")
        from docx import Document
        from docx.table import Table
        lines, auto = [], 0
        for x in Document(path).iter_inner_content():
            if isinstance(x, Table):
                lines += [" ".join(c.text for c in r.cells) for r in x.rows]
            else:
                p = x._p.pPr
                if x.text.strip() and p is not None and p.numPr is not None and not re.match(r"\s*(Q\.?\s*)?\d", x.text) and not re.match(r"\s*\(?[A-Da-d][.)]", x.text) and (p.numPr.ilvl is None or not p.numPr.ilvl.val):
                    auto += 1  # Word numbers the list itself, so the number is not in the text
                    lines.append(f"{auto}. {x.text}")
                else:
                    lines.append(x.text)
        return "\n".join(lines)
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def key_in(path):
    """{number: answer} from an Excel or CSV answer key."""
    if path.lower().endswith(".csv"):
        with open(path, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.reader(f))
    else:
        if not need("openpyxl", "openpyxl"):
            sys.exit("openpyxl could not be installed: ask for the key as text instead.")
        import openpyxl
        rows = [list(r) for ws in openpyxl.load_workbook(path, data_only=True).worksheets for r in ws.iter_rows(values_only=True)]
    out, twice = {}, set()
    for r in rows:
        cells = ["" if c is None else str(c).strip() for c in r]
        for left, right in zip(cells, cells[1:]):  # also keys laid out in several column pairs
            n, a = re.fullmatch(r"(?:Q\.?\s*)?(\d{1,3})(?:\.0?)?", left, re.I), re.fullmatch(r"\(?([A-Da-d1-4](?:\s*[,&]\s*[A-Da-d1-4])*)\)?(?:\.0)?", right)
            if n and a:
                k, v = int(n[1]), re.sub(r"\s*[,&]\s*", ", ", a[1].upper())
                if k in out and out[k] != v:
                    twice.add(k)
                out[k] = v
    if out and sum(v in "1234" for v in out.values()) == len(out):
        out = {k: "ABCD"[int(v) - 1] for k, v in out.items()}
        print("Key uses 1 to 4: read as A to D")
    if twice:
        print(f"WARN key: Q{sorted(twice)} have two different answers")
    return out


def intake(paths):
    q, sol, key, page = {}, {}, {}, {}
    for p in paths:
        name = os.path.basename(p)
        if p.lower().endswith((".xlsx", ".xlsm", ".csv")):
            key = key_in(p)
            print(f"{name}: key for {len(key)} questions")
            continue
        found, at, where = numbered(words_in(p), True), 0, {}
        for n in sorted(found):
            where[n] = at
            at = int((re.findall(r"\[\[page (\d+)\]\]", found[n]) or [at])[-1])
            found[n] = re.sub(r"\s*\[\[page \d+\]\]\s*", "\n", found[n]).strip()
        found.pop(0, None)
        with_options = sum(bool(re.search(r"\(?[Aa][.)]\s.*?\(?[Bb][.)]\s", t, re.S)) for t in found.values())
        if found and not q and with_options >= len(found) / 2:
            q, page = found, where
            print(f"{name}: {len(q)} questions")
        else:
            sol = found
            print(f"{name}: solutions for {len(sol)} questions")
    every = sorted(set(q) | set(sol) | set(key))
    if not q:
        return print("No question paper recognised: read the file directly.")
    for label, part in (("question", q), ("solution", sol), ("key", key)):
        gone = [n for n in every if n not in part]
        if part and gone:
            print(f"MISSING {label}: Q{gone}")
    gaps = sorted(set(range(1, max(every) + 1)) - set(every))
    if gaps:
        print(f"MISSING everywhere: Q{gaps}")
    clash = []
    for n in every:
        m = re.search(r"(?i)(?:ans(?:wer)?|correct(?:\s+(?:answer|option))?|key)\s*(?:is)?\s*[:.\-]*\s*(?:option\s*)?\(?([A-D])\b", sol.get(n, ""))
        if m and key.get(n) and m[1].upper() != key[n]:
            clash.append(f"Q{n} (key {key[n]}, solution {m[1].upper()})")
    if clash:
        print("CLASH key and solution: " + ", ".join(clash))
    out = os.path.join(os.path.dirname(os.path.abspath(paths[0])), "matched.json")
    old = {x["number"]: x for x in paper(out)} if os.path.isfile(out) else {}
    rows = [{"number": n, "page": page.get(n) or "", "question": q.get(n, ""), "key": key.get(n, ""), "solution": sol.get(n, ""), "checked": False, "finding": ""} for n in every]
    for x in rows:  # the same question again: keep the work already done on it
        was = old.get(x["number"], {})
        if all(was.get(k) == x[k] for k in ("question", "key", "solution")):
            x.update(checked=was.get("checked", False), finding=was.get("finding", ""))
    save(out, rows)
    print("MATCHED:", out)


def save(path, data):
    with open(path + ".new", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(path + ".new", path)


def done(path, span="", *found):
    rows = paper(path)
    if span:
        first, last = (int(x) for x in (span.split("-") * 2)[:2])
        notes = {int(m[1]): m[2] for m in (re.match(r"Q?(\d+):\s*(.*)", x, re.S) for x in found) if m}
        lost = [n for n in notes if not first <= n <= last]
        if len(notes) != len(found) or lost:
            return print("Nothing saved: write each finding like \"Q4: key is C\", inside the range")
        for x in rows:
            if first <= x["number"] <= last:
                x["checked"], x["finding"] = True, notes.get(x["number"], "")
        save(path, rows)
    left = [x["number"] for x in rows if not x["checked"]]
    print(f"{len(rows) - len(left)} of {len(rows)} checked. " + (f"Next: Q{left[0]}" if left else "All done."))
    for x in rows:
        if x["finding"]:
            print(f"Q{x['number']} (page {x['page'] or '?'}): {x['finding']}")


def numbered(text, start=False):
    """{number: text}. A number counts as a new question only if it moves forward a little."""
    out, last = {}, 0
    for part in re.split(r"(?m)^(?=\s*(?:Q(?:uestion)?\.?\s*|Sol(?:ution)?\.?\s*)?\d{1,3}\s*[.):]\s)", text):
        m = re.match(r"\s*(?:[A-Za-z]+\.?\s*)?(\d{1,3})\s*[.):]\s+(.*)", part, re.S)
        if m and last < int(m[1]) <= last + 5:
            last = int(m[1])
            out[last] = m[2].strip()
        elif last or start:
            out[last] = out.get(last, "") + "\n" + part.strip()
    return out


def questions(path):
    """[(number, question text with options)] from a paper .json or a text file with numbered questions."""
    if path.endswith(".json") and not path.endswith("matched.json"):
        qs = [q for s in paper(path)["sections"] for q in s["questions"]]
        return [(i, " ".join([q["q"], *map(str, q.get("options", []))])) for i, q in enumerate(qs, 1)]
    if path.lower().endswith("matched.json"):
        return [(x["number"], x["question"]) for x in paper(path)]
    text = re.split(r"(?mi)^\W*(?:answer key|solutions)\b", words_in(path))[0]
    return list(numbered(re.sub(r"\[\[page \d+\]\]\n", "", text)).items())


def keywords(text):
    text = re.sub(r"-\s*\n\s*", "", text).lower()
    return " ".join(sorted({w for w in re.findall(r"[a-z0-9\u0900-\u097f]+", text) if w not in STOP and len(w) > 1}))


def likeness():
    if need("rapidfuzz", "rapidfuzz"):
        from rapidfuzz.fuzz import ratio, token_sort_ratio
        return lambda a, b: max(ratio(a, b), token_sort_ratio(a, b))
    from difflib import SequenceMatcher
    return lambda a, b: 100 * SequenceMatcher(None, a, b, autojunk=False).ratio()


def repeats(paths, limit=72):
    like, items = likeness(), []
    for p in paths:
        found = questions(p)
        print(f"{os.path.basename(p)}: {len(found)} questions")
        items += [(os.path.basename(p), n, keywords(t), t) for n, t in found]
    hits = []
    for a, b in itertools.combinations(items, 2):
        A, B = set(a[2].split()), set(b[2].split())
        shared = 100 * len(A & B) / max(1, min(len(A), len(B)))
        score = max(like(a[2], b[2]), shared if min(len(A), len(B)) >= 6 else 0)
        if score >= limit:
            hits.append((score, a, b))
    for score, a, b in sorted(hits, key=lambda h: -h[0]):
        print(f"REPEAT {score:.0f}% | {a[0]} Q{a[1]} | {b[0]} Q{b[1]} | {' '.join(a[3].split())[:110]}")
    print(f"{len(hits)} close pair(s). Similar wording only: the same idea in different words needs reading.")


FIELDS = ["paper", "q_no", "exam", "class", "chapter", "topic", "concept", "type", "difficulty", "source", "question", "options", "answer", "solution", "approved"]


def bank(path, store):
    p, old = paper(path), set()
    fresh = not os.path.isfile(store)
    if not fresh:
        with open(store, encoding="utf-8-sig", newline="") as f:
            old = {keywords(r["question"] + r["options"]) for r in csv.DictReader(f)}
    added = 0
    with open(store, "a", encoding="utf-8-sig" if fresh else "utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS)
        if fresh:
            w.writeheader()
        for i, q in enumerate((q for s in p["sections"] for q in s["questions"]), 1):
            row = {k: q.get(k, "") for k in FIELDS}
            row.update(paper=p.get("title", ""), q_no=i, exam=p.get("exam", ""), question=q["q"], options=" | ".join(map(str, q.get("options", []))), approved=q.get("approved", "no"))
            if keywords(row["question"] + row["options"]) in old:
                continue
            w.writerow({k: "'" + v if isinstance(v, str) and v[:1] in "=+@" else v for k, v in row.items()})
            added += 1
    print(f"{added} added, bank: {os.path.abspath(store)}")


def word(path, key=True):
    if not need("docx", "python-docx"):
        return print("python-docx could not be installed: give the PDF or LaTeX instead.")
    from docx import Document
    p, d = paper(path), Document()
    d.add_heading(p["title"], 0)
    d.add_paragraph("   ".join(f"{k.title()}: {p[k]}" for k in ("time", "marking") if p.get(k)))
    for line in p.get("instructions", []):
        d.add_paragraph(line, style="List Bullet")
    n, answers = 0, []
    for s in p["sections"]:
        if s.get("name"):
            d.add_heading(s["name"], 1)
        for q in s["questions"]:
            n += 1
            para = d.add_paragraph()
            para.add_run(f"{n}. ").bold = True
            para.add_run(q["q"])
            for letter, o in zip("ABCDEFGH", q.get("options", [])):
                d.add_paragraph(f"({letter}) {o}").paragraph_format.left_indent = 300000
            if q.get("figure"):
                d.add_paragraph("[Figure: copy it from the PDF]")
                print(f"WARN Q{n}: figures are not drawn in Word")
            answers.append((n, q.get("answer", ""), q.get("solution", "")))
    if key:
        d.add_page_break()
        d.add_heading("Answer key and solutions", 1)
        for n, a, sol in answers:
            para = d.add_paragraph()
            para.add_run(f"{n}. {a}  ").bold = True
            para.add_run(sol)
    out = os.path.splitext(path)[0] + ("" if key else "-student") + ".docx"
    d.save(out)
    print("WORD:", out)


def cards(path):
    if not need("genanki", "genanki"):
        return print("genanki could not be installed: give the cards as a two-column table instead.")
    import genanki, html
    c = paper(path)
    ident = 1_500_000_000 + zlib.crc32(c["title"].encode()) % 500_000_000
    model = genanki.Model(1607392319, "Bio Paper Studio", fields=[{"name": "Front"}, {"name": "Back"}],
                          templates=[{"name": "Card", "qfmt": "{{Front}}", "afmt": "{{FrontSide}}<hr id=answer>{{Back}}"}])
    deck = genanki.Deck(ident, c["title"])
    for front, back in c["cards"]:
        deck.add_note(genanki.Note(model=model, fields=[html.escape(front), html.escape(back).replace("\n", "<br>")]))
    out = os.path.splitext(path)[0] + ".apkg"
    genanki.Package(deck).write_to_file(out)
    print(f"CARDS: {out} ({len(c['cards'])} cards)")


def results(path):
    """CSV: a heading row (student, Q1, Q2, ...), a row whose first cell is KEY, then one row per student. Blank = not attempted."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.reader(f) if any(c.strip() for c in r)]
    head, key = rows[0][1:], next((r[1:] for r in rows if r[0].strip().upper() == "KEY"), None)
    if key is None:
        return print("No KEY row found.")
    def clean(row):
        return [c.strip().upper() for c in row[1:]] + [""] * (len(key) - len(row) + 1)
    key = [k.strip().upper() for k in key]
    students = [clean(r) for r in rows[1:] if r[0].strip().upper() != "KEY"]
    if len(students) < 10:
        return print(f"Only {len(students)} students: too few to judge a question.")
    marks = [[int(bool(s[i]) and s[i] == k) for i, k in enumerate(key)] for s in students]
    flags = 0
    print(f"{len(students)} students. Easy = share who got it right. Split = right in the top third minus right in the bottom third.")
    for i, k in enumerate(key):
        order = sorted(range(len(students)), key=lambda s: -(sum(marks[s]) - marks[s][i]))  # rank without this question
        third = max(1, len(order) // 3)
        top, low = order[:third], order[-third:]
        right = sum(m[i] for m in marks) / len(marks)
        split = sum(marks[s][i] for s in top) / third - sum(marks[s][i] for s in low) / third
        picks = [students[s][i] for s in top if students[s][i]]
        fav = max(sorted(set(picks)), key=picks.count) if picks else ""
        note = ""
        if fav and fav != k and picks.count(fav) > picks.count(k):
            note = f"CHECK THE KEY: strong students chose {fav}, key is {k}"
        elif split < -0.15 and len(students) >= 30:
            note = "CHECK: weak students did better than strong ones"
        elif split < 0.1 and 0.1 < right < 0.9 and len(students) >= 100:
            note = "Look: does not separate strong and weak students"
        elif right <= 0.1:
            note = "Look: almost nobody got it"
        flags += bool(note)
        print(f"{head[i]:>5} | easy {right:4.0%} | split {split:+.2f} | {note}")
    print(f"{flags} question(s) to look at." + (" Under 30 students, so treat this as a hint." if len(students) < 30 else ""))


TECTONIC = "https://github.com/tectonic-typesetting/tectonic/releases/download/tectonic%400.17.0/tectonic-0.17.0-"
BUILDS = {("Linux", "x86_64"): ("x86_64-unknown-linux-musl.tar.gz", "8533d07f9ccbd7a65824b9e0459041bca34af1eb33daba48f59215593753a3b7"),
          ("Linux", "aarch64"): ("aarch64-unknown-linux-musl.tar.gz", "b10954a95404f3ab2328d2fa59a5ebab8e657f893fab096f98be8db7c0c979b8"),
          ("Darwin", "arm64"): ("aarch64-apple-darwin.tar.gz", "a3f1cac7c5678f01661a92212f58480ae3b0634115d880dbc59e2953ded45667"),
          ("Darwin", "x86_64"): ("x86_64-apple-darwin.tar.gz", "7c90ef5b6ddb1eb1937e4337add5237b79338e4b9676459fa91187d24d6cdf80"),
          ("Windows", "AMD64"): ("x86_64-pc-windows-msvc.zip", "f61ce51f0b0ade1015b7de7ef368541c5424e9756ecbd0d7af97d6d48030845f")}


def engine():
    """A LaTeX program on this computer, or Tectonic (one file, checked before use)."""
    for name in ("tectonic", "pdflatex"):
        if shutil.which(name):
            return shutil.which(name)
    exe = os.path.join(HOME, "tectonic.exe" if os.name == "nt" else "tectonic")
    if os.path.isfile(exe):
        return exe
    try:
        name, sha = BUILDS[(platform.system(), platform.machine())]
        with urllib.request.urlopen(TECTONIC + name, timeout=60) as r:
            data = r.read(40_000_000)
        if hashlib.sha256(data).hexdigest() != sha:
            return None
        inside = os.path.basename(exe)
        if name.endswith("zip"):
            body = zipfile.ZipFile(io.BytesIO(data)).read(inside)
        else:
            body = tarfile.open(fileobj=io.BytesIO(data)).extractfile(inside).read()
        os.makedirs(HOME, exist_ok=True)
        with open(exe, "wb") as f:
            f.write(body)
        os.chmod(exe, 0o755)
        return exe
    except (KeyError, OSError):
        return None


def lint(text):
    """Mistakes that can be seen without LaTeX: (line, problem)."""
    out, stack, math = [], [], None
    for n, line in enumerate(text.splitlines(), 1):
        line = re.sub(r"(?<!\\)%.*", "", line)
        for c in re.findall(r"[^\x00-\x7f]", line):
            if c in "₀₁₂₃₄₅₆₇₈₉⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻αβγδλμπθΔΩ→←↑↓≤≥≠≈":
                out.append((n, f"'{c}' typed as a symbol: write it in LaTeX"))
        for m in re.finditer(r"\\(begin|end)\{(\w+\*?)\}", line):
            if m[1] == "begin":
                stack.append((m[2], n))
            elif not stack or stack.pop()[0] != m[2]:
                out.append((n, f"\\end{{{m[2]}}} does not match its \\begin"))
        if len(re.findall(r"(?<!\\)\$", line)) % 2:
            math = None if math else n
        plain = re.sub(r"\$[^$]*\$", "", line)
        if not math and re.search(r"(?<![\\\w$])(CO2|H2O|O2|N2|Ca2\+|Na\+|K\+|H\+)(?!\w)", plain):
            out.append((n, "formula in plain text: use $\\mathrm{...}$"))
    if math:
        out.append((math, "a $ is opened and never closed"))
    out += [(n, f"\\begin{{{e}}} is never closed") for e, n in stack]
    body = re.sub(r"\\[{}]", "", re.sub(r"(?<!\\)%.*", "", text))
    if body.count("{") != body.count("}"):
        out.append((0, f"{body.count('{')} opening and {body.count('}')} closing braces"))
    return out


def latex(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    found = lint(text)
    for n, why in found:
        print(f"line {n}: {why}")
    work = os.path.join(HOME, "latex-check")
    os.makedirs(work, exist_ok=True)
    start = 0
    if "\\documentclass" not in text:
        head = "\\documentclass{article}\n\\usepackage[T1]{fontenc}\n\\usepackage[table]{xcolor}\n\\usepackage{amsmath,enumitem,tabularx,array,tikz}\n\\begin{document}\n"
        start, text = head.count("\n"), head + text + "\n\\end{document}\n"
    src = os.path.join(work, "check.tex")
    with open(src, "w", encoding="utf-8") as f:
        f.write(text)
    exe = engine()
    if not exe:
        return print("NOT COMPILED: no LaTeX here and Tectonic could not be fetched." + ("" if found else " Nothing wrong was seen by reading it."))
    cmd = [exe, "--untrusted", src] if "tectonic" in os.path.basename(exe) else [exe, "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error", "-output-directory", work, src]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240, cwd=work)
    except subprocess.TimeoutExpired:
        return print("NOT COMPILED YET: the first run downloads LaTeX parts. Run the same command again, it carries on from there.")
    log = r.stdout + r.stderr
    if r.returncode:
        for m in [x for x in re.findall(r"(?:error: check\.tex:(\d+): (.*)|^! (.*)|^l\.(\d+) (.*))", log, re.M) if x[1].strip() or x[2].strip() or x[4].strip()][:3]:
            print("ERROR", f"line {int(m[0] or m[3]) - start}: " if m[0] or m[3] else "", m[1] or m[2] or m[4])
        return print("DOES NOT COMPILE" + ("" if re.search(r"check\.tex:\d|^! ", log, re.M) else ": " + log.strip()[-300:]))
    for c in sorted(set(re.findall(r"could not represent character \"(.)\"", log))):
        found.append((0, c))
        print(f"'{c}' is missing from the printed page: write it in LaTeX")
    wide = len(re.findall(r"Overfull \\hbox \((?:[2-9]\d|\d{3,})", log))
    print("COMPILES" + (f", {wide} line(s) run past the margin" if wide else "") + (f", {len(found)} thing(s) above to fix" if found else ""))


FREE = {"cc-0": "no credit needed", "mit": "credit", "bsd": "credit", "cc-by-3.0": "credit", "cc-by-4.0": "credit"}


def icon(words):
    api = "https://api.github.com/repos/duerrsimon/bioicons/git/trees/main?recursive=1"
    store = os.path.join(HOME, "bioicons.json")
    if not os.path.isfile(store):
        os.makedirs(HOME, exist_ok=True)
        with urllib.request.urlopen(api, timeout=40) as r:
            paths = [x["path"] for x in json.load(r)["tree"] if x["path"].startswith("static/icons/") and x["path"].endswith(".svg")]
        with open(store, "w", encoding="utf-8") as f:
            json.dump(paths, f)
    want, hits = words.lower().split(), []
    for p in paper(store):
        part = p.split("/")
        if len(part) >= 6 and part[2] in FREE and all(w in p.lower() for w in want):
            hits.append((not all(w in part[-1].lower() for w in want), p, part))
    for _, p, part in sorted(hits)[:6]:
        print(f"{part[-1][:-4]} | {part[2]} ({FREE[part[2]]}: {part[4]}) | https://raw.githubusercontent.com/duerrsimon/bioicons/main/{urllib.parse.quote(p)}")
    print(f"{len(hits)} found on bioicons.com. Look at the picture before using it: an icon is not checked for biology.")


def scan(path):
    if not need("docling", "docling", 900):
        return print("Docling could not be installed here: read the pages as images instead.")
    from docling.document_converter import DocumentConverter
    out = os.path.splitext(path)[0] + ".md"
    with open(out, "w", encoding="utf-8") as f:
        f.write(DocumentConverter().convert(path).document.export_to_markdown())
    print("TEXT:", out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # a Windows window cannot print every symbol
    a = sys.argv[1:]
    files = [x for x in a[1:] if not x.startswith("--")]
    if len(a) < 2:
        sys.exit(__doc__)
    if a[0] == "intake":
        intake(files)
    elif a[0] == "done":
        done(*a[1:])
    elif a[0] == "repeats":
        repeats(files)
    elif a[0] == "bank":
        bank(files[0], files[1] if "--bank" in a and len(files) > 1 else os.path.join(os.path.dirname(os.path.abspath(files[0])), "question-bank.csv"))
    elif a[0] == "word":
        word(files[0], "--no-key" not in a)
    elif a[0] in ("cards", "results", "scan", "latex", "icon"):
        {"cards": cards, "results": results, "scan": scan, "latex": latex, "icon": icon}[a[0]](files[0])
    else:
        sys.exit(__doc__)
