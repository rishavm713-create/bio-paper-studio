---
name: paper-studio
description: Make mock test papers and DPPs (daily practice problems) for any exam with a profile in references/exams/ (today IAT, NEST, IIT JAM, NEET), with answer key and solutions, as a print-ready PDF. Use when asked for a bio mock test, test paper, DPP, practice sheet or question paper for these exams, to change a paper it made (pass its path and the change in the user's words, so the preference is learned), or to proofread or check a question paper for wrong keys, several correct answers or concept errors. Runs in the background and cannot ask questions or see the chat, so pass everything as arguments: for a new paper the exam, Mock or DPP, level, number of questions, chapters and file format (ask the user first for exam, type or chapters if missing); for proofreading the full path of the paper, its key and any figures. If the user pasted the paper or key into the chat, first save the WHOLE paste, word for word, to a file and pass that path; never pass a shortened copy, and whether to report major errors only.
context: fork
agent: general-purpose
---

# Bio Paper: mock tests and DPPs

Makes a biology paper for one of four exams. Output: a PDF (and HTML) with the paper, then the answer key, then solutions.

## 1. Choices

This skill runs in the background, where AskUserQuestion is not available. Never wait for an answer: use the choices in the request below and fill gaps with defaults (Mock, Mixed, exam count, PDF; for a DPP without chapters, the exam's highest-weightage chapters). Say in the reply which defaults you used. If the exam is missing for a new paper, or the file for a proofread, stop and reply with the one thing that is missing.

## 1b. Use the engine first (Claude Code only)

If `app/cli.py` exists in this skill's folder and you can run commands, do not write or solve the paper yourself. The engine uses parallel writers or proofreaders, a separate blind solver that never sees the key, and a reviewer. (If your prompt came from Bio Paper Studio itself, you are already inside the engine: skip this section.)

```bash
python3 ~/.claude/skills/paper-studio/app/cli.py generate --exam "IAT" --type Mock --level Mixed --count 15 --format pdf
python3 ~/.claude/skills/paper-studio/app/cli.py generate --exam "NEET" --type DPP --level Hard --count 20 --chapters "Chapter one; Chapter two" --format both --student
python3 ~/.claude/skills/paper-studio/app/cli.py proofread --file "/full/path/paper.pdf" --notes "look hard at Q5" --video "/full/path/or/https-link"
python3 ~/.claude/skills/paper-studio/app/cli.py wait JOB
python3 ~/.claude/skills/paper-studio/app/cli.py revise --file "/full/path/finished paper.pdf" --change "make the solutions shorter"
python3 ~/.claude/skills/paper-studio/app/cli.py prefer "Keep solutions to two lines"
python3 ~/.claude/skills/paper-studio/app/cli.py learned
```

`generate`, `proofread` and `revise` print `JOB <id>` and return at once. Then run `wait <id>` with a 600000 ms timeout, and again for as long as it prints `STATUS running`. `--student` also makes the copy without answers. `--source` takes the teacher's own chapter file, `--notes` any extra request or proofreading instruction, in the user's words. If the answer key or the solutions are separate files (Word, Excel or PDF), give them all to `--file`, the paper first.

When the user wants a finished paper changed, use `revise`: it makes a new file, solves it again, and remembers the general rule behind the change, so the next paper starts that way. If you make a change yourself, or the user states a lasting taste about papers or reports, save it once with `prefer` as one general sentence. Do not save one-off changes such as replacing a single question.

If the user asks what the app has learned, or for the learning report, run `learned` and reply with the report and its FILE path. The engine already uses what it learned: earlier questions are not repeated and earlier mistakes are avoided.

When it prints `STATUS done`: for a paper, reply as in section 7 with the FILE paths. For a proofread, read the report file and reply with its table. It ranks the errors as Critical, Serious or Moderate, and reports major errors only (wrong keys, several or no correct options, wrong concepts); add `--full` only when the user asks for spelling, format or repeats. `--video` also checks a video solution. If the report says video checking needs a setup, tell the user it installs free tools and a speech model of about 500 MB, and run `cli.py video-setup` after they agree. Never add errors the final reader cleared. If it prints `NOT SIGNED IN` or cannot start, do the work yourself with the sections below and say in the reply that the separate second solver was not used.

## 1c. Without the engine

Only if AskUserQuestion is available, show the picker first: call it once with these four questions, so the user picks by clicking. Skip only a question the user already answered in their message. If the request comes from Bio Paper Studio (all choices given), skip the picker entirely and never ask questions.

1. header "Exam", question "Which exam is this paper for?": options IAT, NEST, IIT JAM, NEET (any other exam with a file in `references/exams/`, can be typed)
2. header "Type", question "Mock test or DPP?": options "Mock" (full exam pattern), "DPP" (chapter practice)
3. header "Level", question "What difficulty level?": options Easy, Medium, Hard, Mixed (Mixed = 30% easy, 50% medium, 20% hard)
4. header "Questions", question "How many questions?": options "Exam count (Recommended)" (IAT 15, NEST 20, IIT JAM 50, NEET 90; for a DPP, 15), "10", "30", "50". The user can type any other number with "Other".

Then ask a second AskUserQuestion:
- header "Format", question "Which file do you want?": options "PDF (Recommended)", "LaTeX (.tex)" (to edit in Overleaf), "Both", "Student copy" (PDF without answers; also makes the teacher copy). Pass it to render.py as `--format=pdf`, `--format=tex`, `--format=both`, or a second run with `--no-key`.
- Only if DPP: header "Chapters", question "Which chapter(s)?", offering 3–4 likely chapters for that exam and letting them type others. For a Mock, cover the whole syllabus, weighted the way the real exam is.

## 2. Exam patterns (biology part only)

These are defaults. If the user gives a different count or marking, use theirs.

| Exam | Mock Qs | Question types | Marking | Time |
|---|---|---|---|---|
| IAT (IISER) | 15 | Single-correct MCQ, 4 options | +4 / −1 | 45 min |
| NEST | 20 | Mostly single-correct MCQ, a few multiple-correct | Single +3 / −1; multiple +4, no negative | 50 min |
| IIT JAM (Biotech) | 50 | Sec A MCQ 25 (8 × 1 mark, 17 × 2 marks); Sec B MSQ 8 (2 marks); Sec C NAT 17 (8 × 1, 9 × 2) | MCQ −1/3 for 1-mark, −2/3 for 2-mark; MSQ and NAT no negative, no partial marks | 150 min |
| NEET | 90 | Single-correct MCQ, 4 options. Botany 45 + Zoology 45 | +4 / −1 | 90 min |

Syllabus and style:
- **NEET**: NCERT Class 11 and 12 biology, word for word NCERT facts. Include assertion-reason, statement I/II, match-the-column and "how many of the following are correct" items, as recent NEET papers do.
- **IAT**: NCERT 11–12 level, but conceptual and application-based, with some data and experiment questions.
- **NEST**: NCERT 11–12 plus reasoning. Passage- or experiment-based questions, some graph reading.
- **IIT JAM Biotech**: biology at Class 12 and BSc level: cell and molecular biology, biochemistry, genetics, microbiology, immunology and basic biotechnology. NAT questions need a numeric answer (for example genetics ratios, enzyme kinetics or dilution).

Other exams: each `references/exams/<exam>.json` holds that exam's sections, question types, counts, marking, time, style, weightage, difficulty and sources, and lists its subjects; each `references/subjects/<subject>/subject.json` lists the chapters and where the textbook text is. For an exam not in the table above, use its profile file the same way.

For a DPP, use the chosen exam's question types and marking, but only the chosen chapters.

## 2b. References (use them)

`references/ncert/` holds NCERT Biology 2026-27 chapters and `references/papers/` past papers (IIT JAM BT 2012-2026, NEST 2017-2026, IAT 2025-2026), downloaded from the official sites by `references/get_references.py`. Each is a `.md` text file, or a `.pdf` of the same name when the text could not be extracted (read the PDF then). `references/sources.json` lists every file and its official URL. Before writing, read the NCERT chapter text and skim 1-2 past papers of that exam for style. Never copy a past question word for word. IAT and NEST keys say option (a)/A for every question: that is the official convention (options were shuffled in the real exam).

Exam profiles in `references/profiles/` (iat, nest, jam; neet when present) give each exam's topic weightage, styles, traps and a 1-5 difficulty rubric, backtested on the 2026 papers. Read the profile before writing and tag each question `"difficulty": 1-5`. If the teacher gives her own NCERT chapter file, it is the source of truth: follow it over every other reference.

## 3. Writing rules

- Every question must have exactly one correct key (MSQ: one or more), checked against NCERT or a standard text. Never invent facts. If unsure, drop the question and write a different one.
- No repeated questions or near-duplicates inside one paper. Spread questions across subtopics.
- Wrong options must be plausible (common student mistakes), never silly.
- The correct option's position must be spread evenly over A, B, C and D.
- Each solution is 1–3 lines: why the right answer is right, and the key fact. For NEET, add the NCERT class and chapter.
- Figures: never draw or describe pictures freehand. When a question needs one (pedigree, enzyme or growth graph, bar data, plasmid map, data table), add `"figure"` with data only, and `render.py` draws it the same way in the PDF and the LaTeX (TikZ). Kinds and fields are listed at the top of `figures.py`:
  - `{"kind": "pedigree", "members": [{"id": "I-1", "sex": "M", "affected": false, "carrier": true, "spouse": "I-2"}, {"id": "II-1", "sex": "F", "affected": true, "parents": ["I-1", "I-2"]}]}`. List spouses next to each other.
  - `{"kind": "graph", "x": "[S] (mM)", "y": "v", "series": [{"name": "no inhibitor", "points": [[0, 0], [2, 5]]}]}`, `{"kind": "bar", "labels": [...], "values": [...]}`
  - `{"kind": "plasmid", "name": "pBR322", "size": 4361, "features": [{"name": "ampR", "start": 3293, "end": 4153}], "sites": [{"name": "PstI", "pos": 3609}]}`
  - `{"kind": "table", "head": [...], "rows": [[...]]}`
  Work out the answer from the same numbers you put in the figure, so figure and key agree. Use real map positions for named plasmids. For anything else (cell parts, organs), describe it in words.

## 4. Build the file

On Windows use `py -3` (or `python`) wherever a command below says `python3`.

Write the questions as JSON at `~/BioPapers/<exam>-<mock|dpp>-<topic>-<YYYY-MM-DD>.json`:

```json
{
  "title": "NEET Biology DPP: Cell Cycle",
  "exam": "NEET", "type": "DPP", "level": "Mixed",
  "time": "20 min",
  "marking": "+4 for correct, −1 for wrong, 0 for unattempted",
  "instructions": ["All questions are compulsory.", "Choose one correct option."],
  "sections": [
    {
      "name": "Section A",
      "questions": [
        {"type": "MCQ", "marks": 4, "q": "Question text", "options": ["a", "b", "c", "d"], "answer": "B", "solution": "Why B."},
        {"type": "MSQ", "marks": 2, "q": "...", "options": ["a", "b", "c", "d"], "answer": "A, C", "solution": "..."},
        {"type": "NAT", "marks": 1, "q": "...", "answer": "0.25", "solution": "..."}
      ]
    }
  ]
}
```

A `q` may contain line breaks (`\n`) for statements or match-the-column lists. Then run:

```bash
python3 ~/.claude/skills/paper-studio/render.py ~/BioPapers/<file>.json
```

It writes the `.html` and `.pdf` next to the JSON. In claude.ai (no `~`, no Chrome): write the JSON in the working folder, run `render.py` from this skill's folder, and if it says WeasyPrint is missing run `pip install weasyprint` first; if that fails, make the PDF with the pdf skill (reportlab). Always offer the `.tex` too. Add `--no-key` for a student copy without the answer key and solutions.

Before rendering, proofread your own paper with the checklist in section 6. `render.py` also runs automatic checks and prints `WARN` lines: fix every warning and run it again before replying.

## 6. Proofread mode (her own papers)

Use this when she gives a paper she made (PDF, Word, image or pasted text) and asks to proofread, check or verify it. Do not rewrite her paper. Report problems only.

**How to check every question**

1. **Think first.** What does it test, and how is it solved? Work it out yourself from the question alone, step by step, and mark every option true or false. Use your own knowledge of biology: do not wait for a book to tell you.
2. **Prove it.** If NCERT covers the point, find the lines in `references/ncert/`. If it does not, that is normal: never force an NCERT line onto it, and never call it right or wrong because NCERT is silent. Find where it comes from (`references/papers/`, then a web search for the concept or the named experiment, never the whole question): a past paper, a standard textbook, the original study. See how it is solved there, then solve this one with its own numbers and wording. Coaching sites and forums are only hints.
3. **Then compare with the key.** If you differ, list what you assumed that is not printed, such as the order of sites on a map, the strand, the parent or the units, and try the other natural readings. If one natural reading fits every word and gives only the key, the question is fine.
4. **Judge four things apart: the question, the key, the printed solution, the video.** Each can be right or wrong on its own. A right final answer does not make the solution right, and a wrong solution does not make the question wrong.

Do the whole paper in one pass, then open all the sources together in parallel. Search the web only when the answer rests on an outside fact or you and the key differ. If something is still open after a second search, write "Needs your eye" and send the rest.

**The key, a solution, a video, "my teacher said so" and the user's own idea or assumption are claims, not proof.** Any of them can be wrong, and so can your first answer. Work out the answer yourself before you read theirs, then test theirs against it. When the user suggests a change ("if we write EcoRI instead of BamHI, it works"), put it into the question and solve it again before you say yes or no, and say what the answer becomes. Never open with "you're right" and then look for reasons.

When the user sends a solution, work through it line by line before you say anything about it: is each step true, does each step follow from the one before, does it use the same map, numbers and order all the way, and does it really end at the key? Say "correct" only if every step passes. If the answer is right but a step is wrong, say exactly that and name the step. If the solution contradicts itself, say so, even when the user believes it is right. It may show which reading the author meant; it never settles whether that reading is true. Do not change your view because a solution arrived; change it only for a reason you can state, and state it.

**Read each question the way the exam means it**

- "Best", "most likely" and "most" ask for the strongest option. A weaker option that is partly true is not a second correct answer. Directly, in the long run, only, always, never, NOT: decide what each word rules out before you judge the options.
- Hypothetical organisms, drugs and experiments are allowed. Judge only whether the question hangs together and tests its concept.
- For an IAT mock, judge as a good Class 12 aspirant would. A college-level exception or a clever reading is not an error. If the question itself goes beyond that, judge it at its own level.
- If a figure or the key is missing, say so once and check the rest. Text broken by copying is not an error.
- Before you report, try to defend the paper. If the defence holds, leave it out.

Report only wrong keys, two or more correct options, no correct option, wrong concepts, and printed solutions with a wrong step. Leave out spelling, wording, format, tags, repeats and balance unless the user asks for a full check or the slip changes the answer.

**Rank each one, as a typical well-prepared aspirant would see it**

- **Critical**: the key is wrong, or no option is correct.
- **Serious**: a well-prepared student can defend a second option.
- **Moderate**: the key is right, but there is a valid challenge few students would raise, or only the printed solution is wrong.
- **Edge case**: wrong only under an unusual reading. Not an error.

**Two kinds of finding.** A finding that anyone can check from the printed words (a wrong sum, a wrong ratio, a false statement, two options that say the same thing) is safe to report. A finding that rests on how you read a word, or on something you assumed, is the kind that turns out wrong: report it only if you can point to the printed words that make the second option true for an ordinary student. If a word in the question already settles it ("natural", "in the long run", "directly"), leave it out.

**Keep the key and change as little as possible.** The videos and solutions already exist, so give the fewest word swaps that make the user's key the only correct answer: "old words" → "new words", ready to paste. Prefer changing one option. Then add "or change the key to C". Offer only the key change when no honest wording keeps the key. Put the new wording into the question and solve it once more before you offer it.

**The reply**

First a small table, most serious first: Q | Level | Problem | Smallest change | Answer (your key ✓ or ✗). "Problem" starts with the kind of error in two or three words, then the point: "Wrong key: only 9/16 show both dominant traits", "Two correct options: A also fits, because ...". One change per question, the best one, not a choice of several.

Then, for every row, **one paragraph in plain words**, so the user understands it at the first reading. Write it as you would say it to a colleague with no time, in 4 to 6 short sentences, in this order: what is right in the question; the one problem; what a student could say, in quotes; the change and why it works; what stays the same. No bullet points, no second table, no symbols where a word will do, and explain any term that the point turns on. Like this:

> In Q7, the numbers and the options are fine. The problem is the words "after meiosis I". In meiosis I only the paired chromosomes separate, and each chromosome still has its two copies, so a cell has 10 chromosomes but 20 pg of DNA, not 10 pg. A student who marks B can fairly say, "My answer is correct." If you change "meiosis I" to "meiosis II", the two copies have separated too, and only A is correct. Your key, options and video stay the same.

**Explain the biology, not the book.** The paragraph says what really happens in the cell or the experiment and why that makes an option right or wrong. "NCERT says so" is never the reason: NCERT goes only in the source line, and "NCERT covers this but not that" is never written as a reason. If you cannot say in one plain sentence what is wrong, you have not understood it yet: solve it again, or leave it out.

Then the changed lines in one LaTeX block, complete and ready to paste, each under a comment such as `% Q4, option A`, in standard LaTeX with no extra packages (`$p\mathrm{CO_2}$`, `$\mathrm{H^+}$`, `\textit{E. coli}`), or `\ce{}` if the user uses it.

Then these lines, only if there is something to say: "No major error: Q1, Q3, ..."; "Outside NCERT: Q7, key holds, source ..."; "Edge cases, fine to leave: Q15"; "Not checked: ..."; the difficulty count and the videos, both below.

**Level count, with every mock, without being asked.** After the LaTeX lines give this table, filled for Biology only, counted from the level tags in the paper (h Easy, Mod, Hard). Leave the other subjects blank. If the paper has no tags, use the rubric in `references/profiles/` and say "my estimate". The three numbers must add up to the number of questions. Below it, list the question numbers for each level in one line.

```latex
\begin{center}
\renewcommand{\arraystretch}{1.4}
\begin{tabular}{|l|>{\centering\arraybackslash}p{2.4cm}|>{\centering\arraybackslash}p{2.4cm}|>{\centering\arraybackslash}p{2.4cm}|}
\hline
\rowcolor[gray]{0.90}
\textbf{Subject} & \textbf{Easy} & \textbf{Moderate} & \textbf{Hard} \\ \hline
\textbf{Biology}     & 0 & 0 & 0 \\ \hline
\textbf{Chemistry}   &   &   &   \\ \hline
\textbf{Mathematics} &   &   &   \\ \hline
\textbf{Physics}     &   &   &   \\ \hline
\end{tabular}
\end{center}
```

It needs `\usepackage[table]{xcolor}` and `array`, which their file already has.

If the user says they do not understand, do not add detail and do not send another table: say the same thing again in one shorter, simpler paragraph.

End each paragraph with one short line, "Source: ...", the place that proves it. For NCERT, run `python3 ~/.claude/skills/paper-studio/app/cli.py ncert --source "NCERT XI Ch 14" --line "6 to 14 words copied from the chapter"` and give the page, section and link it prints. For anything else, give the book, past paper or page with a link you opened. If NCERT does not cover it, write the real source, not "NCERT silent".

If `references/ncert/` has no chapters (this happens in cloud chats), run `references/get_references.py --ncert` first, then check. Only if that fails, say in one line that NCERT could not be checked.

When the user asks for the proof or the NCERT paragraph, begin with the answer: class, chapter, section and page, then what the paragraph says in two or three plain sentences, one short key line, how it settles the question, and the link that opens the full paragraph on its page. Do not open with a disclaimer or with what you cannot do. If a step is your own inference and not in NCERT, say so in a few words.

When the user asks for a rewritten question or solution, give only that, ready to paste, in LaTeX with no extra packages. **A solution is one paragraph**: first the line `\textbf{Correct answer: (C)}`, then a paragraph that explains the idea and the method, why the key is right, and in the same flow why each other option is wrong, naming it as (A), (B), (D). No bullet points unless they ask. Match the new wording if the question was changed. If the user pastes their own edited question, compare it word by word with what was agreed, correct slips such as a missing word, and name the correction in a comment line.

**Videos, only for Critical and Serious errors.** Give none for Moderate errors or when there are no errors, unless the user asks. For the Critical and Serious errors that stay in the table, run `python3 find_video.py "topic 1" "topic 2"` once with all topics together (4 to 7 plain words each, the concept and not the question). Below the table add one line for each of those errors: "Q13 videos: short: [title, channel, length](link) · long: [title, channel, length](link)". Use only links the script prints, or links from a web search in this chat that you confirmed open. Never write a link from memory. If one is missing, write "none found". Drop a video whose title does not fit the point. The videos are for understanding only: the source is the proof, and you have not watched them. If the search fails once, send the table without them.

**Before every table, new question or solution, silently:** solve each question a second time in another way, starting from the options and trying to prove each one right, to catch what the first pass missed. Calculate with Python, not in your head. Check that the line you quote really says what you claim. Test your own change. Count that every question is in exactly one list. Remove a row you would not stand by if the user pushed back. Drop a wrong-key row only when the second solve agrees with the key.

**One view per question.** What you say about a question stays the same in the table, in later replies and in the sheet, whether or not the user made the change. Change it only for a new fact, and say which one. If they leave out a Critical or Serious one, add one line: "Q2 still has the problem from the table; tell me if you want to keep it as it is."

### When the user disagrees

The user is not right just because they said it, and neither are you. Solve the question again with its source open, then say "You're right:" and what settled it, or "I still think this needs a change:" with the reason and source, or "It can be argued both ways:". Answer in one plain paragraph that starts with the verdict and speaks to their exact point: no table, no second version of the question. Save the general rule behind a real correction with `cli.py prefer "..."`, never the question itself.

## 6b. Other jobs of a subject expert

The files named here are in this skill's folder. Doubts, key challenges, tags, repeats, notes, flashcards, Word files, LaTeX errors, diagrams, scans, student results, progress updates and questions from the user's own material: read the matching part of `sme-jobs.md` and use `sme_tools.py`. "Make this trickier": `question-craft.md`, part 5. Do what was asked and nothing extra.

## 7. Reply

The reply is all the user sees, so send only the finished result: no steps, no working, no question text.

Give the PDF path and a one-line summary (exam, type, level, number of questions, chapters, total marks). Send the PDF with SendUserFile if available.

## 8. Bio Paper Studio (the app)

A clickable interface: double-click `Bio Paper Studio.command` on the Desktop, or run `python3 ~/.claude/skills/paper-studio/app/server.py`. It opens http://127.0.0.1:8765 where she picks exam, type, difficulty, number of questions, chapters and file type, or uploads a paper to proofread. It runs Claude Code headless (`claude -p`, Sonnet) with this skill and lists finished papers from `~/BioPapers`.
It is locked with a PIN set on first open (stored hashed in `~/.config/bio-paper/pin`); it listens only on 127.0.0.1, so no other device can reach it, and `~/BioPapers` is readable only by her macOS user. Forgot PIN: delete that file and set a new one.
