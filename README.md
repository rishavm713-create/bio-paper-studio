<h1 align="center">Bio Paper Studio</h1>

<p align="center"><b>For biology subject experts: make the paper, write the solutions, proofread it.</b><br>
Ask for a mock or DPP and get questions, key and solutions. Paste a paper and get the real errors, with NCERT proof and the smallest fix.<br>
NEET, IAT, NEST and IIT JAM. Free and open source, for Claude.</p>

<p align="center">
<a href="https://github.com/rishavm713-create/bio-paper-studio/releases/latest"><img src="https://img.shields.io/github/v/release/rishavm713-create/bio-paper-studio?label=download" alt="Latest release"></a>
<a href="https://github.com/rishavm713-create/bio-paper-studio/actions/workflows/windows.yml"><img src="https://github.com/rishavm713-create/bio-paper-studio/actions/workflows/windows.yml/badge.svg" alt="Windows install test"></a>
<a href="https://github.com/rishavm713-create/bio-paper-studio/actions/workflows/chat.yml"><img src="https://github.com/rishavm713-create/bio-paper-studio/actions/workflows/chat.yml/badge.svg?branch=main" alt="Chat tools test"></a>
<img src="https://img.shields.io/badge/works%20on-Windows%20%7C%20Mac-0078D6" alt="Works on Windows and Mac">
<a href="LICENSE"><img src="https://img.shields.io/badge/code-MIT-green.svg" alt="MIT License"></a>
</p>

<p align="center"><a href="#your-work-in-plain-requests">What it does for you</a> · <a href="#see-it-work">See it work</a> · <a href="#for-subject-experts">For subject experts</a> · <a href="#check-papers-in-a-claude-chat">Use it in a chat</a> · <a href="#install-the-app">Install the app</a> · <a href="#exams">Exams</a> · <a href="#troubleshooting">Troubleshooting</a></p>

## Your work, in plain requests

| | Make papers and solutions | Proofread |
|---|---|---|
| **You say** | "Make an IAT mock, 15 questions, mixed" | Paste the paper with its key, or attach the PDF, the Word solutions and the Excel key |
| **It does** | Plans the chapters, writes from NCERT, solves every question again without the key, rewrites the weak ones, writes the solutions | Matches the files by question number, solves every question, proves it from NCERT or the source it comes from, compares the key, defends your question first, ranks what is left |
| **You get** | PDF, LaTeX and a student copy without answers | One table with proof and the smallest fix, and the changed lines in LaTeX |
| **You do** | Read it once and approve | Accept or reject each change |

**And the rest of the day's work, in the [chat version](#check-papers-in-a-claude-chat):**

| Say | You get |
|---|---|
| "Make this question trickier" | Two versions, one with new options and one with a new situation, and the trap in each |
| "Write the solutions" | One clear paragraph per question in LaTeX, with why each other option is wrong, and a warning where the key looks wrong |
| "Answer this doubt" | A short reply you can send to the student |
| "A student challenges Q12" | The decision with proof, and a polite reply |
| "Check my LaTeX" | The file is really compiled, and the errors are found by line |
| "Draw the gel" (or pedigree, feedback loop, cladogram, CsCl bands, Punnett square) | A black-and-white exam figure drawn from data |
| "Questions from this chapter" (attach your own material) | Questions with the page each one came from |
| "Any repeats in these mocks?" | Similar questions across papers |
| "Tag these for the question bank" | Chapter, topic, concept, difficulty and source, in a sheet |
| "Notes and flashcards for this chapter" | Notes in Word or PDF, and an Anki file |
| "Today's update" | A short progress note, only from work done in the chat |
| "Which questions look wrong in these results?" | Questions that strong students get wrong, checked again with NCERT |

It does not draw anatomy. For a heart or a nephron it names the NCERT figure to use, because a pretty but wrong diagram is worse than none.

## See it work

A proofread, on one question:

> **Q.** An animal cell has 20 chromosomes and 40 pg of DNA in G2. What does each cell have just after meiosis I?
>
> (A) 10 chromosomes, 10 pg  (B) 10 chromosomes, 20 pg  (C) 20 chromosomes, 20 pg  (D) 20 chromosomes, 40 pg
>
> **Key: A**

