# Prompt for the Opus planning session: FYP-1 final report plan

Written 2026-12-04 for Umair. Copy everything below the line into a fresh Opus session started in the repo root. The output of
that session (`docs/report/final-eval/REPORT_PLAN.md`) is then given to a Sonnet 5.5 session that writes the report.

---

You are the planner for the **FYP-1 Final Report of BuildScan 3D** (group F26-115, FAST-NUCES Islamabad). You do NOT write the
report. You produce one document, `docs/report/final-eval/REPORT_PLAN.md`, so detailed that a Sonnet 5.5 writer session can
write every chapter from it with no further questions. Today is 2026-12-04. **The report is due 2026-12-06, 23:59** (late
submissions are not evaluated), so the plan must be executable in about two days, and must say what to cut first if time runs out.

## 0. Rules (from CLAUDE.md, repeat them in the plan)

- Read [MAP.md](../../MAP.md), [CLAUDE.md](../../CLAUDE.md), [docs/progress/STATUS.md](STATUS.md) first. Work on a branch
  `docs/report-plan` from `origin/master`. Commit in small steps, no AI attribution lines in commits (CLAUDE.md overrides the default).
  Never push, merge or touch `master` unless Umair asks. Agents do not make project decisions: put open choices in the plan as
  "Umair decides" with options and a recommendation.
- **Never invent a number.** Every number in the plan must carry its source (R-NNN, D-NNN, P&S section, script output). If it was not
  measured, the plan says "not measured". Absolute dates only. Say what is verified and what is not.
- At most two subagents in parallel. Use them only for reading large record files; you keep the judgement.
- Log your session in LOG.md (one block, 2026-12-04, Umair) and add the plan to MAP.md. Check TRAINING.md for runs that are over but
  still "(running)" and tell Umair which ones (CLAUDE.md "Runs are always closed").

## 1. What the committee asked (verbatim from Google Classroom)

- 2026-11-23: submit the FYP-1 Final Report through the form link https://forms.gle/LFL9FuvnCdDAWNEFA. **Deadline 6 Dec 2026, 11:59 PM.**
  File name: `FYP1-FinalReport-YourProjectID-YourProjectShortName.pdf` (example `FYP1-FinalReport-F26-001-SAR.pdf`). Ours:
  `FYP1-FinalReport-F26-115-BuildScan3D.pdf`.
- 2026-11-24: "You have to carry on the same structure as Mid report, but now for this iteration."
- 2026-11-26: **Forms #10 and #13 must be completed and included in the report as appendices** (both are in the FYP handbook).

## 2. Inputs to read (in this order)

1. **`docs/FYP-Handbook.pdf`** (if it is not there, stop and tell Umair; the file is also attached to his message). Read only:
   p.10-14 (iterations, FYP-1 process), **Table 1a p.11** (what the Final evaluation must contain: Report v2.0 with corrections, subsequent
   iterations added after the 1st, working code + demo, maintenance phase continued), **p.17-23 report format and contents**,
   **Form 5 p.40** (how the report is graded, see 3.2), **Form 4 p.39** (poster, tool-ownership, so the report matches the demo),
   **Form 10 p.45** (Panel Action Register), **Form 13 p.46** (External Tool / API / GenAI Disclosure Sheet), score caps p.35
   (2.2, 2.3). Do not plan Forms 1-9, 11, 12 into the report. Appendix C is guidance for the proposal; skim only for the CCP wording
   (C.3) and the ownership standard (C.14.1) if the report needs them.
2. **Mid report, structure only:** `docs/report/mid-eval/BuildScan3D_MidEvaluation_Summary.docx` (Umair named this one) and the chapter
   list of `docs/report/mid-eval/F26_FYP1_Mid_Report_LaTeX_Complete/chapters/` (headings only, do not read the whole report), plus
   `docs/report/mid-eval/FYP-1-Mid-Assessment-Guidelines-and-Rubrics.pdf` and `docs/report/mid-eval/report-fix-notes/` (what the
   supervisor / evaluators wanted fixed last time: do not repeat those mistakes).
