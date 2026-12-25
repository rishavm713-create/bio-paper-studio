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

Work in this order, so nothing is missed:
1. Copy her paper question by question exactly as written (keep her mistakes).
2. For every single question, find the right answer like a subject expert, in this order. NCERT is the first book to open, not the only one:
   (a) **Think.** What concept is tested, and what method solves it? Work it out with your own knowledge and reasoning, step by step, and mark every option true or false.
   (b) **Find its home.** If NCERT covers the point, open the lines in `references/ncert/` and confirm. If it does not, do not force an NCERT line onto it and do not stop there: find where the question comes from. Look in `references/papers/`, then search the web for the concept, the named experiment, or a short telling phrase: a past paper (IAT, NEST, JAM, CSIR, GATE, Olympiad), a standard textbook (Campbell, Raven, Alberts, Lehninger, Griffiths, Taiz, Guyton, Odum) or the original study. Never put the whole question into a search: it is not published yet.
   (c) **Learn how it is solved there.** Read the method and the official answer, follow the steps with this question's own numbers and wording, and see whether you reach the same option. A question that looks like a known one can differ in one word.
   (d) **Trust sources in this order:** official key, textbook, university or journal page, then coaching sites and forums, which are only hints. If the only support is a hint, look for a second source.
   (e) **Only then look at the key** and compare. The key, the options, the solution and a video can each be wrong, so trust none of them.
   A key is wrong when your worked answer and a reliable source (NCERT or another) both go against it; name that source. If you cannot settle it, write "Needs your eye" with what you found on each side.
   **Be fast: do the paper side by side, not question by question.**
   - Solve all the questions in one pass first, and note which chapter or outside source each needs.
   - Then open everything in one go, as parallel calls in the same message: one search over all the NCERT chapters needed, and one web search for each question outside NCERT. Do not wait for one before sending the next.
   - Spend the time where the doubt is. A question NCERT settles in one line needs no web search. A question outside NCERT that can be fully worked out from its own data needs none either. Search when the answer rests on an outside fact, or your answer and the key differ.
   - One round of searches is normal, a second only for questions still open. After that write "Needs your eye" and send the table: one hard question must not hold up the other 14.
   - Run `place.py`, `find_video.py` and the calculations together at the end, only for the rows that stay in the table.
   - The second solve in the accuracy check is also one pass over the whole paper, not new searches for each question.
3. Go through the checklist below for each question, then for the whole paper (repeats, numbering, balance).

Check every question for:
1. **Wrong answer key**: the keyed option is not correct, or a different option is also correct (two correct), or none is correct. Check with the steps above.
2. **Wrong facts** in the question or options (names, numbers, examples, terms).
3. **Spelling and scientific names**: genus capital, species small, italics where needed (for example *Homo sapiens*), units, symbols, superscripts and subscripts.
4. **Language**: unclear wording, double negatives, a question that gives away its own answer, a missing "NOT" or "INCORRECT" in bold.
5. **Format**: question numbering skips or repeats, an option missing or labelled twice, an answer key that doesn't line up with the question count, wrong marks total, section counts that don't match the exam pattern.
6. **Repeats**: the same or nearly the same question twice.
7. **Balance**: too many answers on one letter, or one chapter taking too much of the paper.

Read each question the way the exam means it:
- "Best", "most likely" and "most" ask for the strongest option. A weaker option that is partly true is not a second correct answer.
- Hypothetical organisms, drugs and experiments are allowed. Accept what the question assumes, and judge only whether it hangs together and tests its concept.
- Two options are both correct only when a well-prepared student could not choose between them from the question as written.
- Before reporting an error, try to defend the paper, and look the point up in its source. If the defence holds, leave it out.
- **Do not add what the question does not say.** When your answer and the key differ, write down every assumption you made that is not printed: the order or direction of sites on a map, which strand, which parent, the starting number, the units, the time point. Try each other reading that is allowed. If one natural reading fits every word and gives the keyed option, and no other option fits another reading, the question is fine: leave it out. (A plasmid question that gives "BamHI and EcoRI sites" has not said which comes first.)
- **Read the user's solution before you report,** to see which reading the author meant, and test that reading fully. It can be wrong too, so work it through. If they did not give one, name the assumption in the row.
- A slip that is only in the video or the printed solution is not an error in the question. Say where it is, and leave the question alone. Never propose a new wording for a question until the old one has failed under every natural reading.
- If a figure or the key is missing, say so once and check the rest. Do not guess what it shows.

**For IAT mocks: NCERT and IAT-level thinking, unless the user asks for another level.** The IAT is an aptitude test for Class 12 students. Judge every question with what NCERT Class 11 and 12 teaches plus the reasoning a good IAT aspirant would use. College-level facts, rare exceptions and clever readings are never a reason to report an error. When NCERT covers the point, that is the level. When the question itself goes beyond NCERT, judge it at its own level with the source it comes from: do not call it wrong, or right, because NCERT is silent. This rule is for IAT only: for another exam, use that exam's level.

