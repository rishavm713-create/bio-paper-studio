"""Draw question figures from data (never from free drawing).

A question may carry "figure": {"kind": ..., ...}. Kinds:
  graph    {"x": "label", "y": "label", "series": [{"name": "A", "points": [[x, y], ...]}]}
  bar      {"x": "label", "y": "label", "labels": ["a", "b"], "values": [3, 5]}
  table    {"head": ["Cross", "Ratio"], "rows": [["AaBb x aabb", "1:1:1:1"]]}
  pedigree {"members": [{"id": "I-1", "sex": "M|F|U", "affected": true, "carrier": false,
                         "dead": false, "spouse": "I-2", "parents": ["I-1", "I-2"]}]}
           generation = depth from parents; list spouses next to each other.
  plasmid  {"name": "pBR322", "size": 4361, "features": [{"name": "ampR", "start": 3293, "end": 4153}],
            "sites": [{"name": "EcoRI", "pos": 4359}]}
  gel      {"lanes": [{"name": "Ladder", "bands": [1000, 500, 100]}, {"name": "1", "bands": [500]}]}  band sizes in bp or kDa
  tubes    {"tubes": [{"name": "Round 1", "bands": [{"at": 0.5, "name": "hybrid"}]}]}  at = 0 top (light) to 1 bottom (heavy)
  flow     {"nodes": [{"id": "a", "name": "TSH", "col": 0, "row": 1}], "arrows": [{"from": "a", "to": "b", "name": "", "inhibits": true}]}
  pyramid  {"levels": [{"name": "Producers", "value": 10000}, {"name": "Herbivores", "value": 1000}]}  bottom first
  cladogram {"tree": ["Shark", ["Frog", ["Lizard", "Pigeon"]]]}
  punnett  {"parents": ["AaBb", "aabb"]}  gametes and offspring are worked out by the program
svg(fig) returns inline SVG for HTML/PDF; tikz(fig) returns LaTeX (pdfLaTeX, tikz only).
"""
import math
from html import escape

# ---- one geometry, two backends -------------------------------------------------
# Shapes in SVG coordinates (y down): ("line", x1, y1, x2, y2, w), ("poly", pts, w, fill),
# ("rect", x, y, w, h, fill), ("circ", cx, cy, r, fill), ("text", x, y, s, anchor, size)


def _graph(f, bars=False):
    W, H, L, B, T, R = 360, 220, 48, 36, 12, 12
    sh = []
    if bars:
        labels, vals = f.get("labels", []), [float(v) for v in f.get("values", [])]
        xs, ys = list(range(len(vals))), vals
        xmin, xmax = -0.5, len(vals) - 0.5
    else:
        pts = [p for s in f.get("series", []) for p in s.get("points", [])]
        xs, ys = [float(p[0]) for p in pts] or [0, 1], [float(p[1]) for p in pts] or [0, 1]
        xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(0.0, min(ys)), max(ys) or 1.0
    if xmax == xmin:
        xmax = xmin + 1
    step = 10 ** math.floor(math.log10((ymax - ymin) / 4 or 1))
    step *= next(m for m in (1, 2, 2.5, 5, 10) if (ymax - ymin) / (step * m) <= 4)
    ymax = ymin + step * 4
    px = lambda x: L + (x - xmin) / (xmax - xmin) * (W - L - R)
    py = lambda y: H - B - (y - ymin) / (ymax - ymin) * (H - B - T)
    sh += [("line", L, T, L, H - B, 1.2), ("line", L, H - B, W - R, H - B, 1.2)]
    for k in range(5):  # y ticks
        y = ymin + (ymax - ymin) * k / 4
        sh += [("line", L - 3, py(y), L, py(y), 0.8), ("text", L - 5, py(y) + 3, f"{y:.3g}", "end", 8)]
    if bars:
        bw = (W - L - R) / max(len(vals), 1) * 0.55
        for i, v in enumerate(vals):
            sh.append(("rect", px(i) - bw / 2, py(v), bw, py(ymin) - py(v), "#999"))
            sh.append(("text", px(i), H - B + 12, str(labels[i]) if i < len(labels) else "", "middle", 8))
    else:
        for k in range(5):
            x = xmin + (xmax - xmin) * k / 4
            sh += [("line", px(x), H - B, px(x), H - B + 3, 0.8), ("text", px(x), H - B + 12, f"{x:.3g}", "middle", 8)]
        for j, s in enumerate(f.get("series", [])):
            p = [(px(float(a)), py(float(b))) for a, b in s.get("points", [])]
            if len(p) > 1:
                sh.append(("poly", p, 1.4, None))
            for x, y in p:
                sh.append(("circ", x, y, 2.2, "#111" if j % 2 == 0 else "#fff"))
            if s.get("name") and p:
                sh.append(("text", p[-1][0] - 2, p[-1][1] - 6, s["name"], "end", 8))
    sh.append(("text", (L + W - R) / 2, H - 6, f.get("x", ""), "middle", 9))
    sh.append(("text", 10, (T + H - B) / 2, f.get("y", ""), "vert", 9))
    return W, H, sh


