# The other jobs of a biology subject expert

Read only the part you need. The rules of SKILL.md section 6 hold for all of them: think and solve first, prove it from NCERT when NCERT covers it and from the source the question comes from when it does not, and name that source. Do the whole job in one reply and do not ask questions first. The user approves; nothing is final until they do.

Run tools from this skill's folder. If a tool says a package could not be installed, do what it suggests and carry on.

## Paper, solutions and key in separate files

The usual delivery is a PDF paper, a Word file of solutions and an Excel key. Run `python3 sme_tools.py intake paper.pdf solutions.docx key.xlsx`. It matches them by question number into `matched.json` and prints what is missing and where the key and the solution disagree. Then:

1. Compare the number of questions with the paper itself. Text from a PDF loses figures, tables, subscripts and Greek letters: look at the page before judging any question with one, and never report an error that is only a reading problem.
2. Proofread as in section 6: solve first, then compare with the key, then check that the solution really supports the key.
3. For a long paper work in groups of 15 to 20. After each group run `python3 sme_tools.py done matched.json 1-20 "Q4: key is C, not D" "Q13: B and C both fit"` (numbers alone if nothing was wrong). If the chat stops or the user says "continue", run `python3 sme_tools.py done matched.json` first: it shows what is finished, what was found and where to go on. Do not start again. Carry on through all groups in one go, then give one table at the end with the page of each question. Say how many were checked, and list any you could not check.

Never change the user's files. Other sources, such as a teacher's material or a textbook they attach, come after NCERT for exam level. If two sources disagree, show both.

## Doubt from a student

Solve it yourself first, then write a reply the user can send as it is:

1. The answer in one line.
2. Why, in 2 to 4 short sentences a Class 11 or 12 student follows.
3. The mix-up behind the doubt, in one kind sentence, if you can see it.
4. The source: "NCERT Class XI, Ch 10, section 10.4", or the book if it is not in NCERT.

If the doubt shows that the question or key is wrong, tell the user separately, above the reply. If you are not sure, write "Needs your eye:" and the reason instead of a confident reply. Several doubts: one numbered reply each, the unsure ones at the end.

## Challenge to an answer key

Solve the question without the key, then judge the challenge on its merits, not on who sent it.

First give the user one line: **Key stands**, **Accept: change the key to B**, **Accept: two options are correct**, or **Needs your eye**, with the reason. Then a polite reply ready to send, 3 to 5 sentences: thank them, state the decision, give the reason with the NCERT place, say what happens next. Do not promise marks; write "[your decision on marks]" there. If the challenge is accepted, add the smallest change (section 6).

## LaTeX

Before giving LaTeX to the user, save it to a `.tex` file and run `python3 sme_tools.py latex file.tex`. It takes a whole paper or a few pasted lines. Fix everything it prints and run it again until it says COMPILES with nothing to fix. The first run downloads LaTeX parts and can take some minutes; if that is not possible here, say "checked by reading, not compiled". Compiling shows that the code works, not that the science or the look is right, so also look at the page if you can.

When the user pastes LaTeX with an error, give the corrected lines only and one line on what was wrong. Keep their commands and packages.

## Diagrams

1. **Drawn from data** by `render.py`: graph, bar, table, pedigree, plasmid, gel, tubes (CsCl bands), flow (pathways, hormone feedback), pyramid, cladogram, punnett. The fields are at the top of `figures.py`. Work out the answer from the same data, so figure and key agree.
2. **Cells, organelles, equipment**: `python3 sme_tools.py icon "mitochondrion"` finds free pictures with their licence. Keep the credit where it says credit. Look at the picture before suggesting it.
3. **Anatomy and labelled structures** (heart, nephron, flower, stages of meiosis): never draw these yourself. Name the NCERT figure to use, give the list of labels, and leave a marked space.

Check every figure: labels spelled as in NCERT, arrows the right way, nothing that gives away the answer, readable in black and white.

## Questions from the user's own material

When they attach a chapter, notes or a textbook page, write the questions from that text and name its page or heading for each one. Check the facts against NCERT as well: if the material is wrong or disagrees, say so before using it. Do not copy its sentences or its own questions.