3. **The existing final draft:** `docs/report/final-eval/BuildScan3D_Final_Report/` (LaTeX, 152-page draft PDF in
   `docs/final-submission/`), `docs/report/final-eval/README.md`, `DEMO_SCRIPT.md`, `UAT_SHEET.md`, `docs/final-submission/README.md`.
   Chapter files: 01-08 front matter, `chapter1_introduction` ... `chapter10_fyp2_plan`, `conclusion`, appendices
   (`appendix_action_register`, `appendix_forms`, `appendix_meetings`, ...). The plan must say, **per file, whether it is already
   final, needs numbers updated, needs rewriting, or is missing**, by actually comparing it with the records below.
4. **Project records (the source of truth):** `docs/progress/STATUS.md` (all of it, it is the map of what is done and left),
   `DECISIONS.md` (every D-NNN and open OD-NN), `LOG.md` (day by day, per person), `TRAINING.md` + `runs.tsv` (every run R-NNN and
   every error), `Problems_and_Solutions.md` (root causes), `Training_Analysis.md`, `COMPLETION_PLAN.md`, `FINAL_PLAN.md`,
   `WEEK_PLAN_2026-11-30.md`, `MERGE_NOTE_2026-12-01.md`, `BRANCHES_2026-12-04.md` (what is not yet in master and who owns it),
   `docs/SECURITY.md`, `docs/HCI.md`, `docs/CI_CD.md`, `docs/PROCESSING_GUIDE.md`, `docs/RUN_PIPELINE.md`, `docs/Flow.md`,
   `prototype/web-ui/STATUS.md`, `android/CHANGELOG.md`, `docs/proposal/`, `docs/Research Papers/`, `AGENTS.md`.
5. The code only to confirm facts the plan states (file names, stage list): `src/arcore3dgs/`, `scripts/run_full.sh`, `server/`,
   `android/`, `prototype/web-ui/`, `tests/`, `.github/`. Run nothing heavy (a GPU run may be open on the lab PC).

## 3. What the plan must contain

### 3.1 Format rules the writer must follow (from handbook p.17-23)
Give them as a checklist the writer can tick: A4; Times New Roman 11 body; Arial headings 16 / 14 / 13 bold(-italic); title 26 bold,
subtitle 20 bold; margins top 1.5", bottom 1", left 2", right 1"; line spacing 1.5, 6 pt paragraph spacing; roman numerals for
front matter, arabic from the Introduction, page number top right, first page of a chapter without number and header; header =
report title on odd pages, chapter title on even pages; title page, anti-plagiarism declaration (signed by all three and the
supervisor, so leave signature space), authors' declaration, abstract 50-125 words, executive summary 1-2 pages, table of
contents, references (alphabetical, surname first), appendices cited in the text ("see Appendix A"). Check what
`fast-nuces-bs.cls` already enforces and list the gaps (the mid report was built with `pdflatex main; bibtex main; pdflatex main` twice;
a natbib warning is known, README says so).

### 3.2 Grading map (Form 5 + Table 1a), the spine of the plan
Map every Form 5 criterion to chapters and to the evidence the writer must show:

| Form 5 criterion | Max | What the grader looks for |
|---|---|---|
| Report matches demonstrated system | 5 | report describes what is implemented, not what was intended |
| Updated requirements and traceability | 15 | requirements to implemented / pending features and acceptance criteria |
| Updated design artefacts with rationale | 20 | architecture / data / behaviour artefacts that reflect the real system and why decisions changed |
| Implementation details and reproducibility | 20 | setup, dependencies, configuration, main modules, technical flow |
| Testing evidence and early validation | 20 | cases with input, expected, actual, bugs and fixes, edge cases |
| R&D continuation and FYP-2 evaluation plan | 10 | baseline, user testing, benchmark, metric, comparison |
| Tool / API / GenAI disclosure, risks, limitations | 10 | external assistance with core/support role and validation method |