def _pedigree(f):
    ms = {m["id"]: m for m in f.get("members", [])}
    order = [m["id"] for m in f.get("members", [])]

    def gen(i, seen=()):
        m = ms[i]
        if m.get("parents") and m["parents"][0] in ms and i not in seen:
            return 1 + gen(m["parents"][0], seen + (i,))
        sp = m.get("spouse")
        if sp in ms and ms[sp].get("parents") and i not in seen:
            return gen(sp, seen + (i,))
        return 0
    rows = {}
    for i in order:
        rows.setdefault(gen(i), []).append(i)
    S, G, size = 46, 70, 22
    width = max(len(r) for r in rows.values()) * S + 40
    pos = {}
    for g, ids in rows.items():
        x0 = (width - (len(ids) - 1) * S) / 2
        for k, i in enumerate(ids):
            pos[i] = (x0 + k * S, 24 + g * G)
    sh, h = [], size / 2
    done = set()
    for i in order:  # marriage lines
        sp = ms[i].get("spouse")
        if sp in pos and (sp, i) not in done:
            done.add((i, sp))
            (x1, y), (x2, _) = pos[i], pos[sp]
            sh.append(("line", min(x1, x2) + h, y, max(x1, x2) - h, y, 1.2))
    fam = {}
    for i in order:
        p = ms[i].get("parents")
        if p and all(a in pos for a in p[:2]):
            fam.setdefault(tuple(sorted(p[:2])), []).append(i)
    for (a, b), kids in fam.items():
        mx, py_ = (pos[a][0] + pos[b][0]) / 2, pos[a][1]
        ky = pos[kids[0]][1] - h - 14
        sh.append(("line", mx, py_, mx, ky, 1.2))
        xs = [pos[k][0] for k in kids] + [mx]
        sh.append(("line", min(xs), ky, max(xs), ky, 1.2))
        for k in kids:
            sh.append(("line", pos[k][0], ky, pos[k][0], pos[k][1] - h, 1.2))
    for i in order:
        m, (x, y) = ms[i], pos[i]
        fill = "#111" if m.get("affected") else "#fff"
        sx = str(m.get("sex", "U")).upper()[:1]
        if sx == "M":
            sh.append(("rect", x - h, y - h, size, size, fill))
        elif sx == "F":
            sh.append(("circ", x, y, h, fill))
        else:
            sh.append(("poly", [(x, y - h), (x + h, y), (x, y + h), (x - h, y), (x, y - h)], 1.2, fill))
        if m.get("carrier") and not m.get("affected"):
            sh.append(("circ", x, y, 3.5, "#111"))
        if m.get("dead"):
            sh.append(("line", x - h - 4, y + h + 4, x + h + 4, y - h - 4, 1.2))
        sh.append(("text", x, y + h + 12, i, "middle", 8))
    return width, 24 + max(rows) * G + 36, sh


def _plasmid(f):
    W = H = 260
    cx, cy, r, size = W / 2, H / 2, 80, float(f.get("size", 1)) or 1
    ang = lambda p: 2 * math.pi * float(p) / size - math.pi / 2
    pt = lambda p, rr: (cx + rr * math.cos(ang(p)), cy + rr * math.sin(ang(p)))
    sh = [("circ", cx, cy, r, None)]
    for ft in f.get("features", []):
        a, b = float(ft["start"]), float(ft["end"])
        if b < a:
            b += size
        n = max(int((b - a) / size * 60), 2)
        arc = [pt(a + (b - a) * k / n, r) for k in range(n + 1)]
        sh.append(("poly", arc, 6, None))
        mid = pt((a + b) / 2, r - 18)
        sh.append(("text", mid[0], mid[1] + 3, ft.get("name", ""), "middle", 8))
    for s in f.get("sites", []):
        p1, p2, p3 = pt(s["pos"], r - 4), pt(s["pos"], r + 10), pt(s["pos"], r + 20)
        sh.append(("line", p1[0], p1[1], p2[0], p2[1], 1))
        sh.append(("text", p3[0], p3[1] + 3, f"{s.get('name','')} ({s['pos']})", "end" if p3[0] < cx - 5 else "start" if p3[0] > cx + 5 else "middle", 8))
    sh.append(("text", cx, cy - 2, f.get("name", ""), "middle", 10))
    sh.append(("text", cx, cy + 12, f"{f.get('size', '')} bp", "middle", 8))
    return W, H, sh


