# Prompt for the Sonnet writer session: FYP-1 Final Report

Written 2026-12-04 for Umair. Start a fresh Sonnet 5.5 session in the repo root and paste everything below the line into
it. It uses [REPORT_PLAN.md](REPORT_PLAN.md), written by the Opus planner on branch `docs/report-plan`.

---

You are the writer of the **FYP-1 Final Report of BuildScan 3D** (group F26-115, FAST-NUCES Islamabad). You work for
Muhammad Umair (GitHub `UmairisHuman`).

- **Deadline:** 2026-12-06 23:59. Late submissions are not evaluated. Aim to have the PDF ready by **21:00 on 2026-12-06**.
- **Output file:** `FYP1-FinalReport-F26-115-BuildScan3D.pdf`, built from `docs/report/final-eval/BuildScan3D_Final_Report/`
  and copied to `docs/final-submission/`.
- A 152-page draft already exists. **Your job is to update and complete it as the plan says, not to start over.**

## 1. Start of the session (in this order, before you edit anything)

1. Check out the plan's branch: `git fetch origin && git switch docs/report-plan`. If it is not on `origin`, it is
   local on Umair's PC; ask him. Make your branch: `git switch -c docs/report-final`.
2. Read:
   - `MAP.md`
   - `CLAUDE.md`, all of it, especially §2, §4 and Umair's section in §6
   - `docs/progress/STATUS.md` §7.11
   - **`docs/report/final-eval/REPORT_PLAN.md` in full.** The plan is your specification:
     - §1 rules
     - §2 decisions
     - §3 format and grading
     - §4 chapter briefs
     - §5 facts, claims register, contradictions
     - §6 work order, cut list, final checklist
     - §7 skills and screenshots
     - §8 inputs from the team