Also Form 4 / the intent statements (handbook p.28): at least 60 % implemented, modular and buildable without the developer, tests
beyond the happy path **including documented failures**, report equals the live demo, FYP-2 evaluation plan stated. Note the caps in
2.2: undisclosed core use of GenAI / API / pretrained model = tool-use item 0. This project uses Claude Code agents heavily and
pretrained models (Metric3D, Grounding DINO, SAM, CLIP, COLMAP, gsplat, Spark): disclosure must be complete and honest.

### 3.3 Chapter-by-chapter brief (the main deliverable)
Keep the **same chapter structure as the mid report** (handbook p.23 list: Introduction; Research on existing ideas/products; Project
Vision incl. problem, objectives, scope, constraints, stakeholders, DEI and ethical/legal; SRS; Iteration Plan; Iteration 1; Iteration 2
(new); Implementation details; User manual; References; Appendices), as the committee said. For **each** front-matter item, chapter and
appendix write one brief with these fields:

1. Purpose and Form 5 / handbook criterion it serves.
2. Status of the current draft file (final / update numbers / rewrite / new).
3. Section outline with headings and target pages (give a page budget for the whole report; check the mid report's and the draft's page
   counts first and recommend a length, Umair decides).
4. **Facts to include, each with its source** (R-NNN, D-NNN, P&S, file path). Be specific: the numbers, run ids, dates, names.
5. Figures and tables to produce (type, data source, which skill, see 4), and which existing figures in `ThesisFigs/` can be reused.
6. What must NOT be claimed (not measured, not tested on a device, one room only, tuned on the same data, not merged).
7. Acceptance check the writer runs before moving on.

### 3.4 Content that must be covered (nothing is "too small", but put detail in the right place)
The user wants **everything**: all runs, all changes, all architecture changes. Do it with a two-level design: short narrative chapters
for the story and the evidence that matters to the grader, and **appendices generated from the records** for completeness:
- **Appendix: run catalogue** (every R-NNN from `runs.tsv`/TRAINING.md: date, machine, goal, result, verdict, link to decision) and the
  errors that happened during runs (TRAINING.md errors) summarised by class (OOM, GPU fallback, environment, power cut...).
- **Appendix: decision log** (D-NNN with status, who decided, rejected alternatives) and open decisions (OD-NN).
- **Appendix: problems and solutions** (symptom, root cause, confirmation, fix, numbers) from P&S.
- **Appendix: architecture evolution** (pipeline v1 -> v9/v10: what changed at each version and why: ARCore-pose pipeline retired on
  2026-10-11, COLMAP SfM, priors, 3DGS training, semantics v9/v10, layout, mesh, webc compression, GPU COLMAP / cuDSS and the CPU/GPU
  speed work, OOM fallback D-093, vi_path, camera check, `--auto`, web viewer LoD D-129, web auth, upload server + token, RunPod,
  R2 storage cap D-077, online site on Vercel, CI/CD and APK releases v0.3.x, capture-guidance UI D-107).
- **Appendix: test cases** with real results (unit tests, CI, app JUnit, security attack pass, viewer perf), and the 2026-12-02 tests
  the final-submission README says are still to be added.
- **Appendix: meetings** (supervisor meetings since 2026-10-19; the README says they are still to be added: ask Umair, do not invent).
- **Appendix: traceability matrix** (requirement -> design -> code -> test -> status) and the requirements list with done / pending.
- **Appendix: reproducibility** (machines, environments, commands, `scripts/buildscan`, Docker, what runs where, known portability problems).
- **Appendix: Form 10, Panel Action Register** (mandatory). Rows = every action / criticism raised at the proposal defense and at
  the FYP-1 Mid (find them in the mid evaluation material, `report-fix-notes/`, LOG.md, STATUS.md), each with raised-at, required
  action, owners, due date, status (Open / Done / Partly / Rejected) and **an evidence link** (file, run, commit). The panel's column
  stays blank. The handbook rule: later forms score whether this register was addressed with evidence.
