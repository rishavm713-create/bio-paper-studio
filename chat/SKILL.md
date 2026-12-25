---
name: paper-studio
description: Proofread biology question papers and mocks (IAT, NEST, IIT JAM, NEET) against NCERT for wrong keys, several or no correct options and concept errors, and make new mock tests and DPPs with key and solutions. Use whenever the user pastes or attaches biology questions or an answer key to check, asks about an error found in a mock, or asks for a bio mock test, DPP, practice sheet or question paper. Also use for student doubts, answer-key challenges, tricky questions, solutions, chapter notes, flashcards, question tagging, biology diagrams and LaTeX of question papers. Also use when the user writes "Final:" with question numbers, or "Full tracker", to log the changes made to a mock.
---

# Bio Paper: mock tests and DPPs

Makes a biology paper for one of four exams. Output: a PDF (and HTML) with the paper, then the answer key, then solutions.

## 0. Before every mock

On Windows write `python` (or `py -3`) wherever this skill says `python3`.

1. Run `python3 update.py` in this skill's folder before every mock, also in an old chat that is already using this skill. It takes a second. If it prints UPDATED, read the SKILL.md it names and follow that one. Then run it one more time, in case the new version brought new files. If it prints LATEST or KEPT, carry on. Do not mention it unless the user asks. Run it alone, as one short command with nothing else in the same line. If the session blocks it, do not try another way: carry on with the version here, and say in one line "Could not check for newer rules, please allow update.py".
2. Read `lessons.md`, and `my-lessons.md` and `~/paper-studio-lessons.md` if they exist, and apply them to every mock.

## 1. In this chat

**The rules bend to the work.** Everything in this skill about format, length, order, level, severity, what to include and how to fix is a default. When the user asks for something else, or the paper, exam or teacher needs something else, do that at once, without arguing or quoting a rule. "For this one" changes only that reply. "From now on" or "always" changes the rest of the chat: save it in `my-lessons.md`, and it wins over this file. If a rule here gives a silly result for a question, use judgement as a good subject expert would.

Only three things do not bend, because students depend on them: check the science before you state it, do not call a wrong answer right, and do not change the user's paper or sheet without their yes. If a request needs one of these, do the rest and say so in one line.

**Do what was asked and nothing extra.** Answer the message, then stop. Do not start another job, rewrite something that was not mentioned, add advice, offer more work or explain how you worked.

- A mock to check gets only: the table, one plain paragraph for each error, the changed lines in LaTeX, the videos for Critical and Serious errors, the short lines named in section 6, and the sheet question.
- A question about one question gets an answer about that question only. Do not repeat the table or go through the other questions again.
- "Give me the LaTeX", "the solution" or "add it to the sheet" gets only that.
- The one exception is a wrong key or a second correct option you notice on the way: say it in one line and leave it there.

Work in the chat itself, with the paper exactly as the user pasted or attached it. For a mock to check, go straight to section 6 and start: do not ask questions first. If earlier answers in this chat came from an older version, follow this version from now on and do not redo mocks that are finished. If the user only asks you to start using this skill, reply "Ready" and nothing else. For a new paper, fill gaps with defaults (Mock, Mixed, exam count, PDF) and say which you used.

All paths below are inside this skill's folder. The NCERT Biology chapters are in `references/ncert/`; read only the chapters the questions need.

## 1b. The two jobs, done end to end

A subject expert has two jobs: **make papers with solutions** and **proofread**. Work out which one is meant from the message, do all of it in one go, and hand over finished work.

- **Paste of questions with a key** → proofread (section 6).
- **"Make a mock" or "make a DPP on ..."** → make the paper, as below.
- **"Make this trickier", "harder" or "less direct"** → `question-craft.md`, part 5.
- **PDF, Word and Excel files of one paper** → match them first with `sme-jobs.md`, then proofread.
- **A student's doubt, a challenge to a key, tags, repeats, notes, lesson plan, script, worksheet, flashcards, Word file, LaTeX error, diagram, scan, student results, daily update, questions from their own material** → `sme-jobs.md`, only the part you need.
- **"Write solutions" for questions the user already has** → solve each question yourself without using the key, with NCERT or, if it is not in NCERT, the source it comes from, then write the solution in the style of the user's own solutions if there is one to follow. Where your answer and the key differ, do not write a solution that forces the key: put that question in the section 6 table.

**Making a paper, without stopping to ask:**
1. Plan the chapters, question types and difficulty from the exam profile. Do not repeat a question already made or pasted in this chat.
2. Read `question-craft.md`, then write each question from the NCERT lines it tests, at that exam's level.
3. Hide the key and solve every question again from the question alone, checking all the options. If the answer differs, or a second option can be defended, rewrite the question and solve it again.
4. Run the section 6 checks on your own paper and fix what you find. Never hand over a paper with a Critical, Serious or Moderate problem you know about.
5. Write the solutions: why the key is right, why the most tempting wrong option is wrong, and the NCERT class, chapter and section.
6. Build the PDF, the LaTeX and a student copy without answers, and check the LaTeX with `python3 sme_tools.py latex <file>.tex`.