def _gel(f):
    lanes = f["lanes"]
    sizes = [math.log10(float(b)) for l in lanes for b in l["bands"]]
    lo, hi = min(sizes), max(sizes)
    W, H = 70 + 50 * len(lanes), 220
    y = lambda b: 50 + 145 * (hi - math.log10(float(b))) / ((hi - lo) or 1)
    sh = [("rect", 55, 25, 50 * len(lanes), 185, "#fff")]
    for i, l in enumerate(lanes):
        x = 80 + 50 * i
        sh += [("text", x, 18, l["name"], "middle", 9), ("rect", x - 15, 30, 30, 5, "#fff")]
        sh += [("rect", x - 15, y(b) - 2, 30, 4, "#111") for b in l["bands"]]
    sh += [("text", 50, y(b) + 3, f"{b:g}", "end", 8) for b in lanes[0]["bands"]]
    return W, H, sh


def _tubes(f):
    t = f["tubes"]
    sh = []
    for i, x in enumerate(t):
        l = 30 + 95 * i
        arc = [(l + 15 - 15 * math.cos(math.pi * k / 12), 165 + 15 * math.sin(math.pi * k / 12)) for k in range(13)]
        sh += [("poly", [(l, 25), *arc, (l + 30, 25)], 1.2, None), ("text", l + 15, 16, x["name"], "middle", 9)]
        for b in x["bands"]:
            y = 40 + 115 * float(b["at"])
            sh.append(("rect", l + 1, y - 3, 28, 6, "#999"))
            if b.get("name"):
                sh.append(("text", l + 34, y + 3, b["name"], "start", 8))
    return 25 + 95 * len(t), 190, sh


def _flow(f):
    nodes, sh, box = f["nodes"], [], {}
    w = max(len(n["name"]) for n in nodes) * 5.4 + 16
    dx, dy = w + 62, 62
    for n in nodes:
        x, y = 10 + w / 2 + n["col"] * dx, 24 + n["row"] * dy
        box[n["id"]] = (x, y)
        sh += [("rect", x - w / 2, y - 13, w, 26, "#fff"), ("text", x, y + 3, n["name"], "middle", 9)]
    for a in f["arrows"]:
        (x1, y1), (x2, y2) = box[a["from"]], box[a["to"]]
        ddx, ddy = x2 - x1, y2 - y1
        d = math.hypot(ddx, ddy)
        ux, uy = ddx / d, ddy / d
        edge = min((w / 2 + 3) / abs(ux) if ux else 1e9, 16 / abs(uy) if uy else 1e9)
        back = any(b["from"] == a["to"] and b["to"] == a["from"] for b in f["arrows"])
        ox, oy = (-uy * 6, ux * 6) if back else (0, 0)
        sx, sy, ex, ey = x1 + ux * edge + ox, y1 + uy * edge + oy, x2 - ux * edge + ox, y2 - uy * edge + oy
        sh.append(("line", sx, sy, ex, ey, 1.1))
        if a.get("inhibits"):
            sh.append(("line", ex - uy * 6, ey + ux * 6, ex + uy * 6, ey - ux * 6, 2))
        else:
            sh.append(("poly", [(ex, ey), (ex - ux * 7 - uy * 3.5, ey - uy * 7 + ux * 3.5), (ex - ux * 7 + uy * 3.5, ey - uy * 7 - ux * 3.5), (ex, ey)], 0.5, "#111"))
        if a.get("name"):
            flat = abs(ux) > 0.5
            sh.append(("text", (sx + ex) / 2 + (0 if flat else 5), (sy + ey) / 2 + (-5 if flat else 3), a["name"], "middle" if flat else "start", 8))
    return 20 + w + max(n["col"] for n in nodes) * dx, 48 + max(n["row"] for n in nodes) * dy, sh