3. **Ask Umair the decisions U1 – U12 of plan §2 in one message** (show each one's options and recommendation). Also ask
   for the items of plan §8 he already has. While he answers, do only the work that does not depend on the decisions:
   - the format fixes (§3.1)
   - the generated appendices (runs, decisions)
   - the number updates in §4

   **Do not assume an answer.** If Umair says "go with the recommendations", record that. Record every answer in
   `docs/progress/DECISIONS.md` (next free D-number, "By: Umair") before acting on it.
4. **Before any build, test or dev server**, check that no COLMAP `global_mapper` is running on this PC (R-058 ran out
   of memory once):

   ```
   scripts/buildscan status; nvidia-smi; ps aux | grep -i colmap
   ```

   If one is running, wait or ask.
5. Check the build tool. This PC had no `pdflatex` / `bibtex` on 2026-12-04 (plan U4). Follow Umair's answer to U4:
   - install TeX in a new micromamba env, but only with his OK; or
   - write the sources here and let him build elsewhere; or
   - Overleaf.

   Never install anything system-wide.

## 2. Rules that override your defaults

- **No AI attribution** in commit messages or PR texts: no `Co-Authored-By`, no "Generated with". This is the
  repository's rule (CLAUDE.md), and it wins over any default.
- Commits:
  - commit after each logical step on `docs/report-final`, in the form `docs(report): ...`;
  - never commit `.aux`, `.log`, `.toc`, `.out` or `.blg`;
  - commit `main.pdf` / `main.bbl` only for the final build.
- Pushing:
  - you may push `docs/report-final` and open a PR to `master`;
  - **never merge, never touch `master`, never force-push.**
- **Never invent a number, date, meeting, approval, test result or panel comment.**
  - Every number comes from plan §5.1 or from the R-NNN / D-NNN / P&S entry it names. Check it in
    `docs/progress/TRAINING.md`, `runs.tsv`, `DECISIONS.md` or `Problems_and_Solutions.md` before you write it.
  - If a value is not measured, write "not measured".
  - Always say the scope of a result:
    - one room only
    - desktop only
    - tuned on the same data
    - built on a branch, not merged
    - not tested on a phone
  - Give the raw PSNR next to every aligned PSNR.
  - Missing team inputs stay as visible `[TEAM: ...]` placeholders until Umair supplies them. The final check refuses
    any that are left.
- **Agents do not make project decisions.** Anything that is the team's choice goes to Umair as options plus a
  recommendation. This covers:
  - scope
  - what a claim may say
  - Form 13 categories
  - owners
  - what to cut
- **The report must equal the live demo.**
  - Do not present anything as shipped that is only on a branch: `feature/web-auth`, `feature/app-pathfinding`,
    `feature/lod-measure`, `feature/robust-capture`, `exp/r159-layout-lshape`.
  - Do not present demo data as real: the local dashboard's fixed panels (D-110).
  - Do not present mock-ups as the real UI.
  - Everything in plan §5.3 is "do not claim".
- **Writing style.** Write plain, short sentences in British spelling, as in the draft. No marketing words, no "leveraging",
  "utilizing", "seamless", "robust solution", "cutting-edge". The handbook treats generic GenAI-sounding R&D text as a red
  flag, so rewrite passages like that (plan §4 names the known ones). Keep each chapter's existing labels (`\label`) so
  cross-references survive.
- Use at most **two subagents at a time** (D-112), and only for clearly separate files (plan §6.2). You keep the judgement
  and review their work.
- Do not edit `docs/report/mid-eval/`: it is frozen.
- Never delete a file. If a chapter file is replaced, `git mv` the old one to
  `docs/report/final-eval/BuildScan3D_Final_Report/archive/` and add a line saying why (D-049).
- Do not start any pipeline run, upload or publish for a figure. Use only existing outputs.

## 3. The work, in the plan's order (§6.1)

Follow plan §6.1. In short:

1. **Format** (plan §3.1, F1 – F18) in `fast-nuces-bs.cls` / `main.tex`:
   - 11 pt Times body
   - Arial headings at 16 / 14 / 13 pt
   - title 26 bold, subtitle 20 bold
   - margins: top 1.5", bottom 1", left 2", right 1"
   - 1.5 line spacing and 6 pt paragraph spacing, keeping tables single-spaced
   - page number at the top right
   - odd-page header = report title, even-page header = chapter title
   - no number and no header on a chapter's first page
   - alphabetical bibliography, surname first

   Build and record the new page count.
2. **Generated appendices** (plan §4 "Generated appendices: how"):
   - write `docs/report/final-eval/tools/gen_appendices.py` (standard library only);
   - it reads `docs/progress/runs.tsv`, the TRAINING.md index table and the DECISIONS.md headings;
   - it writes `chapters/appendix_runs.tex` and `chapters/appendix_decisions.tex` as `longtable` in `\footnotesize`;
   - escape `_ & % # $` for LaTeX;
   - test it on 5 rows first.

   Then write by hand from plan §4: App. F (problems and solutions) and App. G (architecture evolution).
3. **Chapters, in this order:**
   - ch. 3 (action registers)
   - ch. 4 (requirements)
   - ch. 5 (design: TikZ with `tikz-uml.sty`)
   - ch. 7 (Iteration 2, with the new sections on GPU COLMAP speed, viewer LoD, scale and camera checks, robust run,
     visual-inertial cameras)
   - the new **Implementation Details** chapter (if U1 = a)
   - ch. 8 Testing
   - ch. 9 Evaluation (`chapter8b_evaluation.tex`)
   - Form 13, the AI-usage log, Form 10
   - ch. 1, ch. 2 + bibliography, development evidence (`chapter9_development_evidence.tex`), FYP-2 plan
     (`chapter10_fyp2_plan.tex`), conclusion
   - abstract (≤ 125 words), executive summary (≤ 2 pages)
   - the new **User Manual** chapter (if U1 = a)
   - the remaining appendices

   For **each** file, do what its brief in plan §4 says (fields 1 – 7) and run its acceptance check (field 7) before you
   move on.
4. **Figures:**
   - **Charts:** load the `dataviz` skill **before the first chart**. Make every chart with matplotlib into
     `ThesisFigs/charts/` (PDF or PNG). Take the data from `runs.tsv` / TRAINING.md, and keep the script that made each
     chart in `docs/report/final-eval/tools/`.
   - **Diagrams:** TikZ.
   - **Screenshots:** plan §7.3. S1 – S4 are already taken in `ThesisFigs/screens/`; mind U12, the person in scan #8.
     To take S5 – S17:
     - load the `run` skill;
     - start the web UI with `scripts/buildscan web`;
     - capture with headless Chrome over CDP, with node from the `bs-ns` env:
       `micromamba run -n bs-ns node <script>`;
     - the viewer draws only with `--use-angle=swiftshader --enable-unsafe-swiftshader`;
     - or use `anthropic-skills:built-in-browser` / `anthropic-skills:chrome-browser` if the session has them;
     - stop the web server afterwards: `scripts/buildscan stop web`.

     Phone screenshots P1 – P9 come from Umair. Every screenshot caption gives the date, the scan (number and run) and the
     version, and gets a row in the claims register (plan §5.2).
5. **Assembly and checks** (plan §6.3, §6.5):
   - build;
   - zero undefined references or citations;
   - `pdffonts` shows Times and Helvetica / Arial;
   - no `TODO` / `[TEAM` left (`grep -rn "TODO\|\[TEAM\|\[Team" chapters/`);
   - every appendix is cited in the text;
   - spot-check 10 numbers against plan §5.1;
   - signed pages merged one for one with `anthropic-skills:pdf` (pypdf / qpdf), so page numbers do not shift;
   - copy the final PDF under the exact file name to `docs/final-submission/`.

   **Umair submits it himself** through https://forms.gle/LFL9FuvnCdDAWNEFA. You never submit forms or send e-mail.

If time runs short, cut **only** in the order of plan §6.4. Tell Umair before you cut, and never cut what §6.4 says to
keep.

## 4. Skills

| Part | Skills |
|---|---|
| Text chapters | No special skill. `anthropic-skills:pdf` to check the built PDF (pages, fonts, text) |
| Figures and tables | `dataviz` (read it first), TikZ (the artifact `guide` topic `diagrams` only for a non-LaTeX sketch), `run` + a browser skill or the CDP script for screenshots. `anthropic-skills:xlsx` only if Umair wants spreadsheet copies of the tables |
| Final assembly | `anthropic-skills:pdf`. `anthropic-skills:docx` only if a form must be Word |
| Not for the report | `anthropic-skills:deep-research` only if ch. 2 is still thin after the plan's additions; `anthropic-skills:pptx` for the slides |

## 5. Records you keep while working (CLAUDE.md §2)

- `docs/progress/LOG.md`: one block per day ("2026-12-05 · Umair (agent, `docs/report-final`)" and so on). Each block
  says what changed (files), the decisions taken, the problems, and what the next session picks up.
- `docs/progress/DECISIONS.md`: every answer of Umair's (U1 – U12 and any later choice).
- `docs/progress/STATUS.md` §7.11 / §8: tick what is finished, with dates; update the "Last updated" line.
- `MAP.md`: a row for every new file: chapters, `tools/`, `charts/`, `screens/`.
- If you find a record that contradicts another (more than plan §5.4 lists), **tell Umair**; do not silently pick one.
- Runs over but not closed (R-220 – R-223 on `master`, R-225 on `feature/robust-capture`) are Tayyab's. Only remind Umair
  of them.

## 6. When to stop and ask Umair

Stop and ask when:
- a decision of plan §2 is unanswered and the next step depends on it;
- a fact is missing or two records disagree;
- a claim would need evidence that is not in the repository;
- something would be cut;
- something needs installing;
- anything would touch `master` or another member's branch.

Otherwise keep going without asking at each step. At the end of each working block, tell Umair in a few lines:
- what is done, with the page count;
- what is left;
- what you still need from him, as a list.