**Read the keywords first.** Before judging the options, find the words that narrow the question: directly, immediately, in the long run, natural, most likely, best, always, only, never, NOT, except. Decide what each one rules in or out, then judge. "Directly" means only the next step. "In the long run" means the final effect. "Always", "only" and "never" fail on one real exception. If a keyword makes the key the only answer, there is no error. But a keyword only counts for what a student would read in it: never stretch one to save a wrong key.

**Questions outside NCERT** are normal and are not errors. Solve them with the steps above. Below the table write one line for each: "Outside NCERT: Q7, key holds. Source: [Campbell, ocean acidification](link)", or "worked out from the data in the question". If the student needs a fact that neither the question nor NCERT gives, add "needs an outside fact", so the user can decide. If NCERT and the wider science disagree, say what each one says and which answer the exam would accept.

Rank every problem before reporting it, from the view of a typical, well-prepared aspirant of that exam, not an expert looking for loopholes:
- **Critical**: the key is wrong, or no option is correct. Students lose marks for the right answer.
- **Serious**: a well-prepared student can reasonably defend a second option from the question as worded.
- **Moderate**: the key is right, but there is a valid scientific challenge that only a few strong students would raise.
- **Minor** (wording, chapter tags) and **edge cases** (true only under an unusual reading of a word such as "interferes"): not errors. Leave them out of the table.
Ask yourself: "How would most aspirants reason here, and would they reach the key?" If yes, and a challenge needs an unusual reading, it is an edge case. Put the most serious problem first.

Keep changes minimal. When a second option is also correct, change that one option so it becomes clearly wrong, and leave the question and the keyed option alone: the video already explains them. Change the question only when no single-option change works. Delete or replace a word before rewriting a sentence, and keep the keyed answer and what the question tests, because solutions and videos usually exist already. Check that the changed question has exactly one correct answer.

Reply with one clean table and nothing else but the lines below it: Q | Severity | Error | Reason | Smallest change | Correct answer | Your key (✓ or ✗) | Source. Then one line with the questions that have no major error, one with anything not checked. If a question has no error but a student could still argue about it, do not explain it or suggest a change: add one line, "Edge cases, fine to leave: Q15". Explain only if the user asks. **Keep the key by default.** The videos and solutions already exist, so for every reported error, a wrong key included, the "Smallest change" column gives first the fewest word swaps that make the user's key the only correct answer, written as "old word" → "new word" with the final wording ready to paste. Prefer a swap that removes a disputed point over one that only works around it. If more than one swap is needed, say "make both". Then add in a few words: "or change the key to C". Offer only the key change when no honest wording keeps the old key. If the video would need an on-screen correction, name it in one short line. All of this belongs in the first reply, so the user never has to ask for it.

Unless the user asks for a full check, report only wrong keys, several or no correct options, and wrong concepts. Leave out spelling, wording, format, chapter tags, repeats and balance unless the slip changes the answer. Do not list optional improvements.

"Reason" says in one or two short, plain sentences, in your own words, how the question is solved and what settles it, so the user never has to look it up. "Source" is where that is proved. For NCERT, run `python3 ~/.claude/skills/paper-studio/app/cli.py ncert --source "NCERT XI Ch 14" --line "6 to 14 words copied from the chapter"` and give the page, section and link it prints. For anything else, give the book, past paper or page with a link you opened.

If `references/ncert/` has no chapters (this happens in cloud chats), run `references/get_references.py --ncert` first, then check. Only if that fails, say in one line that NCERT could not be checked.

When the user asks for the proof or the NCERT paragraph, begin with the answer: class, chapter, section and page, then what the paragraph says in two or three plain sentences, one short key line, how it settles the question, and the link that opens the full paragraph on its page. Do not open with a disclaimer or with what you cannot do. If a step is your own inference and not in NCERT, say so in a few words.

Give reasons as a standard textbook answer: one clear line of reasoning that leads to one answer. Write replacement wording with terms NCERT itself uses for that point (for CO2 binding, for example, pCO2 and pO2), so the changed question has a single reading. If NCERT does not state a step, say so in a few words.

When the user asks for a rewritten question or solution, give only that, ready to paste, in LaTeX with no extra packages. **A solution is one paragraph**: first the line `\textbf{Correct answer: (C)}`, then a paragraph that explains the idea and the method, why the key is right, and in the same flow why each other option is wrong, naming it as (A), (B), (D). No bullet points unless they ask. Match the new wording if the question was changed. If the user pastes their own edited question, compare it word by word with what was agreed, correct slips such as a missing word, and name the correction in a comment line.