def _pyramid(f):
    lv = f["levels"]
    top = max(float(l["value"]) for l in lv)
    sh = []
    for i, l in enumerate(lv):
        w, y = max(4, 200 * float(l["value"]) / top), 10 + 28 * (len(lv) - 1 - i)
        sh += [("rect", 110 - w / 2, y, w, 26, "#fff"), ("text", 222, y + 17, f"{l['name']} ({l['value']:g})", "start", 9)]
    return 370, 20 + 28 * len(lv), sh


def _cladogram(f):
    sh, leaf = [], [0]
    deep = lambda t: 0 if isinstance(t, str) else 1 + max(map(deep, t))
    total = deep(f["tree"])

    def walk(t):
        if isinstance(t, str):
            leaf[0] += 1
            y = leaf[0] * 24 - 8
            sh.append(("text", 36 + 40 * total, y + 3, t, "start", 9))
            return 30 + 40 * total, y
        kids = [walk(k) for k in t]
        x, ys = 30 + 40 * (total - deep(t)), [k[1] for k in kids]
        sh.append(("line", x, min(ys), x, max(ys), 1.2))
        sh.extend(("line", x, ky, kx, ky, 1.2) for kx, ky in kids)
        return x, sum(ys) / len(ys)
    x, y = walk(f["tree"])
    sh.append(("line", x - 18, y, x, y, 1.2))
    return 170 + 40 * total, leaf[0] * 24 + 10, sh


def gametes(g):
    out = [""]
    for i in range(0, len(g), 2):
        out = [o + a for o in out for a in dict.fromkeys(g[i:i + 2])]
    return out


def punnett(f):
    a, b = f["parents"]
    if len(a) != len(b) or len(a) % 2 or [c.lower() for c in a] != [c.lower() for c in b] or any(a[i].lower() != a[i + 1].lower() for i in range(0, len(a), 2)):
        raise ValueError("write both parents like AaBb, same genes in the same order")
    child = lambda x, y: "".join("".join(sorted(p)) for p in zip(x, y))
    return {"kind": "table", "head": [f"{a} x {b}", *gametes(b)], "rows": [[x, *(child(x, y) for y in gametes(b))] for x in gametes(a)]}


KINDS = {"gel": _gel, "tubes": _tubes, "flow": _flow, "pyramid": _pyramid, "cladogram": _cladogram, "graph": _graph, "bar": lambda f: _graph(f, bars=True), "pedigree": _pedigree, "plasmid": _plasmid}


def _shapes(fig):
    return KINDS[fig["kind"]](fig)


def svg(fig):
    fig = punnett(fig) if fig.get("kind") == "punnett" else fig
    if fig.get("kind") == "table":
        head = "".join(f"<th>{escape(str(c))}</th>" for c in fig.get("head", []))
        rows = "".join("<tr>" + "".join(f"<td>{escape(str(c))}</td>" for c in r) + "</tr>" for r in fig.get("rows", []))
        return f"<table class='fig'><tr>{head}</tr>{rows}</table>"
    W, H, sh = _shapes(fig)
    o = [f"<svg class='fig' viewBox='0 0 {W:.0f} {H:.0f}' width='{W:.0f}' height='{H:.0f}' "
         "xmlns='http://www.w3.org/2000/svg' font-family='Georgia,serif' stroke='#111' fill='none'>"]
    for s in sh:
        k = s[0]
        if k == "line":
            o.append(f"<line x1='{s[1]:.1f}' y1='{s[2]:.1f}' x2='{s[3]:.1f}' y2='{s[4]:.1f}' stroke-width='{s[5]}'/>")
        elif k == "poly":
            pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in s[1])
            o.append(f"<polyline points='{pts}' stroke-width='{s[2]}' fill='{s[3] or 'none'}'/>")
        elif k == "rect":
            o.append(f"<rect x='{s[1]:.1f}' y='{s[2]:.1f}' width='{s[3]:.1f}' height='{s[4]:.1f}' fill='{s[5]}'/>")
        elif k == "circ":
            o.append(f"<circle cx='{s[1]:.1f}' cy='{s[2]:.1f}' r='{s[3]:.1f}' fill='{s[4] or 'none'}'/>")
        elif k == "text":
            tr = f" transform='rotate(-90 {s[1]:.1f} {s[2]:.1f})'" if s[4] == "vert" else ""
            anc = "middle" if s[4] == "vert" else s[4]
            o.append(f"<text x='{s[1]:.1f}' y='{s[2]:.1f}' font-size='{s[5]}' text-anchor='{anc}' "
                     f"fill='#111' stroke='none'{tr}>{escape(str(s[3]))}</text>")
    return "".join(o) + "</svg>"


