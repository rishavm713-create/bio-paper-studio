<p align="center"><img src="docs/hero.svg" width="1000" alt="An exam question corrected in red pen. The word meiosis I becomes meiosis II, so the key A stays. The margin says: Critical. As printed, B is correct."></p>

<h1 align="center">Bio Paper Studio</h1>

<p align="center"><b>Make the paper, write the solutions, find the real errors.</b><br>
For biology subject experts who set NEET, IAT, NEST and IIT JAM papers. Free and open source, for Claude.</p>

<p align="center"><a href="#start-here">Start here</a> · <a href="#what-you-can-ask">What you can ask</a> · <a href="#how-it-thinks">How it thinks</a> · <a href="#questions">Questions</a> · <a href="docs/APP.md">Desktop app</a></p>

<p align="center">
<a href="https://github.com/rishavm713-create/bio-paper-studio/releases/latest"><img src="https://img.shields.io/github/v/release/rishavm713-create/bio-paper-studio?label=download" alt="Latest release"></a>
<a href="https://github.com/rishavm713-create/bio-paper-studio/actions/workflows/windows.yml"><img src="https://github.com/rishavm713-create/bio-paper-studio/actions/workflows/windows.yml/badge.svg" alt="Windows install test"></a>
<a href="https://github.com/rishavm713-create/bio-paper-studio/actions/workflows/chat.yml"><img src="https://github.com/rishavm713-create/bio-paper-studio/actions/workflows/chat.yml/badge.svg?branch=main" alt="Chat tools test"></a>
<img src="https://img.shields.io/badge/works%20on-Windows%20%7C%20Mac-0078D6" alt="Works on Windows and Mac">
<a href="LICENSE"><img src="https://img.shields.io/badge/code-MIT-green.svg" alt="MIT License"></a>
</p>

## Start here

You need a Claude chat that can open files and run code. There is nothing to install.

1. Download **[paper-studio-chat.zip](https://github.com/rishavm713-create/bio-paper-studio/releases/latest/download/paper-studio-chat.zip)** and attach it to the chat.
2. Paste this:

   ```text
   Unzip this and use this paper-studio skill for the rest of this chat. Reply only "Ready".
   ```
3. Paste a mock with its answer key, or ask for one: `Make an IAT mock, 15 questions, mixed`.

It looks for newer rules here before every mock. The NCERT chapters are not in the download: the chat fetches them from ncert.nic.in, which can take several minutes the first time.

Prefer an app on your own computer? [Install the desktop app](docs/APP.md#install-the-app) (Windows or Mac, needs Claude Code). It makes papers, proofreads and checks video solutions, but does not have the newest checking rules yet.

## What a finding looks like

This is the report for the question in the picture above:

| Severity | Error | Reason (NCERT) | Smallest change | Where |
|---|---|---|---|---|
| **Critical** | The key is wrong. B is correct. | In anaphase I the homologues separate but sister chromatids stay together. Each cell gets 10 chromosomes, still with two chromatids each: half of 40 pg is 20 pg. | "meiosis I" → "meiosis II", and key A becomes right. Or change the key to B. | XI Ch 10, section 10.4, [PDF page 8](https://ncert.nic.in/textbook/pdf/kebo110.pdf#page=8) |

One word changes. The options and the key stay as they are.

<sub>The question was written for this page.</sub>

## What you can ask

| | Make papers and solutions | Proofread |
|---|---|---|
| **You say** | "Make an IAT mock, 15 questions, mixed" | Paste the paper with its key, or attach the PDF, the Word solutions and the Excel key |
| **It does** | Plans the chapters, writes from NCERT, solves every question again without the key, rewrites the weak ones, writes the solutions | Matches the files by question number, solves every question, proves it from NCERT or the source it comes from, compares the key, defends your question first, ranks what is left |
| **You get** | PDF, LaTeX and a student copy without answers | One table with proof and the smallest fix, and the changed lines in LaTeX |
| **You do** | Read it once and approve | Accept or reject each change |

**And the rest of the day's work:**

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

<p align="center"><img src="docs/figures.svg" width="900" alt="Six figures drawn by the program: a gel, CsCl bands, a pedigree, hormone feedback, a cladogram and a plasmid map"></p>

Every figure is drawn from data, so the figure and the key agree. It does not draw anatomy. For a heart or a nephron it names the NCERT figure to use, because a pretty but wrong diagram is worse than none.

## Make a paper

Ask for a paper in one line:

> Make a NEET DPP on Cell Cycle, 5 questions, mixed

You get a print-ready PDF with the questions, the answer key and a short solution for each one:

| Questions | Answer key and solutions |
|---|---|
| <img src="docs/sample-1.png" alt="Page 1 of a NEET DPP on Cell Cycle, with five questions"> | <img src="docs/sample-2.png" alt="Page 2, with the answer key and solutions citing NCERT chapters"> |

## How it thinks

A checker that lists every quibble wastes an expert's evening. This one works out the answer before it looks at your key, and reports only what would hurt a student.

**It solves every question twice.** The second time it starts from the options and tries to prove each one right, to catch what the first pass missed. Sums such as Hardy-Weinberg or ATP counts are calculated by a program, not guessed.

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

## Questions

<details><summary><b>Which exams does it know?</b></summary><br>

NEET Biology, IAT (IISER), NEST and IIT JAM Biotechnology, with their question counts and marking. [Exam patterns, and how to add your own](docs/APP.md#exams).
</details>
<details><summary><b>Does it only trust NCERT?</b></summary><br>

No. NCERT is opened first. If a question comes from somewhere else, it looks for the past paper, textbook or study behind it, solves it that way and names the source.
</details>
<details><summary><b>What does it cost?</b></summary><br>

The project is free. It runs in your own Claude account and uses that plan's limits.
</details>
<details><summary><b>Where do my papers go?</b></summary><br>

To Claude, through your own account, like anything else you paste there. Nothing is sent to this project. Check your institute's rules before you upload its papers.
</details>
<details><summary><b>Will an update undo what I taught it?</b></summary><br>

No. Your corrections and preferences are in a separate file that updates do not touch. In a cloud chat that file can disappear with the chat, so ask "what did you learn?" and keep the list.
</details>
<details><summary><b>When is it the wrong tool?</b></summary><br>

When you need a guarantee, a subject other than biology, or drawings of anatomy. It is a second reader, not the last one.
</details>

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
