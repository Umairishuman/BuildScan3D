# FYP-1 Final Report: plan for the writer sessions

Written 2026-12-04 by the planner (Opus agent for Umair, branch `docs/report-plan` from `origin/master` `c725b81`), following
`docs/progress/REPORT_PLAN_PROMPT.md` (on `origin/docs/branch-overview-2026-12-04`). **This file plans the report; it writes no
chapter.** The writer is a Sonnet 5.5 session (or two in parallel, section 6). **Deadline: 2026-12-06 23:59**, file
`FYP1-FinalReport-F26-115-BuildScan3D.pdf`, through https://forms.gle/LFL9FuvnCdDAWNEFA. Late submissions are not evaluated.

## 0. Summary (read this first)

1. A 152-page draft exists (`docs/final-submission/FYP1-FinalReport-F26-115-BuildScan3D.pdf`, built 2026-12-02 21:13) from
   `docs/report/final-eval/BuildScan3D_Final_Report/`. It is good and mostly honest. **Do not rewrite it: update it.**
2. The draft follows the mid report's structure (as the committee asked, 2026-11-24). Two handbook chapters have no chapter
   of their own: **Implementation Details** and **User Manual** (handbook p.23). Decision U1.
3. The biggest content gaps:
   - **Umair's speed work is missing entirely:** GPU COLMAP (R-061, R-101, R-105 – R-116, D-078, D-082, D-093). This was
     the mid feedback "optimisation".
   - **Viewer level of detail is missing** (R-166, R-201, R-202, D-129). It is merged, opt-in.
   - The scale result R-194 / R-195 is not in the report.
   - Tests: the draft lists 23 test files; `master` has 33 test files and **621 passing tests** (CI run 46934557526).
   - Form 10 and Form 13 are placeholders.
   - There is no AI-usage log (handbook C.8.4).
   - The bibliography has 12 entries and only 4 are cited in the text.
4. **Format does not follow the handbook** (section 3.1): 12 pt instead of 11, margins, 1.15 line spacing, Times headings,
   page number at the bottom centre, wrong header rule. The abstract has about 230 words (limit 50 – 125).
5. **This PC has no TeX** (no `pdflatex`, `bibtex`, `latexmk` or `tectonic`). The writer builds on a PC that has TeX, or
   installs it in a micromamba env. Decision U4.
6. **Nothing from the 2026-12-02 phone end-to-end test is recorded** anywhere: no TRAINING entry, no LOG entry, and the
   checklist boxes in `CHECKS_FOR_UMAIR.md` §G are empty. Exit gate (a) stays "Partial" unless Umair supplies the results.
7. **Supervisor meetings since 2026-10-19 and the mid-evaluation feedback wording are not in the repository.** Only Umair
   can supply them. The draft's two dated meetings contradict the mid-report decision ("no dates recorded").
8. Runs still open on `master`: R-220, R-221, R-222 and R-223 (Tayyab, 3070 PC). R-220 and R-223 are closed on
   `origin/feature/robust-capture`; R-225 is open there. They are Tayyab's to close (section 9).
9. The work order (section 6):
   - **Day 1 (2026-12-05):** decisions, format fixes, generated appendices, the chapter updates in parallel.
   - **Day 2 (2026-12-06):** screenshots, forms, signatures, build, checks.
   - **Submit by 21:00**, which leaves a margin of at least 2 h.
10. Cut list, if time runs out: section 6.4.

## 1. Rules for every writer session (from CLAUDE.md; they override defaults)

- Read `MAP.md`, `CLAUDE.md`, `docs/progress/STATUS.md` §7.11, then this plan.
- Work on branch `docs/report-final` from `docs/report-plan`, or from `master` after this plan is merged.
- Commit in small steps. **No AI attribution lines in commits or PR texts.**
- Never push, merge or touch `master` unless Umair says so in that session. Pushing a `docs/` branch is allowed (D-108).
- **Agents do not decide.** Every open choice goes to Umair as options plus a recommendation, and is recorded in
  DECISIONS.md with "By: Umair".
- **Never invent a number.** Every number in the report comes from the single source in section 5.1, or from the R-NNN /
  D-NNN / P&S entry it names.
  - Not measured → write "not measured".
  - Measured on one room, desktop only, tuned on the same data, or not merged → say so.
  - Absolute dates only (`6 December 2026`), never "today".
- **No fabricated process evidence:** no invented meetings, approvals, test passes or panel comments. A missing input
  stays a visible placeholder `[TEAM: ...]` until Umair supplies it, and the final check (section 6.5) refuses any left over.
- At most two agents at a time (D-112).
- Do not run builds, tests or dev servers while a COLMAP `global_mapper` runs on the lab PC (R-058). Check first with
  `scripts/buildscan status`, `nvidia-smi` and `ps aux | grep colmap`. On 2026-12-04 the GPU was busy with a non-project
  training run (`teamtrace_ft`), not COLMAP.
- Log the session in `docs/progress/LOG.md` (one block per day and person) and update `STATUS.md` §7.11 / §8 and `MAP.md`
  when a file is added.
- Text style: plain, short sentences, no marketing words. The handbook treats "Generic/GenAI R&D text" as a red flag (mid
  rubric). Rewrite paraphrase-like passages. Known ones are listed per chapter in section 4.

## 2. Decisions needed from Umair (options, recommendation first)

| # | Question | Options | Recommendation |
|---|---|---|---|
| U1 | Chapter structure: the committee said "same structure as Mid report", and the handbook p.23 lists Implementation Details and User Manual as chapters | (a) Keep the mid order and add two short chapters, "Implementation Details" (after Iteration 2) and "User Manual" (before the Conclusion); (b) keep the mid order exactly and put both in appendices with a mapping table; (c) restructure to the handbook list | **(a)**. It keeps the mid structure and adds what Form 5 scores: "Implementation details and reproducibility" (20) and "Report matches the demo". Both chapters mostly move existing text and add screenshots |
| U2 | Page budget. Mid report: 112 pages (`mid-eval/.../main.pdf`). Draft: 152 | (a) Body about 100 pages and generated appendices about 60 (total about 160 – 170); (b) compact: body 85, appendices only as index tables (about 120); (c) no limit | **(a)**. The user wants everything recorded, and the appendices carry it in tables (one line per run or decision) without lengthening the story |
| U3 | Placement of the run catalogue, decision log, P&S and architecture evolution | (a) Generated appendices (script from `runs.tsv` / DECISIONS.md); (b) typed by hand | **(a)**. It is reproducible and cannot drift from the records |
| U4 | Where the PDF is built (no TeX on this PC) | (a) Install TeX Live in a micromamba env on this PC (`micromamba create -n bs-tex -c conda-forge texlive-core` or `tectonic`; needs network, roughly 1 – 2 GB, 15 – 30 min, not tested); (b) build on Tayyab's 3070 PC (built the 2026-12-02 PDF); (c) Overleaf upload of the folder | **(b)** for the final build, **(a)** as a backup started on day 1 so the writer can check builds. Not installed by the planner: it needs your OK (disk, and a large download on the lab network) |
| U5 | Mid-evaluation feedback wording (the draft says "sent by the FYP Committee on 4 November 2026", three points: optimisation, design diagrams, reproducibility) | (a) Umair confirms it from the email and gives a screenshot like `proposal-feedback-email.png`; (b) keep it without evidence | **(a)**. Form 10 needs an evidence link, and the records hold no copy of this email (no LOG or DECISIONS entry) |
| U6 | Supervisor meetings | (a) Umair lists the real meetings since 2026-10-19 (date, agenda, attendees); if dates were not recorded, write "date not recorded"; (b) only the mid-report wording | **(a)**. The draft's "14 October / 19 October" contradicts the mid brief's decision 11 ("exactly two ... no dates were recorded"): Umair confirms or removes the dates |
| U7 | Form 13 category of Claude Code (agents wrote "a large part of the code", chapter 9 statement) | (a) Core-assist, handbook level **L3** (heavy core assistance; students add pipeline design, evaluation, integration and decisions), with the validation evidence; (b) L2 (assisted development); (c) list the CCP-relevant modules one by one with their owner and how they were checked | **(a) + (c)**. L2 understates what chapter 9 already says, and under-disclosure sets the tool-use item to 0 (handbook 2.2). The per-module list is what C.14.1 asks every member to defend. **Scoping question for the team:** no module may sit in Core-replacement, so every member must be able to explain and modify their owned modules (C.14.1) before the demo |
| U8 | AI-usage log (handbook C.8.4, countersigned by the supervisor) | (a) New appendix generated from the records: LOG blocks marked "(agent)", DECISIONS "By" lines, TRAINING "who", grouped by activity (C.8.4 table) and CCP relevance, each with how it was checked; (b) a short paragraph only | **(a)**, about 2 – 3 pages. It says honestly that the log was reconstructed from records kept during the work (the handbook prefers a log kept while working; the records were kept daily, so they are a fair source) |
| U9 | Form 10 owners and due dates (not in the draft) | (a) Owner = the member whose module it is (Umair: app, server, speed; Tayyab: pipeline, layout, semantics; Zaid: compression, viewer, CI); due = FYP-2 week from chapter 10; (b) team for every row | **(a)** |
| U10 | Status of `feature/web-auth` (Zaid, sign-in) and `feature/app-pathfinding` (Umair, capture guidance) | (a) Describe both as "built on a branch, not merged, not tested on a phone / by users", with no screenshots presented as the shipped product; (b) merge before submission | **(a)**. Merging needs the owner and a phone test (D-126). The report must equal the live demo |
| U11 | Which models are shown as the headline | (a) Main room: R-136 automatic (raw 24.61 / aligned 25.33) plus R-196 (no camera refinement, raw 25.36); featureless: R-199 marked "cameras by hand (R-193)" and R-145 automatic; (b) only the old best model R-023 / v9_e2e | **(a)**, with raw next to aligned everywhere (STATUS 7.9, 2026-12-02 item) |
| U12 | Scan in the viewer screenshots | scan #8 shows a person (the planner's test screenshot, `viewer-scan008-r1119c-2026-12-04.png`); privacy rules PR1 / PR2 (docs/SECURITY.md) | Use a view without the person, or crop it, or get that person's consent. Recommend the main room (`newroom`) or scan #6 views without people |

## 3. Requirements the report must meet

### 3.1 Format checklist (handbook p.17 – 23) and what the class already does

The class is `fast-nuces-bs.cls`, loaded as `\documentclass[openany]{fast-nuces-bs}`, plus `mathptmx` in `main.tex`. The
writer ticks every row. Changes go into `fast-nuces-bs.cls` / `main.tex` only. The mid-eval copy stays frozen.