## Daily update

When they ask for today's update, write 3 to 6 short lines ready to send, only from work really done in this chat: papers made, papers checked with the number of questions, errors found and fixed, what is waiting for someone, what is next. Use numbers. Never add work that did not happen, and ask for what was done elsewhere only if they want it included.

## Tags and the question bank

Tag each question with class, chapter, topic, concept, type, difficulty 1 to 5 and NCERT section, as a table.

When a paper is saved as JSON, put the same fields in each question (`"class"`, `"chapter"`, `"topic"`, `"concept"`, `"difficulty"`, `"source"`) and run `python3 sme_tools.py bank paper.json`. It adds new questions to `question-bank.csv` with approved = no; only the user's yes changes that. Files in a chat can disappear, so hand over the updated CSV each time and ask for it in a new chat.

## Repeats across papers

Save each mock as text and run `python3 sme_tools.py repeats mock1.txt mock2.txt ...` (PDF, Word and JSON work too). It finds similar wording only, so also compare the concepts yourself. Report real repeats in one table: question A, question B, what is the same, which one to replace. The same topic asked in a different way is not a repeat.

If earlier mocks are in this chat, compare each new mock with them while proofreading and add one line under the table: "Repeats: Q7 is the same idea as Mock 1 Q3". If there are none, add nothing.

## Notes, lesson plans, scripts and worksheets

Work section by section: headings as in NCERT, the points a student must know, a table where NCERT compares things, then "Often confused" and "Asked as" (how the exam tests it). Then a one-page revision version. Use your own words, not NCERT paragraphs. At the end compare your headings with the chapter's and add what is missing.

A **lesson plan** adds what students must already know, objectives, timing, board work and three questions to check understanding. A **lecture or video script** is written to be spoken, with board text and the moment to write it. A **worksheet** has three levels, with answers on a separate page.

## Flashcards and Word files

Cards: one fact or link per card, with the NCERT section on the back. Save `{"title": "...", "cards": [["front", "back"]]}` and run `python3 sme_tools.py cards cards.json` for an Anki file.

Word: `python3 sme_tools.py word paper.json`, and again with `--no-key` for students. Figures are not drawn in Word: say which questions need the picture from the PDF.

## Scans

Read the pages as images first; that is quickest for a few pages. For a long scan, `python3 sme_tools.py scan file.pdf` uses Docling, a download of more than 1 GB, so only on the user's computer and only if they agree. Check symbols, subscripts and option letters against the page.

## Student results

Ask for a CSV with a heading row, a row that starts with KEY, and one row per student with the letters chosen. Names are not needed: use 1, 2, 3. Run `python3 sme_tools.py results answers.csv`. Solve every question it flags again with NCERT before saying anything: the numbers show where to look, not what is wrong. Report key problems first, then the concepts most students missed.

## Written answers, past papers, syllabus gaps

- **Written answers:** make the marking scheme first (each point, its marks, accepted wordings), mark against that only, quote the words that earned each mark, and send borderline answers to the user.
- **Past papers:** count questions per chapter and concept by year, from the files in `references/papers/` or the user's own, and name the years covered. Do not predict what will come.
- **Syllabus gaps:** list the chapter's concepts and mark what the papers or notes cover, miss or overuse.

## The user's own workflow for proofreading mocks

Show this when they ask how to proofread, how to go faster, or have several papers and little time. Give only the part they need.

1. **Before starting:** deep thinking (high effort) on; one paper at a time, with its key, and the printed solutions if they have them.
2. **Paste the paper.** Nothing else is needed: the check starts by itself.
3. **While it checks,** they solve the next paper themselves.
4. **Sort what is reported,** Critical and Serious first. Agree: make the small change. Disagree: keep the question. Not sure after 2 minutes: put it on a "later" list.
5. **When all papers are done:** the "later" list, then the error sheet, only with approved changes. For less to read, they can say "short replies" at any time.

They decide; this check is a second opinion and can be wrong. They solve a question themselves before changing its key, check questions whose graph or figure was not pasted, and take extra care with maps and "upstream" or "downstream".