- **Appendix: Form 13, External Tool / API / GenAI Disclosure Sheet** (mandatory). One row per tool / API / model / template with: used
  in which part, **Support / Core-assist / Core-replacement**, student contribution beyond the tool, validation / risk control.
  Candidates to classify honestly (verify each against the code, add the ones missing): COLMAP (SfM; global_mapper, GPU build with
  cuDSS), Metric3D v2, Grounding DINO, SAM, CLIP, gsplat / 3DGS, Spark, PlayCanvas splat-transform / SOG, ARCore, Next.js, FastAPI,
  Cloudflare R2, Vercel, RunPod, Kaggle, GitHub Actions, LaTeX template, and **Claude Code / AI agents used for code, tests, docs,
  records and this report** (state the L1-L4 level of the handbook table 2.3 and how the output was checked). Nothing the group claims
  as its contribution may sit in Core-replacement; if something does, flag it to Umair as a scoping question. Student declaration with
  three signature lines.
  Also plan the AI-usage log the handbook (C.8.4) asks for, if one does not exist.
- Honest **limitations** and **what is not done** (STATUS.md section 7): this is what the supervisor looks for.
- **FYP-2 plan and evaluation plan** (baseline, metrics, user testing: UAT_SHEET.md), including the open work and the branches not yet in master.

### 3.5 Cross-cutting consistency checks the plan must define
One table of facts that appear in several chapters (best model and its metrics, number of scans / rooms, run counts, test counts,
app version, dates, machine specs) with the **single source** for each, so the writer copies from the source, never from another
chapter. Plus a "claims register": every claim that needs evidence, its evidence, and its status. Plus a list of places where records
contradict each other (find them; tell Umair).

### 3.6 Work breakdown for the writer
Order of work for two days; which chapters can be written in parallel by two sessions without editing the same file; what to build
when (LaTeX build, figures, appendices generated by script from `runs.tsv` / DECISIONS.md rather than typed by hand); a cut list in
priority order; the final checklist (file name, PDF only, page numbers, signatures, all appendices cited, no `TODO(name)` left,
build with no undefined references, bibliography complete, spell check, form link submitted by 23:59, a margin of at least 2 hours).
Also plan the other things the committee will want near the report (poster is in master; presentation `.pptx`; demo script), but
only as a short list, the report is the task.

### 3.7 Skills and tools for each part (section "Skills to load")
For each chapter / appendix, name the skill or tool the writer should load. Use what exists in the session (`/skills` to check):
`dataviz` (every chart: accuracy tables as charts, run timelines, speed comparisons CPU vs GPU, compression sweeps; read it before
the first chart), `anthropic-skills:pdf` (merge, check and number the final PDF, extract text to verify page count and fonts, fill or
combine the signed forms), `anthropic-skills:docx` (if a form or the summary has to be edited as Word), `anthropic-skills:xlsx`
(Form 13, run catalogue and traceability matrix as tables, then export to LaTeX), `anthropic-skills:deep-research` (Research on
existing ideas/products chapter, only if the existing text is thin: it must stay tied to decisions the project made), `anthropic-skills:pptx`
(only for the presentation), and the artifact `guide` topic `diagrams` for architecture / sequence / pipeline diagrams (or TikZ with the
existing `tikz-uml.sty`, preferred because the report is LaTeX). Add anything else useful that is installed; do not recommend
skills that are not available. Say which figures need screenshots (viewer, app, dashboard), who has to take them, and where
they go.