| # | Handbook rule | Now (checked 2026-12-04) | Fix |
|---|---|---|---|
| F1 | A4 | `a4paper` | ok |
| F2 | Body Times New Roman 11 pt | 12 pt (`\LoadClass[12pt,...]{book}`); Times via `mathptmx` (PDF fonts: NimbusRomNo9L) | `11pt`. Expect about 10 % fewer pages |
| F3 | Headings Arial: H1 16 bold, H2 14 bold, H3 13 bold-italic | Times, book defaults | `\usepackage[scaled]{helvet}`; `titlesec` (already loaded) `\titleformat` for chapter, section and subsection in `\sffamily` at 16 / 14 / 13 pt, the last `\bfseries\itshape` |
| F4 | Title 26 bold, subtitle 20 bold | title 24 (`\fontsize{24}` in the class `\maketitle`) | 26 bold; subtitle "FYP-1 Final Report" at 20 bold |
| F5 | Margins top 1.5", bottom 1", left 2", right 1" | 2.5 / 2.5 / 3 / 3 cm | `geometry`: `top=1.5in, bottom=1in, left=2in, right=1in, includefoot` → check that the header fits (`headheight`) |
| F6 | Line spacing 1.5, paragraph spacing 6 pt | `\linespread{1.15}`, `\parskip 0.5em` | `\onehalfspacing` (setspace is loaded); `\setlength{\parskip}{6pt}`. Tables and long tables keep `\singlespacing` inside their environments, or the appendices double in length |
| F7 | Quotations of 4 or more lines indented by 5 spaces | none in the draft | ok, or use `quote` |
| F8 | Front matter in roman numerals; arabic from the Introduction | `\pagenumbering{roman}` / `{arabic}` in `main.tex` | ok |
| F9 | Page number top right; first page of a chapter without number and header | footer centre (`\fancyfoot[C]{\thepage}`); `plain` style keeps the footer | `\fancyhead[R]{\thepage}`, no footer; `\fancypagestyle{plain}{\fancyhf{}}` |
| F10 | Header: report title on odd pages, chapter title on even pages | odd = section mark, even = chapter mark | `\fancyhead[LO]{\footnotesize BuildScan 3D: FYP-1 Final Report}`, `\fancyhead[LE]{\footnotesize\leftmark}` (`twoside` is the book default, so odd and even differ) |
| F11 | Title page followed by a blank page | `openany`; check the class | add `\cleardoublepage` / an empty page after the title page |
| F12 | Students' Submission, Anti-Plagiarism Declaration signed by all three and the supervisor (space left), Authors' Declaration | files 01 – 03 exist | check that 02 has signature and date lines for 3 students and the supervisor (handbook p.19 layout) |
| F13 | Abstract 50 – 125 words on its own page after the title page | about 230 words (`04_abstract.tex`) | rewrite to 100 – 120 words (section 4) |
| F14 | Executive summary 1 – 2 pages | about 1 page | update the numbers |
| F15 | Table of contents | yes | ok |
| F16 | References alphabetical, surname first | `IEEEtran` style (numbered, order of citation); natbib loaded with both `numbers` and `authoryear` (known natbib error, README) | Recommended: `\bibliographystyle{plainnat}` with `numbers` removed from the natbib options (alphabetical, author-year), which also removes the natbib error. Check that every `\cite` still works |
| F17 | Appendices cited in the text ("see Appendix A") | some are, not all | every appendix gets at least one `Appendix~\ref{...}` in a chapter (final check) |
| F18 | File name `FYP1-FinalReport-F26-115-BuildScan3D.pdf`, PDF only | file exists in `docs/final-submission/` (draft) | copy the final `main.pdf` there |

After F2, F5 and F6 the page count changes. Measure it before cutting anything (section 6.4).

### 3.2 Grading map: Form 5 (report) and Form 4 / handbook p.28 (demo), the spine of the plan

| Form 5 criterion (max) | What the grader looks for | Where in the report | Evidence the writer must show |
|---|---|---|---|
| Report matches demonstrated system (5) | Implemented modules, not intended ones | Every chapter; claims register (5.2); User Manual (new) | Screenshots of the real system dated 2026-12-04 / 05 with scan and version in each caption; branches not merged named as such (U10) |
| Updated requirements and traceability (15) | Requirements mapped to implemented / pending features and acceptance criteria | Ch. 4 Requirements; App. Traceability | FR / NFR table with status Done / Partial / Pending, acceptance check, code file, test ID, evidence (R / D); NFR table from ch. 8b updated (NFR5 with R-166; NFR3 with R-158 / R-101 / R-188) |
| Updated design artefacts with rationale (20) | Architecture, data and behaviour artefacts of the real system; why the design changed | Ch. 5 Design; App. Architecture evolution (new); App. Diagrams | TikZ diagrams of the current system: deployment (lab PC, 3070 PC, Vercel, R2, phone), pipeline stages incl. `analyze` / `sensor` / `densify` / `webc`, the job state machine with the GPU lock, the sequence from upload to publish, the data design (`scan.json`, `auto.json`, `runs.tsv`); design-evolution table v1 → v9 / v10 with D-ids |
| Implementation details and reproducibility (20) | Setup, dependencies, configuration, main modules, technical flow | Ch. Implementation Details (new); App. Reproducibility | `scripts/setup_linux.sh`, envs, `scripts/buildscan`, `run_full.sh` stages, `.env` keys, machines (section 5.1); a repeated run (R-037 vs R-023; R-188 vs R-136) |
| Testing evidence and early validation (20) | Cases with input, expected, actual, bugs and fixes, edge cases | Ch. 8 Testing; App. Test cases | CI 621 passed / 1 skipped (run 46934557526); test files per module (33); failure tests (capture gate, robust run, GPU fallback, security); documented failures (R-158 wrong plan, R-109 OOM → D-093, R-161 `webc` false success, SOG v3 needles R-155) |
| R&D continuation and FYP-2 evaluation plan (10) | Baseline, user testing, benchmark, metric, comparison | Ch. 10 FYP-2 plan | Baselines named (section 4, ch. 10), metrics with targets, UAT sheet, rooms, the branches waiting to be merged |
| Tool / API / GenAI disclosure, risks, limitations (10) | External help with core / support role and validation method | Ch. 9 Development evidence; App. Form 13; App. AI-usage log (new); Risk register; Limitations | Form 13 complete (U7); AI-usage log (U8); risk register updated; limitations list (STATUS §9 plus section 5.2 "not claimed") |

Form 4 and handbook p.28 intent statements also apply:
- at least 60 % of the committed scope implemented: show it with the requirements status count;
- modular and buildable without the developer: reproducibility appendix;
- tests beyond the happy path, including documented failures;
- report = live demo;
- FYP-2 evaluation plan stated;
- "Previous mid / proposal actions addressed" (Form 4, 10 marks): Form 10.

The handbook 2.2 caps apply:
- Undisclosed core use of GenAI / API / pretrained model sets the tool-use item to 0. This project uses Claude Code agents
  heavily and pretrained models (Metric3D, DA3, Grounding DINO, SAM, CLIP, ALIKED / LightGlue, VGGT for one test) and core
  tools (COLMAP, nerfstudio / gsplat, Spark, splat-transform). All of them must be in Form 13.
- "Only polished diagrams without design reasoning" caps design at 50 %, so every diagram has a rationale paragraph with
  its D-ids.

## 4. Chapter-by-chapter brief

Status codes:
- **F** = final as is;
- **N** = update numbers / facts;
- **R** = rewrite (parts);
- **M** = missing, to write.

Page targets assume 11 pt and 1.5 spacing (U2 (a)). "Rendered no." is the chapter number in the PDF if U1 (a) is chosen.
The order follows the mid report (`main.tex` input order) plus the two new chapters.

Every brief has seven fields: purpose, status, outline, facts with sources, figures and tables, do not claim, acceptance
check. Facts are given once in section 5.1. Briefs point there instead of repeating.

### Front matter

**01 Students' Submission** (`01_students_submission.tex`)
1. Purpose: handbook p.19.
2. Status: F. The months were changed to December.
3. Outline: one page.
4. Facts: title, "FYP-1 Final Report", F26-115, names, session 2023 – 2027 (`main.tex`).
5. Figures: none.
6. Do not claim: nothing.
7. Check: the names and roll numbers match `main.tex`: Muhammad Umair 23I-0662, Zaid Fareed 23I-0829, Muhammad Tayyab
   23I-0636, supervisor Mr. Furqan Nasir.

**02 Anti-Plagiarism** / **03 Authors' Declaration**
1. Purpose: handbook p.19, signatures.
2. Status: N. 02 must have the handbook text, three student blocks (name, signature) and the supervisor block, and a
   date line.
3. Outline: one page each.
4. Facts: none.
5. Figures: none.
6. Do not claim: no typed signatures. Signatures go on the printed page, which is scanned and merged (section 6.5), or
   are drawn by the members.
7. Check: four signature lines; title filled in.

**04 Abstract**
1. Purpose: handbook p.20, 50 – 125 words.
2. Status: **R** (about 230 words now).
3. Outline: one paragraph, 100 – 120 words. Problem → method (phone video + ARCore → SfM with lens and gravity → 3DGS with
   priors → layout, labels, mesh, plan → web viewer, one automatic command) → results → conclusion.
4. Facts (choose 3, all from 5.1):
   - main room raw / aligned PSNR (R-136 or R-196);
   - tape −1.86 % (R-136);
   - web files 92 % smaller (R-139) or `.sog` 18 – 28 % smaller than `.spz` (R-182);
   - 106 min on an RTX 3070 (R-136).
5. Figures: none.
6. Do not claim: "real-time", "fully automatic from the phone" (the phone path is not tested end to end), "general
   accuracy" of labels.
7. Check: count words (`detex 04_abstract.tex | wc -w`, or by hand) ≤ 125.

**05 Acknowledgments**
- Status: F. Check: no invented names.

**06 Executive Summary**
1. Purpose: handbook p.20, 1 – 2 pages, the reference during the presentation.
2. Status: **R** in part.
   - The "Research" paragraph ("no system has combined ...") is an unsupported and GenAI-sounding claim. Replace it with
     the gap that ch. 2 actually shows, citing Polycam / Luma / Scaniverse only if ch. 2 discusses them.
   - Update "Status" with R-196, R-199 / R-193, R-158 and the GPU COLMAP numbers (R-101).
   - Remove `% TODO(Umair)`. Change the phone end-to-end sentence only if U-supplied results exist.
3. Outline: Problem · Approach · Status (5 bullets with numbers) · What is not done · Risks · FYP-2.
4. Facts: section 5.1, rows K1 – K14.
5. Figures: none.
6. Do not claim: anything in 5.3.
7. Check: every number appears in 5.1 with the same value; at most 2 pages.

**07 Abbreviations**
- Status: N. Add: SOG, LoD, DA3, VI (visual-inertial), BA, GP (global positioning), cuDSS, R2, UAT, CCP, OOM.
- Remove: YOLOv8 / MEP if present.

**08 Document Control**
- Status: N. Version 1.0 on 6 December 2026, "Team". Row 0.9 already names AI assistance: keep it.

### Chapter 1: Introduction and Project Vision (`chapter1_introduction.tex`, about 7 pages)
1. Purpose: handbook p.23 items 1 and 3 (Problem, Business Opportunity, Objectives, Scope, Constraints, Stakeholders
   summary and goals, DEI and ethical / legal); Form 5 "matches system".
2. Status: N plus one missing subsection, **Business Opportunity** (handbook 3.2): who pays and why. Write it from the
   proposal v4 (`docs/proposal/BuildScan3D_FYP_Proposal_v4.docx`), not invented market figures. "Stakeholders" needs
   "Key High-Level Goals and Problems of Stakeholders" as a table (handbook 3.6.2).