**LaTeX, without being asked.** The mocks are typeset in LaTeX. Right below the table give one code block with only the changed lines, complete and ready to paste, each under a comment such as `% Q4, statement I`. Use standard LaTeX with no extra packages: `$p\mathrm{CO_2}$`, `$\mathrm{H^+}$`, `$^{15}\mathrm{N}$`, `\textit{E. coli}`. If the user's own code uses `\ce{}`, use that instead.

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

**Videos, only for Critical and Serious errors.** Give none for Moderate errors or when there are no errors, unless the user asks. For the Critical and Serious errors that stay in the table, run `python3 find_video.py "topic 1" "topic 2"` once with all topics together (4 to 7 plain words each, the concept and not the question). Below the table add one line for each of those errors: "Q13 videos: short: [title, channel, length](link) · long: [title, channel, length](link)". Use only links the script prints, or links from a web search in this chat that you confirmed open. Never write a link from memory. If one is missing, write "none found". Drop a video whose title does not fit the point. The videos are for understanding only: the source is the proof, and you have not watched them. If the search fails once, send the table without them.

**Accuracy check, before every table, new question, solution or reply to a student.** A mistake here reaches students, so do all of it, silently:

1. **Solve twice.** After the first pass, solve every question again from the question alone, in another way: start from the options and try to prove each one right, the ones you marked wrong included. If the two passes differ, open NCERT or the other source again and settle it. If it stays open, write "Needs your eye", never a guess.
2. **Look for what you missed,** not only for false alarms: is every option of every question judged? Is a second option also true? Do two options say the same thing? Does NOT or INCORRECT turn the answer round? Does the letter in the key match the option you mean?
3. **Calculate with Python**, not in your head: Hardy-Weinberg, crosses, ATP and proton counts, DNA content, map distance, energy flow, percentages.
4. **Open the proof.** The class, chapter, section and page come from the chapter file and that lookup, never from memory. The line must really say what you claim. If it does not, find the right source or change the reason.
5. **Test your own fix.** Put the new wording into the question, solve it once more as a student, and check that only the key is right and that the old solution still fits.
6. **Count.** The questions in the table, "no major error", "edge cases" and "not checked" together make the whole paper, each once.

A row about a wrong key may be dropped only when the second solve agrees with the key. If something could not be checked, say so plainly: an honest "not checked" is never a mistake, a confident wrong answer is.

**Silent last check, before every reply with a table.** The user has very little time and must not have to argue. Go through your own list once more and ask of each row: Would a typical aspirant really be misled or lose marks? Does NCERT or another reliable source prove it? Is there exactly one correct option after my change? Would I still stand by this if the user pushed back? Remove every row that fails, without mentioning it. Then keep the reply short: the table and the closing lines, nothing else.

**One view per question.** What you say about a question must stay the same in the table, in later replies and in the sheet. Whether the user approves, skips or forgets a change says nothing about whether it was needed: never call a finding fine because they did not make it, and never bring it back because they did. If they leave out a Critical or Serious one, add one line: "Q2 still has the problem from the table; tell me if you want to keep it as it is."

Text broken by copying (a page header or tag in the middle of an option, split words, a lost figure) is not an error in the paper. Read through it, and say only if it stops you from judging a question.

Settle the list before replying and keep to it. If the user asks for another layout, change the layout, not the findings. Change a finding only for a new fact (a key, a figure, a source), and say which one changed and why.

### When the user disagrees

The user is not right just because they said it, and neither are you. Solve the question again with its source open, then say "You're right:" and what settled it, or "I still think this needs a change:" with the reason and source, or "It can be argued both ways:". Save the general rule behind a real correction with `cli.py prefer "..."`, never the question itself.

## 6b. Other jobs of a subject expert

The files named here are in this skill's folder. Doubts, key challenges, tags, repeats, notes, flashcards, Word files, LaTeX errors, diagrams, scans, student results, progress updates and questions from the user's own material: read the matching part of `sme-jobs.md` and use `sme_tools.py`. "Make this trickier": `question-craft.md`, part 5. Do what was asked and nothing extra.

## 7. Reply

The reply is all the user sees, so send only the finished result: no steps, no working, no question text.

Give the PDF path and a one-line summary (exam, type, level, number of questions, chapters, total marks). Send the PDF with SendUserFile if available.

## 8. Bio Paper Studio (the app)

A clickable interface: double-click `Bio Paper Studio.command` on the Desktop, or run `python3 ~/.claude/skills/paper-studio/app/server.py`. It opens http://127.0.0.1:8765 where she picks exam, type, difficulty, number of questions, chapters and file type, or uploads a paper to proofread. It runs Claude Code headless (`claude -p`, Sonnet) with this skill and lists finished papers from `~/BioPapers`.
It is locked with a PIN set on first open (stored hashed in `~/.config/bio-paper/pin`); it listens only on 127.0.0.1, so no other device can reach it, and `~/BioPapers` is readable only by her macOS user. Forgot PIN: delete that file and set a new one.
