"""Finds a quoted NCERT line in the NCERT text on this computer: chapter, section, page and the opening words of its paragraph.

ncert-pages.json holds only numbers (where each page starts, counted in letters and digits), no NCERT text.
"""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
_books = {}


def squash(t):
    return re.sub(r"[^a-z0-9]", "", t.lower())


def book(path):
    if path not in _books:
        with open(path, encoding="utf-8") as f:
            lines = f.read().split("\n")
        starts, n, parts = [], 0, []
        for x in lines:
            starts.append(n)
            parts.append(squash(x))
            n += len(parts[-1])
        _books[path] = lines, starts, "".join(parts)
    return _books[path]


def pages():
    try:
        with open(os.path.join(HERE, "ncert-pages.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def spot(text, line):
    """Where `line` is in the squashed text, or -1. A slip or a symbol is allowed: half of the line, in one piece, is enough."""
    want = squash(line)
    if len(want) < 16:
        return -1
    at = text.find(want)
    size = max(16, len(want) // 2)
    for i in range(0, len(want) - size + 1):
        if at >= 0:
            break
        at = text.find(want[i:i + size])
    return at


def find(refs, source, line):
    """{"where", "url", "short"} for a key line, or None when it is not in the NCERT text here."""
    m = re.search(r"\b(XII|XI|11|12)\b\D*?(\d{1,2})", source or "")
    files = sorted(glob.glob(os.path.join(refs, "ncert", "c1[12]-ch*.md")))
    if m:
        first = f"c{'12' if m[1] in ('XII', '12') else '11'}-ch{int(m[2]):02d}-"
        files.sort(key=lambda p: not os.path.basename(p).startswith(first))
    for path in files:
        lines, starts, text = book(path)
        at = spot(text, line or "")
        if at < 0:
            continue
        i = max(k for k, s in enumerate(starts) if s <= at)
        section, begin = "", None
        for k in range(i, -1, -1):
            head = re.match(r"\s*(?:#+\s*)?(\d{1,2}\.\d{1,2}(?:\.\d{1,2})?)\s+[A-Z]", lines[k])
            before = lines[k - 1].strip() if k else ""
            if begin is None and (k == i and head or not before or before.startswith("#") or re.match(r"\d{1,2}\.\d", before)
                                  or (before.endswith((".", "?", ":")) and len(before) < 60)):
                begin = k
            if begin is not None and i - begin > 14:  # not a real paragraph start: point to the line itself
                begin = i
            if head:
                section = head[1]
                break
        if begin is None or not re.match(r"[\W\d]*[A-Z]", lines[begin]):
            begin = next((k for k in range(i, max(-1, i - 9), -1) if re.match(r"\W*[A-Z]", lines[k])
                          and (not k or lines[k - 1].rstrip().endswith((".", "?", ":")))), i)
        words = re.sub(r"[|*]", " ", " ".join(lines[begin if begin is not None else i:i + 2])).split()[:7]
        name = os.path.basename(path)
        cls, ch = ("XI" if name.startswith("c11") else "XII"), int(name[6:8])
        info = pages().get(name) or {}
        page = sum(1 for s in info["starts"] if s <= at) if info.get("length") == len(text) else 0
        if any("\f" in x for x in lines):  # get_references.py puts a form feed between pages
            page = 1 + sum(x.count("\f") for x in lines[:i + 1])
        link = f"https://ncert.nic.in/textbook/pdf/{'kebo' if cls == 'XI' else 'lebo'}1{ch:02d}.pdf" + (f"#page={page}" if page else "")
        short = f"XI{'I' if cls == 'XII' else ''} Ch {ch}" + (f", PDF page {page}" if page else "")
        return {"short": short, "url": link, "where": f"NCERT {short}" + (f", section {section}" if section else "")
                + f", near \"{' '.join(words)}...\""}
    return None


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # a Windows window cannot print every symbol
    spot = find(os.path.join(HERE, "references"), sys.argv[1], sys.argv[2])
    print(f"{spot['where']}\n{spot['url']}" if spot else "That line is not in the NCERT text here.")
