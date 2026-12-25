"""Runs the chat tools the way a teacher's computer does: plain output, a folder with a space, made-up files."""
import json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(tempfile.mkdtemp(), "Test Teacher")
S = os.path.join(W, "paper-studio")
shutil.copytree(os.path.join(ROOT, "chat"), S)
for n in ("render.py", "figures.py", "sme_tools.py", "find_video.py", "lessons.md", "sme-jobs.md", "question-craft.md"):
    with open(os.path.join(S, n), "rb") as one, open(os.path.join(ROOT, "skill", "bio-paper", n), "rb") as two:
        assert one.read().replace(b"\r\n", b"\n") == two.read().replace(b"\r\n", b"\n"), f"{n} differs between the chat version and the app"
ENV = {k: v for k, v in os.environ.items() if k not in ("PYTHONIOENCODING", "PYTHONUTF8")}


def run(tool, *args, want=()):
    r = subprocess.run([sys.executable, os.path.join(S, tool), *args], capture_output=True, cwd=W, env=ENV, timeout=600)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    for w in want:
        assert w in out, f"{tool} {args}: no {w!r} in:\n{out}"
    assert "Traceback" not in out, out
    print("ok", tool, args[0] if args else "")
    return out


def put(name, text):
    with open(os.path.join(W, name), "w", encoding="utf-8") as f:
        f.write(text if isinstance(text, str) else json.dumps(text))


qs = [{"type": "MCQ", "marks": 4, "q": f"Question about topic {n}: CO₂ and H⁺, 5′→3′, α?", "options": ["one", "two", "three", "four"], "answer": "ABCD"[n % 4], "solution": "Reason."} for n in range(1, 7)]
qs[0]["figure"] = {"kind": "tubes", "tubes": [{"name": "Round 1", "bands": [{"at": 0.5, "name": "15N/14N"}]}]}
qs[1]["figure"] = {"kind": "gel", "lanes": [{"name": "Ladder", "bands": [1000, 500]}, {"name": "1", "bands": [500]}]}
qs[2]["figure"] = {"kind": "flow", "nodes": [{"id": "a", "name": "TSH", "col": 0, "row": 0}, {"id": "b", "name": "Thyroid", "col": 1, "row": 0}], "arrows": [{"from": "a", "to": "b"}]}
qs[3]["figure"] = {"kind": "punnett", "parents": ["Aa", "aa"]}
qs[4]["figure"] = {"kind": "cladogram", "tree": ["Shark", ["Frog", "Bird"]]}
qs[5]["figure"] = {"kind": "pyramid", "levels": [{"name": "Producers", "value": 100}, {"name": "Herbivores", "value": 10}]}
put("p.json", {"title": "Test", "exam": "IAT", "type": "DPP", "level": "Mixed", "sections": [{"name": "A", "questions": qs}]})
run("render.py", "p.json", "--format=tex", want=["0 warning"])
run("sme_tools.py", "word", "p.json", want=["WORD:"])
run("sme_tools.py", "bank", "p.json", want=["6 added"])
run("sme_tools.py", "bank", "p.json", want=["0 added"])
put("c.json", {"title": "Cards", "cards": [["CO₂?", "Gas"]]})
run("sme_tools.py", "cards", "c.json", want=["CARDS:"])
put("paper.txt", "\n".join(f"{n}. Question {n} on CO₂ and topic{n}?\n(A) one\n(B) two\n(C) three\n(D) four" for n in range(1, 31)))
put("sol.txt", "\n".join(f"{n}. Answer: ({'ABCD'[(n + (n == 7)) % 4]}) Because." for n in range(1, 31)))
put("key.csv", "Q,Key\n" + "\n".join(f"{n},{'ABCD'[n % 4]}" for n in range(1, 31)))
run("sme_tools.py", "intake", "paper.txt", "sol.txt", "key.csv", want=["30 questions", "Q7 (key D, solution A)", "MATCHED"])
run("sme_tools.py", "done", "matched.json", "1-15", "Q7: solution → A, CO₂", want=["15 of 30", "Next: Q16"])
run("sme_tools.py", "done", "matched.json", want=["CO₂"])
run("sme_tools.py", "repeats", "paper.txt", "paper.txt", want=["REPEAT"])
put("bad.tex", "Affinity for CO₂\n\\begin{enumerate}\n\\item $x\n")
run("sme_tools.py", "latex", "bad.tex", want=["never closed", "'₂' typed"])
skill = open(os.path.join(S, "SKILL.md"), encoding="utf-8").read()
a = skill.index("```latex\n\\begin{center}") + 9
put("count.tex", skill[a:skill.index("```", a)])
for f in ("count.tex", "p.tex"):
    out = run("sme_tools.py", "latex", f)
    if "NOT COMPILED YET" in out:
        out = run("sme_tools.py", "latex", f)
    assert out.startswith("COMPILES") and "above to fix" not in out, out
run("place.py", "NCERT XI Ch 10", "no chapters are here", want=["not in the NCERT text"])
put("paper-studio/chat-version.txt", "0")
out = run("update.py")
assert out.startswith(("UPDATED", "KEPT")), out
print("ALL PASSED")