| Severity | Error | Reason (NCERT) | Smallest change | Where |
|---|---|---|---|---|
| **Critical** | The key is wrong. B is correct. | In anaphase I the homologues separate but sister chromatids stay together. Each cell gets 10 chromosomes, still with two chromatids each: half of 40 pg is 20 pg. | "meiosis I" → "meiosis II", and key A becomes right. Or change the key to B. | XI Ch 10, section 10.4, [PDF page 8](https://ncert.nic.in/textbook/pdf/kebo110.pdf#page=8) |

One word changes. The options and the key stay as they are.

<sub>This question was written for this page to show the report format.</sub>

## For subject experts

A checker that lists every possible quibble wastes an expert's evening: you end up arguing with the tool instead of fixing the paper. This one is built to avoid that.

**It solves every question twice.** The second time it starts from the options and tries to prove each one right, to catch what the first pass missed. Sums such as Hardy-Weinberg or ATP counts are calculated by a program, not guessed.

**It solves before it looks.** The concept and the method first, then every option, then your key. The key, the options, the solution and the video can each be wrong, so none of them counts as proof.

**It argues your side first.** Before anything reaches the report, it tries to defend your question. If the defence holds, the point is dropped.

**It ranks what is left.**

| Level | Meaning | What you do |
|---|---|---|
| **Critical** | The key is wrong, or no option is correct | Fix it |
| **Serious** | A well-prepared student can defend a second option | Usually fix it |
| **Moderate** | The key is right, but there is a valid challenge few students would raise | Your call |
| Edge case | Wrong only under an unusual reading | Named in one line, kept out of the table |

**It thinks like the student in the exam hall.** An IAT question is judged with NCERT and IAT-level reasoning. A graduate-level exception is not an error, and a hypothetical organism is allowed to be hypothetical.

**It reads the small words.** Directly, in the long run, most likely, only, NOT: each one changes which option is right, so they are settled before the options are judged.

**NCERT is the first source, not the only one.** When a question comes from somewhere else, it works out the method, looks for the past paper, textbook or study behind it, solves it that way and names the source. If it can't settle one, it writes "Needs your eye".

**It works on the whole paper at once.** All questions are solved in one pass and the sources are opened side by side, so one hard question does not hold up the rest.

**It respects work already done.** Solutions are typeset and videos are recorded, so it looks for the smallest word swap that keeps your key, and gives the changed lines in LaTeX.

**It shows its source.** Class, chapter, section and page, with a link that opens that page. A small program looks up the quoted line in the NCERT text, which helps catch invented references. For a question from elsewhere it gives the book, past paper or page instead.

```mermaid
flowchart LR
    A[Your question] --> B[Work out the method<br>and the answer]
    B --> C[Prove it: NCERT, or the<br>source it comes from]
    C --> D[Compare with your key]
    D --> E{Can the question<br>be defended?}
    E -- yes --> F[Left alone]
    E -- no --> G[Rank it, prove it,<br>smallest fix]
    G --> H((You decide))
```

**You have the last word on your paper, not on the science.** Disagree, and it solves the question again. If you are right, it withdraws the point and keeps the general rule. If NCERT says otherwise, it shows you the page instead of agreeing to be polite.

**It bends to your way of working.** Ask for another format, level or order and it follows, for one reply or from now on. Three things stay fixed: it checks the science first, it does not call a wrong answer right, and it does not change your paper or sheet without your yes.

### What it can't do

- It makes mistakes. Its accuracy has not been measured on a large set of papers, so read every finding, and every new paper, before it reaches students.
- It is only as good as what it can see. Send figures and graphs along with the question.
- It suggests YouTube videos by title and channel. It has not watched them.
- It doesn't replace you. It is there to put your time where the real errors are.

### Teach it something

The rules it has learned so far are in [`chat/lessons.md`](chat/lessons.md), in plain English. If it got something wrong, [open an issue](https://github.com/rishavm713-create/bio-paper-studio/issues) with the general rule it should have followed. Please don't post unpublished questions. An accepted rule reaches everyone using the chat version at their next update.

### How a tricky question is built

It starts from one NCERT idea and the mistake students really make with it, then puts the idea in a new situation. Each wrong option comes from one named mistake, no option answers the question at first sight, and the second-best option is argued for as hard as possible before the question is kept. The full rules are in [`chat/question-craft.md`](chat/question-craft.md).

## Check papers in a Claude chat

There is nothing to install. You need a Claude chat that can open files and run code.

1. Download [paper-studio-chat.zip](https://github.com/rishavm713-create/bio-paper-studio/releases/latest/download/paper-studio-chat.zip) and attach it to the chat.
2. Paste this:

   ```text
   Unzip this and use this paper-studio skill for the rest of this chat. Reply only "Ready".
   ```
3. Paste a mock with its answer key.

You get one table, the changed lines in LaTeX, a count of easy, moderate and hard questions, and, for Critical and Serious errors, a short and a long video on the concept where it finds one. A long paper is checked in parts and keeps its place, so you can say "continue" if the chat stops. At the end it asks which changes you accept. Answer `all`, `none` or `Q4, Q13`, and it gives those changes as rows for your tracking sheet, with reason and proof. It looks for newer rules here before every mock.

The NCERT chapters are not in the download. The chat fetches them from ncert.nic.in, which can take several minutes the first time.

## Make a paper

Ask for a paper in one line:

> Make a NEET DPP on Cell Cycle, 5 questions, mixed

You get a print-ready PDF with the questions, the answer key and a short solution for each one:

| Questions | Answer key and solutions |
|---|---|
| <img src="docs/sample-1.png" alt="Page 1 of a NEET DPP on Cell Cycle, with five questions"> | <img src="docs/sample-2.png" alt="Page 2, with the answer key and solutions citing NCERT chapters"> |

## What it does

- **Makes papers.** Full mocks in the exam's pattern, or DPPs on the chapters you choose. Output is PDF, LaTeX for Overleaf, or both, with an optional student copy without answers.
- **Proofreads your papers.** Give it a PDF, Word file (`.docx`), image or text. It reports wrong keys, questions with two correct answers and wrong concepts, and tries to defend your paper before calling anything an error. Spelling, format and repeats are checked only if you ask. It never changes your file.
- **Checks video solutions.** Give it the video or a link and it compares the answers and explanations with NCERT, with the time of each mistake.
- **Draws diagrams from data.** Pedigrees, graphs, bar charts, plasmid maps and tables.
- **Learns your taste.** Ask for a change once, and later papers start that way. Earlier questions and mistakes are not repeated.
- **Follows your material.** Upload your own chapter and the paper is based on it.

## Install the app

The app makes papers and checks them on your own computer. The newest checking rules (severity levels, keeping your key, LaTeX lines) are in the chat version above and are not in the app yet.

You need [Claude Code](https://claude.com/claude-code) and a paid Claude plan. Open Claude Code, paste the line for your computer, and allow it to run.

**Windows 10 or 11**

```text
Install Bio Paper Studio on this Windows computer by running this in PowerShell: irm https://raw.githubusercontent.com/rishavm713-create/bio-paper-studio/main/install.ps1 | iex
```

**Mac**

```text
Install Bio Paper Studio on this Mac by running this command: curl -fsSL https://raw.githubusercontent.com/rishavm713-create/bio-paper-studio/main/install.sh | bash
```

The installer adds the skill, a **Paper Studio** icon on your Desktop, and Claude Code if it is missing. On Windows it also adds Python if needed; a Mac without Python 3 is told how to get it.

NCERT chapters and past papers then download in the background from the official websites. Wait for that to finish before your first paper: `~/.claude/skills/paper-studio/references/download-log.txt` shows the progress.

<details>
<summary><b>Install without Claude Code open, or from a download</b></summary>

**From a terminal.** Windows: open PowerShell and run

```powershell
irm https://raw.githubusercontent.com/rishavm713-create/bio-paper-studio/main/install.ps1 | iex
```

Mac: open Terminal and run

```bash
curl -fsSL https://raw.githubusercontent.com/rishavm713-create/bio-paper-studio/main/install.sh | bash
```

**From a download.** Get [BioPaperStudio.zip](https://github.com/rishavm713-create/bio-paper-studio/releases/latest/download/BioPaperStudio.zip), unzip it, and double-click **Install Bio Paper Studio (Windows).bat** or **Install Bio Paper Studio.command**.

The first time you open the app, click **Sign in to Claude** if it asks.

</details>

## Use it

**In Claude Code.** Start a new chat and ask. The work runs in the background and the finished file comes back to you.

| You want | Say |
|---|---|
| A full mock | Make an IAT mock, 15 questions, mixed |
| A chapter DPP | Make a NEET DPP on Molecular Basis of Inheritance, 20 questions, hard, with a student copy |
| LaTeX | Make a NEST mock and give me PDF and LaTeX |
| A full proofread | Proofread this paper (attach it) |
| A change to a finished paper | Make the solutions shorter in that paper |
| Spelling and format too | Proofread this, full check |
| The video solution as well | Proofread this and check its video solution (attach the paper, give the video file or link) |
| A check your way | Proofread this and look hard at questions 5 to 10 |

**In the app.** Double-click **Paper Studio** on the Desktop, set a PIN the first time, and pick the options by clicking. The **Proofread** tab has a box for your own instructions. Papers are saved in the `BioPapers` folder in your home folder.

A long paper can take several minutes, because every question is written, solved again and reviewed.

### Video solutions

The speech and board pictures are read on your own computer; the transcript and pictures then go to Claude with the paper. On a Mac with `ffmpeg` and `whisper-cli` it uses those. Otherwise, run this once (it installs free Python packages, and the first video downloads a speech model of about 500 MB):

```bash
python3 ~/.claude/skills/paper-studio/app/cli.py video-setup
```

On Windows, ask Claude Code: "set up video checking for Paper Studio".

## It learns from you

- **Changes you ask for.** Say "make the solutions shorter" and it changes that paper, then remembers the rule for the next ones. One-off changes, such as replacing a question, are not remembered.
- **Your usual choices.** The next paper starts from the type, difficulty, length and format you last used for that exam.
- **Earlier questions.** Writers see what your saved papers already asked, and close repeats are replaced.
- **Mistakes.** Wrong keys and facts found while checking are passed to the writers as things to avoid.

Ask for the learning report in the app or in Claude Code to see all of it. You can remove any instruction or forget everything. It is stored only on your computer, and nobody else gets it unless you send them the report.

## Automatic updates

The app checks this repository for a new release each time it opens, installs it, and then starts. Using the skill in Claude Code checks at most once a day. Your papers, PIN, preferences, NCERT chapters and past papers are left alone. If you are offline or the download fails its checks, you keep the version you have.

Version 1.5 and older cannot update themselves: run the install line once more to get 1.6. To turn updates off, set `BIO_NO_UPDATE=1`.

## How answers are checked

1. **Writers** work in parallel from NCERT and the exam's past-paper style.
2. **A separate solver** answers every question without seeing the key.
3. **A reviewer** gets every disagreement and fixes the key or rewrites the question.
4. **Automatic checks** look for missing keys, repeated questions or options, invalid numeric answers and answers bunched on one letter.

When you proofread your own paper, nothing in it is taken as proof: every option is checked against the NCERT text, including the keyed one, and the report names the NCERT source for the questions that pass. Then a final reader (Opus, if your plan has it) takes every reported error and tries to defend the paper against it. Errors that hold are marked **Confirmed**, arguable ones **Check**, and false alarms are listed separately as fine. Each error comes with the smallest change that fixes it, so existing solutions and videos stay valid where possible.

This catches many mistakes, not all of them. Read every paper once before it goes to students.

## Exams

| Exam | Full mock | Marking |
|---|---|---|
| NEET Biology | 90 MCQ (Botany 45, Zoology 45) | +4 / −1 |
| IAT (IISER), biology | 15 MCQ | +4 / −1 |
| NEST, biology | 20, mostly MCQ with a few multiple-correct | +3 / −1, multiple-correct +4 |
| IIT JAM Biotechnology | 50 (MCQ 25, MSQ 8, NAT 17) | As in the JAM brochure |

<details>
<summary><b>Add your own exam or subject</b></summary>

No code changes: the app builds its exam list, subjects and chapters from data files.

1. **New subject** (skip if it exists): make `references/subjects/<subject>/subject.json` with `name`, `book` (e.g. `NCERT`), `text_dir` (where the chapter text lives, relative to `references/`), `text_names`, and `chapters`: a list of `{"name", "group", "tags"}` (group is the heading in the app, e.g. `Class 11`; tags are optional, e.g. `organic`). Add each chapter's official PDF link to `references/sources.json` with the same path, and `get_references.py` downloads it.
2. **New exam**: copy `references/exams/neet.json` to `references/exams/<exam>.json` and edit it:
   - `name`, `order` (position in the app), `subject_label`, `summary` (short marking text under the button)
   - `sections`: `{"name", "type": "MCQ"|"MSQ"|"NAT", "marks", "count"}`, optional `pool` to limit a section to some chapters
   - `time`, `marking`, `minutes_per_question` (for DPPs and short papers)
   - `subjects`, `chapter_groups` (which chapters the app shows), `pool` (default chapters for a full-syllabus mock), as `{"subject", "group"?, "tag"?}`
   - `style`, `weightage`, `difficulty` (text the writers follow), `papers_prefix` (past papers in `references/papers/` starting with it), optional `profile` (a longer Markdown profile), `sources` (official links only)
3. Restart the app. The new exam appears in step 1; the blind solver, reviewer, "Check" flags and your saved preferences apply to it as to every other exam.

</details>

## Privacy

- The app listens only on your own computer and is locked with your PIN.
- When it checks for updates, the app contacts GitHub. It sends nothing about you or your papers.
- Finished papers stay in your `BioPapers` folder.
- Papers and files you upload are sent to Claude through your own account, so check your institute's rules before uploading its papers.

## Troubleshooting

| Problem | Fix |
|---|---|
| Windows install stopped at step 4 | Fixed in version 1.4. Run the install line again. |
| The app asks you to sign in | Click **Sign in to Claude** and approve it in the browser. You do this once on each computer. |
| "Claude Code is too old" | Run `claude update`, then try again. |
| `claude` is not recognized | Close and reopen PowerShell or Terminal. |
| You get an HTML file but no PDF | Install Google Chrome. Windows can also use Edge. |
| Mac says the app can't be opened | Right-click the icon, then **Open**, then **Open**. |
| Forgot your PIN | Delete `.config/bio-paper/pin` in your home folder and set a new one. |
| You want a stronger model | Set `BIO_MODEL=opus` before starting the app. It uses more of your Claude plan. |
| The app did not update | Close every Paper Studio window and open it again, or run the install line. Your papers and PIN are kept. |

## Contribute

Found a wrong answer, or want another exam? [Open an issue](https://github.com/rishavm713-create/bio-paper-studio/issues) with the question or the official exam pattern. If the project helps you, a star helps other teachers find it.

## Credits and license

Co-created by **Rishav Mishra**, who builds it, and **Anuva**, who fine-tunes the checking rules as its biology subject expert.

The format for recording lessons is adapted from [pskoett/pskoett-ai-skills](https://github.com/pskoett/pskoett-ai-skills) (MIT).

The code is under the [MIT License](LICENSE). NCERT chapters and past papers belong to their owners (NCERT, NTA, the IITs, the IISERs and NISER), are not part of this repository, and are for personal study only.

---

<p align="center">Bio Paper Studio is one of the <a href="https://rishavm713-create.github.io/sutra-intelligence-site/">Sutra Intelligence</a> products · Created by <a href="https://github.com/rishavm713-create">Rishav Mishra</a> · <a href="https://rishavm713-create.github.io/">Portfolio</a></p>

<p align="center"><a href="https://rishavm713-create.github.io/sutra-intelligence-site/">Sutra Intelligence</a> · <a href="https://github.com/rishavm713-create/file-sutra">FileSutra</a> · <a href="https://editsutra.github.io/">EditSutra</a> · <a href="https://github.com/rishavm713-create/token-zombie">Token Zombie</a> · <a href="https://github.com/rishavm713-create/clientsutra">ClientSutra</a> · <a href="https://github.com/rishavm713-create/jobsutra">JobSutra</a> · <a href="https://github.com/rishavm713-create/websutra">WebSutra</a></p>

## Star history

<a href="https://star-history.com/#rishavm713-create/bio-paper-studio&Date"><picture>
<source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=rishavm713-create/bio-paper-studio&type=Date&theme=dark">
<img alt="Star history chart for rishavm713-create/bio-paper-studio" src="https://api.star-history.com/svg?repos=rishavm713-create/bio-paper-studio&type=Date" width="600">
</picture></a>