3. Outline: Overview · Problem Statement · Business Opportunity (new, ½ page) · Objectives (as in the proposal, each marked
   met / partly / not, pointing to ch. 8b) · Scope (in / out: MEP and X-ray out, D-033; Redis / Mongo out, ch. 3 change
   record) · Constraints (commodity Android without LiDAR; GPU PCs; the R2 10 GB free tier, D-077; licences, D-098 / D-124)
   · Stakeholders and goals · DEI, ethics and legal (privacy of recorded rooms and people: docs/SECURITY.md Privacy PR1 /
   PR2; consent in `UAT_SHEET.md`; licences of models).
4. Facts: K1, K9, K10; D-033, D-077, D-098, D-124.
5. Figures: reuse the system overview figure if one exists in ch. 5; none new.
6. Do not claim: MEP, X-ray, real-time processing, cloud processing in production.
7. Check: the objectives list equals the one in the requirements traceability (same IDs).

### Chapter 2: Research on Existing Ideas / Products (`chapter2_research.tex`, about 8 pages)
1. Purpose: handbook p.23 item 2; Form 5 R&D; question bank "closest existing solution, gap, baseline".
2. Status: N plus the bibliography (**R** for the references). The text exists (16 lines changed since the mid report).
   Problems:
   - Only `kerbl3dgs`, `pocketgs`, `vigsslam`, `pgsr` are cited in the text. `references.bib` has 12 entries, including
     `yolov8`, which is for the dropped MEP scope: remove it.
   - Methods used in the pipeline but not cited: COLMAP (`schoenberger2016sfm` is in the bib), GLOMAP / global SfM, gsplat,
     nerfstudio / splatfacto, DashGaussian, Metric3D v2, Depth Anything 3, Grounding DINO, SAM, CLIP, ALIKED, LightGlue,
     VGGT, Spark, SOG / splat-transform, `.spz` (Niantic), TSDF (Curless & Levoy), Umeyama, SIFT, Mip-Splatting (named in
     STATUS 7.3), VINS-Mono (`imu_scale.py` says "VINS-style").
   - Sources for literature details: `docs/progress/Research_Notes_2026-10-24.md`, `docs/Research Papers/`.
3. Outline: Method · Existing products (keep) · Comparison table (keep, check columns) · Gaps · Proposed solution · CCP
   (handbook C.3 wording) · Technical challenges · Research findings and the design decisions they led to (table:
   finding → D-id) · Techniques explored and parked (add the Iteration 2 ones: MCMC R-070 / R-042, VGGT R-093 D-081, plane
   anchoring R-125 / R-126, hole filling R-127, learnable blur R-129, `.ksplat` R-164, LoD pre-built `.rad` R-202).
4. Facts: D-010, D-014, D-022, D-098, D-115; R-ids above.
5. Figures: none new. Table "finding → decision".
6. Do not claim: "no system has done X" unless a cited source shows it; no number from a paper without a citation.
7. Check: every tool named in Form 13 has a bib entry; every bib entry is cited (`bibtex` warnings); deep-research skill
   **only** if the text is thin after these additions (it is not today).

### Chapter 3: Feedback, Action Registers and Iteration Plan (`chapter3_iteration_plan.tex`, about 8 pages)
1. Purpose: handbook p.23 item 5; Form 4 "Previous mid / proposal actions addressed"; Form 10.
2. Status: **N**. It is well done, but:
   - **M1** must add the GPU COLMAP results: scan #6 total 148.2 vs 183.8 min (R-101 vs R-059); map 37.2 vs 71.2 min
     (R-061, see contradiction X4); scan #7 46.9 vs 85.0 min (R-110); the out-of-memory fallback (D-093, R-116); D-082.
   - **C7** "Adaptive splat budget: Not built" is **wrong now**: built and merged, opt-in (`?lod=auto`, R-166, D-129); drag
     median 33.3 → 16.7 ms on a laptop iGPU. Phone not measured.
   - Exit gate (d) row: keep R-194's correction.
   - Exit gate (a): update only from Umair's 2026-12-02 results (U-supplied), else keep "Partial".
   - Mid-feedback text: U5.
   - Work breakdown: check owners with the team (the draft's table was written by Tayyab's agent).
   - "Delays" adds R-158 → R-184 (exists) and the R-058 OOM → D-093.
3. Outline: unchanged. Add one line: "This register is the content of Form 10 (Appendix X)".
4. Facts: K3 – K8, K12, K13; D-082, D-093, D-126, D-129.
5. Figures: the proposal feedback e-mail (exists); the mid-feedback e-mail screenshot if Umair supplies it (U5).
6. Do not claim: supervisor approval of any change (the draft is correct here); exit gate (a) met.
7. Check: every row of the registers appears in Form 10 with the same ID and status.

### Chapter 4: Software Requirements (`chapter4_requirements.tex`, about 9 pages)
1. Purpose: Form 5 "Updated requirements and traceability" (15).
2. Status: **N**:
   - The FR table (FR-M, FR-S, FR-P, FR-U, FR-W) is good. Add rows for what exists now:
     - FR-P8 capture gate and robust run (D-128, `capture_gate.py`, `test_capture_gate.py`, `test_robust_run.py`);
     - FR-P9 scale / camera checks (`camera_check.py`, `scan_quality.py`, R-194);
     - FR-W5 level of detail (opt-in, R-166);
     - FR-W6 sign-in (`feature/web-auth`, **Pending, not merged**);
     - FR-M10 capture guidance (`feature/app-pathfinding`, **Pending, not merged, no phone test**);
     - FR-S9 job progress and auto-publish switch (D-105).
   - NFR table: NFR-P1 is "under 35 min on an RTX 4090" (mid). Keep both targets as ch. 3 C8 does. Update NFR-P2 (28.9 fps,
     R-031).
   - Use cases and use-case diagram: check they still hold (draft M6 says checked).