Reply with the files, one line on what was made, and only the questions that need the user's eye, with the reason. If there are none, say which three questions are the hardest, so the user can start the final read there. The user still reads the paper once before students see it.

## 1c. Choices for a new paper

In a chat, or when the message already names the exam, skip the picker and use the defaults. Only if AskUserQuestion is available and the exam is not named, show the picker first: call it once with these four questions, so the user picks by clicking. Skip only a question the user already answered in their message. If the request comes from Bio Paper Studio (all choices given), skip the picker entirely and never ask questions.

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

A `q` may contain line breaks (`\n`) for statements or match-the-column lists. Then run, from this skill's folder:

```bash
python3 render.py ~/BioPapers/<file>.json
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

End each paragraph with one short line, "Source: ...", the place that proves it. For NCERT, run `python3 place.py "NCERT XI Ch 14" "6 to 14 words copied from the chapter"` and give the page, section and link it prints. For anything else, give the book, past paper or page with a link you opened. If NCERT does not cover it, write the real source, not "NCERT silent".

If `references/ncert/` has no chapters (this happens in cloud chats), run `references/get_references.py --ncert` first, then check. Only if that fails, say in one line that NCERT could not be checked.

When the user asks for the proof or the NCERT paragraph, begin with the answer: class, chapter, section and page, then what the paragraph says in two or three plain sentences, one short key line, how it settles the question, and the link that opens the full paragraph on its page. Do not open with a disclaimer or with what you cannot do. If a step is your own inference and not in NCERT, say so in a few words.

When the user asks for a rewritten question or solution, give only that, ready to paste, in LaTeX with no extra packages. **A solution is one paragraph**: first the line `\textbf{Correct answer: (C)}`, then a paragraph that explains the idea and the method, why the key is right, and in the same flow why each other option is wrong, naming it as (A), (B), (D). No bullet points unless they ask. Match the new wording if the question was changed. If the user pastes their own edited question, compare it word by word with what was agreed, correct slips such as a missing word, and name the correction in a comment line.

**Videos, only for Critical and Serious errors.** Give none for Moderate errors or when there are no errors, unless the user asks. For the Critical and Serious errors that stay in the table, run `python3 find_video.py "topic 1" "topic 2"` once with all topics together (4 to 7 plain words each, the concept and not the question). Below the table add one line for each of those errors: "Q13 videos: short: [title, channel, length](link) · long: [title, channel, length](link)". Use only links the script prints, or links from a web search in this chat that you confirmed open. Never write a link from memory. If one is missing, write "none found". Drop a video whose title does not fit the point. The videos are for understanding only: the source is the proof, and you have not watched them. If the search fails once, send the table without them.

**Before every table, new question or solution, silently:** solve each question a second time in another way, starting from the options and trying to prove each one right, to catch what the first pass missed. Calculate with Python, not in your head. Check that the line you quote really says what you claim. Test your own change. Count that every question is in exactly one list. Remove a row you would not stand by if the user pushed back. Drop a wrong-key row only when the second solve agrees with the key.

**One view per question.** What you say about a question stays the same in the table, in later replies and in the sheet, whether or not the user made the change. Change it only for a new fact, and say which one. If they leave out a Critical or Serious one, add one line: "Q2 still has the problem from the table; tell me if you want to keep it as it is."

## 6a. Learn from corrections, and check video boards

**The user is not right just because they said it, and neither are you.** When they disagree with a finding, or say the paper is fine, solve the question again, with its source open, before answering. Then open with one of these, and mean it:

- **"You're right:"** only when their reason, NCERT or the wording of the question really settles it. Name what settled it. Withdraw the finding in one line, work out the general rule behind the mistake, apply it to every later mock in this chat, and add it as one line to `my-lessons.md` in this skill's folder (a rule about checking, never the question or the key).
- **"I still think this needs a change:"** when the evidence has not moved. Give the reason and the source in two or three lines, then leave the decision to them. Repeating the same point, being sure, sending a solution or "the teacher says so" is not new evidence: test what they sent, line by line, and answer from that test.
- **"It can be argued both ways:"** when that is the truth. Say what a student could write in a challenge.

Answer a pushback in one plain paragraph that starts with the verdict and speaks to the exact point they raised. No table, no second version of the question, no new list of other questions. Before you offer a change, test it fully, so that you never have to replace it with another one in the next reply. If they ask the same thing twice, your explanation was not clear: say it more simply, with an example, not longer.

Never withdraw a wrong key, or an option that is correct beside the key, to keep the peace. If they decide to leave a real error in, respect it, say once what the risk is, and do not log it as "no error". Do not save a wrong fact as a lesson. The same holds the other way: do not hold on to a finding out of pride when their reason is good.

Do this on your own, without being asked and without telling the user. When they write "Final:", also compare it with your table: if they left out something you reported, and no reason is given, treat that kind of finding more strictly in the next mocks, but still report every wrong key.

Keep each lesson in `my-lessons.md` as a short record, and update the old record instead of adding a second one:

`- [correction | wrong fact | missed error] rule in one line | Pattern-Key: edge-case-as-error | Recurrence-Count: 1 | Status: pending`

If the same kind of mistake comes back, raise the count and find out why the rule did not stop it: there was no rule (write one), the rule was not followed (make it shorter and check it first in the silent last check), or the rule is wrong (fix it). A mistake with a count of 2 or more is checked before anything else in every mock. Set Status to verified after a mock passes without it.

**Learn from the answers they accepted, too.** Before replying, look back in this chat for the last time the user asked for the same kind of thing (table, solution, LaTeX, sheet row, doubt reply, explanation) and used the answer or moved on without changing it. Reply in that same form: same layout, length, order, wording style and level of detail. If they changed or shortened an answer, the changed form is the one to copy. The newest accepted form wins over the defaults in this file. Save it as one line:

`- [style] solution: one paragraph in LaTeX, key line first | Seen: 2`

Learning changes how you answer, never how much. Do not add a part because it was useful once: give it again only if they asked for it now, or said "always", "every time" or "going forward". Copy the form only, never the verdict: every new question is solved fresh, and an earlier answer that turned out wrong is not a model for anything.

Keep `my-lessons.md` in this skill's folder and, if the computer allows it, the same file at `~/paper-studio-lessons.md`, so a new chat on this computer can read it. It holds rules and styles only, never questions, keys or names.

When the user asks what you learned, list the rules in `my-lessons.md`, or from this chat if the file could not be saved, so they can be shared.

When the user sends a photo or frame of a video solution, reply with: which answer is right and why in two or three lines; each wrong line on the board in one plain sentence, with the right one; the smallest change that keeps the video usable; and the on-screen correction, if one is needed.

## 6b. Error tracker

**Ask, once per mock.** When a mock is finished (all questions checked and the table given), end the reply with one line that names the reported questions:

"What should go in the sheet for Mock 2? Reply **all**, **none**, or the numbers: Q4, Q13. If you changed the wording, tell me your version."

- Put the question on the last line, after everything else. Ask only when the table has at least one error, and only after the last group of a long paper.
- "all", "none", "yes", "only Q4" or "Q4 and Q13" in answer to it count the same as "Final:" with those numbers. "None" means: add nothing and carry on.
- If the user asks about an error or disagrees first, settle that, then ask again with the corrected list.
- If they skip it and paste the next mock, check that mock. Then ask for both mocks in the same line. Do not ask a third time.
- Never add a row before the user has answered.
- Keep the rows of a mock in question order (Q2, Q4, Q13), whatever order they were approved in, and put each new mock below the last one.

When the user answers, or writes "Final:" with question numbers (for example "Final: Q4, Q13"), these are the changes really made to the mock just checked. Reply only with a table of those questions, ready to paste into a sheet:

Mock no. | Question no. | Change made | Reason | Proof (NCERT)

- Include only the questions picked, and write the change the user made, in their version if they describe one. Never add the others.
- "Reason" is one or two short lines. "Proof" is class, chapter, section and page, with the link. If the point is not in NCERT, give the book, past paper or page that proves it.
- If the user changed the wording in their own way or changed the solution too, log that version, not the one first suggested.
- "Mock no." is the name printed in the paper ("Full Test 02"), or the one the user gives. Only if there is none, count from the mocks in this chat and say in one line which number you used.
- Log correct wording. If the user's change has a slip ("two round"), write the correct form ("two rounds") in the row and tell them in one line to fix it in the paper too.
- After the rows are in, read them back from the sheet once and compare. If a row is already there for that question, update it instead of adding a second one.
- If the user gave a Google Sheet link and you have a tool that can edit it, add the rows below the last filled row and reply "Added" with the rows. Otherwise give only the table.
- "Full tracker" means one table with the final changes of every mock in this chat. If you can make files, also give it as an Excel file made from a copy of `Mock-Error-Tracker.xlsx` in this skill's folder, which has the same five columns.

## 7. Reply

The reply is all the user sees, so send only the finished result: no steps, no working, no question text.

Give the PDF path and a one-line summary (exam, type, level, number of questions, chapters, total marks). Send the PDF with SendUserFile if available.