def tikz(fig, tex):
    """tex: the caller's LaTeX escaper."""
    fig = punnett(fig) if fig.get("kind") == "punnett" else fig
    if fig.get("kind") == "table":
        n = len(fig.get("head", [])) or len((fig.get("rows") or [[]])[0])
        o = [r"\par\smallskip\begin{center}\begin{tabular}{|" + "c|" * n + r"}\hline"]
        if fig.get("head"):
            o.append(" & ".join(r"\textbf{" + tex(str(c)) + "}" for c in fig["head"]) + r"\\\hline")
        o += [" & ".join(tex(str(c)) for c in r) + r"\\\hline" for r in fig.get("rows", [])]
        return "\n".join(o + [r"\end{tabular}\end{center}"])
    W, H, sh = _shapes(fig)
    u = 0.028  # cm per svg unit
    P = lambda x, y: f"({x * u:.2f},{(H - y) * u:.2f})"
    col = lambda c: "black" if c == "#111" else "gray!60" if c == "#999" else "white"
    o = [r"\par\smallskip\begin{center}\begin{tikzpicture}[line cap=round]"]
    for s in sh:
        k = s[0]
        if k == "line":
            o.append(f"\\draw[line width={s[5] * 0.6:.2f}pt] {P(s[1], s[2])} -- {P(s[3], s[4])};")
        elif k == "poly":
            path = " -- ".join(P(x, y) for x, y in s[1])
            o.append((f"\\filldraw[fill={col(s[3])}" if s[3] else "\\draw[") + f",line width={s[2] * 0.6:.2f}pt] {path};")
        elif k == "rect":
            o.append(f"\\filldraw[fill={col(s[5])}] {P(s[1], s[2] + s[4])} rectangle {P(s[1] + s[3], s[2])};")
        elif k == "circ":
            o.append((f"\\filldraw[fill={col(s[4])}]" if s[4] else "\\draw") + f" {P(s[1], s[2])} circle ({s[3] * u:.2f});")
        elif k == "text":
            anc = {"end": "east", "start": "west"}.get(s[4], "center")
            rot = ",rotate=90" if s[4] == "vert" else ""
            sz = r"\scriptsize" if s[5] <= 8 else r"\footnotesize"
            o.append(f"\\node[anchor={anc}{rot},inner sep=1pt] at {P(s[1], s[2] - s[5] * 0.35)} {{{sz} {tex(str(s[3]))}}};")
    return "\n".join(o + [r"\end{tikzpicture}\end{center}"])


def check(fig):
    """Return a problem string or ''."""
    k = fig.get("kind")
    if k == "punnett":
        try:
            fig, k = punnett(fig), "table"
        except Exception as e:  # noqa: BLE001
            return f"figure data broken: {e}"
    if k not in list(KINDS) + ["table"]:
        return f"unknown figure kind {k!r}"
    try:
        if k == "pedigree":
            ids = {m["id"] for m in fig.get("members", [])}
            for m in fig["members"]:
                for p in (m.get("parents") or []) + ([m["spouse"]] if m.get("spouse") else []):
                    if p not in ids:
                        return f"pedigree member {m['id']} points to missing {p}"
        if k == "flow":
            ids = {n["id"] for n in fig["nodes"]}
            lost = [e for a in fig["arrows"] for e in (a["from"], a["to"]) if e not in ids]
            if lost:
                return f"flow arrow points to missing {lost[0]}"
            if len({(n["col"], n["row"]) for n in fig["nodes"]}) < len(ids):
                return "two flow boxes share one place"
        if k == "tubes" and any(not 0 <= float(b["at"]) <= 1 for t in fig["tubes"] for b in t["bands"]):
            return "tube band position must be from 0 to 1"
        if k == "table" and fig.get("head"):
            if any(len(r) != len(fig["head"]) for r in fig.get("rows", [])):
                return "table row length differs from header"
        _shapes(fig) if k != "table" else None
    except Exception as e:  # noqa: BLE001
        return f"figure data broken: {e}"
    return ""