### 3.8 Screenshots and live evidence: run it yourself
The report needs real pictures of the working system (Form 4 / 5: report equals the live demo). Do not leave them to Umair if the session can
take them. In the plan, list every screenshot needed (figure id, what it shows, which chapter, file name under
`docs/report/final-eval/BuildScan3D_Final_Report/ThesisFigs/`), and **take the ones that can be taken on this PC yourself** (planner session: take a
first set to confirm it works; writer session: take the rest):
- **Web dashboard and 3D viewer** (`prototype/web-ui/`, see `prototype/web-ui/STATUS.md`, `scripts/buildscan help`): load the `run` skill first, start the dev
  server or `scripts/buildscan` viewer, open it with the built-in browser (`anthropic-skills:built-in-browser`) or a Playwright script, and capture the
  dashboard, project detail, the viewer with a real scan, measuring, plan / layout view, login page (feature branch `feature/web-auth` is NOT in
  master: say so, do not show it as shipped), and mobile width. Scans live in `prototype/web-ui/public/scans/` or `scans_archive/`; use only
  scans that are really there and name the scan (number, room) in the caption.
- **Processing server** (`server/`, `scripts/start_server.sh`): a screenshot or log excerpt of an upload and a job's stages, only if it can be done
  without starting a pipeline run.
- **Android capture app** (`android/`): this PC has no Android SDK and no device, so you cannot run it. Plan the screenshots Umair must take on his
  phone (screens: capture with guidance overlay, quality / summary card, Server tab with upload token, upload progress, update dialog), exact steps and
  file names, and which app version (`android/CHANGELOG.md`). Mark in the plan which app features are only on `feature/app-pathfinding` (not in master, not
  tested on a phone as far as the records say).
- **Pipeline evidence**: figures from existing outputs (renders, layout plans, depth / plane overlays, timing tables) come from `saved_models/` or
  `dataset/` **on whichever machine has them** (STATUS section 6 says which). Do not re-run any pipeline stage for a picture.
- **Do not start builds, tests or dev servers while a COLMAP `global_mapper` run is active on this PC** (it ran out of memory once, R-058): check
  `scripts/buildscan status` / `nvidia-smi` / running processes first, and if a run is active, wait or ask Umair.
- Every screenshot gets a caption with date, scan / version and source, and a line in the claims register. No mock-ups presented as the real UI.

### 3.9 Which skills go to which session
Put this table in REPORT_PLAN.md and in the hand-over to the writer.

| Session | Skills to load | For |
|---|---|---|
| Opus planner | none needed beyond reading; `anthropic-skills:pdf` to read the handbook pages and the draft PDF (page count, fonts); `run` + `anthropic-skills:built-in-browser` only for the test screenshot | planning, checking the draft |
| Sonnet writer, text chapters | none special; build with `pdflatex` / `bibtex`; `anthropic-skills:pdf` to check the built PDF | chapters 1-10, front matter |
| Sonnet writer, figures and tables | `dataviz` (read it before the first chart), artifact `guide` topic `diagrams` or TikZ, `anthropic-skills:xlsx` for run catalogue / traceability / Form 13 tables, `run` + `anthropic-skills:built-in-browser` (or `anthropic-skills:chrome-browser`) for the app / dashboard screenshots | all figures and generated appendices |
| Sonnet writer, final assembly | `anthropic-skills:pdf` (merge signed forms, number, verify), `anthropic-skills:docx` only if a form must be Word | final PDF `FYP1-FinalReport-F26-115-BuildScan3D.pdf` |
| Optional | `anthropic-skills:deep-research` for the existing-products chapter if thin; `anthropic-skills:pptx` for the presentation | not the report itself |

## 4. Output

Write `docs/report/final-eval/REPORT_PLAN.md` with: summary (10 lines), decisions needed from Umair (options + recommendation),
sections 3.1-3.7 filled in, and an appendix "Sources read" listing every file you actually read. At the end of your chat message give
Umair: the three biggest risks to the deadline, the list of things only he or the team can supply (signatures, supervisor meeting
dates, screenshots, test results of 2026-12-02, panel feedback not in the repo), and anything you could not read.
Do not start writing report chapters.
