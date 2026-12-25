<h1 align="center">Bio Paper Studio</h1>

<p align="center"><b>Biology mock tests and DPPs for NEET, IIT JAM, IAT and NEST, and a proofreader for the papers you already have.</b><br>
Free and open source. Runs on your own computer with Claude Code.</p>

<p align="center">
<a href="https://github.com/rishavm713-create/bio-paper-studio/releases/latest"><img src="https://img.shields.io/github/v/release/rishavm713-create/bio-paper-studio?label=download" alt="Latest release"></a>
<a href="https://github.com/rishavm713-create/bio-paper-studio/actions/workflows/windows.yml"><img src="https://github.com/rishavm713-create/bio-paper-studio/actions/workflows/windows.yml/badge.svg" alt="Windows install test"></a>
<img src="https://img.shields.io/badge/works%20on-Windows%20%7C%20Mac-0078D6" alt="Works on Windows and Mac">
<a href="LICENSE"><img src="https://img.shields.io/badge/code-MIT-green.svg" alt="MIT License"></a>
</p>

<p align="center"><a href="#install">Install</a> · <a href="#use-it">Use it</a> · <a href="#how-answers-are-checked">How answers are checked</a> · <a href="#exams">Exams</a> · <a href="#troubleshooting">Troubleshooting</a></p>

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

## Install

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

Co-created by Rishav Mishra and Anuva.

The code is under the [MIT License](LICENSE). NCERT chapters and past papers belong to their owners (NCERT, NTA, the IITs, the IISERs and NISER), are not part of this repository, and are for personal study only.

---

<p align="center">Bio Paper Studio is one of the <a href="https://rishavm713-create.github.io/sutra-intelligence-site/">Sutra Intelligence</a> products · Created by <a href="https://github.com/rishavm713-create">Rishav Mishra</a> · <a href="https://rishavm713-create.github.io/">Portfolio</a></p>

<p align="center"><a href="https://rishavm713-create.github.io/sutra-intelligence-site/">Sutra Intelligence</a> · <a href="https://github.com/rishavm713-create/file-sutra">FileSutra</a> · <a href="https://editsutra.github.io/">EditSutra</a> · <a href="https://github.com/rishavm713-create/token-zombie">Token Zombie</a> · <a href="https://github.com/rishavm713-create/clientsutra">ClientSutra</a> · <a href="https://github.com/rishavm713-create/jobsutra">JobSutra</a> · <a href="https://github.com/rishavm713-create/websutra">WebSutra</a></p>

## Star history

<a href="https://star-history.com/#rishavm713-create/bio-paper-studio&Date"><picture>
<source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=rishavm713-create/bio-paper-studio&type=Date&theme=dark">
<img alt="Star history chart for rishavm713-create/bio-paper-studio" src="https://api.star-history.com/svg?repos=rishavm713-create/bio-paper-studio&type=Date" width="600">
</picture></a>