3. Outline: unchanged, plus a status summary line: X of Y Must requirements Done (count from the table; this is the "60 %
   implemented" evidence).
4. Facts: K11, K12; R-031, R-139, R-166, R-136.
5. Figures: use-case diagram (TikZ, exists).
6. Do not claim: Done for anything only on a branch.
7. Check: every FR and NFR ID appears in App. Traceability and has a test ID or "manual R-NNN" or "not tested".

### Chapter 5: System Design (`chapter5_design.tex`, about 14 pages)
1. Purpose: Form 5 "Updated design artefacts with rationale" (20); Form 4 "Design evolution" (10).
2. Status: **N**. 531 lines changed since the mid report, and it already has deployment / activity. Add or update:
   - the pipeline stage list as in `run_full.sh` today: `capture_gate` → select → sfm (GPU COLMAP + CPU fallback) →
     analyze → sensor | vi_path (experiment) → densify → export → prior (DA3) → init → train → ply → layout → semantics →
     mesh → web → plan → `webc`; check against `scripts/run_full.sh` and `scripts/watch_run.py` (stage count: 15 / 16 / 19
     differ in the records; use the code);
   - the server job states with the GPU lock and "done only on `=== all done`" (D-105);
   - the trust boundaries from docs/SECURITY.md §3 (token D-111);
   - the viewer LoD controller (`adaptiveBudget.ts`);
   - the data design: `scan.json`, `auto.json`, `analysis.json`, `runs.tsv`, `dataset/.scan_numbers.tsv`.
3. Outline: unchanged. The "Design Evolution" section points to the new App. Architecture evolution.
4. Facts: D-014, D-034, D-071, D-074, D-076, D-077, D-082, D-093, D-099, D-105, D-111, D-115, D-120, D-128, D-129.
5. Figures (TikZ with `tikz-uml.sty`, preferred):
   - (a) deployment diagram;
   - (b) pipeline activity;
   - (c) upload → process → publish sequence;
   - (d) job state machine;
   - (e) component diagram of `src/arcore3dgs` by stage (MAP §10 grouping).
   Reuse the existing TikZ where it is right. Read the artifact `guide` topic `diagrams` only if a non-TikZ diagram is needed.
6. Do not claim: RunPod processing the v9 pipeline (it runs v3, OD-7); Redis; sign-in as shipped.
7. Check: every component in the diagrams exists in MAP.md, and every arrow is a real call or a real file.

### Chapter 6: Iteration 1 (`chapter6_iteration1.tex`, about 9 pages)
1. Purpose: handbook p.23 item 6 (Iteration 1 with all Table 1a artefacts); the mid content.
2. Status: **F** apart from small number checks (29 lines changed since the mid report). It is the record of Iteration 1:
   do not update its numbers to today's, only fix errors. The "Technical Implementation Details" section may move to the
   new Implementation chapter (U1); leave a pointer.
3. – 7. Check: no claim conflicts with the 2026-10-19 state (mid report).

### Chapter 7: Iteration 2 (`chapter7_iteration2.tex`, about 12 pages)
1. Purpose: handbook p.23 item 7. Table 1a: Iteration 2 must show its own design, development (comments, conventions,
   static analysis, unit tests) and maintenance (CI / CD, deployment diagram, system tests, setup manual) artefacts.
2. Status: **N / R** in parts.
   - Add sections:
     - **Processing speed and GPU COLMAP** (Umair, R-061, R-101, R-105 – R-116, D-078, D-082, D-093; table from STATUS 7.2
       "Results 2026-11-23");
     - **Viewer level of detail** (Zaid, R-166, R-201, R-202, D-129);
     - **Scale and camera checks** (Tayyab, R-194, R-195 `wall_refine.py` as an experiment not in `run_full.sh`, R-224,
       `camera_check.py`, `scan_quality.py`);
     - **Robust run and capture gate** (D-128);
     - **Visual-inertial cameras for scan_009** (R-193 by hand, `vi_path.py` experiment R-200, D-130 on a branch).
   - Section "Capture App and Server": Umair checks every sentence (TODO in the file). Add: v0.3.8 – v0.3.10
     (`android/CHANGELOG.md`); server security D-111 (18 tests); auto-publish switch; R2 cap D-077.
   - Online site: `https://build-scan-3d.vercel.app/`, 8 published scans (STATUS 7.10, 2026-11-30).
   - Remove the `% TODO` comments.
   - Close with a "Table 1a artefacts of Iteration 2" list that points to where each one is: design ch. 5, unit tests
     ch. 8, CI App. Repository, deployment ch. 5, setup App. Reproducibility.
3. Outline: Objectives · Recipe v7 → v9 · Speed (new) · Layout / semantics / mesh / plan · Web viewer, compression and LoD
   (extend) · Featureless walls · Automatic pipeline · Robustness and checks (new) · App and server · Artefact list (new).
4. Facts: K2 – K8, K13; all R-ids named.
5. Figures:
   - speed bar chart CPU vs GPU COLMAP per test (data: STATUS 7.2 table / TRAINING R-101, R-105 – R-116; **dataviz** skill);
   - pipeline timeline stacked bars per run (`runs.tsv` stage columns; dataviz);
   - optionally scan_009 camera path before / after (only if an image exists on the 3070 PC; ask Tayyab).
6. Do not claim: `vi_path` as a pipeline stage (experiment); D-130 (branch only); LoD as default; `.sog` load times on a
   phone.
7. Check: every R-id cited exists in TRAINING.md on `master` (R-203 and R-225 are branch-only: name the branch).

### New chapter: Implementation Details (about 8 pages, if U1 (a))
1. Purpose: handbook p.23 item 8 ("algorithmic and procedural details ... hidden / backend algorithms not covered in the
   design"); Form 5 "Implementation details and reproducibility" (20).
2. Status: **M**. Build it from existing text:
   - ch. 6 "Technical Implementation Details" and "Algorithms" (move, do not copy);
   - ch. 7 algorithm parts;
   - `docs/RUN_PIPELINE.md`, `docs/PROCESSING_GUIDE.md`, `docs/COMMANDS.md`.
3. Outline (one subsection per backend algorithm, each with input → steps → output → the check that guards it → source
   file):
   - Sim3 + gravity levelling (`sfm_colmap.py`, D-071);
   - GPU global positioning and the CPU fallback (D-093);
   - analyzer windows and route (`analyze_recording.py`, D-099);
   - sensor path / loop closure (`sensor_path.py`, `loop_path.py`);
   - depth priors with the DA3 confidence cut-off (`mono_prior.py`);
   - training losses (`geo_splatfacto.py`);
   - layout rules (`layout.py`: two-sided rule R-180, phantom wall R-159 / R-184, plausibility R-137);
   - semantic voting and geometry rules (`semantic3d.py`);
   - mesh (`mesh.py`);
   - `webc` bundle (`bundle.py`, D-115);
   - LoD controller (`adaptiveBudget.ts`);
   - upload server job flow and token (`server/main.py`, `pipeline.py`).
   End with the configuration table (`.env` keys from `.env.example`: `PROCESSING_MODE`, `BUILDSCAN_UPLOAD_TOKEN`,
   `BUILDSCAN_MAX_UPLOAD_MB`, `BUILDSCAN_RECIPE`, `BUILDSCAN_AUTOPUBLISH`, `SCANS_BASE_URL`, R2 keys without values; run
   switches `WEBC=0`, `SEMANTICS=0`, `--from <stage>`).
4. Facts: file names from MAP.md §3 – §7; defaults read from the code (the writer checks each against the file).
5. Figures: one flow per algorithm only where it helps (max 3); pseudocode in `algorithm` / `verbatim` is fine.
6. Do not claim: options that are off by default as part of the default run (`--weak_aliked`, `--vi_path`, `wall_refine`,
   `plane_consistency`, LoD).
7. Check: every file and option named exists on `master` (`grep`).

### Chapter 8: Testing and Validation (`chapter8_testing.tex`, about 10 pages)
1. Purpose: Form 5 "Testing evidence and early validation" (20); Form 4 "Testing on completed modules"; handbook "at least
   some failure cases documented".
2. Status: **R** in part.
   - The "Testing Strategy" paragraph reads like machine paraphrase ("Our approach to testing involves utilizing ..."):
     rewrite plainly.
   - Test-file table: 23 → **33 files**. Add:
     - `test_camera_check` (7)
     - `test_capture_gate` (22)
     - `test_frame_times` (5)
     - `test_layout_clean` (13)
     - `test_plane_consistency` (14)
     - `test_relight` (6)
     - `test_robust_run` (59)
     - `test_scale_check_metric` (18)
     - `test_vi_path` (13)
     - `test_wall_refine` (28)
   - The numbers in brackets are `def test_` counts on 2026-12-04. Parametrised cases make the collected total larger, so
     quote the CI total.
   - Fix the counts of changed files: `test_server_pipeline` 30 defs (draft says 43); `test_apk_checks` 22 (draft 26). The
     draft may have used collected counts: say which.
   - CI result: **621 passed, 1 skipped, coverage 60.81 % (gate 35 %), Python 3.10 / 3.11 / 3.12, run 46934557526 on
     `master`, 2026-12-02**. Also the web unit tests (`prototype/web-ui/tests/adaptiveBudget.test.mjs`, 9 tests,
     `node --test`). The JUnit tests of the guidance app (75, CI run 46450222552) are on `feature/app-pathfinding` only:
     say so.
   - Add test cases: TC-33 capture gate on damaged recordings (`test_capture_gate`, D-128); TC-34 robust run, stages that
     fail on purpose; TC-35 scale verdict; TC-36 simulated light (`relight.py`, R-187 not run); TC-37 LoD (R-166, measuring
     off by up to 9 cm under LoD, why it is opt-in); TC-38 web-auth attack pass (**branch only**).
   - "Defects and Corrective Actions": add the documented failures. Each one as input → expected → actual → cause → fix →
     evidence:
     - R-158 wrong L plan → R-159 / R-184;
     - R-109 cuDSS OOM → D-093 / R-116;
     - R-161 `webc` reported success after failing → fixed (R-185);
     - R-155 Spark renders SOG v3 wrongly → v2;
     - R-038 / R-058 COLMAP RAM OOM → window D-073;
     - `run_full.sh` exit 1 after "all done" → 4beb0a3;
     - the `test_changelog` failure on v0.3.9 → fixed;
     - Windows-only test failures (`test_sfm_gpu_fallback`, STATUS 7.9 item) → open.
   - TC-31 phone end-to-end: from Umair's results (U-supplied), or "not yet executed".
3. Outline: unchanged.
4. Facts: K11; R-ids above.
5. Figures: one small chart "tests per module" (dataviz) is optional; a table is enough.
6. Do not claim: Android Java tests on `master`; phone tests; RunPod live test; UAT done.
7. Check: every "Pass" has a CI run id or an R-id; every "Not executed" stays so unless evidence is supplied.

### Chapter 9 (rendered): Evaluation (`chapter8b_evaluation.tex`, about 12 pages)
1. Purpose: Form 5 "Testing evidence and early validation"; NFR measurement; Form 4 "Quality and robustness".
2. Status: **N**. Very good. Add:
   - Processing time table: R-101 (148.2 min, GPU COLMAP, scan #6), R-059 (183.8), R-158 (99.4), R-165 (42.2 vs R-030
     50.2), R-188 (112.5, 3070). Say which machine for each run.
   - Metric accuracy: R-194 (scale repeats to 0.09 % per the run index; STATUS §9 says "about 0.1 %", uncertainty 0.6 %)
     and R-195 (`wall_refine` average tape error −1.49 → −0.06 %, experiment, not in `run_full.sh`, one taped room); R-224
     (−0.79 → −0.22 %). Quote these exactly from the TRAINING entries: the run index wording is condensed.
   - Viewer: R-166 / R-201 / R-202 numbers (section 5.1 K8).
   - Remove `% TODO` comments. For tape sheets (#20) and fixture sheets (#21): use Umair's sheets if supplied, else write
     "not measured".
3. Outline: unchanged, plus a "GPU COLMAP" subsection under Processing Time.
4. Facts: K2 – K8.
5. Figures (dataviz):
   - (a) held-out PSNR raw vs aligned per model (main room and scan_009) as a dot plot;
   - (b) stage-time stacked bars per run (`runs.tsv`);
   - (c) compression size vs PSNR (R-182, R-139);
   - (d) LoD drag frame times (R-166).
   Existing figures: `layout-before-after.jpg`, `semantic-views.jpg`.
6. Do not claim: aligned scores without the raw score; scan_009 as solved; fixture accuracy beyond the tuning room.
7. Check: each table's numbers equal TRAINING / `runs.tsv` (spot-check 10 cells).

### Chapter 10 (rendered): Project Management and Development Evidence (`chapter9_development_evidence.tex`, about 9 pages)
1. Purpose: Form 5 "Tool / API / GenAI disclosure, risks, limitations" (10); Form 11 avoidance (contribution evidence).
2. Status: **N / R**.
   - Contributions per member: owned modules (CLAUDE.md §6, proposal ownership) plus runs per person: Tayyab 105, Umair
     42, Zaid 19, and 24 backfilled runs without a name (`runs.tsv`).
   - Commit counts by `git shortlog -sne --all` on the day of the build. Say that granularity differs (mid brief
     decision 13).
   - Tools: AI table as is, plus the L-level (U7), plus a pointer to App. AI-usage log (U8) and App. Form 13.
   - Remove "IMPORTANT:" bold banner (it reads oddly).
   - "Other development tools": remove anything not actually used. "NVIDIA Nsight", "Postman" and "Android Studio
     (Ladybug)" have no evidence in the records: ask Umair or delete.
   - The dependencies table is fine. Add VGGT (D-081, test only), Metric3D (still in the best model R-023), Open3D 0.19,
     COLMAP build with Ceres 2.3.0dev1 + cuDSS (D-078), Rust / Spark `build-lod` (R-202, test only).
   - Risk register: update (OOM, licences, branches not merged, phone untested, single taped room).
   - Limitations: from STATUS §9 plus 5.3.
3. Outline: unchanged.
4. Facts: K14, K15.
5. Figures: repository screenshots (`repo-*.png`): refresh after the final push (Zaid's TODO), or keep with their date in
   the caption.
6. Do not claim: "no code directly copied" for ChatGPT unless each member confirms it; equal commit counts.
7. Check: every member has read and agreed to the AI statement (TODO(team) in the file). Ask Umair to get the other two
   to confirm.

### Chapter 11 (rendered): Remaining FYP Plan / FYP-2 (`chapter10_fyp2_plan.tex`, about 5 pages)
1. Purpose: Form 5 "R&D continuation and FYP-2 evaluation plan" (10): baseline, user testing, benchmark, metric, comparison.
2. Status: **R** in part.
   - "Metric scale: find the cause" is out of date (R-194 found it: the layout's walls; R-195 fix to make a stage).
   - **Add named baselines:**
     1. COLMAP visual-only vs ARCore-guided (R-142 method), now ATE against a reference;
     2. the v9 hand recipe vs `--auto` (R-136 method);
     3. `.spz` vs `.sog` (R-182);
     4. LoD off vs `auto` on a phone (R-166 method);
     5. a commercial phone scanner app (e.g. Polycam or Scaniverse) on the same room with the same tape lengths. This is
        a proposal: the team decides whether to add it.
   - Metrics with targets: NFR1 – NFR6; fixture precision / recall per room; tape error per room (≥ 5 rooms); UAT task
     completion ≥ 90 % (UAT_SHEET).
   - The branches waiting: `feature/web-auth`, `feature/lod-measure`, `feature/app-pathfinding`,
     `feature/robust-capture`, `exp/r159-layout-lshape`, `docs/poster` (BRANCHES_2026-12-04.md), with owner and the test
     each needs before it merges.
   - Open decisions OD-2, 4, 5, 6, 7, 8, 9, 11, 12, 15, 16, 17, 23.
3. Outline: unchanged plus "Baselines and comparisons" and "Work waiting on branches".
4. Facts: section 5.1.
5. Figures: Gantt (TikZ or table).
6. Do not claim: FYP-2 targets as results.
7. Check: every open item in STATUS §7 that is FYP-2 work appears or is consciously cut.

### New chapter: User Manual (about 6 pages, if U1 (a))
1. Purpose: handbook p.23 item 9; Form 5 "matches system"; Table 1a "Configuration / Setup and Tool Manual".
2. Status: **M**.
3. Outline:
   - Record a room with the app (v0.3.10): install from GitHub Releases, permissions, capture protocol (STATUS §7.8 "walk,
     don't spin"), the quality banner.
   - Upload over USB or Wi-Fi (Server tab, `adb reverse`; docs/PROCESSING_GUIDE.md).
   - Process: `scripts/buildscan run <scan>`, or the server.
   - Watch: `scripts/buildscan watch`.
   - View: `scripts/buildscan web` → Projects → viewer; measuring; layers; Top view; Controls panel `?`.
   - Publish within the cap: `scripts/buildscan publish`.
   - Troubleshooting table: capture gate STOP, OOM fallback, `webc` skipped.
4. Facts: `docs/COMMANDS.md`, `docs/RUN_PIPELINE.md`, `docs/PROCESSING_GUIDE.md`, `android/CHANGELOG.md`.
5. Figures: screenshots S1 – S12 (section 7.3).
6. Do not claim: guidance UI (branch), sign-in (branch), RunPod mode as working.
7. Check: every command in the chapter runs as written (`scripts/buildscan help`).

### Conclusion (`conclusion.tex`, 1 – 2 pages)
1. Purpose: handbook p.20 (only what the work supports).
2. Status: N. Remove the TODO; update the numbers from 5.1.
3. – 7. Check: no new number; no claim beyond ch. 9 (Evaluation).

### Appendices (order; each one cited in a chapter)

**A. Form 10: Panel Action Register** (`appendix_forms.tex` §Form 10 → its own file `appendix_form10.tex`, about 3 pages)
- Status: **M** (placeholder now).
- Columns exactly as in the handbook p.45: Action ID (A1 …), Raised at, Required action / criticism, Owner(s), Due by,
  Status (Open / Done / Partly / Rejected), Evidence link / note, **Panel status (left blank)**.
- Rows:
  - A1 – A11: the proposal register (`chapter3_iteration_plan.tex` rows 1 – 11), raised at "Proposal defense, result
    14 Sep 2026".
  - A12 onwards: the mid points (M1 optimisation: time; M2 viewer; M3 size; M4 no hand tuning; M5 server; M6 diagrams;
    M7 reproducibility), raised at "Mid evaluation, feedback 4 Nov 2026" (U5).
  - Partial rows carried: P4, P5, P10.
  - The draft's "Partial" maps to the handbook's "Partly".
- Evidence links are concrete: file path, R-id, D-id, commit hash, figure / table number.
- Owners and due dates: U9.
- Signed by whom: the form is "updated by students", and the panel fills its column. If the team wants it signed, leave
  a line.
- `appendix_action_register.tex` (the proposal register repeated) can be dropped to save pages, since Form 10 replaces it.
  Keep the e-mail figure.

**B. Form 13: External Tool / API / GenAI Disclosure Sheet** (own file `appendix_form13.tex`, about 3 pages)
- Status: **M** (placeholder); the content exists in `tab:disclosure`.
- Columns exactly as in the handbook p.46: Tool / API / model / template; Used in which part; Support / Core-assist /
  Core-replacement; Student contribution beyond tool; Validation / risk control.
- Rows (verify each against the code: `grep` the import or the env):

| Tool | Part | Proposed category | Student contribution / validation (fill from the records) |
|---|---|---|---|
| ARCore SDK | app capture, poses, depth | Core-assist | logging, IQA, coverage; poses measured against SfM (R-141); used for scale / gravity only (D-014) |
| COLMAP 4.2 (global_mapper; own GPU build with Ceres 2.3.0dev1 + cuDSS) | SfM | Core-assist | guided pairs, gravity levelling (D-071), scale fit, mis-registration filter, OOM fallback (D-093), build and accuracy test (R-061, R-101) |
| nerfstudio 1.1.5 / splatfacto, gsplat 1.4 | 3DGS training | Core-assist | `geo_splatfacto.py` priors, DashGaussian, PGSR-lite, blur; each ablated (D-011) |
| Metric3D v2 | depth priors (best model R-023; fallback) | Core-assist | alignment to SfM points; licence non-commercial (D-098) |
| Depth Anything 3 BASE | depth priors in `--auto` | Core-assist | chunked, confidence cut-off (R-133) |
| Grounding DINO, SAM | 2D fixture masks | Core-assist | decoys, 3D voting, geometry rules; checked on one room |
| CLIP ViT-B/16 | fixture crop check | Core-assist | threshold; demo only (D-124) |
| ALIKED + LightGlue | optional matching | Core-assist | off by default (D-121) |
| VGGT | one test (R-093) | Support (experiment, not in product) | D-081 |
| Open3D 0.19 | TSDF mesh | Support | shell denoising, labels |
| Spark 2.3.1 (Three.js) | browser rendering | Core-assist | label groups, measuring, lag fix, LoD controller |
| PlayCanvas splat-transform 3.12.0 | `.sog` encoder | Core-assist | significance pruning study, presets, per-group bundles (D-115) |
| Niantic `.spz` encoder (via Spark) | web bundle | Support | quality measured (R-139) |
| FastAPI, Next.js / React, OkHttp | frameworks | Support | |
| Vercel, Cloudflare R2, GitHub Actions, RunPod, Kaggle | hosting / storage / CI / GPU rental | Support | cap 9.5 GB (D-077) |
| LaTeX template `fast-nuces-bs.cls`, `tikz-uml.sty` | report | Support (template) | |
| Claude Code (Anthropic), agents in local and cloud sessions | code in most modules, tests, debugging, run execution, records, diagrams, report drafts | **Core-assist, L3 (U7)** | members set goals, chose (DECISIONS "By"), recorded rooms and tapes; every change ran through CI (621 tests) and the run records; each member defends their modules (C.14.1) |
| GitHub Copilot, ChatGPT | completion, explanations | Support (L1 – L2) | as in ch. 10 (members confirm) |

- **Nothing in Core-replacement.** If the team thinks a row is (e.g. Claude Code for a module no member can explain), raise
  it with Umair as a scoping question before the demo.
- Student declaration with three signature lines (Member, Signature, Date).

**C. AI-usage log** (new `appendix_ai_log.tex`, 2 – 3 pages, U8)
- Generated by a script from:
  - LOG.md blocks with "(agent)" / "agent for";
  - DECISIONS "By" lines naming an agent's recommendation;
  - TRAINING "who".
- Columns: Activity (C.8.4 rows: ideation, coding, debugging, tests, documentation, other) · where (module / file) ·
  CCP-relevant (yes / no) · how checked (CI run, R-id, tape, viewer look by a member) · member.
- One row per activity × module group, not per session.
- Line: "Countersigned by the supervisor: ______".

**D. Run catalogue** (new `appendix_runs.tex`, about 8 pages, generated)
- One row per R-id (190 on `master`): ID, date, machine, who, goal (≤ 12 words), result (≤ 15 words), verdict.
- Source: `runs.tsv` (dates, machine, who, minutes) joined with the TRAINING.md index (goal, result, verdict).
- Then the error classes table (count and example R-ids):
  - GPU OOM: R-001, R-002, R-011, R-012, R-093, R-109, R-116;
  - RAM OOM: R-038, R-058, R-069, R-193;
  - environment: R-006, R-019, R-027, R-028, R-061, R-091, R-135, R-149, R-153, R-164, R-165, R-185, R-202;
  - power cut / reboot: R-023, R-027;
  - crash / stopped session: R-029, R-052, R-063, R-064, R-101, R-115, R-140, R-181, R-186, R-188, R-198, R-200;
  - wrong output: R-034, R-048, R-051, R-096, R-141, R-154, R-158, R-159, R-161;
  - disk clean-up side effects: R-137, R-147, R-180, R-183, R-184;
  - network: R-027, R-143, R-155.
  The writer recounts from TRAINING.md (source lines in the planner's read-out are approximate).
- Footnotes:
  - R-117 – R-119, R-167 – R-179, R-203 – R-219 unused on `master`; R-060 reserved;
  - R-203 (Zaid) on `feature/lod-measure`, R-225 on `feature/robust-capture`;
  - R-220 – R-223 open on `master` (section 9).

**E. Decision log** (new `appendix_decisions.tex`, about 5 pages, generated)
- One row per D-id (117 entries on `master`, D-001 – D-129 with gaps D-083 – D-089, D-094, D-116 – D-119): ID, date,
  decision (≤ 12 words), status, by.
- Then the open decisions OD-2, 4, 5, 6, 7, 8, 9, 11, 12, 15, 16, 17, 23 with their question.
- D-130 is on a branch.

**F. Problems and solutions** (new `appendix_problems.tex`, about 4 pages)
- Table of P&S §1.1 – §9: symptom → root cause → fix → number. The planner's list has one line per section.
- Then the problems after 2026-11-03 that are only in TRAINING / LOG:
  - SfM RAM OOM (R-038, R-058);
  - GPU OOM in cuDSS (R-109 → D-093);
  - mini room under GLOMAP (R-066, OD-11);
  - tilted models (R-032 → D-071);
  - viewer lag (R-143);
  - SOG v3 needles (R-155);
  - phantom wall (R-158 / R-159);
  - furniture as wall (R-147 / R-180);
  - layout walls 1 – 10 cm inside (R-194);
  - `webc` false success (R-161);
  - deployed-site 404 / 400 (D-102 / D-103);
  - RunPod key leak (rotated, STATUS 7.1).
- Replaces the short list in `appendix_meetings.tex` §Problems.

**G. Architecture evolution** (new `appendix_evolution.tex`, about 4 pages)
- A table by date: version / change / why / evidence.
- v1 ARCore poses + own BA, MVS, trainer → D-014 SfM (2026-10-11) → v3 → v6 → v7 rejected (D-020) → v8 (D-021, Spark
  D-030) → v9 (D-022 – D-024) → semantics v9 / v10, PGSR-lite, mesh (D-025 – D-027) → scope change (D-033) → Linux port
  (D-047 / D-048) → app (D-062 – D-064) → gravity (D-071) → Step 4 defaults (D-075) → site (D-076, D-077) → GPU COLMAP
  (D-078, D-082, D-093) → DA3 (D-098) → `--auto` (D-099, D-120) → security (D-100, D-111) → server v9 (D-105) → guidance
  (D-107, branch) → `.sog` / `webc` (D-115) → merge (D-126) → robustness (D-128) → LoD (D-129).
- Plus CI / CD and APK releases v0.2.0 → v0.3.10 (STATUS §8, `gh release list`).

**H. Requirements (detailed) and Traceability** (`appendix_requirements.tex`, `appendix_traceability.tex`)
- Status: N.
- Matrix columns: requirement → design section → code file → test (TC / file) → evidence (R / D) → status.
- Merge the two "Full Traceability Matrix" places into one.

**I. Test cases (detailed)** (`appendix_test_cases.tex`)
- Status: N.
- Same additions as ch. 8.
- Each case has input, expected, actual, status, evidence.
- Include the 2026-12-02 phone test results if Umair supplies them.

**J. Reproducibility** (`appendix_reproducibility.tex`)
- Status: N.
- Machines: K15.
- Setup: `scripts/setup_linux.sh` (steps 1 – 9), envs `bs-colmap`, `bs-colmap2`, `bs-ns`, `bs-system`, `bs-server`,
  `semantic-env`.
- Commands, a repeated run, what varies (R-088 run-to-run spread 0.1 – 0.25 dB; R-114 BA time 620 – 1,250 s), known
  portability problems.
- STATUS §6 is stale (Docker image out of date; "only Windows" statements). Write today's state and note "Docker image
  not updated" as a limitation.

**K. Repository and CI evidence** (`appendix_repository.tex`)
- Status: N. New screenshots after the final push (S13 – S15), or the old ones with their dates.

**L. Diagrams** (`appendix_diagrams.tex`)
- Status: F / N. Keep, and check every diagram against the code.

**M. Meetings and progress** (`appendix_meetings.tex`)
- Status: **N, needs Umair (U6)**. Replace the problems list with a pointer to App. F.

**N. Test, deployment, rollback and handover plan** (`appendix_plans.tex`)
- Status: N. Check the open defects against STATUS §7.

**O. Poster** (in `appendix_forms.tex`)
- Status: F. Keep the caption that says its numbers are of November 2026.

**Generated appendices: how.** A script `docs/report/final-eval/tools/gen_appendices.py` (standard library only) reads
`docs/progress/runs.tsv`, the TRAINING.md index table and DECISIONS.md headings, and writes `chapters/appendix_runs.tex` and
`appendix_decisions.tex` as `longtable`s in `\footnotesize`.
- Escape `_ & % # $` for LaTeX.
- Test it on 5 rows first.
- Commit the script and its output.
- `anthropic-skills:xlsx` is not needed if the script writes LaTeX directly. Use it only if Umair wants the tables as a
  spreadsheet too.

## 5. Cross-cutting consistency

### 5.1 Facts that appear in several chapters: copy from the source, never from another chapter

| K | Fact | Value (2026-12-04) | Single source |
|---|---|---|---|
| K1 | Device and data | realme RMX5111 (newRoom, room 2), Infinix X6833B (scans #1 – #8); no LiDAR | STATUS §2 "Which recording is which" |
| K2 | Main room, best older model | R-023 (`saved_models/2026-10-27_v9_semantic_pgsr`), v9_e2e held-out 25.16 dB / 0.8247, 79 frames (R-020, P&S §4.16); mid headline v6 26.52 / 0.8886, 42 frames (R-012) | TRAINING R-020, R-023, R-012 |
| K3 | Main room, automatic | R-136: raw 24.61 / aligned 25.33 dB (62 frames), SSIM 0.8222 / 0.8350, closed 6.575 × 4.380 m, tape −1.86 %, 106.1 min (RTX 3070); R-188 merged code raw 24.55 / aligned 25.44, 112.5 min; R-196 no camera refinement raw 25.36 / aligned 25.55 | TRAINING R-136, R-188, R-196 |
| K4 | Featureless scan_009 | SfM placed 87 of 5,629 frames (R-045); R-128 aligned 24.25 (63 frames); R-145 automatic + ALIKED aligned 25.68 on 61 frames, raw 21.27 on 63; R-199 (cameras by hand R-193) raw 22.91 / aligned 25.68 on 56 frames, height 2.73 m, scale trusted to ~20 % | TRAINING R-045, R-128, R-145, R-193, R-199 |
| K5 | Processing time | R-030 50.2 min (scan #2, lab PC); R-031 81.0 (scan #3); R-059 183.8 (scan #6, CPU COLMAP); R-101 148.2 (GPU COLMAP); R-158 99.4 (`--auto`, GPU COLMAP); R-165 42.2 (scan #2 with `webc`); v9 96 min on the 3070 (P&S §4.16) | `runs.tsv` + TRAINING |
| K6 | GPU COLMAP | scan #6 map CPU 71.2 vs GPU 37.2 min per the index (STATUS 7.2 says 75.6: X4); all-CPU R-113 67.2 min (4,030.9 s); GP VRAM 13.6 GB; scan #7 46.9 vs 85.0 min, 14.8 GB (R-110); fallback R-116 74.9 min; tracks ≤ 400 k 8.8 GB / ≤ 200 k 5.7 GB (R-111 / R-112) | TRAINING R-061, R-101, R-105 – R-116; STATUS 7.2 table |
| K7 | Compression | `.spz` 92.3 – 92.8 % smaller than `.ply`, 35.8 – 36.5 dB (R-139); `.sog` 18 – 28 % smaller than `.spz`, 42.9 – 43.7 dB (R-182); bundle 17 % / 27 % smaller (R-161, scans 003 / 008); `.ksplat` 2.2 – 2.4 × `.spz` (R-164); SOG v3 drawn wrongly by Spark 2.3.1 (R-155) | TRAINING R-139, R-155, R-161, R-164, R-182 |
| K8 | Viewer | lag fix: worst frame 195 → 15 ms (scan #7); load 2.2 / 6.1 / 7.6 s, worst frame 15 ms (R-143, desktop); LoD drag median 33.3 → 16.7 ms on a laptop iGPU (R-166), opt-in (D-129); R-201, R-202 (`.rad`) | TRAINING R-143, R-166, R-201, R-202 |
| K9 | Rooms | newRoomAttemptSadness (main, taped), roomAttemptSadness2 (room 2 / "bedroom" in R-069 / R-134), scan_009 (featureless), scan_3028a4de8fa0 (lecture hall), scans #1 – #8 on the lab PC (#4 = newRoom copy, #5 not processed). **Use recording names in captions**: "bedroom" is used for two different recordings (X10) | STATUS §2 |
| K10 | Online site | `https://build-scan-3d.vercel.app/`, 8 published scans (2026-11-30), R2 cap 9.5 GB in a 10 GB free tier | STATUS 7.10, D-076, D-077; `scripts/buildscan published` for today's list |
| K11 | Tests | CI on `master` 2026-12-02, run 46934557526: 621 passed, 1 skipped, coverage 60.81 % (gate 35 %), Python 3.10 – 3.12; 33 test files; web 9 node tests; JUnit 75 on `feature/app-pathfinding` only | `gh run view 46934557526 --log`; `tests/` |
| K12 | App version | v0.3.10 released 2026-11-30 (latest); NFR1 28.9 fps, 3.3 % dropped-frame gaps (R-031); NFR2 not measured on a phone | `gh release list`; `android/CHANGELOG.md`; STATUS §4 |
| K13 | Run and decision counts | 190 runs R-001 – R-224 on `master` (129 RTX 3070, 52 RTX 4000 Ada, 5 lab + Zaid's PC, 2 Zaid's PC, 1 Kaggle, 1 not recorded; no RunPod run); per person Tayyab 105, Umair 42, Zaid 19, 24 unattributed; 117 decisions D-001 – D-129, 13 open ODs | `runs.tsv`, TRAINING index, DECISIONS.md (recount when generating appendices D / E) |
| K14 | Commits | `git shortlog -sne --all` on the build day (the mid report had 85 / 26 / 20, total 133) | git |
| K15 | Machines | RTX 3070 8 GB, 16 GB RAM, Windows 11 (Tayyab); `gpu-lab-Precision-3680` Ubuntu 26.04, RTX 4000 Ada 20 GB, 28 threads, 30 GB RAM (Umair); Zaid's PC Intel iGPU (R-155, R-201) | STATUS §6; TRAINING |

### 5.2 Claims register (the writer adds a row for every new claim and screenshot)

| Claim | Evidence | Status |
|---|---|---|
| Phone video → metric 3DGS → layout, labels, mesh, plan → web viewer with one command | R-134, R-136, R-158, R-188 (`run_full.sh -- --auto`) | Verified on the lab PC and the 3070 PC, from the command line |
| Phone upload → server → model end to end | CHECKS_FOR_UMAIR §G (empty) | **Not verified** unless Umair supplies 2026-12-02 results |
| Metric accuracy ≤ 5 % | tape: v3 0.19 % mean; R-136 −1.86 % | Verified on **one taped room** |
| Fixture labels 15 / 15 correct, 15 / 17 found | P&S §4.18 | Tuned and scored on the same room |
| `.sog` 18 – 28 % smaller than `.spz`, visually equal | R-182, R-157 | Measured on 3 – 4 models; not on a phone |
| Viewer ≥ 30 FPS | R-143 (desktop), R-166 (laptop iGPU) | **Not on a phone** |
| GPU COLMAP 2× faster on scan #6 with the same accuracy | R-061, R-101, R-113 | Measured on scans #3 / #6 / #7, lab PC only |
| Featureless walls recovered | R-145, R-199 | R-199 cameras made by hand (R-193); `vi_path` an experiment; one recording |
| Upload token, size limits | `tests/test_server_security.py` (CI) | Not tested with the phone (the app field is on a branch) |
| Capture guidance in the app | `feature/app-pathfinding` (JUnit 75) | **Not merged, not tested on a phone** |
| Web sign-in | `feature/web-auth` | **Not merged** |
| Screenshot S-x | file, date, scan, version | add per screenshot |

### 5.3 Do not claim anywhere

- MEP / materials / X-ray;
- Redis queue;
- RunPod running the v9 pipeline;
- real-time processing;
- NFR3 met;
- NFR5 on phones;
- UAT done;
- precision / recall on unseen rooms;
- scan_009 solved;
- the dashboard demo panels as data. The local dashboard shows fixed demo content: "98.7 % accuracy", "60 FPS",
  "iPad Pro", "RTX 4090 worker", "Sector 4 MEP Room" (D-110). Use the deployed-mode dashboard or crop to real panels;
- supervisor approval of anything;
- sign-in or guidance as shipped.

### 5.4 Places where the records contradict each other (the writer follows the "use" column; Umair confirms)

| X | Contradiction | Use |
|---|---|---|
| X1 | STATUS §1, §3, §5, §6, §9 are stale: "runs only on the Windows RTX 3070 PC", "app in `googleARCore/...`", "server runs v3", "Reports: final report not started", best model only R-023 | STATUS §7 / §8 (newer), MERGE_NOTE_2026-12-01, MAP.md. **STATUS §1 – §6 and §9 need an update** (a records task, not the writer's) |
| X2 | Mid brief decision 11: "exactly two supervisor meetings ... no dates recorded" vs draft `appendix_meetings.tex`: "14 October 2026 and 19 October 2026" | Umair decides (U6) |
| X3 | Mid-evaluation feedback (4 Nov 2026, three points) appears only in the report draft; no LOG / DECISIONS record | Umair confirms with the e-mail (U5) |
| X4 | R-061 scan #6 CPU map time: TRAINING index 71.2 min, STATUS 7.2 75.6 min | Read the R-061 entry and `runs.tsv`; quote that one and fix the other record |
| X5 | D-093 "Active on the branch, not merged", but the fallback is on `master` (`sfm_colmap.py --gpu_fallback`, `tests/test_sfm_gpu_fallback.py`) | Code on `master`; fix the D-093 status line |
| X6 | OD-4 open, but `feat/splat-compress` is merged (D-126) | merged; close OD-4 (Zaid / Umair) |
| X7 | OD-16: D-120 (`--auto` default in `run_full.sh`) and D-105 (server stays v9 unless scan #6 passes) both Active | Report: `run_full.sh` default `--auto`; server default v9 recipe (as the code says, `server/pipeline.py`). Umair and Tayyab settle OD-16 |
| X8 | D-105 / D-109 name "R-149" for the scan #6 `--auto` run; it is R-158 (R-149 is Zaid's) | R-158 |
| X9 | Draft ch. 3 C7 "Adaptive splat budget not built"; STATUS §4 FR9 "not merged" vs `lodConfig.ts` / `adaptiveBudget.ts` on `master` | Built and on `master`, opt-in (D-129) |
| X10 | "Bedroom" names roomAttemptSadness2 (R-069, R-134) and also scan_009 (STATUS 7.3 "bedroom with cabinets") | Use recording names |
| X11 | Draft ch. 10 "scale 1.2 – 2.2 % short, find the cause" vs R-194 (cause: layout walls 1 – 10 cm inside) and STATUS §9 | R-194 |
| X12 | Draft ch. 8 test counts (23 files; `test_server_pipeline` 43, `test_apk_checks` 26) vs `master` (33 files; 30 and 22 `def test_`) | CI total 621 and per-file collected counts from a local `pytest --collect-only` (no pytest on this PC: needs `pip install -r tests/requirements.txt` in an env, or read the CI log) |
| X13 | P&S §8 path `googleARCore/samples/hello_ar_java` and "not tested on a device"; app moved (D-063), scans #1 – #8 recorded with it | the app is used for every recording; device tests of the new features are still missing |
| X14 | D-033 "~75 min" vs later 96 / 148.2 / 99.4 / 106.1 min | each number with its run; 75 min only as the mid-report value |
| X15 | Report location: D-123 says `report/final-eval/`, D-127 moved it to `docs/report/` | `docs/report/final-eval/` |
| X16 | Runs open on `master` but closed on `feature/robust-capture` (R-220, R-223) | report them as on the branch; Tayyab closes them on `master` when he merges |

## 6. Work breakdown for two days

### 6.1 Order

**Day 1, Saturday 2026-12-05**

| Time | Who | Work | Done when |
|---|---|---|---|
| 09:00 | Umair | Answer U1 – U12; send U5 e-mail and U6 meetings; start the screenshots on the phone (section 7.3); say where the PDF is built (U4) | answers in DECISIONS.md |
| 09:30 | Writer A | Format fixes F1 – F18 in the class / `main.tex`; build; note the new page count | builds; page count recorded |
| 09:30 | Writer B | `gen_appendices.py` → App. D (runs) and E (decisions); App. F (P&S) and G (evolution) by hand from the lists in section 4 | four appendices build |
| 11:00 | A | Ch. 3, ch. 4, ch. 5 updates | checks in section 4 pass |
| 11:00 | B | Ch. 7 additions (speed, LoD, scale, robustness, VI cameras) and the dataviz charts | charts in `ThesisFigs/charts/` |
| 15:00 | A | New Implementation Details chapter; ch. 8 Testing | |
| 15:00 | B | Ch. 9 (Evaluation) additions; Form 13; AI-usage log | |
| 19:00 | both | Build; fix undefined references; commit; LOG block | no undefined references |

**Day 2, Sunday 2026-12-06**

| Time | Who | Work |
|---|---|---|
| 09:00 | A | Ch. 1, 2 (bibliography), 10, 11, conclusion, abstract, executive summary |
| 09:00 | B | User Manual chapter with screenshots; Form 10; App. H – N updates |
| 13:00 | Umair + team | Read own parts (Tayyab: pipeline, featureless, layout, semantics; Zaid: compression, viewer, CI, web-auth; Umair: app, server, speed, site); sign the declarations, Form 10, Form 13 and the AI log |
| 16:00 | A | Merge the signed pages (section 6.5); final build; final checks |
| 18:00 | Umair | Read the PDF once end to end |
| **21:00** | Umair | **Submit through the form** (margin about 3 h) |

### 6.2 Parallel sessions without editing the same file

| Writer A | Writer B |
|---|---|
| `fast-nuces-bs.cls`, `main.tex` (owns it: adds the `\input`s for B's files when B says they exist) | new files only, until A has finished `main.tex` |
| 04, 06, 07 front matter; ch. 1, 2, 3, 4, 5, 8; new Implementation chapter; ch. 10 (`chapter9_development_evidence.tex`); ch. 11 (`chapter10_fyp2_plan.tex`); conclusion | ch. 7 (`chapter7_iteration2.tex`), ch. 9 Evaluation (`chapter8b_evaluation.tex`); new User Manual; App. Form 10, Form 13, AI log, runs, decisions, problems, evolution; `appendix_test_cases`, `appendix_traceability`, `appendix_reproducibility`; `references.bib` (B owns it; A sends the entries it needs) |

Both commit on the same branch in small commits. Pull before each commit, so the conflicts that remain are only in
`main.tex` and `references.bib`, each of which has one owner.

### 6.3 Build

- Command: `cd docs/report/final-eval/BuildScan3D_Final_Report && pdflatex main && bibtex main && pdflatex main && pdflatex main`.
- Do not commit the `.aux`, `.log`, `.toc` and similar files. Check `.gitignore`: the draft committed `main.bbl` and
  `main.pdf`; commit them only for the final build.
- Then: `pdfinfo main.pdf` (pages); `pdffonts main.pdf` (Times and Helvetica / Arial present); `grep -E "undefined|Citation .* undefined" main.log`
  (must be empty).

### 6.4 Cut list (in this order, if time runs out)

1. Optional charts (ch. 8 tests per module; ch. 9 chart (d)).
2. App. G architecture evolution as prose → keep only the table.
3. The User Manual chapter → a 2-page appendix "Quick user guide" (decision U1 fallback).
4. App. F problems and solutions → keep only the post-2026-11-03 rows plus a pointer to P&S.
5. The Implementation Details chapter → keep it as a section of ch. 7 (decision U1 (b)).
6. Bibliography additions beyond the tools in Form 13.

**Never cut:**
- Form 10 and Form 13;
- the AI-usage log;
- the format fixes F2 / F5 / F6 / F9 / F10 / F13;
- the GPU COLMAP section;
- the test update;
- raw-next-to-aligned scores;
- signatures.

### 6.5 Final checklist (tick all before submitting)

- [ ] File name exactly `FYP1-FinalReport-F26-115-BuildScan3D.pdf`; PDF only; copied to `docs/final-submission/`.
- [ ] Page numbers: roman → arabic at the Introduction, top right, none on chapter first pages; headers as F10.
- [ ] Abstract ≤ 125 words; executive summary ≤ 2 pages.
- [ ] Signed pages merged in place: anti-plagiarism (3 students + supervisor), Form 10 (if signed), Form 13 declaration
      (3 members), AI-usage log (supervisor countersign line). Scan to PDF, then with `anthropic-skills:pdf` (pypdf /
      `qpdf --empty --pages main.pdf 1-N signed.pdf 1 main.pdf N+2-z -- out.pdf`). Then check the page numbers did not
      shift the TOC: keep the same page count by replacing pages one for one.
- [ ] Every appendix cited in the text ("see Appendix X").
- [ ] `grep -rn "TODO\|\[TEAM\|\[Team" chapters/` is empty.
- [ ] Build log: no undefined references or citations; bibliography alphabetical.
- [ ] Spell check (`aspell -t -c` per file, or the editor); capitalised words checked by eye.
- [ ] Ten numbers spot-checked against section 5.1.
- [ ] Every screenshot caption has date, scan / version and source; no mock data presented as real.
- [ ] Branch features (web-auth, app-pathfinding, lod-measure, robust-capture) named as such.
- [ ] Submitted through https://forms.gle/LFL9FuvnCdDAWNEFA by **21:00** on 2026-12-06 (deadline 23:59); confirmation
      screenshot saved.
- [ ] LOG.md, STATUS.md §7.11 / §8 and MAP.md updated; branch pushed (allowed for `docs/`); PR to `master` opened, not merged.

### 6.6 Other things the committee will want near the report (short list; not the writer's task)

- Presentation `docs/final-submission/FYP1-FinalPresentation-F26-115-BuildScan3D.pptx` (draft, 12 slides + backup):
  update the numbers from 5.1 (`anthropic-skills:pptx`).
- Demo script `docs/report/final-eval/DEMO_SCRIPT.md`: a pre-processed scan as fallback.
- Poster: `docs/FYPPoster-F26-115-BuildScan3D.pdf` (in `master`).
- UAT sheet: if any session is run before the demo, its results go into ch. 8; otherwise "not yet executed".
- Each member rehearses C.14.1 for their own modules (explain, justify, predict what breaks, modify).

## 7. Skills and tools

### 7.1 Skills to load, by part

| Part | Skill / tool | For |
|---|---|---|
| Every chart (ch. 7 speed bars, ch. 9 PSNR dots, stage-time stacks, compression size vs quality, LoD frame times) | **`dataviz`** (read it before the first chart). Output PNG / PDF via matplotlib into `ThesisFigs/charts/`, data from `runs.tsv` / TRAINING | charts |
| Architecture, deployment, sequence, state, activity, component diagrams | TikZ with `tikz-uml.sty` (preferred, already loaded); artifact `guide` topic `diagrams` only for a quick non-LaTeX sketch | ch. 5, App. L |
| Run catalogue, decisions, traceability, Form 13 tables | Python script → LaTeX `longtable`; `anthropic-skills:xlsx` only if a spreadsheet copy is wanted | App. D, E, H, B |
| Build checks, page count, fonts, merging signed pages, numbering | **`anthropic-skills:pdf`** (pypdf, qpdf, `pdffonts`, `pdftotext`) | final assembly |
| Forms as Word (only if the committee wants Word forms) | `anthropic-skills:docx` | Form 10 / 13 |
| Web screenshots (dashboard, projects, viewer, measuring, plan, phone width) | **`run`** + a CDP / Playwright script (the planner's `pageshot.mjs`, section 7.3), or **`anthropic-skills:built-in-browser`** when the session runs in the desktop app (not available in the planner's VS Code session) or `anthropic-skills:chrome-browser` | User Manual, ch. 7 / 9 |
| Existing-products chapter, only if thin | `anthropic-skills:deep-research` | ch. 2 (not needed today) |
| Presentation | `anthropic-skills:pptx` | slides only |

### 7.2 Which skills go to which session

| Session | Skills to load | For |
|---|---|---|
| Opus planner (this one) | `anthropic-skills:pdf` (handbook pages, draft PDF fonts and pages); `run` for the test screenshots. `anthropic-skills:built-in-browser` was asked for but could not be used: this is a VS Code session without the desktop browser pane; a headless Chrome over CDP was used instead | planning, checking the draft |
| Sonnet writer, text chapters | none special; build with `pdflatex` / `bibtex` (where TeX exists, U4); `anthropic-skills:pdf` to check the built PDF | chapters 1 – 11, front matter |
| Sonnet writer, figures and tables | `dataviz` (read before the first chart), TikZ (or artifact `guide` topic `diagrams`), `anthropic-skills:xlsx` only for spreadsheet copies, `run` + `anthropic-skills:built-in-browser` or `anthropic-skills:chrome-browser` (or the CDP script) for screenshots | figures and generated appendices |
| Sonnet writer, final assembly | `anthropic-skills:pdf` (merge signed forms, number, verify); `anthropic-skills:docx` only if a form must be Word | final PDF `FYP1-FinalReport-F26-115-BuildScan3D.pdf` |
| Optional | `anthropic-skills:deep-research` for ch. 2 if thin; `anthropic-skills:pptx` for the presentation | not the report itself |

### 7.3 Screenshots and live evidence

**Taken by the planner on 2026-12-04** (lab PC, `scripts/buildscan web` on `master` `c725b81`, headless Chrome 1600 × 900;
the viewer with SwiftShader WebGL because the GPU back ends failed headless):

| Id | File (`ThesisFigs/screens/`) | Shows | Use |
|---|---|---|---|
| S1 | `web-login-2026-12-04.png` | sign-in page of `master` (prototype sign-in, no real authentication; real sign-in is `feature/web-auth`, not merged) | User Manual, with that caption |
| S2 | `web-projects-local-2026-12-04.png` | Projects with the real scan bundles of the lab PC (scan #8, #6, #3 cards with layout thumbnails) | ch. 7, User Manual |
| S3 | `web-projects-390px-2026-12-04.png` | Projects at phone width (390 × 844) | ch. 7 (HCI), User Manual |
| S4 | `viewer-scan008-r1119c-2026-12-04.png` | viewer, scan #8 (`scan_008_7b486c855ed6`, run R-057 tag `r1119c`), brick walls, fixture markers. **Shows a person** (U12) | only if U12 allows; else replace |

Not kept: the local dashboard, which shows fixed demo content (5.3). Take it in deployed mode instead (S5).

**For the writer to take on this PC** (same method). The script is `/tmp/claude-1002/s/422346163954/scratchpad/pageshot.mjs`
(scratch, may be gone): copy it to `docs/report/final-eval/tools/pageshot.mjs`, or write the same 30 lines again. Run it
with `micromamba run -n bs-ns node pageshot.mjs <out.png> <url> <w> <h> <waitMs>`, and set
`ANGLE="--use-angle=swiftshader --enable-unsafe-swiftshader"` for the viewer pages.

| Id | Page | Notes |
|---|---|---|
| S5 | `/dashboard` in deployed mode (`SCANS_LOCAL=0` / production build, or `https://build-scan-3d.vercel.app/dashboard`) | real counts, no demo panels (D-110) |
| S6 | viewer, main room `newroom` (`/viewer/newroom-scan`) default view | the best model; the GPU back end failed headless, so use SwiftShader |
| S7 | viewer "Top" view with the layout / plan of a closed room (scan #6 `r1119b6` = R-059, or scan #8 `r1119c`) | ch. 9 layout |
| S8 | Scan Layers panel with a group hidden (ceiling) | User Manual |
| S9 | measuring: two points and the "#n · distance" label | User Manual, ch. 9 |
| S10 | fixture size card | FR10 |
| S11 | `/floorplan/<id>` or `layout/plan.png` / `plan.svg` of R-059 | ch. 7 |
| S12 | viewer `?lod=auto&stats=1` on scan #8 | ch. 9 LoD (caption: opt-in) |
| S13 – S15 | GitHub: Actions run 46934557526 (621 passed), branches, releases v0.3.10 | App. K (Zaid's TODO) |
| S16 | `scripts/buildscan watch` of a finished run (terminal), or the R-158 `run_full.log` stage lines | User Manual / Implementation. Only from existing logs: **do not start a run** |
| S17 | server: `scripts/start_server.sh` in `dry_run`, an upload log excerpt from `server/` logs of scan #3 (2026-11-12) | only if no pipeline starts; dry_run starts nothing |

**Umair takes these on his phone** (app v0.3.10 from GitHub Releases; this PC has no Android SDK or device):

| Id | Screen | Steps | File name |
|---|---|---|---|
| P1 | Capture tab while recording, quality banner and coverage dots | open app → Capture → record 10 s in a textured corner | `app-capture-recording.png` |
| P2 | quality banner red (move fast on purpose) | same | `app-capture-banner-red.png` |
| P3 | Scans tab with a recording card and the connection bar | Scans | `app-scans.png` |
| P4 | Server tab (USB steps, Wi-Fi address) | Server | `app-server.png` |
| P5 | upload in progress (MB/s, time left, Stop) | Scans → upload over USB | `app-upload-progress.png` |
| P6 | update dialog / "What's new" | Server → Check for updates | `app-update.png` |
| P7 – P9 | **only if the guidance build is shown at all:** guidance card, mini-map, summary card from the CI APK of `feature/app-pathfinding` | install the CI APK | `app-guidance-*.png`, captions "branch, not released" |

Phone screenshots go to `ThesisFigs/screens/` with the date in the name. Each gets a claims-register row. Mock-ups are never
shown as the real UI.

**Pipeline figures from existing outputs only** (no re-runs):
- layout plans: `gs_*/layout/plan.png`, `plan_square.svg` (lab PC: scans #3, #6, #7, #8);
- semantic views (exists);
- render vs photo sheets from `eval_*` folders (3070 PC: newRoom, scan_009, ask Tayyab);
- `offpath_views.py` sheets (3070 PC).
STATUS §6 says which machine holds what.

## 8. Things only Umair or the team can supply

1. Answers U1 – U12.
2. The mid-evaluation feedback e-mail (4 Nov 2026) as a screenshot (U5).
3. Supervisor meetings since 2026-10-19: dates, agenda, attendees (U6); confirmation or removal of the 14 / 19 October dates.
4. Results of the 2026-12-02 end-to-end phone test (CHECKS_FOR_UMAIR §G, G0 – G12): did it happen, what worked, timings,
   the scan number. If it did not happen, say so; TC-31 stays "not executed".
5. Tape sheets (#20) and fixture check sheets (#21), if any were filled since 2026-11-23.
6. Phone screenshots P1 – P9.
7. Signatures: anti-plagiarism (3 students + supervisor), authors' declaration, Form 13 declaration, Form 10 if signed,
   supervisor countersign on the AI-usage log.
8. Owners and due dates for Form 10 rows (U9).
9. Each member's agreement to the AI statement and Form 13 classification (Tayyab, Zaid).
10. Confirmation of "Other development tools" (Nsight, Postman, Android Studio version).
11. Room names for scans #1 – #8 (STATUS §2 "to fill in"), for captions.
12. The panel feedback of the proposal defense beyond the e-mail of 14 Sep 2026, if any exists outside the repository.
13. Where the PDF is built (U4), and the TeX install if on this PC.

## 9. Runs over but not closed (CLAUDE.md "Runs are always closed")

On `master`:
- R-220 "(running)", TRAINING index line 250 / entry line 5736;
- R-223 "(running)", lines 253 / 5827;
- R-221 and R-222 "queued / not run yet", lines 251 / 252;
- R-052's entry has no end time (entry line 1290; the index gives about 78 min).

On `origin/feature/robust-capture`:
- R-220 is closed (Kept);
- R-223 is closed (Kept);
- R-221 / R-222 are still queued;
- **R-225 "(running)" since 2026-12-03 about 00:20**.

All belong to Tayyab and the 3070 PC: their files are not on this PC, so the planner could not close them.
`scripts/run_times.py check` on `master`: 204 rows, **0 FAIL**, 47 WARN. 42 of the WARNs are work folders on the 3070 PC.
The other five are real (re-run by the planner on 2026-12-04):
- R-052: model time 25.5 min not quoted in TRAINING;
- R-071: model time 30.2 min and wall time 55.0 min not quoted (two warnings);
- R-140: wall time 65.0 min not quoted;
- `dataset/scan_007_e6d4f090f88e/work_r110g7_sfm` (R-110's tag) has timing files but no row in `runs.tsv`.

The R-110 row is Umair's to add.

## Appendix: sources read

The planner read every file below during this session (2026-12-04).

- `docs/progress/REPORT_PLAN_PROMPT.md` (on `docs/branch-overview-2026-12-04`).
- `MAP.md` (all), `CLAUDE.md` (all), `docs/progress/STATUS.md` (all).
- FYP Handbook, 3rd edition 2026 (the uploaded copy; identical by MD5 to `docs/FYP-Handbook.pdf` on
  `origin/docs/branch-overview-2026-12-04`, commit 7c79b84): p.10 – 14, 17 – 23, 28, 35, 39 – 40, 45 – 46, C.8.4, C.14.1.
- `docs/report/mid-eval/README.md`; `report-fix-notes/REPORT_FIX_BRIEF.md`, `FIX_LOG.md` (start); the headings of
  `BuildScan3D_MidEvaluation_Summary.docx`; the mid report `main.tex` input list and chapter files (names); the
  Final / Form / disclosure lines of `FYP-1-Mid-Assessment-Guidelines-and-Rubrics.pdf`; mid PDF page counts (112 and 56).
- `docs/report/final-eval/README.md`; `docs/final-submission/README.md`; `BuildScan3D_Final_Report/main.tex`;
  `fast-nuces-bs.cls` (format parts); `references/references.bib` (entries); the headings and TODO markers of every
  chapter file.
- In full: `04_abstract`, `06_executive_summary`, `08_document_control`, `chapter3_iteration_plan`, `chapter7_iteration2`,
  `chapter8b_evaluation`, `appendix_action_register`, `appendix_forms`, `appendix_meetings`, `chapter10_fyp2_plan`.
- In part: `chapter8_testing` (lines 1 – 140), `chapter9_development_evidence` (lines 120 – 200), `chapter4_requirements`
  (FR / NFR rows).
- The diff counts of every chapter against the mid report.
- `docs/progress/MERGE_NOTE_2026-12-01.md`, `FINAL_PLAN.md`, `WEEK_PLAN_2026-11-30.md`, `BRANCHES_2026-12-04.md` (from its
  branch).
- Headings of `COMPLETION_PLAN.md`; `CHECKS_FOR_UMAIR.md` §E – §G (start); `docs/report/final-eval/UAT_SHEET.md` (start);
  `DEMO_SCRIPT.md` (headings); headings of `docs/HCI.md` and `docs/SECURITY.md`; `android/CHANGELOG.md` (start).
- `tests/` (`def test_` count per file); `prototype/web-ui/tests/`; `prototype/web-ui/src/components/Viewer3D/` (file
  list); `scripts/buildscan` (web part); `scripts/viewer_shots.mjs` (start); `.github/workflows/ci.yml` (size check).
- GitHub: CI run 46934557526 log (test totals), `gh release list`, `gh run list`; `git branch -r`, `git log` of the report
  folder.
- Read by two read-only helper agents, results checked against the files where used: `DECISIONS.md` (all),
  `Problems_and_Solutions.md` (all), `LOG.md` (all, closely from 2026-10-19), `TRAINING.md` (index and entries),
  `runs.tsv` (all), `scripts/run_times.py check`, other branches' TRAINING / DECISIONS headings, `prototype/web-ui/public/scans/`
  and `scans_archive/` listings.

**Not read** (named so nobody assumes they were):
- `docs/proposal/*.docx` (proposal v4);
- `docs/Research Papers/` content;
- `Training_Analysis.md`, `COMPLETION_PLAN.md` body, `docs/CI_CD.md`, `docs/PROCESSING_GUIDE.md`, `docs/RUN_PIPELINE.md`,
  `docs/Flow.md`, `prototype/web-ui/STATUS.md`, `AGENTS.md`;
- the bodies of chapters 1, 2, 5, 6, of the remaining appendices, and of the rest of ch. 8 / ch. 9 (development evidence);
- `server/`, `src/` and `android/` code beyond file names;
- the 152-page draft PDF itself (only `pdfinfo` / `pdffonts`).
The writer reads the ones its chapter needs.
