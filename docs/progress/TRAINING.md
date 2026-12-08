# BuildScan3D: Training and Processing Run Log

**Purpose.** One entry for every processing or training run (local, friend's PC, RunPod, Kaggle), and **every error
that happens during that run**: crashes, OOMs, hangs, wrong outputs, environment problems, and how each was fixed or
worked around. Write to it during the run, not afterwards from memory. A run that failed still gets an entry.
Rules for all team members and agents: [CLAUDE.md](../../CLAUDE.md). Why a recipe was chosen goes in
[DECISIONS.md](DECISIONS.md); deep analysis goes in [Problems_and_Solutions.md](Problems_and_Solutions.md).

## How to add a run

Copy the template below to the **end** of "Runs" with the next run ID (`R-NNN`). Fill in the header before starting,
add errors as they happen, fill in the result at the end, and add a one-line row to the index.

```markdown
### R-NNN · YYYY-MM-DD · <short name, e.g. v9 room 2 full pipeline>
- **Who / machine:** <name> · <RTX 3070 PC | this PC (Ubuntu, RTX 4000 Ada) | friend's PC | RunPod <GPU> | Kaggle>
- **Branch / commit:** <branch> @ <short hash> (uncommitted changes: yes/no)
- **Dataset:** <capture name> (<frames>, <length>)
- **Command(s):** `<exact command lines>`
- **Goal:** <what this run should show, what it is compared against>
- **Start → end:** HH:MM → HH:MM (<total min>), stage times: <select / SfM / prior / init / train / export>
- **Errors during the run:**
  1. HH:MM <stage> — <exact error message or symptom> → cause: <...> → fix / workaround: <...> (resolved: yes/no)
- **Result:** <output folder>; <metrics: PSNR / SSIM / sharpness / flatness / room size / fixtures>
- **Verdict:** <kept / rejected / inconclusive> — <one line why>; decision → D-xxx if one was made
```

## Run index

Backfilled on 2026-11-06 from Problems_and_Solutions.md (P&S), the old TODO ([archive/TODO.md](archive/TODO.md)) and
branch notes: those runs were not logged at the time, so commands and exact times are only given where the sources
have them. All backfilled runs were on the Windows RTX 3070 PC (8 GB) unless stated.

**Renumbered runs (2026-11-19, D-079).** Tayyab's runs on the RTX 3070 PC (2026-11-12 / 14) and Umair's runs on the
Ubuntu PC were both numbered R-032 – R-040 in parallel branches. When they met on `master`, Tayyab's nine got the next
free numbers; every reference in the records and code comments was changed with them. Older commit messages, issues
and file names on the 3070 PC (e.g. `gs_v10inc/topdown_vs_R-036.jpg`) still use the old numbers:

| Old (3070 PC, before 2026-11-19) | R-032 | R-033 | R-034 | R-035 | R-036 | R-037 | R-038 | R-039 | R-040 |
|---|---|---|---|---|---|---|---|---|---|
| **New** | R-062 | R-063 | R-064 | R-065 | R-066 | R-067 | R-068 | R-069 | R-070 |

Second clash, same rule (2026-11-19, merge of `master` into `docs/featureless-tracking-plan`): Tayyab's night runs
**R-053 → R-071** (scan_009 loop closure) and **R-054 → R-072** (newRoom validation); his decision **D-069 → D-080**
(featureless tracking, option 1) and open decisions **OD-12 → OD-14**, **OD-13 → OD-15**. Commit messages `c1b2b8f`,
`113e7a5` and the scripts `r053.sh` / `r054.sh` in the dataset folders keep the old numbers.

R-032 – R-040 now always mean Umair's runs on the Ubuntu PC; R-041 – R-046 (Tayyab) did not collide and are unchanged.

**Renumbered runs (2026-11-23, D-091).** Tayyab's branch `docs/featureless-tracking-plan` (pushed 2026-11-18 – 22) already
used R-047 – R-052, R-071 – R-100 and D-080 / D-081. Umair chose to renumber ours: **R-071 → R-101** (scan #6 GPU COLMAP;
tag `r071g6` and screen `run-r071g6` keep the old name), **R-072 → R-102**, the Step 4 session's **R-085 / R-086 → R-103 /
R-104**, the pending GPU-COLMAP decision **D-080 → D-082**. A comment in `sfm_colmap.py` keeps "R-072" (not edited while
R-101 runs). Next free: R-105, D-092.

**Tayyab's runs after D-091 (2026-11-23, D-096).** Tayyab's unpushed session had also taken R-101 – R-103 and D-082;
they became **R-120** (pose refinement), **R-121** (gated second loop round), **R-122** (viewer model) and **D-095**
(analyzer plan). Scripts / logs in the dataset folder keep `r101` – `r103`. Next free on Tayyab's side: R-123, D-097;
Umair's side continues at R-105.

**Speed session (from `exp/colmap-cudss`, 2026-11-23):** tag `r071g6` and screen `run-r071g6` keep the old name), **R-072 → R-102**, the Step 4 session's R-085 / R-086 → R-103 /
R-104 (on `feature/run-times`), the pending GPU-COLMAP decision **D-080 → D-082**. A comment in `sfm_colmap.py` keeps
"R-072" (not edited while R-101 runs). Next free: R-117, D-094 (R-105 – R-113: Step 3.19 T1 – T8; R-114 / R-115: T1 checks, D-092; R-116: GPU fallback test, D-093).


| Run | Date | Name | Machine | Time | Result | Verdict |
|---|---|---|---|---|---|---|
| R-001 | 2026-10-06 | roomAttemptSadness own trainer v1–v3 (7k steps) | 3070 | 5–8 min train | v3: colour-fit 21.37 dB, SSIM 0.769; floaters 10.7 → 7.4% | Superseded |
| R-002 | 2026-10-09 | roomAttemptSadness2 `gs`, `gs_fixed`, `gs_fixed2` | 3070 | — | train-view 21.36 → 22.97 → 23.60 dB | Superseded |
| R-003 | 2026-10-09 | Overfit / capacity tests (20 / 100 frames) | 3070 | — | 31.15 / 26.81–28.15 dB | Diagnosis |
| R-004 | 2026-10-10 | `gs_v4` own trainer new recipe vs splatfacto on same inputs | 3070 | — | held-out 24.70 vs **27.81 dB** | Splatfacto adopted (D-010) |
| R-005 | 2026-10-10 | `gs_pocket8k` PocketGS-style prior | 3070 | 12.7 min train | coherent off-path, softer | Default, then superseded |
| R-006 | 2026-10-10 | ARKitScenes 47333462 trainer experiments (Zaid) | Kaggle T4 | 8.6 + 1.3 min prep | depth target alone no gain; fading losses +0.8 dB | Branch only |
| R-007 | 2026-10-10 | newRoom `gs_final`, `gs_measured`, `gs_sparse` | 3070 | ~1 h 50 processing; 22 min | geometry median 6.9 / 5.2 / 1.9% | Superseded |
| R-008 | 2026-10-11 | COLMAP PatchMatch depth (`colmap_mvs.py`) + `gs_colmap`, `gs_colmap_nc` | 3070 | ~2 h MVS; 17 / 28 min | best 22.67 dB / 0.782 | Superseded by SfM |
| R-009 | 2026-10-11 | SfM v1, v2b, **v3** (newRoom) | 3070 | ~75 min e2e | v3 25.57 dB / 0.857, 0.59% geometry | v3 kept (D-014, D-015) |
| R-010 | 2026-10-11 | v3 recipe on roomAttemptSadness2 | 3070 | — | SSIM 0.912, geometry 0.45% | Validated |
| R-011 | 2026-10-11 | splatfacto-big thresholds | 3070 | died ~step 12.5k | CUDA OOM | Rejected |
| R-012 | 2026-10-12 | Overnight v4_sharp, v5, **v6** | 3070 | ~4 h e2e (PatchMatch 2 h 15) | v6 26.52 / 0.8886 | v6 kept (D-018) |
| R-013 | 2026-10-21 | v7 fast pipeline | 3070 | 24 min 56 s | 24.83 / 0.848 | Rejected (D-020) |
| R-014 | 2026-10-24 | v8 ablation: R0, v8dash30, v8geo, v8fast15, **v8geofast15**, strong20, mono15 | 3070 | 27.8–69.6 min train | v8geofast15 25.27 / 0.8281 in 30.2 min | Kept (D-021) |
| R-015 | 2026-10-24 | v8geofast15 on all frames → `saved_models/2026-10-24_v8_geofast15` | 3070 | — | priors misaligned (bug found 10-27) | Do not use (D-028) |
| R-016 | 2026-10-24 | `run_v8.py` end to end (v8e2e) | 3070 | 44 min | door wall breaks off-path; 956 frames registered | Rejected |
| R-017 | 2026-10-24 | Metric3D speed test (100 frames) | 3070 | 75 / 39 / 14 s | aligned error 1.8 / 1.8 / 2.0% | fp16 default |
| R-018 | 2026-10-26 | SfM variants: guided, `--bridge`, `--retrieval 20`, ALIKED | 3070 | 9.6 / 24.6 / 21.8 / 33.1 min | retrieval: 1164 frames, 5.8 cm from v6 | Retrieval kept (D-022) |
| R-019 | 2026-10-26 | v9planar, v9fmvs, v9fmvsmono, v9blur | 3070 | 27.7–40.0 min train | see entry | Inputs to D-023 |
| R-020 | 2026-10-26 | **v9e2e** end to end | 3070 | 96 min | 25.16 / 0.8247, flatness 0.77 cm | Kept (D-023) |
| R-021 | 2026-10-27 | v9pgsr | 3070 | 46 min train | 25.09 / 0.8254, sharpness 0.88 | Kept (D-025) |
| R-022 | 2026-10-27 | First all-frames v9 model | 3070 | — | walls 1.9–5.0 cm, "ceiling" 2.42 m | Bug found (D-028) |
| R-023 | 2026-10-27 | Final all-frames v9 + PGSR-lite → `2026-10-27_v9_semantic_pgsr` | 3070 | 46 min (+ rerun after power cut) | best model | Kept |
| R-024 | 2026-10-27 | Semantics v9 (`semantic2d` + `semantic3d`), mesh | 3070 | 7–8 min 2D; seconds 3D; 20 s mesh | 15 fixtures, 13 correct | Kept |
| R-025 | 2026-11-03 | Semantics v10 | 3070 | 38 min 2D | 15/15 correct, 15/17 found | Kept (D-027) |
| R-026 | 2026-11-03 | `.ksplat` compression v1 / v2 (Zaid) | not recorded (software rendering) | — | v1 18.4 MB (−88%), v2-A 40.2 MB (−73%) | Branch only (OD-1) |
| R-027 | 2026-11-06 | Environment setup of this PC (STATUS §7.1 step 1) | this PC (Ubuntu, RTX 4000 Ada) | ~2.5 h | all checks pass; `scripts/setup_linux.sh` | Envs ready; first data run pending |
| R-028 | 2026-11-06 | First Linux run: Umair's room, full v9 + PGSR → semantics → mesh → web | this PC (Ubuntu, RTX 4000 Ada) | stopped after ~5 min | select / SfM / prior OK on Linux | Abandoned (stopped by Umair) |
| R-029 | 2026-11-06 | Umair's own run of the same recording, full pipeline (`--tag umair`) | this PC (Ubuntu, RTX 4000 Ada) | 34.7 min | **first complete run on Linux**; corridor end, 0 fixtures, 1 wall | Kept as pipeline test (scene not a room) |
| R-030 | 2026-11-06 | `scan_646070948603` (lab room, 97 s), full pipeline through `scripts/buildscan` (`--tag r1106`) | this PC (Ubuntu, RTX 4000 Ada) | 50.2 min | ran clean; 2 walls, 8 fixtures; **room height 1.50 m looks wrong** | Inconclusive (scale / ceiling not checked) |
| R-031 | 2026-11-12 | scan #3 `scan_003_6de634cbb8b2` (classroom, first v0.3.6 recording, 185 s), full pipeline (`--tag r1112`) | this PC (Ubuntu, RTX 4000 Ada) | 81.0 min (run_v8 64.7) | ran clean; 875/885 frames; **height 2.74 m** (plausible); 2 walls, 0 corners, 21 fixtures | Kept (`saved_models/2026-11-12_r1112_scan003/`); baseline stage times; quality and tape not measured |
| R-032 | 2026-11-12 | Layout diagnostics on scan #2 / #3 (read-only, plan 4.1) | this PC (Ubuntu, RTX 4000 Ada) | seconds per pass | models tilted 9.1° / 12.1° from ARCore gravity (Sim3 from camera centres only); levelled prototype: scan #3 4 walls, 3 corners ~90°, 2.52 m | Diagnosis
| R-033 | 2026-11-12 | `sfm_colmap.py --stage export` with ARCore gravity (D-071), scan #2 / #3, scratch output | this PC (CPU) | seconds | models level (0.06° / 0.00°); scale 0.0937 / 0.9521 (+0.45% on scan #3) | Kept
| R-034 | 2026-11-12 | `level_model.py`: levelled copies of scan #2 / #3 models (tags `r1106lev`, `r1112lev`) | this PC | seconds | rotated 9.09° / 12.10°; renders match the source at 85–98 dB (after an SH transpose bug, fixed) | Kept
| R-035 | 2026-11-12 | scan #3 levelled (`r1112lev`), layout → web | this PC | 18.0 min | 4 walls, 3 corners ~90°, height 2.52 m, floor 32.27 m², 18 fixtures | Kept (Step 4 layout / semantics of scan #3); tape pending |
| R-036 | 2026-11-12 | scan #2 levelled (`r1106lev`), layout → web | this PC | 8.5 min | height 1.50 → 2.41 m (wall-top rule), 1 wall, 10 fixtures | Inconclusive: weak capture (camera in 0.8 × 0.7 m); re-record |
| R-037 | 2026-11-12 | newRoomAttemptSadness, R-023 recipe, full pipeline (`r1112nr`), first run with D-071 / D-072 | this PC (Ubuntu, RTX 4000 Ada) | 103.0 min (run_v8 81.4) | 1157/1166 frames; gravity 0.00°; 6.63 × 4.37 m (R-023 6.60 × 4.36); height 2.81 m (R-023 2.72, via D-072); 18 fixtures (15) | Kept (machine agreement on size); height and PSNR not settled |
| R-038 | 2026-11-16 | scan_008_7b486c855ed6, R-023 recipe, full pipeline (`r1116`), first Infinix X6833B capture | this PC (Ubuntu, RTX 4000 Ada) | 49.7 min, did not finish | 1639 of 10255 frames; COLMAP `global_mapper` killed by OOM (26.1 GB) at 13:16 | Failed (OOM in SfM) |
| R-039 | 2026-11-16 | scan_008 re-run with `--window 9` (`r1116w9`, D-073), R-023 recipe otherwise | this PC (Ubuntu, RTX 4000 Ada) | 166.7 min (run_v8 145.4) | 1118/1118 frames; gravity 0.00°; 5 walls, floor 21.26 m², ceiling 3.19 m; 11 fixtures (unchecked) | Kept for now (in the web UI) |
| R-040 | 2026-11-18 | scan #7 `scan_007_e6d4f090f88e` (269 s), R-023 recipe, default window 6 (`r1118`) | this PC (Ubuntu, RTX 4000 Ada) | 200.6 min (run_v8 175.4) | 1159/1160 frames; gravity 0.00°; 6 walls, floor 19.66 m², ceiling 3.40 m; **0 fixtures (29 rejected)** | Inconclusive (fixtures) |
| R-041 | 2026-11-14 | newRoom: Fast training + PGSR-lite on newRoom (`pgsrfast`) | 3070 | 33.0 min train (R-021: 46) | 25.02 / 0.8232, sharpness 0.87 | Speed-ups OK with PGSR (R-021 flatness 1.27 vs 1.34 cm) |
| R-042 | 2026-11-14 | newRoom: MCMC with a larger budget (`mcmc1m`) | 3070 | 40.4 min train | 24.74 / 0.8200, sharpness 0.69 | Rejected |
| R-043 | 2026-11-14 | newRoom: revised opacity on clone / split (`revop`) | 3070 | 28.5 min train | 25.02 / 0.8244, flat 0.73 cm, −10% size | Inconclusive |
| R-044 | 2026-11-14 | newRoom: lower densification threshold (`dg4`) | 3070 | 30.8 min train | 25.07 / 0.8243, sharpness 0.85, +40% size | Inconclusive |
| R-045 | 2026-11-15 | scan_009_057ed3beb4fc: full v9 + PGSR pipeline (`v9pgsr`), capture failed check_capture | 3070 | 32.4 min to the model; layout crashed | 87 / 5,629 frames registered, partial, scale unreliable | Rejected (record again) |
| R-046 | 2026-11-15 | scan_009_057ed3beb4fc: pose-free keyframes + SfM tests; ALIKED SfM model (`v9pf`) | 3070 | 34.0 min from export (train 25.1) | 535 frames over the whole walk (R-045: 87); misplaced cameras remain, scale unreliable | Inconclusive |
| R-047 | 2026-11-18 | scan_009: R-046's ALIKED model with the gyro rotation check (`--gyro_thr 2`, `v9pfg`) | 3070 | 32.2 min from export (train 25.3) | 370 frames; path jumps 51 → 21; +1.0 dB on common training views (not held out); jumps and shrunken blocks remain | Inconclusive |
| R-048 | 2026-11-18 | scan_009: incremental mapper on R-046's ALIKED matches + gyro check (`v9pfm`) | 3070 | 73 min SfM (stopped before training) | 684 frames in one component but locally wrong (IMU \|g\| 1.9); ARCore Sim3 182 broke the jump filter | Rejected |
| R-049 | 2026-11-18 | scan_009: SfM export only, gyro check + placing unplaced frames with gyro rotation + known-rotation fit (`v9pfp`) | 3070 (CPU) | ~1.5 min | 157 of 442 placed, 90 kept; 476 frames; path jumps 40 (R-047: 21) | Inconclusive |
| R-050 | 2026-11-18 | scan_009: diagnosis of the SfM failure (IMU scale per window, gyro pair test, short-range mapping, ARCore vs gyro) | 3070 | ~55 min | SfM locally wrong in both mappers; not wrong matches, not timing; ARCore poor (gyro corr 0.34); IMU clean | Diagnosis |
| R-051 | 2026-11-18 | scan_009: gyro-rotation + accelerometer SfM (`rot_sfm.py`, `v9pfr`) | 3070 | 30.0 min from export (train 22.8) | 698 frames, 23,508 points at 1.76 px; −1.9 dB vs R-047, blurrier; scale ~2–3× too large | Rejected |
| R-052 | 2026-11-19 | scan_009: R-051's poses refined by BA with gyro / accelerometer priors (`prior_ba.py`, `v9pfb`) | 3070 | ~78 min (two trainings) | 698 frames, reprojection 1.77 → 1.22 px, gyro kept (2 frames > 2°); +0.49 dB vs R-051; ≈ R-047 (mean 19.30 vs 19.31), loop not closed | Kept (coverage) |
| R-053 | 2026-11-19 | Layout re-runs on six rooms, no-roof check (#8), scratch output | this PC (Ubuntu, RTX 4000 Ada) | 8.8 min | scan #7: no roof, walls 3.12 m (was ceiling 3.435 m); 5 other rooms unchanged | Kept (#8) |
| R-054 | 2026-11-19 | scans #7 / #3: layout (#8 #9 #10) → semantics → mesh labels → web, tag `r1119a` | this PC (Ubuntu, RTX 4000 Ada) | 8.1 min | #7 no roof, 1 doorway + 3 window openings, open outline; #3 open outline flagged, triangle area gone, 4 false openings | Superseded (#9 fixed after it) |
| R-055 | 2026-11-19 | Layout on six rooms, `--debug`, default vs `--raised_max 1.5 --infer_gap 6` | this PC (Ubuntu, RTX 4000 Ada) | 16.9 min | scan #3 no false openings; `--raised_max` closes #7 and #8 (4 walls, 88–90°), drops nothing real | Kept (findings) |
| R-056 | 2026-11-19 | Four rooms, layout → web → plan with the 2026-11-19 defaults, tag `r1119b` | this PC (Ubuntu, RTX 4000 Ada) | 15.6 min | #7 no roof + 2 openings; #3 no false openings; newRoom closed, 29.41 m²; #8 open, 2 doorways | Kept (for Umair's checks) |
| R-057 | 2026-11-19 | Four rooms, layout → web → plan with the D-075 defaults, tag `r1119c` | this PC (Ubuntu, RTX 4000 Ada) | 16.7 min | #7 / #8 closed rectangles (17.99 / 26.44 m²); #3 tilt 0.29°; ceilings 4.3 → 0.04 cm; #8 lost a switch + socket | Kept (scan #8 corner = furniture, Umair) |
| R-058 | 2026-11-19 | scan #6 `scan_006_1e457a214ce1` (259.8 s), full pipeline, R-023 recipe + D-075 (`r1119`) | this PC (Ubuntu, RTX 4000 Ada) | 45.5 min, did not finish | 1159 frames, 12.56 M observations; COLMAP `global_mapper` killed by OOM (26.4 GB) at 16:14:39 while the agent ran web work | Failed (OOM in SfM) |
| R-059 | 2026-11-19 | scan #6 rerun after R-058, same recipe, PC kept quiet (`r1119b6`) | this PC (Ubuntu, RTX 4000 Ada) | 183.8 min (run_v8 162.5) | 1159/1159 frames; height 3.05 m, closed, 7 walls; 11 fixtures, 84 rejected | Kept (not checked by a person) |
| R-103 | 2026-11-23 | scan #6 fixture check sheet from R-059 (`fixture_checklist.py --rejected`, no GPU) | this PC (Ubuntu, RTX 4000 Ada) | < 1 s | `scan_006…/checks_r085/fixture_check.md`: 11 fixtures + 84 rejected; switches 2 / 5 maybe one plate | Kept (for Umair, #21) |
| R-104 | 2026-11-23 | Wall roughness in the mesh, where it sits (4.12, #18), four rooms, read-only, CPU | this PC (Ubuntu, RTX 4000 Ada) | 3.4 s | 16 of 20 walls ≤ 0.26 cm; rough: newRoom wall 3 (2.88, bowed), scan #8 wall 1 (1.55, offset stretches), scan #6 wall 5 (4.70, two surfaces) | Inconclusive (look in the viewer) |
| R-062 | 2026-11-12 | Training speed-up: exact TV-loss / colour-affine fixes, blur colour grid once (`fast_t1`) | 3070 | 28.2 min train (was 42.5) | 25.14 / 0.8251, sharp 0.80, flat 0.81 | Kept (proposed) |
| R-063 | 2026-11-12 | Photometric-only fast-MVS init (`fast_t2_photo`) | 3070 | init 7.5 min (was 20.1) | 25.16 / 0.8240, flat 0.78 | Kept (proposed) |
| R-064 | 2026-11-12 | Global mapper settings (`ba1`, `noretri`, default rerun) | 3070 | mapper 9.4 – 14.5 min | default runs differ by ~16 cameras | Inputs to R-065 |
| R-065 | 2026-11-12 | Fast pipeline end to end incl. `--skip_retriangulation` (`v10fast`) | 3070 | 61.6 min (was 96.2) | 24.56 / 0.8078, visible smears | Rejected (SfM shortcut) |
| R-066 | 2026-11-12 | New room `scan_3028a4de8fa0` (tiered lecture hall), normal SfM + speed-ups | 3070 | 48.8 min | fits training views; mini room inside the room (SfM scale collapse, see R-067) | Rejected |
| R-067 | 2026-11-12 | `scan_3028a4de8fa0`: incremental mapper instead of GLOMAP (fix R-066 mini room) | 3070 (CPU) | map 25.4 min | 581/842 frames in one correctly scaled model; front of room split off | Diagnosis confirmed |
| R-068 | 2026-11-12 | `scan_3028a4de8fa0`: fast recipe on R-067's 581-frame SfM (`v10inc`) | 3070 | 35.8 min (+ map 25.4, R-067) | no mini room; right-side walk missing | Kept |
| R-069 | 2026-11-14 | roomAttemptSadness2: full v9 + PGSR → semantics → mesh → web (`v9pgsr8`) | 3070 | 87.7 min to the model + 32 min after | height 2.78 m; 22 fixtures (unchecked) | Kept (fixtures to check) |
| R-070 | 2026-11-14 | newRoom: MCMC densification at the baseline budget (`mcmc620`) | 3070 | 35.0 min train | 24.65 / 0.8216, sharpness 0.64 (softer) | Rejected |
| R-071 | 2026-11-19 | scan_009: loop closure (gyro bias from far-apart pairs, rot_sfm with all pairs, prior BA; `v9pfl`) | 3070 | 55 min | 680 frames, loop closed (> 120 s pairs 15.6° → 3.5°), scale check ok; PSNR ≈ R-047 / R-052; scale ~2× too large (not applied) | Kept (most complete) |
| R-072 | 2026-11-19 | newRoom: validation of the R-071 recipe against the trusted SfM path | 3070 | 34 min | position error median 72 → 31 cm (p90 166 → 68 cm), scale 0.89; still far worse than normal SfM | Validation |
| R-073 | 2026-11-19 | newRoom: video point tracks (`video_tracks.py`) added to the R-071 recipe, against the trusted SfM path | 3070 | 11.6 min | position error median 31.1 → 37.5 cm (p90 68.4 → 74.2); 3D obs per image 370 → 682 | Rejected (as is) |
| R-074 | 2026-11-19 | newRoom: prior BA with loose position priors, with and without video tracks (are the priors the bottleneck?) | 3070 | 28 min | loose priors: 31.1 → 21.9 cm median (p90 68.4 → 48.3); with video tracks 22.9 cm | Kept (finding) |
| R-075 | 2026-11-19 | newRoom: prior BA with position priors nearly off (`--s_t1 30`), 150 iterations | 3070 | 20 min | **14.8 cm median, p90 35.9** (R-072: 31.1 / 68.4); cost still falling slowly at 142 iterations | Kept (finding) |
| R-076 | 2026-11-20 | scan_009: video tracks + prior BA with default / loose / nearly-off position priors (no training) | 3070 | 10 min | tracks fill little: 45 – 60 s still 0 points per camera; cameras < 10 points 202 → 173; priors nearly off → path jumps (max step 69× median) | Rejected (finding) |
| R-077 | 2026-11-20 | scan_009: video-track pair directions into `rot_sfm.py` (`--extra_pairs`), then prior BA (`v9pfv`, no training yet) | 3070 | 4 min | +1,321 directions from tracks, but 641 cameras kept (R-071: 698); 45 – 60 s: 36 cameras, still 0 points median | Rejected (as is) |
| R-078 | 2026-11-20 | Adaptive position priors in `prior_ba.py` (`--adapt_n 150`): tight where a keyframe pair has few 3D observations, loose where it has many; newRoom + scan_009 | 3070 | 21 min | newRoom 16.2 cm median, p90 29.6 (R-075 free: 14.8 / 35.9; R-071 recipe 31.1 / 68.4); scan_009 no jumps (max step 9.2× median), empty stretches unchanged | Kept (recipe for the BA step) |
| R-079 | 2026-11-20 | scan_009: track directions with more weight (`--extra_w 10` / `30`, `--extra_min_inliers 8`) into `rot_sfm.py`, then the R-078 adaptive BA (`v9pfw`, `v9pfy`, no training yet) | 3070 | 11 min | path now agrees with the tracks in 45 – 60 s (4.3° vs 46.9°); 647 cameras (×30), empty stretches still 0 points median | Kept as input for R-080 (×30) |
| R-080 | 2026-11-20 | scan_009: video tracks re-triangulated on R-079's path (`v9pfy`), then the adaptive BA (no training yet) | 3070 | 3.5 min | 7,263 track points; 90 – 105 s median 3D obs 3 → 23; 45 – 60 s still 1 (video has no trackable texture there); reprojection 1.13 px | Kept (best scan_009 SfM so far, not trained) |
| R-081 | 2026-11-20 | scan_009: train on R-080's camera model (`v9pfz`, R-071's training recipe) for the web viewer | 3070 | 28.8 min | 622 frames, 542,469 splats; training-view PSNR median 19.59 vs R-071 19.52 on 607 common frames, better on 61%; scale check ok | Kept (best scan_009 model so far, in the web viewer) |
| R-082 | 2026-11-20 | scan_009: plan 10.a baseline, R-081 recipe with 69 frames held out (`v9pfh`) | 3070 | 28.3 min | held-out (69 frames) PSNR 20.80, SSIM 0.874, flatness 8.18 cm, 573,257 splats; R-081 on the same frames (seen in training) 23.98 / 0.909 / 5.98 cm | Kept as the §10 baseline |
| R-083 | 2026-11-20 | scan_009: plan 10.f, R-082 plus gyro motion blur (`v9pfi`) | 3070 | 34.4 min | held-out PSNR 20.86 (R-082 20.80), SSIM 0.871 (0.874), sharpness 0.43 (0.28), flatness 9.85 cm (8.18), 586,509 splats; train 28.0 min (21.9) | Inconclusive |
| R-084 | 2026-11-20 | scan_009: plan 10.d, R-082 plus pose refinement in training (`v9pfj`) | 3070 | 29.3 min | held-out PSNR 20.20 (R-082 20.80), flatness 7.40 cm (8.18); after test-pose alignment (`eval_align.py`) 22.39 vs R-082 22.64, R-083 22.51 | Rejected (no gain once poses are aligned) |
| R-085 | 2026-11-20 | scan_009: plan 10.c, tracks ↔ path loop from R-080's model (`track_loop_r085`) | 3070 | 18.2 min | cameras 647 → 676 → 656, 3D obs median 120 → 91 → 109, < 10 obs 110 → 144 → 123; stopped after round 2 | Rejected (R-080 stays the best model) |
| R-086 | 2026-11-21 | scan_009: plan 10.e, R-082 with stronger geometry weights (`v9pfk`) | 3070 | 30.5 min | held-out PSNR 20.75 (R-082 20.80), **flatness 4.98 cm (8.18)**; aligned PSNR 21.85 (22.64); a flat sheet blocks the 134 s view | Inconclusive (flatter walls, lower PSNR) |
| R-087 | 2026-11-21 | scan_009: plan 10.b-1, rolling-shutter-rectified keyframes on R-080's cameras (`v9pfs`) | 3070 | 29.7 min | held-out PSNR 20.69 vs R-082 20.81 (rectified photos), flatness 3.55 vs 8.87 cm; aligned 22.22 vs 22.66; 51 – 53 s +1.6 dB aligned; views at 134 s and 186 s blocked | Inconclusive (run-to-run spread not known) |
| R-088 | 2026-11-21 | scan_009: R-082 repeated unchanged, run-to-run spread (`v9pfn`) | 3070 | 28.8 min | vs R-082: held-out PSNR 21.05 vs 20.80, flatness 6.65 vs 8.18 cm, aligned 22.55 vs 22.65; per stretch up to ±0.9 dB, per frame median 0.70 dB | Kept (noise reference) |
| R-089 | 2026-11-21 | scan_009: R-087 (rectified keyframes) plus path pruning in training (`v9pfo`) | 3070 | 29.4 min | blocked views 1 (R-087 16, R-082 7); PSNR 20.68, aligned 22.21 (R-087 22.18, R-082 22.64); 51 – 53 s aligned 24.18 (R-082 21.59) | Inconclusive (best in 51 – 53 s, not overall) |
| R-090 | 2026-11-21 | scan_009: R-082 plus path pruning in training (`v9pfq`) | 3070 | 28.2 min | blocked views 0 (R-082 7); PSNR 21.10, aligned 22.52 (R-082 22.64, R-088 22.54) | Kept: pruning costs nothing and removes the blocked views |
| R-091 | 2026-11-21 | scan_009: plan 10.b-2, SfM chain (features, rot_sfm, adaptive BA, one track round) on the rectified keyframes (`v9pfs2`) | 3070 | ~1 h 40 min of work (plus a pause) | final 647 cameras, 3D obs median 100 (R-080 120); 45 – 60 s: 30 cameras, obs median 0 (R-080 41, 1) | Rejected (not trained) |
| R-092 | 2026-11-21 | scan_009: R-090 plus depth priors for frames without SfM support (`--fill_scale`, `v9pfu`) | 3070 | 29.9 min | flatness 6.77 vs 9.92 cm (R-090), 0 blocked; aligned PSNR 22.26 vs 22.52, SSIM 0.880 vs 0.878; held-out pose correction 1.62° vs 2.02° | Kept for inspection (flatter, PSNR −0.26) |
| R-093 | 2026-11-21 | scan_009: plan 11.a, VGGT on keyframes (42 – 63 s) and dense video frames (44 – 60 s) (feasibility, no training) | 3070 | 22 – 43 s per chunk | textured part: rotation steps within 0.6 – 0.9° of the gyro, depth consistent across frames (2.5 – 5.3 % vs Metric3D priors 15.1 %); blank wall (48 – 60 s): steps 3.5 – 10° off (max 92°), confidence at its floor | VGGT cannot place the blank-wall frames; its depth is far more consistent than the per-frame Metric3D priors |
| R-094 | 2026-11-21 | scan_009: plan 11.b, camera path scale drift corrected with the room height, then R-090's recipe (`v9psc`) | 3070 | 29.2 min | room height along the walk 5.0 – 6.0 units (before 4.6 – 7.6); aligned PSNR 22.59 vs R-090 22.63 on 66 common held-out frames (late walk +1.1 – 1.2 dB, 51 – 53 s −2.1 dB) | Kept (cameras for 11.c); no image gain by itself |
| R-095 | 2026-11-21 | scan_009: plan 11.c, depth / normal priors rewritten from the room planes (`plane_prior.py`) on R-094's cameras (`v9ppl`) | 3070 | 24.8 min | neighbouring-frame depth disagreement 6.8 → 3.6 %; held-out PSNR 19.94 vs R-094 20.85, aligned 21.53 vs 22.59 (66 frames) | Rejected (the plane set is still fragmented) |
| R-096 | 2026-11-22 | scan_009: plan 11.d, loops closed with the long-range image pairs (`loop_path.py`, `prior_ba.py --pair_priors`) on R-094's cameras (`v9plp`) | 3070 | 28.3 min (+7 min solve / BA) | held-out loop pairs >= 60 s: 7.0 → 2.5° median; **aligned 22.67 → 23.63 on the 63 common held-out frames**, every stretch equal or better; off-path views more coherent | **Kept** (first clear gain) |
| R-097 | 2026-11-22 | scan_009: 11.d second round, loop pairs chosen with R-096's cameras and matched (`loop_match.py`, `v9plm`) | 3070 | 28.7 min (+3 min matching / solve) | aligned 22.93 vs R-096 23.63 (63 frames): four stretches better, 134 – 137 s broken (20.10 → 15.81) | Rejected (new pairs need a stricter check) |
| R-098 | 2026-11-22 | scan_009: 11.c second form, prior pixels contradicted by other views dropped (`prior_consistency.py`) on R-096's cameras (`v9pcs`) | 3070 | 24.0 min | loop-partner depth disagreement 12.4 → 9.1 %; aligned 23.61 vs R-096 23.63 (63 frames), SSIM 0.892 vs 0.888, flatness 8.54 vs 6.57 | Inconclusive, not adopted |
| R-099 | 2026-11-22 | scan_009: R-096's recipe on all frames, for the viewer (`v9plf`, `scan-009-loops`) | 3070 | 27.9 min | no held-out score (all frames); off-path views as R-096 | Kept (viewer) |
| R-100 | 2026-11-22 | scan_009: floater clean-up (`clean_splats.py --mono`) on R-096's model, no retraining | 3070 | 37 min (3 cleanings 20 s, evaluations 36 min) | aligned on 63 held-out frames: both rules 23.31, see-through rule only 23.54, camera-path rule only 23.40 (R-096 23.63); bathroom doorway (125 s) unchanged | Rejected as the doorway fix; see-through rule neutral, camera-path rule harmful |
| R-120 | 2026-11-22 | scan_009: R-096 plus camera refinement in training (`--pose_opt`, `v9plo`) | 3070 | 30.4 min (train 24.3, R-096 22.5) | aligned 23.96 vs R-096 23.63 (63 frames), SSIM 0.896 vs 0.888; 35 frames > 0.5 dB better, 13 worse; doorway (125 s) unchanged | Kept (modest gain, +1.8 min training) |
| R-121 | 2026-11-22 | scan_009: second loop round with a pair check (`loop_path.py --gate 10`), R-096's recipe (`v9plg`) | 3070 | 28.5 min + 1.5 min solve / BA | aligned 22.91 vs R-096 23.58 on 60 common frames; 30 – 90 s +1.6 – 1.8 dB, 134 – 140 s broken again (20.10 → 15.83); path hole 125.4 – 133.2 s found | Rejected (the hole, not the pairs, breaks 134 – 140 s) |
| R-122 | 2026-11-23 | scan_009: R-120's recipe (R-096 cameras + `--pose_opt`) on all frames, for the viewer (`v9plq`) | 3070 | 32.8 min (train 25.95) | no held-out score (all frames); 521,715 splats | Kept (viewer `scan-009-poseopt`) |
| R-123 | 2026-11-23 | scan_009: R-121's gated loop round with path holes held (`loop_path.py --hole_dt 2.5`), R-120's recipe (`v9plh`) | 3070 | 35.1 min (train 28.66) + 2 min solve / BA | aligned 22.83 vs R-120 23.97 (60 frames); 134 – 140 s still broken (15.52); R-121's 30 – 90 s gains lost | Rejected (the holes are not why 134 – 140 s breaks) |
| R-124 | 2026-11-23 | Analyzer, first part (`analyze_recording.py`) on the four test recordings (read-only, CPU) | 3070 | < 10 s per recording | newRoom / bedroom textured → normal SfM; lecture hall 68 % placed, 34 % holes → sensor path; scan_009 normal SfM 37 % placed → sensor path; labels match the known stretches | Kept (first thresholds by hand, not tuned) |
| R-125 | 2026-11-24 | scan_009: room-plane anchoring preview, splats near one shared plane per wall / floor snapped onto it (`plane_snap.py`) on R-120's model, no training | 3070 | snap 8 s, evaluation 11 min | aligned 20.32 vs R-120 23.96 (63 frames); 20 % of splats snapped onto 68 planes; planes form the room outline; glittery walls; two floor levels 0.56 units apart | Preview only: snapping must happen in training |
| R-126 | 2026-11-24 | scan_009: R-120's recipe with room-plane anchoring in training (`--plane_anchor`, `v9pla`) | 3070 | 31.5 min (train 24.93) | aligned 22.07 vs R-120 23.96 (63 frames); flatness 3.81 vs 6.12 cm; straight walls from above; 134 – 140 s broken (15.87); ~95 % of splats moved | Inconclusive: flatter walls, −1.9 dB; anchoring too broad |
| R-127 | 2026-11-25 | scan_009: unplaced keyframes in path holes placed from image directions + gyro (`direction_fill.py`; `arcore_fill.py` rejected), R-120's recipe (`v9plb`) | 3070 | 33.4 min (train 26.46) + fill 1 min | aligned 23.22 vs R-120 23.96 (63 frames); 60 – 90 s −1.1, 134 – 140 s −2.1, 30 – 60 s +1.1 dB; 19 of 29 added frames survived the export jump filter | Rejected (added frames conflict) |
| R-128 | 2026-11-25 | scan_009: R-120 plus extra video frames between keyframes in weak / featureless windows (`densify_frames.py`, `v9pld`) | 3070 | 34.0 min (R-120 30.4; prior +2.1, init +1.0, train +0.8) | **aligned 24.25 vs R-120 23.96**, SSIM 0.898; 30 – 60 s +4.7 dB (4 frames), 0 – 30 s +0.9, 134 – 140 s −1.5; 266 frames added | **Kept** (new best, +3.6 min) |
| R-129 | 2026-11-25 | scan_009: R-128 plus learnable blur motion (`--blur_learn`, `v9plk`) | 3070 | 37.1 min (train 27.7, R-128 25.07) | aligned 24.09 vs R-128 24.25 (63 frames), SSIM 0.892 vs 0.898; 60 – 90 s +0.7, 134 – 140 s −1.2 | Not adopted (no gain, +2.6 min) |
| R-130 | 2026-11-25 | scan_009: Depth Anything 3 (DA3-LARGE) feasibility on four chunks, same checks as VGGT in R-093 (no training) | 3070 | 7 – 15 s per chunk, peak GPU 5.5 – 5.9 GB | blank wall: rotations fail (113° / 64° median vs gyro); doorway 124 – 134 s: 2.6° median (tracks); depth consistency 0.5 – 5.5 % vs Metric3D 8.2 – 15.1 % | Kept (finding): DA3 depth as priors, DA3 for the doorway frames |
| R-131 | 2026-11-26 | scan_009: R-130's checks with the Apache-2.0 DA3-BASE / DA3-SMALL (no training, D-098) | 3070 | 19:17 → 19:22; 2 – 4 s per chunk, peak GPU 1.3 – 3.1 GB | depth consistency BASE 1.5 – 3.9 % / SMALL 1.9 – 2.9 % vs Metric3D 8.2 – 15.1 % (keyframe chunks); doorway rotation median 13.5° / 12.8° (LARGE 2.6°); blank wall fails | Kept (finding): BASE usable for depth priors, not for doorway poses alone |
| R-132 | 2026-11-26 | scan_009: R-128 with DA3-BASE depth priors (chained chunks, 338 unsupported frames filled) instead of Metric3D (`v9pda`) | 3070 | 19:27 → 20:31; prior 1.5, init 2.5, train 29.1, total 33.7 min (3 restarts, see entry) | 23.76 vs R-128 24.25; outside 134 – 140 s 26.20 vs 26.12; 134 – 140 s 15.98 vs 18.30; off-path views cleaner | Inconclusive (Tayyab to look) |
| R-133 | 2026-11-26 | scan_009: R-132 with DA3's confidence cut-off 1.1 (81 unsure frames without prior) (`v9pdc`) | 3070 | ~21:16 → 22:30; prior 1.6, init 2.5, train 26.7, total 31.4 min | 24.25 (= R-128; R-132 23.78); 60 – 90 s 26.56 (best); 134 – 140 s 17.11; off-path views cleaner than R-128 | Kept (DA3 candidate); Tayyab to look; work paused |
| R-134 | 2026-11-27 | roomAttemptSadness2: first `--auto` run, raw video → web bundle, no hand-set option (`auto1`, D-099) | 3070 | 03:10 → 23:21 in three parts (session end, 9 pm pause); run_v8 83.5, layout 5.0, sem2d 12.7, rest 2.8 min | end to end, exit 0; 1.43 M Gaussians, 5 walls, 19 fixtures, mesh 892 k triangles, bundle 33 MB; outline not closed, ceiling 3.00 m vs R-069 2.82 m | Kept (auto pipeline works on a textured room); Tayyab to look |
| R-135 | 2026-11-27 | scan_009: `--auto` from the raw video, sensor-path stage, R-128's split (`auto1`) | 3070 | 23:21 → 00:33 (+ eval to 00:38); run_v8 56.4 (sensor path 17.6, train 27.2), after 15.4 min; 71.9 min video → web bundle | 23.07 vs R-128 24.46 / R-133 24.47 (61 frames); 60 – 90 s 22.21; 134 – 140 s 18.51 (= R-128); layout wrong (7.28 m, 2 walls), 0 fixtures | Inconclusive: chain runs end to end, cameras worse than the hand-made chain |
| R-136 | 2026-11-28 | newRoomAttemptSadness: `--auto` from the raw video with the v9_e2e held-out split (`auto1`), + tape check | 3070 | 01:21 → 03:08 (eval 03:17); run_v8 86.0, after 20.1, 106.1 min of stages | aligned 25.35 vs v9_e2e 25.51 on the same 49 held-out frames; room 6.575 x 4.380 m closed, tape -1.86 %; 17 fixtures (unchecked) | Kept (auto pipeline matches the hand-set v9 on the tape room) |
| R-137 | 2026-11-28 | Layout fallback for implausible floors / ceilings (`layout.py`), five existing models, no training | 3070 | 01:30 → 01:50 (~20 min) | R-135 7.28 → 5.25 m (first pick 3.56, raised by the D-072 wall-top rule on floater walls), 2 → 9 walls; R-134 / R-069 / v9_e2e choices unchanged; R-069 3.015 m with today's code (stored 2.78 m older code) | Kept |
| R-138 | 2026-11-28 | scan_009 R-135: layout → plan again with the R-137 fallback (`auto1`) | 3070 | 03:17:58 → 03:22:38 (4.7 min) | height 5.25 m (R-135 7.28; D-072 raises the 3.56 m pick on floater walls), 9 walls, 4 fixtures | Kept (bundle), height not trustworthy |
| R-139 | 2026-11-28 | `.spz` vs `.ply` size and render quality on four bundles (`spz_quality.py`, E6) | 3070 | 03:22:38 → 03:24:00 (1.4 min) | 92.3 – 92.8 % smaller; PSNR vs the `.ply` render 35.8 – 36.5 dB (min 30.4), SSIM 0.983 – 0.990 | Kept (NFR4 with quality) |
| R-140 | 2026-11-28 | scan_009: `--auto --track_dirs` (R-079 step in the sensor path), R-128's split (`auto2`) | 3070 | 03:24 → 04:29 (eval 04:35); run_v8 49.2 (sensor 16.6), 65.1 min wall | 21.81 vs R-135 23.03 / R-128 24.33 (56 common); blank wall 17.60 vs 22.21; 69 % placed (R-135 81 %) | Rejected (`--track_dirs` stays off) |
| R-141 | 2026-11-28 | ARCore-only camera path vs our cameras on three rooms (E1 part, CPU) | 3070 | ~02:00, < 1 min | median 0.245 / 0.138 / 1.328; ARCore tracked 100 / 88 / 26 % of keyframes (newRoom / bedroom / scan_009) | Kept (report evidence) |
| R-142 | 2026-11-28 | E1: visual-only SfM vs ARCore-guided on the same keyframes, newRoom + scan_009 (SfM only) | 3070 | 04:35 → 04:55 (newRoom 16.1, scan_009 3.6 min) | same frames placed (100 % / 45.7 %); newRoom cameras 0.23 m apart (median) | Kept (report E1) |
| R-143 | 2026-11-28 | Viewer load / frame times on the fixed viewer, seven scans (E5, desktop) | 3070 | 04:55 → 05:12 | 3 of 7 loaded: best model 2.2 s, scans #7 / #8 from R2 6.1 / 7.6 s; median frame 5.0 ms, worst 15 ms; 4 linked bundles never loaded | Kept (3 scans); 4 not measured |
| R-144 | 2026-11-28 | OD-10 under `--auto`: R-136 from `init` with the photometric PatchMatch (`auto3`), same split | 3070 | 05:26 → 06:13 (eval 06:24); init 7.5 vs 17.5, train 35.8 vs 32.9, 44.1 vs 51.2 min | aligned 25.11 vs R-136 25.33 (same 62 frames) | Inconclusive (OD-10: -7 min, -0.22 dB) |
| R-145 | 2026-11-28 | scan_009: `--auto` with ALIKED matching (`auto4`), R-128's split | 3070 | 06:24 → 07:56 (eval 08:02); run_v8 73.2 (sfm 20.5, sensor 20.7), 91.5 min wall | **25.68 vs R-128 24.46 / R-133 24.47 / R-135 23.07 (61 common)**; blank wall 28.66; 134 - 140 s 22.05 | Kept (best scan_009 model, automatic) |
| R-146 | 2026-11-28 | newRoomAttemptSadness: `--auto` with ALIKED matching (`auto5`), R-136's split, + tape | 3070 | 12:45 → paused 13:02 → resumed 14:53 → 16:45 (eval 16:54); run_v8 109.9 (sfm 52.6 vs 28.4), after 4.2 min (`SEMANTICS=0`) | aligned 25.24 vs R-136 25.33 (same 62 frames); layout wrong (far wall dropped as `outside`), end walls about 6.56 m apart by hand (-2.2 %) | Inconclusive (OD-17: same quality, slower SfM); layout bug found |
| R-147 | 2026-11-28 | Layout: free-standing furniture is no wall (R-146 far wall), nine existing models, no training | 3070 | 17:15 → 17:42 (27.3 min) + R-144 before 4.5 min | R-146 6.553 x 4.374 closed (was 4.374 m "length"), R-144 6.582 x 4.367 closed (was corners 49 - 72 deg); five models identical; scan_009 two fewer walls, still open | Kept |
| R-148 | 2026-11-30 | scan #6: first `--auto` run on this PC, merged branch `feature/final-product`, GPU COLMAP (`auto1`) | this PC (Ubuntu, RTX 4000 Ada) | 2.5 min, stopped in SfM matching (select 0.52) | no model | **Stopped** by Umair |
| R-158 | 2026-11-30 | scan #6: `--auto` end to end on this PC, GPU COLMAP (`auto2`); decides D-105 (numbered R-149 in the brief; R-149 – R-157 are Zaid's on `feat/splat-compress`) | this PC (Ubuntu, RTX 4000 Ada) | 99.4 min (19:27:49 → 21:07:14; SfM 31.1, train 36.5; R-101 148.2) | height 3.042 m closed, but **4 walls / 2.61 × 4.01 m rectangle** (R-101: 7-wall L), floor 10.7 m² (19.78), **8 fixtures** (11), render 22.83 dB / SSIM 0.803 vs 23.55 / 0.849 (R-160) | **Inconclusive**: faster, but room shape and fixtures worse; waits for R-159 (layout cause) and a render score |
| R-159 | 2026-11-30 | scan #6 layout only on R-158's model: is the R-147 free-standing rule what turns the L-shaped room into a rectangle? | this PC (Ubuntu, RTX 4000 Ada), GPU (layout.py needs CUDA) | 20:59:11 → 21:33:05 (layout runs 1.4 – 2.9 min) | R-147 rule drops nothing; cause: an 8.16 m "phantom wall" of 5 small patches (gap 4.14 m, 0.4 % of the strongest wall) cuts the L; fix 4ff52d4 → R-158 model 6 walls / 6 corners closed, R-101 unchanged | **Kept** as diagnosis; fix on `exp/r159-layout-lshape`, Umair decides |
| R-160 | 2026-11-30 | scan #6 render score of R-158's splat vs R-101 / R-059 on the same training views (`eval_offpath.py`) | this PC (Ubuntu, RTX 4000 Ada) | 21:09:31 → 21:10:53 (4 evaluations, 8 – 19 s each) | own cameras, same 64 frames: R-101 23.55 dB / SSIM 0.849, **R-158 22.83 / 0.803**; R-101's protocol is not valid across SfMs (R-158 20.72 / 0.596) | **Kept** as R-158's render score |
| R-061 | 2026-11-19 → 2026-11-20 | cuDSS GPU COLMAP (`bs-colmap2`, D-078): build, then map-stage accuracy test CPU ×2 vs GPU on scans #3 / #6 | this PC (Ubuntu, RTX 4000 Ada) | map (reconstruction): scan #3 CPU 5.7 – 6.0 / GPU 4.2 – 4.9 min; scan #6 CPU 71.2 / GPU 37.2 min; scan #3 export → web ~69 min each (`runs.tsv`; folders `dataset/r061/`, `work_r061*_sfm`) | GPU 1.2–1.4× (scan #3) / 2.0× (scan #6) faster SfM map; accuracy within CPU noise on #6, marginal on #3 | inconclusive, awaits Umair |
| R-101 | 2026-11-23 | scan #6 full pipeline with the GPU (cuDSS) COLMAP, R-059's recipe, tag `r071g6`: time and quality vs R-059 (CPU) | this PC (Ubuntu, RTX 4000 Ada) | 148.2 min (10:18:34 → 12:46:47; SfM 50.4 min, R-059: 86.1; total R-059 183.8) | same SfM / layout / 11 fixtures / render score as R-059 | **Kept** as the GPU check; switch → D-082 (Umair) |
| R-102 | 2026-11-23 | CPU / GPU split step A: map stage in six configurations (GPU, cuDSS threads, BA on CPU, all CPU, BA options) + R-101 score, planned on scan #3 copies | this PC (Ubuntu, RTX 4000 Ada) | 0 min: queued 11:03:54, stopped 11:07 before it ran anything | — | **Not run**: Umair does not want scan #3 used (poor recording); redo on scan #5, #6 or #7 under a new run ID |
| R-105 | 2026-11-23 | Step 3.19 T1: scan #6 map stage, GP GPU + BA CPU (`r105t1`) | this PC (Ubuntu, RTX 4000 Ada) | 27.9 min (12:48:13 → 13:16:06); reconstruction 1,507.8 s (GPU default 2,231.9) | BA 620.6 s on CPU vs 1,073.2 s GPU; maxima inside CPU band | fastest; → D-092 (Umair) |
| R-106 | 2026-11-23 | Step 3.19 T2: scan #6 map stage, BA without fixed-rotation pass (`r105t2`) | this PC (Ubuntu, RTX 4000 Ada) | 33.4 min (13:16:06 → 13:49:29); reconstruction 1,838.7 s | BA 854.9 s (GPU, g6 1,073.2); p95 / points just outside band | inconclusive; → D-092 |
| R-107 | 2026-11-23 | Step 3.19 T3: scan #6 map stage, 2 BA rounds (`r105t3`) | this PC (Ubuntu, RTX 4000 Ada) | 36.8 min (13:49:29 → 14:26:17); reconstruction 2,039.2 s | BA 914.9 s (GPU, g6 1,073.2); maxima inside band | slower than T1; → D-092 |
| R-108 | 2026-11-23 | Step 3.19 T4: scan #6 map stage, cuDSS CPU threads (`r105t4`) | this PC (Ubuntu, RTX 4000 Ada) | 39.6 min (14:26:17 → 15:05:55); reconstruction 2,205.5 s | no gain (BA 1,115.1 s); maxima inside band | no gain; → D-092 |
| R-109 | 2026-11-23 | Step 3.19 T5: scan #6 GP on the GPU with ~8 GB VRAM free (`r109v8`) | this PC (Ubuntu, RTX 4000 Ada) | 3.4 min (15:56:00 → 15:59:23) | `CUDSS_STATUS_ALLOC_FAILED`, hard failure, no CPU fallback | answered |
| R-110 | 2026-11-23 | Step 3.19 T6: scan #7 map stage on the GPU, VRAM model (`r110g7`) | this PC (Ubuntu, RTX 4000 Ada) | 49.5 min (15:06:28 → 15:56:00); reconstruction 46.9 vs 85.0 min CPU | peak VRAM 14,826 MiB, RSS 27.46 GB | measured |
| R-111 | 2026-11-23 | Step 3.19 T7a: scan #6 GP with ≤ 400 k tracks (`r111k4`) | this PC (Ubuntu, RTX 4000 Ada) | 34.9 min (15:59:23 → 16:34:18); reconstruction 1,930.1 s | peak VRAM 8,808 MiB (full tracks 13,558); maxima inside CPU band | measured |
| R-112 | 2026-11-23 | Step 3.19 T7b: scan #6 GP with ≤ 200 k tracks (`r112k2`) | this PC (Ubuntu, RTX 4000 Ada) | 21.9 min (16:34:18 → 16:56:15); reconstruction 1,149.8 s | peak VRAM 5,730 MiB; BA 309.8 s; max 0.180 cm vs CPU band 0.143 | outside band (< 2 mm); Umair decides |
| R-113 | 2026-11-23 | Step 3.19 T8: scan #6 all CPU, Ceres full report (`r113c`) | this PC (Ubuntu, RTX 4000 Ada) | 70.0 min (16:56:15 → 18:06:15); reconstruction 4,030.9 s | GP 2,236.8 s on one thread; no full Ceres report (GLOG_v ignored) | kept as 3rd CPU reference |
| R-114 | 2026-11-23 | T1 repeat: scan #6 map stage, GP GPU + BA CPU (`r114t1`) | this PC (Ubuntu, RTX 4000 Ada) | 39.6 min (18:07:05 → 18:46:43); reconstruction 2,208.0 s (R-105 1,507.8) | BA 1,251.5 s on CPU (R-105 620.6): R-105 stopped BA after 2 rounds | R-105 speed not reproduced; D-092 under review |
| R-115 | 2026-11-23 | T1 downstream: train + layout + semantics on R-105's map (`r105t1`) | this PC (Ubuntu, RTX 4000 Ada) | 97.1 min (18:46:43 → 20:23:49) | render / layout equal to R-059; 12 fixtures (fan rejected at 1.93 m, +1 switch, +1 socket) | layout kept; fixtures differ (noise) |
| R-116 | 2026-11-23 | GPU out-of-memory fallback test: R-109's setup with the fixed `sfm_colmap.py` (`r116fb`) | this PC (Ubuntu, RTX 4000 Ada) | 75.8 min (20:24:22 → 21:40:12) | unit test 3 / 3; GPU failed after 191.7 s, CPU rerun gave a full model inside the CPU band | **fix works** (D-093) |
| R-149 | 2026-11-30 | v3 GPU compression (`src/splat_compress/v3_gpu`) on one real splat (scan #3 `gs_r061c1`): v1-equivalence, CPU vs GPU time, PSNR / SSIM sweep, `.spz` sizes | lab PC (Ubuntu, RTX 4000 Ada, Umair's `gpu-lab-precision-3680`, over Tailscale) | seconds per stage in the entry; session about 1 h incl. setup | v3 defaults = v1 byte for byte; `vq_sh` 0.33 s GPU vs 2.65 s CPU; SH 1 PLY 48.0 MB, 32.89 dB / SSIM 0.9738 vs original; `.spz` 9.1 MB (SH 1) / 10.1 MB (SH 3); `.spz` quality and `.ksplat` not measured | Kept (first GPU run, one scan only) |
| R-150 | 2026-11-30 | Render-based significance pruning vs opacity x volume pruning (v3 `significance` stage), SH 3 kept, scan #3 | lab PC (Ubuntu, RTX 4000 Ada) | stage 0.6 s for 60 views (GPU) | at equal splat counts: 30% dropped 36.4 dB vs 31.4 dB, 50% dropped 30.4 vs 24.4, 70% dropped 26.4 vs 13.8 (PSNR vs original, 20 views, one scan) | Kept (new stage works; one scan) |
| R-151 | 2026-11-30 | Delivered size and quality: significance pruning + SH 3 / SH 1 -> `.spz` (existing Spark encoder), decoded and compared with the original (`spz_quality.py`), scan #3 | lab PC (Ubuntu, RTX 4000 Ada) | stage times in R-150; total wall time not recorded | SH 3: 10.6 MB / 36.95 dB unpruned, 8.5 MB / 35.89 dB at 20% dropped, 7.4 MB / 34.42 dB at 30%; SH 1 unpruned 9.5 MB / 33.94 dB (87 held-out frames, one scan) | Kept |
| R-152 | 2026-11-30 | `.sog` (PlayCanvas `splat-transform` 3.12.0, GPU palette step) against `.spz` and the PLY: size, picture and depth difference (mm), scan #3, 3 pruning levels | lab PC (Ubuntu, RTX 4000 Ada) | `.sog` conversion 1.5 - 2.0 s (default), 5.5 - 6.7 s (`--sh-color-error 2`) | unpruned: `.sog` 6.9 MB / 37.72 dB / depth median 0.67 mm vs `.spz` 10.6 MB / 35.93 dB / 0.51 mm; pruning 20 %: `.sog` 5.5 MB, depth p95 8.5 mm (20 views, one scan; browser load time not measured) | Kept |
| R-153 | 2026-11-30 | Big-scan stress test of the v3 stages: scan_008 (621 MB, 2.5 M splats), pruning x `.spz` / `.sog`; found that 60-view significance scoring is unsafe on a big scan | lab PC (Ubuntu, RTX 4000 Ada) | run 72 s, peak GPU memory 2.9 GB, significance 6.2 s for 1,098 views | 60 views: unpruned PLY already 82 dB / worst view 25 dB; all 1,098 views: exact (120 dB); `.sog` 30.2 MB / 36.5 dB vs `.spz` 47.4 MB / 34.8 dB | Kept (60-view setting rejected) |
| R-154 | 2026-11-30 | Matrix on four big scans (003 / 006 / 007 / 008): pruning 0 - 30 % x PLY / `.spz` / `.sog` and its dials; per-group web bundles | lab PC (Ubuntu, RTX 4000 Ada) | 17 bundles 20 - 24 s each; matrix 3 - 7 min per scan | `.sog` per group 35 - 41 % smaller than the viewer's `.spz` and 0.6 - 2.2 dB sharper on all four; pruning beyond 10 % costs 1.8 - 4.6 dB per 20 %; `-H` rows invalid (flag order) | Kept |
| R-155 | 2026-11-30 | Browser load time of the web viewer: original PLY vs `.spz` vs `.sog` bundles, cold cache, unthrottled / 50 / 10 Mbit/s, headless Chrome on Zaid's PC (Intel iGPU); found that SOG v3 renders wrongly in Spark 2.3.1 | Zaid's PC (Windows, no NVIDIA GPU) | 3 repetitions per cell | all formats 1.7 - 3.1 s on a fast link; scan_003 original PLY 25 s at 50 / 112 s at 10 Mbit/s vs `.spz` 3.8 / 11.0 s vs `.sog` 3.6 / 8.4 s; scan_008 `.spz` 9.5 / 40.2 s vs `.sog` 7.8 / 28.0 s; `.sog` v3 displays wrongly (23.9 dB vs the PLY picture) | Kept (`.sog` rows replaced by R-157) |
| R-156 | 2026-11-30 | `.sog` dials after the `-H` fix: palette error 3 / 4, SH bands 2 / 1 / 0, four scans | lab PC (Ubuntu, RTX 4000 Ada) | 1 - 2 min per scan | cutting SH bands costs 2.4 - 6.9 dB for 1 - 7 % size; `--sh-color-error 3` gives +2.9 to +6.0 dB for +8 - 17 % size | Kept |
| R-157 | 2026-11-30 | SOG v2 for Spark 2.3.1: bundles, matrix (4 scans) and browser re-run (003 / 007 / 008, 3 link speeds, pictures) | lab PC + Zaid's PC | bundles 20 - 25 s, matrix 9 min, browser about 35 min | `.sog` v2 per group 34 - 39 % smaller than the viewer's `.spz` bundles (7.1 / 25.3 / 22.3 / 31.1 vs 10.7 / 38.7 / 36.7 / 47.4 MB), 0.5 - 2.2 dB sharper, picture-equal in the viewer; load time equal on a fast link, 4 - 14 % shorter at 50 and 20 - 31 % at 10 Mbit/s; v2 +3 % bytes over v3 | Kept |
| R-161 | 2026-12-01 | The `webc` stage of `run_full.sh` end to end (`.spz` bundle -> `.sog` v2 in place), guard paths, scan_003 and scan_008, viewer check of scan_003 | lab PC (Ubuntu, RTX 4000 Ada) + Zaid's PC (viewer) | 16 s (003), 24 s (008) | bundle 17 % (003) / 27 % (008) smaller than `.spz` (8.74 vs 10.59, 34.40 vs 46.88 MB), 44.06 / 41.06 dB against the original splat, picture-equal in the viewer (42.2 / 40.0 dB vs 38.4 / 36.5 dB for `.spz` against the PLY screenshot); skipped / failed stage keeps the `.spz` bundle | Kept |
| R-162 | 2026-12-01 | Where the worst-view depth difference of 35 - 70 mm on scans 006 / 007 comes from (`.spz` and `.sog` v2 vs the original; by depth, worst views, pictures; `evaluate.depth_max_m` cap) | lab PC (Ubuntu, RTX 4000 Ada) | about 4 min | error grows with the original depth (p95 0.4 - 5.1 mm under 4 m, 9 - 28 mm at 4 - 6 m, 59 - 165 mm beyond 6 m); the worst views look out through the open roof / a window; with a 4 m cap the worst view is 4.7 - 11 mm for both encoders | Kept |
| R-163 | 2026-12-01 | Compression matrix (PLY / `.spz` / `.sog` v2 dials, 0 / 10 / 20 % pruning) on scans 001, 002 and newRoomAttemptSadness, and the preset-A bundles of 001 / 002 | lab PC (Ubuntu, RTX 4000 Ada) | 3 min | preset A (`.sog` v2, error 3) 29.8 / 31.0 / 22.8 % smaller than `.spz`, +7.0 / +6.2 / +8.3 dB, 94 % smaller than the PLY; per-group bundles 33.6 % (001) / 29.6 % (002) smaller than Umair's `.spz` bundles | Kept |
| R-164 | 2026-12-01 | `.ksplat` (proposal format, GaussianSplats3D converter) level 0 / 1 / 2 with SH 3 / 1 / 0 against `.spz` and `.sog` v2 preset A, four big scans, same scoring | lab PC (Ubuntu, RTX 4000 Ada) | 8 min | smallest `.ksplat` with SH 3 is 2.2 - 2.4 x the `.spz` and 3.0 - 3.4 x the `.sog` size, +1.2 - 2.5 dB over `.spz`, 2.1 - 6.7 dB below `.sog`; best position precision (median depth change 0.06 - 0.25 mm) | Kept |
| R-165 | 2026-12-01 | Full pipeline with the `webc` stage on scan 002 (R-030's room and recipe) from the raw recording; `--from webc` / `--from web` restarts; viewer check | lab PC (Ubuntu, RTX 4000 Ada) + Zaid's PC (viewer) | 42.2 min (R-030: 50.2); webc 14 s | no errors; train 19.6 min (R-030 27.8); bundle `.spz` 12.25 -> `.sog` 8.94 MB (27 % smaller), 43.42 dB; restarts ok; layout (4 walls 0.3 - 1.3 m, height 1.15 m) and floaters of this recording are wrong as in R-030 / R-163 | Kept |
| R-180 | 2026-11-30 | Layout: R-147's rule made two-sided (20 - 80 %), nine models before and after | 3070 | 08:02 → 08:55 (52.5 min) | R-146 6.553 x 4.374, R-144 6.582 x 4.367; five models identical (measured); R-145's 13 % wall kept; `room_closed` True even on the wrong plans | Kept (replaces R-147's rule; one room) |
| R-181 | 2026-11-30 | scan_009: `--auto --weak_aliked` (`auto6`), the ALIKED retry of D-121 | 3070 | 11:27 → 12:38 (71.0 min), died in the sensor path | no model; the retry up to the sensor path works | Stopped, inconclusive |
| R-182 | 2026-12-01 | Zaid's compression v3 on the RTX 3070: `.sog` bundles of R-136, R-145, R-134 | 3070 | 17:43 → 17:45 (2.0 min; `.spz` reference to 17:46) | 9.9 / 5.4 / 18.3 MB vs `.spz` 12.1 / 7.5 / 25.6; 43.7 / 43.1 / 42.9 dB vs 35.5 / 34.7 / 36.3 | Kept (opt-in; OD-1 open) |
| R-183 | 2026-12-01 | Layout: our rule (R-180) + Umair's phantom-wall fix (R-159) together, nine models | 3070 | 17:59 → 18:35 (35.6 min) | Umair's fix as pushed opens R-146's closed room; 5 of 9 identical | Rejected as it is |
| R-184 | 2026-12-01 | Layout: the phantom-wall test applied later, nine models | 3070 | 18:35 → 19:07 (32.0 min) | 8 of 9 identical, scan_009 loses a false piece; scan #6 not tested | Kept (D-126) |
| R-185 | 2026-12-01 | Zaid's `webc` stage on Windows (R-136's model, sandbox copy) | 3070 | 19:07 → 19:09 (stage 37 s) | two Windows bugs fixed; 9.92 MB, 43.71 dB | Kept |
| R-186 | 2026-12-01 | scan_009 SfM only: SIFT on contrast-enhanced copies (CLAHE) and / or a lower peak threshold (low texture, dim light) | 3070 | 20:27:49 → 21:26:15 (58.4 min; SfM 8.1 / 8.5 / 21.2 / 18.1 min) | `level_clahe` + peak 0.002: 89.6 % placed, **72.7 % gyro-confirmed** (SIFT 37.7, ALIKED 52.8); CLAHE alone 24.4; **but the model is globally wrong, parts upside down (R-191)** | Inconclusive (verdict "kept" withdrawn; `--weak_sift` stays off) |
| R-187 | 2026-12-01 | newRoomAttemptSadness under simulated light (dim, exposure jumps, colour cast, overexposed), SfM only | 3070 | 2026-12-01 21:26:24 → 21:40 (paused), ended 23:45 | nothing measured (control stopped in mapping) | Stopped |
| R-188 | 2026-12-01 | newRoomAttemptSadness: first full run of the merged code from the raw video, with `--weak_sift --recorded_exposure` and the fault-tolerant stages (`auto7`) | 3070 | 23:45 → 00:10 (stopped), resumed 2026-12-02 00:50:40 → 02:43:12 (112.5 min) | raw 24.55 / aligned 25.44 dB (R-136 24.61 / 25.34, same 62 frames), SSIM 0.817 / 0.835, tape -1.85 % (-1.86); all stages ran, 0 warnings | Kept: the merged code and the fault-tolerant stages do not make the room worse |
| R-189 | 2026-12-01 | scan_009: `--auto --weak_sift` from the raw video (`auto8`) | 3070 | not run | cancelled 2026-12-01 23:45: it picks its solution with the 1 s gyro check (R-191) | Cancelled |
| R-190 | 2026-12-01 | scan_009: R-145's cameras and start cloud, training with the recorded exposure (`auto9`) | 3070 | not run; aborted 2026-12-06 (Tayyab: "abort all runs for now") | none | Not started |
| R-191 | 2026-12-01 | scan_009: gravity in the rotation averaging and gyro-gated pairs on the matches of R-186 (CPU, SfM only) | 3070 | about 21:47 → 21:55:27 and about 21:58 → 22:05:24 | matches agree with the gyro (96 - 99 %), COLMAP's rotations do not; with gravity 1.2 - 1.5 deg tilt but three pieces (414 / 236 / 99); known rotations: 367 / 217 / 79, not checked | Inconclusive, stopped by Tayyab |
| R-192 | 2026-12-01 | scan_009 cameras: rotations corrected at revisited places (loops + gyro + gravity), then positions (CPU) | 3070 | about 23:47 → 2026-12-02 00:08 | look-alike places at 110 / 150 s found; clean SfM pieces at 1.0 px (ALIKED pairs), but many pieces | Inconclusive, stopped by Tayyab |
| R-193 | 2026-12-02 | scan_009: one camera model by visual-inertial BA (CPU, agent) | 3070 | 00:51 → about 02:28 (97 min) | 705 well-seen frames; ALIKED pairs over 15 s (all 1034): 1.56 px, 91 % under 4 px (R-145 6.57 px, 36.5 %); gyro 15 s 0.82 deg; R-145 is about 2x too large | Kept (trained as R-199) |
| R-194 | 2026-12-02 | Metric scale: sources, repeatability over existing SfM models (CPU, agent) | 3070 | about 00:51 → 01:23 (32 min) | scale repeats to 0.09 % (std, 8 sound runs) and is right; the -1.9 % is the layout (walls 1 - 10 cm inside); R-142's 0.23 m is 0.6 cm | Kept (no scale correction) |
| R-195 | 2026-12-02 | Wall positions from SfM points (`wall_refine.py`, CPU, agent) | 3070 | about 01:25 → 01:58 (33 min) | newRoom, 8 layouts: length spread 0.56 → 0.20 %, width 0.57 → 0.16 %; against the tape -1.49 → -0.06 % on average (-0.40 ... +0.25); nothing moved on scan_3028 / scan_009 | Kept (off by default, one taped room) |
| R-196 | 2026-12-02 | newRoomAttemptSadness: R-188's cameras trained without camera refinement | 3070 | 03:42:19 → 04:13:34 (31.3 min; eval + layout to 04:26) | raw 25.36 vs R-188 24.55 dB on the same 62 frames (54 of 62 better), aligned 25.55 vs 25.44, SSIM raw 0.834 vs 0.817; layout 6.577 x 4.377 m | Kept: camera refinement in training costs 0.8 dB raw on a room with good SfM cameras |
| R-197 | 2026-12-02 | newRoomAttemptSadness: R-188's cameras, blur velocities read at ARCore's clock (+64 ms) | 3070 | 04:26:28 → 04:58:35 (32.1 min; eval + layout to 05:10:52) | clock offset 64 ms; raw 24.53 vs 24.55, aligned 25.41 vs 25.44 (24 of 62 frames better) | Rejected: no measurable effect |
| R-198 | 2026-12-02 | Plain walls bulge: are the depth priors the cause, and can planes from SfM correct them before training? (CPU, agent) | 3070 | 02:00 → 05:15 (cut off by the usage limit), resumed 20:30 → 20:33 | priors 5 - 17 cm off on plain walls, same sign as the trained bulge; corrected: held-out SfM points 1.7 - 11.8 → 0.6 - 1.5 cm on changed pixels, harm > 3 cm on 0.2 - 0.4 %; training not yet run | Kept (CPU part); training queued |
| R-199 | 2026-12-02 | scan_009: the automatic recipe on R-193's cameras (`auto10`) | 3070 | 02:53:02 → 03:36:54 (43.9 min; run_v8 export-ply 30.8, sem2d 10.6) | 56 frames shared with R-145 / R-128: raw 22.91 vs 21.02 / 20.77 dB, aligned 25.68 vs 25.44 / 23.98; test-camera correction 0.53 vs 0.93 deg; SSIM 0.880 / 0.916 (57 frames); room height 2.73 m (R-145 4.27) | Kept: best scan_009 model (cameras by hand, not a pipeline stage yet) |
| R-200 | 2026-12-02 | R-193 as an unattended pipeline stage (`vi_path.py`), tested on other recordings (CPU, agent) | 3070 | 02:35 → 05:15 (usage limit), 20:30 → about 21:40 | unattended, same settings: scan_009 796 placed, 794 confirmed (checked by the coordinator), 2.6 cm from R-193; newRoom within 1.0 cm of SfM, scale 0.9 % off; with 85 s of matches removed 1.3 % | Kept (`run_v8.py --vi_path`, off by default) |
| R-220 | 2026-12-02 | Bedroom: R-134's cameras trained with and without camera refinement, held-out split (OD-23) | 3070 | 20:30:12 → 23:51:10 (nopose 71 min, pose 100 min: GPU shared with a game; eval 30 min) | 68 held-out frames: raw 23.23 without / 21.80 with `--pose_opt` (56 of 68 better), aligned 23.36 / 23.39, SSIM raw 0.922 / 0.882 | Kept: the bedroom confirms R-196 (OD-23) |
| R-221 | 2026-12-02 | newRoom: R-196 with R-198's plane-corrected priors (`planes_nopose`) | 3070 | 2026-12-02 23:51:38 → 2026-12-03 00:34:00 (42.4 min; eval + layout to 00:55) | raw 25.41 vs R-196 25.36 (36 of 62 better), aligned 25.60 vs 25.55, SSIM 0.834 / 0.836 (equal); layout 6.582 x 4.388 m; wall flatness: measured in R-225 | Inconclusive until the flatness is measured: no cost in PSNR |
| R-222 | 2026-12-02 | scan_009 from the raw video through the pipeline only: `--auto --weak_sift --vi_path` (`auto11`) | 3070 | first try 02:59:23 → 03:47:24 (48.0 min, failed in training: stale images); R-222b 05:07:17 → 06:00:30 (53.2 min, from export) | 63 held-out frames raw 23.76 / aligned 25.76, SSIM raw 0.889; on the 57 frames shared with R-199 (hand-made cameras): raw 23.49 vs 22.99 (40 of 57 better), aligned 25.51 vs 25.72; camera_check 1000 of 1004; height 2.88 m (R-199 2.73); scale unsure (+4.9 % ± 7.3 %) | Kept: the pipeline alone matches the hand-made R-199 (raw +0.50, aligned -0.21 dB); its scale may be about 5 % large |
| R-223 | 2026-12-02 | `vi_path.py` on the bedroom, scan_009 from plain SIFT, newRoom with other blind stretches (CPU, agent) | 3070 | 22:13 → 23:08 (55 min, CPU) | bedroom passed (0.6 cm from SfM, scale 0.06 % off); newRoom second blind set passed (scale 0.76 %); scan_009 from plain SIFT FAILED SILENTLY (pieces 20 % apart in scale, "ok") | Kept; gate added to vi_path.py (accelerometer factor > 5 % off = failure) |
| R-224 | 2026-12-02 | Layout: short wall remnants at corners, `layout_clean.py`, effect on `wall_refine.py` (CPU, agent) | 3070 | about 22:10 → 22:20 (CPU) | 8 of 60 layouts change; R-188: refined length -0.79 % → -0.22 % after cleaning (4 of 4 walls move instead of 2 of 5); none worse | Kept (`layout_clean.py`, not called by layout.py yet) |
| R-225 | 2026-12-03 | Why the automatic models look messier than the old hand-tuned ones (floaters, clouds, strings): measure, causes, fix (agent) | 3070 | 2026-12-03 about 00:20 → 02:23 | confirmed against v9_e2e: needles / clouds / strings from PGSR-lite (`--pgsr`, always on in --auto), floaters also from camera refinement; fix tested (R-231): without PGSR the mess returns to v9_e2e level, -0.18 dB raw | Kept: `--no_pgsr` switch (off by default); the default is Tayyab's decision (OD-24) |
| R-226 | 2026-12-03 | scan #7 (construction site, no roof): the newest pipeline from the raw video (`--auto --weak_sift --vi_path`, WALL_REFINE=1, tag `q3`) | 3070 | first try 03:47 failed (broken link); R-226b 06:00:30 → 13:34:56 (454.4 min: SfM 326.6 of it, two CPU-bound solutions) | route normal SfM (100 % placed) but camera_check confirms only 35 of 1023 (both solutions); scale_check_metric ok (-1.45 % ± 2.8 %, no correction); room closed 4.37 x 4.43 x 4.19 x 4.16 m walls (refined), floor 18.37 m², height 3.19 m | Kept as the production model; camera directions unconfirmed (phone or check?), retry-route bug found |
| R-227 | 2026-12-03 | scan #8: the newest pipeline from the raw video (`--auto --weak_sift --vi_path`, WALL_REFINE=1, tag `q3`) | 3070 | first try failed (broken link); R-227b 2026-12-03 19:20 → 2026-12-04 10:59 (exit 0; ~188 min suspended + 39 min stalls); sensor route, scale -71.8 % (WRONG), height 7.82 m | rejected | |
| R-228 | 2026-12-03 | scan #6 (L-shaped room): the newest pipeline from the raw video (`--auto --weak_sift --vi_path`, WALL_REFINE=1, tag `q3`) | 3070 | first try 03:49 failed (broken link); R-228b 2026-12-04 19:28:09 → 22:56 stopped in training at step 9,380 / 15,000 (Tayyab: "stop it, finish later"; VRAM full at 2.1 M Gaussians); select 2.4, SfM 25.8 (cap2048, D-131), prior 2.6, init 19.4 min | camera_check 1011 / 1013 (tilt median 1.5°); no model (step-7,500 checkpoint kept in `dataset/ckpt_r228_7500/`) | Stopped |
| R-229 | 2026-12-03 | scan #5 (never processed): the newest pipeline from the raw video (`--auto --weak_sift --vi_path`, WALL_REFINE=1, tag `q3`) | 3070 | first try 03:49 failed (broken link); R-229b 2026-12-04 22:56:31 → 2026-12-05 00:36 stopped in the mesh-label stage (Tayyab needed the PC); run_v8 85.9 min (select 3.3, SfM 22.0, prior 1.6, init 17.7, train 38.5, ply 1.6) | camera_check 996 / 999 (tilt median 1.5°); splat.ply and mesh.ply written; layout failed ("no walls"); no web bundle; scale not checked | Stopped |
| R-230 | 2026-12-03 | lecture hall scan_3028a4de8fa0: the newest pipeline from the raw video (`--auto --weak_sift --vi_path`, WALL_REFINE=1, tag `q3`) | 3070 | 03:49:06 → 05:07:17 (78.2 min; model 59.8 min, train 31.6) | route normal SfM (96 % placed); camera_check 1045 of 1092 confirmed; scale "doubtful" (11 % of cameras agree with ARCore; scale_check_metric unsure, -16 % ± 17 %); layout not closed (6 walls, 3 corners), height 2.63 m; web bundle `scan_3028a4de8fa0_q3` | Kept as the production model; sizes not verified |
| R-231 | 2026-12-03 | newRoom: R-196 without `--pgsr` (R-225 ablation `nopgsr`) | 3070 | about 00:57 → 01:28 (31.4 min) | raw 25.17 / aligned 25.41 (R-196 25.36 / 25.55), SSIM equal; needles gone, cloud / strings at v9_e2e level, opaque floaters -13 % | Kept as evidence |
| R-232 | 2026-12-03 | newRoom: R-221 without `--pgsr` (`planes_nopgsr`) | 3070 | about 01:48 → 02:15 (27.2 min) | raw 25.01 / aligned 25.28 (R-221 25.41 / 25.60); flattest walls (+3.1 / +7.0 cm far from texture) | Inconclusive (-0.40 dB) |
| R-233 | 2026-12-03 | Bedroom: R-220's no-refinement arm without `--pgsr` (second room for the fix) | 3070 | 02:26:25 → 02:59:22 (32.9 min, training + eval) | 68 held-out frames: raw 23.28 / aligned 23.39 (R-220 nopose with PGSR 23.23 / 23.36) | Kept: no PSNR cost on the bedroom either (+0.05 dB raw); floaters not measured |
| R-234 | 2026-12-03 | Mesh flatness without PGSR: mesh.py on R-196 (unbiased depth) vs R-231 (expected and unbiased depth) | 3070 | first try 02:59:22 failed (script missing); second try 03:47:26 → 03:49:04 (3 meshes, 1.6 min) + flatness score on the CPU 04:20 | flatness against R-196's layout, median distance: floor 1.41 (PGSR unbiased) / 1.49 (no PGSR, expected depth) cm; ceiling 4.08 / 3.62; walls 2.45 / 2.47, 1.77 / 1.67, 0.33 / 0.35, 2.91 / 2.10, 0.90 / 0.70 cm | Kept: the mesh without PGSR is as flat (one room) |
| R-235 | 2026-12-03/04 | SfM speed benchmark on scan #8: fewer tracks, fewer features, ARCore poses, the Windows GPU build, against R-227b's full CPU solution | 3070 | 2026-12-04 10:59 → 17:59 (R-235 + R-235c; 3 h 21 min paused); winner cap2048: SfM stage 17.3 min vs 167.1, cameras within 4.1 mm / 0.13° (p90) | kept | |
| R-236 | 2026-12-04 | scan #14 (realme, new upload 01:02, 367 s, 10 m walked, tracking never lost): the newest pipeline from the raw video (`--auto --weak_sift --vi_path`, WALL_REFINE=1, tag `q3`), Tayyab: top priority | 3070 | 2026-12-04 01:04 → 04:11, ~99 min work (+88 min paused); normal SfM, scale doubtful, layout open | kept (test) | |
| R-237 | 2026-12-04 | scan #14: SfM without the image-retrieval pairs (likely false matches between identical seat rows, R-236 investigation); map test first, full pipeline with `--retrieval 0` (tag `q3r0`) only if the map passes the bend check | 3070 | 2026-12-04 13:10 → 13:18 (map 7.6 min, rule failed, exit 3): ARCore-only pairs worse against the gyro; premise wrong (realme ARCore drifts) | rejected | |
| R-238 | 2026-12-04 | scan #14 without ARCore in matching (`--sfm_args=--pairs visual --retrieval 20`, tag `q3v`), else as R-236; then camera_check, scale_check_metric, gyro test | 3070 | 2026-12-04 17:59 → 19:28 (88.4 min): SfM 17.4 min, layout closed 29.9 m², but scale ~1/3 too small (scale_check +32 %, doors +41 %) | inconclusive | |
| R-239 | 2026-12-04 | newRoom: more training frames with `--stream_images` (window 3, budget 3000) against today's default (window from the 1100-frame budget), same held-out time stretches | 3070 | never started: queue stopped 2026-12-05 00:36, aborted 2026-12-06 (Tayyab: "abort all runs for now") | nothing measured | Not run |
| R-240 | 2026-12-07 | scan #5 with full SIFT features (no 2048 cap), else as R-229b: same-room comparison for the feature cap (Tayyab) | 3070 | 2026-12-07 13:00:22 → 13:25:34 (25.2 min), stopped in the SfM mapper because the agent session that had started it ended; select 3.9 min, feature extraction + matching 20.9 min (R-229b: 3.1 min), database 2.71 GB (R-229b: 0.63 GB) | no model, no splat; comparison not done | Stopped (rerun needed, started detached) |
| R-166 | 2026-12-01 | Viewer level of detail (Spark `lod`): frame time, load time, image difference, measuring, adaptive `?lod=auto`; offline pruning for comparison (lab GPU) | Zaid's PC (Intel iGPU, headless Chrome) + lab PC (pruned bundles) | 21:17 → 22:56 | on the 2.5 M-splat scan drag median 33.3 → 16.7 ms and p95 66.8 → 33.5 ms with `auto` (dynamic walk), load 2.3 → 9.4 s; dynamic walk halves the frame time of the standard walk at the same picture; offline pruning to 1.0 M splats 22 dB against 37 dB for LoD; measuring under LoD up to 9 cm off, 2 of 12 pairs missed; no phone | Kept (opt-in, default off) |
| R-201 | 2026-12-02 | Viewer `?lod=auto`: stutter at the start of a drag; decision window also closes after 600 ms of moving frames (`?lodWindowMs=`) | Zaid's PC (Intel iGPU, headless Chrome) | 20:56 → 21:12 | stress window (2560 x 1440 @ 1.5), 2.5 M scan: frames in a 6 s drag 107 / 111 → 149 / 159, median 33 → 17 ms, frames over 50 ms 39 / 36 → 27 / 27; 1.8 M scan 67 / 82 → 133 / 137 frames; normal window unchanged; 26 - 29 frames over 50 ms remain, worst single frame not better; no phone | Kept (default 600 ms, `lodWindowMs=0` = old) |
| R-202 | 2026-12-02 | Viewer: pre-built level-of-detail files (`.rad`, Spark `build-lod`) against the in-browser tree build (b008, 2.5 M splats) | lab PC (build, Rust in `~/zaid_compress`) + Zaid's PC (Intel iGPU, headless Chrome) | 21:10 → 21:47 | `.rad` is 2.2 x (clustered, 69.4 MB) to 4.0 x (quick, 126.6 MB) the `.sog` bundle (31.9 MB); load locally 9.33 s (browser tree) → 2.73 / 4.13 s; at 50 Mbit/s 16.1 s → 13.7 / 22.9 s; at 10 Mbit/s 37.9 s → 58.8 / 104.7 s; clustering -2.4 dB; drag the same (quick); no pipeline stage | Inconclusive as a default: a fast-link option, not for the online site |

## Runs

> **Renamed 2026-11-12 (D-066):** `scan_056fe94d3399` is now `dataset/scan_001_056fe94d3399`, `scan_646070948603` is
> `dataset/scan_002_646070948603`. The entries below keep the names they had when they were run.

### R-001 · 2026-10-06 · roomAttemptSadness, own gsplat trainer v1–v3
- **Pipeline:** `prepare.py → ba.py → mvs.py → align_fuse.py --depth_dir depth_mvs → train.py` (7k steps).
- **Command (v3):** `nerfstudio-env\Scripts\python.exe -W ignore -u src/arcore3dgs/train.py --work dataset/roomAttemptSadness/work --out dataset/roomAttemptSadness/work/gs_v3 --steps 7000`
- **Errors / problems:** training ran 10× slower when the viewer was open (8 GB VRAM exceeded) → close the viewer first;
  gsplat recompiled ~15 min on most launches → prebuilt module + shim; nearest-neighbour init hung (`cdist` on 300k
  points overflowed VRAM) → scipy `cKDTree`; output appeared only at the end → `python -u`; two power outages killed
  long jobs → checkpoints every 1000 steps and cached stage outputs (P&S §5.2, §6).
- **Result:** free-space floaters 10.7 → 7.4%; colour-fit PSNR 21.74 → 21.37 dB; SSIM 0.769.

### R-002 / R-003 · 2026-10-09 · roomAttemptSadness2 baseline fixes and capacity tests
- **Problem found:** `diagnose.py` showed the trainer underfits its own training views (21–22 dB), caused by the fused
  TSDF depth target (P&S §4.4).
- **Errors:** MCMC densification unstable (photo error 0.16–0.23) and VRAM overflow at 3.5M splats → off (D-041).
  Learned pose corrections were not exported, so evaluation used slightly wrong poses → `frames_refined.json`.
- **Result:** `gs_fixed2` train-view 23.60 dB; 20 frames fit at 31.15 dB, 100 frames at 26.81 dB (15 steps/frame) /
  28.15 dB (30 steps/frame): capacity-limited on one 3.2M-splat budget.

### R-004 · 2026-10-10 · New recipe in our trainer vs splatfacto (roomAttemptSadness2)
- **Result:** train / held-out colour-fit PSNR: `gs_v4` 26.06 / 24.70 dB; splatfacto on the same BA poses and
  `make_init.py` points 28.08 / **27.81 dB**, sharpness 0.49, thickness/width 0.11, 21% opacity < 0.1.
- **Verdict:** splatfacto becomes the trainer (D-010). Analysis: [archive/Training_Analysis.md](archive/Training_Analysis.md).

### R-005 · 2026-10-10 · `gs_pocket8k` (PocketGS-style prior, 8k steps)
- 342 of 759 frames by the 8 cm / 6° gate; 70% of pixels in the dense prior; 12.7 min training (3k half-res: 2.3 min).
- Coherent off-path, softer than splatfacto at recorded viewpoints. Default then, superseded by D-014.

### R-006 · 2026-10-10 · ARKitScenes trainer experiments on Kaggle (Zaid, `origin/exp/trainer-arkitscenes`)
- **Machine:** Kaggle, Tesla T4 15.6 GB, PyTorch 2.11 / CUDA 12.8. Scene ARKitScenes 47333462 (1805 frames, 640×480).
- **Errors during the run:**
  1. gsplat 1.4.0 compiled its CUDA extension on first use (~25 min) → waited; worked.
  2. Open3D 0.20 (only version Kaggle installs) TSDF returns an empty mesh → ran `align_fuse.py` in a separate
     Python 3.12 env with Open3D 0.19.
  3. Metric3D `torch.hub` asked interactively to trust the repo → crash in a non-interactive run → `trust_repo=True`; also needs `mmengine`.
  4. `mvs.py` crashed: five keyframes had no neighbours, so no depth file, but others listed them as sources → a missing
     file now counts as "no depth" (commit 972ea01).
  5. The stage runner skipped `mvs` after the crash because the output folder already existed → deleted half-finished
     folders by hand; a proper completion marker is still to do.
- **Result:** depth target alone: no measurable difference; 15k steps worse than 7k; weaker fading depth + flatness
  losses +0.8 dB held-out colour-fit PSNR at 7k steps. The old trainer did not underfit on this scene.

### R-007 · 2026-10-10 · newRoomAttemptSadness first models
- Capture checks passed (240 s, 0% tracking loss, sync r = 0.92). Processing ~1 h 50 min.
- **Problems:** ARCore depth was stale in this recording (every map identical, median 9.3 m, confidence ≈ 0) → open app
  bug; 168/592 keyframes had no stereo neighbours (turning on the spot); `mvs.py` crashed when a neighbour frame had no
  stereo sweep → fixed, `--min_votes` added.
- **Result:** geometry median / > 25% off: `gs_final` 6.9% / 25%, `gs_measured` 5.2% / 18%, `gs_sparse` 1.9% / 19% (22 min).
  The error tail sits on the glossy floor and glass table (reflections).

### R-008 · 2026-10-11 · COLMAP PatchMatch depth on fixed BA poses
- `colmap_mvs.py` with COLMAP 4.2 CUDA, PatchMatch 960 px, 12 sources: ~2 h. `gs_colmap` 17 min, `gs_colmap_nc`
  (`--near_cam 0.25`) 28 min: 22.67 dB / 0.782 (best of the ARCore-pose era).
- **Problems:** a large floater on the start viewpoint in `gs_colmap`; post-hoc pruning made every model worse (−1.3 to
  −1.6 dB) → `--near_cam` during training instead; `--near_cam` slow (CPU KD-tree every 100 steps), open.

### R-009 / R-010 · 2026-10-11 · Image-based SfM v1 → v3, and room 2
- `scripts/run_arcore3dgs.bat dataset\newRoomAttemptSadness`: ~75 min (matching 23, mapping 6, training ~45).
- **Problems:** v2b with the SO3xR3 camera optimiser rendered 3–16 px off the photos → optimiser off (D-015).
- **Result:** v1 27.22 / 0.864 (cloudy walls); v2b 24.46 / 0.824 (shifted); **v3 25.57 / 0.857, geometry 0.59%**.
  Room 2: COLMAP registered 748/759, 739 kept, SSIM 0.912, geometry 0.45%. Tape check on v3: mean 4.8 mm.

### R-011 · 2026-10-11 · `splatfacto-big` thresholds
- **Error:** CUDA out of memory at full resolution around step 12.5k (cull 0.005, grad 0.0005) on 8 GB → use default thresholds.

### R-012 · 2026-10-12 overnight · v4_sharp, v5, v6
- `select_sharp.py` (1166 frames) registered into v3's COLMAP model (~16 min, BA 0.97 → 0.88 px, 1108 kept); PatchMatch
  at 1000 px, 8 sources (2 h 15 min; depth maps deleted afterwards, 123 MB) → 1.15M points → `mvs_init.py` ~460k.
- **Errors during the run:**
  1. Nerfstudio pins cached images in page-locked RAM; > 1000 full-res frames (~6.7 GB) → "CUDA error: out of memory"
     on Windows, CUDA context broken → patched nerfstudio-env to skip pinning above 4 GB.
  2. COLMAP PatchMatch caches ~7 GB RAM → never train alongside it on the 16 GB machine.
  3. COLMAP writes PLY headers with `\r\n` → reader handles it.
  4. Untrimmed Sim3 for evaluation gave a 1.5 cm offset (better model looked 3 dB worse) → trimmed Sim3.
- **Result:** v3 26.04 / 0.8756, v4_sharp 26.30 / 0.8849, v5 26.51 / 0.8879, **v6 26.52 / 0.8886** (42 frames).

### R-013 · 2026-10-21 · v7 fast pipeline
- `select_sharp.py --window 12` (592) → `sfm_colmap.py --pairs arcore` (13.3k pairs) → no dense MVS → splatfacto 10k.
  Output `dataset/newRoomAttemptSadness/work_v7_sfm/gs_v7_10000/`.
- **Time:** 24 min 56 s (selection 1:47, SfM 5:15, training ~17 min at ~100 ms/step).
- **Problem:** scored without pose refinement, v7 looked 21.4 dB (misleading) → `fair_compare.py` refines test poses.
- **Result:** 24.83 / 0.848 vs v6 26.45 / 0.883; fine detail and off-path views worse. Rejected by the user.

### R-014 · 2026-10-24 · v8 ablation (79 off-path frames, same SfM)
| Run | Recipe | Train | PSNR(cf) | SSIM |
|---|---|---|---|---|
| R0 | v6 recipe (30k, MVS init) | 64.3 min | 25.13 | 0.8241 |
| v8dash30 | + DashGaussian | 55.5 min | 25.28 | 0.8267 |
| v8geo | + priors 0.05/0.05, 30k | 69.6 min | 25.43 | 0.8272 |
| v8fast15 | DashGaussian, 15k | 27.9 min | 24.82 | 0.8227 |
| **v8geofast15** | priors + DashGaussian, 15k | **30.2 min** | 25.27 | **0.8281** |
| strong20 | priors 0.1/0.2, 20k | 38.1 min | 25.03 | 0.8219 |
| mono15 | v8geofast15 with mono init | 27.8 min | 24.84 | 0.8210 |
- **Profiling:** ~75 ms/step low-res, 110–130 ms full-res, ~20 s start-up; nerfstudio eval passes 2–3 min/run → `--no_eval`.

### R-015 · 2026-10-24 · v8geofast15 retrained on all 1108 frames
- Trained on `transforms_mvs.json` without a split → nerfstudio held out 10% itself → priors on the wrong images
  (found 2026-10-27, D-028). `saved_models/2026-10-24_v8_geofast15/`: **don't use**.

### R-016 · 2026-10-24 · `run_v8.py` end to end (v8e2e)
- 44 min (select 1.7, SfM 9.6, prior 6.2, init 0.1, train 26.0, export 0.6). Output `work_v8e2e_sfm/gs_v8e2e/`.
- **Problem:** guided SfM from scratch registered 956 frames (+20 dropped) vs 1108; the door wall breaks from the room
  centre. Cause: the global mapper split the walk into 2 components (976 + 190), found 2026-10-26.

### R-017 · 2026-10-24 · Metric3D speed (100 frames)
- ViT-L 75 s, ViT-L fp16 39 s, ViT-S fp16 14 s; aligned error 1.8 / 1.8 / 2.0% → fp16 default (1108 frames: 14 → ~6 min).

### R-018 · 2026-10-26 · SfM variants (1166 frames)
| Variant | SfM time | Registered | vs v6: centre / rotation / scale |
|---|---|---|---|
| guided pairs | 9.6 min | 956 (2 components) | 14.2 cm / 3.46° / 0.953 |
| + `--bridge 1` | 24.6 min | 1142 | 8.5 cm / 1.01° / 0.973 |
| + `--retrieval 20` | 21.8 min | **1164 (one component)** | **5.8 cm / 0.52° / 0.981** |
| `--feature aliked` | 33.1 min | 1159 | 74 cm / 15.7° / 0.959 |
- **Errors / setup:** COLMAP's ONNX models need cuBLAS 12 + cuDNN 9 DLLs → `tools/cudnn9` added to PATH by
  `sfm_colmap.py`; COLMAP ≥ 3.12 needs faiss vocabulary trees → `tools/colmap_dl/vocab/`. ALIKED's Sim3 looked fine
  (3.1 cm on inliers) while the trajectory was folded.

### R-019 · 2026-10-26 · v9 component runs (15k, DashGaussian, priors)
| Run | Train | PSNR(cf) | SSIM | flat cm |
|---|---|---|---|---|
| v9planar (+ planar 0.2) | 30.1 min | 25.02 | 0.8241 | **0.85** |
| v9fmvs (fast MVS init) | 27.7 min | 24.88 | 0.8232 | 1.39 |
| v9fmvsmono (fast MVS + mono walls) | 28.0 min | 24.85 | 0.8203 | 1.23 |
| v9blur (+ blur 1/45 s) | 40.0 min | 25.00 | 0.8205 | 1.34 |
- **Error during the run:** the first v9blur run died of **CUDA OOM** because a layout check ran on the GPU at the same
  time → never share the GPU with a `--blur` run (up to 5 sub-renders per step).
- v9blur renders 43% sharper (0.80 vs 0.56); `fast_mvs.py` ~19 min vs 2 h 15 min; `plane_seg.py` ~0.6 s/frame on CPU.

### R-020 · 2026-10-26 · v9e2e end to end
- **Command:** `run_v8.py --tag v9e2e --split <offpath_test.txt> --sfm_args "--retrieval 20" --init fmvs --planar 0.2 --blur 0.0222`
- **Time:** 96 min (select 1.9, SfM 22.4, prior 8.1, fast init 20.4 with plane_seg in parallel, train 42.5, export 0.7).
- **Result:** 1165/1166 frames, poses 5.5 cm / 0.42° from v6; PSNR 25.16, SSIM 0.8247, sharpness 0.80, flatness
  0.77 cm; hardest off-path frame complete. Scale 1.9% smaller than v6 (room 6.617 m vs tape 6.70). `saved_models/2026-10-26_v9_e2e/`.

### R-021 · 2026-10-27 · v9pgsr
- 46 vs 42.5 min training. PSNR 25.09, SSIM 0.8254, sharpness 0.88. Mesh shell flatness slightly better on 4 of 6 surfaces.

### R-022 · 2026-10-27 · First all-frames v9 model (bug)
- **Symptom:** far worse than its held-out twin (walls 1.9–5.0 cm instead of 0.8–3.3, a "ceiling" at 2.42 m, room width
  3.89 m). **Cause:** 1039 of 1049 cameras got another frame's priors (nerfstudio `eval_mode="fraction"`). **Fix:** D-028.

### R-023 · 2026-10-27 · Final model, all 1165 frames, v9 + PGSR-lite
- **Errors during the run:**
  1. **Power cut at 83%**; only the last step was ever saved → `--save_every 2500` + `--resume`, rerun.
  2. A resumed nerfstudio trainer runs `max_num_iterations` *more* steps → resumed runs get only the remaining steps.
  3. `--no_eval` scheduled the first eval at iters + 1; an over-long run cached every eval image (a second copy of all
     frames with `eval_mode="all"`) and stalled → eval off.
- **Result:** `saved_models/2026-10-27_v9_semantic_pgsr/`; layout 6.60 × 4.36 m, ceiling 2.72 m; mesh walls 0.69–1.01 cm
  (0.03–0.34 after denoising); web demo `/scans/newroom/`.

### R-024 · 2026-10-27 · Semantics v9 and meshing
- `semantic2d.py` on every 2nd frame (583): 7–8 min; `semantic3d.py` seconds; `mesh.py` 20 s, 1.9M triangles.
- **Environment problems:** Hugging Face downloads failed behind the TLS-intercepting network → `truststore`; newer
  `transformers` silently disables PyTorch on torch 2.1.2 → pinned 4.46.3; Open3D 0.20 TSDF empty → 0.19.
- **Result:** 15 fixtures; user room check 2026-11-02: 13/15 correct, recall 13/17.

### R-025 · 2026-11-03 · Semantics v10
- `semantic2d.py --every 2 --box_thr 0.28 --tiles 640 --out semantic2d_v10`: 38 min (tiles) → `semantic3d.py` →
  `verify_fixtures.py` → `semantic3d.py --verdicts`.
- **Problem:** the tile pass caused new errors that the fallback rule then repaired.
- **Result:** 15/15 correct, 15/17 found (tuned on the same room).

### R-026 · 2026-11-03 · `.ksplat` compression (Zaid, `origin/feat/splat-compress`)
- Converter: GaussianSplats3D `create-ksplat.js`; sample 596,638 splats, 148 MB, SH 3.
- **Result:** pruned PLY (opacity < 0.05, SH 1) 51.3 MB; `.ksplat` v1 18.4 MB (37.7 / 32.3 / 24.1 dB vs original
  render), v2-A 40.2 MB (63.8 / 55.4 dB, visually identical). Rendered with software graphics; FPS on a real GPU not measured.

### R-027 · 2026-11-06 · Environment setup of this PC (STATUS §7.1 step 1)
- **Who / machine:** Umair (+ Claude) · this PC (`gpu-lab-Precision-3680`, Ubuntu 26.04.1, RTX 4000 Ada 20 GB, compute 8.9)
- **Branch / commit:** `docs/project-organisation` @ b27b1b7
- **Goal:** same versions as the RTX 3070 PC (D-047) in micromamba envs; captured as `scripts/setup_linux.sh` (D-048).
- **Steps and errors during the setup:**
  1. 1a NVIDIA driver (Umair, sudo): `sudo ubuntu-drivers install nvidia-driver-595-open`, reboot → `nvidia-smi`:
     driver 595.99.02, "CUDA Version 13.2" (the newest CUDA the driver supports; CUDA 12.1 wheels run on it), 20475 MiB.
     Secure Boot still enabled and the driver loads. The kernel moved from 7.0.0-42 to 7.0.0-43 over the reboot. No errors.
  2. 1b micromamba 2.10.0 into `~/.local/bin/micromamba`, root prefix `~/micromamba` (no sudo, `.bashrc` untouched).
     **Error:** `tar (child): bzip2: Cannot exec: No such file or directory` — the micromamba download is `.tar.bz2` and
     this PC has no `bzip2` → unpacked with Python's `tarfile` instead. Resolved.
  3. Package check on conda-forge (2026-11-06): COLMAP 4.2.0 exists with CUDA builds `cuda_129` and `cuda_130`; the
     newest 4.2.1 `cuda_134` builds need a CUDA 13.4 driver (ours supports 13.2) and would not run. Chosen:
     **4.2.0 `cuda_129`** (same version as the 3070 PC's `colmap-4.2.0`), in its own env `bs-colmap` because its CUDA
     runtime (12.9) differs from the torch envs (12.1). Also available: cuda-nvcc 12.1.105, gxx 11.4, Python 3.10, Node 22, ffmpeg.
  4. Env files written: `envs/linux/{colmap,nerfstudio,system}.yml`, `envs/linux/requirements-nerfstudio.txt`
     (the Windows freeze minus `msvc_runtime`, `pywinpty`, torch / torchvision, tinycudann; other versions unchanged).
     Conda envs `bs-colmap`, `bs-ns`, `bs-system` being created.
  5. `bs-colmap` created 12:37 → 12:50 (COLMAP 4.2.0 `cuda_129`, ~10 GB of packages incl. CUDA libraries). OK.
  6. **Stall:** `bs-ns` (221 packages, 1 GB) had every package by 12:51 except `libcusparse-12.1.0.106` (113 MB), whose
     download crawled at ~22 KB/s on micromamba's connection (22 MB after 6 min), with no error message. A fresh `curl`
     to the same URL got ~57 MB/s, so the server was fine; one stalled connection. → Stopped the job at ~12:58, removed
     the partial file and the lock files, and restarted with a watchdog that kills and retries `micromamba create` after
     120 s without progress (up to 3 attempts). The restart crawled again (~34 KB/s on the same file), too slow for the
     watchdog to fire. → Downloaded the file with `curl` (113 MB in ~6 s), checked it against the conda-forge sha256
     (`758ca758…a2be3`, OK) and put it in `~/micromamba/pkgs/`; micromamba used it from the cache. Resolved.
     (Side errors of my own: the scratchpad `tools/` folder had been wiped by the reboot, so the first watchdog run found
     no script; `pkill -f <pattern>` also killed its own shell because the pattern was in its command line.)
  7. `bs-ns` and `bs-system` created 13:01 (seconds, all cached). Checked: Python 3.10.22, nvcc 12.1.105, gcc 11.4.0,
     Node 22.23.4, ffmpeg 9.0.2, ninja 1.13.2, cmake 4.4.5.
  8. **Error:** `colmap: error while loading shared libraries: libOpenImageIO.so.3.1: cannot open shared object file` —
     the conda-forge `colmap 4.2.0 cuda_129` build links OpenImageIO 3.1 (+ `libOpenImageIO_Util.so.3.1`) but declares
     only FreeImage, so it was never installed. → Added `openimageio=3.1` to `envs/linux/colmap.yml` and installed it
     (74 packages, 1 changed, 3 downgraded). `colmap help` → "COLMAP 4.2.0 (Commit Unknown on Unknown with CUDA)",
     no missing libraries. Resolved. GPU use not yet tested on real images.
  9. pip `torch==2.1.2+cu121 torchvision==0.16.2+cu121` into `bs-ns` (14:33 → 14:35, 2.2 GB wheel). Check: torch sees
     the "NVIDIA RTX 4000 Ada Generation", capability (8, 9), 19.5 GiB; a 4096² matmul runs. The torch install pulled
     NumPy 2.2.6, which torch 2.1.2 cannot use (`Failed to initialize NumPy: _ARRAY_API not found`); the pinned list
     (`numpy==1.26.4`) installed next replaces it — to re-check after the pins are in.
  10. Code port on branch `feature/linux-port` (commit 09c7f6e): `toolpaths.py` + five scripts (MAP.md §3). Compiles;
      `toolpaths` resolves `~/micromamba/envs/bs-colmap/bin/colmap`, `bs-ns/bin/python`, `bs-ns/bin/ns-export`; the
      symlink replacement for `mklink /J` tested (link removed, target kept).
  11. SIFT vocabulary tree `vocab_tree_faiss_flickr100K_words32K.bin` from the COLMAP 3.11.1 release into
      `tools/colmap_dl/vocab/` (9,477,067 bytes = the release size; sha256 `921e894b…c639e`; compare with Tayyab's copy).
      ALIKED tree not downloaded (rejected path, D-022).
  12. COLMAP GPU test on 4 generated 1920×1080 test images: `feature_extractor` with GPU SIFT (~2,200 features each),
      `exhaustive_matcher` on GPU, `vocab_tree_matcher` with the tree: all exit 0. `global_mapper` and
      `patch_match_stereo` not tested yet (need a real scene).
  13. **Error:** first `pip install -r envs/linux/requirements-nerfstudio.txt` into `bs-ns` (14:35 → 14:40) failed:
      `Failed to build installable wheels ... fpsample, pyliblzfse` (`CMAKE_CXX_COMPILER not set`,
      `No such file or directory: 'gcc'`), so pip installed none of the 228 packages. Cause: pip was run with the env's
      Python by absolute path, without activating the env, so conda's compiler activation (`CC` / `CXX` →
      `x86_64-conda-linux-gnu-*`) never ran. → Rerun through `micromamba run -n bs-ns` (CC, CXX and nvcc now found).
      **Lesson for the setup script and the pipeline:** anything that compiles (pip sdists, gsplat's CUDA JIT) must run
      inside the activated `bs-ns` env.
  14. `bs-system`: `pip install -r requirements-system.txt` (cu121 index) OK, 14:40. Pins confirmed: torch 2.1.2+cu121
      (CUDA available), numpy 1.26.4, scipy 1.11.4, opencv 4.11.0, timm 1.0.30, mmengine 0.10.7, xformers 0.0.23.post1.
      Unpinned dependencies came in at their newest versions (e.g. huggingface_hub 2.4.0); to compare with Tayyab's `pip freeze`.
  15. `semantic-env` (repo root, gitignored): `bs-system`'s Python `-m venv --system-site-packages`, then
      `requirements-semantic.txt`. OK: transformers 4.46.3, tokenizers 0.20.3, huggingface_hub 0.36.2, Pillow 10.1.0,
      safetensors 0.7.0, and transformers sees torch 2.1.2 (the known pitfall).
  16. `bs-ns` pins installed (activated rerun, 14:41 → ~14:50). Confirmed: torch 2.1.2+cu121 (CUDA available), numpy
      1.26.4, nerfstudio 1.1.5, gsplat 1.4.0, open3d 0.19.0, nerfacc 0.5.2; `pip check`: no broken requirements.
      **tiny-cuda-nn left out:** nothing in `src/`, `server/` or nerfstudio's splatfacto imports it; build it later only if needed.
  17. Model weights (cached in `~/.cache/torch/hub` 1.6 GB and `~/.cache/huggingface` 1.6 GB): Metric3D ViT-L
      (`metric_depth_vit_large_800k.pth`, loaded the way `mono_prior.py` does) loads in 34 s, one fp16 forward 0.38 s,
      finite, 2.9 GiB peak VRAM; Grounding DINO tiny, SAM ViT-B, CLIP ViT-B/16 load and run once on the GPU. Note:
      `torch.hub` takes the Metric3D code from `yvanyin/metric3d` `main` (not pinned to a commit).
  18. **Error:** first gsplat call → `ModuleNotFoundError: No module named 'pkg_resources'` in torch 2.1.2's
      `cpp_extension`. Cause: conda installed setuptools 84, which no longer ships `pkg_resources` (Windows never showed
      this: `pip freeze` doesn't list setuptools). → `setuptools<70` added to `nerfstudio.yml` and `system.yml`,
      69.5.1 installed in both. Resolved.
  19. **Error:** gsplat JIT build → `ninja: build stopped`, `fatal error: cuda_runtime_api.h: No such file or directory`
      (only `ext.o`, compiled by g++; the `.cu` files built). Cause: conda's CUDA 12.1 keeps headers in
      `targets/x86_64-linux/include`, has no `lib64/`, and `CUDA_HOME` was unset. → `envs/linux/bs-ns-activate.sh`
      (CUDA_HOME, CPATH, LIBRARY_PATH, TORCH_CUDA_ARCH_LIST=8.9) installed as
      `bs-ns/etc/conda/activate.d/zz-buildscan.sh`. Resolved: gsplat 1.4.0 compiled for compute 8.9 in 124 s (one-time,
      cached in `~/.cache/torch_extensions`, 21 MB); then 100k Gaussians at 1920×1080 render in 1.2 ms per frame.
  20. **Error:** the cached gsplat build does not load when `bs-ns`'s Python is started by path without activation
      (`AttributeError: 'NoneType' object has no attribute 'CameraModelType'`), which is how `run_v8.py` started it.
      → `toolpaths.ns_cmd()` returns `micromamba run -r ~/micromamba -n bs-ns <program>` on Linux (the program path on
      Windows); `run_v8.py` uses it for export, train and ns-export. Tested from an unactivated `bs-system` shell: gsplat
      loads from the cache in < 1 s (no rebuild), `ns-export --help` exits 0. Resolved.
  21. Open3D 0.19.0 TSDF check (synthetic wall, 3 views, `ScalableTSDFVolume`): 104,668 triangles, i.e. the Open3D 0.20
      empty-mesh bug does not apply here.
  22. Test suite on this PC (throwaway venv on `bs-system`'s Python + `tests/requirements.txt`, run inside `bs-ns` for
      ffmpeg): `pytest` 210 passed, 1 skipped (`test_apk_checks.py:163`, no Java `keytool`); `ruff check .` all checks passed.
  23. `scripts/setup_linux.sh` written from steps 1–22 and run on this PC (14:54:16 → 14:54:37, exit 0): every step
      skipped or completed (env update changed no packages, `npm ci` added 383 packages, vocab tree size OK), all checks
      passed (torch + GPU in bs-ns / bs-system, semantic-env transformers 4.46.3, COLMAP 4.2.0 CUDA, gsplat, Open3D TSDF).
      **Not yet tested: a run on a fresh machine** (the Docker build or the friend's PC will be the first).
- **State after 2026-11-06 15:00:** environments ready. Still open in step 1: `server/pipeline.py` and `.sh` versions of the
  `.bat` launchers (1f), and the first real run (1h, needs Tayyab's dataset).

### R-028 · 2026-11-06 · First Linux run: Umair's own recording, full pipeline to the web bundle
- **Who / machine:** Umair (agent runs it) · this PC (Ubuntu 26.04, RTX 4000 Ada 20 GB, 30 GB RAM)
- **Branch / commit:** `exp/first-linux-run` @ `76a68cc` (uncommitted changes: no); re-run on 45d4042
- **Dataset:** `dataset/scan_056fe94d3399` — recorded 2026-11-06 by Umair on an **Infinix X6833B** (first capture from this
  phone; all earlier runs used the realme RMX5111), uploaded through the server (`dry_run`). 1293 video frames, 46 s,
  1920×1080 @ 28 fps, 1203 poses, 131 ARCore depth maps, 204 MB.
- **Capture check** (`check_capture.py`): READY TO PROCESS; warnings: duration < 1 min, live IQA good 43% / ok 26% /
  bad 31%, 47 dropped-frame gaps (3.6%, longest 124 ms), **`camera.csv` and `anchors.csv` missing** (the app records
  them but its upload does not send them, STATUS §7.7) → frame selection runs without exposure data, re-anchors are
  not detected. Tracking lost 3.0%; video↔pose sync +0.05 s, correlation 0.95.
- **Command(s):** `screen -dmS r028 bash -c 'scripts/run_full.sh dataset/scan_056fe94d3399 v9 -- --sfm_args "--retrieval 20" --init fmvs --planar 0.2 --blur 0.0222 --pgsr'`
  (recipe chosen by Umair: v9 + PGSR in one training as in R-023; `--blur 0.0222` = 1/45 s, the exposure select_sharp.py
  assumes (ARCore does not record it; `camera.csv` would have it, but the upload dropped it); stages to the web bundle).
- **Goal:** STATUS §7.1 step 1h: the whole pipeline runs on Linux (first run on this PC), and the first result on a
  second room and a second phone. Not comparable with R-020 / R-023 (other room); the machine-agreement check on
  newRoomAttemptSadness stays open.
- **Errors during the run:**
  1. 17:53 check_capture — `FileNotFoundError: 'ffprobe'` when run with the env's python directly: ffmpeg is in the
     env but only on `PATH` when the env is activated → run through `micromamba run -n bs-system` (resolved: yes;
     `run_full.sh` always uses `micromamba run`).
  2. 17:53 select — `FileNotFoundError: .../scan_056fe94d3399/imu.npz`: `select_sharp.py` loads the IMU cache but nothing
     in `run_v8.py` creates it (on Windows an earlier script had made it for every capture) → `select_sharp.py` now
     calls `imu.extract_imu()` when the cache is missing; restarted from `select` at 17:54 (resolved: yes, select wrote 207 frames).
- **Start → end:** 17:54 → 18:00, **stopped by Umair** during the dense init (fast_mvs / PatchMatch): he wants to run
  this dataset himself. Stage times until then (`timing.json`): select 0.1, sfm 1.46, export 0.01, prior 0.75 min;
  166 of 207 frames went into the priors (aligned median depth error 2.1%).
- **Result:** none (stopped). Partial outputs left in `dataset/scan_056fe94d3399/work_v9/` and `work_v9_sfm/`.
- **Verdict:** abandoned (stopped by Umair). His own run gets the next run ID.

### R-029 · 2026-11-06 · Umair's run of scan_056fe94d3399, full pipeline to the web bundle
- **Who / machine:** Umair (started it himself in a terminal on the PC) · this PC (Ubuntu 26.04, RTX 4000 Ada 20 GB)
- **Branch / commit:** `exp/first-linux-run` @ `84a267f` (uncommitted changes: no); re-run on 45d4042
- **Dataset:** `dataset/scan_056fe94d3399` (Infinix X6833B, 46 s, 1293 frames; capture check and missing `camera.csv` /
  `anchors.csv`: see R-028).
- **Command(s):** `scripts/run_full.sh dataset/scan_056fe94d3399 umair -- --sfm_args "--retrieval 20" --init fmvs --planar 0.2 --blur 0.0222 --pgsr`
  (same recipe as R-028; new tag so the outputs do not mix with R-028's partial ones).
- **Goal:** as R-028: first complete run on Linux, second room, second phone.
- **Start → end:** 18:01 → 18:35:54 (34.7 min). Stage times so far (`timing.json`, min): select 0.09 (207 frames), sfm 1.49
  (174 / 207 cameras registered; Sim3 to ARCore from 174 cameras, scale 0.24571), export 0.01, prior 0.75, init 2.05
  (PatchMatch 2.0 min, 13,622 fused + 4,905 SfM points → 17,592 at 1 cm); train from 18:05, 15,000 steps, at 18:29
  step 13,980 (93%), GPU 97%, 4.6 / 20 GB, 76 °C, 101 W.
- **Errors during the run:**
  1. 18:05–18:22 train — looked stuck to Umair: the terminal showed nothing after `== train:`. Cause: `run_v8.py`
     writes the training output only to `train.log`; training was running (step 11,900 at 18:22). → `run_full.sh` now
     prints a GPU / training status line every 30 s (`b8aef7a`, used from the next run) (resolved: yes).
- **Progress (18:34):** train 26.45 min, ply 0.25 min, run_v8 total 31.1 min → `gs_umair/splat.ply` (121 MB). Layout
  (2 s): 68 flat of 119 planar regions from 29 frames, rendered-plane rms median 4.5 cm; floor y −2.988, ceiling y
  1.204 → **room height 4.193 m**; 11 vertical plane clusters → **only 1 wall, 0.873 m long, 0 corners**. Looks wrong
  (to compare with the real room; likely the 46 s capture saw too little wall). sem2d running on 87 frames.
  **Scene (Umair, 18:40):** the end of a corridor, poor lighting, recorded only to test the pipeline, so one short wall
  and a tall space are plausible; the room-oriented layout / semantics rules do not fit a corridor end.
- **Stage times after the 3DGS** (`stages.tsv`, min): layout 0.0 (2 s), sem2d 2.8 (87 frames), sem3d 0.1, verify 0.1,
  sem3d2 0.1, mesh 0.1, meshlabels 0.4, web 0.1. No errors in these stages.
- **Result:** `dataset/scan_056fe94d3399/work_umair_sfm/gs_umair/` (`splat.ply` 121 MB, `layout/`, `semantic_v10/`,
  `mesh/`), web bundle `prototype/web-ui/public/scans/scan_056fe94d3399_umair/` (18.0 MB).
  Semantics: floor plane tilt 0.28°, residual 6.9 cm; ceiling fit rejected, set at the layout height 4.177 m;
  **0 fixtures accepted, 61 rejected**; CLIP check: 1 of 4 rejected candidates kept (light switch, p 0.52 "an
  electrical outlet"), 3 dropped (sticker / paper label, picture frame); Gaussians per class: other 449,883, floor
  8,639, ceiling 28,082, wall_0 584. Mesh: 1,568,501 triangles → 1,430,921 after removing small pieces; areas (m²):
  other 95.19, floor 12.79, ceiling 3.02, wall 0.09; `mesh_web.glb` 400k triangles 8.5 MB. Model quality not
  measured (no held-out split, no tape measurements).
- **Verdict:** kept as a **pipeline test**: the whole v9 / v10 pipeline ran end to end on Linux for the first time
  (34.7 min on the RTX 4000 Ada; 207 selected frames, so not comparable with the 96 + 40 min of R-020 / R-025 on
  1165 frames). Scene results are not meaningful (corridor end, poor light, 46 s). STATUS §7.1 1h: Linux run done; the
  machine-agreement check on newRoomAttemptSadness stays open.

### R-030 · 2026-11-06 · scan_646070948603 full pipeline (tag `r1106`), first run through `scripts/buildscan`
*Not logged at the time; written on 2026-11-12 from `run_full.log`, `stages.tsv`, `timing.json` and the output files.*
- **Who / machine:** started on Umair's PC; the person who started it was not recorded · this PC (Ubuntu, RTX 4000 Ada)
- **Branch / commit:** `exp/first-linux-run` @ `718f884` (from the `run_full.log` header; uncommitted changes: not recorded)
- **Dataset:** `scan_646070948603`: a computer lab (desks, red chairs, glass partition), Infinix X6833B, 97.3 s,
  2,899 ARCore poses; 482 frames selected. Uploaded with app ≤ v0.3.4, so no `camera.csv` / `anchors.csv` (fixed in
  v0.3.5, PR #4).
- **Command(s):** `scripts/buildscan run latest r1106` → `scripts/run_full.sh` with the default recipe
  `--sfm_args "--retrieval 20" --init fmvs --planar 0.2 --blur 0.0222 --pgsr` (15,000 steps).
- **Goal:** first real room on Linux with the best-model recipe (R-023); first run started through `scripts/buildscan`.
- **Start → end:** 18:58:05 → 19:48:15 (50.2 min). run_v8 41.7 min: select 0.2, SfM 4.93, prior 1.92, init 6.57,
  train 27.76, ply 0.29. Then layout 0.1, sem2d 7.7, sem3d 0.1, verify 0.1, sem3d2 0.1, mesh 0.1, meshlabels 0.2,
  web 0.1. GPU during training: 92–100%, up to 5.9 of 20.5 GB, 59–76 °C.
- **Errors during the run:** none in `run_full.log` (only timm `FutureWarning`s).
- **Result:** `dataset/scan_646070948603/work_r1106_sfm/gs_r1106/` (`splat.ply` 162 MB); web bundle
  `prototype/web-ui/public/scans/scan_646070948603_r1106/` (20.4 MB, gitignored by D-061).
  SfM: 482 / 482 frames registered; Sim3 to ARCore scale 0.0937, 242 inliers, median 5.25 cm (`report.json`).
  Metric3D prior aligned median error 3.6%. Layout: 2 walls (3.86 m, 4.45 m), 0 corners, floor y −1.205, ceiling y
  0.291 → **height 1.50 m**. Semantics v10: floor tilt 2.13°, ceiling height 1.528 m; 8 fixtures accepted (window,
  2 light switches, 2 power sockets, ceiling light, lamp, air conditioner), 44 rejected. Mesh: 663,551 → 576,792
  triangles; area 46.63 m² (other 32.1, wall_0 7.65, floor 3.99, ceiling 2.49). Model quality not measured (no
  held-out split, no tape measurements); fixtures not checked by a person.
- **Verdict:** **inconclusive.** The pipeline ran end to end without errors, but a 1.50 m room height cannot be right
  for this lab (the ceiling plane is probably not the real ceiling, or the scale is off); not checked against the
  room or a tape. To do: view the model (`scripts/buildscan view scan_646070948603 r1106`), check the ceiling plane
  and one tape length.
- **Follow-up 2026-11-12:** Zaid's `analyze.py` (`feat/splat-compress`) on this `splat.ply`: 652,392 splats, extent
  p1–p99 8.46 × 3.08 × 4.78 m. The model itself is ~3.1 m tall, so the 1.50 m height is the layout taking a wrong
  plane as the ceiling, not a scale error (not yet confirmed by viewing the model or a tape).

### R-031 · 2026-11-12 · scan #3 (classroom, `scan_003_6de634cbb8b2`) full pipeline (tag `r1112`)
*Header written by the agent while the run was going, from `run_full.log` and the dataset files.*
- **Who / machine:** Umair · this PC (Ubuntu, RTX 4000 Ada), in `screen` session `run-r1112`
- **Branch / commit:** `feature/numbered-scans` @ `e4c3ee6` (from the `run_full.log` header; uncommitted changes: no)
- **Dataset:** scan #3, `scan_003_6de634cbb8b2`: a classroom (rows of wooden desks with red seats, projector screen; room number not recorded, STATUS §2 "Which recording is which"), Infinix X6833B, app v0.3.6 (server log: USB upload 14:53:06, 815 MB in 22 s at 37 MB/s; only v0.3.6 uploads over USB), uploaded 2026-11-12 14:53 with `camera.csv`,
  `anchors.csv`, `lens_metadata.json`, `camera_characteristics.json` (first recording with all of them). 184.7 s,
  5,335 ARCore poses; 885 of 5,346 frames selected (predicted blur median 6.6 px over all frames, 5.3 px selected;
  recorded exposure median 30.0 ms, used instead of the fixed 1/45 s).
- **Command(s):** `scripts/run_full.sh dataset/scan_003_6de634cbb8b2 r1112 -- --sfm_args "--retrieval 20" --init fmvs
  --planar 0.2 --blur 0.0222 --pgsr`
- **Goal:** first room recorded with v0.3.5 (COMPLETION_PLAN 1.4 / 3.2); check the layout height against tape (4.1).
- **Start → end:** 15:04:02 → 16:25:03 (81.0 min). run_v8 64.7 min (`timing.json`): select 0.37, SfM 12.11, export
  0.01, prior 3.56, init 14.76 (PatchMatch 14.5, fusion 0.2), train 33.57, ply 0.28. Then (`stages.tsv`) layout 0.4,
  sem2d 13.7, sem3d 0.1, verify 0.2, sem3d2 0.1, mesh 0.3, meshlabels 1.5, web 0.1. GPU (`gpu.csv`, every 30 s): up
  to 4.8 of 20.5 GB, 38–77 °C. Compared with R-030 (482 frames): run_v8 64.7 vs 41.7 min, train 33.6 vs 27.8, init
  14.8 vs 6.6, SfM 12.1 vs 4.9, sem2d 13.7 vs 7.7.
- **Errors during the run:** none (`run_full.log` has no tracebacks or errors).
- **Capture facts measured on 2026-11-12 (agent, from the dataset files, for COMPLETION_PLAN 1.6 / 1.7):**
  `check_capture.py`: READY TO PROCESS; **video 28.9 fps average, 176 dropped-frame gaps in 5,346 frames (3.3%),
  longest 99 ms** (NFR1 not met); poses 28.9 Hz, tracking lost 0.0%; predicted blur median 6.7 px (> 5 px on 75% of
  frames, > 10 px on 21%); exposure median 30.0 ms (range 10–30 ms), ISO median 842; rolling-shutter readout 28.2 ms;
  ARCore world corrections at 22.3 s (123 cm, 6.0°), 31.5 s (26 cm) and six smaller ones; video ↔ pose sync +0.05 s,
  r = 0.89. (A first count from `poses.csv` gaps gave 0.24% dropped; that count used a 1.5 × median threshold on pose
  timestamps and missed most gaps, so the video count is the one to use.) ARCore depth: 782 maps
  (160 × 90), all 782 different, median valid fraction 0.86, median depth 0–5.5 m across maps, mean confidence
  0–81: **not stale** in this recording. IQA levels in `quality.csv`: GOOD 1,279, WARN 2,894, BAD 1,164.
- **Result:** `dataset/scan_003_6de634cbb8b2/work_r1112_sfm/gs_r1112/` (`splat.ply` 124 MB, 522,615 splats), copied to `saved_models/2026-11-12_r1112_scan003/` with README.txt; web bundle
  `prototype/web-ui/public/scans/scan_003_6de634cbb8b2_r1112/` (18 MB). SfM (`report.json`): 875 / 885 frames
  registered, 114,929 points, Sim3 to ARCore scale 0.9478, 268 inliers, median 4.0 cm. Metric3D prior aligned median
  error 3.7% (raw 32.6%). Dense init: 472,582 points at 1 cm.
  **Layout:** floor y −8.329, ceiling y −5.588 → **height 2.741 m**; 2 walls (6.39 m, 2.57 m), 9.03 m apart, 0
  corners. **Semantics v10:** floor tilt 0.28° (median residual 7.2 cm); ceiling plane fit rejected (tilt 8.06°), so
  the ceiling was set level at the layout height (2.73 m); 21 fixtures accepted (1 door, 2 windows, 2 light switches,
  4 power sockets, 4 ceiling lights, 1 tube light, 3 lamps, 4 ceiling fans), 34 rejected; CLIP check kept all 6
  switches / sockets. Mesh 2,986,324 → 2,884,227 triangles; area by class (m²) other 161.47, ceiling 62.27, wall_0
  10.09, wall_1 3.40, floor 2.19, door 1.73; `mesh_web.glb` 400k triangles, 8.5 MB.
  **Height check (agent, 2026-11-12):** `analyze.py` (`feat/splat-compress`): model extent
  p1–p99 7.88 × 3.90 × 9.74 m. Splats with opacity > 0.5 span y −9.14 … −5.06 (p0.5–p99.5); the part below the floor
  is probably reflection of the glossy floor (3.13); the densest top band is −5.5 … −5.2, slightly above the layout
  ceiling, so the true height may be somewhat more than 2.74 m. Median camera height 1.74 m above the layout floor.
  Ceiling fans sit 2.34–2.58 m above the floor; `window_1` at 2.72 m (at the ceiling) is probably a wrong placement.
  **Not measured:** model quality (no held-out split; this run trains on all frames), tape lengths (Umair will measure
  the room, expected within a few days of 2026-11-12), room number.
- **Verdict:** **kept** as the first v0.3.6 room and as the stage-time baseline for COMPLETION_PLAN 3.3 / 3.4
  (D-069). The height is plausible (unlike R-030's 1.50 m) but unconfirmed until the tape; the layout found only 2 of
  the walls and no corners. To do: tape check; view the model (`scripts/buildscan view 3 r1112`).

### R-032 · 2026-11-12 · Layout diagnostics on scan #2 and scan #3 (read-only, COMPLETION_PLAN 4.1)
- **Who / machine:** Umair (agent) · this PC (Ubuntu, RTX 4000 Ada)
- **Branch / commit:** `feature/step4-layout` @ `99f8efe` (uncommitted changes: no; the script is a copy of
  `layout.py` steps 1–2 plus prints, kept in the agent's scratchpad, not in the repo)
- **Dataset:** scan #2 (`scan_002_646070948603`, R-030 model `gs_r1106`), scan #3 (`scan_003_6de634cbb8b2`, R-031
  model `gs_r1112`)
- **Command(s):** `micromamba run -n bs-ns python diag_layout.py --ply <gs>/splat.ply --work <work_sfm> --out <scratch>`
  (same defaults as `layout.py`; writes nothing into `dataset/`)
- **Goal:** find why R-030's layout took a plane at 1.50 m as the ceiling: the horizontal plane candidates (height
  histogram), the camera heights that bound the floor / ceiling search, and the splat height histogram.
- **Start → end:** 17:59 → before 18:20 (exact end not recorded); several diagnostic passes of a few seconds of GPU
  rendering each, the time in between was analysis.
- **Errors during the run:** none (one diagnostic script was first run with the system `python3`, which has no numpy;
  re-run in `bs-ns`).
- **Result:** the 1.50 m ceiling and the 2-wall classroom have **one root cause: the models are not level.** The
  Sim3 to ARCore in `sfm_colmap.py` (export) takes its rotation from camera centres only. ARCore's own gravity
  (each frame's `c2w_arcore` orientation) expressed in the model world is **9.11° off +Y in scan #2 and 12.10° in
  scan #3**, the same in every frame (per-frame angle median 9.26° / 12.09°, spread < 1°). The planes agree: in
  scan #3 the floor, desk-top and ceiling regions are all tilted 11.8–12.5° the same way; in scan #2 6.6–8.2°.
  Scan #2's camera centres span only 0.8 × 0.7 m (the walk was mostly turning on the spot), so centres cannot fix
  the rotation; in scan #3 the RANSAC inliers are 268 / 885 frames.
  Consequences in `layout.py` (which assumes +Y is up): (1) scan #3: 807 of 3,982 flat regions (more pixel weight than
  all vertical ones) have |n·up| ≈ 0.21 and are dropped as neither wall nor floor: these are the two long side
  walls, hence 2 walls / 0 corners; (2) heights are measured along a tilted axis (12° over 9 m ≈ 1.9 m of height
  change across the floor), so 2.74 m was not a real height; semantics' "floor tilt 0.28°" only fits a ±15 cm band
  and so sees a level patch.
  Scan #2 has a second, model problem: the white tiled ceiling appears at three heights in different frames
  (0.3–0.5 m above the cameras when seen overhead, y ≈ 0.9 partly as a **reflection in the door glass**, y ≈ 1.6 when
  seen across the room); the layout took the strongest, lowest one (1.50 m). Its walls reach 2.28–2.65 m.
  **Prototype (scratchpad copy of `layout.py`, world levelled with ARCore gravity, same model, no retraining):**
  scan #3 → **4 walls, 3 corners at 89.5°, 89.8°, 88.9°, walls 7.23 m and 9.05 m apart, one clean ceiling peak at
  2.52 m** (walls reach 2.36–2.44 m; splat top p99 2.70 m); scan #2 → 1 wall, ceiling still 1.79 m (0.4 m above the
  cameras: impossible); with "the ceiling may not lie below the top of the walls" 2.41 m. Without levelling that
  rule alone gives scan #2 2.78 m, scan #3 2.83 m (tilted axis, so not trustworthy).
- **Verdict:** diagnosis (no model changed). Cause found; fix options for Umair (DECISIONS). Heights still need the tape.

### R-033 · 2026-11-12 · `sfm_colmap.py --stage export` with ARCore gravity (D-071) on scan #2 / #3, into scratch folders
- **Who / machine:** Umair (agent) · this PC (Ubuntu, RTX 4000 Ada); CPU only
- **Branch / commit:** `feature/step4-layout` @ `8f8e605` + uncommitted `sfm_colmap.py` change (the D-071 export)
- **Dataset:** scan #2 (`work_r1106_sfm`, R-030's COLMAP model), scan #3 (`work_r1112_sfm`, R-031's)
- **Command(s):** `micromamba run -n bs-system python src/arcore3dgs/sfm_colmap.py --work dataset/<scan>/work_<tag>
  --out <scratch>/exp_<tag> --stage export` with `<scratch>/exp_<tag>/{sparse,undist,images}` linked to the existing
  `work_<tag>_sfm/` (nothing written into `dataset/`)
- **Goal:** check the new export: the printed tilt a centre-only Sim3 would leave must match R-032 (9.1° / 12.1°),
  the new frames.json must be level (ARCore gravity on +Y), scale and inliers comparable with R-030 / R-031.
- **Start → end:** start not recorded (after R-032) → 18:22 (export only, seconds per scan)
- **Errors during the run:** none. One wrong reading of my own diagnostic, corrected before commit: the first version
  printed "centre-only Sim3 would leave the model X deg off gravity" computed on the **new** inlier set (scan #3:
  0.74°), which is not what R-031's RANSAC did (it picked a different 268-frame set that absorbed 12.1°). Renamed
  to `gravity_tilt_full_sim3_same_inliers_deg`, "for comparison" only.
- **Result:** scan #2: scale 0.0937 (R-030 0.0937), 244 / 482 centre inliers (242), median 5.4 cm (5.25); scan #3:
  scale **0.9521** (R-031 0.9478, +0.45%), 276 / 885 inliers (268), median 5.7 cm (4.0; higher because the old
  fit could tilt the model to absorb ARCore position noise). Checked independently (`gravcheck`): ARCore gravity
  now 0.06° (scan #2) and 0.00° (scan #3) from +Y; per-frame spread 0.85° / 0.98° (ARCore's own noise).
  Outputs only in the scratchpad; `dataset/` untouched (`work_r1112_sfm/frames.json` still 15:16).
- **Verdict:** kept: the export levels both models. Not yet run end to end on a new recording (the next new room is
  the first). The +0.45% scale change on scan #3 is within what the tape must decide.

### R-034 · 2026-11-12 · `level_model.py`: levelled copies of the scan #2 and scan #3 models (D-071)
- **Who / machine:** Umair (agent) · this PC (Ubuntu, RTX 4000 Ada)
- **Branch / commit:** `feature/step4-layout` @ `ec170c7` + uncommitted new `src/arcore3dgs/level_model.py`
- **Dataset:** scan #2 (`gs_r1106`, R-030) → tag `r1106lev`; scan #3 (`gs_r1112`, R-031) → tag `r1112lev`
- **Command(s):** `micromamba run -n bs-ns python src/arcore3dgs/level_model.py --dataset dataset/<scan> --tag <tag>
  --new_tag <tag>lev --check 3`
- **Goal:** rotate the trained models and poses onto ARCore's gravity without retraining; the check renders 3 frames
  from the source and the levelled model (levelled cameras) and must give the same images.
- **Start → end:** first attempt ended 18:24; second attempt ended before 18:26 (R-035 start); seconds per model
- **Errors during the run:**
  1. 18:24 colour check — first attempt rendered source vs levelled at only 35.9–44.6 dB → cause: the SH rotation
     matrix was applied transposed (`c'_j = Σ M[k, j] c_k` instead of `Σ M[j, k] c_k`); found by rendering at SH
     degree 0 (geometry exact, 88–96 dB) vs degree 3 (35–40 dB) → fix in `level_model.py`; the faulty outputs were
     moved out of `dataset/` into the agent's scratchpad (not used) and the script re-run (resolved: yes).
- **Result:** `dataset/scan_002_646070948603/work_r1106lev_sfm/gs_r1106lev/splat.ply` (rotated 9.09°, 469 / 482 frames
  agree, spread 0.83°) and `dataset/scan_003_6de634cbb8b2/work_r1112lev_sfm/gs_r1112lev/splat.ply` (12.10°, 875 / 875,
  0.98°), each with `frames.json`, `level.json` and links to the source `images/` and `planes/`. Check: source vs
  levelled renders **87.6–98.2 dB** (3 frames each; at SH degree 3 on scan #3 85.0–88.2 dB): the same model.
  The SH coefficient order (channel-major, `f_rest_{c·15+k}`) was confirmed against photos: 22.81 / 16.20 / 19.24 dB
  vs 21.71 / 15.14 / 17.04 dB for the other order.
- **Verdict:** kept: levelled copies for re-running layout → web (R-035, R-036). Originals unchanged.

### R-035 · 2026-11-12 · scan #3 levelled (`r1112lev`): layout → semantics → mesh → web
- **Who / machine:** Umair (agent) · this PC (Ubuntu, RTX 4000 Ada), `screen` session `run-r1112lev`
- **Branch / commit:** `feature/step4-layout` @ `0b9c882` (uncommitted changes: TRAINING.md only)
- **Dataset:** scan #3 (`scan_003_6de634cbb8b2`), R-031's model levelled by R-034 (12.10°)
- **Command(s):** `scripts/run_full.sh dataset/scan_003_6de634cbb8b2 r1112lev --from layout -- --pgsr` (`--pgsr` only
  selects the unbiased depth for the mesh, as in R-031)
- **Goal:** layout with D-071 + D-072 (expected from the prototype: 4 walls, 3 corners, 2.52 m), then semantics v10,
  mesh and web bundle on the levelled model; compare with R-031 (2 walls, 0 corners, 2.74 m, 21 fixtures).
- **Start → end:** 18:26:56 → 18:44:56 (18.0 min): layout 1.2, sem2d 13.7, sem3d 0.1, verify 0.2, sem3d2 0.1,
  mesh 0.3, meshlabels 2.4, web 0.1 (`stages.tsv`)
- **Errors during the run:** none (`run_full.log` has no tracebacks or errors).
- **Result:** `dataset/scan_003_6de634cbb8b2/work_r1112lev_sfm/gs_r1112lev/`; web bundle
  `prototype/web-ui/public/scans/scan_003_6de634cbb8b2_r1112lev/` (18 MB). **Layout:** 4 walls (8.97, 7.19, 7.68,
  3.69 m), walls 0 ↔ 2 7.23 m apart, 1 ↔ 3 9.05 m apart, 3 corners at 89.5°, 89.8°, 88.9°; height **2.525 m**
  (ceiling source: strongest plane above the cameras, already above the wall tops, so D-072 changed nothing here).
  **Semantics v10:** ceiling plane fit accepted, tilt 0.05°, residual 0.5 cm, ceiling 2.504 m (R-031: fit rejected at
  8.06°); floor plane tilt **1.95°**, residual 2.4 cm (R-031: 0.28° / 7.2 cm, an artefact of the ±15 cm band; the
  remaining 1.95° is not explained yet); **floor area 32.27 m²** (R-031: none); walls net 22.47 / 15.25 / 19.24 /
  9.24 m². **18 fixtures** (R-031: 21): 1 door (0.98 × 2.04 m, 0.12–2.17 m above floor; R-031's door ran from −0.58
  to 1.41 m), 2 windows (2.20–2.63 m, high), 2 light switches (0.67–0.68 m), 2 power sockets (0.68 / 0.81 m),
  7 ceiling lights, 1 lamp, 3 ceiling fans; 30 rejected. Mesh 2,720,768 triangles; area by class (m²) other 120.53,
  ceiling 62.1, floor 18.02, walls 14.97 / 12.74 / 6.12 / 4.22, ceiling fan 1.97, door 1.72.
  Fixture check sheet: `semantic_v10/fixture_check.md` (`fixture_checklist.py`), for Umair (plan 4.2).
  **Not measured:** tape (height, lengths), whether the fixtures are real (check pending).
- **Verdict:** **kept** as scan #3's current layout / semantics (replaces R-031's for Step 4; R-031's model stays the
  trained source and the Step 3 timing baseline). Height and lengths wait for the tape.

### R-036 · 2026-11-12 · scan #2 levelled (`r1106lev`): layout → semantics → mesh → web
- **Who / machine:** Umair (agent) · this PC (Ubuntu, RTX 4000 Ada), `screen` session `run-r1106lev`
- **Branch / commit:** `feature/step4-layout` @ `fc3d096` (uncommitted changes: TRAINING.md only)
- **Dataset:** scan #2 (`scan_002_646070948603`), R-030's model levelled by R-034 (9.09°)
- **Command(s):** `scripts/run_full.sh dataset/scan_002_646070948603 r1106lev --from layout -- --pgsr`
- **Goal:** layout with D-071 + D-072 (prototype: 1 wall, ceiling 2.41 m from "above the wall tops", with a warning),
  semantics, mesh, web on the levelled model; compare with R-030 (1.50 m, 2 walls, 8 fixtures).
- **Start → end:** 18:45:32 → 18:53:59 (8.5 min): layout 0.1, sem2d 7.8, the rest 0.1 each (`stages.tsv`)
- **Errors during the run:** none.
- **Result:** `dataset/scan_002_646070948603/work_r1106lev_sfm/gs_r1106lev/`; web bundle
  `prototype/web-ui/public/scans/scan_002_646070948603_r1106lev/`. **Layout:** strongest ceiling plane 1.790 m was
  below the wall top (2.274 m) → **2.408 m** ("strongest horizontal plane above the wall tops", D-072); 1 wall
  (3.74 m), 0 corners (R-030: 2 walls). **Semantics v10:** ceiling plane fit accepted (tilt 0.42°, residual 2.0 cm),
  ceiling 2.503 m; floor tilt 1.57°, residual 1.9 cm; floor area not computed (one wall); **10 fixtures** (window,
  2 light switches, 2 power sockets, 2 ceiling lights, 2 lamps, air conditioner), 45 rejected (R-030: 8 / 44).
- **Verdict:** **inconclusive.** The height is now plausible (1.50 → 2.41 m) but rests on the wall-top rule: this
  model's ceiling is wrong (R-032), and with the camera within 0.8 × 0.7 m the room cannot get more walls. Better
  fixed by a new recording of the lab with the capture protocol than by more rules. Not checked against tape.

### R-037 · 2026-11-12 · newRoomAttemptSadness on this PC, R-023 recipe, full pipeline (tag `r1112nr`)
- **Who / machine:** Umair (agent; Umair chose the recipe) · this PC (Ubuntu, RTX 4000 Ada), `screen` session `run-r1112nr`
- **Branch / commit:** `feature/step4-layout` @ `104a535` (uncommitted changes: TRAINING.md only)
- **Dataset:** `dataset/newRoomAttemptSadness`, copied from the RTX 3070 PC on 2026-11-12 by Umair (raw recording only:
  `dataset.mp4`, `poses.csv` 7,047 rows, `points.csv`, `depth/` 1,677 files, `quality.csv`, `tracking.csv`,
  `meta.json`; realme RMX5111; no `camera.csv` / `anchors.csv`); the R-014 held-out list is not on this PC
- **Command(s):** `scripts/run_full.sh dataset/newRoomAttemptSadness r1112nr -- --sfm_args "--retrieval 20" --init fmvs
  --planar 0.2 --blur 0.0222 --pgsr` (the R-023 recipe, all frames)
- **Goal:** COMPLETION_PLAN 3.1 machine agreement against R-023 (3070: 1165 frames, layout 6.60 × 4.36 m, ceiling
  2.72 m, tape 6.70 m, 15 v10 fixtures, 96 min for the R-020 run) and the first end-to-end run with D-071 (gravity
  in the export) and D-072 (ceiling rule) on a room whose layout was right. No PSNR comparison (no split here).
- **Errors during the run:** none (only `timm` FutureWarnings in the log).
- **Output:** `dataset/newRoomAttemptSadness/work_r1112nr_sfm/gs_r1112nr/` (606,881 splats), web bundle
  `prototype/web-ui/public/scans/newRoomAttemptSadness_r1112nr/` (19 MB, not committed, like the other local bundles).
- **Stage times** (`stages.tsv`, `timing.json`), 18:56:57 → 20:39:57 = **103.0 min**: select 0.5, SfM 12.4, export 0.0,
  prior 4.6 (1157 frames in 267 s), init (fast MVS) 18.4, train 45.2, ply 0.3 (run_v8 81.4) · layout 1.8 · sem2d 18.2 ·
  sem3d / verify / sem3d2 0.5 · mesh 0.3 · mesh labels 0.7 · web 0.1. For comparison: R-020 (v9e2e, 3070) 96 min,
  R-023 training 46 min on the 3070; R-031 (scan #3, 885 frames, this PC) 81.0 min. Not the same stage split, so the
  per-machine comparison is only rough.
- **SfM:** 1157 / 1166 frames registered (R-023: 1165 frames); Sim3 scale 0.6259, 898 / 1166 centre inliers, median
  3.3 cm. R-023's scale is not on this PC, so scale agreement is **not measured**.
- **Gravity (D-071):** ARCore gravity 0.00° from +Y after levelling (per-frame spread 0.31°, 1164 frames); a
  full-rotation Sim3 on the same inliers would have been 0.57° off, so this room was nearly level with the old export
  too (unlike scan #2 / #3).
- **Layout:** 5 walls 6.63 / 4.37 / 5.78 / 4.57 / 0.78 m, 4 corners 72.0 / 88.1 / 89.2 / 89.2°, no warnings. Main
  rectangle **6.63 × 4.37 m** vs R-023 6.60 × 4.36 m (+3 cm / +1 cm) and tape 6.70 m (−7 cm). The 0.78 m wall and the
  72° corner are not explained yet (look at `layout/plan.png`).
- **Height: 2.81 m** vs R-023 2.72 m (+9 cm). D-072 changed it: the strongest horizontal plane was at 2.69 m above
  the floor (ceiling_first_y 1.205), below the wall tops (1.301), so the rule took the plane above the wall tops
  (ceiling_y 1.320). Semantics rejected its own ceiling fit (tilt 0.49°, residual 4.7 cm) and used 2.822 m. Which of
  2.69 / 2.72 / 2.81 m is right is **not measured** (no tape height for this room); the wall tops may be floaters
  above the ceiling, in which case D-072 overshoots here.
- **Semantics v10:** floor tilt 0.25° (residual 0.5 cm), floor area 29.41 m² (R-023 bundle 28.81 m²), **18 fixtures**
  vs R-023's 15: door 7 (6), light switch 3 (2), power socket 2 (1), ceiling light 3 (3), window 1 (1), tube light 1
  (1), lamp 1 (1); 49 rejected. Which of the 3 extra ones are real is not checked: check sheet
  `gs_r1112nr/semantic_v10/fixture_check.md` for Umair.
- **Mesh:** unbiased depth, 579 frames, 1,858,737 triangles.
- **Verdict:** **kept** as the machine-agreement run for this PC: the pipeline runs end to end and the room size agrees
  with the 3070 within 3 cm. Not settled: height (+9 cm, D-072), 3 extra fixtures, PSNR / SSIM (needs the R-014 split
  from Tayyab). Whether the model goes to `saved_models/`: Umair to decide.

### R-038 · 2026-11-16 · scan_008 full pipeline, R-023 recipe (tag `r1116`)
- **Who / machine:** Umair (started the run himself; agent wrote the entry) · this PC (Ubuntu, RTX 4000 Ada), `screen`
  session `run-r1116`
- **Branch / commit:** `feature/step4-layout` @ `4f0f710` (uncommitted changes: none in code; `.gitignore` /
  DECISIONS.md edited during the run, no effect on the pipeline)
- **Dataset:** `dataset/scan_008_7b486c855ed6`, added by Umair on 2026-11-16 with scan_005 / 006 / 007 (not run yet).
  Phone INFINIX Infinix X6833B (the same phone as scans #1–#3; *corrected 2026-11-16: this entry first said it was the
  first Infinix capture, which was wrong*), 1920 × 1080 at 30 fps; **366.5 s video** (ffprobe from the `bs-system`
  env), 10,255 frames, `poses.csv` 10,172 rows, `depth/` 1,027 files (`imu.npz` is written by the pipeline at
  12:27:16, not recorded). The longest recording on this PC (scan #3: 185 s; newRoom: 240 s). Which room it is: not
  recorded yet (Umair to fill in).
- **Command(s):** `scripts/run_full.sh dataset/scan_008_7b486c855ed6 r1116 -- --sfm_args "--retrieval 20" --init fmvs
  --planar 0.2 --blur 0.0222 --pgsr` (the R-023 recipe, as in R-037)
- **Goal:** first new-room run for COMPLETION_PLAN Step 3/4: SfM on the new phone, layout + height with D-071 / D-072,
  semantics v10 on a room the rules were not tuned on (plan 4.1 / 4.2).
- **Start → end:** 12:27:13 → 13:16:55 (49.7 min, **did not finish**). select 0.7 min (1639 of 10255 frames, predicted
  blur median 4.2 px vs 5.2 px); SfM: feature extraction to 12:28:34; 37,345 ARCore-guided pairs (22.8 per frame),
  `matches_importer` 12:28 → 12:32:56; `vocab_tree_matcher` (retrieval 20) to 12:39:53; `global_mapper` from 12:39:54:
  37,250 matched pairs, 1 connected component with all 1639 images, rotation averaging 4.0 s, **1,265,512 tracks from
  16,188,709 observations** (track establishment 35.0 s), global positioning started 12:42:48 on the CPU (log: "Ceres
  was compiled without cuDSS support. Falling back to CPU-based sparse solvers").
- **Errors during the run:**
  1. 13:16:55 SfM (`global_mapper`, global positioning) — killed by the kernel OOM killer: `Out of memory: Killed process
     71833 (colmap) total-vm:46212272kB, anon-rss:26138352kB` (26.1 GB resident; this PC has 30 GB RAM + 7 GB swap).
     The `screen` session `run-r1116` ended, no `sparse/0` written. `scripts/buildscan watch` only showed "STOPPED ...
     did not finish" with the last message `> global_mapper`; the cause is only in the kernel log (`journalctl -k`).
     → cause: 1639 frames × 8192 SIFT features gives 16.2 M observations; GLOMAP's global positioning on the CPU did not
     fit in memory. R-037 (1166 frames) and R-031 (885 frames) fitted on the same PC; their peak memory was not
     measured. → fix / workaround: Umair chose fewer frames (`--window 9`, D-073) → re-run R-039 (resolved: in R-039).
- **Result:** none; partial output `dataset/scan_008_7b486c855ed6/work_r1116_sfm/` (database.db 4.3 GB, matcher logs),
  log `gs_r1116/run_full.log`.
- **Verdict:** **failed** (OOM in SfM); re-run as R-039 with fewer frames (D-073).

### R-039 · 2026-11-16 · scan_008 re-run with fewer frames (tag `r1116w9`)
- **Who / machine:** Umair (chose the fix, D-073; agent started the run) · this PC (Ubuntu, RTX 4000 Ada), `screen`
  session `run-r1116w9`
- **Branch / commit:** `feature/step4-layout` @ `3959d4d` (uncommitted changes: TRAINING.md / DECISIONS.md only)
- **Dataset:** `dataset/scan_008_7b486c855ed6` (as R-038)
- **Command(s):** `scripts/buildscan run scan_008_7b486c855ed6 r1116w9 -- --window 9 --sfm_args "--retrieval 20"
  --init fmvs --planar 0.2 --blur 0.0222 --pgsr`
- **Goal:** R-038's goal; SfM has to fit in memory with ~1,140 frames (R-037: 1,166 frames ran on this PC).
- **Start → end:** 13:21:30 → 16:08:11 (`stages.tsv`; written up by the agent on 2026-11-19). select 0.7 min: **1118 frames** (predicted blur median 3.9 px vs 5.2 px).
  SfM: 25,622 ARCore-guided pairs (22.9 per frame); `global_mapper` from ~13:30: **1,404,275 tracks from 10,774,946
  observations** (R-037: 289,543 tracks / 1.78 M observations for 1,166 frames, so ~6× more per frame);
  **global positioning 1699.9 s (28.3 min)** (R-037: 99.0 s), done 13:59:16; iterative bundle adjustment from 13:59:17.
- **Memory** (agent's watcher, every 10 s; ``ps`` RSS of colmap and ``MemAvailable``): colmap 12.6 GB at 13:50:36, then
  19.8 GB at 13:50:46 and **23.3 GB at 13:50:56 with 2.1 GB available** (the watcher stopped there, so the true peak
  is not measured); swap in use 4.0 of 8.0 GB at 14:02. No OOM kill. At 14:02 colmap 10.4 GB in bundle adjustment.
- **Errors during the run:** none (memory came within ~2 GB of running out at 13:50, see above).
- **Stage times (min, `timing.json` / `stages.tsv`):** select 0.71, SfM 63.6, export 0.01, prior 4.94, init 17.39,
  train 57.91, ply 0.87 → run_v8 145.4; layout 2.7, sem2d 16.6, sem3d 0.2, verify 0.1, sem3d2 0.2, mesh 0.3,
  meshlabels 1.0, web 0.1. Whole run 13:21:30 → 16:08:11 = 166.7 min.
- **Result:** 1118 of 1118 frames registered; ARCore gravity tilt 0.00° (spread 0.54°; full Sim3 on the same inliers
  1.11°), `work_r1116w9_sfm/report.json`. Mono prior aligned median error 1.5% (raw 13.8%). Layout / semantics
  (`semantic_v10/semantic.json`): 5 walls, floor 21.26 m², ceiling 3.194 m, floor tilt 0.22°, ceiling 0.63°;
  11 fixtures accepted (1 door, 2 windows, 4 switches, 3 sockets, 1 ceiling light), 56 rejected. Web bundle
  `prototype/web-ui/public/scans/scan_008_7b486c855ed6_r1116w9/` (2,506,236 splats), shown in the web UI as
  `scan-008` (2026-11-18). No `fixture_check.md` written yet; no tape; room not named. The plan also covers two
  small rooms next to the main one (web-ui STATUS §6).
- **Verdict:** kept as the scan #8 model for now (Umair put it in the web UI); fixtures not checked by a person.
  Output `dataset/scan_008_7b486c855ed6/work_r1116w9_sfm/gs_r1116w9/`.

### R-040 · 2026-11-18 · scan #7 full pipeline, R-023 recipe (tag `r1118`)
- **Who / machine:** Umair (started the run himself through the `scripts/buildscan` menu, recording 2) · this PC
  (Ubuntu, RTX 4000 Ada), `screen` session `run-r1118`. Before it, the agent closed the finished R-039 session
  `run-r1116w9` (it was waiting at "press Enter to close" and blocked the one-run-at-a-time check). The `viewer`
  session (`view.py` on scan #8's `splat.ply`, ~2.3 GB GPU) was still open when the run started.
- **Branch / commit:** `feature/viewer-scan-008` @ `b969f49` (uncommitted changes: `prototype/web-ui/next-env.d.ts`,
  `tsconfig.tsbuildinfo` from a `next build`; nothing in the pipeline)
- **Dataset:** `dataset/scan_007_e6d4f090f88e` (Umair, Infinix X6833B, 269.2 s, 7,243 frames; room not named yet)
- **Command(s):** `scripts/run_full.sh dataset/scan_007_e6d4f090f88e r1118 -- --sfm_args "--retrieval 20" --init fmvs
  --planar 0.2 --blur 0.0222 --pgsr` (started by `scripts/buildscan`; no `--window`, so `select_sharp` uses 6)
- **Goal:** first model of scan #7 (STATUS §7, scans #5–#7). The default window was kept; D-073's `--window 9` was
  needed for scan #8 (342 s). SfM has to fit in memory (R-037: 1,166 frames ran; R-038: 1,639 frames killed by OOM).
  Then check `report.json` gravity tilt, layout walls / height, fixtures and the check sheet.
- **Start → end:** 10:19:18 → 13:39:51 (`stages.tsv`; written up by the agent on 2026-11-19, the `screen` session was still open at "press Enter"). select 0.6 min: **1160 frames** of 7,243 (predicted blur median 0.6 px vs
  0.8 px over all frames). SfM started right after (`feature_extractor` running at 10:20:06; `vocab_tree_matcher` by the time of writing). At 10:20:06: 25 GB RAM available, swap 1 of 7 GB used.
- **Errors during the run:** none in `run_full.log` (only timm FutureWarnings).
- **Stage times (min, `timing.json` / `stages.tsv`):** select 0.57, SfM 96.38, export 0.01, prior 5.18, init 19.69,
  train 52.9, ply 0.68 → run_v8 175.4; layout 2.7, sem2d 17.7, sem3d 0.3, verify 0.2, sem3d2 0.3, mesh 2.6,
  meshlabels 1.1, web 0.2. Whole run 10:19:18 → 13:39:51 = 200.6 min.
- **Result:** SfM registered 1159 of 1160 frames; ARCore gravity tilt 0.00° (spread 0.83°; a full Sim3 on the same
  inliers would have been 1.72° off), `work_r1118_sfm/report.json`. Mono prior aligned median error 2.3% (raw
  Metric3D 12.9%). Web bundle groups hold 1,840,851 splats (`scan.json`). Layout /
  semantics (`semantic_v10/semantic.json`): 6 walls, floor 19.66 m², ceiling 3.401 m, floor tilt 0.98°, ceiling
  0.00°. **0 fixtures accepted, 29 rejected** by the geometry rules: 14 sockets ("small, on a wall"), 6 doors
  ("tall, from the floor, 0.45–2 m wide, in a wall"), 6 windows ("in a wall, sill ≥ 0.5 m, ≥ 0.3 m wide"),
  3 ceiling lights ("8 cm – 1.5 m, at the ceiling"). Why every candidate failed is not investigated yet (STATUS
  §7.5). Web bundle `prototype/web-ui/public/scans/scan_007_e6d4f090f88e_r1118/` (floor, ceiling, walls, other,
  mesh; no electrical / openings groups). No tape, room not named.
- **Verdict:** inconclusive until Umair has looked at the model and the rejected fixtures (the reconstruction itself
  finished without errors). Output `dataset/scan_007_e6d4f090f88e/work_r1118_sfm/gs_r1118/`.

### R-041 · 2026-11-14 · newRoom: Fast training + PGSR-lite on newRoom (`pgsrfast`)
- **Who / machine:** Tayyab (agent, overnight session) · RTX 3070 PC
- **Branch / commit:** `exp/overnight-2026-11-14` (uncommitted: the `--mcmc_cap` option in `geo_splatfacto.py` until it is tested)
- **Dataset:** newRoomAttemptSadness, `work_v9e2e_sfm` (R-020's SfM, prior, fast-MVS init and off-path split)
- **Command(s):** `train_eval.sh pgsrfast --pgsr` (scratchpad helper = R-062's commands: `geo_splatfacto.py --data work_v9e2e_sfm/transforms_fmvs.json --iters 15000 --dash_res_steps 7500 --stop_split_at 7500 --no_eval --prior mono_prior/train_v9e2e.npz --planar_lambda 0.2 --blur_exposure 0.0222 --pgsr`, `ns-export`, `eval_offpath.py` vs `gs_v9e2e` on the 79 off-path frames)
- **Goal:** The speed-ups (R-062) together with `--pgsr` (the best model's recipe, R-021 / R-023): same quality as R-021 v9pgsr (25.09 / 0.8254, 46 min training)?
- **Start → end:** 04:03 → 04:37 (train 33.0 min)
- **Errors during the run:** none
- **Result:** `work_v9e2e_sfm/gs_pgsrfast/` (623,022 Gaussians). Off-path, 79 frames: **PSNR(cf) 25.02 / SSIM 0.8232 /
  sharpness 0.87 / flatness 1.34 cm** in **33.0 min** of training, vs R-021 v9pgsr (old training code) 25.09 / 0.8254 /
  sharpness 0.88 in 46 min, and v9e2e 25.16 / 0.8247 / 0.80 / 0.77 cm. R-021's off-path flatness was never measured,
  so the 1.34 cm cannot yet be called a regression (to do: eval `gs_v9pgsr` with `eval_offpath.py` on the same frames).
- **Verdict:** speed-ups work with PGSR (−13 min, −28%); PSNR −0.07 dB / SSIM −0.002 vs R-021 is within what one run
  per setting can resolve (run-to-run noise not measured). Flatness check done 2026-11-14 06:53 (same 79 frames, `eval_offpath.py`): R-021 v9pgsr 25.09 / 0.8254 / sharpness 0.88 /
  **flatness 1.27 cm**, R-041 25.02 / 0.8232 / 0.87 / **1.34 cm**: PGSR models score worse than v9e2e (0.77 cm) on this
  flatness measure with or without the speed-ups, so the speed-ups are not the cause. **Speed-ups kept with PGSR.**

### R-042 · 2026-11-14 · newRoom: MCMC with a larger budget (`mcmc1m`)
- **Who / machine:** Tayyab (agent, overnight session) · RTX 3070 PC
- **Branch / commit:** `exp/overnight-2026-11-14` (uncommitted: the `--mcmc_cap` option in `geo_splatfacto.py` until it is tested)
- **Dataset:** newRoomAttemptSadness, `work_v9e2e_sfm` (R-020's SfM, prior, fast-MVS init and off-path split)
- **Command(s):** `train_eval.sh mcmc1m --mcmc_cap 1000000` (scratchpad helper = R-062's commands: `geo_splatfacto.py --data work_v9e2e_sfm/transforms_fmvs.json --iters 15000 --dash_res_steps 7500 --stop_split_at 7500 --no_eval --prior mono_prior/train_v9e2e.npz --planar_lambda 0.2 --blur_exposure 0.0222 --mcmc_cap 1000000`, `ns-export`, `eval_offpath.py` vs `gs_v9e2e` on the 79 off-path frames)
- **Goal:** Does a 1M-Gaussian MCMC model improve off-path quality, and at what time / size cost?
- **Start → end:** 04:37 → 05:19 (train 40.4 min)
- **Errors during the run:** none
- **Result:** `work_v9e2e_sfm/gs_mcmc1m/` (601,002 Gaussians exported). Off-path, 79 frames: **PSNR(cf) 24.74 / SSIM
  0.8200 / sharpness 0.69 / flatness 0.93 cm**, 40.4 min training (v9e2e 25.16 / 0.8247 / 0.80 / 0.77, 42.5 min).
- **Verdict:** **rejected**: a larger budget helps MCMC a little over R-070 (+0.09 dB, sharpness 0.64 → 0.69) but it
  stays below splatfacto's densification on this pipeline. MCMC as wired here (relocation stopping at 7,500 steps,
  DashGaussian, depth / normal / planar priors) is not worth more runs without changing those first.

### R-043 · 2026-11-14 · newRoom: revised opacity on clone / split (`revop`)
- **Who / machine:** Tayyab (agent, overnight session) · RTX 3070 PC
- **Branch / commit:** `exp/overnight-2026-11-14` (new `--revised_opacity` option in `geo_splatfacto.py`, uncommitted until tested)
- **Dataset:** newRoomAttemptSadness, `work_v9e2e_sfm` (as R-070)
- **Command(s):** as R-070 with `--revised_opacity` (gsplat `DefaultStrategy(revised_opacity=True)`: Bulò et al. 2024,
  "Revising Densification in Gaussian Splatting"; splatfacto turns it off)
- **Goal:** cheaper floater / over-opacity fix than MCMC: does it beat R-062 (25.14 / 0.8251)?
- **Start → end:** 05:24 → 05:53 (train 28.5 min)
- **Errors during the run:** none
- **Result:** `work_v9e2e_sfm/gs_revop/` (561,425 Gaussians, −10% vs R-062's 621,430). Off-path, 79 frames: **PSNR(cf)
  25.02 / SSIM 0.8244 / sharpness 0.79 / flatness 0.73 cm**, 28.5 min, vs R-062 (same code without the option)
  25.14 / 0.8251 / 0.80 / 0.81 cm, 28.2 min.
- **Verdict:** **inconclusive, not adopted**: −0.12 dB PSNR, flatness 0.08 cm better, 10% smaller model; differences of
  this size are within what one run per setting can resolve (run-to-run noise not measured, STATUS 7.3).

### R-044 · 2026-11-14 · newRoom: lower densification threshold (`dg4`)
- **Who / machine:** Tayyab (agent, overnight session) · RTX 3070 PC
- **Branch / commit:** `exp/overnight-2026-11-14`
- **Dataset:** newRoomAttemptSadness, `work_v9e2e_sfm` (as R-070)
- **Command(s):** as R-070 with `--densify_grad 0.0004` (default 0.0006): more splitting / cloning where the image
  gradient is high
- **Goal:** do more Gaussians in detailed areas sharpen the off-path views (R-070 showed softness is the weak point),
  and at what size / time cost?
- **Start → end:** 06:21 → 06:53 (train 30.8 min); then the R-021 / R-041 flatness eval (06:53)
- **Errors during the run:** none
- **Result:** `work_v9e2e_sfm/gs_dg4/` (**868,556 Gaussians, +40%** vs R-062). Off-path, 79 frames: **PSNR(cf) 25.07 /
  SSIM 0.8243 / sharpness 0.85 / flatness 0.74 cm**, 30.8 min, vs R-062 25.14 / 0.8251 / 0.80 / 0.81 (28.2 min).
  Crops next to v9e2e: printer, floor and plant look the same; leaves perhaps slightly crisper.
- **Verdict:** **inconclusive, not adopted**: higher sharpness score and flatness, slightly lower PSNR / SSIM, no
  visible gain, and 40% larger models (web delivery).

### R-045 · 2026-11-15 · scan_009_057ed3beb4fc: full v9 + PGSR pipeline on a capture that failed check_capture
- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `exp/overnight-2026-11-14` @ eeebb42 (uncommitted changes: no, apart from the untracked
  roomAttemptSadness2 web bundle)
- **Dataset:** `dataset/scan_009_057ed3beb4fc` (realme RMX5111, uploaded 2026-11-15 13:47 over Wi-Fi to a dry-run
  server on 192.168.18.78:8010; 1920x1080, 5,629 frames, 188 s; 285 depth files)
- **Capture check (`check_capture.py`, before the run):** FAIL: tracking lost on 63.7% of frames (7 pose gaps > 0.5 s,
  longest 26.9 s); FAIL: predicted blur median 21.7 px (> 10 px on 77% of frames); live IQA bad 92%; exposure 20 ms at
  ISO 689. Run at Tayyab's request anyway, to see what the pipeline makes of it.
- **Command(s):** `GPU_EVERY=120 bash scripts/run_full.sh dataset/scan_009_057ed3beb4fc v9pgsr -- --sfm_args
  "--retrieval 20" --init fmvs --planar 0.2 --blur 0.0222 --pgsr` (the R-069 recipe, default select window)
- **Goal:** a v9 model of this capture; see whether SfM recovers where ARCore tracking was lost.
- **Errors during the run:**

  1. 14:47 select — only 238 keyframes from 5,629 frames (window 6 would give ~940); selected frames' predicted blur
     median 18.2 px vs 12.9 px over all frames. Likely cause (not confirmed): selection only uses frames with an ARCore
     pose, and tracking was lost on 63.7% of the capture. Run continued (resolved: n/a, observation).
  2. 14:5x sfm — 6 components [101, 76, 16, 10, 8, 3] of 238 frames; the bridge round joined none. 87 frames kept
     (14 dropped as jumps), all from video frames 3443–4855 (115–162 s of 188 s, with a gap 3884–4759). Sim3 to
     ARCore: scale 0.207, only 23 inliers, median 2.3 cm. Cause: the blur / tracking loss check_capture flagged.
     Run continued (resolved: no; the model can only cover this part of the walk).
  3. prior — `sfm_scale_check.json` verdict "ok" but `ratio_median` 6.86 (SfM depth / Metric3D depth; ~1 expected):
     the whole model is likely ~7x off in metric scale (weak ARCore alignment). The check only flags blocks relative
     to the median, not a global ratio far from 1 → follow-up: also flag a global median outside ~0.5–2x
     (resolved: no).
  4. 15:18 layout — `IndexError: index -1 is out of bounds for axis 0 with size 0` in `layout.py` line 295 (plan.png
     bounds). Cause: no floor found in the fragment (`floor y nan`), so the splat mask for the plan was empty; ceiling
     candidate y 2.416, 10 short walls (0.55–2.0 m). run_full.sh stopped; semantics, mesh and web export not run.
     Follow-up: layout.py should skip plan.png / exit cleanly when the floor is not found (resolved: no; not re-run,
     semantics of an 87-frame fragment would not be meaningful).
- **Start → end:** 14:46 → 15:19 (run_v8 32.4 min: select 1.51, sfm 1.18, export 0.01, prior 0.95, init 0.39,
  train 27.87, ply 0.50; layout crashed at once)
- **Result:** `dataset/scan_009_057ed3beb4fc/work_v9pgsr_sfm/gs_v9pgsr/splat.ply` (353,628 Gaussians, 88 MB), around a
  bathroom doorway only. Web viewer copy `prototype/web-ui/public/splats/scan009_v9pgsr.spz` (7.1 MB, local only).
  No metrics (no held-out split); metric scale unreliable (errors 2–3).
- **Verdict:** rejected as a room model (partial, scale unreliable): the capture must be recorded again. Kept on disk
  as an example of what a capture that fails check_capture produces.

### R-046 · 2026-11-15 · scan_009_057ed3beb4fc: v9 + PGSR with pose-free keyframe selection
- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `exp/overnight-2026-11-14` @ eeebb42 (uncommitted changes: yes: `select_sharp.py --pose_free`,
  `sfm_colmap.py` handles frames without an ARCore pose, `run_v8.py --pose_free`; web-ui project list)
- **Dataset:** `dataset/scan_009_057ed3beb4fc` (as R-045)
- **Why:** R-045 trained on 87 frames because select_sharp.py dropped every frame without a settled ARCore pose
  (63.7% tracking loss) before SfM. Tayyab: ARCore is guidance (matching pairs where featureless) and scale only;
  COLMAP should place the frames. `--pose_free` keeps those frames (`c2w` null); sfm_colmap gives them temporal +
  retrieval pairs only and leaves them out of the Sim3 fit.
- **Select test (14:5x→15:4x, before the run):** 894 keyframes (window 6), 230 with a usable ARCore pose, 664
  without; predicted blur median 10.5 px (R-045's pose-only selection: 238 frames, 18.2 px).
- **Command(s):** `GPU_EVERY=120 bash scripts/run_full.sh dataset/scan_009_057ed3beb4fc v9pf -- --pose_free
  --sfm_args "--retrieval 20" --init fmvs --planar 0.2 --blur 0.0222 --pgsr`
- **Goal:** more of the room registered than R-045's 87 frames, at a usable scale.
- **Errors during the run:**
  1. (before the run) select_sharp.py `--pose_free` first attempt: `ValueError: The truth value of an array with more
     than one element is ambiguous` (`if not idx` on a numpy array once the pose filter is skipped) → fixed to
     `len(idx) == 0` (resolved: yes).

  2. 15:4x sfm — 701 of 894 frames registered, in 5 components [234, 234, 150, 63, 20]; the bridge round joined none.
     Components are not time segments: component 0 covers video 13–19, 27–35, 108–130, 154–164, 186–188 s (places
     revisited), so the breaks are between places the images cannot link (blur, plain walls). Kept component: 224
     frames (10 dropped as jumps), Sim3 to ARCore 22 inliers, scale 0.292 (resolved: no).
  3. Diagnosis (agent, 2026-11-15): ARCore lost tracking 7 times (13.4–16.9, 22.6–38.7, 45.4–47.4, 52.1–78.9,
     85.2–110.0, 134.0–155.8, 162.3–186.9 s), and its poses are not consistent across these stretches. They are not
     consistent inside one stretch either: component 0's 82 poses in stretch 5 (110–134 s) span 7.3 m and fit the SfM
     camera centres with a 1.48 m median residual (component 1 vs stretch 0: 12.9 cm over a 0.4 m path). So ARCore can
     neither scale nor join the components of this capture; the low inlier count and R-045's wrong scale come from this.
  4. 16:0x — run stopped by the agent during `prior` (training a 224-frame component at an unreliable scale was not
     worth it); GPU used for SfM connectivity experiments instead (scratchpad `sfm_exp.sh`: A = temporal 30 +
     retrieval 30, B = A's matches with the incremental mapper, C = ALIKED + LightGlue) (resolved: n/a).
  5. 15:44–16:19 SfM experiments on the 894 pose-free keyframes (scratchpad `sfm_exp.sh`, SfM only):
     A (SIFT, `--temporal 30 --retrieval 30`, global mapper): round 0 [237, 234, 150, 65, 24, 20, 3], after the bridge
     round **[409, 234, 65, 24]**; B (A's matches, incremental mapper): [194, 141, 110, 22, 20]; C (`--feature aliked`
     ALIKED + LightGlue, `--temporal 30 --retrieval 30`, global mapper): **one component, 761 / 894** (no bridge needed).
  6. Scale sources checked on C (none reliable for this capture): ARCore Sim3 per tracking stretch gives scales
     0.06–3.3 (stretch 5's ARCore path spans 7.3 m around one doorway); ARCore depth maps: only 17 keyframes within
     40 ms of a map, scale 0.10–0.42 by part of the video; Metric3D: calibrated on rooms with good ARCore scale,
     Metric3D ÷ ARCore scale = 0.83 newRoom, 0.93 roomAttemptSadness2, 0.52 lecture hall (`sfm_scale_check.py` on
     `sparse/0`, 1 / ratio_median vs report.json sim3_scale), so not a usable fallback either.
     **Correction to R-045 error 3:** `ratio_median` is against the raw COLMAP model (`sparse/0`, arbitrary units), so
     6.86 is not a 7x metric error; R-045's Metric3D vs ARCore scales were 0.146 vs 0.207 (~30% apart).
  7. 16:2x export of C (`work_v9pf_sfmC` renamed to `work_v9pf_sfm`; the SIFT model kept as `work_v9pf_sfm_sift`):
     226 of 761 frames dropped as jumps > 30 cm (many of C's frames are placed absurdly: raw extent ~90 km), 535 kept,
     covering the whole video (0–188 s); Sim3 to ARCore 26 inliers, median 5.0 cm, scale 0.558 (unreliable, see 6);
     kept cameras' height spread 2 m (p5–p95), 1% of steps > 3.4 m: some wrong placements remain.
  8. 16:3x continued: `GPU_EVERY=120 bash scripts/run_full.sh dataset/scan_009_057ed3beb4fc v9pf --from export --
     --pose_free --sfm_args "--feature aliked --temporal 30 --retrieval 30" --init fmvs --planar 0.2 --blur 0.0222 --pgsr`
  9. 16:57 layout — same `IndexError` as R-045 (no floor / ceiling: the walk films upper walls, cabinets, AC and
     curtains; the floor is hardly in view). Fixed in `layout.py`: the plan uses all opaque splats when no floor /
     ceiling is found instead of crashing; re-run by hand: completes, 2 walls, no height (resolved: yes). The rest of
     run_full (semantics, mesh, web) not run: not meaningful on this model.
- **Start → end:** 15:37 → 17:0x (select 15:37; SIFT SfM; stopped 15:5x; SfM tests 15:44–16:19; 16:23 → 16:57
  export → ply: export 0.01, prior 3.15, init 4.78, train 25.13, ply 0.93 min)
- **Result:** `dataset/scan_009_057ed3beb4fc/work_v9pf_sfm/gs_v9pf/splat.ply` (534,096 Gaussians); web copy
  `prototype/web-ui/public/splats/scan009_v9pf.spz` (10.1 MB, local), project `scan-009-posefree`. Renders at 8
  training views over the walk (scratchpad `r046_views.jpg`): recognisable but soft, smeared dark cabinet doors (45 s)
  and curtain; top-down (`r046_topdown.jpg`): camera path with long jumps, splats spread over ~9 x 11 m. No held-out
  metrics. Scale unreliable (error 6).
- **Verdict:** inconclusive. Pose-free selection + ALIKED SfM register the whole walk where R-045 got 87 frames, so
  frames without an ARCore pose are usable; but this capture's blur and ARCore drift still leave misplaced cameras and
  no metric scale: record again. Follow-ups: test `--pose_free` and `--feature aliked` on newRoom (does it change a
  good capture?), and a stricter mis-registration filter (reprojection / neighbour consistency, not just 30 cm jumps).

### R-047 · 2026-11-18 · scan_009_057ed3beb4fc: R-046's model with the gyro rotation check (`v9pfg`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 1ccc414 (uncommitted changes: yes: new `gyro_check.py`,
  `sfm_colmap.py --gyro_thr`, `texture_probe.py`, the plan)
- **Dataset:** scan_009_057ed3beb4fc (894 pose-free keyframes of R-046, 188 s); R-046's ALIKED SfM model reused
  (`work_v9pf` and `work_v9pf_sfm` copied to `work_v9pfg` / `work_v9pfg_sfm`, the R-046 folders untouched)
- **Command(s):** `python src/arcore3dgs/run_v8.py --dataset dataset/scan_009_057ed3beb4fc --tag v9pfg --from_stage export
  --pose_free --sfm_args "--feature aliked --temporal 30 --retrieval 30 --gyro_thr 2" --init fmvs --planar 0.2
  --blur 0.0222 --pgsr`
- **Goal:** FEATURELESS_TRACKING_PLAN step 1 (D-080). Before the run, `gyro_check.py` on the same model: newRoom
  (v9e2e SfM, 1,166 frames) pair error median 0.15°, p99 frame score 1.03°, 3 frames over 2°; scan_009 (761 frames)
  pair error median 1.41°, p90 16.9°, 330 frames over 2°, of them 185 of the 226 frames R-046's 30 cm jump filter
  dropped and 144 of the 535 it kept. Does dropping the gyro-flagged frames (before the Sim3 and the jump filter) give
  a continuous camera path and a cleaner model than R-046?
- **Start → end:** 00:2x → 01:06 (false start and init fix included); stage times: export 0.01, prior 2.47, init 3.88,
  train 25.25, ply 0.63 min (total 32.2 from export)
- **Errors during the run:**
  1. 00:2x run_v8 `--from_stage export` is the *nerfstudio* export; sfm_colmap's export (where `--gyro_thr` acts)
     runs inside the `sfm` stage, so the run started training R-046's 535 frames unchanged. Stopped by the agent at
     the prior stage (only this run's python processes). Fix: `sfm_colmap.py --stage export` by hand (below), then
     run_v8 `--from_stage export`. Resolved: yes.
  2. Not an error: `No module named 'triton'` at the nerfstudio export, as in every run on this PC.
  3. 00:32 init (`fast_mvs.py`): `OSError: [WinError 145] The directory is not empty: ...\work_v9pfg_sfm\undist_fast\images`.
     Cause: `cp -r` of R-046's folder copied the `undist_fast/images` directory link as a real folder, which
     `toolpaths.unlink_dir` refuses to remove (by design). Fix: deleted `work_v9pfg_sfm/undist_fast` (the agent's own
     copy), resumed `--from_stage init`. Resolved: yes. Lesson: copy work folders without `undist_fast/`.
  - Prior stage output: 370 frames in 134 s, Metric3D aligned median error 3.6%; `sfm_scale_check`: "PART OF THE
    MODEL SHRUNKEN" (blocks at frame_02280, frame_03707, frame_04153; 96 frames < 0.5x of the median ratio).
- **SfM export with the gyro check** (`sfm_colmap.py --work …/work_v9pfg --out …/work_v9pfg_sfm --feature aliked
  --temporal 30 --retrieval 30 --gyro_thr 2 --stage export`, log `sfm_export_v9pfg.log`): 761 registered, 330 dropped
  by the gyro check (time offset 85 ms), then 61 by the 30 cm jump filter → **370 frames** (R-046: 535). Sim3 29
  inliers of 130 trusted, median 2.4 cm (R-046: 26 of 211, 5.0 cm), scale 0.481 (R-046: 0.558; neither reliable).
  Camera path (SfM units, speed between consecutive keyframes ÷ median): steps > 5× median 21 (R-046: 51), p99
  12.3× (16.1×). Keyframes per 15 s: [49, 31, 62, 21, 5, 33, 10, 37, 44, 40, 14, 5] (R-046: [55, 31, 68, 34, 17,
  35, 20, 55, 59, 64, 49, 22]): 60–75 s and the end are now thin.
- **Result:** `dataset/scan_009_057ed3beb4fc/work_v9pfg_sfm/gs_v9pfg/splat.ply` (562,769 Gaussians).
  - Training-view PSNR on the 367 keyframes both models kept (half res, scratchpad `render_compare.py`): R-046 median
    18.84 dB, R-047 **19.86 dB** (+1.03 dB, better on 78% of frames). Not a held-out test: R-047 trained on 370 frames
    instead of 535, which by itself makes each training view easier to fit.
  - Inside R-046, the 144 frames the gyro flagged fit only slightly worse than the 391 it accepted (median 18.29 vs
    18.81 dB): weak evidence that they were misplaced.
  - Photo | R-046 | R-047 sheet (8 common frames): R-047 sharper on the door at 0 s and the ceiling lamp at 36 s,
    similar on the curtain / AC, worse at 125 s (door into the bathroom: dark smear with a green speck).
  - Top-down: camera path more compact than R-046's but still with long straight jumps; opaque splats still spread
    over ~8 × 12 m (p1–p99), far larger than the room: floaters / misplaced geometry remain.
  - `sfm_scale_check`: part of the model shrunken (3 blocks), the GLOMAP "mini room" problem of OD-11, which a
    rotation check cannot see.
- **Verdict:** inconclusive (slight improvement). The gyro check removes rotation-inconsistent cameras and halves the
  big path jumps, but the remaining errors are position / scale errors with consistent rotation. Next: a position
  check (step 4, or the IMU-bridged position of `fallback.py` as a bound) and the incremental mapper on this capture
  (OD-11). `--gyro_thr` stays off by default.


### R-048 · 2026-11-18 · scan_009_057ed3beb4fc: incremental mapper on R-046's ALIKED matches, with the gyro check (`v9pfm`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 1ccc414 (uncommitted changes: yes: `gyro_check.py`,
  `sfm_colmap.py --gyro_thr`, the plan, R-047 records)
- **Dataset:** scan_009_057ed3beb4fc, R-046's 894 pose-free keyframes (`work_v9pf` copied to `work_v9pfm`) and its
  ALIKED feature / match database (`database.db`, `pairs.txt` copied to `work_v9pfm_sfm`; no re-extraction or
  re-matching)
- **Command(s):** `python src/arcore3dgs/sfm_colmap.py --work …/work_v9pfm --out …/work_v9pfm_sfm --feature aliked
  --temporal 30 --retrieval 30 --mapper mapper --gyro_thr 2 --stage {map, undistort, export}`, then `python
  src/arcore3dgs/run_v8.py --dataset dataset/scan_009_057ed3beb4fc --tag v9pfm --from_stage export --pose_free
  --sfm_args "--feature aliked --temporal 30 --retrieval 30 --mapper mapper --gyro_thr 2" --init fmvs --planar 0.2
  --blur 0.0222 --pgsr` (scratchpad `r048.sh`)
- **Goal:** R-047 left position / scale errors (long path jumps, a shrunken block) that a rotation check cannot see.
  Does COLMAP's incremental mapper (correct but partial on the lecture hall, R-068; OD-11) give a cleaner model of
  scan_009 than GLOMAP (R-046 / R-047)? Compared on frames placed, path jumps, the scale check and renders.
- **Start → end:** 01:13 → 02:27 (stopped by the agent at the prior stage); map round 0 01:13 → ~01:36 (components
  [417, 191, 40, 20, 2]), bridge matching (477 × 84 → 40,068 pairs) → 01:50, map round 1 01:50 → 02:25 (**[684, 3]**),
  undistort + export 02:25 → 02:26
- **Errors during the run:**
  1. 02:26 export: Sim3 to ARCore scale **182.3** from 28 inliers (meaningless), so the 30 cm jump filter, which works in
     metres after the Sim3, dropped 303 frames → 209 left. Not a crash: a design weakness (the jump filter trusts the
     ARCore scale). Training of these 209 frames stopped at the prior stage (only this run's processes).
- **Result:** gyro check on the 684-frame model: pair error median 0.85° (GLOMAP R-046: 1.41°), p90 4.0°, 172 frames
  over 2°. Accelerometer test (`imu_scale.py`, 1 s triplets): scale 0.72 with fitted |g| 1.86 m/s² (should be 9.81);
  per 15 s window scale −0.26 … 78. Like GLOMAP's model, locally inconsistent with the phone's motion.
- **Verdict:** rejected. One large component, but locally wrong; most likely wrong matches between look-alike places
  (repeated cabinet doors, plain walls) in both mappers. Next: reject image pairs whose two-view rotation disagrees
  with the gyro, then map again (R-050).

### R-049 · 2026-11-18 · scan_009_057ed3beb4fc: SfM export only, gyro check + placing unplaced frames (`v9pfp`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC (CPU only, while R-048's mapper ran)
- **Branch / commit:** `docs/featureless-tracking-plan` @ 1ccc414 (uncommitted: `known_rot_pnp.py`,
  `sfm_colmap.py --place_unplaced`)
- **Dataset:** scan_009, R-047's GLOMAP model copied (`sparse`, `undist`, `database.db`, the 761 undistorted images)
  into `work_v9pfp_sfm`; keyframes copied to `work_v9pfp`
- **Command(s):** `python src/arcore3dgs/sfm_colmap.py --work …/work_v9pfp --out …/work_v9pfp_sfm --feature aliked
  --gyro_thr 2 --place_unplaced 4 --stage export`
- **Goal:** FEATURELESS_TRACKING_PLAN step 4 (points part). Before the run, on newRoom (`known_rot_pnp.py`, cut gaps,
  rotation from the gyro, matches subsampled; position error in cm, ok = < 10 cm): 2 s gaps, 3 matches: known rotation
  median 0.8 / p90 4.9 / ok 95% (PnP RANSAC: impossible with 3); 5 matches: 0.8 / 3.0 / 96% (PnP 1.2 / 7.3 / 91%);
  9 s gaps, 5 matches: 1.8 / 12.0 / 88% (PnP 2.7 / 396 / 76%); with all matches PnP is slightly better (0.6 vs 1.2 cm
  at 9 s) because the gyro rotation adds its own error. Question: how many of scan_009's unplaced frames does it place,
  and is the path cleaner?
- **Start → end:** 01:2x → 01:3x (export only, ~1.5 min per attempt)
- **Errors during the run:**
  1. `FileNotFoundError: …\work_v9pfp_sfm\undist\images\frame_00001.jpg`. Cause: R-046's undistorted images are in
     `<sfm>/images`, `undist/images` no longer exists there, and the new code wrote the placed frames' undistorted
     images into `undist/images`. Fix: placed frames are undistorted straight into `<sfm>/images`; the 761 images
     copied into the test folder. Resolved: yes.
- **Result (export):** gyro check dropped 330; **placed 157 of 442** unplaced frames (>= 4 inliers, >= 50% inlier ratio,
  within 15 s of an accepted frame); then the jump filter dropped 112 → 476 frames, of which 90 are newly placed
  (R-047: 370). Path: steps > 5× median speed 40 (R-047: 21, R-046: 51); keyframes per 15 s [48, 34, 68, 26, 16, 34,
  10, 54, 54, 63, 24, 16]. Sim3 26 inliers, scale 0.845 (unreliable).
- **Verdict:** inconclusive, not trained. More of the walk is covered but the path is less clean than R-047: on this
  capture the 3D points the frames are matched to were partly built from misplaced cameras. Next: stricter acceptance
  (more inliers, position bounded by the IMU-bridged motion from the neighbours) and a cleaner base model (R-048).

### R-050 · 2026-11-18 · scan_009_057ed3beb4fc: why SfM fails locally (diagnosis, no training)

- **Who / machine:** Tayyab (agent, night session) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 1ccc414 (uncommitted: `imu_scale.py`, `gyro_pairs.py`)
- **Dataset:** scan_009 (R-046 GLOMAP model, R-048 incremental model, their ALIKED databases)
- **Command(s):** `imu_scale.py` (pre-integrated accelerometer scale, per-window scale in scratchpad `local_scale.py`);
  `gyro_pairs.py dataset/scan_009… work_v9pfm work_v9pfm_sfm --write work_v9pfx_sfm`; short-range-only mapping
  (pairs < 5 s apart, `work_v9pft_sfm`, `sfm_colmap.py --stage map --bridge 0`); 1-s displacement ratio SfM / ARCore
  (scratchpad `comp_check.py`); `fallback.calibrate` (gyro vs ARCore at 30 Hz)
- **Goal:** find why R-046 – R-048 are locally wrong, before choosing a fix.
- **Start → end:** 02:00 → 02:55
- **Errors during the run:** none (findings below).
- **Result:**
  1. Accelerometer scale per 15 s window: newRoom 0.48 – 0.93 (mostly 0.6 – 0.7); scan_009 GLOMAP −4.5 … 24,
     incremental −0.26 … 78. 1-s displacement ratio SfM / ARCore: newRoom spread p90/p10 1.3×; scan_009 ~800 – 1,500×.
  2. Gyro pair test (`gyro_pairs.py`): newRoom rejects 0.2% of 23,834 verified pairs; scan_009 only 0.6% of 12,681.
     Wrong matches between look-alike places are NOT the main cause.
  3. Short-range matches only (< 5 s): 13 components (11 – 127 frames), still inconsistent with ARCore.
  4. ARCore itself on scan_009: gyro vs ARCore angular velocity correlation **0.343** (bedroom 0.994), its own
     keyframe poses fail the accelerometer test (scale 0.014; bedroom 1.01, newRoom 0.94). The IMU data is clean
     (201 Hz, monotonic, |a| 9.84); ARCore barely tracked this room, so ARCore poses are not a usable reference here.
  5. `check_capture.py`: video ↔ pose sync PASS (offset +0.05 s, correlation 0.45), 1.5% dropped video frames.
- **Verdict:** diagnosis. The IMU is the only trustworthy signal on scan_009; image-based SfM (blur 21.7 px median,
  plain / repeated surfaces) gets rotations roughly right (0.85 – 1.4° vs gyro) but positions locally wrong. Next:
  rotations from the gyro + positions from image directions and the accelerometer together (`rot_sfm.py`, R-051).
  Also tried: VGGT (learned poses, plan step 2) code and weights fetched to `C:\Users\tyb\.cache\buildscan` (outside
  the repo), but running downloaded third-party code was blocked by the session's permission check: needs Tayyab's OK.

### R-051 · 2026-11-18 · scan_009_057ed3beb4fc: gyro-rotation + accelerometer SfM (`rot_sfm.py`, `v9pfr`)

- **Who / machine:** Tayyab (agent, night session) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 1ccc414 (uncommitted: `rot_sfm.py`, gyro bias in
  `gyro_check.py`, `Orientation(bg=…)` in `gyro_pairs.py`, `sfm_colmap.py --sim3 none`)
- **Dataset:** scan_009, 894 pose-free keyframes (`work_v9pfm` copied to `work_v9pfr`), R-048's ALIKED database
- **Command(s):** `python src/arcore3dgs/rot_sfm.py dataset/scan_009… …/work_v9pfm …/work_v9pfm_sfm …/work_v9pfr_sfm
  --triangulate_only`; `sfm_colmap.py --work …/work_v9pfr --out …/work_v9pfr_sfm --feature aliked --sim3 none --stage
  {undistort, export}`; `run_v8.py --dataset dataset/scan_009… --tag v9pfr --from_stage export --pose_free --init mono
  --planar 0.2 --blur 0.0222 --pgsr`
- **Goal:** a locally correct camera path for scan_009 from the phone's sensors: rotations from the gyro (bias
  removed, 0.134°/s on this capture), positions from pair directions (fixed rotation, 2-point RANSAC) + the
  pre-integrated accelerometer in one linear system (metric, gravity per 15 s segment), then COLMAP triangulation with
  the poses fixed. Validation on newRoom first (below).
- **Validation on newRoom (trusted SfM model, metric via ARCore 0.668):** gyro bias 0.055°/s; accelerometer-only
  1-s steps 1.16× true (p10–p90 1.01–1.33), |g| 9.79. Development history: homogeneous direction equations collapsed
  the path (steps 0.02 – 0.07× true); fixed-length direction equations fixed it. Final: Sim3 scale 0.936 (1.0 =
  exact), 1-s step ratio median 0.98 (spread p90/p10 7×), position error median 63 cm; after COLMAP BA 71 cm, spread
  5.5×. Much less accurate than normal SfM where normal SfM works (newRoom); meant only for captures where it fails.
- **scan_009 solve:** 6,765 pair directions (dt ≤ 20 s, parallax ≥ 1°) from 12,681 verified pairs; all 894 keyframes
  connected (accelerometer links up to 2 s); direction residual median 2.9°, p90 40°; |g| 9.85; 706 cameras with
  median edge residual < 10°. Triangulation with the poses fixed: **23,508 points, reprojection error median 1.76 px**
  (R-046 GLOMAP model: 9,349 points): the images agree with these poses.
- **Export (`--sim3 none`):** 698 frames (only 8 dropped by the 30 cm jump filter; R-047: 61).
- **Start → end:** 03:27 → 04:41; export 0.01, prior 4.41 (698 frames, Metric3D aligned median error 7.4%), init
  (fast_mvs) 2.19, train 22.78, ply 0.58 min (30.0 from export)
- **Errors during the run:**
  1. Not a crash: **metric scale probably 2 – 3× too large.** Model depth ÷ Metric3D depth per frame median 3.03
     (p10–p90 1.22 – 4.82; on the good rooms Metric3D reads 7 – 17% low, i.e. ~1.1 – 1.2 expected); cameras spread
     7.5 × 7.0 m horizontally and 1.7 m vertically (p5–p95), too large for a bedroom. The accelerometer alone ran 16%
     long on newRoom; with scan_009's weaker image directions the drift is larger. Training continues (it depends on
     consistent poses more than on absolute scale); the scale needs another source (open).
- **Result:** `dataset/scan_009_057ed3beb4fc/work_v9pfr_sfm/gs_v9pfr/splat.ply` (457,058 Gaussians; opaque extent
  p1–p99 22.6 × 31.8 m: the inflated scale). Training-view PSNR on shared keyframes, each model against its own
  undistorted photos (scratchpad `render_compare.py`): vs R-047 on 311 frames 18.38 vs **19.90 dB** (−1.92, better on
  33%); vs R-046 on 440 frames 18.53 vs 18.86 (−0.28). Photo | R-047 | R-051 sheet: R-051 visibly blurrier (curtain,
  door at 0 s, AC unit).
- **Verdict:** rejected. The gyro + accelerometer positions connect the whole walk and the images triangulate with
  them, but they are not accurate enough for sharp splats, and the scale is ~2 – 3× off. R-047 stays the best
  scan_009 model. `rot_sfm.py` kept as an experiment (not in the pipeline).

### R-052 · 2026-11-19 · scan_009_057ed3beb4fc: R-051's gyro + accelerometer poses refined by bundle adjustment (`v9pfb`)

- **Who / machine:** Tayyab (agent, night session, asked: "work on featureless overnight") · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 57db57a
- **Dataset:** scan_009, R-051's triangulated model (`work_v9pfr_sfm/sparse/0`, 706 cameras, 23,508 points) and its
  ALIKED database, copied to `work_v9pfb_sfm`; keyframes `work_v9pfr` copied to `work_v9pfb`
- **Command(s):** (1) `COLMAP bundle_adjuster` on the copy (free BA; kept as `work_v9pfb_sfm/sparse_freeba`, log
  `ba_v9pfb.log`); (2) new `python src/arcore3dgs/prior_ba.py work_v9pfr_sfm/sparse/0 work_v9pfb work_v9pfb_sfm/sparse/0
  --colmap …COLMAP.bat` (defaults: relative rotation sigma 0.1° + 0.1°/s, relative position sigma 0.02 + 30% of the
  step, Huber 2 px; log `prior_ba_v9pfb.log`); checks `gyro_check.py`, `imu_scale.py`; then
  `dataset/scan_009…/r052.sh`: `sfm_colmap.py --work …/work_v9pfb --out …/work_v9pfb_sfm --feature aliked --sim3 none
  --stage {undistort, export}` and `run_v8.py --dataset … --tag v9pfb --from_stage export --pose_free --init mono
  --planar 0.2 --blur 0.0222 --pgsr` (log `run_v9pfb.log`)
- **Goal:** R-051's poses connect the whole walk and the images triangulate with them (1.76 px), but the splats were
  blurrier than R-047: the poses were kept fixed. Does letting the images refine them (starting from the sensor
  solution instead of SfM's own) give sharper splats without falling back into R-046 – R-048's locally wrong path?
  Checked by the gyro agreement, the accelerometer test and training-view PSNR against R-047.
- **Start → end:** 01:33 →
- **Errors during the run:**
  1. 01:33 first free BA: `NO_CONVERGENCE` after 100 iterations (cost 1.03 → 0.886 px); a retry with
     `--BundleAdjustment.max_num_iterations` failed: `unrecognised option` (COLMAP 4.2 calls it
     `--BundleAdjustmentCeres.max_num_iterations`). Redone from R-051 with 1,000 iterations and intrinsics fixed: same
     0.886 px, still NO_CONVERGENCE (flat). Not a failure of the run, see the result.
- **Result so far (01:45):**
  - Free COLMAP BA pulls the rotations away from the gyro: `gyro_check` pair error median 0.27°, p90 3.08°, **106 of 706
    frames over 2°** (R-051 as solved: 0.07° / 0.13°, 2 frames). The images alone drag the path back toward the locally
    wrong SfM solution, so a free BA is not usable here.
  - **`prior_ba.py`** (BA with the gyro / accelerometer solution as soft relative priors): reprojection median
    1.77 → **1.22 px** (p90 2.76 px), 2,945 of 125,228 observations > 4 px dropped after round 1; the relative
    rotations stay within 0.11° (median, p95 0.38°) of the gyro; positions moved median 0.18, p95 0.33 model units;
    path length ×0.968. `gyro_check`: pair error median 0.22°, p90 0.50°, **2 frames over 2°**. 111 s on the 3070.
  - Accelerometer test (`imu_scale.py`, 1 s, frames passing the gyro check), metres per model unit (1.0 = metric, as
    R-051 claims): R-051 0.548 (bootstrap p5–p95 0.21–0.50), prior BA 0.405 (0.05–0.49), free BA 0.111 (0.06–0.36,
    |g| 9.40). All say the model is larger than metric (agrees with R-051's Metric3D ratio 3.0), but the bootstrap
    ranges are wide: no reliable scale.
  - Looser priors change nothing: position sigma 0.05 + 100% or 0.1 + 300% of the step, rotation sigma 0.3 or 1.0°
    (+ same per s): reprojection median 1.21 – 1.22 px every time; the rotation-loose ones drift from the gyro (1.0°:
    p90 1.11°, 5 frames over 2°). The floor is the keypoints (blur), not the priors. Defaults kept.
  - Training 1 (`--init mono`, as R-051's TRAINING entry says; but R-051's log shows `fast_mvs`, so that entry's
    command line is wrong): export 698 frames (8 dropped by the jump filter), prior 4.1, init 0.1, train 22.0, ply 0.7
    min. Kept as `gs_v9pfb_mono`. PSNR (scratchpad `render_compare.py`, training views, half res): vs R-051 on 698
    frames 18.89 → 19.36 (+0.20 median diff); vs R-047 on its 311 frames 19.90 vs 19.36 (−0.73).
  - **Training 2 (`--from_stage init --init fmvs`, same as R-047 / R-051 in practice):** init 2.0 (22,491 points), train
    22.7, ply 0.8 min → `work_v9pfb_sfm/gs_v9pfb/splat.ply`. vs R-051 on 698 frames: median 18.89 → **19.54** (better
    on 65%, +0.49 dB median diff); vs R-047 on the 311 frames R-047 kept: median 19.90 vs 19.25, **mean 19.31 vs 19.30**
    (better on 37%). Not held out; R-047 fits fewer frames. Photo | R-047 | R-052 sheet: R-052 cleaner on the plain
    walls (34 s, 57 s, 109 s) and the bathroom door (125 s, no green / black smear); worse at 0 s (wall lamp missing)
    and 187 s (curtain and AC blurred). 0 s and 187 s show the same wall at the start and end of the walk: the loop
    does not close (rot_sfm only uses pairs < 20 s apart, so drift accumulates over the 3-min walk).
- **End:** 02:51
- **Verdict:** kept as the scan_009 model with the most coverage (698 frames vs 370); quality about equal to R-047
  (better in the middle of the walk, worse where the loop meets). `prior_ba.py` kept. Next: close the loop (R-071).



### R-053 · 2026-11-19 · Layout re-runs on six rooms for the no-roof check (#8), into scratch folders
- **Who / machine:** agent for Umair · this PC (Ubuntu, RTX 4000 Ada). Numbered R-053, not R-041: R-041 … R-051 are
  taken on `origin/master` / Tayyab's branches (OD-12).
- **Branch / commit:** `fix/8-open-ceiling` @ `fc816fb` (no uncommitted changes); a frozen copy of `layout.py` in the agent's
  scratch folder runs, so later edits do not leak in.
- **Dataset:** trained models of scan #1 (`umair`), #2 (`r1106lev`), #3 (`r1112lev`), #7 (`r1118`), #8 (`r1116w9`),
  newRoom (`r1112nr`); nothing in `dataset/` is written.
- **Command(s):** per room `micromamba run -n bs-ns python layout.py --ply <gs>/splat.ply --work <work_sfm> --out
  <scratch>/r053/<room>/layout`; before it, a read-only ceiling-evidence script on the same models (coverage of the
  floor outline, colour, Gaussian count).
- **Goal:** scan #7 (no roof) reports no ceiling and the wall-top height; the five rooms with ceilings keep the
  height, walls and corners of their last layout run.
- **Start → end:** 08:47:39 → 08:56:27 (8.8 min; scan #7 2.4 min, #3 1.3, #8 3.1, newRoom 1.8, #2 and #1 a few s each)
- **Errors during the run:** none (all six exit 0).
- **Result:** ceiling evidence (share of the floor outline under the ceiling plane / colour blue − red / opaque
  Gaussians at the plane): scan #7 **19.6 % / +0.253 / 2,919** → no roof, height = wall top **3.120 m** (was a 3.435 m
  "ceiling"); scan #3 95.6 % / −0.002 / 114,862; scan #8 51.3 % / −0.144 / 243,198; newRoom 63.1 % / −0.031 / 6,254;
  scan #2 47.0 % / −0.051 / 13,498; scan #1 15.8 % / −0.130 / 11,878 (low cover but not sky-coloured, so unchanged).
  The five rooms with a ceiling keep exactly their earlier height, walls, corners and wall lengths (2.525 / 3.161 /
  2.808 / 2.408 / 4.193 m). Outputs `<scratchpad>/r053/<room>/layout/` (not kept).
- **Verdict:** kept: the no-roof rule (#8) changes only the roofless room. Rule defaults (35 % cover, blue − red 0.15)
  are the agent's, from these six rooms; confirm or change (COMPLETION_PLAN Step 4, open for Umair).

### R-054 · 2026-11-19 · scans #7 and #3: layout with #8 / #9 / #10 → semantics → mesh labels → web (tag `r1119a`)
- **Who / machine:** agent for Umair · this PC (Ubuntu, RTX 4000 Ada).
- **Branch / commit:** `feature/9-wall-openings` @ `0a45f89` (stacked on `fix/10-room-closed`, `fix/8-open-ceiling`); no
  uncommitted changes in the pipeline.
- **Dataset:** trained models of scan #7 (`r1118`, R-040) and scan #3 (`r1112lev`, R-035), not retrained. New tag
  `r1119a` inside each run's work folder: `gs_r1119a/splat.ply` and `gs_r1119a/mesh/mesh.ply` are links to the
  originals; the 2D masks `semantic2d_v10` and the mesh are reused. R-040 / R-035 outputs are not touched.
- **Command(s):** the `run_full.sh` stages layout, sem3d, verify, sem3d2, meshlabels (`--clean 0.01 --glb 400000`),
  web, with the same arguments, through `<scratchpad>/r054.sh`; web bundles go to
  `prototype/web-ui/public/scans/<scan>_r1119a/` (gitignored, listed in the Projects tab by D-074).
- **Goal:** scan #7: no roof (#8), its empty doorways / window openings found from the wall gaps (#9), outline
  closed or a warning (#10); scan #3: the 4-walls-3-corners outline is flagged and the triangle floor area
  (32.27 m²) is no longer reported (#10); no false openings in a finished room (#9).
- **Start → end:** 08:57:17 → 09:05:25 (8.1 min; scan #7 08:57:17 → 09:01:06: layout 2.3, sem3d 0.2, verify 0.2, sem3d2 0.2,
  meshlabels 0.9, web 0.1 min; scan #3 09:01:06 → 09:05:25, `gs_r1119a/stages.tsv`)
- **Errors during the run:** none (exit 0).
- **Result:** scan #7: no roof, walls 3.12 m; outline flagged not closed (6 walls, 4 corners), floor area null;
  wall-gap openings: doorway 0.80 m (wall 1, 0.10–2.40 m), window openings 2.10 m (wall 4, 0.40–2.30 m), 0.50 m
  (wall 2, 2.30–3.20 m), 0.30 m (wall 0, 1.90–2.40 m); 4 fixtures, 29 rejected; net wall areas reduced by them;
  check sheet `gs_r1119a/semantic_v10/fixture_check.md`, plan `gs_r1119a/layout/plan.svg|dxf`. Scan #3: outline
  flagged not closed (4 walls, 3 corners), floor area null (was the 32.27 m² triangle), ceiling 2.504 m; **4 false
  "window openings"** in the finished classroom (0.3–0.6 m wide, 1–2 Gaussians seen behind per open cell, against 41 /
  19 for scan #7's doorway / big opening; scan #7's two small ones 1 and 4). Web bundles
  `public/scans/scan_007_e6d4f090f88e_r1119a/`, `scan_003_6de634cbb8b2_r1119a/`.
- **Verdict:** #8 and #10 behave as intended; #9 gave false openings on a finished room → fixed by a view-through
  minimum of 10 Gaussians per open cell (`f0e8bd7`); the `r1119a` bundles predate that fix and are superseded by
  the re-run after R-055.

### R-055 · 2026-11-19 · Layout on six rooms with `--debug`: default vs `--raised_max 1.5 --infer_gap 6` (#9, #10, #11)
- **Who / machine:** agent for Umair · this PC (Ubuntu, RTX 4000 Ada).
- **Branch / commit:** `fix/11-wall-behind-boards` @ `30315b9`; a frozen copy of `layout.py` runs from the scratch folder.
- **Dataset:** trained models of scans #1, #2, #3, #7, #8, newRoom (as R-053); nothing in `dataset/` written.
- **Command(s):** per room `layout.py --ply ... --work ... --out <scratch>/r055/<cfg>/<room>/layout --debug`, with
  cfg `default` and cfg `opts` = `--raised_max 1.5 --infer_gap 6`. Before it: one `--debug` run on scan #7 alone.
- **Goal:** (a) the view-through minimum leaves no openings on finished rooms and keeps scan #7's doorway / big
  window opening; (b) which real walls start > 0.5 m above the floor (would `--raised_max` drop them?); (c) what
  `--infer_gap 6` closes; (d) scan #7's plank faces gone with the options.
- **Start → end:** 09:07:45 → 09:24:41 (16.9 min, 12 layout runs; before it the scan #7 `--debug` run, ~2.5 min)
- **Errors during the run:** none (all exit 0).
- **Result (default):** heights / walls / corners as R-053. Wall-gap openings: scan #7 doorway 0.80 m (41 Gaussians
  behind per open cell) + window opening 2.10 m (19); scan #3 **none** (R-054's four false ones gone); scan #8 doorway
  1.0 m (13), window opening 2.0 m (23), doorway 1.3 m (365); newRoom doorway 0.8 m (24), window opening 0.4 m at
  0.5–0.9 m (17); scans #1 / #2 none. Closed outline: none of the six (#1 / #2 one wall; #3 / #7 / #8 a real gap;
  **newRoom wrongly**: its 0.78 m jog is 16° off its neighbour, no corner by design, ends 0.42 m apart → fixed in
  `8b7f7f2`, checked in R-056).
- **Result (`--raised_max 1.5 --infer_gap 6`):** scan #7: both plank faces dropped (1.06 m from 1.21 m up, 0.57 m from
  0.60 m up) → **4 walls, 4 corners 87.7–89.7°**, the real north wall now meets both neighbours (closed rectangle).
  Scan #8: one surface dropped (0.67 m from 0.58 m up; the slanted 1.88 m "wall" with a 70.6° corner) → **4 walls,
  corners 88.6–89.5°**, 6.03 × 4.48 m. newRoom / #2 / #1: nothing dropped (newRoom's only raised wall is 4.97 m long,
  0.62 m up; its 0.67 m jog starts 0.11 m up). Scan #3: `--infer_gap` infers nothing: the missing corner (gaps
  1.49 / 3.61 m) lies 3 m beyond the last reconstructed floor (z ≈ −7.6 vs −4.43), so the floor check refuses it.
- **Verdict:** view-through minimum kept (no openings on scan #3). `--raised_max 1.5` fixed scans #7 and #8 and
  touched no real wall on six rooms → recommended as default (Umair's decision, #11). `--infer_gap`: no effect on
  these rooms; stays off.

### R-056 · 2026-11-19 · Four rooms: layout → semantics → mesh labels → web → plan with the defaults of 2026-11-19 (tag `r1119b`)
- **Who / machine:** agent for Umair · this PC (Ubuntu, RTX 4000 Ada).
- **Branch / commit:** `fix/11-wall-behind-boards` @ `8b7f7f2` (defaults: no-roof rule, wall-gap openings with the
  view-through minimum, closed-room check with step joins, floor plan; `--raised_max`, `--infer_gap`,
  `--clean_ceiling`, `--square` off).
- **Dataset:** trained models of scans #7 (`r1118`), #3 (`r1112lev`), #8 (`r1116w9`), newRoom (`r1112nr`), not
  retrained; new tag `r1119b` as in R-054 (links to the model and mesh, 2D masks reused).
- **Command(s):** `<scratchpad>/r056.sh`: the `run_full.sh` stages layout, sem3d, verify, sem3d2, meshlabels, web,
  plan, then `fixture_checklist.py --rejected`; bundles in `prototype/web-ui/public/scans/<scan>_r1119b/`.
- **Goal:** final outputs for Umair to check (sheets, plans, web bundles); newRoom's outline closed again (`8b7f7f2`)
  with its floor area; no regressions in the semantics chain.
- **Start → end:** 09:25:07 → 09:40:45 (15.6 min; per room layout 1.8–2.9 min, sem3d / verify / sem3d2 ~0.2 min each,
  meshlabels ~0.9 min, web 0.1 min, plan < 0.1 min; `gs_r1119b/stages.tsv`)
- **Errors during the run:** none (exit 0).
- **Result:** scan #7: no roof, walls 3.12 m, outline open, openings doorway 0.80 m + window opening 2.10 m, 2
  fixtures (both openings). Scan #3: ceiling 2.504 m, outline open (floor area null, was the 32.27 m² triangle),
  **no wall-gap openings**, 18 fixtures (as R-035). Scan #8: ceiling 3.194 m, outline open (21° / 2.31 m gap; floor
  area null, was 21.26 m² from 4 of 5 corners), wall-gap doorways 1.0 m and 1.3 m, 13 fixtures (11 + 2). newRoom:
  **outline closed (step join), floor 29.41 m² (unchanged)**, ceiling 2.822 m, one wall-gap window opening 0.4 m,
  19 fixtures (18 + 1). Each room: `gs_r1119b/layout/plan.svg|dxf|json`, `semantic_v10/fixture_check.md`
  (`--rejected`), web bundle `public/scans/<scan>_r1119b/`.
- **Verdict:** kept as the current outputs for Umair's checks (#21, #24); whether the 5 wall-gap openings are real
  is not known yet.

### R-057 · 2026-11-19 · Four rooms: layout → semantics → mesh labels → web → plan with the D-075 defaults (tag `r1119c`)
- **Who / machine:** agent for Umair · this PC (Ubuntu, RTX 4000 Ada); the `viewer` screen session (~2.3 GB GPU)
  stays open, `run-r1118` is closed.
- **Branch / commit:** `feature/step4-layout` @ `8022277` (no uncommitted changes).
- **Dataset:** trained models of scans #7 (`r1118`), #3 (`r1112lev`), #8 (`r1116w9`), newRoom (`r1112nr`), not
  retrained; new tag `r1119c` as in R-056 (links to the model and mesh, 2D masks reused).
- **Command(s):** `<scratchpad>/r057.sh`: R-056's stages layout, sem3d, verify, sem3d2, meshlabels, web, plan, then
  `fixture_checklist.py --rejected`, with the flags `run_full.sh` passes since D-075: `layout.py --raised_max 1.5
  --infer_gap 6`, `semantic3d.py --floor_win 0.06` (both passes), `mesh_labels.py --clean_ceiling 0.04`,
  `plan_export.py --square`; bundles in `prototype/web-ui/public/scans/<scan>_r1119c/`.
- **Goal:** the five D-075 options together on four rooms, against R-056 (`r1119b`): walls, corners, closed outline,
  floor area, floor tilt, ceiling roughness, plan.svg. Expected from R-055 / #17 / #18: scans #7 and #8 closed with
  4 walls, scan #3 floor tilt ~0.3°, ceilings ~0 cm rough. Any room that gets worse goes to Umair before anything
  else.
- **Start → end:** 15:09:11 → 15:25:53 (16.7 min; per room layout 1.2–2.9 min, sem3d / verify / sem3d2 ~0.2 min each,
  meshlabels 0.9–3.5 min, web 0.1 min, plan < 0.1 min; `gs_r1119c/stages.tsv`)
- **Errors during the run:** none (exit 0). Not an error: with `--square`, `plan_export.py` writes
  `layout/plan_square.json|svg|dxf` and no `plan.svg`; `layout/plan.png` (thumbnail) is still written by `layout.py`.
- **Comparison script:** `<scratchpad>/compare.py` (layout.json, semantic.json, and `mesh.py`'s `shell_flatness` on
  `mesh_clean.ply`: median |deviation| cm, % within 1 cm). Run on `r1119b` first: it gives #18's numbers (scan #8
  ceiling 4.35 cm, newRoom 4.31 cm), so the measure is the same.
- **Result (R-056 `r1119b` → R-057 `r1119c`):**

  | Room | Walls | Corners | Closed | Floor area | Floor tilt | Ceiling rough (cm, % ≤ 1 cm) | Fixtures (rejected) | Wall-gap openings |
  |---|---|---|---|---|---|---|---|---|
  | scan #7 | 6 → **4** | 4 (one 63.5°) → 4 (87.7–89.7°) | no → **yes** | null → **17.99 m²** | 0.98° → 0.18° | no roof | 2 (29) → 3 (29) | doorway 0.8 + window 2.1 → **+ doorway 1.0 m** (wall 2, 0.1–2.4 m, the wall the planks hid) |
  | scan #3 | 4 → 4 | 3 → 3 | no → no | null → null | **1.95° → 0.29°** | 0.02 (89.4) → 0.00 (97.6) | 18 (30) → **20 (28)**: + socket at 0.59 m (45 views, no candidate before), + ceiling fan 3 (rejected before as "away from walls") | none → none |
  | scan #8 | 5 → **4** | 4 (one 70.6°) → 4 (88.6–89.5°) | no → **yes** | null → **26.44 m²** | 0.22° → 0.21° | **4.35 (19.6) → 0.04 (66.6)** | 13 (56) → **10 (58)** | doorways 1.0 + 1.3, window 2.0 → **doorway 1.3 m gone** |
  | newRoom | 5 → 5 | same | yes → yes | 29.41 → 29.41 | 0.25° → 0.24° | **4.31 (22.3) → 0.04 (61.2)** | 19 (49) → 19 (49) | same |

  Scan #3's semantic ceiling height 2.504 → **2.582 m** (floor fit on the lower level, `--floor_win`); `layout.json`
  height unchanged 2.525 m, so the two now differ by 5.7 cm; tape decides (#17, #20). Scan #8 lost **light switch 1
  and power socket 1** (one plate at 1.27 / 1.28 m, 23 / 35 views): they sat on the 1.88 m diagonal surface
  (0.58 m up, 0.67 m tall) that `--raised_max 1.5` dropped across the corner of walls 1 / 0; now 1.52 m from the
  nearest wall, so rejected "small, on a wall". The 1.3 m "doorway" lost with it was on the same surface (0.1–3.2 m,
  365 Gaussians seen through: the space behind the surface is open). Cutting the corner off would make the floor
  about 2.0 m² smaller (triangle of the three points, agent's estimate). `--square` turned walls by 0.02–2.35°
  (largest scan #7 wall 2: 2.35°, scan #8 wall 1: 1.91°). Wall flatness otherwise unchanged except where a wall got
  longer (scan #8 wall 1 0.06 → 1.55 cm, scan #7 wall 2 2.58 → 0.26 cm). Check sheets
  `gs_r1119c/semantic_v10/fixture_check.md` (`--rejected`); bundles `public/scans/<scan>_r1119c/`.
- **Verdict:** kept for scans #7, #3 and newRoom; **scan #8 waits for Umair**: closed rectangle and smooth ceiling,
  but a switch + socket plate lost. Is the diagonal surface in that corner a wall (then `--raised_max` is wrong here)
  or furniture with a plate on it? → **Umair (2026-11-19): furniture / a low board in that corner**, so
  `--raised_max 1.5` is right there and the lost plate was not on a wall; `r1119c` is current for all four rooms and
  the `r1119b` bundles moved to `scans_archive/`.

### R-058 · 2026-11-19 · scan #6 full pipeline, R-023 recipe, D-075 defaults (tag `r1119`)
- **Who / machine:** agent for Umair (Umair's command and go-ahead) · this PC (Ubuntu, RTX 4000 Ada), `screen`
  session `run-r1119`; the `viewer` session (~2.3 GB GPU) stays open.
- **Branch / commit:** `feature/step4-layout` @ `2e7bbb8` (no uncommitted changes in the pipeline)
- **Dataset:** `dataset/scan_006_1e457a214ce1` (Umair, Infinix X6833B, 259.8 s, 7,274 video frames; room not named yet)
- **Command(s):** `scripts/buildscan run 6 r1119 -- --sfm_args "--retrieval 20" --init fmvs --planar 0.2 --blur 0.0222
  --pgsr` (default window 6, like scan #7 at 269 s, R-040)
- **Goal:** first model of scan #6 (#19), with the post-training stages on the D-075 defaults; then gravity tilt,
  layout walls / height / closed outline, fixtures and the check sheet. SfM has to fit in RAM (R-040: 1,160 frames
  ran in 96 min).
- **Start → end:** 15:29:08 → killed 16:14:39 (45.5 min); select 0.6 min (**1159 frames** of 7,274, predicted blur
  median 3.9 px vs 5.0 px over all), SfM: feature extraction, 26,147 ARCore-guided pairs, vocabulary-tree matching,
  `global_mapper` from ~15:40 (12,557,723 observations; global positioning on the CPU, Ceres without CUDA).
- **Errors during the run:**
  1. 16:14:39 sfm (`global_mapper`) — kernel OOM killer: "Out of memory: Killed process 688507 (colmap)
     total-vm:43322560kB, anon-rss:26405116kB" (`journalctl -k`); the allocation that triggered it came from the
     agent's Claude process; VS Code helper processes and every `screen` session of the VS Code scope (`run-r1119`,
     `viewer`) were killed with it; no reboot. `run_full.log` just stops (no "all done", no `stages.tsv`). → cause:
     COLMAP needed ~26.4 GB of the 30 GB; scan #7 passed with 12,684,881 observations (R-040), so this recording is
     not too big by itself: during global positioning the agent ran web-UI work on the same PC (`next dev` servers,
     a `next build`, pytest, uploads to R2; `feature/vercel-deploy`), the `viewer` session was open, and swap was
     3 of 7 GB used. → fix: not resolved; rerun with nothing else heavy on the PC (agent does no builds / dev servers
     during SfM), or fewer frames (`--window 9`, D-073), or more swap (sudo, Umair). Choice is Umair's.
- **Result:** none (stopped in SfM). Work folder `dataset/scan_006_1e457a214ce1/work_r1119_sfm/` (database, partial).
- **Verdict:** failed (OOM in SfM, R-038's failure; the agent's parallel work is the likely tipping point).

### R-059 · 2026-11-19 · scan #6 rerun after R-058's OOM, same recipe, PC kept quiet (tag `r1119b6`)
- **Who / machine:** agent for Umair (Umair chose "same recipe, PC kept quiet" after R-058) · this PC (Ubuntu, RTX
  4000 Ada), `screen` session `run-r1119b6`; no `viewer`, no dev servers; the agent runs nothing heavy (builds, dev
  servers, tests, uploads) until SfM has finished, and logs free RAM every minute to its scratch folder.
- **Branch / commit:** `feature/step4-layout` @ `d6bb0ee` (no uncommitted changes)
- **Dataset:** `dataset/scan_006_1e457a214ce1` (259.8 s, 7,274 video frames)
- **Command(s):** `scripts/buildscan run 6 r1119b6 -- --sfm_args "--retrieval 20" --init fmvs --planar 0.2 --blur 0.0222 --pgsr`
- **Goal:** first model of scan #6 (#19); SfM must pass in RAM like scan #7 (12.68 M observations, R-040). Then
  layout / fixtures / check sheet, publish within the 10 GB cap (D-077).
- **Start → end:** 16:33:50 → 19:37:41 = **183.8 min** ("all done" in `gs_r1119b6/run_full.log`). Stage times (`timing.json`,
  `stages.tsv`): run_v8 162.5 min = select 0.53, SfM 86.07, export 0.01, prior 5.23, init 19.41, train 50.53, ply
  0.73; then layout 1.4, sem2d 17.6, sem3d 0.2, verify 0.2, sem3d2 0.2, mesh 0.3, meshlabels 1.5, web 0.1, plan 0.0 min.
  Inside SfM (`global_mapper.log`, as quoted in R-101): global positioning 2,240.92 s, iterative BA 1,528.52 s,
  retriangulation + refinement 733.86 s, reconstruction 4,535.88 s.
- **Errors during the run:** none (no traceback in `run_full.log`; only timm `FutureWarning`s). SfM passed in RAM with
  the PC kept quiet (R-058's failure did not repeat).
- **Result** (written up 2026-11-23 from the run's files, R-103): `work_r1119b6_sfm/gs_r1119b6/` (`splat.ply`
  506 MB); web bundle `prototype/web-ui/public/scans/scan_006_1e457a214ce1_r1119b6/`, published to R2 on 2026-11-19
  (LOG). SfM (`report.json`): 1,159 / 1,159 frames registered, 585,115 points, ARCore Sim3 174 inliers, median
  4.85 cm, gravity from ARCore (spread 0.70°; a full Sim3 on the same inliers would have tilted it 3.81°). Prior:
  aligned Metric3D median error 1.6 % (raw 15.5 %). **Layout** (`layout/layout.json`): height **3.05 m** (strongest
  horizontal plane above the cameras; wall tops 2.94 m above the floor), **room closed**, no warnings, 7 walls (5.26,
  4.39, 4.01, 2.32, 1.71, 0.98, 0.74 m), 6 corners (89.6, 89.8, 90.0, 83.0, 87.0, 89.3°), one wall-gap doorway 0.90 m
  on wall 2 (0.10–1.70 m, 5,011 Gaussians seen through). **Semantics v10** (`semantic_v10/semantic.json`): floor tilt
  0.21°, ceiling tilt 0.24°, ceiling height 3.076 m (2.6 cm above the layout's), floor area 19.79 m², **11 fixtures**
  (door 1, window 1, light switch 5, power socket 1, ceiling light 1, ceiling fan 1, doorway 1), **84 rejected**
  (62 windows "in a wall, sill ≥ 0.5 m, ≥ 0.3 m wide", 11 sockets "small, on a wall", 4 fans, 3 tube lights, 2
  switches, 1 crop check, 1 ceiling light). Not measured: tape (room height, wall lengths), fixture correctness
  (check sheet: R-103), render quality (no held-out split).
- **Verdict:** kept as the first model of scan #6 (#19); fixtures and dimensions not checked by a person yet.

### R-062 · 2026-11-12 · Training speed-up, phase 1: profiling + exact fixes + blur colour grid once (`fast_t1`)
*Runs R-062 – R-068 were numbered R-029 – R-065 on the unmerged branch (the chat of 2026-11-12 uses those numbers);
renumbered on 2026-11-13 when `origin/master` (which already had R-029 – R-031) was merged into `exp/fast-pipeline`.*
- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `exp/fast-pipeline` @ f33aeaf (uncommitted changes: yes, `geo_splatfacto.py`)
- **Dataset:** newRoomAttemptSadness, the v9e2e work folder (`work_v9e2e_sfm`: same SfM, Metric3D prior, fast-MVS init,
  plane masks, blur motion and 79-frame off-path split as R-020); only training changes.
- **Command(s):** `geo_splatfacto.py --data work_v9e2e_sfm/transforms_fmvs.json --name fast_t1 --iters 15000
  --dash_res_steps 7500 --stop_split_at 7500 --no_eval --prior mono_prior/train_v9e2e.npz --planar_lambda 0.2
  --blur_exposure 0.0222` (R-020's train stage), then `ns-export`, then `eval_offpath.py` against `gs_v9e2e`.
- **Goal:** same quality as R-020's training (PSNR 25.16 / SSIM 0.8247 / sharpness 0.80 / flatness 0.77 cm on the
  79 held-out frames) in less than its 42.5 min.
- **Profiling before the run (torch.profiler, 30-step windows, 01:00 – 01:10):**
  - Low-res steps took 77 ms although rendering at 1/8 resolution costs ~3 ms: 29% of GPU time was `index_select` /
    `index_add_` in nerfstudio's `total_variation_loss` on **all** 1086 per-image bilateral grids (107 MB) every step.
    → `_TotalVariation` (same value and gradient, checked: max gradient difference 5e-12): 50 → 13 ms per call.
    Low-res step 77 → 41 ms.
  - Full-res steps took ~220 ms: the bilateral grid was applied to each motion-blur sub-render (2.8 per step on
    average), and its per-pixel colour affine ran as a batched matmul of 2 M 3×3 matrices (~26 ms per call).
    → elementwise affine (same result, max difference 2e-7; 31.5 → 18.3 ms per call) and, with the blur model,
    the grid applied **once to the averaged render** (the camera's colour processing acts on the light integrated over
    the exposure; not bit-identical to before, hence this run). `--blur_grid_per_sub` restores the old behaviour.
    Full-res step 220 → 160 ms.
- **Start → end:** 01:14 → 01:47 (training 28.2 min; then export + eval). Step times vs R-020 at the same step:
  2k 64 vs 86 ms, 5k 63 vs 98, 8k (full res) 158 vs 233, 11k 135 vs 216, 14k 174 vs 261.
- **Errors during the run:**
  1. 01:08 (profiling, before the run) — `AssertionError` in `lib_bilagrid.py:311` (`len(rgb.shape) == input_ndims`):
     the blur path passes an [H, W, 3] image, splatfacto [1, H, W, 3] → reshape both to [1, 1, H, W, 3]. Resolved.
- **Result:** `work_v9e2e_sfm/gs_fast_t1/` (eval sheets in `eval/`). 79 off-path frames, same eval as R-020:

  | model | splats | PSNR(cf) | SSIM | sharpness | flatness cm | train min |
  |---|---|---|---|---|---|---|
  | v9e2e (R-020) | 619,056 | 25.16 | 0.8247 | 0.80 | 0.77 | 42.5 |
  | fast_t1 | 621,430 | 25.14 | 0.8251 | 0.80 | 0.81 | **28.2** |

  Off-path frames and the 4 room-centre views look the same (same printer-edge smear, same table top). Run-to-run
  noise is not measured, so the 0.02 dB / 0.04 cm differences cannot be told apart from it.
- **Verdict:** kept (proposed) — training −34% (−14.3 min) at equal quality; the TV and colour-affine changes are exact,
  the blur colour-grid change is the only behaviour change.

### R-063 · 2026-11-12 · Speed-up phase 2: photometric-only fast-MVS init (`fast_t2_photo`)
- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `exp/fast-pipeline` @ f33aeaf (uncommitted changes: yes, R-062's + `fast_mvs.py --iters / --photometric / --suffix`)
- **Dataset:** newRoomAttemptSadness, `work_v9e2e_sfm` (as R-062).
- **Command(s):** init variants: `fast_mvs.py --work work_v9e2e_sfm --json transforms.json --out_json transforms_fmvs_it3.json
  --suffix _it3 --iters 3` and `... --suffix _photo --photometric`; then R-062's training on `transforms_fmvs_photo.json`.
- **Goal:** cut the 20 min dense init without losing quality (compared with R-062, same training code).
- **Init variants (PatchMatch time; cloud vs the current `init_fmvs.ply`, 258,364 points):**
  current 5 iterations + geometric pass 20.1 min (in R-020) · 3 iterations 12.1 min, 244,948 points, 94.3% of the
  current points within 2 cm, 96.1% of its points within 2 cm of the current cloud, 99.1% within 5 cm · photometric only
  **7.5 min**, 262,592 points, 93.2% / 90.9% / 99.1%.
- **Start → end:** first attempt 02:16 → stopped at step 8240 (~02:45); restarted 16:45 → 17:20 (training 30.6 min, slowed by R-064 running on the CPU at the same time)
- **Errors during the run:**
  1. ~02:45 training — the run stopped at step 8240 of 15000 with exit code 4 and no Python traceback, at the same moment
     as R-064's COLMAP process (both started from the agent's shell; likely the shell session was ended). Nothing else on
     the PC was affected. → restarted from scratch at 16:45 (partial outputs removed). (resolved: restarted)
- **Result:** `work_v9e2e_sfm/gs_fast_t2_photo/`. 79 off-path frames:

  | model | splats | PSNR(cf) | SSIM | sharpness | flatness cm |
  |---|---|---|---|---|---|
  | v9e2e (R-020) | 619,056 | 25.16 | 0.8247 | 0.80 | 0.77 |
  | fast_t1 (R-062, current init) | 621,430 | 25.14 | 0.8251 | 0.80 | 0.81 |
  | fast_t2_photo (photometric init) | 622,049 | 25.16 | 0.8240 | 0.80 | 0.78 |

  Room-centre and off-path views look the same as v9e2e (no new holes or floaters).
- **Verdict:** kept (proposed) — dense init 20.1 → 7.5 min (−12.6 min) at equal quality. The 3-iteration variant was not trained (slower, no reason to prefer it).

### R-064 · 2026-11-12 · Speed-up phase 2: COLMAP global mapper settings (CPU)
- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `exp/fast-pipeline` @ f33aeaf (no code change; COLMAP options only)
- **Dataset:** newRoomAttemptSadness, a copy of `work_v9e2e_sfm/database.db` (R-020's matches), output in `work_v9e2e_sfm/_mapper_exp/`.
- **Command(s):** `COLMAP global_mapper --database_path db.db --image_path work_v9e2e/images --output_path <variant>`
  with `--GlobalMapper.ba_num_iterations 1` (`ba1`) and with `--GlobalMapper.skip_retriangulation 1` (`noretri`).
- **Goal:** the mapper took 14.3 min in R-020 (global positioning 3.0, bundle adjustment 4.8, retriangulation +
  refinement 6.5; Ceres has no CUDA in this COLMAP build, so all on the CPU). Compare poses (Sim3-aligned camera
  centres in cm, rotations), points and lens parameters with R-020's `sparse/0`.
- **Start → end:** first attempt 02:18 → stopped during `ba1`'s retriangulation (~02:45, see R-063 error 1); restarted 16:45 → end not recorded (finished before 17:28, when R-065 started with its result)
- **Errors during the run:**
  1. ~02:45 — stopped with exit code 4 together with R-063 (no COLMAP error in the log). Restarted at 16:45. (resolved: restarted)
- **Result:** written up in R-065 ("R-064 result", closed 2026-11-23 from that text): two default mapper runs on the same
  matches differ by median 0.48 cm (16 cameras > 10 cm); `skip_retriangulation` 9.4 vs 14.3 min, median 0.90 cm, within that
  spread; `ba_num_iterations 1` 14.2 min, 51 cameras > 10 cm.
- **Verdict:** `skip_retriangulation` kept for R-065, whose recipe was then rejected (the loss may come from it or from the mapper's run-to-run randomness, R-065); `ba_num_iterations 1` rejected.

### R-065 · 2026-11-12 · Fast pipeline end to end (`v10fast`): all kept speed-ups from the raw capture
- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `exp/fast-pipeline` @ f33aeaf (uncommitted changes: yes: R-062 training changes, threaded
  `mono_prior.py`, `fast_mvs.py --photometric`, `sfm_colmap.py --skip_retriangulation`, `run_v8.py --init_args`)
- **Dataset:** newRoomAttemptSadness raw capture (nothing reused), same 79-frame off-path split as R-020
  (`dataset/newRoomAttemptSadness/offpath_test.txt`, a copy of `work_v9e2e_sfm/offpath_test.txt`).
- **Command(s):** `python src/arcore3dgs/run_v8.py --dataset dataset/newRoomAttemptSadness --tag v10fast
  --split dataset/newRoomAttemptSadness/offpath_test.txt --sfm_args "--retrieval 20 --skip_retriangulation"
  --init fmvs --init_args=--photometric --planar 0.2 --blur 0.0222`, then
  `eval_offpath.py --work work_v10fast_sfm --models v10fast=gs_v10fast/splat.ply`.
- **Goal:** R-020 took 96.2 min end to end (select 1.9, SfM 22.4, prior 8.1, init 20.4, train 42.5, export 0.7) for
  PSNR 25.16 / SSIM 0.8247 / sharpness 0.80 / flatness 0.77 cm. Expected here: ~55–65 min at the same quality.
- **R-064 result (mapper settings, used here):** two runs of the **default** mapper on the same matches already differ:
  median camera 0.48 cm, 16 cameras > 10 cm, 4 > 30 cm, 14 rotated > 2° (GLOMAP is not deterministic).
  `skip_retriangulation`: 9.4 vs 14.3 min, median 0.90 cm, 16 / 2 / 9 — within that run-to-run spread; kept.
  `ba_num_iterations 1`: 14.2 min (no faster under CPU load), 51 cameras > 10 cm — rejected.
- **Start → end:** 17:28 → 18:31 (total 61.6 min: select 1.77, SfM 17.58, export 0.01, prior 6.80, init 8.08, CPU wait 0.0, train 26.66, export 0.66)
- **Errors during the run:**
  1. 17:26 start — `run_v8.py: error: argument --init_args: expected one argument`: argparse takes a value that starts
     with `--` and has no space for an option → `--init_args=--photometric`. Resolved (restarted 17:28).
- **Result:** `work_v10fast_sfm/gs_v10fast/` (eval sheets in `eval/`). SfM registered 1157/1166 (9 frames dropped as
  jumps > 30 cm, R-020: 1); all 79 held-out frames present; ARCore alignment median 3.16 cm (R-020 3.11); Sim3 scale
  0.6756 vs 0.6682 in R-020 (1.1% different: the metric-scale issue, STATUS 7.4).

  | model | splats | PSNR(cf) | SSIM | sharpness | flatness cm | total min |
  |---|---|---|---|---|---|---|
  | v9e2e (R-020) | 619,056 | 25.16 | 0.8247 | 0.80 | 0.77 | 96.2 |
  | v10fast | 635,797 | **24.56** | **0.8078** | **0.75** | **0.95** | **61.6** |

  Visibly worse off-path: a floater over the rug (frame 1), more smear at the door frame by the printer (frame 2) and on the
  armchair edge (frame 4).
- **Verdict:** rejected as a recipe. Training (R-062) and the photometric init (R-063) each held quality on R-020's SfM,
  so the loss comes from the SfM stage: `--skip_retriangulation` and/or the mapper's run-to-run randomness (R-064). One
  run cannot separate the two. Next: the same run with the default mapper.

### R-066 · 2026-11-12 · New room `scan_3028a4de8fa0` with the proposed fast recipe (normal SfM + R-062/R-063 speed-ups)
- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `exp/fast-pipeline` @ f33aeaf (uncommitted changes: yes, as R-065)
- **Dataset:** `dataset/scan_3028a4de8fa0` (uploaded from the phone 2026-11-12 18:00 through the server in dry-run mode;
  178 s, 5331 video frames, 389 depth maps). `check_capture.py`: READY TO PROCESS, but a hard capture: exposure 30 ms
  (app-logged), turning median 17.6°/s (p90 36.0), walking 0.39 m/s (newRoom: 12.3°/s, 0.13 m/s), predicted blur median
  24.9 px (> 10 px in 92% of frames), live IQA "bad" 93%, tracking lost 2.2%, 3.1% dropped video frames, no
  camera.csv / anchors.csv (older app build).
- **Command(s):** `python src/arcore3dgs/run_v8.py --dataset dataset/scan_3028a4de8fa0 --tag v10 --sfm_args "--retrieval 20"
  --init fmvs --init_args=--photometric --planar 0.2 --blur 0.030` (all frames train: no held-out split, no
  baseline model of this room).
- **Goal:** end-to-end time of the proposed recipe on a second room (expected ~67 min); a usable model of the new room.
- **Start → end:** 18:47 failed at once; restarted 18:52 → 19:37 (total **48.8 min**: select 1.55, SfM 8.67, export 0.01, prior 4.73, init 4.65, CPU wait 0.33, train 28.27, export 0.59)
- **Errors during the run:**
  1. 18:47 select — `FileNotFoundError: ...scan_3028a4de8fa0\imu.npz` in `select_sharp.py:28`. Cause: `select_sharp.py`
     loaded the gyro cache `imu.npz` directly; it only existed for older datasets because `fallback.py` had made it. A
     fresh capture (and the raw-capture zip shared on 2026-11-12) has none. → `select_sharp.py` now calls
     `imu.extract_imu()` (reads the IMU tracks of `dataset.mp4`, caches `imu.npz`): 35,858 gyro samples over 178.2 s.
     (resolved)
- **Result:** `dataset/scan_3028a4de8fa0/work_v10_sfm/gs_v10/` (570,297 Gaussians, 141 MB). The room is a **tiered lecture
  hall** (stepped seating). SfM: one component, 830 / 842 frames (12 dropped as jumps), 41,996 points, lens k1 0.094 /
  k2 −0.216 (same phone as newRoom); **ARCore alignment only 97 inlier frames** (newRoom ~800), median 4.9 cm: ARCore
  probably re-anchored around the 3.9 s tracking gap, so the metric scale rests on few frames (not checked with a tape).
  Sheets in `views/` (6 *training* frames vs photos: they show fit, not off-path quality; PSNR 23.67 / SSIM 0.804 on
  them) and room-centre views. Training views: seats, desks, curtains, ceiling tiles, AC units sharp; a green floater by
  the window, a smeared wall band behind the seats, a ghosted chair. Room-centre views: poor (the camera-centroid
  "centre" lies among the tiered seats, and the fast walk leaves thin off-path coverage). `layout.py`: 9.27 × 11.58 m,
  height 3.21 m above the lowest floor, one corner 73.6° (layout assumes one floor level: rough for a tiered hall).
- **Verdict:** recipe ran end to end on a second room in 48.8 min with no manual steps after the `imu.npz` fix. Quality
  cannot be compared with the old recipe on this room (no baseline run); the capture itself is hard (25 px median blur).
- **Follow-up 2026-11-12 (Umair/Tayyab viewing the model):** the viewer shows a **"mini room inside the room"**. Diagnosis
  (R-067): part of the SfM model is rebuilt at a smaller scale. Metric3D-to-SfM depth ratio per frame (`mono_prior/stats.json`)
  is ~2.2 up to frame ~3100 but ~0.6 for frames ~3180–3700 and ~4170–4600 (3.5× smaller). ARCore poses are broken
  after frame ~2200 (ARCore path 15–71 m per 60 keyframes), so `--pairs arcore` picked wrong spatial neighbours there,
  those frames were only weakly linked, and GLOMAP's global positioning shrank them. **Verdict changed: rejected (broken SfM).**
  Scale check: a table measured in the viewer (`view.py` measure tool) in the main ("outer") room gives the real table
  length (reported by the user 2026-11-12; value not recorded), so the main model's metric scale is right despite only
  97 ARCore inliers. Metric3D reads ~1.3× short on this room (newRoom: SfM/Metric3D ratio 1.35, here 1.75): not a scale error.

### R-067 · 2026-11-12 · `scan_3028a4de8fa0`: incremental mapper instead of GLOMAP (fix for R-066's mini room)
- **Who / machine:** Tayyab (agent) · RTX 3070 PC (CPU only)
- **Branch / commit:** `exp/fast-pipeline` @ f33aeaf (uncommitted changes: yes, as R-066)
- **Dataset:** `dataset/scan_3028a4de8fa0`, R-066's keyframes and matches (`work_v10_sfm/database.db` copied to
  `work_v10inc_sfm/`)
- **Command(s):** `python src/arcore3dgs/sfm_colmap.py --work dataset/scan_3028a4de8fa0/work_v10 --out
  dataset/scan_3028a4de8fa0/work_v10inc_sfm --mapper mapper --stage map`, then `--stage undistort`, `--stage export`
- **Goal:** one consistently scaled model of the hall (no shrunken sub-model); compare camera path with R-066's.
- **Start → end:** 20:58 → 21:24 (map stage 25.4 min, two mapping rounds)
- **Progress:** started 20:58. Mapping round 0 (12 min): incremental mapper split the frames into 7 components
  [565, 162, 33, 21, 19, 12, 3] of 842: it refuses to join the weakly linked part instead of shrinking it (as GLOMAP did).
  Bridge round 0: 277 frames outside the main component matched against 81 of it (22,437 pairs), mapping round 1 from 21:12.
- **Errors during the run:** none (many Ceres `CHOLMOD warning: Matrix not positive definite` lines in
  `mapper.log` during round 1: a failed LM step that Ceres retries, not a crash)
- **Result:** round 1 components [581, 162, 33, 21, 20, 2] of 842: the bridge round joined only 16 more frames. The
  main component (`sparse/0`, 581 frames) has **no shrunken part**: SfM/Metric3D depth ratio per frame within 0.83–1.44×
  of its median, 0 frames < 0.5× (R-066 model: 175 frames at ~0.38×; newRoom v9e2e control: 0). Check:
  `src/arcore3dgs/sfm_scale_check.py` (per-frame median of SfM depth / Metric3D depth, R-066's `mono_prior`). Missing from it:
  video frames 2640–3875 (162-frame component 2: walking along the side wall past the seat rows, then the front with
  the teacher's desk and screen) and 4182–4734 (front of the room near the desk: white floor and walls, close range,
  blurred). These are the frames GLOMAP shrank into the "mini room": repeated seat rows, plain white surfaces, fast
  motion, and wrong ARCore neighbours give too few correct matches to tie them to the rest.
- **Verdict:** confirms the R-066 diagnosis; incremental mapping gives a correctly scaled model of ~69% of the frames,
  not the whole walk. Next step chosen by Tayyab 2026-11-12: train on the main component (R-068).

### R-068 · 2026-11-12 · `scan_3028a4de8fa0`: rest of the fast recipe on R-067's main SfM component
- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `exp/fast-pipeline` @ f33aeaf (uncommitted changes: yes, as R-066)
- **Dataset:** `dataset/scan_3028a4de8fa0`, SfM = R-067 `work_v10inc_sfm/sparse/0` (581 / 842 keyframes)
- **Command(s):** `python src/arcore3dgs/sfm_colmap.py --work dataset/scan_3028a4de8fa0/work_v10 --out
  dataset/scan_3028a4de8fa0/work_v10inc_sfm --mapper mapper --stage undistort` (and `--stage export`), then
  `python src/arcore3dgs/run_v8.py --dataset dataset/scan_3028a4de8fa0 --tag v10inc --from_stage export --init fmvs
  --init_args=--photometric --planar 0.2 --blur 0.030`
- **Goal:** a model of the hall without R-066's shrunken "mini room" (front of the room expected thin or missing).
- **Start → end:** 21:27 → 22:03 (undistort + SfM export ~3 min; run_v8 35.8 min: export 0.01, prior 3.30, init 3.44, CPU wait 0.00, train 28.43, ply 0.60)
- **Errors during the run:** none
- **Result:** `dataset/scan_3028a4de8fa0/work_v10inc_sfm/gs_v10inc/splat.ply` (158 MB). SfM export: 572 frames (9 more
  dropped as pose jumps), 32,418 points, ARCore alignment 100 inliers, median 6.6 cm. Metric3D/SfM scale per frame: 5 of
  572 frames < 0.5× the median, 2 > 2× (R-066: 175 < 0.5×). Top-down splat density with camera path
  (`gs_v10inc/topdown_vs_R-036.jpg`): R-066 shows a tight camera cluster and a ghost copy of the seat rows in the middle
  of the hall; R-068 shows clean seat rows and no ghost; the right-hand walk (component 2) is missing from the camera
  path, but that side of the hall is still built from the opposite side. Not measured: off-path PSNR (no held-out
  split), table length in the viewer (asked the user to re-measure).
- **Verdict:** mini room gone; kept as the model of this room until a recapture.

### R-069 · 2026-11-14 · roomAttemptSadness2: full v9 + PGSR pipeline → layout → semantics v10 → mesh → web (COMPLETION_PLAN 3.2, 4.2)
- **Who / machine:** Tayyab (agent, overnight session) · RTX 3070 PC
- **Branch / commit:** `exp/overnight-2026-11-14` (from `exp/fast-pipeline` d936e66; uncommitted: `scripts/run_full.sh`
  made to run on Windows Git Bash too)
- **Dataset:** `dataset/roomAttemptSadness2` (realme RMX5111, recorded by 2026-10-09; the second room of the mid report,
  so far only v3 / splatfacto runs R-002, R-004, R-010)
- **Command(s):** first attempt `GPU_EVERY=120 bash scripts/run_full.sh dataset/roomAttemptSadness2 v9pgsr -- --sfm_args "--retrieval 20"
  --init fmvs --planar 0.2 --blur 0.0222 --pgsr` (the R-023 / R-031 recipe; training uses this branch's exact TV-loss
  speed-up and the blur colour grid applied once, R-062; first run of those together with `--pgsr`)
- **Goal:** a v9 model + semantics of the second room (3.2, 4.2), and the first check of the speed-ups with PGSR.
- **Restart (01:42):** `GPU_EVERY=120 bash scripts/run_full.sh dataset/roomAttemptSadness2 v9pgsr8 -- --window 8
  --sfm_args "--retrieval 20" --init fmvs --planar 0.2 --blur 0.0222 --pgsr`
- **Start → end:** 01:30 first attempt (failed 01:39); 01:42 → 03:27 (stopped in sem2d); resumed 05:54 → 06:21
- **Errors during the run:**
  1. 01:39 sfm — `vocab_tree_matcher` exited with status 3221226505 (0xC0000409) right after `matches_importer`; Git Bash
     also printed `child_copy: cygheap read copy failed ... Win32 error 299`. Cause: system RAM exhausted (16 GB PC,
     ~7 GB taken by other programs; the agent was running a `layout.py` test (2.5 GB, stuck) and an MCMC smoke test
     that caches ~6.6 GB of images at the same time; the smoke test also died, `numpy ... _ArrayMemoryError`). Fix: one
     GPU/RAM job at a time. Select had picked 1,381 keyframes (window 6) = ~8.4 GB of cached images in training, more
     than the ~9 GB this PC has free, so the run was restarted at 01:42 as tag `v9pgsr8` with `--window 8`
     (~1,090 frames, like newRoom's 1,165). (resolved by restart)
  2. 03:16–03:27 sem2d — ~12 s per frame (50 of 500 frames in ~10 min; R-025 on newRoom: ~4 s per frame). GPU memory
     7,944 / 8,192 MiB at 100%: the batched tile pass (`exp/fast-pipeline` ddd33e8, all zoomed tiles of a frame in one
     Grounding DINO call) filled the 8 GB card and Windows spilled GPU memory into system RAM. Stopped by the agent at
     03:27 (sem2d killed, run_full.sh ended). Fix: `semantic2d.py --tile_batch` (default 1 = one tile per call, the
     pre-ddd33e8 behaviour). The run continues with `--from sem2d` after the newRoom experiments (scratchpad `queue3.sh`).
- **Progress (v9pgsr8):** select 1,042 keyframes (window 8; predicted blur median 7.0 px over all 8,731 frames).
  SfM 21.3 min: one component, 1,014 / 1,042 registered, 1,000 kept (14 dropped as jumps), 146,818 points; Sim3 to
  ARCore 777 inliers, median 3.3 cm. SfM vs ARCore camera centres: median 3.0 cm up to video frame 5800, 8.0 cm for
  5800–6250, 43 cm (p90 2.6 m) after 6250 (ARCore drifts late in the walk; SfM is the reference there).
  `sfm_scale_check.py`: no shrunken block; one block at 2.2× (frames ~5898–6200) = close-ups of a curtain filling the
  view, where Metric3D reads too near (SfM agrees with ARCore there): this is why the check only flags blocks < 0.5×.
- **Stage times so far:** select 4.5 (first attempt) / not re-timed, SfM 21.3, prior ~6, init 19.1 (PatchMatch 18.7),
  train 36.2 (with PGSR, 15k steps), ply 1.2, layout 5.6 min (2.775 m room height; ceiling candidates 2.78 m weight 1.00
  with 1.7% above, 3.02 m weight 0.26, 2.46 m weight 0.20).
- **Result:** `dataset/roomAttemptSadness2/work_v9pgsr8_sfm/gs_v9pgsr8/` (`splat.ply`, `layout/`, `semantic_v10/`,
  `mesh/`, `stages.tsv`, `sfm_scale_check` not run: the warning was added after this run's prior stage); web bundle
  `prototype/web-ui/public/scans/roomAttemptSadness2_v9pgsr8/` (33 MB, gitignored). Stage times: run_v8 87.7 min
  (select 3.6, SfM 21.3, prior 6.3, init 19.1, train 36.2, ply 1.3), layout 5.6, sem2d 24.6 (resumed run, one tile per
  call, 500 frames), sem3d 0.4, verify 0.3, sem3d2 0.4, mesh 0.3, meshlabels 0.5, web 0.2 min. Layout: 2.775 m
  height. Semantics v10: floor tilt 0.67°, ceiling height 2.819 m, floor area 11.92 m²; **22 fixtures accepted**
  (door 1, window 1, light switch 8, power socket 5, ceiling light 4, tube light 1, lamp 2), 51 rejected. Not
  measured: off-path quality (no held-out split), tape, fixture correctness (no person has checked them; the v10 rules
  were tuned on newRoom).
- **Verdict:** **kept as the v9 model of the second room** (COMPLETION_PLAN 3.2 done for this room; 4.2 needs a person
  to check the 22 fixtures against the room). Not copied to `saved_models/` (Tayyab to decide).

### R-070 · 2026-11-14 · newRoom: MCMC densification at the baseline budget (`mcmc620`)
- **Who / machine:** Tayyab (agent, overnight session) · RTX 3070 PC
- **Branch / commit:** `exp/overnight-2026-11-14` (uncommitted: the `--mcmc_cap` option in `geo_splatfacto.py` until it is tested)
- **Dataset:** newRoomAttemptSadness, `work_v9e2e_sfm` (R-020's SfM, prior, fast-MVS init and off-path split)
- **Command(s):** `train_eval.sh mcmc620 --mcmc_cap 620000` (scratchpad helper = R-062's commands: `geo_splatfacto.py --data work_v9e2e_sfm/transforms_fmvs.json --iters 15000 --dash_res_steps 7500 --stop_split_at 7500 --no_eval --prior mono_prior/train_v9e2e.npz --planar_lambda 0.2 --blur_exposure 0.0222 --mcmc_cap 620000`, `ns-export`, `eval_offpath.py` vs `gs_v9e2e` on the 79 off-path frames)
- **Goal:** gsplat `MCMCStrategy` (3DGS as MCMC, Kheradmand et al. 2024: relocation of dead Gaussians + position noise, opacity / scale regularisers 0.01) instead of splatfacto's split / clone / prune, capped at ~620k Gaussians (v9e2e has 619,056). New `--mcmc_cap` option in `geo_splatfacto.py`. Does it beat R-062 (25.14 / 0.8251) at the same size?
- **Start → end:** 03:27 → 04:03 (train 35.0 min)
- **Errors during the run:** none
- **Result:** `work_v9e2e_sfm/gs_mcmc620/` (eval sheets in `eval/`). MCMC grew from the 258k-point init by 5% per 100
  steps as expected (e.g. step 900: 15,352 relocated, 14,954 added, 314,042 total); the exported `splat.ply` has
  402,989 Gaussians (why fewer than the cap was not investigated). Off-path, 79 frames: **PSNR(cf) 24.65 / SSIM 0.8216 /
  sharpness 0.64 / flatness 0.98 cm** vs v9e2e 25.16 / 0.8247 / 0.80 / 0.77 and R-062 25.14 / 0.8251 / 0.80 / 0.81.
  Full-resolution steps ~209 ms (R-062 ~160 ms). Crops: printer edges, plant leaves and floor grain visibly softer.
- **Verdict:** **rejected** (one setting). Possible reasons, not tested: relocation stops at step 7,500 (half of
  training; gsplat's default keeps it to 25k of 30k), interaction with the DashGaussian low-resolution phase and the
  depth / normal priors, the opacity regulariser pushing opacities down.

### R-071 · 2026-11-19 · scan_009_057ed3beb4fc: loop closure: gyro bias from far-apart image pairs, rot_sfm with all pairs, prior BA (`v9pfl`)

- **Who / machine:** Tayyab (agent, night session) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 57db57a (uncommitted: `prior_ba.py`, `gyro_loop_bias.py`,
  `rot_sfm.py --bg_json`)
- **Dataset:** scan_009, 894 pose-free keyframes (`work_v9pfm` copied to `work_v9pfl`), R-048's ALIKED database and
  calibration model (`work_v9pfm_sfm`)
- **Command(s):** `python src/arcore3dgs/gyro_loop_bias.py dataset/scan_009… …/work_v9pfm …/work_v9pfm_sfm --out
  …/gyro_loop_bias.json` (also `--linear`); `python src/arcore3dgs/rot_sfm.py dataset/scan_009… …/work_v9pfl
  …/work_v9pfm_sfm …/work_v9pfl_sfm --max_dt 300 --bg_json …/gyro_loop_bias.json --triangulate_only`; `prior_ba.py`
  (defaults); `sfm_colmap.py --sim3 none --stage {undistort, export}`; `run_v8.py --tag v9pfl --from_stage export
  --pose_free --init fmvs --planar 0.2 --blur 0.0222 --pgsr`
- **Goal:** R-052 does not close the loop: the start (0 s) and end (187 s) views of the same wall disagree. Check
  (scratchpad `loop_rot2.py`): each verified image pair's own rotation (5-point, essential matrix) against the gyro
  chain. Pairs < 5 s apart: 3.3° median (the noise of 5-point on these blurred images); pairs > 120 s apart: 14.7°
  median, all with nearly the same world error vector (yaw −14.2°, MAD under 2°): a **heading drift of the gyro**, i.e.
  the bias from `gyro_check` (fitted against the locally wrong SfM model) is off by ~0.08°/s. Fit the bias from all
  pairs, then let rot_sfm use far-apart pairs too (it used dt ≤ 20 s), so the walk closes on itself.
- **Start → end:** 02:55 → 03:50 (rot_sfm ~17 min, prior BA 1.7 min, export 03:16, prior 4.0, init 3.2, train 22.5,
  ply 0.5 min, done 03:47)
- **Errors during the run:** none.
- **Result:** `gyro_loop_bias.py`: 6,036 pairs with a 5-point rotation (4.6 min, cached in
  `work_v9pfm_sfm/five_point_pairs.npz`). Median residual per time gap, before → after (constant bias, Cauchy loss
  3°): 0–5 s 2.97 → 2.96°; 5–20 s 5.94 → 5.92°; 20–60 s 11.17 → 9.86°; 60–120 s 8.85 → 6.64°; **> 120 s 14.64 →
  3.52°**. Bias (deg/s, IMU frame) [−0.009, 0.088, −0.101] → [−0.032, 0.006, −0.090]. A bias linear in time gives the
  same (> 120 s: 3.54°), so the constant one is used. The 20–60 s pairs that still disagree (316, median 9.9°) are
  likely look-alike matches (not checked).
  - `rot_sfm.py --max_dt 300 --bg_json` (log `rot_sfm_v9pfl.log`): bias 0.095°/s removed; **9,015 pair directions**
    (R-051: 6,765 with dt ≤ 20 s); all 894 keyframes connected; direction residual median 3.47°, p90 39.2° after 15
    iterations; 698 cameras with median edge residual < 10°; triangulation (poses fixed) 23,490 points.
  - `prior_ba.py` (log `prior_ba_v9pfl.log`): 138,270 observations (R-052: 125,228: the far-apart pairs now share
    tracks), reprojection median 1.88 → **1.27 px** (p90 2.81); relative rotation vs the gyro prior median 0.10°,
    p95 0.33°. `gyro_check`: pair error median 0.19°, p90 0.47°, 1 frame over 2°.
  - **Loop check** (5-point rotation of each verified pair vs the model, scratchpad `loop_rot2.py`), median error,
    R-052 → R-071: pairs > 120 s apart **15.6° → 3.5°** (world error vector [0.4, −15.2, 1.4]° → [−0.2, −0.9, 0.3]°:
    the heading drift is gone); 60–120 s 8.6 → 7.4°; 20–60 s 11.8 → 9.5°; 0–5 s 3.2 → 3.2° (noise floor);
    5–20 s 7.8 → 13.6° on 53 pairs (worse; not explained yet).
  - Export: 680 frames (jump filter dropped 18). `sfm_scale_check`: ratio median 2.25 model units per Metric3D metre,
    **verdict "ok"**: the first scan_009 model without a shrunken block (R-046 – R-052 all "PART OF THE MODEL
    SHRUNKEN").
  - Points seen after 165 s that are also seen before 40 s (same wall at the start and end of the walk): **3,625 of
    5,603** (R-052: 115 of 2,268). Per 15-s window, every stretch reprojects at 0.75 – 1.33 px median per camera, but
    45 – 60 s and 90 – 105 s have a median of 0 and 3 3D points per camera: those cameras rest on the gyro +
    accelerometer only.
  - `→ work_v9pfl_sfm/gs_v9pfl/splat.ply`. Training-view PSNR (half res, scratchpad `render_compare.py`): vs R-047 on
    the 303 frames both kept: median 19.95 vs 19.08, mean 19.49 vs 19.32, better on 45%; vs R-052 on 625 frames:
    19.71 vs 19.70 (equal). Photo | R-047 | R-071 sheet: the start (0 s: wall lamp and door) now as sharp as R-047 (R-052
    lost the lamp); 45 s (wardrobe door) and 125 s (bathroom door) cleaner than R-047; 32 s, 95 s (door), 140 s and 187 s
    (curtain / AC) smeared. Not held out.
  - Scale (metres per model unit, none reliable): accelerometer (`imu_scale.py`) 0.368 at 1 s (bootstrap 0.16 – 0.48),
    0.477 at 2 s (0.25 – 0.61); Metric3D 1 / 2.25 = 0.44 (Metric3D read 7 – 17% low on the good rooms, so ~0.47 –
    0.53); `layout.py` room height 4.67 units → 0.56 – 0.64 if the ceiling is 2.6 – 3.0 m (not measured). The
    model is about 2× too large; no scale applied.
  - `layout.py` (`work_v9pfl_sfm/layout/`): 6 walls, corners at 40°, 73° and 45°: the room is not recovered as a
    clean rectangle (floaters and the partly IMU-only stretches), so the layout is not usable for measurements yet.
- **Verdict:** kept: **the most complete and consistent scan_009 model so far** (680 frames, loop closed, scale check
  ok), training-view quality about equal to R-047 (370 frames). Scale still unknown. `gyro_loop_bias.py` +
  `rot_sfm.py --bg_json --max_dt 300` + `prior_ba.py` is the recipe for captures where SfM fails.

### R-072 · 2026-11-19 · newRoomAttemptSadness: validation of the R-071 recipe against a trusted SfM path (no training)

- **Who / machine:** Tayyab (agent, night session) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 57db57a (uncommitted: `prior_ba.py`, `gyro_loop_bias.py`,
  `rot_sfm.py --bg_json`)
- **Dataset:** newRoomAttemptSadness, keyframes `work_v9e2e`, trusted model `work_v9e2e_sfm/sparse/0` (normal SfM,
  metric via the ARCore Sim3 0.668 m per unit)
- **Command(s):** `dataset/newRoomAttemptSadness/r054.sh` (log `r054.log`): `gyro_loop_bias.py`; `rot_sfm.py
  --triangulate_only` (dt ≤ 20 s, R-051 setting; pair directions from the cache in `work_rotsfm_vio`) →
  `work_rotsfm_tri`; `rot_sfm.py --max_dt 300 --bg_json … --triangulate_only` → `work_rotsfm_loop`; `prior_ba.py` on
  both (`sparse_pba`); evaluation scratchpad `eval_rot.py` (Sim3 to the trusted path, position error in metres)
- **Goal:** how much do the R-071 steps (bias from far-apart pairs, far-apart pairs in rot_sfm, BA with sensor priors)
  improve the camera path where the truth is known?
- **Start → end:** 03:50 → 04:24 (bias fit 5.0 min, rot_sfm 3.3 + 9.4 min, prior BA 7.7 + 7.0 min)
- **Errors during the run:** none.
- **Result:**
  - Bias fit: 15,242 pairs; correction small on this capture ([−0.033, 0.021, −0.038] → [−0.026, 0.017, −0.035]
    deg/s); pairs > 120 s apart 1.49 → 1.19° median (scan_009: 14.6 → 3.5°). The 5-point noise is much lower here
    (0–5 s pairs 0.61°; scan_009 2.97°).
  - Position error vs the trusted path (Sim3 fitted, median / p90), 1-s step ratio spread p90/p10, Sim3 scale (1.0 =
    exactly metric):

    | Camera path | Frames | Median | p90 | Step spread | Scale |
    |---|---|---|---|---|---|
    | rot_sfm, pairs ≤ 20 s, poses fixed (R-051 setting) | 1,075 | 72.2 cm | 166.0 cm | 5.16× | 0.684 |
    | same + `prior_ba.py` | 1,075 | 62.3 cm | 153.8 cm | 3.00× | 0.679 |
    | rot_sfm, all pairs + loop bias, poses fixed | 1,022 | 55.2 cm | 101.9 cm | 5.02× | 0.918 |
    | **same + `prior_ba.py` (R-071 recipe)** | 1,022 | **31.1 cm** | **68.4 cm** | **1.89×** | 0.893 |

    `prior_ba.py` reprojection median 0.67 / 0.66 px. R-051's validation recorded Sim3 scale 0.936 and 63 cm for the
    first row; today's re-run gives 0.684 and 72 cm (same code path except the bias / cache; not explained).
- **Verdict:** the R-071 recipe more than halves the position error of the sensor-based path (72 → 31 cm median) and
  makes the steps far more regular, but it is still much worse than normal SfM where normal SfM works (the trusted
  path). Use only for captures where SfM fails. One capture only; tuned settings are the defaults.

### R-073 · 2026-11-19 · newRoomAttemptSadness: video point tracks added to the R-071 recipe (no training)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 45de8b5 (uncommitted: new `src/arcore3dgs/video_tracks.py`)
- **Dataset:** newRoomAttemptSadness, keyframes `work_v9e2e`, input model `work_rotsfm_loop/sparse/0` (R-072's
  rot_sfm with loop bias, before prior BA); trusted path `work_v9e2e_sfm/sparse/0` (0.668 m per unit)
- **Command(s):** `dataset/newRoomAttemptSadness/r073.sh` (log `r073.log`): `video_tracks.py` → `work_rotsfm_loop/
  sparse_vt`; `prior_ba.py` → `sparse_vt_pba`; scratchpad `eval_rot.py` against the trusted path, next to R-072's
  `sparse_pba` (31.1 cm median)
- **Goal:** FEATURELESS_TRACKING_PLAN §10 technique 1: do KLT tracks through every video frame lower the position
  error of the sensor-based path? Must be checked here before scan_009.
- **Start → end:** 23:00 → 23:12 (tracking 100 s for 7,177 video frames; RANSAC + triangulation ~1.5 min; prior BA
  593 s; eval 10 s)
- **Errors during the run:** none. Before it: seeking in the mp4 (`CAP_PROP_POS_FRAMES`) is not frame-exact (keyframe
  vs sought frame mean difference 14 – 48 grey levels); decoding in order matches `video_index` exactly (0.12 – 0.19).
  `video_tracks.py` decodes in order.
- **Result:**
  - Tracks: 305,892 started (≤ 300 new corners per keyframe, half resolution, CLAHE, forward-backward < 0.7 px);
    994,328 keyframe observations; rotation-fixed RANSAC rejected 40,954 of 688,431 tested pair observations (5.9%).
    Triangulated 47,240 new points (308,429 observations); rejected: 168,196 seen in one keyframe only, 72,843 parallax
    < 1°, 17,023 reprojection > 10 px, 590 behind a camera.
  - 3D observations per image: median 370 → 682; images with < 20: 94 → 74; < 50: 149 → 106.
  - `prior_ba.py`: 858,595 observations; reprojection median 0.73 px (p90 1.85); position change median 0.288 units.
  - Against the trusted path (Sim3 fitted): R-072's `sparse_pba` 31.1 cm median / 68.4 cm p90 / step spread 1.89×;
    **with video tracks 37.5 / 74.2 cm / 2.24×** (scale 0.901).
- **Verdict:** rejected as is: more local observations made the path slightly worse. newRoom already had 370 points
  per frame and fits them at 0.73 px, so its 31 cm error is not missing matches but a smooth bend of the whole path.
  Suspected cause: the relative position priors (`--s_t1 0.3` of the sensor step) hold the path near the noisy sensor
  solution. Checked next in R-074. One capture only; scan_009 not run.

### R-074 · 2026-11-19 · newRoomAttemptSadness: prior BA with loose position priors (no training)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 45de8b5 (uncommitted: `video_tracks.py`)
- **Dataset:** as R-073 (input `work_rotsfm_loop/sparse/0` and R-073's `sparse_vt`)
- **Command(s):** `dataset/newRoomAttemptSadness/r074.sh` (log `r074.log`): `prior_ba.py --s_t0 0.2 --s_t1 3.0
  --iters 60` (position priors 10× looser) on both models; scratchpad `eval_rot.py`
- **Goal:** is R-072's 31 cm error held in place by the sensor position priors? If yes, loosening them moves the path
  toward the trusted one, and the video tracks may help after all.
- **Start → end:** 23:12 → 23:40 (820 s + 836 s; eval 15 s)
- **Errors during the run:** none. The log filter dropped the per-iteration lines, so whether 60 iterations were all
  used is not known (round 1 took ~580 s, consistent with all 60).
- **Result:** against the trusted path, median / p90 / step spread:

  | Model | Default priors (R-072 / R-073) | Loose priors (`--s_t0 0.2 --s_t1 3.0`) |
  |---|---|---|
  | rot_sfm with loop bias | 31.1 / 68.4 cm / 1.89× | **21.9 / 48.3 cm / 1.63×** (scale 0.912) |
  | same + video tracks | 37.5 / 74.2 cm / 2.24× | 22.9 / 50.4 cm / 1.71× |

  Reprojection 0.66 / 0.73 px; relative rotation vs the gyro prior still 0.09 – 0.11° median.
- **Verdict:** the position priors were holding the path near the noisy sensor solution: loosening them cuts the error
  by 30%. The video tracks still add nothing on newRoom (it is not short of matches). Next: priors almost off and more
  iterations (R-075).

### R-075 · 2026-11-19 · newRoomAttemptSadness: prior BA with position priors nearly off (no training)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 45de8b5 (uncommitted: `video_tracks.py`)
- **Dataset:** as R-074, input `work_rotsfm_loop/sparse/0` only
- **Command(s):** `dataset/newRoomAttemptSadness/r075.sh` (log `r075.log`, iterations kept): `prior_ba.py --s_t0 2
  --s_t1 30 --iters 150` → `sparse_pba_free_t`; scratchpad `eval_rot.py`
- **Goal:** how far do the images alone (rotations still tied to the gyro) move the path toward the trusted one, and
  does the solver stop by convergence or by the iteration limit?
- **Start → end:** 2026-11-19 23:41 → 2026-11-20 00:01 (round 1: 142 iterations, 982 s; round 2: 13, 186 s)
- **Errors during the run:** none.
- **Result:** round 1 cost 797,683 → 333,113 (iteration 100: 333,202; 140: 333,113: still falling slowly, a flat
  valley, so not fully converged); reprojection 0.66 px median after round 2; rotations stay with the gyro (relative
  rotation vs prior 0.097° median); position change median 0.581 units. Against the trusted path: **14.8 cm median,
  35.9 cm p90**, step spread 1.65×, Sim3 scale 0.946 (R-074 loose: 21.9 / 48.3; R-072: 31.1 / 68.4).
- **Verdict:** on a capture with enough matches the images alone (rotation tied to the gyro) bring the sensor path to
  ~15 cm; the default position priors (`--s_t1 0.3`) were the main limit of the R-071 recipe. Not yet tested on
  scan_009, where two stretches have no image points and only the priors hold the cameras: there the video tracks
  (R-073) should take over. One capture only.

### R-076 · 2026-11-20 · scan_009_057ed3beb4fc: video tracks + prior BA with looser position priors (no training)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 45de8b5 (uncommitted: `video_tracks.py`)
- **Dataset:** scan_009, keyframes `work_v9pfl`, input `work_v9pfl_sfm/sparse_tri` (R-071's rot_sfm model before
  prior BA: 698 cameras, 23,490 points, 138,270 observations)
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r076.sh` (log `r076.log`): `video_tracks.py` → `sparse_vt`;
  `prior_ba.py` on `sparse_vt` with default priors (`sparse_vt_pba`), `--s_t0 0.2 --s_t1 3` (`sparse_vt_pba_loose`),
  `--s_t0 2 --s_t1 30 --iters 150` (`sparse_vt_pba_free`), and on `sparse_tri` with `--s_t0 0.2 --s_t1 3`
  (`sparse_pba_loose`); scratchpad `loop_rot2.py` (start / end rotation check) and `cam_reproj.py` (points per camera)
- **Goal:** R-073 – R-075 on scan_009: do the video tracks fill the two stretches without image points
  (45 – 60 s, 90 – 105 s), and can the position priors be loosened there without the cameras floating?
- **Start → end:** 00:02 → 00:12 (tracking 57 s; prior BA 97 / 100 / 207 / 84 s)
- **Errors during the run:** none.
- **Result:** tracks: 209,330 started, 320,229 keyframe observations, 13,610 of 110,772 tested rejected by the
  rotation RANSAC; only 6,398 triangulated (174,624 reach one keyframe only, 24,225 parallax < 1°); 3D observations per
  image median 56 → 82, images < 20: 244 → 206. Per model (scratchpad `stretch_stats.py`; cameras with < 10 3D points;
  fastest step / median step):

  | Model | All 698 cams: < 10 pts, max step | 45 – 60 s (50 cams): pts median, < 10 | 90 – 105 s (45 cams): pts median, < 10 |
  |---|---|---|---|
  | R-071 `sparse/0` | 202, 8.7× | 0, 43 | 3, 29 |
  | tracks + default priors | 173, 9.1× | 0, 37 | 4, 28 |
  | tracks + loose (`0.2 / 3`) | 173, 10.2× | 0, 37 | 4, 28 |
  | tracks + nearly off (`2 / 30`, 150 it) | 173, **69.1×** | 0, 37 | 4, 28 |
  | no tracks + loose | 201, 10.5× | 0, 43 | 3, 29 |

  Per-stage count (`--debug_window`) for tracks starting in the window: 45 – 60 s: 15,000 started → 1,286 reach a
  second keyframe → 875 pass the RANSAC → **95 triangulated**; 90 – 105 s: 13,500 → 2,009 → 1,630 → **6**;
  120 – 140 s (has matches): 21,000 → 4,721 → 3,726 → 1,029. Keyframes 0.20 s apart (median) in all three.
- **Verdict:** the tracks survive and agree with the gyro in the empty stretches but are lost at triangulation with
  the current (wrong) positions there. With the position priors nearly off the path jumps (69× max step): on scan_009
  the priors are what holds the empty stretches. Not trained. Next: give the tracks to `rot_sfm.py` as directions
  (R-077).

### R-077 · 2026-11-20 · scan_009_057ed3beb4fc: video-track pair directions into rot_sfm (`v9pfv`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 45de8b5 (uncommitted: `video_tracks.py --pairs_out`,
  `rot_sfm.py --extra_pairs / --extra_w`)
- **Dataset:** scan_009, keyframes `work_v9pfl`, calibration `work_v9pfm_sfm` (as R-071), tracks on R-071's
  `sparse_tri` (698 cameras)
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r077.sh` (log `r077.log`): `video_tracks.py … --pairs_out
  work_v9pfv_sfm/vt_pairs.npz`; R-071's pair-direction cache copied; `rot_sfm.py … work_v9pfv_sfm --max_dt 300
  --bg_json gyro_loop_bias.json --triangulate_only --extra_pairs vt_pairs.npz`; `prior_ba.py` (defaults) →
  `work_v9pfv_sfm/sparse_pba`; scratchpad `stretch_stats.py` against R-071's `sparse/0`
- **Goal:** R-076 showed the tracks in the empty stretches pass the gyro check (875 at 45 – 60 s, 1,630 at 90 – 105 s)
  but cannot be triangulated with the wrong positions there (95 and 6 points). With the rotation fixed they give the
  direction of travel between keyframes directly, which is what `rot_sfm.py` solves positions from.
- **Start → end:** 00:17 → 00:22 (tracking 62 s; rot_sfm 2.3 min; prior BA 84 s)
- **Errors during the run:** none.
- **Result:** `vt_pairs.npz`: 4,124 keyframe pairs, median 27 correspondences, 2,688 with ≥ 15. `rot_sfm.py`: 9,015
  image directions (R-071's cache) + **1,321 from tracks**; all 894 keyframes connected; **641 kept** with median edge
  residual < 10° (R-071: 698). After `prior_ba.py`: reprojection 1.27 px; 45 – 60 s: 36 cameras (R-071: 50), 3D points
  median 0, 28 with < 10; 90 – 105 s: 37 cameras (45), median 7, 21 with < 10; max step 9.6× median (R-071 8.7×).
- **Verdict:** rejected as is: the track directions disagree with the rest of the path often enough that more cameras
  fail the 10° consistency test, and the empty stretches lose cameras instead of gaining points. Not looked into yet:
  whether the track directions are noisy (short 0.2 s baselines, parallax near the 1° limit) or the sensor path is
  wrong there (then the 10° test drops the right cameras). Not trained. Paused here at Tayyab's request. **Answered in
  R-078 (side check): the path is wrong there, the tracks are accurate.**

### R-078 · 2026-11-20 · Adaptive position priors (`prior_ba.py --adapt_n`), newRoom + scan_009

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 45de8b5 (uncommitted: `prior_ba.py --adapt_n / --loose_t0 /
  --loose_t1`, plus the R-076/R-077 tools)
- **Dataset:** newRoomAttemptSadness (`work_rotsfm_loop/sparse/0`, truth `work_v9e2e_sfm`, as R-075) and scan_009
  (R-071's `work_v9pfl_sfm/sparse_tri`)
- **Command(s):** `dataset/newRoomAttemptSadness/r078.sh` and `dataset/scan_009_057ed3beb4fc/r078.sh` (logs
  `r078.log`): `prior_ba.py … --adapt_n 150 --loose_t0 2 --loose_t1 30 --iters 150` (tight end = defaults
  0.02 / 0.3); newRoom scored with scratchpad `eval_rot.py`, scan_009 with `stretch_stats.py` against R-071's `sparse/0`
- **Goal:** R-075 showed the position priors limit newRoom (31.1 → 14.8 cm with priors nearly off), R-076 that scan_009
  needs them in its empty stretches (path jumps without). Support per camera (3D observations) before the run: newRoom
  median 370, 122 of 1,022 under 30; scan_009 median 56, 277 of 698 under 30. A prior strength that follows the
  support should keep both gains.
- **Start → end:** 02:02 → 02:23 (newRoom BA 18.5 min for 2 × 150 iterations; scan_009 BA 2.8 min)
- **Errors during the run:** none.
- **Result:** newRoom: 704 of 1,021 pairs fully loose, 95 tight; reprojection 0.66 px. Against the truth
  (`eval_rot.py`): **16.2 cm median, p90 29.6 cm**, Sim3 scale 0.941 (R-075 priors nearly off: 14.8 / 35.9; R-074
  loose: 21.9 / 48.3; R-071 recipe: 31.1 / 68.4). scan_009: 192 of 697 pairs fully loose, 247 tight; reprojection
  1.27 px; path as smooth as R-071 (max step 9.2× median, R-071 8.7×, R-076 priors off 69×); cameras moved median 0.010
  units against R-071; 45 – 60 s and 90 – 105 s unchanged (3D points median 0 and 3, a BA adds no points).
- **Verdict:** kept as the BA recipe: on newRoom it keeps most of the R-075 gain (median 16.2 vs 14.8 cm) with a
  better p90 (29.6 vs 35.9 cm), and on scan_009 it does not make the path jump. Not measured: whether scan_009's
  textured parts got more accurate (no truth for scan_009). Tuned on these two scans only (`adapt_n` 150 not swept).
- **Side check (same day, CPU, scratchpad `track_dir_check.py`):** the R-077 track directions against R-071's path
  (`sparse/0`), 1,254 pairs with ≥ 15 inliers and ≥ 1° parallax. Pairs whose cameras have ≥ 50 3D observations:
  angle median 2.4 – 2.9°, about 90 % under 10°; with only 1 – 2° parallax still 3.6°. 45 – 60 s: 23 pairs, median
  46.9°, 43 % reversed; 90 – 105 s: 10 pairs, median 72.9°. So the tracks are accurate and the sensor-held path in the
  empty stretches is wrong: R-077's 10° test removed the right directions. Few track pairs reach those stretches.

### R-079 · 2026-11-20 · scan_009_057ed3beb4fc: track directions weighted up in rot_sfm (`v9pfw`, `v9pfy`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 45de8b5 (uncommitted: as R-078, plus `rot_sfm.py
  --extra_min_inliers`)
- **Dataset:** scan_009, keyframes `work_v9pfl`, calibration `work_v9pfm_sfm`, track pairs from R-077
  (`work_v9pfv_sfm/vt_pairs.npz`, tracks on R-071's `sparse_tri`)
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r079.sh` (log `r079.log`): for `extra_w` 10 (`work_v9pfw_sfm`) and 30
  (`work_v9pfy_sfm`): R-071's pair-direction cache copied; `rot_sfm.py … --max_dt 300 --bg_json gyro_loop_bias.json
  --triangulate_only --extra_pairs vt_pairs.npz --extra_w W --extra_min_inliers 8`; `prior_ba.py … --adapt_n 150
  --loose_t0 2 --loose_t1 30 --iters 150` → `sparse_pba_adapt`; scratchpad `stretch_stats.py` against R-071's
  `sparse/0` and `track_dir_check.py` on the result
- **Goal:** R-078's side check showed the track directions are accurate (2.4 – 2.9° against the path where the images
  support it) and the path in the empty stretches is wrong. In R-077 they entered with weight inliers × parallax / 10
  (small at 1.5° parallax) against the accelerometer term, and were outvoted. With more weight they should pull the path
  there into line, so that the cameras survive and points can be triangulated.
- **Start → end:** 02:25 → 02:36 (per variant: rot_sfm 2.8 min, prior BA 1.2 – 1.5 min, checks 1.3 min)
- **Errors during the run:** none.
- **Result:** 1,734 track directions (R-077: 1,321 at 15 inliers); all 894 keyframes connected.

  | | R-071 | ×10 (`v9pfw`) | ×30 (`v9pfy`) |
  |---|---|---|---|
  | cameras kept (median edge residual < 10°) | 698 | 619 | 647 |
  | 3D observations per camera, median | 54 | 72 | 70 |
  | 45 – 60 s: cameras, 3D obs median | 50, 0 | 35, 0 | 41, 0 |
  | 90 – 105 s: cameras, 3D obs median | 45, 3 | 36, 10 | 37, 10 |
  | max step / median step | 8.7 | 10.7 | 9.4 |
  | track direction vs path, 45 – 60 s (median) | 46.9° (23 pairs) | 4.2° (18) | 4.3° (17) |
  | track direction vs path, 90 – 105 s | 72.9° (10) | 8.7° (4) | 4.6° (8) |
  | track direction vs path, support ≥ 150 | 2.9° | 2.2° | 1.9° |

  (after `prior_ba.py --adapt_n 150`; reprojection 1.27 px in both). Cameras in 45 – 60 s moved 0.85 units median
  against R-071 (×30).
- **Verdict:** ×30 kept as the input for R-080: the path in the empty stretches now follows the tracks, and the
  agreement also improved where the images support the path (1.9° vs 2.9°), which the tracks did not force by
  themselves. Caveat: the agreement inside the empty stretches is partly circular (the tracks were weighted in);
  the independent test is whether the tracks now triangulate there (R-080). Still fewer cameras than R-071 (647 vs 698)
  and no points in 45 – 60 s, because `--triangulate_only` uses the image matches only.

### R-080 · 2026-11-20 · scan_009_057ed3beb4fc: video tracks on R-079's path (`v9pfy`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 45de8b5 (uncommitted, as R-079)
- **Dataset:** scan_009, keyframes `work_v9pfl`; model `work_v9pfy_sfm/sparse_pba_adapt` (R-079, ×30, 647 cameras)
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r080.sh` (log `r080.log`): `video_tracks.py … work_v9pfy_sfm/sparse_pba_adapt
  work_v9pfy_sfm/sparse_vt` (defaults, as R-076); `prior_ba.py … --adapt_n 150 --loose_t0 2 --loose_t1 30 --iters 150`
  → `sparse_vt_pba_adapt`; scratchpad `stretch_stats.py` against R-071's `sparse/0`
- **Goal:** R-076 found the tracks in 45 – 60 s and 90 – 105 s survive the gyro check but do not triangulate (95 and
  6 points) because the positions there were wrong. R-079 moved those positions to agree with the tracks; if they are
  now right, the tracks should triangulate within the 10 px reprojection limit and give those cameras points.
- **Start → end:** 02:36 → 02:40 (tracking 77 s, prior BA 2.0 min)
- **Errors during the run:** none.
- **Result:** `video_tracks.py`: 194,030 tracks, 281,760 of 302,947 keyframe observations kept by the rotation-fixed
  RANSAC; **7,263 new points** (R-076 on R-071's path: 6,398); rejected: 159,848 seen in one keyframe only, 24,613
  parallax, 1,785 reprojection (R-076's main loss), 521 behind. Live tracks at video frames 2,000 and 3,000 (≈ 67 and 100 s, 30 fps): 1 and 0. After `prior_ba.py --adapt_n 150`: reprojection median **1.13 px** (R-071 1.27), p90 2.60.

  | | R-071 | R-079 ×30 | R-080 |
  |---|---|---|---|
  | cameras | 698 | 647 | 647 |
  | 3D observations per camera, median | 54 | 70 | **120** |
  | cameras with < 10 | 202 | 162 | **110** |
  | 45 – 60 s: cameras, median, < 10 | 50, 0, 43 | 41, 0, 33 | 41, 1, 23 |
  | 90 – 105 s: cameras, median, < 10 | 45, 3, 29 | 37, 10, 18 | 37, **23**, 12 |
  | max step / median step | 8.7 | 9.4 | 9.3 |
- **Verdict:** kept, best scan_009 SfM so far by these counts: the reprojection limit no longer throws the tracks away
  (1,785 rejected), so R-079's path agrees with the images it was not fitted on. 90 – 105 s now has points; 45 – 60 s
  does not, and the reason is the video itself: most tracks die before reaching the next keyframe (159,848 single-keyframe
  tracks overall; the live-track counts are snapshots at frames 2,000 / 3,000 ≈ 67 / 100 s, not inside 45 – 60 s;
  R-076's per-stretch count: 1,286 of 15,000 started tracks reach a second keyframe in 45 – 60 s). Point-based methods cannot fill that stretch; it needs
  texture-free constraints (planes from depth) or a new recording. Not trained, no render check yet; no truth for
  scan_009, so accuracy is not measured.

### R-081 · 2026-11-20 · scan_009_057ed3beb4fc: training on R-080's cameras (`v9pfz`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 45de8b5 (uncommitted, as R-079)
- **Dataset:** scan_009; keyframes `work_v9pfl` copied to `work_v9pfz`; R-080's `work_v9pfy_sfm/sparse_vt_pba_adapt`
  (647 cameras, 31,331 points) copied to `work_v9pfz_sfm/sparse/0`
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r081.sh` (log `r081.log`): as R-071: `sfm_colmap.py --work … work_v9pfz
  --out … work_v9pfz_sfm --feature aliked --sim3 none --stage {undistort, export}`; `run_v8.py --tag v9pfz --from_stage
  export --pose_free --init fmvs --planar 0.2 --blur 0.0222 --pgsr`; then `to_spz.mjs` for the web viewer
- **Goal:** Tayyab asked to see R-080 in the web viewer (`npm run dev`), which needs a trained model. Same recipe as
  R-071, so the two can be compared directly.
- **Start → end:** 12:38 → 13:07 (export 0.02, prior 3.8, init 2.2, train 22.2, ply 0.6 min)
- **Errors during the run:** none fatal. `Error caught was: No module named 'triton'` printed during the prior stage
  (also in R-071's log; the stage finished normally).
- **Result:** export: 25 frames dropped by the jump filter (> 30 cm from temporal neighbours), 622 frames; Sim3 to
  ARCore not applied (`--sim3 none`; for reference scale 0.4824, 23 / 157 inliers). `sfm_scale_check`: ratio median
  2.134 model units per Metric3D metre, **verdict "ok"** (R-071: 2.25). `→ work_v9pfz_sfm/gs_v9pfz/splat.ply`, 542,469
  splats. Training-view PSNR (half res, scratchpad `render_compare.py`, R-071 vs R-081 on the 607 frames both kept):
  median 19.52 → **19.59**, mean 19.65 → **19.90**, R-081 better on **61 %** of frames (median +0.54 dB on those).
  Photo | R-071 | R-081 sheet (scratchpad `cmp_r071_r081_compare.jpg`): sharper at 0 s and 23 s (door, lamp), 44 s (less
  colour noise), 106 s (wall corner line visible), 187 s (AC unit and curtain much cleaner); worse at 137 s (white
  smear over a door corner); 160 s about equal. Not held out. Web viewer: `scan-009-tracks`
  (`prototype/web-ui/public/splats/scan009_v9pfz.spz`, 10.3 MB).
- **Verdict:** kept: the best scan_009 model so far (slightly better than R-071 on training views, scale check ok).
  45 – 60 s still rests on the sensors (R-080). Scale still ~2× too large (not corrected). Training-view PSNR only;
  not held out.

### R-082 · 2026-11-20 · scan_009_057ed3beb4fc: 10.a baseline with held-out frames (`v9pfh`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 04b9522
- **Dataset:** scan_009; `work_v9pfz` copied to `work_v9pfh`, `work_v9pfz_sfm` (without `gs_v9pfz`) copied to
  `work_v9pfh_sfm`, so the cameras are R-081's (R-080's model)
- **Held-out list** `s10_test.txt`: `still_frames.py … work_v9pfz_sfm --bg_json gyro_loop_bias.json --split_out
  still_test.txt --json_out still_frames.json` found 9 still stretches (< 6°/s for >= 0.4 s, 6.7 s of 187 s; one at
  1.8 – 2.4 s has no keyframe), 8 held-out keyframes; 7 of the 9 stretches are in the first 17.6 s, one at 79.5 s, one
  at 186.3 s. `make_split.py --work … work_v9pfz_sfm --out s10_test.txt --add still_test.txt`: 6 stretches of 3 s
  plus the 8 still frames, **69 of 622 frames held out (11.1 %)**. Every later §10 model uses this list.
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r082.sh` (log `r082.log`): `sfm_colmap.py --work … work_v9pfh --out
  … work_v9pfh_sfm --feature aliked --sim3 none --stage {undistort, export}`; `run_v8.py --tag v9pfh --from_stage
  export --pose_free --init fmvs --planar 0.2 --blur 0.0222 --pgsr --split s10_test.txt`; then `eval_offpath.py`
- **Goal:** plan §10.a: the held-out number every later step (10.f, 10.b, 10.c, 10.d, 10.e) is judged against. Same
  recipe as R-081, only the split differs.
- **Start → end:** 17:16 → 17:20 (copy, undistort, export, prior; failed at init, below); resumed 17:20 → 17:45
  (export 0.01, prior 3.55, init 2.21, train 21.93, ply 0.59 min; `timing.json` total 28.3 min)
- **Errors during the run:**
  - 17:16 – 17:20, init stage (`fast_mvs.py`): `OSError: [WinError 145] The directory is not empty: …work_v9pfh_sfm\undist_fast\images`, `stage init failed (1)`. Cause: `r082.sh` copied `work_v9pfz_sfm` with `cp -r`, which followed the Windows junction `undist_fast/images` (→ `work_v9pfz_sfm/images`) and wrote a real 647-file folder; `fast_mvs.py` only unlinks junctions. Checked the original is still a junction (untouched). Fix: removed the copied real folder in `work_v9pfh_sfm/undist_fast/images` (a duplicate of `work_v9pfh_sfm/images`) and resumed with `run_v8.py … --from_stage init` (`r082b.sh`); export (split 553 train / 69 held out), prior (3.5 min, scale check ok, ratio 2.134) and blur were already done. Resolved: the resume ran to the end. Copy scripts should skip `undist_fast/images` from now on.
- **Result:** split 553 train / 69 held out; scale check verdict "ok", ratio 2.134 (as R-081). `→
  work_v9pfh_sfm/gs_v9pfh/splat.ply`, 573,257 splats. `eval_offpath.py --work work_v9pfh_sfm --out
  work_v9pfh_sfm/eval_r082 --models r082=… r081_seen=work_v9pfz_sfm/gs_v9pfz/splat.ply` (69 frames, half res):

  | Model | Splats | PSNR (colour-fit) | SSIM | Sharpness | Flatness cm |
  |---|---|---|---|---|---|
  | R-082 (frames held out) | 573,257 | **20.80** | **0.874** | 0.28 | **8.18** |
  | R-081 (same frames, seen in training) | 542,469 | 23.98 | 0.909 | 0.32 | 5.98 |

  The R-081 row is not a held-out score (it trained on these frames); it shows how much is lost when a view is not
  seen: 3.2 dB PSNR, 0.035 SSIM, 2.2 cm flatness. Sheet `eval_r082/offpath_frames.jpg` (one frame per stretch plus
  the still frames): the early door / AC views (0 – 17 s) are close to R-081; held-out views fail near the room
  entrance (a red smear across the door frame), a door seen from further back (the wall around it breaks into
  floaters) and a blank wall (rainbow-coloured floaters); the last frame (curtain, 186 s) is smeared in both models.
  Sheets `crops.jpg`, `centre.jpg` in the same folder. One scan, one split; the per-stretch and still-frame-only
  numbers were not computed separately.
- **Verdict:** kept as the §10.a baseline: 10.f, 10.b, 10.c, 10.d and 10.e are scored on the same `s10_test.txt` with
  `eval_offpath.py` against R-082 (20.80 dB / 0.874 / 8.18 cm).

### R-083 · 2026-11-20 · scan_009_057ed3beb4fc: 10.f gyro motion blur (`v9pfi`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ d013674
- **Dataset:** scan_009; `work_v9pfz` copied to `work_v9pfi`; `work_v9pfh_sfm` copied to `work_v9pfi_sfm` without
  `gs_v9pfh`, `eval_r082` and the `undist_fast/images` junction (R-082's copy problem), so cameras and split are R-082's
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r083.sh` (log `r083.log`): `sfm_colmap.py … --stage {undistort,
  export}` as R-082; `run_v8.py --tag v9pfi --from_stage export --pose_free --init fmvs --planar 0.2 --blur 0.0222
  --pgsr --split s10_test.txt --blur_gyro gyro_loop_bias.json`; then `eval_offpath.py` with R-082
- **Goal:** plan §10.f, one change against R-082: the blur model gets camera motion from the gyro for every frame
  (before: 398 of 622 frames had none, ARCore lost). Compared on the same 69 held-out frames.
- **Start → end:** 18:52 → 19:27 (export 0.01, prior 3.65, init 2.15, train 27.96, ply 0.6 min; total 34.4 min)
- **Errors during the run:** none. (At 18:56 the copied `blur_motion.json` still showed R-082's ARCore motion; that was
  the copy, `blur_motion.py` runs beside the init stage and rewrote it before training.)
- **Result:** `blur_motion.log`: 622 frames, motion from ARCore 0, gyro 622, none 0 (3 frames zero), rotational blur
  median 8.7 px, p90 17.6 px. Split 553 / 69 as R-082. `→ work_v9pfi_sfm/gs_v9pfi/splat.ply`, 586,509 splats.
  `eval_offpath.py --work work_v9pfi_sfm --out work_v9pfi_sfm/eval_r083 --models r082=… r083_gyroblur=…` (69 frames):

  | Model | Splats | PSNR (colour-fit) | SSIM | Sharpness | Flatness cm | Train min |
  |---|---|---|---|---|---|---|
  | R-082 (baseline) | 573,257 | 20.80 | 0.874 | 0.28 | 8.18 | 21.9 |
  | R-083 (gyro blur) | 586,509 | 20.86 | 0.871 | **0.43** | 9.85 | 28.0 |

  Sheet `eval_r083/offpath_frames.jpg`: the curtain / AC view at 186 s has visibly more detail (R-082 smeared it), the
  blank-wall view has fewer coloured floaters; the far door view and the entrance red smear are as bad as in R-082.
  PSNR +0.06 dB and SSIM −0.004 are within what one rerun could change (run-to-run spread not measured); sharpness
  rose clearly; wall flatness got worse by 1.7 cm; training took 6 min longer (blur sub-renders on every frame).
- **Verdict:** inconclusive: sharper held-out renders but no PSNR gain and less flat walls. The blur fix does not
  address the main held-out failures (entrance, far door), which look like pose / geometry errors. Whether to keep
  `--blur_gyro` in the next steps is Tayyab's choice.
- **Cleanup 2026-11-21 (Tayyab):** the work folders `work_v9pfi` / `work_v9pfi_sfm` and the model were deleted to free disk; the evaluation folder moved to `dataset/scan_009_057ed3beb4fc/s10_eval/eval_r083/` (with `timing_r083.json`, `blur_motion_r083.log`).

### R-084 · 2026-11-20 · scan_009_057ed3beb4fc: 10.d pose refinement in training (`v9pfj`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 7b56e5c
- **Dataset:** scan_009; copies `work_v9pfj` / `work_v9pfj_sfm` made as in R-083 (from `work_v9pfz` and
  `work_v9pfh_sfm`, without the model, the eval folder and the `undist_fast/images` junction)
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r084.sh` (log `r084.log`): as R-082 plus `--pose_opt` (nerfstudio
  SO3xR3 camera optimizer); no `--blur_gyro` (R-083 inconclusive, so 10.d is compared with R-082 alone); then
  `eval_offpath.py` and the per-frame check (scratchpad `perframe.py`)
- **Goal:** plan §10.d. Why now: the per-frame check of R-082 (`work_v9pfh_sfm/eval_r082/perframe.csv`, below)
  points at pose error in 22 – 25 s and 51 – 53 s and at frames that do not fit even when trained on (134 – 137 s).
  Caveat: held-out frames keep their unrefined SfM poses, so if refinement moves the training cameras as a whole the
  held-out score can drop even when the model is better; the sheet is checked as well.
- **Per-frame check of R-082 / R-083 (before this run):** mean colour-fit PSNR per held-out stretch; "seen" = R-081,
  which trained on these frames:

  | Stretch | Frames | 3D obs median | R-082 held | R-083 held | R-081 seen | Gap seen − R-082 |
  |---|---|---|---|---|---|---|
  | still 0 – 17 s | 6 | 521 | 24.55 | 24.22 | 24.58 | 0.03 |
  | 22 – 25 s | 14 | 144 | 23.87 | 24.27 | 26.67 | 2.80 |
  | 51 – 53 s | 6 | 0 | 20.01 | 19.75 | 24.52 | 4.51 |
  | 78 – 81 s | 14 | 746 | 21.63 | 22.27 | 27.56 | 5.93 |
  | 106 – 107 s | 2 | 4 | 28.37 | 26.27 | 27.83 | −0.54 |
  | 134 – 137 s | 15 | 171 | 15.73 | 15.63 | 18.93 | 3.20 |
  | 162 – 165 s | 11 | 75 | 20.41 | 20.28 | 22.28 | 1.87 |
  | 186 s | 1 | 1094 | 13.90 | 14.28 | 16.40 | 2.50 |

  Reading (not proven): still frames with good support generalise (gap 0); 51 – 53 s has no image support (pose from
  sensors); 78 – 81 s has good support but the largest gap; the stretch contains the whole 79.5 – 80.7 s still hold, so
  that view direction is in no training frame (coverage / geometry, not pose); 134 – 137 s is poor even when trained
  on (frames inconsistent with their neighbours: pose or blur; gyro blur did not change it). An ECC homography warp of
  render onto photo was also tried as a rotation-error measure; it is unreliable on blank walls (fitted shifts of
  thousands of px), so it is not used.
- **Start → end:** 19:52 → 20:21 (export 0.01, prior 3.56, init 2.13, train 23.09, ply 0.54 min; total 29.3 min)
- **Errors during the run:** none. Training log shows `CameraOptimizerConfig(mode='SO3xR3')`. Not an error but a
  gap: `run_v8.py` deletes `nerfstudio_models/` after the export (disk), so the refined poses are lost and how far
  they moved was not measured.
- **Disk:** 2.7 GB free on C: after this run (each §10 training copy is ~2.3 GB: `work_v9pfh_sfm` 1.8 GB,
  `work_v9pfi_sfm` 2.2 GB, mostly `mono_prior` 1.2 GB). No further training fits without freeing space; nothing was
  deleted (Tayyab's choice).
- **Result:** split 553 / 69; `→ work_v9pfj_sfm/gs_v9pfj/splat.ply`, 555,219 splats. `eval_offpath.py` (`eval_r084/`):
  R-082 20.80 / 0.874 / sharpness 0.28 / flatness 8.18 cm; **R-084 20.20 / 0.861 / 0.30 / 7.40 cm**. Per stretch
  (`perframe.csv`) R-084 is lower on 6 of 8, including the still frames at 0 – 17 s (24.55 → 22.97), which have good
  support: the pattern expected when the training cameras move and the held-out poses do not. Sheet: the far-door
  edge and the entrance smear look cleaner, other views similar.
  New `src/arcore3dgs/eval_align.py` (test-pose alignment: per held-out frame, model frozen, 6-DoF correction plus
  colour gain / bias by L1, 1/8 → 1/4 → 1/2 res, 150 / 75 / 50 iterations; the correction is dropped if it lowers
  PSNR), same 69 frames, 23.7 min for three models (`eval_r084/aligned.csv`):

  | Model | PSNR | PSNR aligned | SSIM | SSIM aligned | Correction median |
  |---|---|---|---|---|---|
  | R-082 baseline | 20.80 | **22.64** | 0.874 | 0.885 | 2.02°, 0.154 units |
  | R-083 gyro blur | 20.86 | 22.51 | 0.871 | 0.876 | 2.11°, 0.149 units |
  | R-084 pose refinement | 20.20 | 22.39 | 0.861 | **0.888** | 1.60°, 0.159 units |

  Aligned PSNR per stretch (R-082 / R-083 / R-084; median correction R-082): still 0 – 17 s 24.89 / 24.64 / 25.13
  (0.12°); 22 – 25 s 26.44 / 26.13 / 26.44 (1.81°); 51 – 53 s 21.59 / 22.06 / 22.47 (15.9°); 78 – 81 s 23.63 / 23.90 /
  23.90 (1.10°); 106 – 107 s 29.12 / 28.23 / 27.65; 134 – 137 s 17.53 / 17.37 / 16.66 (2.61°); 162 – 165 s 22.38 /
  21.82 / 21.32; 186 s 14.88 / 15.45 / 14.92. Corrections above ~5° are on blank walls (51 – 53 s, 106 s, 162 s), where
  the alignment can slide along a featureless surface; not trusted.
- **Verdict:** rejected for now: once each model gets its best held-out pose, the three models are within 0.25 dB, so
  pose refinement in training does not make a better model here (one run, one split). What the alignment shows:
  (1) held-out SfM poses are off by about 2° on textured stretches (aligning gains 1.8 dB on average, 2.6 dB at
  22 – 25 s), so pose error is real but has to be fixed in SfM (10.c / 10.b), not in training; (2) at 78 – 81 s the
  pose is nearly right (1.1°) yet aligned PSNR stays 4 dB below the seen model (27.56), a coverage / geometry gap
  (10.e); (3) 134 – 137 s stays poor even aligned (17.5) and even when trained on (18.9).
- **Cleanup 2026-11-21 (Tayyab):** the work folders `work_v9pfj` / `work_v9pfj_sfm` and the model were deleted to free disk; the evaluation folder moved to `dataset/scan_009_057ed3beb4fc/s10_eval/eval_r084/` (with `timing_r084.json`).

### R-085 · 2026-11-20 · scan_009_057ed3beb4fc: 10.c tracks ↔ path loop (`track_loop_r085`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 5765e1d
- **Dataset:** scan_009; keyframes `work_v9pfl`, calibration `work_v9pfm_sfm`, start model R-080's
  `work_v9pfy_sfm/sparse_vt_pba_adapt` (647 cameras), pair-direction cache `work_v9pfl_sfm/pair_directions_dt300_par1_bg.json`
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r085.sh` (log `r085.log`): `track_loop.py $S $S/work_v9pfl
  $S/work_v9pfm_sfm $S/work_v9pfy_sfm/sparse_vt_pba_adapt $S/track_loop_r085 --pair_cache … --bg_json
  gyro_loop_bias.json --rounds 3 --colmap COLMAP.bat` (defaults: `--extra_w 30 --extra_min_inliers 8 --adapt_n 150`,
  BA `--loose_t0 2 --loose_t1 30 --iters 150`, stop when kept cameras rise by < 5)
- **Goal:** plan §10.c: repeat R-079 / R-080 (tracks → `rot_sfm.py` → adaptive BA → tracks → BA) until the kept
  cameras stop rising. R-084's alignment showed held-out SfM poses ~2° off, so the pose fix has to come from SfM.
  No training in this run (disk 2.7 GB).
- **Start → end:** 20:50 → 21:08 (7.8 min per round)
- **Errors during the run:** none.
- **Result:** `track_loop.json`; per-stretch numbers from scratchpad `stretch_stats.py` (cameras, 3D obs median, cameras
  with < 10 obs):

  | Model | All | 45 – 60 s | 90 – 105 s | Reprojection |
  |---|---|---|---|---|
  | start (R-080) | 647, 120, 110 | 41, 1, 23 | 37, 23, 12 | 1.13 px |
  | round 1 | 676, 91, 144 | 48, 3, 30 | 43, 16, 17 | 1.13 px |
  | round 2 | 656, 109, 123 | 38, 1, 22 | 37, 21, 13 | 1.12 px |

  Round 1 brought back 29 cameras (7 of them in 45 – 60 s) but with thinner support everywhere; round 2 dropped 20 of
  them again and support went back towards the start; `--min_gain 5` stopped the loop. The loop oscillates instead
  of converging: the extra cameras are the weakly supported ones, kept or dropped by small changes in the path.
- **Verdict:** rejected: no round beats R-080's model on support, and 45 – 60 s is unchanged (median 1 → 3 → 1). Not
  trained (no gain to test, and 2.7 GB disk). R-080 (`work_v9pfy_sfm/sparse_vt_pba_adapt`) stays the best scan_009
  camera model. Output `dataset/scan_009_057ed3beb4fc/track_loop_r085/` (two rounds) kept.

### R-086 · 2026-11-21 · scan_009_057ed3beb4fc: 10.e stronger geometry weights (`v9pfk`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ a008f5b
- **Dataset:** scan_009; `work_v9pfz` copied to `work_v9pfk`; `work_v9pfh_sfm` copied to `work_v9pfk_sfm` without
  `gs_v9pfh`, `eval_r082` and the `undist_fast/images` junction (R-082's cameras and split; `mono_prior/` was
  deleted on 2026-11-21 and is rebuilt by the prior stage)
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r086.sh` (log `r086.log`): as R-082 with `--planar 0.5`
  (R-082: 0.2) and `--train_args "--depth_lambda 0.1 --normal_lambda 0.1"` (defaults 0.05 / 0.05); no gyro blur, no
  pose refinement; then `eval_offpath.py` and `eval_align.py` against R-082
- **Goal:** plan §10.e, first part: the per-frame check found the largest held-out gap at 78 – 81 s with the pose
  nearly right (R-084's alignment: 1.1°), plus floaters on blank walls, which points at geometry. Stronger
  depth / normal / planar priors should hold the surfaces in place for views the training did not see. The three
  weights change together (the plan's 10.e setting); if it helps, a later run can separate them.
- **Start → end:** 01:09 → 02:01 (training 01:09 → 01:40: export 0.02, prior 3.82, init 2.24, train 23.73, ply 0.71 min,
  total 30.5 min; then both evaluations 21 min)
- **Errors during the run:** none.
- **Result:** `→ work_v9pfk_sfm/gs_v9pfk/splat.ply`, 588,175 splats. `eval_offpath.py` (`eval_r086/`):

  | Model | PSNR | SSIM | Sharpness | Flatness cm | PSNR aligned | SSIM aligned | Correction median |
  |---|---|---|---|---|---|---|---|
  | R-082 | 20.80 | 0.874 | 0.28 | 8.18 | **22.64** | **0.884** | 2.02° |
  | R-086 | 20.75 | 0.871 | 0.22 | **4.98** | 21.85 | 0.877 | 1.32° |

  Aligned PSNR per stretch (R-082 → R-086, `eval_r086/aligned.csv`): still 0 – 17 s 24.89 → 24.17; 22 – 25 s 26.44 →
  24.98; 51 – 53 s 21.59 → 21.52; **78 – 81 s 23.63 → 24.10**; 106 s 29.17 → 27.25; 134 – 137 s 17.55 → 16.13;
  162 – 165 s 22.39 → 21.41; 186 s 14.88 → 14.46. Sheet `eval_r086/offpath_frames.jpg`: the blank-wall view has no
  rainbow floaters; at 134 s (the far door) the render is one flat brown surface: a flattened sheet of Gaussians
  sits in front of that camera; the entrance smear is narrower but still there.
- **Verdict:** inconclusive: the walls are 39 % flatter and the 78 – 81 s coverage gap improves a little, but
  aligned PSNR drops 0.8 dB and one view is blocked. The planar weight 0.5 is the likely cause of the sheet (not
  separated: the three weights changed together). Next if pursued: depth / normal 0.1 with planar back at 0.2, or
  planar 0.35.

### R-087 · 2026-11-21 · scan_009_057ed3beb4fc: 10.b-1 rolling-shutter rectified keyframes (`v9pfs`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ a008f5b (records for R-086 / R-087 uncommitted at start)
- **Dataset:** scan_009; keyframes `work_v9pfz` rectified into `work_v9pfs`; R-080's model (`work_v9pfz_sfm/sparse/0`)
  copied to `work_v9pfs_sfm/sparse/0` (only that, so the export takes the rectified images); split `s10_test.txt`
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r087.sh` (log `r087.log`): `rs_rectify.py $S work_v9pfz work_v9pfz_sfm
  work_v9pfs --bg_json gyro_loop_bias.json --axis cols --sign 1` (the probe's choice, plan §10.5); `sfm_colmap.py …
  --stage {undistort, export}`; `run_v8.py --tag v9pfs` with R-082's recipe; `eval_offpath.py` twice (ground truth =
  rectified photos `work_v9pfs_sfm`, and raw photos `work_v9pfh_sfm`, both models each time) and `eval_align.py` on
  the rectified photos
- **Goal:** plan §10.b, first part: same cameras as R-082, only the images change (rolling-shutter shear removed with
  the gyro). The full 10.b-2 (features, matching and SfM on rectified keyframes) only if this helps.
- **Start → end:** 02:01 → 02:59 (rectify + undistort + export 10 min; export 0.01, prior 3.81, init 2.28, train 22.92,
  ply 0.63 min, total 29.7; evaluations 17 min)
- **Errors during the run:** none.
- **Result:** `rs_rectify.py`: 894 keyframes rectified (readout along columns, sign +1), per-frame shift (p95 of the
  pixels) median 4.6 px, max 21.5 px. Split 553 / 69 (same 622 frames as R-082). `→ work_v9pfs_sfm/gs_v9pfs/splat.ply`,
  596,688 splats.

  | Ground truth | Model | PSNR | SSIM | Sharpness | Flatness cm |
  |---|---|---|---|---|---|
  | rectified photos (`eval_r087_gt_pfs/`) | R-082 | 20.81 | 0.875 | 0.32 | 8.87 |
  | | R-087 | 20.69 | 0.867 | 0.28 | **3.55** |
  | raw photos (`eval_r087_gt_pfh/`) | R-082 | 20.80 | 0.874 | 0.28 | 8.18 |
  | | R-087 | 20.67 | 0.866 | 0.25 | **4.18** |

  Aligned (`eval_align.py`, rectified photos): R-082 22.66 / 0.885, R-087 22.22 / 0.878 (correction medians 2.01° /
  2.28°). Per stretch R-082 → R-087: still 0 – 17 s 24.93 → 25.27; 22 – 25 s 26.46 → 26.26; **51 – 53 s 21.74 →
  23.33**; 78 – 81 s 23.64 → 23.51; 106 s 29.14 → 28.45; 134 – 137 s 17.52 → 15.87; 162 – 165 s 22.40 → 21.29;
  186 s 14.87 → 15.40. Sheet: at 134 s a flat surface fills the view (as in R-086), the 186 s view is blank, the 162 s
  view shows ceiling and AC structure that R-082 lost, the blank-wall floaters remain.
- **Caution on flatness:** the metric is the rms around a fitted plane wherever the render is opaque; a sheet of
  Gaussians filling a view (134 s here and in R-086) scores as perfectly flat, so part of the flatness gain in
  R-086 / R-087 may be such sheets. Not separated.
- **Verdict:** inconclusive: flatter (with the caveat above), better in the 51 – 53 s stretch with no image support,
  worse aligned PSNR overall, blocked views. Differences of 0.4 – 0.8 dB cannot be judged until the run-to-run spread
  of identical trainings is known (R-088).

### R-088 · 2026-11-21 · scan_009_057ed3beb4fc: R-082 repeated, run-to-run spread (`v9pfn`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ a008f5b (R-086 – R-088 records uncommitted at start)
- **Dataset:** as R-082: `work_v9pfz` → `work_v9pfn`, `work_v9pfh_sfm` → `work_v9pfn_sfm` (without the model, eval and
  the `undist_fast/images` junction)
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r088.sh` (log `r088.log`): R-082's exact command with tag `v9pfn`;
  then `eval_offpath.py` and `eval_align.py` with R-082
- **Goal:** R-083 – R-087 differ from R-082 by 0.1 – 0.8 dB and in single blocked views; without knowing how much two
  identical trainings differ none of that can be judged. Nerfstudio's seed is fixed (42), so this measures the
  spread from GPU non-determinism with identical inputs (a lower bound of the seed-to-seed spread).
- **Start → end:** 02:59 → 03:45 (export 0.0, prior 3.61, init 2.12, train 22.45, ply 0.61 min, total 28.8; evaluations 16 min)
- **Errors during the run:** none.
- **Result:** `→ work_v9pfn_sfm/gs_v9pfn/splat.ply`, 620,419 splats (R-082: 573,257). Same inputs, same command:

  | | PSNR | SSIM | Sharpness | Flatness cm | PSNR aligned | SSIM aligned |
  |---|---|---|---|---|---|---|
  | R-082 | 20.80 | 0.874 | 0.28 | 8.18 | 22.65 | 0.885 |
  | R-088 (repeat) | 21.05 | 0.873 | 0.27 | 6.65 | 22.55 | 0.880 |
  | difference | +0.25 | −0.001 | −0.01 | **−1.53** | −0.10 | −0.004 |

  Aligned per stretch (R-088 − R-082): still 0 – 17 s 0.00; 22 – 25 s −0.81; 51 – 53 s −0.13; 78 – 81 s +0.79;
  106 s −0.22; 134 – 137 s +0.04; 162 – 165 s −0.61; 186 s +0.88. Per frame |difference| median 0.70 dB, p90 1.58,
  max 3.89 (`eval_r088/aligned.csv`).
- **Verdict:** kept as the noise reference (one repeat, so a rough estimate). Two identical trainings differ by ~0.1 –
  0.25 dB overall, up to ~0.9 dB on a stretch and 1.5 cm in flatness. Against that: R-083 (+0.06 PSNR, −0.13 aligned)
  and R-084 (−0.25 aligned) are within the noise; R-086 (−0.79 aligned) and R-087 (−0.44 aligned) are probably real
  losses; R-086's and R-087's 134 – 137 s losses (−1.4, −1.65 dB; the repeat: +0.04) are real (the blocking sheet);
  R-087's 51 – 53 s gain (+1.6 dB; repeat −0.13) is probably real; flatness gains of 3.2 cm (R-086) and 4.0 cm (R-087)
  exceed the 1.5 cm spread but may partly be the sheets (R-087 caution).

### R-089 · 2026-11-21 · scan_009_057ed3beb4fc: rectified keyframes + path pruning (`v9pfo`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 84c4b4c plus uncommitted `geo_splatfacto.py --path_prune`,
  `prune_near_path.py`, `eval_offpath.py` blocked-view guard
- **Before this run (no training):** in R-087 the blocked held-out views had median rendered depth 0.01 – 0.04 model
  units (R-082 / R-088 at the same frames 0.7 – 2.4). New `prune_near_path.py` removes Gaussians whose extent
  (centre distance − 2 × largest scale) comes within 0.1 units (~5 cm) of the camera path (all keyframe centres, gaps
  > 0.5 units skipped). On the trained models: R-082 −4.15 %, R-087 −2.62 %, R-088 −4.34 % of the Gaussians.
  `eval_offpath.py` now counts views with median rendered depth < 0.2 units as blocked and leaves them out of
  flatness (`s10_eval/eval_blocked/`):

  | Model | PSNR | SSIM | Flatness cm (unblocked) | Blocked views of 69 |
  |---|---|---|---|---|
  | R-082 | 20.80 | 0.874 | 9.59 | 7 |
  | R-082 pruned after training | 20.53 | 0.868 | 9.43 | 1 |
  | R-088 (repeat of R-082) | 21.05 | 0.873 | 6.75 | 5 |
  | R-086 | 20.75 | 0.871 | 7.73 | 13 |
  | R-087 | 20.67 | 0.866 | 9.01 | 16 |
  | R-087 pruned after training | 20.63 | 0.866 | 9.28 | 1 |

  Pruning after training opens the blocked views (sheet `s10_eval/eval_prune/offpath_frames.jpg`: the 134 s door
  view, the 162 s AC view and the 186 s curtain reappear) but the geometry behind the sheets is messy, and a flat
  beige sheet matches the beige walls well under colour-fit PSNR, so PSNR drops. Hence pruning during training.
- **Dataset:** `work_v9pfs` (rectified keyframes, R-087) copied to `work_v9pfo`; `work_v9pfs_sfm` copied to
  `work_v9pfo_sfm` without the model, evaluations and the `undist_fast/images` junction
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r089.sh` (log `r089.log`): R-087's command with tag `v9pfo` plus
  `--train_args "--path_prune 0.1"` (every 500 steps); then `eval_offpath.py` (raw photos, `work_v9pfh_sfm`) and
  `eval_align.py` with R-082 and R-087
- **Goal:** keep R-087's gain in 51 – 53 s without the blocked views; make the model explain those views with real
  geometry instead of a sheet in front of the lens.
- **Start → end:** 13:14 → 14:09 (export 0.01, prior 3.89, init 2.16, train 22.7, ply 0.68 min, total 29.4; evaluations 25 min)
- **Errors during the run:** none. Pruning log (`gs_v9pfo/train.log`): 660 removed at step 500, 100 at 1000, 244 at
  1500, 491 at 2000, …, 496 at 7500, 390 at 14500; 14,050 in total (2.4 % of the final 581,354).
- **Result:** raw photos (`work_v9pfh_sfm`), `eval_r089/`:

  | Model | PSNR | SSIM | Flatness cm (unblocked) | Blocked of 69 | PSNR aligned | SSIM aligned |
  |---|---|---|---|---|---|---|
  | R-082 | 20.80 | 0.874 | 9.59 | 7 | **22.64** | **0.884** |
  | R-087 | 20.67 | 0.866 | 9.01 | 16 | 22.18 | 0.877 |
  | R-089 | 20.68 | 0.870 | 8.92 | **1** | 22.21 | 0.875 |

  Aligned per stretch R-082 / R-087 / R-089: still 0 – 17 s 24.89 / 25.24 / 23.73; 22 – 25 s 26.44 / 26.25 / 25.59;
  **51 – 53 s 21.59 / 23.23 / 24.18**; 78 – 81 s 23.63 / 23.52 / 22.73; 106 s 29.17 / 28.47 / 28.87; **134 – 137 s
  17.54 / 15.66 / 17.39**; 162 – 165 s 22.38 / 21.41 / 21.31; 186 s 14.88 / 15.57 / 15.72.
- **Verdict:** inconclusive. Pruning during training removes the blocked views without the PSNR drop of pruning
  afterwards (R-087 → R-089: 16 → 1 blocked, 134 – 137 s back to R-082's level) and the 51 – 53 s gain grows to
  +2.6 dB over R-082 (noise ≤ 0.9 dB per stretch, R-088); but the still frames (−1.2 dB), 22 – 25 s and 78 – 81 s are
  lower and the overall aligned score stays 0.4 dB below R-082. R-090 (pruning without rectification) separates
  the two changes.

### R-090 · 2026-11-21 · scan_009_057ed3beb4fc: R-082 plus path pruning (`v9pfq`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 84c4b4c plus uncommitted `--path_prune` code (as R-089)
- **Dataset:** as R-088 (`work_v9pfz` → `work_v9pfq`, `work_v9pfh_sfm` → `work_v9pfq_sfm`, unrectified keyframes)
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r090.sh` (log `r090.log`): R-082's command with tag `v9pfq` and
  `--train_args "--path_prune 0.1"`; then `eval_offpath.py` and `eval_align.py` with R-082 and R-088
- **Goal:** separate R-089's two changes: pruning alone on R-082's images.
- **Start → end:** 14:09 → 15:03 (export 0.01, prior 3.58, init 2.12, train 21.96, ply 0.55 min, total 28.2; evaluations 25 min)
- **Errors during the run:** none. 11,052 Gaussians pruned over the run (29 pruning steps; 285 at step 14500).
- **Result:** `eval_r090/` (raw photos):

  | Model | PSNR | SSIM | Flatness cm (unblocked) | Blocked of 69 | PSNR aligned | SSIM aligned |
  |---|---|---|---|---|---|---|
  | R-082 | 20.80 | 0.874 | 9.59 | 7 | 22.64 | 0.884 |
  | R-088 (repeat) | 21.05 | 0.873 | 6.75 | 5 | 22.54 | 0.880 |
  | R-090 (pruned) | 21.10 | 0.868 | 9.41 | **0** | 22.52 | 0.878 |

  Aligned per stretch R-082 / R-088 / R-090: still 24.89 / 24.89 / 24.87; 22 – 25 s 26.44 / 25.63 / 26.47; 51 – 53 s
  21.59 / 21.46 / 22.72; 78 – 81 s 23.63 / 24.42 / 23.96; 106 s 29.17 / 28.95 / 28.49; 134 – 137 s 17.51 / 17.57 / 17.07;
  162 – 165 s 22.40 / 21.78 / 21.21; 186 s 14.88 / 15.77 / 15.75.
- **Verdict:** kept. Pruning alone is within the run-to-run spread on every score (R-088) and removes all blocked
  views, so it can stay on. Separating R-089: the 51 – 53 s gain is mostly the rectification (pruning alone +1.1 dB,
  rectification alone +1.6, both +2.6); R-089's lower still-frame score (23.73) appears with neither change alone
  (R-087 25.24, R-090 24.87); not explained, one run each.

### R-091 · 2026-11-21 · scan_009_057ed3beb4fc: 10.b-2 SfM chain on rectified keyframes (`work_v9pfs_cal`, `work_v9pfs2_sfm`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 1627653
- **Dataset:** scan_009, the 894 rectified keyframes of R-087 (`work_v9pfs`); calibration model of R-048
  (`work_v9pfm_sfm/sparse/0`, copied into `work_v9pfs_cal`); gyro bias `gyro_loop_bias.json` (R-071, reused)
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r091.sh` (log `r091.log`): `sfm_colmap.py --work work_v9pfs --out
  work_v9pfs_cal --feature aliked --pairs arcore --temporal 30 --retrieval 30 --stage {extract, match}`; R-048's
  bridge pairs (`pairs_bridge0.txt`) imported with `matches_importer`; `rot_sfm.py … --max_dt 300 --bg_json
  --triangulate_only` → `work_v9pfs2_sfm`; `prior_ba.py --adapt_n 150 --loose_t0 2 --loose_t1 30 --iters 150`;
  `track_loop.py … --rounds 1 --rs 1` (= R-079 + R-080 on the rectified images); `stretch_stats.py` against R-080
- **Goal:** plan §10.b-2: the whole camera solve on rolling-shutter-free images (R-087 only swapped the images under
  R-080's cameras). R-084's alignment says the held-out SfM poses are ~2° off; less shear should give cleaner
  matches and pair directions. Training afterwards (R-092) only if the camera model is at least as complete as R-080
  (647 cameras, 3D obs median 120).
- **Start → end:** 15:03 → 16:42 (extraction + matching 15:03 → 15:24; `r091b.sh` 15:25 → 16:42, including the pause in the
  first `prior_ba.py`)
- **Errors during the run:**
  - 15:24, bridge-pair import (`r091.sh` step 1): `matches_importer` exited 3221226505 (0xC0000409);
    `matches_importer_bridge.log`: `Error loading "…\colmap-4.2.0in\onnxruntime_providers_cuda.dll" which
    depends on "cublasLt64_12.dll" which is missing`. Cause: the script called COLMAP directly, without the PATH
    entries (`tools/cudnn9`, torch's `lib`) that `sfm_colmap.py` adds for the ALIKED / LightGlue ONNX models.
    Extraction and the 29,186 guided + retrieval matches had finished. Fix: `r091b.sh` repeats the import with that
    PATH and continues the chain. Resolved: the import ran (15:25) and the chain continued.
  - Paused at Tayyab's request (2026-11-21, "can you pause it") during the first `prior_ba.py` (iteration 9 of 150,
    reprojection 1.89 → 1.35 px): the processes (`bash r091b.sh` ×2, `python prior_ba.py`) were suspended with
    `NtSuspendProcess`, not killed; their PIDs are in `%TEMP%
091_paused_pids.txt`. Resume with `NtResumeProcess` on
    the same PIDs (or rerun `r091b.sh` from the `prior_ba.py` line if the PC restarts). Resumed the same day (`NtResumeProcess`, all three processes found). Progress so far: rot_sfm on the
    rectified keyframes kept **695 cameras**, 23,494 points, 135,406 observations (R-071 on raw keyframes: 698
    cameras, 23,490 points).
- **Result:** (`r091.log`, `r091b.log`; per-stretch numbers from `stretch_stats.py`: cameras, 3D obs median, cameras
  with < 10 obs)

  | Model | All | 45 – 60 s | 90 – 105 s | Reprojection |
  |---|---|---|---|---|
  | R-071 raw keyframes, `rot_sfm` | 698, 54, 202 | 50, 0, 43 | 45, 3, 29 | |
  | R-080 (best so far) | 647, 120, 110 | 41, 1, 23 | 37, 23, 12 | 1.13 px |
  | R-091 `rot_sfm` + adaptive BA (rectified) | 695, 53, 211 | 45, 0, 42 | 41, 5, – | 1.27 px |
  | R-091 + one track round (`--rs 1`) | 647, 100, 115 | 30, 0, 17 | 37, 22, – | 1.13 px |

  `rot_sfm` on the rectified keyframes: 695 cameras, 23,494 points (R-071 on raw keyframes: 698, 23,490), so the
  rectified images match about as well as the raw ones; the adaptive BA moved positions by a median 0.17 units. The
  track round kept 647 cameras (−48) and fewer in 45 – 60 s (30 vs R-080's 41).
- **Verdict:** rejected; not trained (R-092 not run). Removing the rolling-shutter shear does not give more matches
  or tracks in the textureless stretch: 45 – 60 s stays at a median of 0 – 1 3D observations per camera. R-080
  stays the best camera model. Folders kept: `work_v9pfs_cal` (database), `work_v9pfs2_sfm`.

### R-092 · 2026-11-21 · scan_009_057ed3beb4fc: depth priors for unsupported frames (`--fill_scale`, `v9pfu`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ b4949cb plus uncommitted `mono_prior.py --fill_scale`,
  `run_v8.py --prior_args`
- **Why:** Tayyab inspected R-081 in the viewer: coherent only from the recorded angles, off-path the splat depth
  looks wrong. `mono_prior.py` aligns Metric3D to each frame's SfM points and gives frames with < 5 points **no**
  depth / normal prior (`valid` all false): 77 of 622 training frames of `work_v9pfq_sfm`, 19 of 37 at 45 – 60 s, 25
  of 104 at 60 – 90 s, 17 of 132 at 150 – 190 s, i.e. no geometry guidance exactly where tracking failed. Plan step
  chosen by Tayyab ("ok try 1."): give those frames a scale interpolated in time from well-fitted neighbours.
- **Code:** `mono_prior.py --fill_scale`: after the normal pass, frames with < 5 SfM points get scale =
  exp(interp over time of log median(z_sfm / z_mono) of frames with >= 20 inliers and residual < 15 %), shift 0,
  normals from that depth, `valid` set; the leave-one-out error of the interpolation is printed. `run_v8.py
  --prior_args` passes it.
- **Dataset:** as R-090 (`work_v9pfz` → `work_v9pfu`, `work_v9pfh_sfm` → `work_v9pfu_sfm`, raw keyframes, split
  `s10_test.txt`)
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r092.sh` (log `r092.log`): R-090's command with tag `v9pfu` and
  `--prior_args "--fill_scale"`; then `eval_offpath.py` and `eval_align.py` with R-082 and R-090
- **Goal:** better depth off-path (Tayyab's observation) without losing the training views; judged by aligned
  held-out PSNR, the blocked-view count and the room-centre sheet (`centre.jpg`), plus Tayyab in the viewer.
- **Start → end:** 16:55 → 17:50 (`r092b.sh`: export 0.01, prior 3.66, init 2.18, train 23.33, ply 0.67 min, total 29.9;
  evaluations 25 min)
- **Errors during the run:**
  - First start: `run_v8.py: error: argument --prior_args: expected one argument`: argparse takes a value that starts
    with `--` and has no space (`--fill_scale`) for an option (`--train_args "--path_prune 0.1"` passes because of
    the space). Failed before any processing (copies done). Fix: `--prior_args=--fill_scale`, rerun from the
    undistort step (`r092b.sh`). Resolved: `r092b.sh` ran to the end.
- **Result:** `fill_scale: 77 frames without SfM support got a time-interpolated scale from 434 well-fitted frames;
  leave-one-out scale error on those: median 5.3 %, p90 16.9 %` (the fitted frames' own alignment error: median
  5.9 %). 14,477 Gaussians path-pruned; `→ work_v9pfu_sfm/gs_v9pfu/splat.ply`, 591,387 splats. `eval_r092/`:

  | Model | PSNR | SSIM | Flatness cm (unblocked) | Blocked | PSNR aligned | SSIM aligned | Correction median |
  |---|---|---|---|---|---|---|---|
  | R-082 | 20.80 | 0.874 | 9.65 | 7 | 22.65 | 0.885 | 2.02° |
  | R-090 (pruning) | 21.10 | 0.868 | 9.92 | 0 | 22.52 | 0.878 | 2.02° |
  | R-092 (pruning + fill) | 20.64 | 0.872 | **6.77** | 0 | 22.26 | 0.880 | **1.62°** |

  Aligned per stretch R-082 / R-090 / R-092: still 24.90 / 24.87 / 24.35; 22 – 25 s 26.44 / 26.47 / 25.91; 51 – 53 s
  21.59 / 22.72 / 21.97; 78 – 81 s 23.63 / 23.96 / 23.81; 106 s 29.12 / 28.49 / 28.79; 134 – 137 s 17.55 / 17.07 /
  16.91; 162 – 165 s 22.40 / 21.20 / 21.50; 186 s 14.88 / 15.75 / 14.15. Room-centre views (`eval_r092/centre.jpg`,
  never visited by the camera): at 90° and 180° R-092's walls have fewer streaks / floaters and a straighter door
  edge than R-082 / R-090; the 0° and 270° views are a plain wall in all three.
- **Verdict:** kept for Tayyab's inspection. Flatness improves by 3.1 cm with no blocked views (twice the 1.5 cm
  run-to-run spread, and not a sheet artefact this time), held-out views need a smaller pose correction (1.62° vs
  2.02°), aligned SSIM is level, aligned PSNR is 0.26 dB lower (about the run-to-run spread). The geometry is better;
  the colour fit is not. One run.

### R-093 · 2026-11-21 · scan_009_057ed3beb4fc: 11.a VGGT feasibility test (42 – 63 s)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC (8 GB)
- **Branch / commit:** `docs/featureless-tracking-plan` @ cd1b566 plus uncommitted `src/arcore3dgs/vggt_chunk.py`,
  D-081
- **Software:** VGGT (`facebookresearch/vggt` @ a288dd0, weights `model.pt` 4.7 GB) from
  `C:/Users/tyb/.cache/buildscan/` (outside the repo; D-081), run in `nerfstudio-env` (torch 2.1.2+cu121; VGGT lists
  2.3.1) with its small helper packages from `vggt_deps`; bf16 autocast; weights loaded with `weights_only=True`.
- **Dataset:** scan_009, undistorted training images of `work_v9pfu_sfm` (R-080's cameras), 32 of the 65 keyframes
  between 42 and 63 s (37 lie in 45 – 60 s); reference model R-080 (`work_v9pfy_sfm/sparse_vt_pba_adapt`); Metric3D
  priors of R-092 (`work_v9pfu_sfm/mono_prior`, filled scales)
- **Command(s):** `nerfstudio-env/Scripts/python.exe src/arcore3dgs/vggt_chunk.py $S $S/work_v9pfu_sfm
  $S/work_v9pfy_sfm/sparse_vt_pba_adapt $S/vggt_r093 --vggt_dir …/vggt --weights …/vggt_weights/model.pt --t0 42 --t1
  63 --n 32 --bg_json $S/gyro_loop_bias.json --calib $S/work_v9pfz_sfm` (log `dataset/…/vggt_r093.log`)
- **Goal:** plan §11.a: can VGGT place the textureless frames? Checks: its relative rotations against the gyro, its
  camera centres against R-080 where R-080 has image support, and whether its depth maps agree across frames better
  than the per-frame Metric3D priors (the suspected cause of the wrong off-path depth).
- **Start → end:** start of the first try not recorded (stopped after > 10 min, see errors); the working runs finished at
  18:17 (8 frames, 26 s), 18:18 (32 keyframes, 22 s) and 18:21 (65 video frames, 43 s) (file times)
- **Errors during the run:**
  - First try (32 keyframes): after > 10 min the GPU sat at 7.8 of 8 GB, 100 % busy, no output: the model was moved to
    the GPU in fp32 (1.26 B parameters, ~5 GB of weights), so with the activations the Windows driver spilled into
    system RAM. Stopped (TaskStop + the python process). Fix in `vggt_chunk.py`: weights in bf16, the unused point
    and track heads dropped. Then 8 frames: 26 s, peak 3.3 GB; 32 frames: 22 s, 4.0 GB; 65 frames: 43 s, 5.7 GB.
- **Result 1, 32 keyframes 42 – 63 s** (`vggt_r093/`, log `vggt_r093.log`):
  - Per step against R-080 (whose rotations follow the gyro): 42 – 47.5 s (30 – 520 SfM observations per frame)
    VGGT's step rotation is within 0.4 – 3.5° (confidence ~2.1); from 51 s (0 – 3 observations) 20 – 75° off per step
    (confidence 1.0, its lowest) and the chunk never recovers (110 – 179° off frame 0 by the end). The keyframes are
    sparse exactly in the blank stretch: 3.5 s gaps (47.5 → 51.0 s, 55.2 → 57.8 s) with 64° and 51° of turning
    between neighbours, so this part was unfair to VGGT (hence result 2).
  - Positions: Sim3 on 19 frames with ≥ 20 observations, residual median 0.52 units (R-080's step between these
    frames 0.12): VGGT and R-080 do not agree well even where both have image support; on the 13 weak frames 2.0
    units apart (not meaningful given result 2).
  - **Depth consistency** (frame i's depth moved into frame j, 90 pairs 1 – 3 apart, median relative error): **VGGT
    5.3 %** with its own poses; **Metric3D priors (R-092, per-frame scales) with R-080's poses 15.1 %** (75 pairs with
    valid priors). Supports §11's diagnosis that the current depth guidance contradicts itself between frames.
- **Result 2, 65 video frames every 0.25 s, 44 – 60 s** (`--video_step 0.25`, `vggt_r093_video/`, raw video frames):
  VGGT step rotation vs the gyro, median / max per 2 s bin (gyro step ~4 – 7°): 44 – 46 s 0.63 / 1.2° (confidence
  3.28); 46 – 48 s 0.91 / 1.5° (3.22); 48 – 50 s 3.50 / 8.6° (1.93); 50 – 52 s 3.55 / 6.6° (1.50); 52 – 54 s 4.16 /
  10.2° (1.61); 54 – 56 s 4.87 / 61.4° (1.38); 56 – 58 s 9.90 / 18.0° (1.11); 58 – 60 s 10.00 / 91.8° (1.02). Depth
  consistency 2.5 % (189 pairs). Even with dense, overlapping frames VGGT stops following the camera on the blank
  wall (errors as large as the steps themselves) and says so (confidence at its floor).
- **Verdict:** answers §11.a: **VGGT cannot place the blank-wall frames** (at 518 px on the 8 GB card): rotation is
  better from the gyro, and nothing here supports its positions there. What it does give: depth maps that agree
  across frames about 3× better than the per-frame Metric3D priors on the textured parts. So §11.d uses the room
  planes only; §11.c can use VGGT depth (chunk-wise, scaled to the SfM points) where its confidence is high and the
  planes elsewhere. Extra folder: `vggt_r093_try8/` (the 8-frame memory test).

### R-094 · 2026-11-21 · scan_009_057ed3beb4fc: scale drift corrected with the room height (`v9psc`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 68b12e7 plus uncommitted `room_planes.py`, `scale_drift.py`
- **Found while fitting the room planes (11.b, first try `room_planes_v1/`):** `room_planes.py` on `work_v9pfu_sfm`
  gave 60 planes, among them 5 "floors" between −1.7 and −3.5 and ceilings between 0.3 and 4.1 units. Per 10 s
  of the walk the camera's height in the model stays ~0.1 units, but its distance to the floor (from the depth
  priors, scaled to the SfM points) falls from 4.85 (0 – 10 s) to 3.5 (30 – 40 s), 3.1 (70 – 80 s) and 2.3
  (130 – 140 s); to the ceiling from 3.8 – 4.5 (0 – 40 s) to 2.0 – 2.7 (60 – 140 s). Floor + ceiling seen in the
  same frame (room height): 8.3 / 7.6 units at 20 – 40 s, 4.6 at 130 – 140 s. Model units per Metric3D metre (raw
  Metric3D depth is roughly metric): ~2.7 – 5.3 at 20 – 50 s, ~1.4 – 2.7 after 60 s (10 – 20 s and 180 – 190 s are
  close-ups where Metric3D is known to fail). **The camera path's scale drifts ~2× along the walk** (positions from
  the accelerometer + pair directions, R-071 → R-080), so each part of the room is built at its own size: views
  agree only near where they were taken. This is a more direct explanation of the off-path look than §11's
  per-frame depth-scale point.
- **Code:** `scale_drift.py`: per well-fitted frame (>= 20 SfM inliers, prior residual < 15 %) the distances to its
  horizontal planes (floor / ceiling); fit log distance = constant (floor or ceiling) + log s(t), s piecewise linear
  (knots 10 s, smoothness 3, Huber); rescale every path step by 1 / s(t); re-triangulate every point; check the
  model-units-per-Metric3D-metre ratio per 10 s bin before / after.
- **Command(s):** `python src/arcore3dgs/scale_drift.py $S/work_v9pfy_sfm/sparse_vt_pba_adapt $S/work_v9pfu_sfm
  $S/work_v9pfy_sfm/sparse_scalefix` (12 s); `prior_ba.py $S/work_v9pfy_sfm/sparse_scalefix $S/work_v9pfl
  …/sparse_scalefix_pba --adapt_n 150 --loose_t0 2 --loose_t1 30 --iters 150 --colmap …` (as R-080, 2.1 min); then
  `dataset/scan_009_057ed3beb4fc/r094.sh` (log `r094.log`): `work_v9pfz` → `work_v9psc`, `sparse_scalefix_pba` →
  `work_v9psc_sfm/sparse/0`, `sfm_colmap.py --stage {undistort, export} --sim3 none`, `run_v8.py --tag v9psc
  --from_stage export --pose_free --init fmvs --planar 0.2 --blur 0.0222 --pgsr --split s10_test.txt --train_args
  "--path_prune 0.1"` (= R-090 on the corrected cameras); evaluations with R-082 and R-090; `room_planes.py` on the
  new priors
- **Scale correction result:** 339 floor / ceiling distances (149 / 190); s(t) at the knots 0 s 1.66, 10 s 1.55,
  20 s 1.49, 30 s 1.39, 40 s 1.24, 50 s 1.10, 60 s 0.96, 70 s 0.98, 80 s 1.06, 90 s 1.03, 100 s 0.94, 110 s 0.83,
  120 s 0.78, 130 s 0.82, 140 s 0.87, 150 s 0.80, 160 s 0.66, 170 s 0.69, 180 s 0.84, 190 s 1.00; residual median
  16.2 % (log distance; includes the hand height changing). Path length 57.9 → 62.7 units. 29,587 points
  re-triangulated, 1,541 dropped. Model units per Metric3D metre per 10 s bin, before → after: 0 – 10 s 2.77 → 1.90;
  20 – 30 s 2.68 → 1.88; 30 – 40 s 5.13 → 3.83; 40 – 50 s 5.29 → 4.42; 60 – 70 s 1.79 → 1.84; 70 – 80 s 2.11 → 2.03;
  80 – 90 s 1.34 → 1.28; 90 – 100 s 2.18 → 2.13; 100 – 110 s 2.67 → 3.07; 110 – 120 s 2.41 → 2.92; 120 – 130 s 1.48 →
  1.85; 130 – 140 s 1.79 → 2.10; 140 – 150 s 2.06 → 2.44; 150 – 160 s 1.40 → 2.10; 160 – 170 s 1.36 → 2.02; 170 – 180 s
  2.09 → 2.61; 180 – 190 s 1.79 → 1.97 (10 – 20 s 14.18 → 23.17 and 50 – 60 s 0.16 → 0.17: Metric3D unreliable there);
  spread across bins (p90 / p10) **3.81 → 2.29**. 30 – 50 s stays high (3.8 – 4.4): not explained. Prior BA:
  reprojection 1.11 → 1.10 px (R-080: 1.13), relative rotation vs the gyro prior median 0.062°, 622 cameras (3D obs
  median 108; 45 – 60 s: 36 cameras, median 1).
- **Goal:** one room size along the whole walk; then one set of room planes (11.b) and consistent depth (11.c).
- **Start → end:** 18:37 → 19:06 (export 0.01, prior 3.56, init 1.43, train 23.05, ply 0.58 min, total 29.2);
  `→ work_v9psc_sfm/gs_v9psc/splat.ply` (129 MB). Export kept 600 frames (R-090: 622). sfm_scale_check: ratio median
  2.381 units per Metric3D metre, verdict "ok", close-up blocks frame_00395 (5.07×) and frame_05554 (7.30×).
- **Paused** at Tayyab's request ("pause at the next stopping point") right after the export: the script was stopped
  as `eval_offpath.py` started (19:06), so **no evaluation yet**. Not run: `eval_offpath.py` / `eval_align.py`
  (note: the script compared R-082 / R-090 on R-094's corrected poses, which is wrong, since those models live in the
  uncorrected coordinates; when resumed, R-094 is scored on its own and against R-090's own numbers: 21.10 / aligned
  22.52) and `room_planes.py` on `work_v9psc_sfm`. Then 11.c (`plane_prior.py`, written, not run).
- **Errors during the run:** `prior_ba.py` first stopped at the end (`FileNotFoundError: …sparse_scalefix
igs.txt`):
  `scale_drift.py` wrote only cameras / images / points; fixed (it now copies `rigs.txt` and `frames.txt`), files
  copied by hand, rerun ok.
- **Resumed 2026-11-21 (Tayyab: "ok claude you can resume").** Errors: `eval_offpath.py` and `eval_align.py` stopped
  with `KeyError: 'frame_01537'`: the export dropped 3 held-out frames (jump filter); both tools now skip held-out
  names not in the model and say how many.
- **Result:** `eval_offpath.py` (own poses, 66 of 69 held-out frames): PSNR 20.85, SSIM 0.865, 0 blocked, flatness
  11.98 "cm" (model units × 100: not comparable with the uncorrected models, whose scale differs); `eval_align.py`:
  aligned **22.59**, SSIM 0.874, correction median 2.36°. R-090 on the same 66 frames (its own poses): aligned 22.63.
  Per stretch R-090 → R-094: still 0 – 17 s 24.87 → 25.09; 22 – 25 s 26.47 → 25.75; 51 – 53 s 22.99 → 20.84; 78 – 81 s
  23.96 → 23.23; 106 s 28.49 → 27.73; 134 – 137 s 17.07 → 18.29; 162 – 165 s 21.65 → 22.76; 186 s 15.75 → 15.85.
  `room_planes.py` on `work_v9psc_sfm` (`room_planes_v9psc/`): 57 planes; floor / ceiling height per 20 s: floor
  −2.35 … −3.39 and ceiling 2.6 … 3.4 for 20 – 160 s (before: floor −2.2 … −3.4, ceiling 2.0 … 4.2; room height
  5.0 – 6.0 units instead of 4.6 – 7.6); 0 – 20 s still large (floor −4.63, only 7 floor measurements) and 40 – 60 s
  meaningless (floor −10); walls still split into parallel copies (horizontal drift, which the room height cannot see).
- **Verdict:** kept as the camera model for 11.c; the vertical scale is more uniform, the image scores are unchanged
  overall (better late in the walk, worse in 22 – 25 s / 51 – 53 s / 78 – 81 s). One run.

### R-095 · 2026-11-21 · scan_009_057ed3beb4fc: 11.c priors from the room planes (`v9ppl`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 6408fae plus uncommitted eval fixes and `plane_prior.py`
  (ghost-plane guard)
- **Dataset:** `work_v9psc` → `work_v9ppl`, `work_v9psc_sfm` → `work_v9ppl_sfm` (without the model, eval and the
  `undist_fast/images` junction); R-094's cameras, split, Metric3D priors; room planes `room_planes_v9psc/room_planes.json`
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r095.sh` (log `r095.log`): `plane_prior.py --work …/work_v9ppl_sfm
  --planes …/room_planes_v9psc/room_planes.json --min_frames 15`; `run_v8.py --tag v9ppl --from_stage init` with
  R-094's recipe (so the rewritten priors are not recomputed); `eval_offpath.py`, `eval_align.py` on its own poses
- **Goal:** plan §11.c: depth guidance that agrees across frames (R-093: neighbouring Metric3D priors disagree by
  15.1 %); compared with R-094 (same cameras, per-frame priors).
- **Start → end:** 20:00 → 20:36 (plane priors 1.8 min; init 1.39, train 22.23, ply 0.55 min; evaluations 17 min)
- **Errors during the run:** none.
- **Result:** `plane_prior.py`: 31 planes with >= 15 frames; 600 frames; scale change median 0.866 (p10 0.346, p90
  1.005); trusted (plane) pixels median 21 %; no frame without a prior gained one. **Depth disagreement between
  neighbouring frames (every 3rd frame, 1 – 2 apart, median): 6.8 % → 3.6 %.** Scale change per 20 s (median / p10):
  0 – 20 s 0.74 / 0.56; 20 – 40 s 0.70 / 0.37; **40 – 60 s 0.14 / 0.05**; 60 – 80 s 0.80 / 0.45; 80 – 100 s 1.00 / 0.77
  (0 % trusted); 100 – 120 s 0.85 / 0.58; 120 – 140 s 0.66 / 0.26; 140 – 160 s 1.00 / 0.77; 160 – 180 s 0.99 / 0.80;
  180 – 200 s 1.00 / 0.96. `→ work_v9ppl_sfm/gs_v9ppl/splat.ply`, 542,994 splats. `eval_r095/`: PSNR 19.94 (R-094
  20.85), SSIM 0.850 (0.865), 0 blocked; aligned **21.53** (R-094 22.59 on the same 66 frames), SSIM 0.869.
  Aligned per stretch R-094 → R-095: still 25.09 → 25.09; 22 – 25 s 25.75 → 24.01; **51 – 53 s 20.84 → 22.90**;
  78 – 81 s 23.23 → 20.75; 106 s 27.73 → 28.46; 134 – 137 s 18.29 → 17.12; 162 – 165 s 22.76 → 22.21; 186 s 15.85 →
  15.59.
- **Verdict:** rejected. The priors agree better between frames, but with a fragmented plane set: R-094's model
  still has parallel copies of walls (horizontal drift), each frame takes the nearest plane its rays hit, and many
  frames were shrunk towards planes in front of the real wall (40 – 60 s by 0.14, where the poses rest on the
  sensors; 20 – 40 s and 120 – 140 s by ~0.7). Consistent guidance only helps once the room is one room: 11.c needs
  the horizontal drift fixed first (11.d).

### R-096 · 2026-11-22 · scan_009_057ed3beb4fc: 11.d loops closed with the long-range image pairs (`v9plp`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ a0a6c7f plus uncommitted `loop_path.py` and
  `scale_drift.py` (re-triangulation moved into `read_model` / `write_model`; output on R-094's input checked
  byte-identical)
- **Found before the run (2026-11-22):** R-094's camera model has almost no point tracks between distant times: of
  29,207 points, 1,327 span >= 60 s (1,198 of them 0 – 20 s ↔ 180 – 200 s, the start / end loop), 262 span 20 – 60 s.
  The bundle adjustment never sees the places the walk revisits. The evidence exists in rot_sfm's pair-direction
  cache (`work_v9pfy_sfm/pair_directions_dt300_par1_bg.json`): 6,148 pairs in the model, of them 905 at 5 – 20 s,
  432 at 20 – 60 s and 852 at >= 60 s apart (e.g. 142 pairs 100 – 120 s ↔ 140 – 160 s). Angle between each pair's
  direction and the camera path, dt >= 60 s (median / p75): R-080's path 5.17 / 11.39°, **R-094's path 7.20 /
  28.56°** (the room-height correction bent the path against the loops), rot_sfm's initial path 5.65 / 15.75°
  (scratchpad `loop_resid.py`). The wall planes (`room_planes.py`) were tried first as the drift signal and judged
  too noisy: plane normals of one frame scatter by 6.6° (median, 303 frames with >= 2 walls).
- **Code:** `loop_path.py`: camera centres solved again (rotations kept) with the input path's steps as the shape
  (sigma 0.01 + 0.05 × step), the pairs >= 5 s apart as direction constraints (sigma 5°, Cauchy), a rotation from
  rot_sfm's world to the model's fitted on the < 5 s pairs; 20 % of the loop pairs held out for a validation solve;
  points re-triangulated.
- **Command(s):** `python src/arcore3dgs/loop_path.py $S/work_v9pfy_sfm/sparse_scalefix_pba $S/work_v9psc_sfm
  $S/work_v9pfy_sfm/pair_directions_dt300_par1_bg.json $S/work_v9pfy_sfm/sparse_loop2`; `prior_ba.py
  $S/work_v9pfy_sfm/sparse_loop2 $S/work_v9pfl $S/work_v9pfy_sfm/sparse_loop2_pba --pair_priors …/sparse_loop2/loop_pairs.json --adapt_n 150 --loose_t0 2
  --loose_t1 30 --iters 150 --colmap …` (as R-080 / R-094); then `dataset/scan_009_057ed3beb4fc/r096.sh` (log
  `r096.log`): `work_v9pfz` → `work_v9plp`, `sparse_loop2_pba` (see below) → `work_v9plp_sfm/sparse/0`, `sfm_colmap.py --stage
  {undistort, export} --sim3 none`, `run_v8.py --tag v9plp` with R-094's recipe; `eval_offpath.py`, `eval_align.py`
  (own poses), `room_planes.py`
- **Goal:** plan §11.d: the walls seen at different times coincide (one room instead of parallel copies); compared
  with R-094 (aligned 22.59) and R-090 (22.63) on the same held-out frames.
- **Start → end:** 01:43 (loop solve) → 02:30 (loop solve + BA 7 min incl. the failed first BA; copy / undistort /
  export 01:52 – 01:53; prior 3.45, init 1.67, train 22.46, ply 0.63 min, total 28.3; evaluations + room planes 9 min)
- **Errors / changes during the run:**
  1. 01:45 prior BA: no error, but it **undid most of the loop closure**: `sparse_loop` → `sparse_loop_pba`, angle of
     the >= 60 s pairs median 1.96 → 5.96°, p75 4.50 → 13.03° (it sees only short tracks and drifts again). Fix:
     `prior_ba.py --pair_priors` (new): the loop pairs the solved path agrees with (< 15°, 2,036 of 2,189, written by
     `loop_path.py` as `loop_pairs.json`) keep their relative position as a prior, sigma 0.02 + 0.1 × distance.
     Rerun as `sparse_loop2` (same solve) → `sparse_loop2_pba` (2.9 min). Also tried `--loop_s1 0.05`
     (`sparse_loop2_pba05`): about the same (median 3.22°, p75 7.16°), rotations moved more (median 1.55° vs 1.17°);
     not used. Logs `r096_loop.log`, `r096_pba.log`, `r096_loop2.log`, `r096_pba2.log`, `r096_pba3.log`.
- **Loop solve result (`loop_path.py`, 10 s):** rotation rot_sfm world → model 90.57° (fitted on 3,940 short
  pairs); 2,189 pairs >= 5 s apart. Validation (20 % of them held out of the solve, never fitted), held-out pairs
  input → solved, median / p75: 5 – 20 s 6.47 / 10.47 → 2.88 / 5.66°; 20 – 60 s 3.28 / 7.77 → 2.07 / 3.90°;
  **>= 60 s 7.02 / 30.29 → 2.49 / 4.63°** (pairs < 5°: 42 → 78 %). Cameras moved median 0.51, p90 1.03, max 1.48
  units; path length 61.1 → 56.2; largest shifts at 10 – 40 s (z −0.5 … −0.9) and 110 – 120 s / 150 – 160 s (z +0.7 …
  +1.0). 26,997 points re-triangulated, 2,571 dropped.
- **After the prior BA with loop priors (`sparse_loop2_pba`):** reprojection median 1.08 px, p90 2.51 (R-094's BA
  1.10 px); pose change vs the solve: position median 0.159, p95 0.232; rotation median 1.17° (relative rotation vs
  the gyro prior median 0.050°); angle of all pairs, median / p75 (R-094 → R-096): 5 – 20 s 6.34 / 12.10 → 4.31 /
  9.05°; 20 – 60 s 3.33 / 8.50 → 2.21 / 4.69°; **>= 60 s 7.20 / 28.56 → 3.49 / 7.05°** (scratchpad `loop_resid.py`,
  one global rotation fitted on the short pairs per model).

- **Result:** `→ work_v9plp_sfm/gs_v9plp/splat.ply`, 544,401 splats. Export kept 581 frames (19 dropped by the
  jump filter, spread over 47 – 176 s; the loop solve used R-094's 600). `eval_offpath.py` (own poses, 63 of 69
  held-out frames; 6 dropped by the export): PSNR 21.27, SSIM 0.871, sharpness 0.34, flatness 6.57 "cm" (model
  units × 100; R-094 11.98, path ~15 % shorter in R-096), 0 blocked. `eval_align.py`: **aligned 23.63**, SSIM 0.888,
  correction median **1.57°** (R-094 2.36°: the held-out poses fit the model better). **On the 63 held-out frames
  both models have** (each on its own poses): raw PSNR 20.93 → 21.27, **aligned 22.67 → 23.63 (+0.96 dB)**,
  correction median 2.31 → 1.57°. Per stretch, aligned R-094 → R-096: still 0 – 17 s 25.09 → 25.79; 22 – 25 s
  25.75 → 25.76; 51 – 53 s 21.18 → 21.56; 78 – 81 s 23.23 → 23.47; 106 s 27.73 → 30.36; **134 – 137 s 18.29 →
  20.10; 162 – 165 s 23.12 → 25.13**; 186 s 15.85 → 20.12 (1 frame). No stretch worse. Run-to-run noise (R-088)
  ~0.1 – 0.25 dB overall, so the gain is well beyond it (one run).
  Wall offsets (scratchpad `wall_obs.py` / `plot_obs.py`, per axis / side the number of 0.15-unit offset bins that
  hold 80 % of the trusted wall pixels, R-094 → R-096): X+ 12 → 9, X- 13 → 16, Z+ 14 → 11, Z- 24 → 17, floor 8 → 9,
  ceiling 7 → 8. The far Z- wall seen at 0 – 25 s moved from 5.3 – 7.7 to 3.3 – 4.3 units, matching the later views
  (3.8 – 4.8); 40 – 47 s still 5.5 – 7.3. `room_planes.py` (`room_planes_v9plp/`): 54 planes (R-094 57). Residual
  scale drift (`scale_drift.py` measurement only, nothing written into the run): s(t) 0.85 – 1.18 over 0 – 180 s
  (R-094's own: 0.83 – 1.46), model units per Metric3D metre spread across 10 s bins 2.04 (R-094 2.42); applying
  the room-height correction again would raise it to 2.58, so it was not applied.
  Off-path views (new `offpath_views.py`, `offpath_views_r096/`: 8 views from the room centre + a top view of the
  slice camera height −1 … +0.5): R-096 shows a coherent room in 6 of 8 directions (doors, walls, corridor), R-094 /
  R-090 mostly blank close walls there (each model's own centre, so not the identical point); in the top view the
  walked area of R-090 / R-094 is crossed by wall slabs (ghost copies), R-096's is mostly clear; walls still thick.
- **Verdict:** **kept: first clear gain of the featureless work** (+0.96 dB aligned on the same frames, every stretch
  equal or better, off-path views more coherent). Not yet in the viewer. Next: a second matching round with these
  cameras (R-097).

### R-097 · 2026-11-22 · scan_009_057ed3beb4fc: 11.d second round, loop pairs chosen and matched with R-096's cameras (`v9plm`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ a0a6c7f plus uncommitted R-096 code and new `loop_match.py`,
  `loop_path.py --model_frame`
- **Dataset:** R-096's cameras (`work_v9pfy_sfm/sparse_loop2_pba`) and depth priors (`work_v9plp_sfm/mono_prior`);
  ALIKED database of the keyframes `work_v9pfm_sfm/database.db` (copied, not changed)
- **Command(s):** `python src/arcore3dgs/loop_match.py $S/work_v9pfy_sfm/sparse_loop2_pba $S/work_v9plp_sfm
  $S/work_v9pfm_sfm/database.db $S/work_v9pfy_sfm/loop_match2` (pairs >= 5 s apart whose depth-prior cells overlap
  >= 30 %, viewing directions within 60°, not matched before, <= 8 per keyframe, <= 4,000; ALIKED + LightGlue with
  `matches_importer`; directions of all verified pairs in the model's world); `loop_path.py
  …/sparse_loop2_pba $S/work_v9plp_sfm …/loop_match2/pair_directions.json …/sparse_loop3 --model_frame`; `prior_ba.py
  … --pair_priors …/sparse_loop3/loop_pairs.json` → `sparse_loop3_pba`; then `r097.sh` as R-096 with tag `v9plm`
- **Goal:** walls still thick in R-096 (several Z- wall offsets 3.1 – 4.8); more loop pairs where the walk revisits
  a surface; compared with R-096 (aligned 23.63 on 63 held-out frames).
- **Start → end:** 02:34 (matching) → 03:17 (matching + directions 1.6 min; loop solve 10 s; BA 1.1 min; copy /
  export 02:38; prior 3.55, init 1.38, train 22.64, ply 0.57 min, total 28.7; evaluations / views 10 min)
- **Errors during the run:**
  1. 02:34 `loop_match.py` stopped after matching: `TypeError: a bytes-like object is required, not 'NoneType'`
     (keypoint rows without data for images with no keypoints) → skipped such rows; rerun (the first 482 pairs had
     already been matched into the copy, so the second call chose 1,570 more with `--min_overlap 0.2 --voxel 0.4
     --per_frame 12`). Logs `r097_match.log`, `r097_match2.log`.
  2. 02:36 `loop_path.py --model_frame` stopped (`AxisError`: no short pairs to fit the rotation on) → the rotation
     fit is skipped with `--model_frame`; rerun.
- **Matching / solve result:** 3,425 candidate pairs not matched before; 482 + 1,570 matched; of the second call's
  1,570, 1,095 verified, 1,031 with a direction. Directions >= 5 s in total (old + new, recomputed with R-096's
  rotations): 3,161 (5 – 20 s 1,101; 20 – 60 s 696; >= 60 s 1,364). Loop solve on R-096's cameras: held-out pairs
  >= 60 s median 2.35 → 0.94°, p75 5.22 → 1.91°; cameras moved median 0.114, max 0.267 units; 3,037 of 3,161 pairs
  agree (< 15°). Prior BA: reprojection 1.07 px; position change median 0.059.
- **Result:** `→ work_v9plm_sfm/gs_v9plm/splat.ply`, 568,732 splats; export 581 frames; 63 of 69 held-out frames.
  `eval_offpath.py`: PSNR 20.80, SSIM 0.863, flatness 6.07, 0 blocked; `eval_align.py`: aligned **22.93**, SSIM
  0.878, correction median 2.21°. On the 63 common frames, aligned R-094 / R-096 / R-097: 22.67 / **23.63** / 22.93.
  Per stretch R-096 → R-097: still 25.79 → 25.75; 22 – 25 s 25.76 → 26.86; 51 – 53 s 21.56 → 22.11; 78 – 81 s 23.47 →
  23.48; 106 s 30.36 → 28.80; **134 – 137 s 20.10 → 15.81** (corrections up to 12.4°, still 15 – 16 dB after
  alignment: the area is built wrongly); 162 – 165 s 25.13 → 26.04; 186 s 20.12 → 19.65. 91 of the new pairs touch
  125 – 145 s, 38 of them linked to 140 – 160 s. `room_planes.py`: 58 planes. Off-path views in
  `offpath_views_r097/`.
- **Verdict:** rejected. Better in four stretches but one stretch broken, most likely by wrong matches among the new
  pairs (the loop pairs are not checked against anything but their own agreement); the second round needs a
  stricter pair check before it can be used. R-096's cameras stay.

### R-098 · 2026-11-22 · scan_009_057ed3beb4fc: 11.c second form, contradicted prior pixels dropped, on R-096's cameras (`v9pcs`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 7fdfc92 plus uncommitted `prior_consistency.py`
- **Dataset:** `work_v9plp` → `work_v9pcs`, `work_v9plp_sfm` → `work_v9pcs_sfm` (without the model, eval and the
  `undist_fast/images` junction): R-096's cameras, split and Metric3D priors
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r098.sh` (log `r098.log`): `prior_consistency.py --work
  …/work_v9pcs_sfm --pairs …/work_v9pfy_sfm/sparse_loop2/loop_pairs.json` (3 time neighbours each side + up to 6 loop
  partners; a prior pixel is switched off when other views see free space in front of it at least as often as they
  agree, tolerance 10 %); `run_v8.py --tag v9pcs --from_stage init` with R-096's recipe; `eval_offpath.py`,
  `eval_align.py` (own poses), `offpath_views.py` with R-096
- **Goal:** depth guidance that does not contradict itself across time without forcing it onto planes (R-095).
  Dry run on R-096's priors: depth disagreement loop partners 12.4 → 9.1 % median, time neighbours 3.5 → 2.9 %;
  18.9 % of the valid prior pixels dropped (some frames ~50 – 58 %). Compared with R-096 (aligned 23.63, 63 frames).
- **Start → end:** 03:17 → 03:51 (copy + consistency filter 1.2 min; init 1.63, train 21.81, ply 0.56 min, total
  24.0; evaluations / views 8 min)
- **Errors during the run:** none.
- **Result:** filter as the dry run: 11,597,123 of 61,268,191 valid prior pixels dropped (18.9 %); disagreement
  time neighbours 3.5 → 2.9 %, loop partners 12.4 → 9.1 %. `→ work_v9pcs_sfm/gs_v9pcs/splat.ply`, 521,335 splats.
  `eval_offpath.py` (63 frames): PSNR 21.59 (R-096 21.27), SSIM 0.871 (0.871), sharpness 0.41 (0.34), flatness 8.54
  (6.57), 0 blocked. `eval_align.py`: aligned **23.61** (R-096 23.63 on the same 63 frames), SSIM 0.892 (0.888),
  correction median 1.22° (1.57°). Per stretch R-096 → R-098: still 25.79 → 25.85; 22 – 25 s 25.76 → 26.27; 51 – 53 s
  21.56 → 21.86; 78 – 81 s 23.47 → 23.76; 106 s 30.36 → 29.69; 134 – 137 s 20.10 → 19.82; 162 – 165 s 25.13 → 24.02;
  186 s 20.12 → 19.54. Off-path views (`offpath_views_r098/`): nearly the same as R-096.
- **Verdict:** inconclusive, not adopted: aligned PSNR equal within noise, small gains in raw PSNR / SSIM, flatter
  walls lost; R-096's recipe (no filter) stays the simpler one. One run.

### R-099 · 2026-11-22 · scan_009_057ed3beb4fc: R-096's recipe on all frames, for the viewer (`v9plf`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 6f4a003 (records uncommitted)
- **Dataset:** `work_v9pfz` → `work_v9plf`; R-096's cameras `work_v9pfy_sfm/sparse_loop2_pba` → `work_v9plf_sfm/sparse/0`
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r099.sh` (log `r099.log`): as `r096.sh` with tag `v9plf` and **no
  `--split`** (no held-out frames); `offpath_views.py` with R-096
- **Goal:** the model Tayyab looks at in the viewer: R-096's cameras and recipe with every frame in training
  (R-096 held out 69 frames). No held-out score possible.
- **Start → end:** 03:51 → 04:20 (copy / undistort / export 03:51 – 03:52; prior 3.36, init 1.64, train 22.16, ply
  0.58 min, total 27.9; views 4 s)
- **Errors during the run:** none.
- **Result:** `→ work_v9plf_sfm/gs_v9plf/splat.ply`, 513,603 splats; export 581 frames (19 dropped by the jump filter,
  as R-096), all used for training. No held-out score (no split). Off-path views (`offpath_views_r099/`): the same
  room-centre views as R-096. In the viewer as `scan-009-loops` (`prototype/web-ui/public/splats/scan009_v9plf.spz`,
  9.8 MB, local only). Free disk on C: after the run: 4.2 GB (`df`).
- **Verdict:** kept as the scan_009 model to look at; not yet inspected by Tayyab.

### R-100 · 2026-11-22 · scan_009_057ed3beb4fc: floaters removed from R-096's model with free-space evidence (no retraining)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 9f59d9e (`clean_splats.py` changes committed after the run)
- **Dataset:** `work_v9plp_sfm` (R-096), its `splat.ply` (not changed; output `gs_v9plp/splat_clean_r100.ply`)
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r100.sh` (log `r100.log`): `clean_splats.py --mono 1 --mono_tol 0.2
  --exclude offpath_test.txt --max_depth 20` (evidence: depth priors and BA points of every 2nd training frame,
  the 69 held-out frames left out; a splat is dropped when >= 3 views see through it and none sees it as a surface,
  or no view sees it, or it is < 0.2 units from the camera path); then `eval_align.py` (R-096 vs cleaned, the same
  held-out frames) and `offpath_views.py`
- **Goal:** plan step 1 after Tayyab's look at R-099 (2026-11-22): floating splats in the bathroom doorway block the
  view inside. Remove splats in space the cameras looked through, without losing held-out quality.
- **Start → end:** 13:16 → 13:54 (cleaning 10 s each; `eval_align.py` 17 min for two models; off-path views 5 s;
  variants `r100b.sh` / `r100b.log` 13:34 → 13:54)
- **Errors during the run:** none. Planned run changed before it started: `clean_splats.py` needed stereo depth
  (`depth_mvs/`, `mvs_mask/`, `depth_scale`), which sensor-path models do not have; with no stereo views its "never
  in view" test would have dropped every splat. Added `--mono`, `--exclude`, `--max_depth`, BA points projected with
  the frame camera (stored uv belong to a 1080-px-high image, frames are 1048). A numpy RuntimeWarning (cast of
  points behind the camera to int) is harmless: those points are masked by z > 0.1.
- **Result:** evidence from 260 prior views and 409 BA views (69 held-out frames excluded). Both rules: 21,000 of
  544,401 splats dropped (see-through 10,485, < 0.2 units from the camera path 9,948, never in view 566). Where
  (`offpath_views_r100/dropped_plan.png`, scratch `plot_dropped.py`): the see-through splats sit in the middle of the
  room at y 0.5 – 2.5 (cameras at y 0.15 median, floor near y −2, ceiling near y 2.8), i.e. in the air above head
  height; 533 of ~12,900 floor splats in the room centre (y −2.5 – −1.5) were dropped too. Aligned PSNR, the same 63
  held-out frames (`work_v9plp_sfm/eval_r096/aligned_r100.csv`, `aligned_r100b.csv`):

  | Model | Aligned PSNR | SSIM | 0 – 5 s (3) | 20 – 25 s (14) | 134 – 138 s (15) | 160 – 166 s (7) |
  |---|---|---|---|---|---|---|
  | R-096 | 23.63 | 0.8881 | 28.25 | 25.76 | 20.10 | 25.12 |
  | both rules | 23.31 | 0.8832 | 27.16 | 24.99 | 20.28 | 24.46 |
  | see-through only (`_fl`) | 23.54 | 0.8859 | 28.25 | 25.76 | 20.08 | 24.51 |
  | camera-path radius only (`_near`) | 23.40 | 0.8855 | 27.16 | 24.99 | 20.32 | 25.08 |

  The camera-path rule removes real surface where the camera came close to a wall (0 – 5 s, 20 – 25 s). The
  see-through rule costs 0.09 dB (3 frames > 0.5 dB worse, 160 – 166 s). Room-centre ring (`compare_ring.jpg`): the
  flat near surface seen at yaw 135 – 225 from the room centre gets holes (white: nothing behind it), it is not
  replaced by the far wall. **Bathroom doorway** (frame_03753, 125.1 s, a training frame; scratch `door_views.py`,
  `offpath_views_r100/door_125s.jpg`): R-096 renders the open doorway as a smear even from the frame's own pose, and
  from 0.7 units to the side; the cleaned model looks the same. Training-frame PSNR per 10 s (R-096, raw `images/`, no
  exposure correction, so only the relative values mean anything): 100 – 150 s median 16.8 – 18.0, elsewhere mostly
  19.3 – 24.5: the doorway stretch is the worst-fitting part of the walk, even on the frames trained on. Outputs:
  `work_v9plp_sfm/gs_v9plp/splat_clean_r100{,_fl,_near}.ply` (+ `_dropped.npz`), `offpath_views_r100/`.
- **Verdict:** rejected as the fix for the doorway: the doorway smear is not free-space floaters but the 100 – 150 s
  stretch fitting badly (cameras); the camera-path rule is harmful (−0.23 dB); the see-through rule alone is close to
  neutral (−0.09 dB) and only clears mid-air splats; not adopted. `clean_splats.py --mono` kept as a tool.

### R-103 · 2026-11-23 · (numbered R-085 until 2026-11-23, D-091) scan #6 fixture check sheet from R-059 (`r1119b6`), CPU only
- **Who / machine:** agent for Umair · this PC (Ubuntu, RTX 4000 Ada), while R-101 (`run-r071g6`, speed session) runs
  `patch_match_stereo` on the GPU; this run uses no GPU and a few MB of RAM (standard-library script).
- **Branch / commit:** `feature/step4-triage` (worktree `../BuildScan3D-step4`, from `origin/master` `8338680`)
- **Dataset:** R-059's `dataset/scan_006_1e457a214ce1/work_r1119b6_sfm/gs_r1119b6/semantic_v10/semantic.json` and
  `layout/layout.json` (read only). The sheet goes to a new folder `dataset/scan_006_1e457a214ce1/checks_r085/`, so
  R-059's run folder is not written.
- **Command(s):** `python3 src/arcore3dgs/fixture_checklist.py --semantic <gs_r1119b6>/semantic_v10/semantic.json
  --layout <gs_r1119b6>/layout/layout.json --out dataset/scan_006_1e457a214ce1/checks_r085/fixture_check.md
  --title "scan #6 (R-059, r1119b6)" --rejected`
- **Goal:** the scan #6 sheet for Umair (#21, plan 4.2), like the other rooms' sheets.
- **Start → end:** 11:22:41 → 11:22:41 (< 1 s)
- **Errors during the run:** none (exit 0).
- **Result:** `dataset/scan_006_1e457a214ce1/checks_r085/fixture_check.md` (137 lines): 11 fixtures, empty "missed"
  table, summary per class, and the 84 rejected candidates with their failed rule. Seen while reading it (not
  checked against the room): `light_switch_2` and `light_switch_5` are both on wall 0 at 1.00 m along, 0.76 / 0.75 m
  up (8 × 8 and 6 × 7 cm), so they may be one plate found twice; `power_socket_1` is at 1.88 m and `light_switch_4`
  at 0.49 m, unusual heights; `doorway_1` (wall gap) has 0 frames because it comes from the layout, not from 2D
  detections.
- **Verdict:** kept: the sheet is ready for Umair (#21).

### R-104 · 2026-11-23 · (numbered R-086 until 2026-11-23, D-091) Wall roughness in the mesh: how much and where (plan 4.12, #18), four rooms, CPU only
- **Who / machine:** agent for Umair · this PC (Ubuntu, RTX 4000 Ada); R-101 runs `patch_match_stereo` on the GPU
  meanwhile (no SfM running; ~23 GB RAM available). This run is CPU only (open3d + numpy, one mesh at a time, < 1 GB).
- **Branch / commit:** `feature/step4-triage` (worktree `../BuildScan3D-step4`)
- **Dataset:** `mesh/mesh_clean.ply` + `layout/layout.json` of scan #6 `gs_r1119b6` (R-059), scans #7 / #8 and
  newRoom `gs_r1119c` (R-057). Read only; scan #3 left out (Umair: poor recording).
- **Command(s):** `micromamba run -n bs-ns python <scratchpad>/r086_walls.py`: `mesh.py`'s `shell_flatness` (copied
  unchanged: robust plane per wall, median |deviation|, % within 1 cm), plus, for each wall, the share of its vertices
  > 2 cm off the plane per height band (0.15–1.0 m, 1.0–2.0 m, > 2.0 m) and per third along the wall, and the sign
  of the large deviations (into the room = something in front of the wall; behind = a recess or noise behind it).
- **Goal:** 4.12's open part: are rough walls rough everywhere (noise / real relief) or only in a band or stretch
  (furniture against the wall, a window, a board)? No ground truth needed; options for Umair afterwards.
- **Start → end:** 11:25:32 → 11:25:36 (3.4 s, peak RSS 0.79 GB); part 2 (`<scratchpad>/r086_hist.py`: signed
  deviation histogram in 1 cm bins and median offset per third, for six walls) a few seconds after.
- **Errors during the run:** none (exit 0).
- **Result:** the measure agrees with the earlier ones (scan #8 wall 1 1.55 cm = R-057; newRoom wall 3 2.88 cm, #18:
  2.86). 20 walls; median |deviation| ≤ 0.26 cm on 16 of them. The four rough ones:

  | Wall | Length | Median cm | > 2 cm off | in front / behind | Where | Shape |
  |---|---|---|---|---|---|---|
  | newRoom wall 3 | 4.57 m | 2.88 | 64.8 % | 32.4 / 32.4 % | every height band (79.7 / 68.6 / 48.1 %), every third | broad spread ±5 cm, no peak; median offset per third −0.45 / +1.10 / +1.59 cm; plane 1.47° off vertical (other walls 0.1–0.4°) |
  | scan #8 wall 1 | 6.03 m | 1.55 | 44.8 % | 24.2 / 20.6 % | every band, every third | several peaks (−3, 0, +4 cm); median offset per third −1.31 / **+2.45** / −0.27 cm: stretches at different depths |
  | scan #6 wall 5 | 0.74 m | 4.70 | 73.9 % | 33.2 / 40.7 % | every band; first two thirds | flat ±8 cm spread with a gap at +1 cm: two surfaces, not one plane |
  | newRoom wall 4 | 0.78 m | 1.23 | 24.8 % | 12.5 / 12.3 % | every band | (short jog, not histogrammed) |

  Walls with a little roughness have it in one place and mostly in front of the wall (things against it): e.g. scan #6
  wall 4 (2.32 m) 21 % in its first third, 19.9 % above 2 m, 7.6 of 8.6 % in front; newRoom wall 0 48.3 % below 1 m in
  its last third, 17.3 of 21.2 % in front, while its histogram keeps a sharp peak (62.6 % within ±1 cm).
- **Reading (not checked in the room):** the rough walls are not "noise on a flat wall" that a clean-up should flatten:
  scan #8 wall 1 and scan #6 wall 5 are stretches at different depths joined into one layout wall (scan #8 wall 1 got
  longer in R-057 when `--raised_max` dropped the corner furniture, 0.06 → 1.55 cm); newRoom wall 3 is bowed or
  leaning (offset rising 2 cm along it, 1.47° off vertical) with broad scatter, which may be real (curtain, cupboard
  fronts) or a poorly seen wall. Flattening these like `--clean_ceiling` would move real surfaces by several cm.
- **Verdict:** inconclusive on cause (needs a look at the three walls in the viewer); options to Umair (4.12).

### R-120 · 2026-11-22 · (numbered R-101 until 2026-11-23, D-096; script and log names keep `r101`) scan_009_057ed3beb4fc: R-096 plus camera refinement in training (`v9plo`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 61655ce
- **Dataset:** `work_v9pfz` → `work_v9plo`; R-096's cameras `work_v9pfy_sfm/sparse_loop2_pba` → `work_v9plo_sfm/sparse/0`
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r101.sh` (log `r101.log`): `r096.sh` with tag `v9plo` plus `--pose_opt`
  (nerfstudio SO3xR3 camera optimiser, as R-084); `eval_offpath.py`, `eval_align.py` (63 common held-out frames),
  `offpath_views.py` with R-096
- **Goal:** plan step 4 (Tayyab 2026-11-22: "continue the step 4 and then 3"). R-100 showed the bathroom doorway
  (125 s) is a smear even from its own training pose and the 100 – 150 s stretch fits worst: per-frame camera error.
  R-084 tried `--pose_opt` on R-080's cameras (no gain after alignment); R-096's cameras are closer, the case pose
  refinement is made for. Processing time is recorded too (Tayyab: total processing time matters).
- **Start → end:** 14:13 → 14:52 (copy / undistort / export 14:13 – 14:14; export 0.01, prior 3.61, init 1.72, train
  24.26, ply 0.56 min, total 30.4; evaluations 8 min, views 4 s). R-096: train 22.46, total 28.3.
- **Errors during the run:** none ("No module named 'triton'" is printed and caught, as in R-096).
- **Result:** `work_v9plo_sfm/gs_v9plo/splat.ply`, 521,417 splats. `eval_offpath.py` (held-out frames on their
  unrefined poses): PSNR 20.14 vs R-096 21.27, SSIM 0.853 vs 0.871, flatness 6.12 vs 6.57 cm, 0 blocked views (the raw
  score drops because refinement moves the training cameras, as in R-084). `eval_align.py` on the 63 common held-out
  frames: **aligned 23.96 vs 23.63, SSIM 0.8957 vs 0.8881**, pose correction median 1.25° / 0.089 units (R-096
  1.57° / 0.166). Per frame: median +0.77 dB, 35 frames > 0.5 dB better, 13 worse. Per stretch (R-096 → R-120):
  0 – 10 s 28.25 → 28.39, 10 – 30 s 25.33 → 26.12, 30 – 60 s 21.56 → 20.22, 60 – 90 s 23.47 → 24.94, 90 – 120 s
  30.36 → 30.30, 134 – 140 s 20.10 → 19.76, 160 – 170 s 25.12 → 24.74. Off-path ring (`offpath_views_r101/`): the
  same room-centre views. Bathroom doorway (`offpath_views_r101/door_125s.jpg`, rendered on the unrefined pose): still
  a smear. Run-to-run spread for comparison (R-088): aligned ±0.1 overall, up to ±0.9 per stretch.
- **Verdict:** kept: +0.33 dB aligned and better SSIM for +1.8 min of training; gains in 10 – 30 s and 60 – 90 s,
  not in the doorway stretch (134 – 140 s −0.34, featureless 30 – 60 s −1.3 on 4 frames). Refined poses are not
  exported (they stay in the checkpoint); the splats are in the world frame, so the viewer is unaffected.

### R-121 · 2026-11-22 · (numbered R-102 until 2026-11-23, D-096; script and log names keep `r102`) scan_009_057ed3beb4fc: second loop round with a pair check against R-096's path (`v9plg`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` (`loop_path.py --gate`, committed before the run)
- **Dataset:** R-096's cameras `work_v9pfy_sfm/sparse_loop2_pba`; R-097's pair directions (old + new pairs, model
  world) `work_v9pfy_sfm/loop_match2/pair_directions.json` (no new matching); `work_v9pfz` → `work_v9plg`
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r102.sh` (log `r102.log`): `loop_path.py … --model_frame --gate 10`
  → `sparse_loop4`; `prior_ba.py … --pair_priors sparse_loop4/loop_pairs.json` (settings as R-096) →
  `sparse_loop4_pba`; R-096's recipe with tag `v9plg` (no `--pose_opt`, so the change is the cameras only);
  `eval_align.py`, `offpath_views.py` with R-096
- **Goal:** plan step 3 (Tayyab, D-095). R-097 used the extra pairs without a check: four stretches better, 134 – 137 s
  broken (20.10 → 15.81). Here pairs that disagree with R-096's path by > 10° are left out before solving (the check
  is meant to be generic: PIPELINE_ANALYZER_PLAN §2.3).
- **Start → end:** 14:52 → 15:32 (loop solve 9 s, prior BA 1.3 min, copy / export 14:54; export 0.01, prior 3.21,
  init 1.78, train 22.91, ply 0.60 min, total 28.5; evaluation 10 min)
- **Errors during the run:** none.
- **Result:** pair check: 322 of 3,161 pairs > 10° off R-096's path left out (their frames mostly at 0 – 30 s and
  130 – 190 s). Held-out pairs >= 60 s: median 2.14 → 0.94°; cameras moved median 0.096, max 0.229 units; 26,497
  points (484 dropped). Model `work_v9plg_sfm/gs_v9plg/splat.ply`. `eval_align.py` (60 frames common to R-096,
  R-120, R-121; the export dropped 3 more held-out frames): R-096 23.58 / R-120 23.97 / **R-121 22.91**, SSIM 0.876,
  pose correction median 2.98°. Per stretch (R-096 / R-120 / R-121): 0 – 10 s 28.25 / 28.39 / 28.17, 10 – 30 s
  25.33 / 26.12 / 25.87, 30 – 60 s 21.38 / 20.00 / 23.13, 60 – 90 s 23.47 / 24.94 / 25.09, 90 – 120 s 30.36 /
  30.30 / 27.91, **134 – 140 s 20.10 / 19.76 / 15.83** (corrections up to 12°, as R-097's 15.81), 160 – 170 s
  24.82 / 24.60 / 23.20.
  **Why 134 – 140 s breaks** (R-097 and R-121 alike): the camera model has two holes, 112.2 → 115.6 s (one step of
  1.54 units) and **125.4 → 133.2 s (one step of 1.40 units)**. The keyframe selection picked 35 frames in the second
  hole (`work_v9pfz/frames.json`); none is in the camera model: predicted blur 12 – 42 px (5 – 7 px after 133.7 s),
  no ARCore pose (ARCore "lost" from 133.7 s). The second round moves 115 – 125 s by 0.19 – 0.28 units while 133 – 142 s
  moves 0.03 – 0.06; the two sides are joined only by the loose step across the hole. The bathroom doorway (125 s) is
  at the start of this hole: the bathroom interior is seen almost only in the unplaceable blurred frames.
- **Verdict:** rejected as a model. The gated pairs help where the path is continuous (30 – 90 s +1.6 – 1.8 dB) and
  break the stretch after the 125 – 133 s hole. Finding for the analyzer (PIPELINE_ANALYZER_PLAN): detect path holes
  (unplaced keyframes, blur, no ARCore pose) and keep a loop correction from moving one side of a hole against the
  other unless pairs tie both sides.
- **Correction (2026-11-25, frames inspected by the agent and confirmed by Tayyab):** the 125.4 – 133.2 s frames DO
  have ARCore poses (all 39 keyframes 125 – 133.5 s tracked; the earlier check read `arcore_pose`, which is empty
  exactly when ARCore tracks). They are not heavily blurred either: 125 – 129.6 s look from the room through the
  bathroom doorway into the bathroom (door header close to the lens, open door, wall with a pipe, toilet; 130 –
  1,300 ORB keypoints, predicted blur 9 – 29 px); 130.7 – 132.8 s show a ceiling cornice with a wall light and the
  door header (blur 19 – 43 px). Why they are unplaced is not known; likely: the bathroom is seen nowhere else in
  the walk (no pairs to the rest), the header close to the lens, some blur. Frames and notes:
  `dataset/scan_009_057ed3beb4fc/inspect_blurry_125-133s/`. Also corrected: 45 – 60 s is not one blank wall (see
  `inspect_blank_wall_45-60s/`): 45 – 49 s wooden panel / ceiling light (textured), 49 – 55 s smooth surface with a
  lamp, 55 – 60 s a plain wall with an LED cove strip above (0 – 50 keypoints, the truly featureless part).

### R-122 · 2026-11-23 · (numbered R-103 until 2026-11-23, D-096; script and log names keep `r103`) scan_009_057ed3beb4fc: R-120's recipe on all frames, for the viewer (`v9plq`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `docs/featureless-tracking-plan` @ 0179ca3
- **Dataset:** `work_v9pfz` → `work_v9plq`; R-096's cameras `work_v9pfy_sfm/sparse_loop2_pba` → `work_v9plq_sfm/sparse/0`
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r103.sh` (log `r103.log`): as `r099.sh` with tag `v9plq` and
  `--pose_opt`, no `--split`; `offpath_views.py` with R-096
- **Goal:** plan step 5 (Tayyab "you can resume", 2026-11-23, after the agent recommended it): the best recipe so far
  (R-120, +0.33 dB aligned over R-096) on every frame, as the model for the viewer (replaces R-099 / `scan-009-loops`
  if Tayyab agrees). No held-out score possible.
- **Start → end:** 19:01 → 19:35 (export 0.02, prior 4.05, init 1.78, init wait 0.33, train 25.95, ply 0.65 min, total
  32.8; views 4 s). Training 3.5 min longer than R-099 (22.16) on the same frames: `--pose_opt` cost.
- **Errors during the run:** none. Free disk on C: fell from 13 GB (after R-121) to 4.2 GB at the end; this run's
  folders are ~1.4 GB, the rest was not written by these runs (not investigated; Tayyab's other work on the PC?).
- **Result:** `work_v9plq_sfm/gs_v9plq/splat.ply`, 521,715 splats; off-path views `offpath_views_r103/`. In the
  viewer as `scan-009-poseopt` (`prototype/web-ui/public/splats/scan009_v9plq.spz`, 9.9 MB, local only).
- **Verdict:** kept as the scan_009 model to look at (R-120's +0.33 dB recipe); not yet inspected by Tayyab.

### R-123 · 2026-11-23 · scan_009_057ed3beb4fc: gated second loop round with path holes held, R-120's recipe (`v9plh`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `exp/featureless-holes` (from `docs/featureless-tracking-plan` @ cf8fdaa; `loop_path.py` hole
  options committed before the run)
- **Dataset:** R-096's cameras `work_v9pfy_sfm/sparse_loop2_pba`, R-097's pair directions
  `work_v9pfy_sfm/loop_match2/pair_directions.json`; `work_v9pfz` → `work_v9plh`
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r123.sh` (log `r123.log`): `loop_path.py … --model_frame --gate 10
  --hole_dt 2.5` → `sparse_loop5` (a gap >= 2.5 s or a step >= 15 × the median is a hole; held at R-096's offset,
  sigma 0.01 units, unless >= 5 pairs tie the 10 s on each side; cross-hole pairs added to `loop_pairs.json`);
  `prior_ba.py … --pair_priors` (as R-121) → `sparse_loop5_pba`; R-120's recipe (`--pose_opt`) with `--split`;
  `eval_align.py`; `offpath_views.py` with R-120
- **Goal:** Tayyab chose "1 then 2" (2026-11-23): keep R-121's gains where the path is continuous (30 – 90 s +1.6 –
  1.8 dB) without breaking 134 – 140 s at the 126 – 133 s hole. Compared with R-120 (aligned 23.96 / 23.97 on the
  60 common frames). Hole detection is the first piece of the analyzer (PIPELINE_ANALYZER_PLAN §2.1).
- **Start → end:** 20:01 → 20:52 (loop solve 12 s, prior BA 1.8 min, copy / undistort / export 20:03 – 20:04; export
  0.01, prior 3.66, init 2.09, train 28.66, ply 0.62 min, total 35.1; evaluation 13 min, views 4 s). Training 4.4 min
  longer than R-120's (24.26) with the same recipe: not explained (the PC was also running R-124's analysis, CPU only).
- **Errors during the run:** none.
- **Result:** holes found on R-096's path (>= 2.5 s or >= 15 × median step): 12; 11 held (0 or 1 tying pairs),
  95.7 – 100.5 s free (11 pairs). Pair check as R-121 (322 of 3,161 out). Held-out pairs >= 60 s: 2.14 → 0.97°
  (R-121 0.94°); cameras moved median 0.084, max 0.207 units. Model `work_v9plh_sfm/gs_v9plh/splat.ply`.
  `eval_align.py`, 60 frames common to R-096 / R-120 / R-121 / R-123: 23.58 / 23.97 / 22.91 / **22.83**; R-123 vs
  R-120 per frame median −0.47 dB (11 better, 30 worse by > 0.5). Per stretch (R-096 / R-120 / R-121 / R-123):
  0 – 10 s 28.25 / 28.39 / 28.17 / 29.14, 10 – 30 s 25.33 / 26.12 / 25.87 / 26.31, 30 – 60 s 21.38 / 20.00 / 23.13 /
  20.09, 60 – 90 s 23.47 / 24.94 / 25.09 / 24.00, 90 – 120 s 30.36 / 30.30 / 27.91 / 28.59, **134 – 140 s 20.10 /
  19.76 / 15.83 / 15.52**, 160 – 170 s 24.82 / 24.60 / 23.20 / 25.76.
  Camera change vs R-096 (median per stretch): the loop solve moves cameras but does not rotate them (133 – 140 s:
  0.025 units, 0°); the prior BA after it rotates 133 – 150 s by 0.76 – 0.81° (R-121's BA: 0.88 – 0.90°), the
  other stretches by 0.11 – 0.60°.
- **Verdict:** rejected. Holding the holes does not stop 134 – 140 s from breaking, so R-121's explanation (the 125 –
  133 s hole lets one side shift) is wrong or incomplete; and the 30 – 90 s gains of R-121 came from moving across the
  holes at 47 – 58 s and 68 – 72 s. What R-097 / R-121 / R-123 share and R-096 / R-120 do not: the second round's
  pair directions (`loop_match2`) and their pair priors in the BA, which rotates 133 – 150 s by ~0.8°. Not yet tested
  which of the two breaks 134 – 140 s. The `--hole_dt` option stays (off by default).

### R-124 · 2026-11-23 · Analyzer, first part: window labels and route on the four test recordings (read-only, CPU)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC (CPU only, while R-123 trains)
- **Branch / commit:** `exp/featureless-holes` (new `src/arcore3dgs/analyze_recording.py`, committed with the result)
- **Dataset:** selections and camera models already on disk: newRoomAttemptSadness `work_v9e2e` / `work_v9e2e_sfm`
  (R-020); roomAttemptSadness2 `work_v9pgsr8` / `_sfm` (R-069); scan_3028a4de8fa0 `work_v10` / `work_v10inc_sfm`
  (R-068); scan_009 normal SfM `work_v9pgsr` / `_sfm` (R-045) and sensor path `work_v9pfz` / `work_v9plp_sfm` (R-096)
- **Command(s):** `python src/arcore3dgs/analyze_recording.py --selection <work> --model <sfm> --out
  <sfm>/analysis.json` per recording (defaults: 5 s windows, hole >= 2.5 s or >= 15 × median step, first thresholds
  set by hand)
- **Goal:** plan step 2 (Tayyab "do 1 then 2", 2026-11-23): do the labels and the suggested route match what we know
  of each recording (newRoom / bedroom textured, normal SfM fine; lecture hall: 581 / 842 placed by the incremental
  mapper; scan_009: normal SfM fails, featureless 45 – 60 s, hole 125 – 133 s)?
- **Start → end:** 2026-11-23 evening, < 10 s per recording (CPU, while R-123 trained).
- **Errors during the run:** first pass showed "ARCore tracked 0 %" everywhere: the script read `arcore_pose`, which
  select_sharp.py only sets to "lost" / "unsettled" for frames WITHOUT a pose. Fixed (tracked = `c2w_arcore` present);
  rerun.
- **Result:** `analysis.json` in each model folder. Letters per 5 s window (T textured, w weak, f featureless,
  _ hole):

  | Recording (model) | Placed | Obs / camera | ARCore | Holes >= 2.5 s | Windows | Route |
  |---|---|---|---|---|---|---|
  | newRoom (`v9e2e`) | 1165 / 1166 | 715 | 100 % | 0 | 44 T, 4 w | normal SfM |
  | bedroom roomAttemptSadness2 (`v9pgsr8`) | 1000 / 1042 | 906 | 100 % | 2 (9 s, 3 %) | 55 T, 1 f, 3 _ | normal SfM |
  | lecture hall scan_3028 (`v10inc`) | 572 / 842 | 335 | 100 % | 2 (60 s, 34 %) | 15 T, 9 w, 11 _ | sensor path |
  | scan_009 normal SfM (`v9pgsr`) | 87 / 238 | 56 | 100 % | 2 (144 s, 89 %) | 3 w, 1 f, 12 _ | sensor path |
  | scan_009 sensor path R-096 (`v9plp`) | 581 / 894 | 105 | 26 % | 8 (38 s, 20 %) | 10 T, 11 w, 7 f, 10 _ | sensor path |

  scan_009 (R-096) per window: `wTTTwTTTw_f_wf_Tfff_f__ww__TTfwww__Tww`: featureless / holes at 45 – 60 s, 65 – 110 s
  (mixed), 125 – 133 s (blur 17 – 22 px) and 165 – 175 s, matching R-091 / R-093 (45 – 60 s) and R-121 (125 – 133 s).
  The lecture hall's route matches R-066 – R-068 (GLOMAP collapsed, the incremental mapper left the right-side walk
  out). The bedroom's two short holes at ~235 s and ~270 s were not known before (not checked).
- **Verdict:** kept as the analyzer's first part: the labels and routes agree with what each recording is known to be.
  Thresholds are hand-set first guesses (obs 30 / 100, blur 15 px, placed 95 %, holes 5 %), not tuned; four
  recordings only. Next: use the labels in the pipeline (route choice, hole-aware loop step R-123, frame weights).

### R-125 · 2026-11-24 · scan_009_057ed3beb4fc: room-plane anchoring preview on R-120's model (no training)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `exp/featureless-holes` (new `src/arcore3dgs/plane_snap.py`, committed with the result)
- **Dataset:** R-120's model `work_v9plo_sfm/gs_v9plo/splat.ply` (not changed); output
  `work_v9plo_sfm/gs_v9plo/splat_snap_r125.ply`
- **Command(s):** `nerfstudio-env/Scripts/python.exe src/arcore3dgs/plane_snap.py --ply …/splat.ply --out
  …/splat_snap_r125.ply` (defaults: normal within 15° of an axis, flat splats vote, peaks within 0.35 units merged as
  copies, band 0.3 units); `eval_align.py` (R-120's held-out frames), `offpath_views.py`, scratch `door_views.py`
- **Goal:** Tayyab (2026-11-24): "the room still has major imperfections, floating splats that are supposed to be on
  the wall / floor are detached from them; we need some technique to bring major changes". Preview of one shared
  plane per surface: does a model with single, thin walls look better off-path, and how much photo match does it
  cost? Decides whether to build the anchoring into training.
- **Start → end:** 2026-11-24, snap 8 s (two passes), evaluation 17:07 → 17:18, views 17:18.
- **Errors during the run:** first pass merged only peaks within 0.35 units and kept copies 0.4 – 0.6 units apart
  as separate planes (61 planes, e.g. walls at z = 3.94 and 4.36); its layer thickness used the 25th percentile of
  the smallest scales, which is ~0 for PGSR's flat splats (printed 0.0000). Fixed: copies are peaks within 0.9 units
  whose footprints overlap >= 30 %; thin scale = median smallest scale of flat splats, >= 1e-4. Rerun.
- **Result:** 521,417 splats, 400,564 flat; 104,496 (20.0 %) snapped onto 68 planes (`splat_snap_r125_planes.json`).
  Strongest planes and the layers merged into them: wall z = 4.36 (26,894 splats, copies at 3.94 / 4.12 / 3.58 /
  4.98, layer thickness before 0.31 units), x = 2.36 (copies 2.12 – 3.18, 0.51), z = 1.00 (0.30 – 1.88, 0.45),
  x = −2.78 / −1.84, z = −0.60 / −1.22, ceiling y = 2.15 (copies 1.37 – 2.71, 0.38). **Floor: two levels, y = −2.47
  and −1.91 (0.56 units apart), over different areas** (footprints do not overlap): a stepped floor, i.e. height
  drift between parts of the walk, not stacked copies. `eval_align.py` (63 frames): **aligned 20.32 vs R-120 23.96**,
  SSIM 0.826 vs 0.896. Views (`offpath_views_r125/`): plan slice shows the snapped walls as thin straight lines
  forming the room's rectangle around the walk; the thick soft wall layers (non-flat splats) are untouched; ring views
  show glittery / speckled walls (colours and opacities fitted for the old positions). In the viewer (local only):
  `scan-009-planesnap` and the unsnapped R-120 as `scan-009-r120` (`public/splats/scan009_r125snap.spz` 9.7 MB,
  `scan009_v9plo.spz` 9.9 MB).
- **Verdict:** preview only, not a model to keep. The room's planes are found from the model, and merging copies by
  footprint works; snapping after training breaks appearance (−3.6 dB) and misses the non-flat splats that make
  the thick walls. The anchoring has to act during training (colours re-fit, all splats near a plane pulled in),
  and the floor needs a one-floor rule (stepped floor = height drift).

### R-126 · 2026-11-24 · scan_009_057ed3beb4fc: R-120's recipe with room-plane anchoring during training (`v9pla`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `exp/featureless-holes` (new `plane_anchor.py`, `geo_splatfacto.py --plane_anchor`; committed
  before the run)
- **Dataset:** R-096's cameras `work_v9pfy_sfm/sparse_loop2_pba`; `work_v9pfz` → `work_v9pla`
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r126.sh` (log `r126.log`): as `r101.sh` (R-120) with tag `v9pla` and
  `--train_args "--path_prune 0.1 --plane_anchor"` (defaults: from step 5,000, planes refitted every 500 steps, splats
  moved half-way onto their plane every 100 steps, copies within 0.9 units with >= 30 % footprint overlap merged,
  one floor / one ceiling within 0.8 units, camera height from `frames.json`); `eval_offpath.py`, `eval_align.py`,
  `offpath_views.py` with R-120
- **Goal:** Tayyab (2026-11-24): floating splats detached from the walls / floor need a technique that brings major
  change. R-125 showed the planes can be found from the model but snapping after training costs 3.6 dB; here the
  anchoring acts during training so colours (and cameras, `--pose_opt`) re-fit. Judged on off-path views, wall layer
  thickness and held-out aligned PSNR vs R-120 (23.96).
- **Before the run (2026-11-24):** synthetic test (two copies of a wall 0.4 apart, a floor, random splats): copy pulled
  to the wall (2.4 → 2.007 after 6 moves), tilted splats turned to the wall normal, floor unchanged, float32 / float64,
  CPU / GPU; quaternion round trip error 7e-16. Smoke test: 400 training steps with anchoring from step 200
  (`smoke_plane_anchor.log`): runs to the end, 6 planes and 4,480 of 23,511 splats moved at step 300; checkpoint
  removed afterwards. First smoke attempt crashed on the Windows console encoding (nerfstudio output piped without
  UTF-8; run_v8.py already sets PYTHONUTF8): not a code error.
- **Start → end:** 17:36 → 18:16 (export 0.01, prior 3.90, init 1.99, train 24.93, ply 0.56 min, total 31.5; evaluations
  8 min, views 4 s). R-120's training: 24.26 min, so anchoring costs ~0.7 min.
- **Errors during the run:** none. The plane-anchor lines go to `gs_v9pla/train.log` (not `r126.log`). One fit (step
  6,000) found 0 planes (not investigated); the next one found 22 again.
- **Result:** `work_v9pla_sfm/gs_v9pla/splat.ply`, 413,544 splats (R-120: 521,417). Anchoring (train.log): step
  5,000: 54 planes, 41 copies merged, 689,814 of 721,628 splats moved, mean distance before 0.208 units; from step
  6,500 on 21 – 23 planes, 2 – 7 copies merged per fit, ~405,000 of ~428,000 splats moved per fit with mean distance
  before 0.006 – 0.011 units (held flat). The horizontal planes creep up over the run (floor −1.92 → −1.81,
  ceiling 2.08 → 2.21; not investigated, likely the whole model moving with `--pose_opt`). `eval_offpath.py`: PSNR
  19.65, SSIM 0.847, **flatness 3.81 cm** (R-120 6.12), 0 blocked views. `eval_align.py` (63 frames): **22.07 vs
  R-120 23.96**, SSIM 0.868 vs 0.896; per stretch (R-120 → R-126): 0 – 30 s 26.46 → 25.24, 30 – 90 s 23.89 → 21.82,
  90 – 134 s 30.30 → 29.39, 134 – 140 s 19.76 → 15.87, 140 – 200 s 24.15 → 24.50. Views (`offpath_views_r126/`):
  plan slice shows the walls as straight lines forming the room's rectangle (R-120: thick scattered bands), but
  large soft splats still sit on some wall lines; room-centre depth smoother. In the viewer as `scan-009-planes`
  (`public/splats/scan009_v9pla.spz`, 7.3 MB, local only).
- **Verdict:** inconclusive: the geometry is clearly more regular (flatness −38 %, straight walls), the photo match
  is 1.9 dB worse and 134 – 140 s breaks as in R-121 / R-123. The anchoring is too broad (~95 % of splats moved:
  the reach includes merged copies up to 0.9 units away, so objects near walls are pulled in too). Next if kept:
  narrower reach after the first merge, move only flat or wall-facing splats, smaller step. Tayyab to look.

### R-127 · 2026-11-25 · scan_009_057ed3beb4fc: ARCore-tracked keyframes placed in the holes of R-096's camera path, R-120's recipe (`v9plb`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `exp/featureless-holes` (new `src/arcore3dgs/arcore_fill.py`, committed with the result)
- **Dataset:** R-096's cameras `work_v9pfy_sfm/sparse_loop2_pba`, selection `work_v9pfz/frames.json`, database
  `work_v9pfm_sfm/database.db` (read only); `work_v9pfz` → `work_v9plb`
- **Command(s):** `python src/arcore3dgs/arcore_fill.py …/sparse_loop2_pba …/work_v9pfz …/sparse_loop2_arc --database
  …/work_v9pfm_sfm/database.db` (holes >= 2.5 s; local Sim3 ARCore → model on tracked placed frames within 10 s on each
  side, >= 3 per side; accepted if rotation residual <= 5° and cross-side prediction <= 0.3 units; new frames with a
  median Sampson error > 4 px over their verified pairs dropped); then `dataset/scan_009_057ed3beb4fc/r127.sh`:
  R-120's recipe (`--pose_opt`, `--split`) on the filled model; `eval_align.py`, `offpath_views.py`, doorway views
- **Goal:** Tayyab "complete these" (2026-11-25), item 1: the bathroom doorway frames (125 – 133 s) are tracked by
  ARCore and textured but unplaced (R-121 correction); give the doorway real content. Compared with R-120.
- **Camera fill before training (2026-11-25):**
  1. `arcore_fill.py` (as in the command above): **rejected by its own checks**. ARCore's rotations agree with the
     model (relative rotation 0.80° median with the OpenGL→OpenCV flip), its positions do not: an ARCore jump of
     3.48 m in 0.11 s at 127.53 → 127.64 s (relocalisation), 1.3 – 2 m/s of motion logged at 114 – 120 s, scale
     0.27 – 0.29 model units per ARCore metre, centre residual 0.52 units on 42 frames before the hole; the one segment
     that fitted (130.7 – 132.7 s) failed the image check (Sampson 6 – 27 px, 10 of 11 dropped). First version also
     fitted the world rotation from the centres (174° residual): fixed (rotation from the orientations), and split
     at ARCore jumps / tracking gaps.
  2. New `direction_fill.py`: gyro rotations (`gyro_check.fill_rotations`; gyro check on the model: 0.32° pair error
     median) + directions of the verified pairs (1,201 touching hole frames) → centres by least squares, placed
     frames fixed; a frame is added with >= 2 pairs to placed frames and Sampson median <= 4 px. Result
     (`work_v9pfy_sfm/sparse_loop2_dir`, 44 s): **29 of 152 unplaced frames in 8 holes added**: 68.4 – 71.7 s (16),
     131.2 – 132.7 s (7, the top of the doorway), 48.2, 49.3, 97.4, 98.2, 98.9, 109.5, 115.3 s. Not placed: the
     bathroom interior frames 126.2 – 129.6 s (0 – 1 pairs to placed frames, Sampson 7 – 20 px: they match only each
     other, the bathroom is seen nowhere else) and the featureless frames (50 – 51, 55 – 58, 99 – 100, 107, 167 – 168 s:
     no usable pairs). Added frames moved up to 2.1 units from the straight interpolation across their hole (97 – 99 s).
  Training therefore uses `sparse_loop2_dir` (600 + 29 frames): `r127.sh` = `r101.sh` with tag `v9plb` and that model.
- **Start → end:** 18:37 → 19:23 (export 0.02, prior 4.22, init 1.54, train 26.46, ply 0.61 min, total 33.4; evaluation
  12 min). The export's jump filter (> 30 cm from temporal neighbours) dropped 28 frames (R-096: 19): 10 of the 29
  added (the single frames at 48.2, 49.3, 68.4, 71.7, 97.4, 98.2, 98.9, 109.5, 115.3, 131.2 s); kept 19 (68.5 – 71.3 s
  and 131.7 – 132.7 s); 601 frames exported, 538 train / 63 held out.
- **Errors during the run:** none.
- **Result:** `work_v9plb_sfm/gs_v9plb/splat.ply`, 532,713 splats. `eval_align.py`, the same 63 held-out frames:
  **23.22 vs R-120 23.96**, SSIM 0.891 vs 0.896; per frame median −0.37 dB (8 better, 26 worse by > 0.5). Per
  stretch (R-120 → R-127): 0 – 30 s 26.46 → 26.31, 30 – 60 s 20.22 → 21.34, 60 – 90 s 24.94 → 23.83, 90 – 134 s 30.30
  → 29.71, 134 – 140 s 19.76 → 17.70, 140 – 200 s 24.15 → 24.11. Flatness 6.01 cm (R-120 6.12).
- **Verdict:** rejected. The added frames pass the epipolar (Sampson) check but conflict in training: that check
  cannot see a wrong distance along the line of sight, and their centres moved up to ~1 unit from the interpolated
  path. The bathroom interior frames (126 – 129.6 s) could not be placed at all (they match only each other).
  `direction_fill.py` / `arcore_fill.py` kept as tools; R-128 / R-129 build on R-120's cameras instead.

### R-128 · 2026-11-25 · scan_009_057ed3beb4fc: R-120 plus extra video frames in weak windows (`v9pld`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `exp/featureless-holes` @ 72f10fb (`densify_frames.py`)
- **Dataset:** R-096's cameras `work_v9pfy_sfm/sparse_loop2_pba`; `work_v9pfz` → `work_v9pld` (extra frames extracted
  from `dataset.mp4` into its `images/` and `frames.json`); windows from `work_v9plp_sfm/analysis.json` (R-124)
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r128.sh` (log `r128.log`): `densify_frames.py` (1 extra video frame
  between consecutive placed keyframes <= 0.5 s apart in windows labelled weak / featureless, at most 300; rotation
  from the gyro, position interpolated) → `sparse_loop2_dense`; R-120's recipe with `--split`; `eval_align.py`,
  `offpath_views.py` with R-120
- **Goal:** Tayyab "complete these", item 2: keyframe selection keeps 1 of 6 video frames; in fast pans the dropped
  frames carry coverage. Measure quality and the added processing time vs R-120 (23.96, 30.4 min).
- **Before the run:** `--blur_learn` smoke test (300 steps, R-120's data, `smoke_blur_learn.log`): runs, the
  per-frame parameters (518 × 7) are saved with their optimizer, 27 frames updated; checkpoint removed.
- **Start → end:** 19:25 → 20:08 (densify 54 s: 266 frames in 18 windows, gyro check 0.32° pair error; export
  0.01, prior 5.74, init 2.73, train 25.07, ply 0.48 min, total 34.0; evaluation 8 min). R-120: prior 3.61, init
  1.72, train 24.26, total 30.4. Exported 850 frames (16 dropped by the jump filter), 787 train / 63 held out.
- **Errors during the run:** none.
- **Result:** `work_v9pld_sfm/gs_v9pld/splat.ply`. `eval_align.py`, the same 63 held-out frames: **24.25 vs R-120
  23.96**, SSIM 0.898 vs 0.896, pose correction median 0.95° / 0.082 units; per frame median +0.34 dB (28 better, 22
  worse by > 0.5). Per stretch (R-120 → R-128): 0 – 30 s 26.46 → 27.39, 30 – 60 s 20.22 → 24.92, 60 – 90 s 24.94 →
  25.16, 90 – 134 s 30.30 → 28.50, 134 – 140 s 19.76 → 18.29, 140 – 200 s 24.15 → 24.62. Off-path views
  `offpath_views_r128/`.
- **Verdict:** kept: the best held-out score so far, the gain where frames were added (featureless 30 – 60 s), for
  +3.6 min (more depth priors and init points, training time nearly unchanged). 134 – 140 s still the weak spot.

### R-129 · 2026-11-25 · scan_009_057ed3beb4fc: R-128 plus learnable blur motion (`v9plk`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `exp/featureless-holes` @ 72f10fb (`geo_splatfacto.py --blur_learn`)
- **Dataset:** R-128's densified selection (`work_v9pld` → `work_v9plk`) and cameras (`sparse_loop2_dense`)
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r129.sh` (log `r129.log`): R-128's run with `--train_args
  "--path_prune 0.1 --blur_learn"` (per frame: log-scale on the gyro blur motion + rotation / translation velocity
  offsets, from 0, Adam lr 1e-3, L2 0.01); `eval_align.py`, `offpath_views.py` with R-128
- **Goal:** Tayyab "complete these", item 3: the gyro blur estimate is often off (100 % crops, 2026-11-25); learn it.
  Compared with R-128 (24.25).
- **Start → end:** 20:08 → 20:54 (export 0.01, prior 6.20, init 2.66, train 27.70, ply 0.52 min, total 37.1;
  evaluation 8 min).
- **Errors during the run:** none.
- **Result:** `work_v9plk_sfm/gs_v9plk/splat.ply`. `eval_align.py`, 63 frames: **24.09 vs R-128 24.25** (R-120
  23.96), SSIM 0.892 vs 0.898; per frame vs R-128 median −0.10 dB (14 better, 12 worse by > 0.5). Per stretch
  (R-128 → R-129): 0 – 30 s 27.39 → 27.21, 30 – 60 s 24.92 → 24.89, 60 – 90 s 25.16 → 25.84, 90 – 134 s 28.50 →
  29.09, 134 – 140 s 18.29 → 17.10, 140 – 200 s 24.62 → 24.65.
- **Verdict:** not adopted: −0.16 dB is within the run-to-run spread, SSIM lower, training +2.6 min. The option
  stays (off by default).

### R-130 · 2026-11-25 · scan_009_057ed3beb4fc: Depth Anything 3 feasibility, same checks as R-093 (no training)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `exp/featureless-holes` @ 72f10fb (`vggt_chunk.py --da3`, `da3_loader.py`; D-097)
- **Dataset:** as R-093: frames / priors `work_v9pfu_sfm`, SfM reference `work_v9pfy_sfm/sparse_vt_pba_adapt`, gyro
  bias `gyro_loop_bias.json`, calibration `work_v9pfz_sfm`; model `depth-anything/DA3-LARGE` (1,643,843,860 bytes,
  sha256 eaf2ae06…e421, verified; CC BY-NC 4.0) in `C:/Users/tyb/.cache/buildscan/da3_weights/`
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r130.sh` (log `r130.log`): `vggt_chunk.py … --da3 <weights>` on
  (1) 32 keyframes 42 – 63 s (R-093's chunk), (2) video frames every 0.5 s 44 – 60 s, (3) video frames every 0.25 s
  124 – 134 s (bathroom doorway), (4) 32 keyframes 15 – 30 s (textured control)
- **Goal:** Tayyab "complete these", item 4: do DA3's rotations follow the gyro where VGGT's did not (blank wall,
  R-093: 3.5 – 10°, max 92°), and is its depth more consistent across frames than the Metric3D priors (R-093: VGGT
  2.5 – 5.3 % vs Metric3D 15.1 %)?
- **Setup (2026-11-25, D-097):** package from the PyPI wheel unpacked to `…/buildscan/da3`; einops, addict, omegaconf +
  antlr4 4.9.3, safetensors, huggingface_hub 0.25.2 (the newest needs `httpx2`) to `…/buildscan/da3_deps`; moviepy,
  pycolmap, evo replaced by empty stand-ins (export helpers only). Weights: first download stopped at 1.26 GB with a
  consistency error while the disk was being written by R-129; second download complete and checksum-verified.
- **Start → end:** 20:54 → ~21:00 (four chunks, 7 – 15 s each incl. model loading).
- **Errors during the run:** none. The script's printout still says "VGGT" for the model (labels from R-093). The
  extrinsics convention was checked afterwards (world-to-camera, as used: textured chunk consecutive rotations 0.85°
  from the SfM model; read as camera-to-world they are 10.2° off).
- **Result:** outputs `dataset/scan_009_057ed3beb4fc/da3_r130_*/` (`da3.npz`, `vggt_chunk.json`).

  | Chunk | Frames | Rotation vs gyro, all pairs (median / p90) | vs SfM model | Positions vs SfM | Depth consistency DA3 / Metric3D |
  |---|---|---|---|---|---|
  | 15 – 30 s keyframes (textured) | 32 | 3.51° / 67.4° | consecutive 0.85° (all 3.59°) | Sim3 on 28 anchors: residual 0.90 units | **0.5 %** / 8.2 % |
  | 42 – 63 s keyframes (R-093's chunk) | 32 | **112.6°** / 153° | consecutive 6.44° (SfM step 7.6°) | residual 0.28 on 19 anchors; 13 weak frames 1.56 units off | **5.5 %** / 15.1 % |
  | 44 – 60 s video, every 0.5 s | 33 | **64.1°** / 95.1° | – | no anchors | 3.8 % |
  | 124 – 134 s video, every 0.25 s (doorway) | 41 | **2.60° / 6.58°** | – | no anchors | 1.1 % |

  For comparison, VGGT in R-093 on the same 42 – 63 s chunk: steps 3.5 – 10° off on the blank wall (max 92°), depth
  2.5 – 5.3 %. Peak GPU 5.5 – 5.9 GB (DA3-LARGE, 504 px).
- **Verdict:** kept as a finding. DA3 does not track the blank wall (like VGGT); it does track the doorway stretch the
  camera chain dropped (2.6° from the gyro), and its depth agrees across frames 3 – 16× better than the Metric3D
  priors. Next: (a) DA3 depth as the training priors (aimed at the detached layers); (b) DA3 poses for the doorway
  frames, anchored on placed frames. The textured chunk's p90 of 67° and its 0.90-unit position residual show a few
  frames placed wrongly even there: DA3 poses need a check before use.

### R-131 · 2026-11-26 · scan_009_057ed3beb4fc: R-130's checks with the Apache-2.0 DA3 models (BASE, SMALL; no training)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `exp/featureless-holes` @ 5c2d23d (no code change; D-098)
- **Dataset:** as R-130; models `depth-anything/DA3-BASE` (541,518,028 bytes, sha256 e01067dc…78b5) and
  `depth-anything/DA3-SMALL` (137,248,940 bytes, sha256 364492e3…efcf), both checksum-verified against the Hub
  metadata, model cards `license: apache-2.0`; in `C:/Users/tyb/.cache/buildscan/da3_weights/`
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r131.sh` (log `r131.log`): R-130's four chunks per model (42 – 63 s
  keyframes, 44 – 60 s video every 0.5 s, 124 – 134 s doorway video every 0.25 s, 15 – 30 s textured keyframes)
- **Goal:** Tayyab 2026-11-26: the project is deployed, so DA3-LARGE (CC BY-NC 4.0) is not usable. Do the
  Apache-2.0 models keep LARGE's results (doorway 2.60° from the gyro, depth consistency 0.5 – 5.5 % vs Metric3D
  8.2 – 15.1 %)?
- **Start → end:** 2026-11-26 19:17:15 → 19:22:12 (8 chunks; BASE 3 – 4 s per chunk incl. loading, peak GPU
  2.8 – 3.1 GB; SMALL 2 – 3 s, peak GPU 1.3 – 1.5 GB; the rest of each step is frame reading and the checks).
- **Errors during the run:** none (omegaconf deprecation notices only; the printout still says "VGGT" for the model).
- **Result:** outputs `dataset/scan_009_057ed3beb4fc/da3_r131_{base,small}_*/`. LARGE column from R-130.

  | Check | LARGE (CC BY-NC) | BASE (Apache) | SMALL (Apache) | Metric3D |
  |---|---|---|---|---|
  | Doorway 124 – 134 s, rotation vs gyro all pairs, median / p90 | **2.60° / 6.58°** | 13.45° / 51.98° | 12.79° / 57.09° | – |
  | Doorway, per-2 s-bin step error medians | (not tabulated in R-130) | 1.4 – 2.4° | 0.9 – 7.5° | – |
  | Blank wall 42 – 63 s keyframes, rotation vs gyro median | 112.6° | 102.8° | 113.9° | – |
  | Blank wall 44 – 60 s video, rotation vs gyro median | 64.1° | 80.1° | 81.6° | – |
  | Depth consistency, 15 – 30 s keyframes (textured) | 0.5 % | 1.5 % | 1.9 % | 8.2 % |
  | Depth consistency, 42 – 63 s keyframes | 5.5 % | 3.9 % | 2.9 % | 15.1 % |
  | Depth consistency, 44 – 60 s video | 3.8 % | 8.4 % | 11.2 % | not measured |
  | Depth consistency, doorway video | 1.1 % | 2.5 % | 2.8 % | not measured |

  Depth consistency is each model's own depth warped with its own poses (DA3) or with the SfM poses (Metric3D
  priors), as in R-093 / R-130: agreement between frames, not accuracy against a measured truth.
- **Verdict:** kept as a finding. For **depth priors** the Apache models still agree across frames 2 – 5× better than
  Metric3D on the keyframe chunks (1.5 – 3.9 % vs 8.2 – 15.1 %), so DA3-BASE is a usable replacement candidate
  there. For **doorway poses** they lose what LARGE had: consecutive steps stay within ~1 – 2.5° (BASE), but over the
  whole stretch the median is 13° and p90 52 – 57°, so they cannot place the doorway frames on their own. Neither
  tracks the blank wall (as LARGE and VGGT). Next: DA3-BASE depth as training priors; for the doorway, MapAnything
  (Apache) with ARCore poses / intrinsics as input, or BASE steps chained and anchored to the gyro (D-098).

### R-132 · 2026-11-26 · scan_009_057ed3beb4fc: R-128 with DA3-BASE depth priors instead of Metric3D (`v9pda`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `exp/featureless-holes` @ f57a200 (`mono_prior.py --da3`)
- **Dataset:** R-128's `work_v9pld_sfm` (850 frames, cameras `sparse_loop2_dense`, split, export) copied to
  `work_v9pda_sfm`; only the prior stage is re-run
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r132.sh` (log `r132.log`): `run_v8.py --tag v9pda --from_stage prior`
  with R-128's options and `--prior_args "--da3 <DA3-BASE> --fill_scale"` (chunks of 32, overlap 8, chained);
  `eval_align.py` R-128 vs R-132; `offpath_views.py` R-128 vs R-132
- **Goal:** Tayyab "ok try that" / "ok start" (2026-11-26): replace Metric3D (non-commercial, D-098) with DA3-BASE
  (Apache 2.0) and give the 338 frames R-128 left without a prior a chained-scale DA3 prior. Compared with R-128
  (24.25). Two changes at once (model + filled frames); split them in a follow-up if it wins.
- **Before the run (prior test, same day):** `mono_prior.py --da3 … --fill_scale --out mono_prior_da3test` on R-128's
  frames: 850 frames in 112 s (Metric3D in R-128: 5.74 min); chaining ratio spread std-log median 0.020, max 0.232;
  per-frame scale after one global factor p10 0.51 / p90 2.13 (the chain drifts along the walk, locally consistent);
  aligned error on the 464 frames with ≥ 20 SfM points median 5.1 % / p90 13.4 % (Metric3D 4.6 % / 14.3 %); 338
  frames filled, leave-one-out scale error median 1.1 % / p90 7.3 % (Metric3D fill in R-092: 5.3 % / 16.9 %).
- **Start → end:** 2026-11-26 19:27 (r132.sh) → 20:31 (end of the evaluation; training resumed 19:43 → 20:13).
  Stages (`timing.json`): prior 1.5, init 2.53, train 29.08, ply 0.56 min, total 33.7 (R-128: prior 5.74, init 2.73,
  train 25.07, ply 0.48, total 34.0). Evaluation 18 min.
- **Errors during the run:**
  - 2026-11-26, stage init (after prior 1.5 min): `fast_mvs.py` → `toolpaths.unlink_dir` `OSError: [WinError 145] The
    directory is not empty: …work_v9pda_sfm\undist_fast\images`. Cause: in R-128's folder `undist_fast/images` is a
    junction to `images/`; `cp -r` in `r132.sh` copied it as a real folder (866 files), which `fast_mvs.py` refuses
    to remove (by design). Fix: removed that copied folder in `work_v9pda_sfm` only (checked: not a link), resumed
    with `--from_stage init` (`r132b.sh`, log `r132b.log`); the prior stage's output is kept. Resolved.
  - 19:34, stage init again: `mvs_init.py` `FileNotFoundError: …work_v9pda_sfm\init_points.ply`. Cause: `r132.sh`
    copied only a list of top-level files and left out the export's `init_points.ply` (also `report.json` and two
    COLMAP logs). Fix: copied every top-level file of `work_v9pld_sfm` except this run's own outputs
    (`init_fmvs.ply`, `transforms_fmvs.json`, `eval_r128.csv`); removed the half-made `undist_fast/fused.ply*`;
    `r132b.sh` re-run (log overwritten). Resolved.
  - 19:39, after init (2.5 min, 10,150 fused + 19,850 SfM points → 29,358): `plane_seg.py` (CPU side job)
    `IndexError: index 2 is out of bounds` in the least-squares plane refit: a hypothesis whose refit had no inliers
    (empty SVD). Never hit with Metric3D, where the 338 unsupported frames had no valid prior. Fix (commit on the
    branch): skip the refit when it has < 3 inliers and keep the seed plane. `plane_seg.py` re-run by hand: median 4
    planes covering 79 % of pixels (R-128 with Metric3D: 3 planes, 59 %). `blur_motion.py` had finished (same as
    R-128). Resumed at train (`r132c.sh`, log `r132c.log`). Resolved.
  - Note, not an error: `sfm_scale_check` now compares SfM with the DA3 priors; its per-block ratios (0.51 – 3.54)
    show the DA3 chain drift along the walk (see the prior test above), verdict "ok".
  - `r132c.sh` was written with a UTF-8 BOM, so its first line (`set -e`) failed ("command not found") and the
    script ran without stop-on-error; every step succeeded, so no effect on the result.
- **Result:** `work_v9pda_sfm/gs_v9pda/splat.ply`. `eval_align.py`, the same held-out frames (63; 6 not in the
  model skipped as in R-128): **23.76 vs R-128 24.25**, SSIM 0.887 vs 0.898, pose correction median 1.40° / 0.087
  units (R-128 0.95° / 0.082). Per frame median −0.13 dB (14 better, 20 worse by > 0.5). Per stretch (R-128 → R-132):
  0 – 30 s 27.39 → 27.40, 30 – 60 s 24.92 → 25.17, 60 – 90 s 25.16 → 25.63, 90 – 134 s 28.50 → 28.69, **134 – 140 s
  18.30 → 15.98 (15 frames)**, 140 – 200 s 24.61 → 24.09. Outside 134 – 140 s (48 frames): 26.12 → 26.20.
  At 134 – 140 s every training frame has SfM support (88 – 408 points; nothing filled); DA3-BASE fits them worse than
  Metric3D (aligned error 3 – 9 % vs 1 – 5 %) on these far views (median depth ~7 units). The stretch is a block
  of 15 held-out frames and swings between runs (R-120 → R-128: 19.76 → 18.29). Off-path views
  `offpath_views_r132/`: from the room centre R-132 shows the walls and the door without the floating blobs R-128
  has in front of them (yaw 0, 315), one new floater at yaw 45; top-view slice similar, walls slightly more
  continuous.
- **Verdict:** inconclusive. Held-out score 0.49 dB lower, all of it in 134 – 140 s; equal or better everywhere
  else and visibly cleaner from off-path viewpoints. Not adopted as the best run until Tayyab has looked at it; the
  licence reason (D-098) stands either way. Possible next steps: Metric3D-style per-frame fits where SfM support is
  strong and DA3 only for the filled frames (separates the two changes; still needs a commercial-use model for the
  supported frames), or a higher DA3 resolution for far views.
- **Tayyab in the viewer (2026-11-26):** R-132 has fewer holes, but the blank wall at 55 – 60 s is much worse; R-128
  keeps it flat.

### R-133 · 2026-11-26 · scan_009_057ed3beb4fc: R-132 with DA3's confidence cut-off (`v9pdc`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `exp/featureless-holes` (`mono_prior.py --da3_conf_min`, `--da3_poses`; `prior_vs_model.py`)
- **Dataset:** R-132's `work_v9pda_sfm` copied to `work_v9pdc_sfm` without junctions (`robocopy /XJ`), without
  R-132's outputs (`gs_v9pda`, `mono_prior*`, `init_fmvs.ply`, `transforms_fmvs.json`, eval)
- **Command(s):** `dataset/scan_009_057ed3beb4fc/r133.sh` (log `r133.log`): `run_v8.py --tag v9pdc --from_stage prior`
  with R-132's options and `--prior_args "--da3 <DA3-BASE> --fill_scale --da3_conf_min 1.1"`; `eval_align.py` R-128 /
  R-132 / R-133; `offpath_views.py` R-128 vs R-133
- **Goal:** Tayyab "ok try it" (2026-11-26; paths 1 + 2 offline, then one training run): keep DA3's filling where DA3
  is sure, no prior where it is not (the blank wall, like R-128). Compared with R-128 (24.25) and R-132 (23.76).
- **Offline tests before the run (no training), on R-128's frames:**
  - Path 2, DA3 given our cameras (`--da3_poses`; DA3's evo-based Sim3 replaced by a numpy Umeyama in
    `da3_loader.py`): per-frame scale after one global factor p10 0.64 / p90 1.97 (chained: 0.51 / 2.13); fill
    leave-one-out 1.3 % / p90 15.0 % (chained 1.1 / 7.3 %). Neighbour consistency with our cameras (frames 1 – 3
    apart, `prior_vs_model.py --consistency`): 50 – 55 s 4.8 % (chained 2.5 %), 55 – 60 s 22.9 % (chained 5.7 %),
    elsewhere within ±1 point of chained. Not used.
  - The trained R-128 as reference (`prior_vs_model.py`, its depth rendered at the training cameras): not usable;
    its depth at many training views is near floaters (e.g. 136 s: the wall rendered far in front of the SfM points
    that Metric3D fits to 1 – 5 %).
  - Same-surface agreement with frames from other times (scratch check): 25 – 30 % median for every prior, Metric3D
    included, on textured stretches too: dominated by occlusion / the camera path, does not separate the variants.
  - DA3 confidence (median per frame, chained): 50 – 55 s 1.00 – 1.02 (minimum), 134 – 140 s 1.00, textured
    stretches 2 – 4. Frames with median < 1.1: 50 – 55 s 18/18, 55 – 60 s 3/9 (the LED strip is confident), 134 – 140
    s 23/29, 0 – 30 s 27/159, 60 – 90 s 42/162, 140 – 200 s 47/235. The cut-off is per pixel (all frames) plus no
    filled prior for an unsupported frame with < 50 % confident pixels.
- **Start → end:** 2026-11-26 ~21:16 → 22:30 (incl. evaluation). Stages (`timing.json`): prior 1.63, init 2.48,
  train 26.72, ply 0.54 min, total 31.4 (R-128 34.0, R-132 33.7). Prior: 81 unsupported frames left without a prior
  (DA3 not confident), 257 filled (leave-one-out 1.1 % / p90 7.3 %).
- **Errors during the run:** none. (A log-watch timeout only.)
- **Result:** `work_v9pdc_sfm/gs_v9pdc/splat.ply`. `eval_align.py`, same 63 held-out frames: **R-133 24.25**, R-128
  24.25, R-132 23.78 (R-132 re-evaluated in the same call: 23.78 vs 23.76 in its own run); SSIM 0.892 / 0.898 /
  0.887; pose correction median 1.11° / 0.95° / 1.40°. Per stretch (R-128 / R-132 / R-133): 0 – 30 s 27.38 / 27.40 /
  27.43, 30 – 60 s 24.92 / 25.31 / 24.03 (4 frames), 60 – 90 s 25.16 / 25.63 / **26.56**, 90 – 134 s 28.50 / 28.69 /
  29.18 (2 frames), 134 – 140 s 18.30 / 15.98 / 17.11, 140 – 200 s 24.61 / 24.10 / 24.47. R-133 vs R-128 per frame
  median −0.18 dB (20 better, 22 worse by > 0.5). Off-path views `offpath_views_r133/`: like R-132, no floating
  blobs in front of the door / wall at yaw 0 / 315 (R-128 has them), a few floaters on the left at yaw 0.
- **Verdict:** kept as the DA3 candidate: same held-out score as the best run (R-128) with a commercial-use depth
  model (D-098), most of R-132's loss at 134 – 140 s recovered, best 60 – 90 s so far, 2.6 min faster in total. Not
  yet checked by Tayyab in the viewer (blank wall 55 – 60 s, the point of this run); featureless work paused
  2026-11-26 (Tayyab: viewer performance, the new viewer on master, the generic pipeline first).

### R-134 · 2026-11-27 · roomAttemptSadness2 (bedroom, textured): first `--auto` run, raw video → web bundle (`auto1`)

- **Who / machine:** Tayyab (agent, night session) · RTX 3070 PC
- **Branch / commit:** `feature/auto-pipeline` (`run_v8.py --auto`, `run_full.sh` stages; D-099)
- **Dataset:** `dataset/roomAttemptSadness2` (on G: through the junction, `moved_to_G_2026-11-26.txt`); raw video,
  nothing reused (the earlier intermediates were deleted 2026-11-26)
- **Command(s):** `GPU_EVERY=120 bash scripts/run_full.sh dataset/roomAttemptSadness2 auto1 -- --auto` (log
  `gs_auto1/run_full.log`, choices `gs_auto1/auto.json`)
- **Goal:** test bench 1 of D-099: does the automatic pipeline run end to end on a textured recording with no
  hand-set option, what does the analyzer decide, and how long does each stage take. Reference: R-069 (`v9pgsr8`,
  hand-set `--window 8`, same recipe without the auto choices).
- **Start → end:** 2026-11-27 03:10:25 → 23:21:33 in three parts, wall time 1211.1 min (03:10 → ~04:48 stopped by the session end;
  20:37 → 20:49:57 paused at 9 pm; 23:18:41 → 23:21:33). Working time ~105 min: run_v8 select → ply 83.5 min
  (`timing.json`: select 2.82, sfm 18.21, analyze 0.01, densify 2.88, export 0.02, prior 2.29, init 19.29, train
  36.61, ply 1.4), then (`stages.tsv`) layout 5.0, sem2d 12.7, sem3d 0.7, verify 0.4, sem3d2 0.4, mesh 0.5,
  meshlabels 0.7, web 0.1, plan 0.0 min
- **Errors during the run:**
  - 04:39 sem2d: `Could not load the custom kernel for multi-scale deformable attention: DLL load failed while
    importing MultiScaleDeformableAttention` (Grounding DINO falls back to its PyTorch code; a warning, not a stop;
    not in earlier records; a speed lead for this stage on Windows). Speed here ~4.6 s per frame (50 frames in ~4 min).
  - **~04:48: run stopped in sem2d** (last output 04:47:31, 166 2D mask files of 261, `run_full.log` 04:46:49):
    the agent's Claude Code session ended and its child processes ended with it (task notice "didn't finish before
    the previous session ended"). Not a pipeline error. Done before the stop: run_v8 select → ply 83.7 min
    (`timing.json`), layout 5.0 min (`stages.tsv`). Can continue with `run_full.sh … --from sem2d`.
  - 20:37 resumed (Tayyab "ok you can resume the training work on 134 and 135"): `run_full.sh … auto1 --from sem2d
    -- --auto` from `dataset/night_r134_r135.sh`, started as its own process (not a child of the agent session) so
    a session end cannot stop it again; R-135 follows in the same script. sem2d restarts from frame 0.
  - 20:37 → 20:49:48 sem2d done in 12 min 43 s (261 frames, `--every 4`). **20:49:57 paused by the agent at
    Tayyab's request** ("pause all processing by 9 pm max"): stopped at the start of sem3d (the `taskkill` of the
    chain left the `run_full.sh` subshells and `semantic3d.py` running; stopped by PID, none left, GPU idle).
    R-135 not started. Continue with `run_full.sh dataset/roomAttemptSadness2 auto1 --from sem3d -- --auto`.
  - 23:19 resumed (Tayyab "resume"): same detached chain (`dataset/night_r134_r135.sh`), now `--from sem3d`; R-135
    follows in the same script.
- **Result:** ran end to end from the raw video with no hand-set option (exit 0). Analyzer: normal SfM (97 % of
  the keyframes placed), densify on 2 weak / featureless windows of 59, DA3-BASE priors with the cut-off 1.1
  (`auto.json`). Model 1,425,538 Gaussians (R-069: 1,445,529). Semantics: 5 walls, 19 fixtures, 52 rejected
  detections, ceiling height 3.002 m (R-069 `semantic.json`: 2.819 m; true height not measured), floor tilt 0.26°,
  ceiling tilt 0.82°; one layout warning: "outline not closed: 4 corners for 5 walls … floor area is not computed".
  Mesh 892,047 triangles (907,390 before clean-up, 522 frames fused). Web bundle
  `prototype/web-ui/public/scans/roomAttemptSadness2_auto1/` 33 MB (same as R-069's). No held-out split, so no
  PSNR; quality not compared with R-069 except by the numbers above; not looked at in the viewer yet.
- **Verdict:** kept: test bench 1 of D-099 passes (the automatic pipeline runs end to end on a textured room).
  Open: the open outline (floor area missing) and the 6 % higher ceiling than R-069; Tayyab to look in the viewer.
  (2026-11-28, R-137: the ceiling difference is the layout code version, not the model: today's `layout.py` gives
  R-069 3.015 m against R-134's 2.937 m.)

### R-135 · 2026-11-27 · scan_009_057ed3beb4fc (featureless): `--auto` from the raw video, sensor-path stage (`auto1`)

- **Who / machine:** Tayyab (agent, night session) · RTX 3070 PC
- **Branch / commit:** `feature/auto-pipeline` (`run_v8.py --auto` with the `sensor` stage, `sensor_path.py`; D-099)
- **Dataset:** `dataset/scan_009_057ed3beb4fc`, raw video; nothing from the hand-made runs reused
- **Command(s):** `GPU_EVERY=120 bash scripts/run_full.sh dataset/scan_009_057ed3beb4fc auto1 -- --auto --split
  dataset/scan_009_057ed3beb4fc/s10_test.txt` (the split only for the comparison; log `r135.log`), then
  `eval_align.py` on its own cameras
- **Goal:** test bench 2 of D-099: does the analyzer send scan_009 to the sensor-path route by itself, does
  `sensor_path.py` rebuild the hand-made camera chain (R-071 → R-096) in one go, the chain's time end to end (never
  measured, PIPELINE_ANALYZER_PLAN §4), and the score against R-128 / R-133 (24.25) without any hand choice.
- **Start → end:** 2026-11-27 23:21:33 → 2026-11-28 00:33:26 (run_full.sh), evaluation to 00:38:16. run_v8 56.4 min
  (`timing.json`: select 1.69, sfm 3.92, analyze 0.01, sensor 17.58, densify 1.08, export 0.01, prior 1.77, init
  1.36 + 1.23 waiting for the CPU, train 27.22, ply 0.52); sensor path by step (`auto.json`): gyro bias 0.74, gyro
  rotations 2.36, prior BA 1.83, video tracks 3.20, mid export 3.23, scale drift 4.92, loop closure 1.05; then
  (`stages.tsv`) layout 0.1, sem2d 11.3, sem3d 0.1, verify 0.2, sem3d2 0.1, mesh 0.8, meshlabels 2.7, web 0.1, plan
  0.0 min. Whole chain from the raw video to the web bundle: 71.9 min (the first end-to-end time for scan_009)
- **Errors during the run:**
  - nothing stopped the run (exit 0). Started 23:21:33 (chain `dataset/night_r134_r135.sh`, right after R-134).
    23:45 prior (DA3) prints `[transformers] Disabling PyTorch because PyTorch >= 2.4 is required but found
    2.1.2+cu121`, `No module named 'triton'` and once per chunk `Error registering eval resolver: resolver 'eval' is
    already registered`: warnings, DA3 runs on (the first two are in the earlier scan_009 logs too, R-081 - R-092).
  - 00:18 sem2d: the MultiScaleDeformableAttention DLL warning as in R-134 (PyTorch fallback, not a stop).
  - 00:18 layout: **wrong room** (not a crash): floor y -3.305, ceiling y 3.979 -> room height 7.284 m, 2 walls
    (9.39 m, 2.81 m), plane fit rms 4.5 cm (R-134 0.9 cm); the ceiling candidates show floaters (36 % of the
    splats above the 3.95 m candidate). Everything after it inherits this: 0 fixtures, mesh surface 383 m2 "other"
    against walls 3.7 + 2.2, floor 1.9, ceiling 2.3 m2; mesh 4.81 M triangles (R-134 0.89 M). The earlier scan_009
    layouts were no better (v9pf: 2 walls, v9pgsr: 10 walls, both without a height); R-096 - R-133 ran no layout.
- **Result:** the analyzer sent scan_009 to the sensor path by itself (SfM placed 41 % of 894 keyframes, holes
  107 s of 188 s); after `sensor_path.py` 81 % placed, empty windows 22 -> 3 of 38; densify added 206 frames; DA3
  priors with the cut-off. Model 327,831 Gaussians (R-133: 398,401). Aligned PSNR on the 61 held-out frames both
  have (`eval_r135.csv` against `eval_r128.csv` / `eval_r133.csv`; 2 held-out frames dropped by the export):
  **23.07 vs R-128 24.46, R-133 24.47**; 60 - 90 s (blank wall) 22.21 vs 25.16 / 26.56; 134 - 140 s 18.51 vs
  18.50 / 17.29; outside 134 - 140 s 24.43 vs 26.24 / 26.61. On its own 67 frames: PSNR 21.25 -> aligned 22.86,
  SSIM 0.898. Off-path views (`offpath_views_r135/compare_plan.jpg`): the camera path has a different shape from
  R-128's (R-128's closes into a rectangle, R-135's does not), walls no cleaner. Web bundle
  `prototype/web-ui/public/scans/scan_009_057ed3beb4fc_auto1/` 15 MB.
- **Verdict:** inconclusive / not good enough yet: the automatic chain runs end to end on scan_009 in 72 min with no
  hand choice, but its cameras are worse than the hand-made chain's (-1.4 dB, -3 dB on the blank wall) and the
  layout fails. Likely cause (not checked): `sensor_path.py` does not reproduce R-096's loop closure (path shape);
  next step is to compare `sensor_path/model` with R-096's cameras step by step.

### R-136 · 2026-11-28 · newRoomAttemptSadness (best-model room, tape sheet): `--auto` from the raw video, held-out split (`auto1`)

- **Who / machine:** Tayyab (agent, night session; Tayyab: "plan accordingly, you should work the entire night") ·
  RTX 3070 PC
- **Branch / commit:** `feature/auto-pipeline` (D-099)
- **Dataset:** `dataset/newRoomAttemptSadness`, raw video (240 s); nothing reused
- **Command(s):** `dataset/night_r136.sh`: `GPU_EVERY=120 bash scripts/run_full.sh dataset/newRoomAttemptSadness auto1
  -- --auto --split dataset/newRoomAttemptSadness/work_sharp_sfm/offpath_test.txt` (log `r136.log`; split changed at the restart, see Errors), then
  `eval_align.py` on R-136 and on the reference `work_v9e2e_sfm/gs_v9e2e` (same split, each on its own cameras), and
  `tape_check.py` against `dataset/newRoomAttemptSadness/tape.csv`
- **Goal:** test bench 3 of D-099 and the report's main validation: does the automatic pipeline match the hand-set
  best recipe on the room with ground truth? Reference `v9_e2e` (`saved_models/2026-10-26_v9_e2e`, 96 min,
  held-out PSNR(cf) 25.16, room 6.617 m vs tape 6.70 m), semantics v10 15 / 17 fixtures (R-023 room).
- **Start → end:** 2026-11-28 01:21:24 → 03:08:24 (run_full.sh; 3 min lost to the restart; wall time 104.0 min from the restart), evaluation to 03:17:35.
  run_v8 (`timing.json`): select 2.14, sfm 28.43, analyze 0.02, densify 2.31, export 0.01, prior 1.86, init 17.53,
  train 32.85, ply 0.8 = 86.0 min; then (`stages.tsv`) layout 4.2, sem2d 13.3, sem3d 0.3, verify 0.2, sem3d2 0.2, mesh
  0.5, meshlabels 1.3, web 0.1, plan 0.0 = 20.1 min; 106.1 min of stages from the raw video to the web bundle
- **Errors during the run:**
  - 01:21:24 started; select 2.1 min chose `--window 7` (auto: 7,200 video frames / budget 1100) and 1005 frames.
    The v9_e2e split was made on window-6 frames, so most held-out names would not exist in this selection.
    01:23 stopped by the agent during SfM (`stage sfm failed (4294967295)` in the log = the stop, not an error);
    the split mapped to the nearest selected frame (`dataset/newRoomAttemptSadness/offpath_test_auto1.txt`: 49 of 79
    exact, the rest <= 6 video frames = 0.2 s away, 62 distinct frames); partial COLMAP database removed;
    01:24:20 restarted `--from sfm -- --auto --split offpath_test_auto1.txt` (select output kept). The comparison
    with v9_e2e pairs each original held-out frame with its mapped frame.
  - 03:08:24 `run_full.sh` ended with exit 1 although every stage finished and was timed ("all done", `stages.tsv`
    complete); not from a stage (cause not checked; R-134 / R-135 ended with 0).
  - 03:17 the reference evaluation (`eval_align.py` on v9_e2e) failed: `can't open/read file … work_v9e2e_sfm\images    frame_00424.jpg`: v9_e2e's undistorted images (and its keyframes) were deleted in the 2026-11-26 disk clean-up. The
    79 held-out frames were rebuilt from the video (sequential read and JPEG step as `select_sharp.py`, OpenCV undistort
    with the run's own OPENCV camera into its pinhole camera, 1900 x 1067); the reference evaluation reruns after R-143
    (`dataset/night_r136ref.sh`, one GPU job at a time), done 05:26: unaligned 25.16 / SSIM 0.8249, the same as the
    25.16 / 0.8247 measured on 2026-10-26: the rebuilt frames are right.
  - `tape_check.py`'s summary line (mean 0.84 %, max 1.90 %) mixes R-136's room length with the six `manual` rows of
    `tape.csv`, which hold values measured in the v3 viewer (2026-10-11), not in this model: only the room length is
    R-136's.
- **Result:** analyzer: normal SfM (100 % of 1005 keyframes placed), window 7, densify 5 of 48 windows (+94 frames),
  DA3 priors (`auto.json`). Model 637,000 Gaussians (v9_e2e 619,056). **Held-out (62 frames, the mapped v9_e2e
  split): PSNR 24.61 before / 25.33 after alignment, SSIM 0.8222 / 0.8350**, correction median 0.15 deg
  (`eval_r136.csv`); v9_e2e on its 79 frames, colour-fit PSNR without alignment: 25.16 / SSIM 0.8247 (2026-10-26,
  `eval_offpath.py`; same-tool comparison after R-143). **Room 6.575 x 4.380 m, closed, 5 walls, height 2.811 m**
  (layout; semantics 2.838 m), floor 29.82 m2; tape room length 6.700 m: -12.5 cm, **-1.86 %** (v9_e2e 6.617 m,
  -1.24 %). 17 fixtures (5 door, 3 power socket, 3 ceiling light, 2 light switch, window, tube light, lamp, doorway;
  unchecked), 43 rejected. Mesh 1.84 M triangles (1.95 M before clean-up, 548 frames). Web bundle
  `prototype/web-ui/public/scans/newRoomAttemptSadness_auto1/` 20 MB.
- **Reference (same tool, 05:26):** v9_e2e on its 79 held-out frames: PSNR 25.16 → aligned **25.44**, SSIM 0.8295
  (`work_v9e2e_sfm/eval_v9e2e.csv`). On the 49 held-out frames both runs have exactly: **v9_e2e 25.51, R-136 25.35**
  (-0.16 dB); all 79 paired with their mapped frame: 25.44 vs 25.28.
- **Verdict:** kept: on the room with ground truth the automatic pipeline gives a closed room within 1.9 % of the tape
  and held-out quality within 0.16 dB of the hand-set v9 on the same 49 frames (25.35 vs 25.51 aligned), in 106 min of stages with no hand choice. Fixtures to be checked by a person.

### R-137 · 2026-11-28 · layout fallback for implausible floors / ceilings, tested on five models (layout only, no training)

- **Who / machine:** Tayyab (agent, night session) · RTX 3070 PC
- **Branch / commit:** `feature/auto-pipeline`, `layout.py` with the change uncommitted at test time (committed right
  after, same session)
- **Dataset:** existing models: R-135 (`scan_009…/work_auto1_sfm/gs_auto1`), R-133 (`work_v9pdc_sfm/gs_v9pdc`), R-134
  (`roomAttemptSadness2/work_auto1_sfm/gs_auto1`), R-069 (`work_v9pgsr8_sfm/gs_v9pgsr8`), v9_e2e
  (`newRoomAttemptSadness/work_v9e2e_sfm/gs_v9e2e`)
- **Command(s):** `layout.py --ply <gs>/splat.ply --work <work> --out <scratchpad>/layout_test/<name> --raised_max 1.5
  --infer_gap 6` for each (the `run_full.sh` options), started 01:30 while R-136 was in the CPU-only SfM mapper. Entry
  written after the run (should have been before; the agent's slip).
- **Goal:** the R-135 layout (floor 3.42 m below the cameras, room 7.28 m) must become plausible, and rooms with a
  plausible floor and ceiling must not change. Change: a floor outside 0.5 - 2.2 m below the median camera falls back
  to the strongest horizontal plane inside that band, else to an assumed floor 1.4 m below the median camera (median
  camera 1.37 - 1.41 m above the floor in R-069, R-134, v9_e2e); ceiling candidates restricted to 2.0 - 5.0 m above the
  floor and >= 0.4 m above the 98th-percentile camera; each fallback writes a warning and `floor_source`.
- **Start → end:** 01:30:22 → 01:50 (about 20 min, ~6 min per textured model; the R-135 / R-133 layouts ~15 s)
- **Errors during the run:** R-069 and v9_e2e exit 1 after `layout.json` was written: the `corners.jpg` picture needs
  the keyframe images, deleted in the 2026-11-26 disk clean-up (`can't open/read file … images/frame_00007.jpg`). Not
  related to the change.
- **Result:**

  | Model | Before (stored layout) | After |
  |---|---|---|
  | R-135 | floor 3.42 m below cameras, 7.28 m, 2 walls | floor not seen, assumed; first pick 3.56 m (strongest plausible ceiling, warning: floaters), **final 5.25 m** after the D-072 wall-top rule (walls reach 4.43 m: floaters); 9 walls, 7 corners, not closed |
  | R-133 | (no stored layout; floor found 2.42 m below cameras) | floor plane 1.92 m below cameras; first pick 2.86 m, **final 4.86 m** after the wall-top rule (walls reach 4.74 m); 8 walls, not closed |
  | R-134 | 2.937 m, 5 walls | 2.937 m, 5 walls, floor identical (unchanged) |
  | R-069 | 2.78 m (stored, older `layout.py`) | first pick 2.775 m as before; 3.015 m after the D-072 wall-top rule |
  | v9_e2e | 2.70 m (stored, older `layout.py`) | first pick 2.717 m as before; 2.833 m after the D-072 wall-top rule, closed, 4 walls |

  In R-134, R-069 and v9_e2e the floor and the chosen ceiling candidate are the same as without the change (floor
  plausible; first candidate plausible with < 3 % above). Their differences from the stored files come from layout
  changes made after those files (D-072), which also explains R-134's 3.00 m vs R-069's stored 2.82 m (open point in
  R-134): with today's code R-069 gives 3.015 m. scan_009's two models still disagree (final 5.25 vs 4.86 m, first
  picks 3.56 vs 2.86 m): no floor is reconstructed in that recording and floaters make its walls look 4.4 - 4.7 m tall,
  so its height is not trustworthy either way (the warning says so). (Corrected 2026-11-28 03:30: this table first gave
  only the first picks for R-135 / R-133; the final heights were read from the test's `layout.json`.)
- **Verdict:** kept (committed on `feature/auto-pipeline`): no change on the textured rooms; R-135 7.28 → 5.25 m, still
  not plausible because of D-072's wall-top rule on floater walls. No further rule without a tape height of scan_009.
  Heights of scan_009 not trustworthy (no tape). R-135's downstream (semantics, mesh, web) still uses the old layout;
  rerun after R-136.

### R-138 · 2026-11-28 · scan_009 R-135: layout → plan again with the R-137 layout fallback (`auto1`)

- **Who / machine:** Tayyab (agent, night session) · RTX 3070 PC
- **Branch / commit:** `feature/auto-pipeline` (9f83a69 or later)
- **Dataset:** R-135's model `dataset/scan_009_057ed3beb4fc/work_auto1_sfm/gs_auto1` (no retraining; its 2D masks
  `semantic2d_v10` reused)
- **Command(s):** in `dataset/night_after_r136.sh` (starts when R-136 has ended): `layout.py` with `run_full.sh`'s
  options, then `GPU_EVERY=0 bash scripts/run_full.sh dataset/scan_009_057ed3beb4fc auto1 --from sem3d -- --auto`
  (log `r138.log`); the old layout and web bundle are kept as `layout_r135/` and `…_auto1_r135/`
- **Goal:** R-135's semantics, mesh labels, web bundle and plan on the plausible layout (R-137), so the scan_009
  bundle no longer says 7.27 m.
- **Start → end:** 2026-11-28 03:17:58 → 03:22:38 (4.7 min): layout 9 s, then (`gs_auto1/stages_r138.tsv`: `run_full.sh` appended them to R-135's `stages.tsv`, which made
  `run_times.py update` mix the two runs; moved to their own file at 03:35, R-135's row restored) sem3d 0.1,
  verify 0.2, sem3d2 0.2, mesh 1.0, meshlabels 2.8, web 0.1, plan 0.0 min
- **Errors during the run:** none (exit 0). The old layout is in `gs_auto1/layout_r135/`, the old bundle moved to
  `prototype/web-ui/scans_archive/scan_009_057ed3beb4fc_auto1_r135/` (it was copied into `public/scans/` first, where the
  viewer would have listed it as a scan)
- **Result:** layout: floor assumed (not seen), first ceiling 3.56 m, raised to **5.25 m** by D-072's wall-top rule (floater
  walls reach 4.43 m); 9 walls, 7 corners, not closed. Semantics: ceiling 5.239 m, 4 fixtures (77 rejected; R-135: 0),
  Gaussians per class: other 302,111, walls 14,742, floor 4,346, ceiling 4,128, door 1,027, air conditioner 1,477; mesh
  surface still mostly "other" (376 m2). Bundle 15 MB.
- **Verdict:** kept as the current scan_009 automatic bundle (better than R-135's 7.27 m and 0 fixtures), but its height is
  not trustworthy: the recording has no reconstructed floor and floaters lengthen the walls (R-137).

### R-139 · 2026-11-28 · `.spz` web splats against the trained `.ply`: size and render quality (5.4 / E6)

- **Who / machine:** Tayyab (agent, night session) · RTX 3070 PC
- **Branch / commit:** `feature/auto-pipeline` (`spz_quality.py`, new)
- **Dataset:** four web bundles and the models they were made from: R-134 (`roomAttemptSadness2_auto1`), R-069
  (`roomAttemptSadness2_v9pgsr8`), the best model R-023 (`newroom`, `saved_models/2026-10-27_v9_semantic_pgsr`, cameras
  of `work_v9e2e_sfm`), R-136 (`newRoomAttemptSadness_auto1`)
- **Command(s):** in `dataset/night_after_r136.sh`, after R-138: `spz_quality.py --ply <model>/splat.ply --spz <bundle>
  --work <work_sfm> --out <model>/spz_quality.json` (log `dataset/r139.log`)
- **Goal:** the quality cost of the `.spz` compression (never measured: COMPLETION_PLAN 5.4, report E6, input to
  OD-1): PSNR / SSIM of the decoded `.spz` render against the `.ply` render from the same cameras, and the size.
  Decoder checked on R-134's bundle before the run (CPU): same 1,425,538 Gaussians in the same order, positions within
  0.12 mm, rotations dot 0.9999998, spz version 3, SH degree 3.
- **Start → end:** 2026-11-28 03:22:38 → 03:24:00 (1.4 min for four bundles)
- **Errors during the run:** none
- **Result:** 

  | Bundle (model) | Gaussians | `.ply` MB | `.spz` MB | Smaller | Frames | PSNR mean / min (dB) | SSIM |
  |---|---|---|---|---|---|---|---|
  | R-134 bedroom auto | 1,425,538 | 353.5 | 25.6 | 92.8 % | 53 (every 20th) | 36.12 / 30.90 | 0.9898 |
  | R-069 bedroom | 1,445,529 | 358.5 | 26.0 | 92.7 % | 50 (every 20th) | 36.52 / 30.42 | 0.9898 |
  | R-023 newroom (best model) | 605,481 | 150.2 | 11.5 | 92.3 % | 79 held-out | 35.82 / 34.11 | 0.9826 |
  | R-136 newRoom auto | 637,000 | 158.0 | 12.1 | 92.3 % | 62 held-out | 36.49 / 34.48 | 0.9833 |

  PSNR / SSIM of the decoded `.spz` render against the `.ply` render from the same camera (compression only, no photo).
  Every bundle holds all the model's Gaussians (same count), SH degree 3 kept, same axes.
- **Verdict:** kept: `.spz` is 92.3 - 92.8 % smaller and renders at 35.8 - 36.5 dB / SSIM 0.98 - 0.99 against the
  uncompressed model (NFR4 met with the quality measured; input to OD-1, report E6).

### R-140 · 2026-11-28 · scan_009: `--auto` with the R-079 step in the sensor path (`--track_dirs`, `auto2`)

- **Who / machine:** Tayyab (agent, night session) · RTX 3070 PC
- **Branch / commit:** `feature/auto-pipeline` (`sensor_path.py --track_dirs`, `run_v8.py --track_dirs`)
- **Dataset:** `dataset/scan_009_057ed3beb4fc`, raw video; nothing reused
- **Command(s):** `dataset/night_r140.sh` (starts when R-138 / R-139 have ended): `GPU_EVERY=120 bash
  scripts/run_full.sh dataset/scan_009_057ed3beb4fc auto2 -- --auto --track_dirs --split
  dataset/scan_009_057ed3beb4fc/s10_test.txt` (log `r140.log`), then `eval_align.py` and the comparison with R-128 /
  R-135 on their common held-out frames
- **Goal:** why R-135 (automatic) is 1.4 dB below the hand chain. Diagnosis 2026-11-28 (R-135 cameras vs R-128's,
  611 common frames, Sim3 fit): rotations agree step by step (median 0.18 deg between consecutive frames), positions
  drift apart from ~45 s (median 0.9, up to 1.7 units). The hand chain's loop solve had 6,148 pair directions and
  2,189 loop pairs, R-135's 3,031 and 926. Two differences: `sensor_path.py` left out R-079's second rot_sfm with the
  video-track directions (the step that made the path follow the tracks through the blank wall), and the hand chain
  started from ALIKED matches (R-046 / R-048), the automatic one from SIFT. This run adds the first; if it closes the
  gap, `--track_dirs` becomes the sensor-path default (Tayyab to decide).
- **Start → end:** 2026-11-28 03:24:19 → 04:29:23 (run_full.sh), evaluation to 04:34:49. run_v8 (`timing.json`): select 1.45, sfm
  3.72, analyze 0.0, sensor 16.58 (gyro bias 0.82, rot_sfm 2.45, prior BA 2.41, **track_dirs 4.72**, video tracks 2.0, mid
  export 2.55, scale drift 0.68, loop 0.72), densify 1.04, export 0.01, prior 1.35, init 1.18 + 0.45 CPU wait, train
  22.88, ply 0.5 = 49.2 min; then layout 0.1, sem2d 12.6, sem3d 0.1, verify 0.1, sem3d2 0.1, mesh 0.8, meshlabels 1.8,
  web 0.1, plan 0.0 min (65.1 min wall)
- **Errors during the run:** `run_full.sh` ended with exit 1 after "all done" (as R-136): found and fixed the same night, see
  `scripts/run_full.sh` commit 4beb0a3 (under `set -euo pipefail` the GPU monitor's step grep ended the monitor when
  `train.log` had no step line; the EXIT trap's failed `kill` then became the script's exit status; reproduced with a
  minimal script: old trap exit 1, new 0). While testing the fix, `run_full.sh … auto2 --from plan` ran three times
  (~1 s each): three extra headers in `gs_auto2/run_full.log`; their `plan` lines were removed from `stages.tsv` again.
  Evaluation: 8 held-out frames not in this model (export dropped them).
- **Result:** track_dirs step: video tracks gave 4,403 keyframe pairs (median 23 correspondences); the second rot_sfm
  kept 658 of 894 cameras (residual < 10 deg) (R-135's chain 734); loop solve: 2,799 pair directions, 863 loop pairs
  (`--track_dirs` does not add to the image pair cache); placed after the sensor path 69 % (R-135 81 %). Model 419,001
  Gaussians. Held-out (61 in the model): PSNR 18.65 → aligned 21.61, SSIM 0.866, correction median 3.89 deg (R-135:
  0.63 deg). **On the 56 frames all four share (aligned): R-140 21.81, R-135 23.03, R-128 24.33, R-133 24.41**; 0 - 30 s
  27.10 / 26.52 / 27.39 / 27.43; **60 - 90 s (blank wall) 17.60 / 22.21 / 25.16 / 26.56**; 134 - 140 s 17.35 / 18.51 /
  18.50 / 17.29; 140 s + 23.16 / 22.95 / 25.23 / 25.09.
- **Verdict:** rejected: `--track_dirs` (R-079's step alone, on SIFT matches) makes the automatic chain worse, most on
  the blank wall (-4.6 dB vs R-135); it stays opt-in (default off). The ALIKED difference is tested next without it
  (R-145, changed at 04:35 from `--track_dirs` + ALIKED to ALIKED only).

### R-141 · 2026-11-28 · ARCore-only camera path against our cameras on three rooms (E1 part; read-only, CPU)

- **Who / machine:** Tayyab (agent, night session) · RTX 3070 PC, CPU only (while R-136 trained)
- **Branch / commit:** `feature/auto-pipeline`; script inline (Python, Umeyama Sim3 fit), result
  `scratchpad/e1_arcore_vs_sfm.json`
- **Dataset:** the `--auto` runs' keyframes: newRoomAttemptSadness (R-136 `work_auto1`, SfM at 01:52), roomAttemptSadness2
  (R-134), scan_009 (R-135, final cameras = sensor path)
- **Command(s):** for every keyframe with a real ARCore pose (`c2w_arcore`, not an IMU-fallback or densified frame)
  that our pipeline also placed: Sim3 fit of the ARCore camera centres onto ours, then the position error per frame
- **Goal:** COMPLETION_PLAN E1 / final-1 exit gate (d), first part: how far is the phone's own tracking from the
  cameras the pipeline uses, and how much of the walk does ARCore track
- **Start → end:** 2026-11-28 ~02:00, under a minute
- **Errors during the run:** first try counted IMU-fallback frames as ARCore frames and failed on a missing
  `arcore_pose` key (normal frames do not have it); recomputed with `c2w_arcore` and `fallback`
- **Result:**

  | Room | Keyframes | ARCore tracked | Placed by us | ARCore vs ours: median / p90 / RMSE | Sim3 scale |
  |---|---|---|---|---|---|
  | newRoomAttemptSadness | 1005 | 1005 (100 %) | 1001 | 0.245 / 0.690 / 0.375 | 0.981 |
  | roomAttemptSadness2 | 1060 | 938 (88 %) | 1025 | 0.138 / 0.337 / 0.360 | 0.830 |
  | scan_009 | 894 | 230 (26 %) | 727 (81 %, sensor path) | 1.328 / 3.678 / 2.214 | 0.921 |

  Units: metres for the two SfM rooms (SfM is Sim3-aligned to ARCore), sensor-path units for scan_009 (metric only
  approximately). The reference is our own cameras, not ground truth.
- **Verdict:** kept as evidence for the report (E1 part): ARCore's path is 0.14 - 0.25 m (median) from the SfM cameras
  on textured rooms and tracks only a quarter of the featureless walk. Not done: visual-only COLMAP without ARCore
  priors vs with them (the other half of E1).

### R-142 · 2026-11-28 · E1 second half: visual-only SfM against ARCore-guided SfM on the same keyframes (SfM only)

- **Who / machine:** Tayyab (agent, night session) · RTX 3070 PC
- **Branch / commit:** `feature/auto-pipeline` (`sfm_colmap.py --pairs visual`, `sfm_compare.py`, new)
- **Dataset:** the keyframes of R-136 (newRoomAttemptSadness, 1005) and R-135 (scan_009, 894), densified frames left out
  (`work_e1vis/frames.json`, images linked from `work_auto1/images`)
- **Command(s):** `dataset/night_r142.sh` (after R-140): `sfm_colmap.py --work <ds>/work_e1vis --out <ds>/work_e1vis_sfm
  --pairs visual --retrieval 20 --stage {extract, match, map}` (the R-136 / R-135 SfM settings without the ARCore-pose
  neighbours: temporal +-10 and 20 retrieval pairs per frame), then `sfm_compare.py` against R-136's
  `sparse_predensify` / R-135's `sparse_sfm` (ARCore-guided, same keyframes)
- **Goal:** COMPLETION_PLAN E1 / final-1 exit gate (d): what the ARCore guidance adds to SfM (frames placed per 15 s,
  camera disagreement, SfM time). ARCore-only vs our cameras is R-141.
- **Start → end:** 2026-11-28 04:34:56 → 04:54:40 (newRoom SfM 966 s = 16.1 min, scan_009 214 s = 3.6 min)
- **Errors during the run:** none. (The script's own `cmd //c mklink /J` would have failed: Git Bash rewrites `/J`; the two image
  junctions were made beforehand with PowerShell at ~02:00, so the script skipped that line.)
- **Result:** 

  | Room | Keyframes | Placed visual-only | Placed ARCore-guided | Camera disagreement (Sim3 fit) |
  |---|---|---|---|---|
  | newRoomAttemptSadness | 1005 | 1005 (100 %) | 1005 (100 %) | median 0.23 m, p90 0.28 m (R-136's scale 0.6585); a few single frames 3.7 - 11 m apart |
  | scan_009 | 894 | 409 (45.7 %) | 409 (45.7 %) | median 2.30, p90 4.38 raw units, scale 0.557 between them |

  The ARCore pairs (temporal + 20 ARCore-pose neighbours + 20 retrieval) against visual-only (temporal + 20 retrieval):
  same frames placed in every 15 s window on both rooms (scan_009: 30 - 60 s and 105 - 120 s empty in both). On newRoom
  the two solutions differ by 0.07 - 0.31 m per 15 s (a smooth bend, which one is closer to the truth is not known);
  on scan_009 the two partial models disagree strongly (both are wrong in the weak parts: R-135 / R-145). Visual-only
  SfM on newRoom took 16.1 min (extract + match + map); the ARCore-guided `sfm` stage of R-136 took 28.43 min including
  undistort and export (not the same span; the map phases were not timed separately here).
- **Verdict:** kept as report evidence (E1): with retrieval pairs, the ARCore-guided pairs add no placed frames on these two
  recordings; ARCore's value in the pipeline is metric scale and gravity (D-014, R-141), not track completion.

### R-143 · 2026-11-28 · Web viewer load time and frame times on the fixed viewer, seven scans (E5, desktop)

- **Who / machine:** Tayyab (agent, night session) · RTX 3070 PC (headless Chrome, ANGLE D3D11)
- **Branch / commit:** viewer from `fix/viewer-perf` (214b9aa) built in a temporary worktree
  (`scratchpad/wtv`, `npm ci` + `next build`; the scan bundles linked in from the main checkout);
  `scripts/viewer_perf.mjs` (the 2026-11-26 harness, moved into the repo)
- **Dataset:** web bundles R-134, R-136, R-138 (scan_009), R-069, R-023 (`newroom`), and scans #7 / #8 (`r1119c`) from
  the R2 bucket (load time includes the download)
- **Command(s):** `dataset/night_r143.sh` (after R-142): `next start -H 127.0.0.1 -p 4173` with `SCANS_BASE_URL` = the
  R2 URL, then `node scripts/viewer_perf.mjs http://127.0.0.1:4173/viewer/<page> <label> 240` per scan (load until the
  loading pill is gone, idle 4 s, drag 6 s, hover 4 s), output `dataset/r143_viewer/perf.txt` + screenshots; the server
  is stopped at the end (`r143_stop.ps1`)
- **Goal:** COMPLETION_PLAN E5 (desktop part): load time and frame times of the viewer that will be merged, on the
  scans of the report. NFR5 asks for a mid-range phone browser: not measured here.
- **Start → end:** 2026-11-28 04:54:57 → 05:12:21 (server up 04:55:05, stopped 05:12:21 by `r143_stop.ps1`: node PID 35472)
- **Errors during the run:** the four bundles served from the main checkout through junctions (R-134, R-136, R-138, R-069) never
  finished loading (`loaded=false in 240 s`); the server log shows no error. Probable cause, not checked: `next start`
  does not serve files through a junction that points outside the project (the build refused such links, see the
  build at 02:05). The best model (`newroom`, a real folder in the worktree) and the two R2 scans loaded.
- **Result:** 

  | Scan | Load | Idle / drag / hover frames | Median frame | Worst frame | Long tasks |
  |---|---|---|---|---|---|
  | best model (`newroom`, R-023, 605,481 Gaussians) | 2.2 s (local) | 799 / 1,203 / 800 | 5.0 ms | 5 ms | 0 |
  | scan #7 (brick, R2) | 6.1 s (download from R2) | 799 / 1,200 / 800 | 5.0 ms | 10 ms | 0 |
  | scan #8 (R2) | 7.6 s (download from R2) | 800 / 1,166 / 801 | 5.0 ms | 15 ms | 0 |

  Headless Chrome, 1600 x 900, RTX 3070 (ANGLE D3D11), viewer from `fix/viewer-perf`. 5.0 ms = the frame pacing of
  headless Chrome (200 frames per second), so the GPU was not the limit. No context loss. Screenshots in
  `dataset/r143_viewer/`.
- **Verdict:** kept for the three scans measured (desktop E5: loads in 2 - 8 s, no frame above 15 ms); the four local
  bundles not measured (to repeat with the bundles copied, not linked). NFR5 on a phone still not measured.

### R-144 · 2026-11-28 · OD-10 under `--auto`: R-136 from `init` with the photometric PatchMatch (`auto3`)

- **Who / machine:** Tayyab (agent, night session) · RTX 3070 PC
- **Branch / commit:** `feature/auto-pipeline`
- **Dataset:** a copy of R-136's selection and SfM / priors (`work_auto1` → `work_auto3`, `work_auto1_sfm` →
  `work_auto3_sfm` without `gs_auto1` and `semantic2d_v10`), so only the init differs
- **Command(s):** `dataset/night_r144.sh` (after R-136's reference evaluation): `python src/arcore3dgs/run_v8.py --dataset
  dataset/newRoomAttemptSadness --tag auto3 --from_stage init --auto --split dataset/newRoomAttemptSadness/offpath_test_auto1.txt
  --init_args=--photometric` (log `r144.log`), then `eval_align.py` on the same 62 held-out frames as R-136
- **Goal:** evidence for OD-10 inside the automatic recipe: R-063 measured the photometric init at 7.5 vs 20.1 min with
  equal quality on the old recipe; here R-136's init took 17.5 min. Same frames, same SfM, same priors: init time,
  training time and held-out PSNR / SSIM against R-136 (24.61 / aligned 25.33). Model only (no layout / semantics).
- **Start → end:** 2026-11-28 05:26:03 → 06:13:24 (copy 3.2 min, run_v8 from init 44.1 min), evaluation to 06:24:25
- **Errors during the run:** none
- **Result:** `timing.json`: **init 7.54 min (R-136 17.53)**, train 35.78 (R-136 32.85), ply 0.8 = 44.1 min from init (R-136
  51.2). Held-out, same 62 frames: PSNR 24.50 → aligned **25.11**, SSIM 0.8335 (R-136 24.61 → 25.33, 0.8350); 26 of 62
  frames better than R-136. On the 49 frames shared with v9_e2e: R-144 25.13, R-136 25.35, v9_e2e 25.51.
- **Verdict:** inconclusive: the photometric init saves 10.0 min of init (7.1 min net, training +2.9) at -0.22 dB aligned
  on the same frames; one run each, run-to-run spread on this room not measured (scan_009: per-stretch +-0.9 dB, R-088).
  Input to OD-10 (Tayyab).

### R-145 · 2026-11-28 · scan_009: `--auto` with ALIKED matching (`auto4`)

- **Who / machine:** Tayyab (agent, night session) · RTX 3070 PC
- **Branch / commit:** `feature/auto-pipeline` (no code change: `run_v8.py --sfm_args "--feature aliked"`)
- **Dataset:** `dataset/scan_009_057ed3beb4fc`, raw video
- **Command(s):** `dataset/night_r145.sh` (after R-144): `GPU_EVERY=120 bash scripts/run_full.sh
  dataset/scan_009_057ed3beb4fc auto4 -- --auto --sfm_args "--feature aliked" --split
  dataset/scan_009_057ed3beb4fc/s10_test.txt` (model and downstream), then `eval_align.py` and `offpath_views.py` vs R-128
- **Goal:** the second difference between R-135 and the hand chain (R-140 goal): the hand chain's pair directions came
  from ALIKED matches (R-046 / R-048: 6,148 directions, 2,189 loop pairs); with SIFT the automatic chain had 3,031 / 926
  (R-135) and 2,799 / 863 (R-140, `--track_dirs` does not add to that cache). Does ALIKED give the loop solve the pairs? (Planned with `--track_dirs` too; dropped at 04:35 after R-140 rejected
  it, before the run started: the chain was stopped while waiting and restarted.)
- **Start → end:** 2026-11-28 06:24:36 → 07:56:03 (run_full.sh, exit 0: the first long run with the fixed exit status),
  evaluation to 08:02:32. run_v8 73.2 min (`timing.json`): select 1.44, **sfm 20.45** (ALIKED; SIFT in R-135 3.92),
  analyze 0.01, sensor 20.74 (gyro bias 3.04, rot_sfm 3.72, prior BA 2.56, video tracks 3.29, mid export 2.99, scale
  drift 2.97, loop 1.92), densify 1.05, export 0.01, prior 1.48, init 1.9 + 0.23, train 25.36, ply 0.53; then layout
  0.1, sem2d 13.9, sem3d 0.1, verify 0.2, sem3d2 0.1, mesh 0.9, meshlabels 2.6, web 0.1, plan 0.0 (91.5 min wall)
- **Errors during the run:** none (exit 0 everywhere)
- **Result:** SfM with ALIKED placed **78 % of the keyframes** (R-135 SIFT 41 %); the analyzer still chose the sensor path
  (holes); after it 74 % placed; densify +206 frames. Loop solve: **3,943 pair directions, 1,099 loop pairs** (R-135
  3,031 / 926; hand chain 6,148 / 2,189). Model 387,444 Gaussians. Held-out: all 69 frames in the model; PSNR 21.07 →
  aligned 25.10, SSIM 0.912, correction median 1.21 deg. **On the 61 frames shared with R-135, R-128 and R-133
  (aligned): R-145 25.68, R-135 23.07, R-128 24.46, R-133 24.47**; 0 - 30 s 26.90 / 26.52 / 27.39 / 27.43; 30 - 60 s
  25.58 / 22.01 / 24.92 / 24.03; **60 - 90 s (blank wall) 28.66 / 22.21 / 25.16 / 26.56**; 90 - 134 s 26.87 / 28.95 /
  28.50 / 29.18 (2 frames); **134 - 140 s 22.05 / 18.51 / 18.50 / 17.29**; 140 s + 23.25 / 22.95 / 25.23 / 25.09. On the
  63 frames shared with R-128: 25.46 vs 24.25. Layout: floor found (plausible), ceiling 4.27 m after D-072's wall-top
  rule (first pick 3.24 m, floaters warning), 10 walls, not closed; 14 fixtures. Bundle 16 MB
  (`scan_009_057ed3beb4fc_auto4`).
- **Verdict:** kept: **the automatic pipeline with ALIKED matching is the best scan_009 model so far** (+1.2 dB over the
  best hand-made model on the same 61 frames, +2.6 dB over R-135; best on the blank wall and on the 134 - 140 s stretch
  that broke every earlier run), with no hand choice, in 91.5 min. Weaker after 140 s. SfM 16.5 min slower than SIFT.
  Room height still not trustworthy. ALIKED for the sensor route (or for all recordings): OD-17, Tayyab.

### R-146 · 2026-11-28 · newRoomAttemptSadness (textured, tape room): `--auto` with ALIKED matching (`auto5`)

- **Who / machine:** Tayyab (agent; Tayyab: "we need to test it on a featurefull recording too") · RTX 3070 PC
- **Branch / commit:** `feature/auto-pipeline` (no code change: `--sfm_args "--feature aliked"`)
- **Dataset:** `dataset/newRoomAttemptSadness`, raw video; nothing reused
- **Command(s):** `dataset/day_r146.sh`: `GPU_EVERY=120 bash scripts/run_full.sh dataset/newRoomAttemptSadness auto5 --
  --auto --sfm_args "--feature aliked" --split dataset/newRoomAttemptSadness/offpath_test_auto1.txt` (log `r146.log`;
  the same keyframe selection as R-136, window 7, so R-136's mapped split applies), then `eval_align.py` and
  `tape_check.py`
- **Goal:** OD-17: R-145 showed ALIKED far better than SIFT on the featureless scan_009 (25.68 vs 23.07). Does it hold
  or hurt on a textured room? Against R-136 (SIFT, same everything else): aligned 25.33 on the same 62 frames, tape
  -1.86 %, SfM 28.4 min, 106.1 min in all. Started while Tayyab views scans in the web viewer (the training stage may
  slow the viewer).
- **Start → end:** 2026-11-28 12:45:00 → paused 13:02 (in SfM) → resumed 14:53:27 → 16:45:02 (`run_full.sh`, exit 0),
  evaluation and tape check to 16:54:08. From the resume 111.6 min wall. run_v8 (`timing.json`): select 2.57 (from the
  first start, kept), sfm 52.63, analyze 0.01, densify 1.63, export 0.01, prior 2.05, init 17.68, train 32.51, ply 0.85
  = 109.9 min; then (`stages.tsv`) layout 2.1, sem2d 0.0, sem3d 0.1, mesh 0.6, meshlabels 1.3, web 0.1, plan 0.0 = 4.2
  min (fixture detection skipped, `SEMANTICS=0`; not comparable with R-136's 20.1)
- **Errors during the run:**
  - 12:45 started; select 2.6 min (window 7, as R-136). **13:02 paused by the agent at Tayyab's request** ("pause the
    current training"), during SfM's ALIKED feature extraction (still running after ~15 min; on scan_009 R-145 the whole
    ALIKED SfM took 20.5 min; the web viewer was using the GPU too). The chain and all its processes (COLMAP, run_v8,
    run_full, tee) stopped by PID; GPU idle after. Resume with `--from sfm` (the extraction restarts; the partial
    `database.db` is removed by `sfm_colmap.py`). Tayyab also asked to skip the semantic labelling for now: the resume
    uses `SEMANTICS=0` (no fixture detection, walls / floor / ceiling still labelled).
  - Resumed by the agent at Tayyab's request ("ok resume"), commit 910d856: `SEMANTICS=0 GPU_EVERY=120 bash
    scripts/run_full.sh dataset/newRoomAttemptSadness auto5 --from sfm -- --auto --sfm_args "--feature aliked" --split
    dataset/newRoomAttemptSadness/offpath_test_auto1.txt` (same `day_r146.sh`). Its stage times are not comparable
    with R-136's for the semantic stages (skipped here).
  - SfM took 52.6 min (R-136 SIFT: 28.4). Between 14:53 and about 15:50 the agent built and tested the web UI on the
    same PC (`next build`, eslint, headless Chrome with software rendering, all CPU), so part of the difference may be
    CPU contention: not measured how much. (Corrected 2026-11-30 from the COLMAP log times: ALIKED
    extraction 25.2 min vs SIFT 0.6, matching 18.4 vs 1.0, vocabulary tree 2.5 vs 4.3, mapper 5.8 vs 21.4: the
    extra time is extraction and matching; whether the checks slowed them is not measured.) R-145 (scan_009, no contention noted) took 20.5 min for ALIKED SfM.
  - **Layout wrong on this model (no error, wrong output):** 6 walls, corners 41 - 82 deg, "room length" 4.374 m (the
    room's width). `layout.py --debug` (16:55, scratchpad `layout_r146_debug`): the far end wall (3.58 m long, the
    largest vertical plane, area 1,340,099) was dropped as `outside` behind a 2.25 m long surface 0.09 - 1.83 m above
    the floor in the middle of the room (furniture face, not checked visually), which counted as a wall and, being
    >= 2 m long, could hide surfaces behind it (`layout.py` lines 270 - 281, the doorway rule). Not ALIKED-specific:
    the same (current) `layout.py` on R-136's model still gives 4.380 x 6.575 m with 89 deg corners (scratchpad
    `layout_r136_now`); in R-136's model that surface is not a wall candidate. Layout fix: see the next run.
  - `tape_check.py` therefore compared the width with the tape length (-34.7 %); its six `manual` rows are the v3
    viewer values from 2026-10-11 (as noted under R-136), not this model.
- **Result:** analyzer: normal SfM, 1003 of 1005 keyframes placed, 3D observations per camera median 482 (`auto.json`),
  window 7, densify 2 of 48 windows (+36 frames), DA3 priors. SfM-vs-ARCore scale check `ok` (median ratio 1.527, R-136
  1.518) but 262 frames above double the median (R-136: 19), in blocks from frame_05489 to the end of the video (cause
  not checked; the held-out frames there, 06681 - 06765, are as good as R-136's). **Held-out, the same 62 frames as
  R-136: PSNR 24.05 before / 25.24 after alignment (R-136 24.61 / 25.33), SSIM 0.8091 / 0.8320 (R-136 0.8222 /
  0.8350)**, correction median 0.18 deg (`eval_r146.csv`, `r146_eval.log`). Per 40 s of video, aligned R-146 minus
  R-136: +0.20, -0.32, +0.07, -0.31, -1.54 (3 frames), +0.22 dB. Room: the layout outline is wrong (above); measured
  from the debug wall candidates (by hand, positions printed to 1 cm, normals 2.3 deg apart) the end walls are about
  6.56 m apart (tape 6.70 m, about -2.2 %; R-136 6.575 m, -1.86 %) and the side walls 4.37 m (R-136 4.380 m). Height
  2.841 m. 0 fixtures (skipped). Mesh 400,000 triangles in `mesh_web.glb` (8.2 MB). Web bundle
  `prototype/web-ui/public/scans/newRoomAttemptSadness_auto5/` 20.1 MB.
- **Verdict:** inconclusive for OD-17, rejected as the room's model (wrong layout). On a textured room ALIKED gives the
  same quality as SIFT (-0.09 dB aligned on the same 62 frames, within the spread between blocks) and the same room
  size, with a slower SfM (52.6 vs 28.4 min, partly CPU contention) and more frames off the ARCore scale at the end of
  the video. With R-145 (featureless scan_009: 25.68 vs automatic SIFT R-135's 23.07 on the 61 frames shared with R-128; the "+1.22" first
  written here was against the hand-made R-128, not SIFT; corrected 2026-11-30) this supports ALIKED for weak-texture recordings and gives no
  reason to use it on textured ones; the decision stays with Tayyab (OD-17, licence check first, D-098). It exposed a
  layout bug that is not about ALIKED (above).

### R-147 · 2026-11-28 · layout: free-standing furniture no longer counts as a wall (R-146's missing far wall), tested on nine models (layout only, no training)

- **Who / machine:** Tayyab (agent; Tayyab: "after it ends you may continue") · RTX 3070 PC
- **Branch / commit:** `feature/auto-pipeline` at 5e1b146 + the `layout.py` change uncommitted at test time (committed
  right after if kept)
- **Dataset:** existing models, nothing retrained: newRoomAttemptSadness R-146 (`work_auto5_sfm/gs_auto5`), R-136
  (`auto1`), R-144 (`auto3`), v9_e2e (`work_v9e2e_sfm/gs_v9e2e`); roomAttemptSadness2 R-134 (`work_auto1_sfm/gs_auto1`),
  R-069 (`work_v9pgsr8_sfm/gs_v9pgsr8`); scan_009 R-145 (`work_auto4_sfm/gs_auto4`), R-135 (`work_auto1_sfm/gs_auto1`);
  scan_3028a4de8fa0 (`work_v10_sfm/gs_v10`, Umair's model, no run row here)
- **Command(s):** `dataset/r147_layout.sh`: for each model `layout.py --ply <gs>/splat.ply --work <work> --out
  <scratchpad>/r147/<name> --raised_max 1.5 --infer_gap 6 --debug` (the `run_full.sh` options), log per model in the
  same folder. Stored layouts are not touched.
- **Goal:** R-146's layout dropped the far wall as `outside` behind a 2.25 m long, 1.83 m high surface in the middle of
  the room (`cam_side` 0.02: the cameras pass on both sides of it; every real wall in R-146 and R-136 has 1.00).
  Change: before the wall steps, a candidate is dropped as free-standing when fewer than 80 % of the cameras alongside
  it (within its length) are on its inner side **and** its top is below 75 % of the room height (a partition reaching
  the ceiling stays). R-146 must give a closed room near R-136's 6.575 x 4.380 m; on every model where nothing is
  dropped the layout is identical by construction (the step only removes candidates).
- **Start → end:** 2026-11-28 17:15:11 → 17:42:28 (27.3 min; 160 - 315 s per textured model, 8 - 28 s for scan_009 /
  scan_3028), plus 17:43:09 → 17:47:37 the "before" run on R-144 (`git show HEAD:src/arcore3dgs/layout.py`, same
  options; R-144 has no stored layout)
- **Errors during the run:** v9_e2e, R-069 and scan_3028 exit 1 after `layout.json` was written: `cv2.error ...
  !ssize.empty() in function 'cv::resize'` while drawing `corners.jpg` (their keyframe images were deleted in the
  2026-11-26 disk clean-up; the same as R-137). Not related to the change; their `layout.json` and `plan.png` are
  complete.
- **Result:** (scratchpad `r147/<name>/layout.json`, `plan.png`, logs)

  | Model | Dropped as free-standing (length, top, cameras alongside on the inner side) | Before | After |
  |---|---|---|---|
  | R-146 (newRoom, ALIKED) | 2.25 m, 1.83 m, 41 % | far wall dropped as `outside`; 4.374 m "length"; corners 41 - 82 deg | **6.553 x 4.374 m, closed**, corners 88.3 / 88.8 deg at the far end (tape 6.70: -2.2 %) |
  | R-144 (newRoom, PatchMatch init) | 5.04 m, 1.84 m, 54 % (diagonal, through the room) | 4 walls, corners 49.4 / 66.1 / 72.0 / 88.8 deg (no closed rectangle) | **6.582 x 4.367 m, closed**, corners 89.9 / 89.8 / 88.8 deg (-1.76 %) |
  | R-136 (newRoom, SIFT) | none | 6.575 x 4.380 m, closed | identical |
  | v9_e2e (newRoom) | none | 6.617 x 4.406 m, closed | identical |
  | R-134 (roomAttemptSadness2) | none | 2.937 m, 5 walls, not closed | identical |
  | R-069 (roomAttemptSadness2) | none | 3.015 m, 6 walls, not closed | identical |
  | scan_3028 (Umair) | none | 3.273 m, 4 walls, not closed | identical |
  | R-145 (scan_009, ALIKED) | 1.37 m / 1.96 m / 70 %, 2.65 m / 2.35 m / 13 %, 2.68 m / 2.16 m / 53 % | 10 walls, 4 corners, not closed | 8 walls, 2 corners, not closed; the two dropped walls in `plan.png` lie across the camera path (the cameras walk through them) |
  | R-135 (scan_009, SIFT) | four (1.75 - 2.67 m long, 0.42 - 2.32 m high, 47 - 79 %) | 9 walls, 7 corners, not closed; 8.218 / 7.673 / 3.830 m | 8 walls, 5 corners, not closed; the same three distances |

  "Identical" = nothing dropped, so every later step runs on the same candidates (the step only removes candidates).
  In both changed newRoom models the near-end corner still has a short slanted wall (R-146: 2.72 m and a 0.02 m
  sliver, corners 41 / 47 / 81.5 deg; R-144: 1.48 m, 72 deg); R-136 has the same (1.50 m, 69.6 deg): an older,
  separate problem, not touched here. scan_009 has no tape and no closed outline either way (featureless, floaters).
- **Corrections (2026-11-30):** "identical" was inferred, not measured; the rule also dropped one-sided surfaces
  (R-145's 13 % one); R-145's plan was judged by eye and R-135's not viewed; the thresholds were chosen on R-146.
  Two further layout runs (a copy of `layout.py` printing `cam_side`, on R-146 and R-136, after 17:00 on
  2026-11-28, scratchpad `probe_auto5` / `probe_auto1`) had no entry. Superseded by R-180.
- **Verdict:** kept (committed on `feature/auto-pipeline`): the free-standing rule fixes the tape room's layout in two of
  its four models (R-146, R-144; with today's code both were wrong before) and changes nothing where nothing stands in
  the room. On the tape room it now gives 6.553 - 6.617 m (-1.2 to -2.2 %) in all four models. The stored R-146 /
  R-144 outputs (semantics, mesh labels, web bundle) still use the old layout; R-136 stays the room's model.

### R-061 · 2026-11-19 → 2026-11-20 · cuDSS GPU COLMAP: build `bs-colmap2`, then accuracy test CPU vs GPU (map stage only)
- **Who / machine:** agent for Umair · this PC (Ubuntu, RTX 4000 Ada). R-060 is reserved for scan #5.
- **Branch / commit:** `exp/colmap-cudss` @ `655ee82` (from `feature/step4-layout` @ `e724252`; no uncommitted changes)
- **Dataset:** test copies of (a) scan #3 `dataset/scan_003_6de634cbb8b2`, R-031 `work_r1112_sfm` (885 frames, kept CPU
  result), (b) scan #6 `work_r1119b6_sfm` from R-059 once it is kept (1,159 frames, for speed). Originals are not touched:
  each test run gets its own copy of `database.db` in a new folder with a new tag.
- **Command(s):**
  1. Build (D-078): `STEP=env scripts/build_colmap_cudss.sh` (env only; allowed once no run is in SfM), then
     `JOBS=6 scripts/build_colmap_cudss.sh` (compile; only when no run is going). Check: no "compiled without cuDSS"
     warning in `global_mapper.log`, GPU busy in `nvidia-smi` during global positioning / BA.
  2. Map stage on the copied database, same images, same options as R-031 / R-059, one run at a time:
     `--colmap ~/micromamba/envs/bs-colmap/bin/colmap` twice (CPU-1, CPU-2: the run-to-run noise), then
     `--colmap ~/micromamba/envs/bs-colmap2/bin/colmap` (GPU). Exact lines filled in when each starts.
- **Goal:** speed-up of global positioning / BA **without any loss of accuracy** (Umair, 2026-11-19). Compare: registered
  images, 3D points, observations, mean track length, mean reprojection error (`model_analyzer`), camera poses after a
  similarity alignment (rotation / translation differences), focal and distortion, metric scale after the ARCore Sim3;
  then (scan #3) the rest of the pipeline under a new tag: PSNR / SSIM / LPIPS (as `run_v8.py` reports them), layout
  (walls, closed, floor area, height), fixture count. Stage times, peak VRAM, peak RAM. **Acceptance:** every GPU-vs-CPU
  difference within the CPU-1-vs-CPU-2 spread; anything worse = no switch. Switching is Umair's decision (D-NNN).
- **Start → end:** 2026-11-19 (preparation) → 2026-11-20 02:41:47 (series end 02:29:37, extra runs 02:41:21, evals
  02:41:47; see "Final results"). History: preparation only at first (no install, no build) while R-059 was in SfM. Order chosen by Umair
  (2026-11-19): env once R-059 is out of SfM; R-060 (scan #5) next; compile and test runs only after R-060.
  **Changed by Umair later on 2026-11-19:** once R-059 has finished, first the compile and all R-061 test runs (speed
  check), then R-060. Umair (2026-11-19): run the whole R-061 series automatically once R-059 has finished, without
  asking (compile, scan #3 CPU-1 / CPU-2 / GPU map stage, scan #6 GPU + CPU repeat, scan #3 downstream on all three).
- **CPU reference times already measured** (`global_mapper.log`): scan #3 R-031: global positioning 94.29 s, iterative
  BA 131.70 s, retriangulation + refinement 126.77 s, reconstruction 356.60 s; scan #6 R-059: global positioning
  2,240.92 s, iterative BA 1,528.52 s.
- **Errors during the run:**
  1. 18:15:57 – 18:37:29 env (`STEP=env scripts/build_colmap_cudss.sh`, started while R-059 was in its init stage, SfM
     done) — the solve worked (286 packages, 467 MB; chose `ceres-solver 2.3.0dev1 gpugplh93888eb_200` from
     `conda-forge/label/ceres_solver_dev`, `libcudss 0.8.0.10 h58dd1b1_0`, and the same `cuda-version` 12.9,
     `suitesparse` 7.10.1, `eigen` 5.0.1, `libfaiss` 1.14.3 cuda129, `onnxruntime-cpp` 1.28.0 cuda129, `openimageio`
     3.1.17 builds as bs-colmap), but two downloads failed: `critical libmamba Download error (28) Timeout was reached
     [.../libcudss-0.8.0.10-h58dd1b1_0.conda] Operation too slow. Less than 30 bytes/sec transferred the last 60 seconds`
     (same for the ceres-solver package from the anaconda S3 bucket); micromamba exit 1, env left empty
     (`conda-meta/history` only), nothing else touched. → cause: slow / stalled network to anaconda.org (the
     2026-11-19 `micromamba search` timeout too); not a package problem. → fix: retry with more retries and longer
     timeouts (resolved: see next).
  2. 18:38:31 – 18:39:06 env retry (`MAMBA_REMOTE_MAX_RETRIES=8 MAMBA_REMOTE_CONNECT_TIMEOUT_SECS=60
     MAMBA_DOWNLOAD_THREADS=2 STEP=env scripts/build_colmap_cudss.sh`) — one transient `Download error (56) Failure when
     receiving data from the peer` (libcudss), recovered by the retries; "Transaction finished", exit 0. Env
     `bs-colmap2` 6.1 GB. Checked: `ceres/internal/config.h` has `CERES_NO_CUDA` and `CERES_NO_CUDSS` commented out
     (both enabled), version 2.3.0; `libceres.so` links `libcudss.so.0` (0.8.0), `libcusparse.so.12`,
     `libcholmod.so.5`. `bs-colmap` unchanged (`conda-meta/history` last written 2026-11-06, ceres 2.2.0).
     (resolved: yes). Compile not started: waits for R-059 to finish (order changed by Umair, see Start → end).
  3. 19:37:41 – 20:32 nothing — R-059 had finished ("all done" 19:37:41), but the agent's waiter (`pgrep -f
     "[s]cripts/run_full.sh dataset/scan_006"`) kept matching the finished `screen` session's `bash -c scripts/run_full.sh
     ...; read` line, so the series did not start until Umair noticed (~55 min lost). The script guards had the same
     flaw. → fix: guards match only live processes (`^bash scripts/run_full\.sh`, `.../colmap global_mapper`, `run_v8.py`)
     (resolved: yes).
  4. 20:33:14 compile, configure (`JOBS=6 scripts/build_colmap_cudss.sh`) — `CMake Error ... OpenImageIOConfig.cmake:40
     (find_dependency): Could not find a package configuration file provided by "fmt"`; "Configuring incomplete". →
     cause: conda's `openimageio` 3.1.17 CMake config needs fmt (header-only) but the package does not depend on it. →
     fix: `micromamba install -n bs-colmap2 --freeze-installed fmt` (fmt 12.2.1, nothing else changed) and `fmt` added
     to `envs/linux/colmap2.yml` (resolved: see next).
  5. 20:34:19 compile, configure again — `Could NOT find OpenGL (missing: OPENGL_opengl_LIBRARY OPENGL_glx_LIBRARY
     OPENGL_INCLUDE_DIR)` from `cmake/FindDependencies.cmake:86`. → cause: COLMAP 4.2.0 calls `find_package(OpenGL
     REQUIRED)` and `find_package(Glew REQUIRED)` even with `-DOPENGL_ENABLED=OFF`; the env had only the runtime libs. →
     fix: `--freeze-installed glew=2.3.0 libgl-devel libglx-devel libopengl-devel libegl-devel=1.7.0 libglu=9.0.3`
     (bs-colmap's versions; 6 packages added, nothing changed), env file updated (resolved: see next).
  6. 20:35:17 compile, configure again — `CeresConfig.cmake:129 (find_dependency): Could not find a package
     configuration file provided by "cudss" (requested version 0.8.0)`. → cause: the `libcudss` package is runtime
     only; headers and `cudssConfig.cmake` are in `libcudss-dev`. → fix: `--freeze-installed libcudss-dev=0.8.0.10`
     (1 package), env file updated (resolved: see next).
  7. 20:37:08 – 20:39:56 compile (configure passed: Ceres 2.3 from `bs-colmap2`, cuDSS, CUDA 12.9.86 arch 89) —
     `FAILED: src/colmap/feature/CMakeFiles/colmap_feature.dir/aliked.cc.o ... onnx_utils.h:38:10: fatal error:
     onnxruntime_cxx_api.h: No such file or directory`. → cause: conda's `onnxruntime-cpp` 1.28.0 has the header in
     `include/onnxruntime/core/session/`, its CMake target exports only `include/onnxruntime`. → fix: build script adds
     `-DCMAKE_CXX_FLAGS=-I$PREFIX/include/onnxruntime/core/session` (include path only) (resolved: see next).
  8. 20:41:58 – 20:44:38 compile — `FAILED: src/colmap/util/CMakeFiles/colmap_util_cuda.dir/cuda.cc.o ...
     cuda_to_hip.h:138:10: fatal error: cuda_runtime.h: No such file or directory`. → cause: the agent's fix for 7:
     `-DCMAKE_CXX_FLAGS` replaces the `CXXFLAGS` the conda activation sets (they carry the CUDA include path). → fix:
     `-DCMAKE_CXX_STANDARD_INCLUDE_DIRECTORIES=$PREFIX/include/onnxruntime/core/session` instead, fresh build folder
     (the old one kept as `tools/colmap2-build/build-4.2.0.failed-r061-8`) (resolved: see next).
  9. 20:45:25 – 20:48:27 compile **succeeded** (`real 2m58.870s`, 6 jobs, 238 targets). `bs-colmap2/bin/colmap`
     (44.6 MB): "COLMAP 4.2.0 (Commit Unknown on Unknown with CUDA)", links `libceres.so.4` (Ceres 2.3.0, `CERES_NO_CUDA` /
     `CERES_NO_CUDSS` not defined) and `libcudss.so.0`; `global_mapper` options `gp_use_gpu` / `ba_ceres_use_gpu` default
     1. Not yet run (resolved: yes). Build log `tools/colmap2-build/build-20261119-204525.log`.
  10. 21:07 `compare_sfm.py` (agent's script) — wrong output: the Sim3 pose difference between the two CPU runs came out
     as 172.8 cm / 11.46° median although their exported metric poses differ by 0.062 cm / 0.023°. → cause: plain
     least-squares Umeyama on all 885 camera centres; ~9 far-off cameras (the jump frames export drops, up to ~40 m) pull
     the fit. → fix: refit on inliers (residual < 3× median), outliers counted; all pairs compared (not only against the
     first run); metric size ratio added; `sim3_scale` no longer compared (each SfM run has its own arbitrary scale)
     (resolved: yes; the series' own `compare_scan3.json` was written with the old version and is superseded).
  11. 22:56:43 `full_r061c1` logged **FAILED (exit 1)** although `run_full.sh` reached "=== all done" and every stage
     (export → plan) finished (69.5 min). → cause: `run_full.sh`'s GPU monitor subshell died at 22:05:42, the first
     sample of training (`gpu.csv` stops there): under `set -euo pipefail` the `tr=$(tail train.log | … | grep … | tail)`
     assignment fails when the fresh train.log has no step line yet, and the subshell exits; at the end the EXIT trap
     `kill $MON` fails on the dead PID and that becomes the script's exit status (reproduced with a 3-line bash test).
     Consequence: the series skips `eval_offpath` for each downstream run; the outputs themselves are complete. →
     workaround: `scripts/r061_evals.sh` (screen `r061e`) runs the three evals after `r061_extra.sh` ends, only for runs
     whose `run_full.log` has "all done". Fix of `run_full.sh` (`|| true` on the grep pipeline and on the trap's
     `kill`) not made: the script is running, and changes to it wait for Umair (open, see the R-061 verdict).
- **Runs so far** (`scripts/r061_series.sh` in screen `r061` from 20:49:01; `scripts/r061_extra.sh` in screen `r061x`
  queued after it: CPU-3 `r061c3`, GPU-2 `r061g2` on scan #3). Times from each `global_mapper.log`, RAM = peak RSS of
  the map stage (`/usr/bin/time -v`), GPU memory = whole GPU, sampled every 2 s:

  | scan #3 map stage | CPU-1 `r061c1` | CPU-2 `r061c2` | GPU `r061g` | (R-031, older code) |
  |---|---|---|---|---|
  | cuDSS fallback warning | yes | yes | **no** | yes |
  | global positioning (s) | 93.25 | 95.76 | **35.21** | 94.29 |
  | iterative BA (s) | 119.62 | 105.67 | 123.47 | 131.70 |
  | retriangulation + refinement (s) | 142.08 | 139.40 | 133.57 | 126.77 |
  | reconstruction (s) | 358.90 | 344.61 | **296.13** | 356.60 |
  | map stage wall time | 6:10.55 | (in log) | 5:07.66 | — |
  | peak RSS (GB) | 4.22 | (in log) | 3.92 | — |
  | peak GPU memory (MiB) / samples busy | 206 / 0 of 195 | (in log) | 2,400 / 28 of 163 | — |
  | registered / exported | 885 / 875 | 885 / 875 | 885 / 875 | 885 / 875 |
  | 3D points | 115,365 | 120,802 | 120,035 | 115,171 |
  | observations | 1,327,393 | 1,342,080 | 1,339,584 | 1,327,350 |
  | mean track length | 11.506 | 11.110 | 11.160 | 11.525 |
  | mean reprojection error (px) | 0.9260 | 0.9402 | 0.9422 | 0.9233 |
  | focal fx / fy | 1431.155 / 1442.617 | 1431.259 / 1443.002 | 1431.249 / 1443.071 | 1431.253 / 1442.778 |
  | k1 / k2 | 0.06938 / −0.10835 | 0.06967 / −0.10846 | 0.06962 / −0.10838 | 0.06957 / −0.10852 |
  | ARCore Sim3: inliers / median | 276 / 5.65 cm | 275 / 5.68 cm | 275 / 5.67 cm | 268 / 4.01 cm |

  Pose differences (`compare_sfm.py` after fix 10; metric = exported `frames.json`, 875 frames; median / p95 / max):
  CPU-1 vs CPU-2 0.062 / 1.230 / 3.506 cm, 0.023 / 0.152 / 0.400°, size ratio 0.99969; CPU-1 vs GPU 0.084 / 1.289 /
  3.567 cm, 0.026 / 0.163 / 0.410°, 0.99956; CPU-2 vs GPU 0.034 / 0.286 / 0.358 cm, 0.006 / 0.016 / 0.037°, 0.99987.
  So far the GPU result lies between the two CPU runs (closer to CPU-2 than CPU-2 is to CPU-1); reprojection error
  (+0.002 px above CPU-2) and size ratio (0.044 % vs 0.031 %) are at the edge of a two-run spread, hence CPU-3 / GPU-2.
  R-031's metric poses differ by 12° from all three: it was exported before D-071's levelling, so not comparable there.

  | scan #6 map stage (same database) | CPU R-059 (`r1119b6`, full pipeline, quiet PC) | GPU `r061g6` |
  |---|---|---|
  | global positioning (s) | 2,240.92 | **358.11** (6.3× faster) |
  | iterative BA (s) | 1,528.52 | **1,073.24** (1.4×) |
  | retriangulation + refinement (s) | 733.86 | 768.04 |
  | reconstruction (s) | **4,535.88 (75.6 min)** | **2,231.93 (37.2 min)**, 2.03× faster |
  | map stage wall time / peak RSS | (SfM stage 86.1 min incl. matching) / not measured (~24 GB in `ps`) | 39:08.57 / 23.76 GB |
  | peak GPU memory / samples busy | ~206 MiB, idle | **12,884 MiB** / 42 of 1,196 |
  | registered / exported | 1,159 / 1,159 | 1,159 / 1,159 |
  | 3D points / observations | 585,608 / 10,919,019 | 585,537 / 10,919,254 |
  | track length / reprojection error (px) | 18.6456 / 0.6712 | 18.6483 / 0.6714 |
  | fx / fy, k1 / k2 | 1428.711 / 1445.820, 0.07126 / −0.11022 | 1428.711 / 1445.819, 0.07126 / −0.11022 |
  | ARCore Sim3 inliers / median | 174 / 4.85 cm | 174 / 4.85 cm |

  Poses GPU vs R-059 (1,159 frames, metric and Sim3 alike): 0.001 / 0.002 / 0.048 cm, 0.000 / 0.000 / 0.010°, size
  ratio 1.00000. Scan #6's own CPU-vs-CPU noise: `r061c6b` at the end of the series. Note: 12.9 GB of VRAM would not
  fit the RTX 3070's 8 GB (Tayyab's PC) for a recording of this size; not tested there.

  Scan #3 downstream (`run_full.sh --from export`, same recipe and split, 2026-11-19 21:47 → 2026-11-20 01:15; all three
  reached "all done"; `r061c1` and `r061g` logged exit 1 = error 11, `r061c2` exit 0):

  | | CPU-1 `r061c1` | CPU-2 `r061c2` | GPU `r061g` |
  |---|---|---|---|
  | run_v8 export→ply (min): prior / init / train / total | 3.55 / 14.53 / 32.39 / 50.8 | 3.53 / 14.54 / 32.28 / 50.6 | 3.56 / 14.59 / 32.29 / 50.7 |
  | layout height (m) / room closed | 2.5368 / no | 2.5368 / no | 2.5410 / **yes** |
  | plan: walls / corners / openings / fixtures | 4 / 3 / 3 / 15 | 4 / 3 / 3 / 18 | 4 / 4 / 4 / 17 |
  | semantic ceiling height (m) / classes | 2.593 / 27 | 2.591 / 27 | 2.591 / 27 |
  | off-path PSNR / SSIM / sharpness / flatness (cm) | (r061_evals.sh) | 27.321 / 0.8859 / 0.6045 / 1.469 | (r061_evals.sh) |
  | LPIPS | not measured (not in the project) | not measured | not measured |

  Fixture counts vary 15–18 between the two CPU runs already. The GPU copy's layout closed the room (4th corner) where
  both CPU copies did not: a yes/no threshold result, to be judged against the extra runs (none of them goes
  downstream yet). Detail (`layout.json`): room dimensions 7.259 / 7.260 / 7.274 m and 9.100 / 9.102 / 9.110 m
  (CPU-1 / CPU-2 / GPU: GPU +1.4 / +0.8 cm, CPU-vs-CPU 0.1 / 0.2 cm); wall lengths 9.07 / 7.25 / 7.76 / 3.62 m (CPU-1),
  9.02 / 7.22 / 7.75 / 3.71 m (CPU-2), 9.11 / 7.25 / 9.10 / 7.29 m (GPU): in the GPU copy walls 2 and 3 run on to meet,
  which gives the 4th corner and floor area 66.23 m². Whether this comes from the SfM solver or from training noise is
  not separable with one downstream run per copy (not measured).

- **Final results (series end 2026-11-20 02:29:37, extra end 02:41:21, evals end 02:41:47; no further errors).**
  Off-path scores (`eval_offpath.py`, 87 off-path frames, `r061_evals.sh`): CPU-1 PSNR 27.365 / SSIM 0.8857 / sharpness
  0.599 / flatness 1.480 cm (550,379 splats); CPU-2 27.321 / 0.8859 / 0.605 / 1.469 cm (548,733); GPU **27.393 / 0.8862 /
  0.601 / 1.458 cm** (550,520). LPIPS not measured.

  Scan #3, all five map runs (`dataset/r061/compare_scan3_all.json`; times from `global_mapper.log`, wall / RSS from
  `time_map.txt`):

  | | CPU-1 `c1` | CPU-2 `c2` | CPU-3 `c3` | GPU `g` | GPU-2 `g2` |
  |---|---|---|---|---|---|
  | global positioning (s) | 93.3 | 95.8 | 89.7 | **35.2** | **35.6** |
  | iterative BA (s) | 119.6 | 105.7 | 127.3 | 123.5 | 96.8 |
  | retriangulation + refinement (s) | 142.1 | 139.4 | 130.5 | 133.6 | 115.1 |
  | reconstruction (s) | 358.9 | 344.6 | 353.6 | **296.1** | **253.2** |
  | map stage wall / peak RSS | 6:10.55 / 4.22 GB | (in log) | 6:04.97 / 4.21 GB | 5:07.66 / 3.92 GB | 4:24.66 / 3.91 GB |
  | 3D points | 115,365 | 120,802 | 115,255 | 120,035 | 115,054 |
  | observations | 1,327,393 | 1,342,080 | 1,327,768 | 1,339,584 | 1,325,921 |
  | mean track length | 11.5060 | 11.1097 | 11.5203 | 11.1599 | 11.5243 |
  | mean reprojection error (px) | 0.9260 | 0.9402 | 0.9240 | 0.9422 | 0.9239 |
  | fx / fy | 1431.155 / 1442.617 | 1431.259 / 1443.002 | 1431.217 / 1442.775 | 1431.249 / 1443.071 | 1431.152 / 1443.008 |
  | k1 / k2 | 0.06938 / −0.10835 | 0.06967 / −0.10846 | 0.06957 / −0.10858 | 0.06962 / −0.10838 | 0.06956 / −0.10833 |
  | ARCore Sim3 inliers / median (cm) | 276 / 5.650 | 275 / 5.677 | 276 / 5.652 | 275 / 5.674 | 275 / 5.671 |

  Metric pose differences (875 frames, median / p95 / max cm; max deg; size ratio):
  CPU vs CPU: c1–c2 0.062 / 1.230 / 3.506, 0.400°, 0.99969; c1–c3 0.038 / 0.160 / 0.381, 0.044°, 0.99992; c2–c3 0.052 /
  1.119 / 3.126, 0.357°, 1.00022. GPU vs GPU: g–g2 0.033 / 0.194 / 0.440, 0.057°, 1.00009. CPU vs GPU: c1–g 0.084 / 1.289 /
  3.567, 0.410°, 0.99956; c1–g2 0.066 / 1.173 / 3.143, 0.363°, 0.99966; c2–g 0.034 / 0.286 / 0.358, 0.037°, 0.99987; c2–g2
  0.044 / 0.167 / 0.380, 0.054°, 0.99996; c3–g 0.061 / 1.177 / 3.224, 0.373°, 0.99964; c3–g2 0.063 / 1.062 / 2.844,
  0.321°, 0.99974.

  Reading: the runs fall into two clusters, {c1, c3, g2} (≈115 k points, track 11.51–11.52, reprojection 0.924–0.926 px)
  and {c2, g} (≈120 k, 11.11–11.16, 0.940–0.942 px); CPU and GPU land in both, so the spread is the solver's own run-to-
  run noise, not a CPU/GPU difference. Pairs within a cluster differ by ≤ 0.44 cm, across clusters by ≈ 3–3.6 cm max
  (CPU–CPU and CPU–GPU alike). **Strictly**, three values lie just outside the three CPU runs' range: reprojection error
  GPU 0.9422 vs CPU max 0.9402 (+0.002 px) and GPU-2 0.9239 vs CPU min 0.9240 (−0.0001, better); points GPU-2 115,054 vs
  CPU min 115,255 (−0.17 %); worst pose pair c1–g 3.567 cm vs c1–c2 3.506 cm (+0.06 cm); size ratio c1–g 0.044 % vs CPU
  max 0.031 %. Each sits at the edge of its cluster, with three CPU samples.

  Scan #6 (`dataset/r061/compare_scan6.json`, same database; CPU repeat `r061c6b`: map 1:13:11 wall, peak RSS 28.03 GB):

  | | CPU R-059 | CPU `c6b` | GPU `g6` |
  |---|---|---|---|
  | global positioning (s) | 2,240.9 | 2,322.4 | **358.1** |
  | iterative BA (s) | 1,528.5 | 1,010.9 | 1,073.2 |
  | retriangulation + refinement (s) | 733.9 | 905.9 | 768.0 |
  | reconstruction (s) | 4,535.9 | 4,273.5 | **2,231.9** |
  | 3D points / observations | 585,608 / 10,919,019 | 585,523 / 10,918,936 | 585,537 / 10,919,254 |
  | track length / reprojection (px) | 18.6456 / 0.6712 | 18.6482 / 0.6714 | 18.6483 / 0.6714 |
  | ARCore Sim3 inliers / median (cm) | 174 / 4.846 | 174 / 4.846 | 174 / 4.846 |

  Poses: R-059–c6b max 0.126 cm / 0.025°, R-059–g6 0.048 cm / 0.010°, c6b–g6 0.079 cm / 0.015°; size ratio 1.00000 for
  all; focal / distortion equal to 5 decimals. GPU within CPU noise on every value.

  Speed: global positioning 2.5–2.7× (scan #3) and 6.3–6.5× (scan #6) faster; whole reconstruction 1.2–1.4× (scan #3,
  −50 to −105 s) and 1.9–2.0× (scan #6, −34 to −38 min). Downstream training time equal (32.3–32.4 min). Cost: 2.4 GB
  (scan #3) / 12.9 GB (scan #6) of VRAM; peak RAM lower on GPU (3.9 vs 4.2 GB; 23.8 vs 28.0 GB).
- **Verdict:** inconclusive under the strict rule, pending Umair's decision (see the summary brought to him on
  2026-11-20): on scan #6 the GPU result is inside the CPU noise on every value; on scan #3 both GPU runs fall inside
  the CPU runs' two clusters, with four values marginally outside the three-run CPU range (listed above); off-path
  PSNR / SSIM / flatness of the GPU copy are slightly better than both CPU copies; layout closed the room only in the
  GPU copy. `bs-colmap` remains the pipeline binary. Not verified: other scans, the RTX 3070 (8 GB: scan #6 needs
  12.9 GB), RunPod, LPIPS. Outputs: `dataset/scan_003_6de634cbb8b2/work_r061{c1,c2,c3,g,g2}_sfm`,
  `dataset/scan_006_1e457a214ce1/work_r061{g6,c6b}_sfm`, `dataset/r061/`.

### R-101 · 2026-11-23 · (numbered R-071 until 2026-11-23, D-091) scan #6 full pipeline with the GPU (cuDSS) COLMAP, same recipe as R-059 (tag `r071g6`)
- **Who / machine:** agent for Umair · this PC (Ubuntu, RTX 4000 Ada, 20 GB). Umair asked (2026-11-23): before
  switching, run scan #6 again on the GPU build and compare time and quality with the CPU run; then he switches (D-082).
- **Branch / commit:** `exp/colmap-cudss` @ `9f067d3` (uncommitted changes: no); re-run on 45d4042
- **Dataset:** scan #6 `dataset/scan_006_1e457a214ce1` (1,159 frames registered in R-059); fresh work folder
  `work_r071g6` / `work_r071g6_sfm` (select, feature extraction and matching run again, as in R-059). Existing folders
  untouched.
- **Command(s):** in screen `run-r071g6`:
  `BUILDSCAN_COLMAP=$HOME/micromamba/envs/bs-colmap2/bin/colmap scripts/run_full.sh dataset/scan_006_1e457a214ce1
  r071g6 -- --sfm_args "--retrieval 20" --init fmvs --planar 0.2 --blur 0.0222 --pgsr` (R-059's exact run_v8 args).
  `BUILDSCAN_COLMAP` is the existing override in `toolpaths.colmap()`: no code or default changed; it applies to every
  COLMAP call of the run (sfm_colmap.py and fast_mvs.py's PatchMatch), as a switch would.
- **Goal:** whole-pipeline time vs R-059 (162.5 min run_v8: SfM 86.07, prior 5.23, init 19.41, train 50.53; after that
  layout 1.4, sem2d 17.6, meshlabels 1.5 min) and quality vs R-059: SfM model (`compare_sfm.py`), layout (height,
  walls, corners, closed, area), fixtures, and a render score. R-059 trained on all frames (no `--split`), so there is
  no held-out set: both splats are scored with `eval_offpath.py` on a list of *training* frames (every 10th exported
  frame, written into `work_r071g6_sfm/offpath_test.txt` after training), rendered from R-101's cameras (R-061 showed
  the metric poses of the two solvers agree to < 0.05 cm on this database). That is a same-views A/B, not an off-path
  score. Training noise alone moved off-path PSNR by 0.04 dB on scan #3 (R-061, CPU-1 vs CPU-2).
- **Also (Umair's question: offload as much as possible to the GPU, rest to the CPU):** R-061 r061g6 `gpu.csv` vs
  `global_mapper.log` phase times: global positioning peak **12,884 MiB** (179 samples), iterative BA peak 598 MiB,
  retriangulation + refinement 642 MiB. GPU BA time 1,073 s vs CPU 1,529 / 1,011 s (R-059 / r061c6b): no measurable
  gain from BA on the GPU on this scan; the gain is global positioning (2,241 / 2,322 s CPU vs 358 s GPU). COLMAP 4.2.0
  `global_mapper` has one switch per step (`--GlobalMapper.gp_use_gpu`, `--GlobalMapper.ba_ceres_use_gpu`, plus GPU
  index options); no option was found that splits one solve between GPU and CPU memory.
- **Start → end:** 2026-11-23 10:18:34 → 12:46:47 = **148.2 min** (R-059: 183.8 min; "=== all done" in `gs_r071g6/run_full.log`). Stage times (`timing.json`, `stages.tsv`), R-101 vs R-059: run_v8 **126.9** vs 162.5 min = select 0.53 / 0.53, **SfM 50.37 / 86.07**, export 0.01 / 0.01, prior 5.21 / 5.23, init 19.42 / 19.41, train 50.65 / 50.53, ply 0.72 / 0.73; layout 1.6 / 1.4, sem2d 17.6 / 17.6, sem3d 0.2 / 0.2, verify 0.2 / 0.2, sem3d2 0.2 / 0.2, mesh 0.2 / 0.3, meshlabels 1.2 / 1.5, web 0.1 / 0.1, plan 0.0 / 0.0 min. The whole saving (−35.6 min) is SfM; every other stage is within ±0.3 min. History during the run: Checked: the COLMAP processes are
  `envs/bs-colmap2/bin/colmap` (feature_extractor at 10:19). Differences from R-059: Umair's splat viewer (`viewer`
  screen, `view.py` on `r061c1`, ~1.0 GB RSS) was open from 10:10; nothing else running; 25 GB RAM available at start.
  Progress: select + feature extraction + matching 10:18:34 → ~10:28 (`global_mapper` started 10:28); global_mapper
  phases: rotation averaging 1.04 s, track establishment 31.01 s, **global positioning 298.15 s** (R-059 CPU: 2,240.92 s;
  R-061 GPU map-only: 358.11 s). Iterative BA 10:34:08 → 10:54:40, **1,231.62 s** (R-059 CPU 1,528.52 s; R-061 GPU map-only
  1,073 s); retriangulation + refinement 10:54:40 → 11:08:32, **832.13 s** (R-059 CPU: 733.86 s); reconstruction **2,396.19 s**
  (R-059: 4,535.88 s); run_v8 `sfm` stage **50.4 min** (R-059: 86.07 min). At 10:47 (BA round 3) colmap used the
  main thread at 97 % + 27 threads at ~55 %, RSS 13.8 GB (`top -H`). During SfM the agent changed only `scripts/buildscan`, `server/scan_numbers.py`, a test
  and docs (no runs, no tests executed; tests wait until SfM is over).
- **Errors during the run:**
  1. 11:34:10 run_full.sh GPU monitor — `gpu.csv` stops at 11:34:10 (start of training, 151 samples), the R-061 error 11
     pattern (monitor subshell dies on the first `train.log` read). Exit status of the script not printed in the
     screen (only "[finished: press Enter]"); outputs complete through `plan`. → fix on `fix/run-full-exit-code`
     (`da145a1`), waiting for Umair's test (resolved: no, known).
- **Result:** `work_r071g6_sfm/gs_r071g6/` (`splat.ply`, 2,041,167 splats), web bundle
  `prototype/web-ui/public/scans/scan_006_1e457a214ce1_r071g6/` (not published to R2). Peak VRAM (whole GPU, `gpu.csv`,
  30 s samples) **15,240 MiB at 10:30:36** (global positioning; R-061 `r061g6` map-only 12,884 MiB at 2 s samples;
  baseline 717 – 735 MiB, the viewer was open). **SfM** (`compare_sfm.py`, `dataset/r105/compare_r059_r071.json`;
  R-101 re-extracted and re-matched features, so it is its own database, not a copy of R-059's): 1,159 / 1,159
  registered, 585,544 points (R-059 585,608; c6b 585,523; g6 585,537), 10,919,163 observations, track 18.6479,
  reprojection 0.6715 px (CPU 0.6712 / 0.6714), fx / fy 1428.716 / 1445.826 (R-059 1428.711 / 1445.820), k1 / k2
  0.071261 / −0.110212 (0.071264 / −0.110221). Metric poses R-059 vs R-101: median 0.0014 cm, p95 0.0047 cm, max
  0.071 cm, 0.011° max, size ratio 1.000005 (CPU-vs-CPU R-059 vs c6b: 0.0007 / 0.0018 / 0.126 cm, 0.025°, 0.999999).
  **Layout** (`layout/layout.json`): height 3.047 m (R-059 3.050), room closed, no warnings, 7 walls 4.007 / 5.258 /
  4.393 / 1.712 / 2.321 / 0.741 / 0.984 m (R-059 4.006 / 5.261 / 4.394 / 1.708 / 2.320 / 0.741 / 0.984), 6 corners
  89.6 / 89.8 / 89.9 / 83.3 / 86.8 / 89.3° (R-059 89.6 / 89.8 / 90.0 / 83.0 / 87.0 / 89.3). **Semantics v10**: floor
  area 19.78 m² (19.79), ceiling height 3.076 m (3.076), floor / ceiling tilt 0.21 / 0.25° (0.21 / 0.24), **11
  fixtures, same classes and counts** (door, window, 5 light switches, power socket, ceiling light, ceiling fan,
  doorway), sizes within a few cm (e.g. door 1.22 × 2.62 vs 1.21 × 2.66 m, fan 1.47 vs 1.54 m, doorway 0.90 × 1.70 m
  at 0.95 vs 0.90 × 1.60 at 0.90); **57 rejected** (R-059: 84; windows 38 vs 62, sockets 9 vs 11, fans 1 vs 4).
  **Render** (`eval_offpath.py`, `work_r071g6_sfm/eval_trainviews`, 116 frames = every 10th of R-101's `frames.json`,
  training views rendered from R-101's cameras): R-059 PSNR 23.55 / SSIM 0.8419 / sharpness 0.74 / flatness 0.64 cm;
  R-101 23.55 / 0.8418 / 0.74 / 0.65 cm. Not measured: LPIPS, tape, a person's fixture check, a held-out split.
- **Verdict:** kept as the GPU-COLMAP check of scan #6: SfM 1.71× faster (50.4 vs 86.1 min), whole run −35.6 min, and
  every measured quality value equal to R-059 within its noise (render scores equal to 2 decimals; same fixtures).
  The rejected-candidate count differs (57 vs 84); the accepted list does not. Switch → D-082 (Umair).

### R-102 · 2026-11-23 · (numbered R-072 until 2026-11-23, D-091) CPU / GPU split step A: where the map-stage time goes, BA options (scan #3 copies) + R-101 score
- **Who / machine:** agent for Umair · this PC (Ubuntu, RTX 4000 Ada, 20 GB). Umair (2026-11-23): make bundle adjustment
  faster too; when global positioning does not fit in VRAM, use as much GPU as possible plus the CPU cores; split into
  steps and test next.
- **Branch / commit:** `exp/colmap-cudss` @ `2c5907f` + `scripts/r072_series.sh` (committed with this entry)
- **Dataset:** copies of scan #3 R-031 `work_r1112` / `work_r1112_sfm` database (885 frames), new tags `r072a` – `r072f`
  (as R-061; source folders untouched). Step 0 reads R-101 / R-059 outputs only.
- **Command:** `screen -dmS r072 bash -c 'scripts/r072_series.sh; ...'`; waits until no pipeline process is running
  (R-101), then: 0. `offpath_test.txt` = every 10th frame of R-101's `frames.json`, `eval_offpath.py` on the R-059 and
  R-101 splats (training views, as R-101's entry says), `compare_sfm.py` r059 vs r071; A. map stage (`sfm_map_test.sh`,
  `--retrieval 20`, binary `bs-colmap2`): a GPU default with `GLOG_v=2`; b GPU + `CUDSS_THREADING_LIB` (cuDSS's
  `libcudss_mtlayer_gomp`); c `--GlobalMapper.ba_ceres_use_gpu 0` (GP GPU, BA CPU); d GP + BA on the CPU, `GLOG_v=2`;
  e `--GlobalMapper.ba_skip_fixed_rotation_stage 1`; f `--GlobalMapper.ba_num_iterations 2`; then `compare_sfm.py`
  against R-061's c1 / c2 / c3 (CPU) and g / g2 (GPU). Extra options reach COLMAP through the new
  `sfm_colmap.py --mapper_args` (`2c5907f`, empty by default).
- **Goal:** per phase time, peak VRAM / RSS, accuracy against the R-061 CPU-vs-CPU spread. Questions: does the GPU help
  BA at all on scan #3 (c vs a); do cuDSS host threads speed it up (b vs a); does the Ceres full report confirm that
  CPU global positioning spends its time in a serial sparse factorization (d, STATUS §7.2 step 1); do e / f cut BA time
  without leaving the CPU noise band. `GLOG_v=2` prints every Ceres iteration, so a / d times are not clean timings
  (R-061 g / g2 are the clean GPU references).
- **Not in this run (later, separate R-NNN, need the PC to themselves, scan #6 map uses 24–28 GB RAM):** scan #6 BA
  options; what cuDSS does when VRAM runs out (VRAM pre-filled to leave ~8 GB, like the 3070); smaller GP problem
  (`--GlobalMapper.keep_max_num_tracks` / `track_required_tracks_per_view`); Ceres patched for cuDSS hybrid memory.
- **Start → end:** screen `r072` started 2026-11-23 11:03:54, waiting for R-101 to end (process check) → **stopped 11:07 before it ran anything** (only the wait loop had run): Umair (2026-11-23) does not want scan #3 used (not a very good recording); scans #5, #6 or #7 instead. Scan #5 has no SfM yet (R-060 never ran); scan #6 has 3 map runs (R-059 CPU, r061c6b CPU, r061g6 GPU) + R-101; scan #7 has one (`work_r1118_sfm`, CPU). New plan waits for Umair's choice.
- **Errors during the run:** none (nothing ran: only the wait loop).
- **Why scan #3:** the series was written for scan #3 copies because its map stage is small (885 frames, a few
  minutes per configuration) and R-061 already has three CPU and two GPU map runs of it, the noise band each
  configuration is judged against. Umair then ruled scan #3 out (poor recording), so the series was stopped.
- **Result:** none.
- **Verdict:** not run. The CPU / GPU split tests are re-planned on scan #6 (`66fb096`, plan T0 – T10) and get new run
  IDs when they start; R-102 stays as the record of this stopped attempt.

### R-105 · 2026-11-23 · Step 3.19 T1: global positioning on the GPU, bundle adjustment on the CPU (scan #6 map stage, tag `r105t1`)
- **Who / machine:** agent for Umair (Umair, 2026-11-23: run the next tests automatically once R-101 has finished) · this PC (Ubuntu, RTX 4000 Ada, 20 GB)
- **Branch / commit:** `exp/colmap-cudss` @ `43a3b4e` + `scripts/r105_series.sh` (committed with this entry)
- **Dataset:** scan #6 `dataset/scan_006_1e457a214ce1`, copy of R-059's database (`work_r1119b6`, 1,159 frames); new folders only, sources untouched
- **References (same database):** R-059 (CPU), `r061c6b` (CPU repeat), `r061g6` (GPU default), R-061. Accuracy rule: every `compare_sfm.py` value inside the R-059-vs-`r061c6b` spread.
- **Command(s):** in screen `r105` (`scripts/r105_series.sh`, one after another, each waits for no other pipeline job and ≥ 25 GB free RAM):
  `scripts/sfm_map_test.sh dataset/scan_006_1e457a214ce1 r1119b6 r105t1 ~/micromamba/envs/bs-colmap2/bin/colmap --retrieval 20 --mapper_args="--GlobalMapper.ba_ceres_use_gpu 0"`
- **Goal:** add `--mapper_args="--GlobalMapper.ba_ceres_use_gpu 0"`. Is BA on the GPU worth it (GPU BA 1,073 / 1,232 s vs CPU 1,011 – 1,529 s so far); GP-GPU + BA-CPU is the setting an 8 GB GPU can run.
- **Start → end:** 2026-11-23 12:48:13 → 13:16:06 = **27.9 min** (map stage wall 27:03.09, undistort 0:29.91, export 0:14.27). Free RAM 25 GB at start (viewer screen open), GPU 717 MiB.
- **Errors during the run:** none
- **Result:** `work_r105t1_sfm/`. `global_mapper.log`: rotation averaging 0.73 s, track establishment 29.54 s, **global
  positioning 206.62 s** (GPU; `r061g6` 358.11 s, R-101 298.15 s), **iterative BA 620.59 s on the CPU** (`r061g6` GPU
  1,073.24 s; R-059 / c6b CPU with the old binary 1,528.52 / 1,010.90 s), retriangulation + refinement 648.12 s (g6
  768.04), **reconstruction 1,507.80 s = 25.1 min** (g6 2,231.93 s, R-059 4,535.88 s). Peak RSS **26.71 GB** (g6 23.76,
  c6b 28.03), peak GPU 13,558 MiB (whole GPU, GP), GPU busy in 16 of 834 samples. `model_analyzer`: 1,159 / 1,159
  registered, 585,615 points, 10,919,299 observations, track 18.6459, reprojection 0.6712 px. Pose / lens comparison
  vs R-059 / c6b / g6: `dataset/r105/compare_scan6_t1t4.json` at the end of the series (filled in then). Why GP is
  faster here than in g6 / R-101 (207 vs 358 / 298 s) on the same binary and database: not known (run-to-run
  variation not measured for GP on the GPU).
- **Accuracy (all four, `dataset/r105/compare_scan6_t1t4.json`, 1,159 frames each, metric poses; band = R-059 vs
  `r061c6b`, the one CPU-vs-CPU pair):**

  | vs R-059 | centre median / p95 / max (cm) | max rotation (°) | size ratio | points | reprojection (px) | fx / fy |
  |---|---|---|---|---|---|---|
  | band: c6b | 0.0007 / 0.0018 / 0.126 | 0.0247 | 0.999999 | 585,523 – 585,608 | 0.67121 – 0.67143 | 1428.7107 – .7115 / 1445.8188 – .8200 |
  | GPU default g6 | 0.0006 / 0.0016 / 0.048 | 0.0097 | 1.000001 | 585,537 | 0.67144 | 1428.7113 / 1445.8190 |
  | T1 `r105t1` (BA CPU) | 0.0007 / 0.0018 / 0.066 | 0.0167 | 1.000000 | 585,615 | 0.67122 | 1428.7149 / 1445.8216 |
  | T2 `r105t2` (no fixed-rot.) | 0.0007 / **0.0026** / 0.048 | 0.0073 | 0.999998 | **585,686** | 0.67144 | 1428.7150 / 1445.8206 |
  | T3 `r105t3` (2 rounds) | **0.0008** / **0.0020** / 0.096 | 0.0197 | 0.999999 | 585,534 | 0.67144 | 1428.7142 / 1445.8211 |
  | T4 `r105t4` (cuDSS threads) | **0.0010** / **0.0020** / 0.102 | 0.0242 | 0.999998 | 585,550 | 0.67144 | 1428.7136 / 1445.8219 |

  All maxima, rotations, size ratios and ARCore Sim3 (174 inliers, 4.846 cm median) are inside the band. **Strictly
  outside the band** (one CPU pair, so a narrow band): medians / p95 of T2 – T4 by ≤ 0.0008 cm (8 µm); against c6b
  also T1 (median 0.0009, p95 0.0023 cm); T2's points (+78) and track length 18.6438 (band 18.6456 – 18.6482);
  reprojection of T2 – T4 by +0.00001 px (the GPU default g6 too); fx of all four by +0.003 px (0.0002 %). k1 / k2
  equal to 5 decimals (0.07126 / −0.11022). Largest pair difference between any two runs: 0.126 cm (the CPU pair).
- **Verdict:** **fastest option** (reconstruction 25.1 min vs 37.2 GPU default, 75.6 CPU R-059; BA 620.6 s vs 1,073.2 s);
  accuracy inside the band on every maximum, a few µm outside on medians against c6b. One run only (GP time varied
  207 – 363 s across T1 – T4 on identical GP settings, so single times are noisy). Not checked downstream. Decision →
  Umair (D-092).

### R-106 · 2026-11-23 · Step 3.19 T2: skip BA's fixed-rotation pass (scan #6 map stage, tag `r105t2`)
- **Who / machine:** agent for Umair (Umair, 2026-11-23: run the next tests automatically once R-101 has finished) · this PC (Ubuntu, RTX 4000 Ada, 20 GB)
- **Branch / commit:** `exp/colmap-cudss` @ `43a3b4e` + `scripts/r105_series.sh` (committed with this entry)
- **Dataset:** scan #6 `dataset/scan_006_1e457a214ce1`, copy of R-059's database (`work_r1119b6`, 1,159 frames); new folders only, sources untouched
- **References (same database):** R-059 (CPU), `r061c6b` (CPU repeat), `r061g6` (GPU default), R-061. Accuracy rule: every `compare_sfm.py` value inside the R-059-vs-`r061c6b` spread.
- **Command(s):** in screen `r105` (`scripts/r105_series.sh`, one after another, each waits for no other pipeline job and ≥ 25 GB free RAM):
  `scripts/sfm_map_test.sh dataset/scan_006_1e457a214ce1 r1119b6 r105t2 ~/micromamba/envs/bs-colmap2/bin/colmap --retrieval 20 --mapper_args="--GlobalMapper.ba_skip_fixed_rotation_stage 1"`
- **Goal:** time saved in BA and accuracy kept?
- **Start → end:** 2026-11-23 13:16:06 → 13:49:29 = **33.4 min** (map stage wall 32:34.12). Free RAM 26 GB at start.
- **Errors during the run:** none
- **Result:** `work_r105t2_sfm/`. `global_mapper.log`: global positioning 331.87 s (GPU), **iterative BA 854.86 s** on the
  GPU without the fixed-rotation pass (`r061g6` GPU with it 1,073.24 s; R-105 CPU with it 620.59 s), retriangulation +
  refinement 619.81 s, **reconstruction 1,838.67 s = 30.6 min** (g6 2,231.93 s). Peak RSS 23.91 GB, peak GPU 13,558
  MiB, busy in 44 of 999 samples. `model_analyzer`: 585,686 points, 10,919,440 observations, reprojection 0.6714 px.
- **Verdict:** inconclusive / not better than T1: BA 854.9 s on the GPU vs 620.6 s for T1 with the pass kept; T2 on the CPU (T1 + T2) not tested. Accuracy: see R-105. Decision → Umair (D-092).

### R-107 · 2026-11-23 · Step 3.19 T3: 2 BA rounds instead of 3 (scan #6 map stage, tag `r105t3`)
- **Who / machine:** agent for Umair (Umair, 2026-11-23: run the next tests automatically once R-101 has finished) · this PC (Ubuntu, RTX 4000 Ada, 20 GB)
- **Branch / commit:** `exp/colmap-cudss` @ `43a3b4e` + `scripts/r105_series.sh` (committed with this entry)
- **Dataset:** scan #6 `dataset/scan_006_1e457a214ce1`, copy of R-059's database (`work_r1119b6`, 1,159 frames); new folders only, sources untouched
- **References (same database):** R-059 (CPU), `r061c6b` (CPU repeat), `r061g6` (GPU default), R-061. Accuracy rule: every `compare_sfm.py` value inside the R-059-vs-`r061c6b` spread.
- **Command(s):** in screen `r105` (`scripts/r105_series.sh`, one after another, each waits for no other pipeline job and ≥ 25 GB free RAM):
  `scripts/sfm_map_test.sh dataset/scan_006_1e457a214ce1 r1119b6 r105t3 ~/micromamba/envs/bs-colmap2/bin/colmap --retrieval 20 --mapper_args="--GlobalMapper.ba_num_iterations 2"`
- **Goal:** time saved in BA and accuracy kept?
- **Start → end:** 2026-11-23 13:49:29 → 14:26:17 = **36.8 min** (map stage wall 36:02.07). Free RAM 26 GB at start.
- **Errors during the run:** none
- **Result:** `work_r105t3_sfm/`. `global_mapper.log`: global positioning 362.97 s (GPU), **iterative BA 914.94 s** on the
  GPU with 2 rounds (`r061g6` 3 rounds 1,073.24 s; R-106 without fixed-rotation pass 854.86 s; R-105 on the CPU
  620.59 s), retriangulation + refinement 726.66 s, **reconstruction 2,039.21 s = 34.0 min** (g6 2,231.93 s). Peak RSS
  24.17 GB, peak GPU 13,558 MiB, busy in 38 of 1,102 samples. `model_analyzer`: 585,534 points, 10,918,348
  observations, reprojection 0.6714 px.
- **Verdict:** rejected candidate (agent's reading, Umair decides): BA 914.9 s saves ~2.6 min vs 3 rounds and is slower than T1; accuracy see R-105. Decision → Umair (D-092).

### R-108 · 2026-11-23 · Step 3.19 T4: cuDSS with CPU threads (scan #6 map stage, tag `r105t4`)
- **Who / machine:** agent for Umair (Umair, 2026-11-23: run the next tests automatically once R-101 has finished) · this PC (Ubuntu, RTX 4000 Ada, 20 GB)
- **Branch / commit:** `exp/colmap-cudss` @ `43a3b4e` + `scripts/r105_series.sh` (committed with this entry)
- **Dataset:** scan #6 `dataset/scan_006_1e457a214ce1`, copy of R-059's database (`work_r1119b6`, 1,159 frames); new folders only, sources untouched
- **References (same database):** R-059 (CPU), `r061c6b` (CPU repeat), `r061g6` (GPU default), R-061. Accuracy rule: every `compare_sfm.py` value inside the R-059-vs-`r061c6b` spread.
- **Command(s):** in screen `r105` (`scripts/r105_series.sh`, one after another, each waits for no other pipeline job and ≥ 25 GB free RAM):
  ``CUDSS_THREADING_LIB=$HOME/micromamba/envs/bs-colmap2/lib/libcudss_mtlayer_gomp.so.0` scripts/sfm_map_test.sh dataset/scan_006_1e457a214ce1 r1119b6 r105t4 ~/micromamba/envs/bs-colmap2/bin/colmap --retrieval 20`
- **Goal:** does cuDSS's multithreading layer make GP / BA on the GPU faster (vs `r061g6`: GP 358.11 s, BA 1,073.24 s; R-101 GP 298.15 s, BA 1,231.62 s)?
- **Start → end:** 2026-11-23 14:26:17 → 15:05:55 = **39.6 min** (map stage wall 38:47.38). Free RAM 26 GB at start.
- **Errors during the run:** none
- **Result:** `work_r105t4_sfm/`. `global_mapper.log`: global positioning 337.79 s, iterative BA 1,115.12 s,
  retriangulation + refinement 718.25 s, reconstruction 2,205.49 s = 36.8 min (g6 without the variable: 358.11 /
  1,073.24 / 768.04 / 2,231.93 s). Peak RSS 24.59 GB, peak GPU 13,558 MiB, busy in 36 of 1,188 samples.
  `model_analyzer`: 585,550 points, 10,918,938 observations, reprojection 0.6714 px. Whether cuDSS actually loaded the
  threading layer is not shown in any log (not verified).
- **Verdict:** rejected candidate (agent's reading, Umair decides): no gain (BA 1,115.1 vs 1,073.2 s, reconstruction 2,205.5 vs 2,231.9 s, inside the run-to-run spread); accuracy see R-105. Decision → Umair (D-092).

### R-109 · 2026-11-23 · Step 3.19 T5: global positioning on the GPU with only ~8 GB VRAM free (map stage, tag `r109v8`)
- **Who / machine:** agent for Umair (Umair, 2026-11-23: run the next tests automatically) · this PC (Ubuntu, RTX 4000 Ada, 20 GB)
- **Branch / commit:** `exp/colmap-cudss` @ `1e2fc6f` + `scripts/r109_series.sh` (committed with this entry)
- **Dataset:** scan #6 `dataset/scan_006_1e457a214ce1`, copy of R-059's database (`work_r1119b6`, 1,159 frames); new folders only, sources untouched
- **Command(s):** in screen `r109` (`scripts/r109_series.sh`, starts after `r105_series.sh` ends; each test waits for no other pipeline job and ≥ 25 GB free RAM): `filler (torch tensor in bs-ns, leaves 8 GiB free) + timeout 90m scripts/sfm_map_test.sh dataset/scan_006_1e457a214ce1 r1119b6 r109v8 ~/micromamba/envs/bs-colmap2/bin/colmap --retrieval 20`
- **Goal:** what cuDSS / COLMAP do when global positioning needs more VRAM than is free (scan #6 needs 12.9 – 15.2 GB, R-061 / R-101): crash, error or silent CPU fallback. Known before any automatic GPU / CPU choice. `gpu.csv` includes the filler's memory.
- **Start → end:** 2026-11-23 15:56:00 → 15:59:23 = **3.4 min** (map stage failed after 87.3 s of reconstruction). Filler (15:56:04): "filler holds 10946 MiB; GPU free now 8168 MiB of 20019"; nvidia-smi 11,852 / 20,475 MiB used.
- **Errors during the run:**
  1. 15:59:14 global positioning (the expected test outcome, not a set-up error) — `Linear solver fatal error:
     cudssExecute with CUDSS_PHASE_FACTORIZATION failed Got error: CUDSS_STATUS_ALLOC_FAILED`, then `Terminating: Linear
     solver failed due to unrecoverable non-numeric causes`, `Ceres Solver Report: Iterations: 1 ... Termination:
     FAILURE`, `Global mapping failed`, `Failed to create sparse model`; `sfm_colmap.py` exits with
     `CalledProcessError`, `sfm_map_test.sh` exit 1. → cause: cuDSS factorization needs more VRAM than the 8.2 GB left
     free; Ceres 2.3.0dev1 does not enable cuDSS hybrid memory (STATUS §7.2) and COLMAP has no fallback to the CPU. →
     the series stopped the filler and went on to T7 (resolved: yes, the test is answered).
- **Result:** `work_r109v8_sfm/global_mapper.log`. Rotation averaging and track establishment ran as usual (752,167
  tracks); global positioning failed at the first factorization, 15:58:36 → 15:59:14. Peak whole-GPU memory 16,728
  MiB (filler 11,852 MiB incl. its context + ~4.9 GB COLMAP at the failure). **No silent CPU fallback, no hang: a hard
  error after ~1.5 min of global positioning, and no model.**
- **Verdict:** answered: with GP on the GPU, a scan that does not fit fails fast. An automatic choice (COMPLETION_PLAN
  I3) must therefore either predict the VRAM need before starting (T6 / T7) or catch this error and rerun GP on the
  CPU (`--GlobalMapper.gp_use_gpu 0`; costs ~1.5 min + track establishment). Only on this PC with an artificial
  limit; not run on a real 8 GB card (RTX 3070).

### R-110 · 2026-11-23 · Step 3.19 T6: scan #7 global positioning on the GPU (VRAM model) (map stage, tag `r110g7`)
- **Who / machine:** agent for Umair (Umair, 2026-11-23: run the next tests automatically) · this PC (Ubuntu, RTX 4000 Ada, 20 GB)
- **Branch / commit:** `exp/colmap-cudss` @ `1e2fc6f` + `scripts/r109_series.sh` (committed with this entry)
- **Dataset:** scan #7 `dataset/scan_007_e6d4f090f88e`, copy of R-040's database (`work_r1118`; 12,684,881 observations, 848,461 tracks kept); new folders only, sources untouched
- **Command(s):** in screen `r109` (`scripts/r109_series.sh`, starts after `r105_series.sh` ends; each test waits for no other pipeline job and ≥ 25 GB free RAM): `scripts/sfm_map_test.sh dataset/scan_007_e6d4f090f88e r1118 r110g7 ~/micromamba/envs/bs-colmap2/bin/colmap --retrieval 20`
- **Goal:** peak VRAM vs observations / tracks, with scan #3 (R-061 `r061g`: 2,400 MiB) and scan #6 (`r061g6`: 12,884 MiB, 12,558,326 obs, 752,167 tracks); accuracy vs R-040 (one CPU run, no noise band for scan #7).
- **Start → end:** 2026-11-23 15:06:28 → 15:56:00 = **49.5 min** (map stage wall 48:43.45). Free RAM 26 GB at start.
- **Errors during the run:** none
- **Result:** `work_r110g7_sfm/`. `global_mapper.log` GPU vs R-040 CPU (`work_r1118_sfm`): global positioning
  **252.53 s** vs 2,162.92 s, iterative BA (GPU) 1,651.00 vs 1,762.69 s, retriangulation + refinement 875.79 vs
  1,141.23 s, **reconstruction 2,814.32 s = 46.9 min** vs 5,099.49 s = 85.0 min. **Peak GPU 14,826 MiB** (whole GPU,
  baseline 717 MiB; 848,461 tracks, 12,684,881 observations), busy in 32 of 1,484 samples; **peak RSS 27.46 GB** (of 30;
  the highest of these tests). `model_analyzer`: 673,097 points, 10,567,971 observations, reprojection 0.7845 px.
  Vs R-040 (`dataset/r109/compare_scan7.json`): 1,160 / 1,160 registered in both, points 673,097 vs 670,374,
  observations 10,567,971 vs 10,430,421, reprojection 0.7845 vs 0.7822 px, fx / fy 1427.789 / 1449.593 vs 1427.830 /
  1449.660, ARCore Sim3 241 / 4.741 vs 241 / 4.732 cm; metric poses median 0.033 cm, p95 0.257 cm, max 0.652 cm,
  0.161°, size 1.000098. **Not a same-code comparison:** R-040 ran on `feature/viewer-scan-008` @ `b969f49`
  (2026-11-18) and there is no CPU repeat of scan #7, so no noise band; these differences are not attributed to the
  GPU. VRAM points so far (peak whole-GPU
  memory, GP phase): scan #3 2,400 MiB (R-061, 1.34 M obs), scan #6 12,884 – 13,558 MiB (12.56 M obs at establishment,
  752 k tracks; R-101 15,240 MiB at 30 s samples), scan #7 14,826 MiB (12.68 M obs, 848 k tracks).
- **Verdict:** measured (a data point for the VRAM model, no option to adopt). Neither scan #6 nor #7 fits 8 GB with GP on the GPU at full tracks.

### R-111 · 2026-11-23 · Step 3.19 T7a: global positioning with at most 400,000 tracks (map stage, tag `r111k4`)
- **Who / machine:** agent for Umair (Umair, 2026-11-23: run the next tests automatically) · this PC (Ubuntu, RTX 4000 Ada, 20 GB)
- **Branch / commit:** `exp/colmap-cudss` @ `1e2fc6f` + `scripts/r109_series.sh` (committed with this entry)
- **Dataset:** scan #6 `dataset/scan_006_1e457a214ce1`, copy of R-059's database (`work_r1119b6`, 1,159 frames); new folders only, sources untouched
- **Command(s):** in screen `r109` (`scripts/r109_series.sh`, starts after `r105_series.sh` ends; each test waits for no other pipeline job and ≥ 25 GB free RAM): `scripts/sfm_map_test.sh dataset/scan_006_1e457a214ce1 r1119b6 r111k4 ~/micromamba/envs/bs-colmap2/bin/colmap --retrieval 20 --mapper_args="--GlobalMapper.keep_max_num_tracks 400000"`
- **Goal:** peak VRAM and accuracy with 400 k of scan #6's 752,167 tracks: can GP fit an 8 GB GPU without leaving the CPU noise band? (Whether BA / retriangulation still use every point: read from the model.)
- **Start → end:** 2026-11-23 15:59:23 → 16:34:18 = **34.9 min** (map stage wall 34:07.31). Free RAM 27 GB at start.
- **Errors during the run:** none
- **Result:** `work_r111k4_sfm/`. Track establishment: 752,167 tracks kept, "after filtering: 400000" for GP.
  `global_mapper.log`: global positioning **244.54 s** (GPU), iterative BA 1,018.84 s (GPU), retriangulation +
  refinement 634.92 s, reconstruction 1,930.13 s = 32.2 min (g6 full tracks: 358.11 / 1,073.24 / 768.04 / 2,231.93 s).
  **Peak GPU 8,808 MiB** whole GPU at 16:02:16 (GP; baseline 717 MiB, so ~8.1 GB for COLMAP) vs 13,558 MiB with all
  752 k tracks (R-105 – R-108); peak RSS 23.34 GB. `model_analyzer`: 1,159 / 1,159 registered, **585,607 points**
  (full tracks 585,523 – 585,686: retriangulation restores the dropped tracks), 10,918,864 observations, reprojection
  0.6712 px. Pose / lens comparison: `dataset/r109/compare_scan6_t5t8.json` at the end of the series.
- **Accuracy** (`dataset/r109/compare_scan6_t5t8.json`, 1,159 frames, metric poses) vs R-059 / c6b / g6: median
  0.0010 / 0.0010 / 0.0011 cm, p95 0.0019 / **0.0022** / **0.0021** cm, max 0.019 / 0.109 / 0.041 cm, rotation max
  0.0039 / 0.0232 / 0.0080°, size 0.999997 – 0.999999; points 585,607, reprojection 0.67122 px, fx / fy 1428.7148 /
  1445.8208 (**fx +0.0007 above the band**), k1 / k2 0.071263 / −0.110219.
  Band (CPU vs CPU, now three CPU runs: R-059, c6b, R-113 `r113c`): centre median ≤ 0.0008 cm, p95 ≤ 0.0018 cm, max
  ≤ **0.143 cm** (c6b – r113c; R-059 – c6b 0.126), rotation max ≤ 0.0285°, size ratio 0.999999 – 1.000002, points
  585,523 – 585,608, reprojection 0.67121 – 0.67146 px, fx 1428.7107 – 1428.7141, fy 1445.8188 – 1445.8212, k1 / k2
  0.071260 – 0.071264 / −0.110221 – −0.110217. ARCore Sim3 174 inliers / 4.846 cm in every run.
  Outside the band: medians by ≤ 0.0003 cm (3 µm), p95 by ≤ 0.0004 cm, fx by 0.0007 px. Maxima inside.
- **Verdict:** timing / VRAM measured (accuracy: maxima inside the CPU band, medians a few µm outside): 400 k tracks cut GP VRAM ~40 % but still need ~8.1 GB, just above what an 8 GB card has free; R-112 (200 k) is the candidate for 8 GB.

### R-112 · 2026-11-23 · Step 3.19 T7b: global positioning with at most 200,000 tracks (map stage, tag `r112k2`)
- **Who / machine:** agent for Umair (Umair, 2026-11-23: run the next tests automatically) · this PC (Ubuntu, RTX 4000 Ada, 20 GB)
- **Branch / commit:** `exp/colmap-cudss` @ `1e2fc6f` + `scripts/r109_series.sh` (committed with this entry)
- **Dataset:** scan #6 `dataset/scan_006_1e457a214ce1`, copy of R-059's database (`work_r1119b6`, 1,159 frames); new folders only, sources untouched
- **Command(s):** in screen `r109` (`scripts/r109_series.sh`, starts after `r105_series.sh` ends; each test waits for no other pipeline job and ≥ 25 GB free RAM): `scripts/sfm_map_test.sh dataset/scan_006_1e457a214ce1 r1119b6 r112k2 ~/micromamba/envs/bs-colmap2/bin/colmap --retrieval 20 --mapper_args="--GlobalMapper.keep_max_num_tracks 200000"`
- **Goal:** as R-111 with 200 k tracks.
- **Start → end:** 2026-11-23 16:34:18 → 16:56:15 = **21.9 min** (map stage wall 21:08.01). Free RAM 25 GB at start.
- **Errors during the run:** none
- **Result:** `work_r112k2_sfm/`. "after filtering: 200000" of 752,167 tracks. `global_mapper.log`: global positioning
  **196.16 s** (GPU), **iterative BA 309.76 s** (GPU; full tracks 620.6 – 1,115.1 s: BA runs before retriangulation,
  so it also works on the 200 k tracks), retriangulation + refinement 611.80 s, **reconstruction 1,149.78 s = 19.2
  min** (g6 2,231.93 s, R-105 T1 1,507.80 s, R-059 CPU 4,535.88 s). **Peak GPU 5,730 MiB** whole GPU at 16:37:01
  (~5.0 GB for COLMAP; 400 k: 8,808, full: 13,558 MiB); peak RSS 19.17 GB (full tracks 23.3 – 26.7 GB).
  `model_analyzer`: 1,159 / 1,159 registered, 585,600 points, 10,918,774 observations, reprojection 0.6713 px.
- **Accuracy** (`dataset/r109/compare_scan6_t5t8.json`) vs R-059 / c6b / g6: median 0.0011 / 0.0011 / 0.0010 cm,
  **p95 0.0037 / 0.0036 / 0.0041 cm** (band ≤ 0.0018: twice the CPU spread), **max 0.157 / 0.180 / 0.180 cm** (band
  ≤ 0.143), **rotation max 0.0355°** (band ≤ 0.0285), size 0.999996 – 0.999998; points 585,600, track 18.6454,
  reprojection 0.67127 px (inside), **fx / fy 1428.7160 / 1445.8214** (both above the band, by 0.0019 / 0.0002 px), k1
  / k2 0.071263 / −0.110219 (inside). Band: see R-111.
- **Verdict:** **outside the CPU band** on p95, max and rotation (largest camera difference 0.180 cm vs 0.143 cm between CPU runs; every value still < 2 mm / 0.04°). The fastest map stage so far and the first scan #6 GP that fits an 8 GB GPU (5.7 GB peak, not tested on a real 8 GB card); by the strict rule (R-061) not adoptable as it is; whether < 2 mm is acceptable, or whether a downstream check decides, is Umair's call.

### R-113 · 2026-11-23 · Step 3.19 T8: all CPU with the Ceres full report (map stage, tag `r113c`)
- **Who / machine:** agent for Umair (Umair, 2026-11-23: run the next tests automatically) · this PC (Ubuntu, RTX 4000 Ada, 20 GB)
- **Branch / commit:** `exp/colmap-cudss` @ `1e2fc6f` + `scripts/r109_series.sh` (committed with this entry)
- **Dataset:** scan #6 `dataset/scan_006_1e457a214ce1`, copy of R-059's database (`work_r1119b6`, 1,159 frames); new folders only, sources untouched
- **Command(s):** in screen `r109` (`scripts/r109_series.sh`, starts after `r105_series.sh` ends; each test waits for no other pipeline job and ≥ 25 GB free RAM): `GLOG_v=2 scripts/sfm_map_test.sh dataset/scan_006_1e457a214ce1 r1119b6 r113c ~/micromamba/envs/bs-colmap2/bin/colmap --retrieval 20 --mapper_args="--GlobalMapper.gp_use_gpu 0 --GlobalMapper.ba_ceres_use_gpu 0"`
- **Goal:** confirm why CPU global positioning uses one of 28 threads (inferred: serial sparse factorization) from Ceres's report (linear solver, threads, time in linear solver vs residual evaluation). `GLOG_v=2` slows the run, so its times are not clean timings.
- **Start → end:** 2026-11-23 16:56:15 → 18:06:15 = **70.0 min** (map stage wall 1:09:12, peak RSS 27.46 GB). Free RAM
  26 GB at start.
- **Errors during the run:**
  1. 17:44 (found while checking) map stage — `GLOG_v=2` had no effect: `global_mapper.log` has 39 lines (4 KB) and
     only Ceres's one-line summary (`Ceres Solver Report: Iterations: 48, ... Termination: CONVERGENCE`), no full
     report (linear solver, threads, time per part). → cause: COLMAP 4.2 / Ceres 2.3 log through absl
     (`All log messages before absl::InitializeLog() is called are written to STDERR` in R-109's log), which ignores
     glog's `GLOG_v`; the agent's plan assumed glog. → workaround: thread snapshot with `top -H` during the CPU BA
     (17:44): 34 threads, 2,678 % CPU, 28 threads > 50 %; the main thread had used **46.9 min of CPU time**, each worker
     ~0.7 min (started for BA), i.e. global positioning (37.3 min) ran on the main thread alone. The run is left to
     finish as a clean all-CPU timing with the new binary. The full Ceres report would need COLMAP's own verbosity
     option (`--log_level` / `-v`, not checked) or a code change (resolved: partly; cause of the single thread
     confirmed by thread CPU times, not by Ceres's report).
- **Result:** `work_r113c_sfm/`, all CPU with the new binary (Ceres 2.3): rotation averaging 0.77 s, track
  establishment 30.22 s, **global positioning 2,236.77 s** (48 iterations, CONVERGENCE; R-059 old binary 2,240.92, c6b
  2,322.37 s), **iterative BA 1,057.30 s** (R-105 T1, BA on the CPU after GPU GP: 620.59 s; R-059 / c6b 1,528.52 /
  1,010.90 s), retriangulation + refinement 703.66 s, **reconstruction 4,030.93 s = 67.2 min** (R-059 75.6, c6b 71.2).
  GPU unused (717 MiB, 0 of 2,098 samples busy). Model: 585,562 points, reprojection 0.67146 px, fx / fy 1428.7141 /
  1445.8212. Accuracy vs R-059 / c6b / g6: median 0.0007 / 0.0008 / 0.0006, p95 0.0016 / 0.0018 / 0.0016, max 0.042 /
  **0.143** / 0.066 cm, rotation max 0.0078 / 0.0285 / 0.0144°: a third CPU run, used to widen the CPU band (R-111).
  Thread use: see error 1.
- **Verdict:** kept as the third CPU reference. CPU GP confirmed single-threaded (thread CPU times, not Ceres's
  report). BA on the CPU varied 620.6 s (R-105) vs 1,057.3 s (here) with the same BA setting: cause not known; R-114
  repeats R-105.

### R-114 · 2026-11-23 · T1 repeat: GP on the GPU, BA on the CPU (scan #6 map stage, tag `r114t1`)
- **Who / machine:** agent for Umair (Umair, 2026-11-23: "do that gpu + cpu", D-092) · this PC (Ubuntu, RTX 4000 Ada, 20 GB)
- **Branch / commit:** `exp/colmap-cudss` @ `2b17278` + `scripts/r114_series.sh` (committed with this entry)
- **Dataset:** scan #6 `dataset/scan_006_1e457a214ce1`, copy of R-059's database (`work_r1119b6`); new folders only
- **Command(s):** in screen `r114` (`scripts/r114_series.sh`, starts after `r109_series.sh` ends; waits for ≥ 25 GB free RAM): `scripts/sfm_map_test.sh dataset/scan_006_1e457a214ce1 r1119b6 r114t1 ~/micromamba/envs/bs-colmap2/bin/colmap --retrieval 20 --mapper_args="--GlobalMapper.ba_ceres_use_gpu 0"`
- **Goal:** is R-105's time (BA 620.6 s, reconstruction 1,507.8 s) repeatable, and is the model inside the CPU band again (R-105 had a single run).
- **Start → end:** 2026-11-23 18:07:05 → 18:46:43 = **39.6 min** (map stage wall 38:47.92, peak RSS 24.11 GB). Free RAM 26 GB at start.
- **Errors during the run:** none
- **Result:** `work_r114t1_sfm/`. Global positioning 273.00 s (GPU), **iterative BA 1,251.47 s on the CPU** (R-105,
  same options: 620.59 s), retriangulation + refinement 649.03 s, **reconstruction 2,207.95 s = 36.8 min** (R-105
  25.1 min; GPU default g6 37.2 min). Peak GPU 13,558 MiB. Model: 585,616 points, reprojection 0.67124 px.
  **Why R-105 was faster** (per-round times from `global_mapper.log`, fixed-rotation pass + joint pass, s):
  R-105 168 + 346 | 53 + 46 | stopped after 2 of 3 rounds (COLMAP ends BA early once a round changes little);
  R-114 172 + 247 | 180 + 120 | 157 + 370; R-113 (CPU) 170 + 266 | 168 + 335 | 69 + 45; GPU BA: g6 176 + 352 | 157 + 287 |
  60 + 37, R-108 179 + 308 | 169 + 363 | 52 + 38. Per round, BA on the CPU and on the GPU take about the same time
  (round 1: CPU 420 – 515 s, GPU 475 – 530 s); the total depends on how many rounds run and how long the last ones
  take, which varies between identical runs (multithreaded solves are not bit-identical). R-105's 25.1 min was a
  short-BA run, not an effect of the CPU. Accuracy vs the other runs: `dataset/r114/compare_scan6_t1rep.json` at the
  end of the series.
- **Verdict:** **R-105's speed not reproduced**: BA on the CPU is not clearly faster than on the GPU (per round about
  equal); D-092's main reason (620.6 vs 1,073.2 s) does not hold. BA on the CPU stays useful only where the GPU is too
  small. Brought to Umair (D-092 under review).

### R-115 · 2026-11-23 · T1 downstream: train + layout + semantics + mesh on R-105's map (tag `r105t1`)
- **Who / machine:** agent for Umair (Umair, 2026-11-23: "do that gpu + cpu", D-092) · this PC (Ubuntu, RTX 4000 Ada, 20 GB)
- **Branch / commit:** `exp/colmap-cudss` @ `2b17278` + `scripts/r114_series.sh` (committed with this entry)
- **Dataset:** scan #6 `dataset/scan_006_1e457a214ce1`, R-105's work folders `work_r105t1` / `work_r105t1_sfm` (map from T1)
- **Command(s):** in screen `r114`, after R-114: `BUILDSCAN_COLMAP=$HOME/micromamba/envs/bs-colmap2/bin/colmap scripts/run_full.sh dataset/scan_006_1e457a214ce1 r105t1 --from export -- --sfm_args "--retrieval 20" --init fmvs --planar 0.2 --blur 0.0222 --pgsr` (R-059's run_v8 args; GPU COLMAP for PatchMatch as in R-101); then `eval_offpath.py` on the 116 training views of R-101 (`offpath_test.txt` copied) for the R-059, R-101 and T1 splats; `compare_sfm.py` r059 / c6b / g6 / t1 / t1 repeat
- **Goal:** the downstream check D-092 asks for before T1 becomes a default: layout (height, walls, corners, closed), floor area, fixtures (classes, counts, sizes), render score vs R-059 / R-101; stage times.
- **Start → end:** 2026-11-23 18:46:43 → 20:23:49 = **97.1 min** ("=== all done"; eval + compare to 20:24:11). Stage
  times (`timing.json`, `stages.tsv`) vs R-101 / R-059: export 0.01, prior 5.32 (5.21 / 5.23), init 19.40 (19.42 /
  19.41), train 50.64 (50.65 / 50.53), ply 0.74, layout 1.3 (1.6 / 1.4), sem2d 17.6 (17.6 / 17.6), sem3d / verify /
  sem3d2 0.2 each, mesh 0.2, meshlabels 1.2, web 0.1, plan 0.0 min.
- **Errors during the run:**
  1. 20:23:49 `run_full.sh` exit 1 after "=== all done" (series: `=== r115 FAILED (exit 1)`), `gpu.csv` stops at
     19:11:45 (training start) → cause: R-061 error 11 (GPU monitor subshell dies, the EXIT trap's `kill` fails);
     outputs complete → fix waits on `fix/run-full-exit-code` (`da145a1`, Umair's test) (resolved: no, known).
- **Result:** `work_r105t1_sfm/gs_r105t1/` (`splat.ply`, 2,040,978 splats), web bundle
  `prototype/web-ui/public/scans/scan_006_1e457a214ce1_r105t1/` (not published). **Render** (`eval_offpath.py`, R-101's
  116 training views, rendered from T1's cameras): R-059 PSNR 23.55 / SSIM 0.8420 / sharpness 0.74 / flatness 0.64 cm;
  R-101 23.55 / 0.8419 / 0.74 / 0.65; **T1 23.55 / 0.8418 / 0.74 / 0.66 cm**. **Layout**: height 3.048 m (R-059 3.050,
  R-101 3.047), closed, no warnings, 7 walls 4.006 / 5.260 / 4.394 / 1.705 / 2.319 / 0.740 / 0.987 m (within 3 mm of
  R-059), corners 89.6 / 89.8 / 90.0 / 82.7 / 87.1 / 89.3°. **Semantics v10**: floor area 19.79 m², ceiling 3.077 m,
  tilt 0.20 / 0.25°; **12 fixtures** (R-059 / R-101: 11): door, window, doorway, ceiling light as before, **6 light
  switches** (+1: 0.13 × 0.08 m at 1.23 m), **2 power sockets** (+1: 0.10 × 0.07 m at 1.08 m), **no ceiling fan**: the
  fan was found (22 views, 6,535 Gaussians) but measured **1.93 m wide** (R-059 1.54, R-101 1.47) and rejected by the
  rule "fan: 0.6-1.8 m wide, under the ceiling, away from walls"; 62 rejected. **SfM** (`dataset/r114/compare_scan6_t1rep.json`):
  T1 / T1 repeat vs R-059 max 0.066 / 0.045 cm, 0.017 / 0.007°, T1 vs T1 repeat max 0.024 cm, all inside the CPU band.
- **Verdict:** downstream equal to R-059 / R-101 on render score, layout and floor area; **fixtures differ** (fan lost
  to a width threshold, two extra small plates). The SfM poses of T1 are within 0.07 cm of R-059, so the fixture
  differences come from training / semantics run-to-run variation crossing hard thresholds, not from the SfM change
  (inferred: one downstream run per map, training noise not measured on scan #6). Whether the new switch / socket are
  real: not checked by a person.

### R-116 · 2026-11-23 · GPU out-of-memory fallback: unit test + R-109's setup again with the fix (scan #6, tag `r116fb`)
- **Who / machine:** agent for Umair (Umair, 2026-11-23: "Fix this, please" after R-109) · this PC (Ubuntu, RTX 4000 Ada, 20 GB)
- **Branch / commit:** `feature/gpu-oom-fallback` @ `b613bc6` (worktree `../BuildScan3D-wt-gpufallback`; its `sfm_colmap.py`, D-093); records on `exp/colmap-cudss`
- **Dataset:** scan #6, copy of R-059's database (`work_r1119b6`); new folders only
- **Command(s):** `screen -dmS r116 bash -c 'cd ../BuildScan3D-wt-gpufallback && scripts/r116_fallback_test.sh; ...'`; waits for the r105 / r109 / r114 series; 1. `tests/test_sfm_gpu_fallback.py` with a small runner (no pytest in the envs); 2. filler leaving 8 GiB VRAM free + `timeout 150m scripts/sfm_map_test.sh <scan #6> r1119b6 r116fb ~/micromamba/envs/bs-colmap2/bin/colmap --retrieval 20 --mapper_args="--GlobalMapper.ba_ceres_use_gpu 0"`; `compare_sfm.py` r059 / c6b / t1 / fb
- **Goal:** where R-109 stopped with no model, the fixed map step must fail on the GPU, rerun on the CPU (`gpu_fallback.json`, `global_mapper_gpu_failed.log`) and give a model inside the CPU band; time of the whole fallback.
- **Start → end:** 2026-11-23 20:24:22 → 21:40:12 = **75.8 min** (map stage wall 1:14:56, peak RSS 27.61 GB; undistort 0:30, export 0:13). Free RAM 26 GB at start. Unit test (20:24:22 – 20:24:23): **3 / 3 passed** (`test_fallback_can_be_switched_off`, `test_gpu_oom_reruns_on_cpu`, `test_other_errors_still_fail`). Filler 20:24:25: "filler holds 10946 MiB; GPU free now 8168 MiB of 20019".
- **Errors during the run:** none (the GPU failure is the tested event, handled by the fix).
- **Result:** `work_r116fb_sfm/`. `test.log`: "GPU out of memory in global_mapper after 191.7 s (ALLOC_FAILED):
  rerunning on the CPU with --GlobalMapper.gp_use_gpu 0 --GlobalMapper.ba_ceres_use_gpu 0 (log kept as
  global_mapper_gpu_failed.log)"; `gpu_fallback.json` written and copied into `report.json` (`gpu_fallback`, reason
  `CUDSS_STATUS_ALLOC_FAILED`). CPU rerun: global positioning 2,395.94 s, BA 979.52 s, retriangulation + refinement
  771.94 s, reconstruction 4,181.88 s = 69.7 min (R-113 all-CPU: 4,030.93 s); whole map stage incl. the failed attempt
  74.9 min. Peak GPU 16,728 MiB (filler + failed attempt), GPU busy 7 of 2,270 samples. Model: 1,159 / 1,159
  registered, 585,546 points, reprojection 0.67147 px, fx / fy 1428.7111 / 1445.8188, ARCore Sim3 174 / 4.846 cm.
  Accuracy (`dataset/r116/compare_r116.json`) vs R-059 / c6b / T1: max 0.041 / 0.102 / 0.050 cm, rotation max 0.0076
  / 0.0215 / 0.0151°, p95 0.0023 / 0.0025 / 0.0029 cm, size 1.000001 – 1.000002: maxima inside the CPU band (≤ 0.143
  cm), p95 slightly above (band 0.0018).
- **Verdict:** **fix works**: where R-109 ended with no model, the map stage now loses 3.2 min on the GPU attempt
  and finishes on the CPU with a model inside the CPU band. Not tested on a real 8 GB card; merge is Umair's
  (`feature/gpu-oom-fallback`, D-093).

### R-148 · 2026-11-30 · scan #6: first `--auto` run on this PC, merged branch, GPU COLMAP (tag `auto1`)
- **Who / machine:** agent for Umair ("merge the optimized pipeline and test it") · this PC (Ubuntu, RTX 4000 Ada, 20 GB)
- **Branch / commit:** `feature/final-product` (worktree `../BuildScan3D-final`): `feature/auto-pipeline` `e554fd8` + speed work, merge `949c50c`
- **Dataset:** scan #6 `dataset/scan_006_1e457a214ce1`, from the raw video; new folders only
- **Command(s):** in screen `run-auto1`: `BUILDSCAN_COLMAP=$HOME/micromamba/envs/bs-colmap2/bin/colmap scripts/run_full.sh /home/i230662/Desktop/BuildScan3D/dataset/scan_006_1e457a214ce1 auto1 -- --auto`
- **Goal:** does raw video → web bundle work end to end here; time vs R-101 (148.2 min) and R-059 (183.8); layout (3.05 m, 7 walls, closed) and fixtures (11) vs both; R-147's layout rule on an L-shaped room; render score.
- **Set-up:** `depth_anything_3` 0.1.1 (wheel sha256 d7de119f…6542 = PyPI) in `~/.cache/buildscan/da3`, dependencies `--no-deps` in `da3_deps`, DA3-BASE at HF revision f4a6c9b3, sha256 e01067dc…78b5 (as in R-131). Smoke test: 32 frames, finite, 1.4 s, 2.8 GB VRAM. Tests before the run: one failure (`test_changelog`, known), ruff clean.
- **Start → end:** 2026-11-30 12:19:22 → 12:21:52 = 2.5 min, **stopped** at Umair's request ("don't need to run anything now") in SfM feature matching. Stage times: select 0.52 min
- **Errors during the run:** none (stopped by hand).
- **Result:** no model. 1,013 frames selected; partial `work_auto1`, `work_auto1_sfm` (3.0 GB) kept.
- **Verdict:** stopped, nothing concluded: `--auto` is still untested on this PC past frame selection. A new run needs a new ID and tag.

### R-158 · 2026-11-30 · scan #6: `--auto` end to end on this PC, GPU COLMAP (tag `auto2`)
- **Number:** the brief (NEXT_SESSION_PROMPT.md, D-109) called this run R-149; Zaid's `origin/feat/splat-compress` already
  uses R-149 – R-157 (compression runs, 2026-11-30), so it takes the next free number (rule of D-091 / D-096).
- **Who / machine:** agent (orchestrator session) for Umair, "run it" given in D-109 · this PC (Ubuntu, RTX 4000 Ada, 20 GB)
- **Branch / commit:** `feature/server-auto` @ 2a4060b in `../BuildScan3D-final` (uncommitted changes: no, apart from this entry); no agent edits that checkout during the run
- **Dataset:** scan #6 `dataset/scan_006_1e457a214ce1`, from the raw video; new folders `work_auto2*` only (`work_auto1*` kept)
- **Command(s):** in screen `r149`, from `BuildScan3D-final`: `BUILDSCAN_COLMAP=$HOME/micromamba/envs/bs-colmap2/bin/colmap scripts/run_full.sh /home/i230662/Desktop/BuildScan3D/dataset/scan_006_1e457a214ce1 auto2 -- --auto`
- **Goal:** decide D-105 (`--auto` or hand-set v9 for the server's new rooms): room height, closed walls, fixtures,
  render score and time against R-101 (148.2 min) and R-059 (183.8 min). Deadline 2026-12-01 night (D-105: noon 2026-12-02).
- **Before the start:** GPU idle (14 MiB used, no compute processes), no pipeline process running, 136 GB disk free.
- **Start → end:** 2026-11-30 19:27:49 → 21:07:14 = **99.4 min** (`=== all done`, exit 0). Stage times (`timing.json`,
  `stages.tsv`): select 0.47, SfM 31.11, analyze 0.0, export 0.01, prior 1.61, init 17.01, train 36.54, ply 0.77 (model
  87.5 min); layout 1.4, sem2d 8.2, sem3d 0.1, verify 0.2, sem3d2 0.1, mesh 0.3, meshlabels 1.1, web 0.1, plan 0.0
  (after the model 11.5 min). COLMAP map (`global_mapper.log`): global positioning 304.8 s, BA 489.0 s, retriangulation
  508.4 s, total 1,329.2 s. R-101 for the same stages: 148.2 min (model 126.9: SfM 50.37, prior 5.21, init 19.42,
  train 50.65; sem2d 17.6); R-059 183.8 min.
- **Progress (written during the run):** select 0.47 min (1,013 frames); SfM 31.11 min (GPU COLMAP, matching then
  `global_mapper`, ended ~19:58; R-101: 50.4 min); `--auto` analyzer → route **normal SfM**: 1,013 / 1,013 frames
  placed, 52 textured windows, 0 weak / featureless / holes, ARCore tracked 98.6 %, sim3 148 inliers, median 4.95 cm
  (`work_auto2_sfm/analysis.json`); export 1,013 frames; prior with DA3-BASE (`--fill_scale --da3_conf_min 1.1`) from ~19:59.
  Quiet-PC flag removed after SfM.
- **Errors during the run:**
  1. 19:59 prior — `Error registering eval resolver: resolver 'eval' is already registered`, once per chunk → cause: the
     same harmless DA3 / omegaconf message as in R-131 (line ~3538) → no action; the run continues (resolved: not an error).
  2. 20:56 layout (done in 1 min 27 s) — **wrong output:** height 3.042 m (R-101: 3.047), closed, but **4 walls / 4
     corners, a 2.61 × 4.01 m rectangle**, where R-101 (`work_r071g6_sfm/gs_r071g6/layout/layout.json`) has the
     L-shape: 7 walls / 6 corners, spans 4.40 / 5.29 / 4.02 m. Corners 0 and 1 agree with R-101 within ~1 cm (same SfM
     frame and scale); the far part of the L is missing. Suspected cause (not confirmed): the R-147 rule "free-standing
     furniture is no wall" on this branch drops a real wall of the L. To check after the run: layout-only rerun on this
     model with and without that rule (new run ID). (resolved: no)
- **Result:** model `work_auto2_sfm/gs_auto2/splat.ply`; web bundle
  `prototype/web-ui/public/scans/scan_006_1e457a214ce1_auto2` (in the BuildScan3D-final checkout, not published to R2).
  **Layout** (`layout/layout.json`): height 3.042 m (R-101 3.047), closed, no warnings, but **4 walls 4.00 / 2.61 / 2.72 /
  4.03 m, 4 corners 89.6 / 89.7 / 88.2 / 88.9°, a 2.61 × 4.01 m rectangle**; R-101: 7 walls / 6 corners, the L-shape
  (error 2). **Semantics v10** (`semantic_v10/semantic.json`): floor area **10.7 m²** (R-101 19.78), ceiling 3.073 m
  (3.076), **8 fixtures**: 3 light switches, 1 power socket, 2 ceiling lights, 1 ceiling fan, 1 doorway (R-101: 11 = door,
  window, 5 light switches, power socket, ceiling light, ceiling fan, doorway); 62 rejected (57). The missing door, window
  and two switches and the halved floor area fit the missing part of the L. **Render score** (R-160, own cameras, same 64
  frames): R-158 PSNR 22.83 / SSIM 0.803 vs R-101 23.55 / 0.849 (−0.72 dB, −0.046); R-158 used 1,013 frames, R-101 1,159.
  Not measured: tape, a person's fixture check, LPIPS, a held-out split.
- **Verdict:** **inconclusive** for D-105. `--auto` ran end to end on this PC without a crash (first time) and took
  99.4 vs 148.2 min (R-101), with the same height and a closed room, but the room shape (4 walls instead of the L) and
  the fixtures (8 vs 11) are worse. Render score (R-160): 0.72 dB / 0.046 SSIM lower on its own training views.
  R-159 checks whether the layout code (R-147 rule) or the model causes the shape. D-105 outcome (D-115) waits for R-159; deadline 2026-12-02 12:00, otherwise v9.

### R-159 · 2026-11-30 · scan #6 layout only on R-158's model, with and without the R-147 free-standing rule
- **Who / machine:** agent (opus, geometry) for Umair, started by the orchestrator · this PC (Ubuntu, RTX 4000 Ada), **GPU** (not CPU as planned: layout.py hard-codes CUDA, `layout.py:52`), one process at a time next to R-158's semantics
- **Branch / commit:** agent worktree, `exp/r159-layout-lshape` from `feature/server-auto` @ 4ac8a3f (layout.py = f811c0f); fix committed as 4ff52d4 (pushed, no PR, not merged)
- **Dataset:** scan #6, R-158's `work_auto2_sfm/gs_auto2/splat.ply` (read only); outputs in new folders `gs_auto2/layout_r159_*` (R-158's own `layout/` untouched)
- **Command(s):** `~/.local/bin/micromamba run -n bs-ns python -u -W ignore <layout.py> --ply <M>/splat.ply --work <S> --out
  <M>/layout_r159_<v> --raised_max 1.5 --infer_gap 6 --debug` (run_full.sh:114 + `--debug`): (a) current code on
  `gs_auto2` → `layout_r159_current` 20:59:11 – 21:00:46; (b) `git show f811c0f^:src/arcore3dgs/layout.py` (no R-147 rule)
  on `gs_auto2` → `layout_r159_pre147` 21:01:08 – 21:02:44; (c) current on `gs_r071g6` → `layout_r159_current` 21:02:44 –
  21:04:41; cluster dumps 21:05:25 – 21:07:20 (scratch); fix v1 → `layout_r159_fix` on both (21:08:12 – 21:11:30); fix v2
  (committed) → `layout_r159_fix2` on `gs_r071g6` 21:12:02 – 21:13:40 and `gs_auto2` 21:13:47 – 21:15:12; then the fix vs
  current code on 7 more models of this PC into the agent's scratchpad (`r159/reg_*`, `cur_*`). GPU total peak 5,751 MiB.
- **Goal:** find why R-158's layout is a 2.61 × 4.01 m rectangle with 4 walls when R-101 has the L-shape with 7 walls (R-158 error 2); feeds D-105 / D-115.
- **Start → end:** 2026-11-30 20:59:11 → 21:33:05 (layout runs 1.4 – 2.9 min each); exit 0 for every run.
- **Errors during the run:**
  1. 20:59 — the plan said CPU only, but layout.py cannot run on the CPU (CUDA hard-coded, gsplat) → ran on the GPU next to
     R-158's sem2d (+~0.4 GB), one process at a time (resolved: deviation noted).
  2. 21:11 — fix v1 broke R-101's model (4 walls): a 9.65 m phantom formed only in the merge step → check repeated after
     merging (fix v2) (resolved).
- **Result:** the R-147 rule drops nothing on either model: (b) is byte-identical to (a) and to R-158's stored layout (4 walls /
  4 corners, 2.614 × 4.012 m, closed, 3.042 m; checked by the orchestrator with `cmp`). (c) R-101's model with current code:
  7 / 6, closed, 3.047 m, spans 4.397 / 5.289 / 4.025 / 2.361 / 1.757 m (as stored). **Cause:** wall clustering joins plane
  patches by angle and offset only (`layout.py:191-199`) and takes the extent as the 2 – 98 % point percentile (`:211`), so
  small patches metres apart on one line become one long candidate. On R-158's splat an 8.16 m "phantom" of 5 regions
  (area 12,588 = 0.4 % of the strongest wall, largest gap 4.14 m, 39 % of its length covered) crosses the open floor of
  the L and, as a ≥ 2 m wall, makes the "outside" step (`:288-299`) drop the real L walls behind it. R-101's splat has
  phantoms too (9.64 m, gap 4.08 m), but they lie outside the room. Real walls on both models: coverage 1.00, gaps ≤ 0.14 m.
  **Fix 4ff52d4** (`drop_phantoms()`: drop a candidate with largest gap > 1.5 m AND area < 5 % of the strongest, before and
  after merging): R-158's model 6 walls / 6 corners, closed, 3.042 m, spans 4.383 / 5.271 / 4.012 / 2.363 m, walls 3.997 /
  5.233 / 4.380 / 1.708 / 2.256 / 0.903 m (R-101: 0.74 + 0.98 m with a jog where this has one 0.90 m wall); R-101's model
  byte-identical (checked). Other models: tape room `gs_r1112nr`, scan_001 `gs_umair`, scan_002 `gs_r1106lev` nothing
  dropped; scan_006 `gs_r1119b6` identical; scan_007 `gs_r1118` / scan_008 `gs_r1116w9` ≤ 2 mm change, still closed;
  scan_003 `gs_r1112lev` still not closed, one free wall end 3.69 → 4.33 m. Not tested: R-147's tape-room models (R-146,
  R-144, R-136, v9_e2e) and scan_009, which are on Tayyab's RTX 3070 PC; a long real wall that is both weakly seen and
  broken; the alcove with tape. R-158's stored layout and later stages (sem3d, mesh, plan) still use the 4-wall layout.
- **Verdict:** **kept** as the diagnosis: the different splat (`--auto` / DA3) exposes a layout weakness (phantom lines); the
  R-147 rule is not the cause. The fix stays on `exp/r159-layout-lshape` until Umair decides (D-115 question); before a
  merge Tayyab should run it on R-146 / R-144 on the RTX 3070 PC.

### R-160 · 2026-11-30 · scan #6 render score: R-158 (`--auto`) vs R-101 / R-059 on the same training views
- **Who / machine:** agent (sonnet) for Umair, started by the orchestrator · this PC (Ubuntu, RTX 4000 Ada); GPU free after R-158 (R-159 runs layout on the CPU)
- **Branch / commit:** agent worktree from `feature/server-auto` (eval code as on that branch)
- **Dataset:** scan #6; models `work_auto2_sfm/gs_auto2/splat.ply` (R-158), `work_r071g6_sfm/gs_r071g6/splat.ply` (R-101), R-059's if still on the PC; R-101's frame list `work_r071g6_sfm/offpath_test.txt` (116 frames)
- **Command(s):** from the agent worktree (`exp/r160-render-score` = `feature/server-auto`, `eval_offpath.py` unmodified), with
  `D=dataset/scan_006_1e457a214ce1`, `E=$D/work_auto2_sfm/eval_r160`, `M="r059=$D/work_r1119b6_sfm/gs_r1119b6/splat.ply
  r101=$D/work_r071g6_sfm/gs_r071g6/splat.ply r158=$D/work_auto2_sfm/gs_auto2/splat.ply"`:
  A `micromamba run -n bs-ns python -u -W ignore src/arcore3dgs/eval_offpath.py --work $D/work_r071g6_sfm --out $E/a_r101cams_116 --models $M`;
  B `--work $E/work_r101cams_shared64 --out $E/r101cams_shared64 --models $M`; C `--work $E/work_r158cams_shared64 --out
  $E/r158cams_shared64 --models $M`; D `--work $E/work_r158cams_own10th --out $E/r158cams_own10th --models r158=…`. Work
  folders B – D hold only symlinks (frames.json, images/, planes/) and a new `offpath_test.txt` (B / C: the 64 of R-101's
  116 frames that R-158 also selected; D: every 10th of R-158's frames.json, 102). Frame check `eval_r160/cmpframes.py`.
- **Goal:** the render score missing from R-158 (D-105 criterion); R-101: PSNR 23.55 / SSIM 0.8418 / sharpness 0.74 / flatness 0.65 cm
- **Start → end:** 2026-11-30 21:09:31 → 21:10:53 (A 21:09:31 – 21:09:50, 18.5 s, peak RAM 2.46 GB; B 21:10:01 – 21:10:13;
  C 21:10:13 – 21:10:27; D 21:10:45 – 21:10:53), GPU.
- **Errors during the run:** none (exit 0 ×4). Finding (wrong output for the protocol): R-101's protocol (R-101's
  cameras and photos) gives R-158 20.72 / 0.596, not a valid score: R-158's own SfM is in the same metric frame (648 shared
  frames: centres median 0.34 / max 0.80 cm, rotation median 0.12°, sim3 scale 1.000052) but not pixel-identical, its
  photos are undistorted with its own intrinsics (fx 1428.354 vs 1428.716, width 1893 vs 1892), and 52 of the 116 frames
  are not R-158 training frames. Cross-rendering the other way gives R-101 20.26 / 0.569 on R-158's cameras. `eval_offpath.py`
  has no alignment option. Resolved: each model scored on its own cameras and photos (B, C, D).
- **Result:** `work_auto2_sfm/eval_r160/` (`*/metrics.json`, contact sheets). Splats: R-059 2,038,998, R-101 2,041,167,
  R-158 2,163,891; 0 blocked views. A reproduces R-101's recorded values exactly (R-059 23.55 / 0.8419 / 0.74 / 0.64 cm,
  R-101 23.55 / 0.8418 / 0.74 / 0.65 cm). **Same 64 frames, own cameras:** R-101 23.55 / 0.8491 (B), **R-158 22.83 /
  0.8030** (C). Own every-10th: R-101 23.55 / 0.8418 (116), R-158 22.83 / 0.7963 (102). Sharpness / flatness not
  comparable across the two photo / plane sets (sharpness ≈ 0.75 with R-101's photos, ≈ 0.84 with R-158's, for every
  model; flatness 0.66 – 0.74 cm everywhere). Not measured: held-out split, LPIPS, pose-aligned cross-rendering, the
  cause of the lower fit (R-158 trained 36.5 min on 1,013 frames, R-101 50.7 min on 1,159; not tested).
- **Verdict:** **kept** as R-158's render score: on its own training views R-158 fits 0.72 dB PSNR and 0.046 SSIM worse
  than R-101 (R-059 = R-101). Lesson: R-101's render protocol compares only models from one SfM; models from different
  SfMs need own-camera scores or a held-out split.


### R-149 · 2026-11-30 · v3 GPU compression on real scans (first run of the new engine)
- **Who / machine:** Zaid (agent) · lab PC `gpu-lab-precision-3680` (Ubuntu, RTX 4000 Ada 20 GB, Umair's machine), reached over Tailscale + SSH from Zaid's Windows PC; code developed on Zaid's PC and copied to `~/zaid_compress` on the lab PC (Umair's repo checkouts are only read, never written).
- **Branch / commit:** `feat/splat-compress` @ cbef039 (uncommitted changes: only these records; the code was not changed during the run)
- **Dataset:** splats from Umair's scans on the lab PC, read only: `scan_003 .../gs_r061c1/splat.ply` (136 MB) and others as noted in the results
- **Command(s):** `python -m splat_compress.v3_gpu.compress_gpu <splat.ply> <out> --device cpu|cuda` and `python -m splat_compress.v3_gpu.evaluate <original> <compressed> --frames-json <work>/frames.json`, run with `~/micromamba/envs/bs-ns` (torch 2.1.2+cu121, gsplat 1.4.0) plus a venv `~/zaid_compress/venv` (`--system-site-packages`, pytest only)
- **Goal:** (1) tests pass on the lab PC with CUDA; (2) v3 defaults reproduce v1 (prune + SH 1) on a real splat; (3) CPU vs GPU time per stage; (4) first measured PSNR / SSIM of compressed vs original with `evaluate.py` (never run before); (5) find what breaks on a real GPU.
- **Start → end:** 2026-11-30, about 12:10 → 12:30 (clock of the lab PC); per-stage times in the result
- **Errors during the run:**
  1. setup — Tailscale SSH refused the login (`tailnet policy does not permit you to SSH to this node`); a Tailscale ACL rule for another user's machine is not allowed (`User in dst are only allowed from same user`) → workaround: Tailscale SSH switched off on the lab PC, normal SSH with the account password (no key installed on the lab PC, Umair did not want account changes) (resolved: yes, password still to be changed by Umair)
  2. setup — `bs-ns` has no pytest → cause: not part of the pipeline env → fix: own venv with `--system-site-packages`, `bs-ns` itself left unchanged (resolved: yes)
  3. evaluate — `subprocess.CalledProcessError: Command '['which', 'c++']' returned non-zero exit status 1` while gsplat built its CUDA code → cause: python of `bs-ns` was called directly, without `micromamba activate bs-ns` (its activate.d sets the compiler / CUDA paths) → fix: activate the env first (resolved: yes). Not a bug in the compression code.
  4. Not done: the `.spz` file was not decoded back for a quality number (Spark has `transcodeSpz` / `writeSpz`, no PLY writer found quickly); `.ksplat`: no converter (`create-ksplat.js`) on the lab PC.
- **Result:** one splat only: `scan_003_6de634cbb8b2/work_r061c1_sfm/gs_r061c1/splat.ply`, 550,379 splats, 136,495,585 bytes, SH degree 3. Outputs on the lab PC in `~/zaid_compress/out/` (not in git).
  - Tests: 14 passed, 1 skipped ("no CUDA" test, by design).
  - **v1 equivalence:** v3 defaults (prune opacity 0.05, SH 1) on cuda and on cpu give 521,582 splats and a PLY of 47,986,122 bytes that is **byte-identical** to the v1 `compress.py` output (`cmp`).
  - **Time:** prune 0.01 – 0.04 s and SH reduce < 0.01 s on either device (no GPU benefit). `vq_sh` (256-entry codebook, 20 iterations) **0.33 s on cuda, 2.65 s on cpu**, same error (MSE 0.000119); SH rest 18.8 MB raw → 0.53 MB if stored as codebook + indices (no output format stores that, so the PLY stays 48.0 MB).
  - **Quality** (`evaluate.py`, original vs compressed rendered with gsplat at the same 20 held-out views of `frames.json` (every 10th, half resolution); compression loss only, not accuracy against photos, measured on one room). Control original vs original: 120 dB cap, SSIM 1.0000.

    | Setting | Size | Smaller | PSNR mean / min (dB) | SSIM |
    |---|---|---|---|---|
    | prune 0 + normals kept (round trip) | 136.5 MB | 0.0% | 120 / 120 | 1.0000 |
    | prune 0.05, SH 3 | 123.1 MB | 9.8% | 67.86 / 65.01 | 1.0000 |
    | prune 0.05, SH 2 | 79.3 MB | 41.9% | 37.61 / 32.62 | 0.9898 |
    | prune 0.05, SH 1 (v1 default) | 48.0 MB | 64.8% | 32.89 / 28.08 | 0.9738 |
    | prune 0.05, SH 0 | 29.2 MB | 78.6% | 30.85 / 26.21 | 0.9621 |
    | SH 1, prune 0.2 | 42.8 MB | 68.7% | 32.63 / 28.10 | 0.9710 |
    | SH 1, drop lowest 10% by opacity x volume | 43.2 MB | 68.4% | 31.91 / 27.96 | 0.9658 |
    | SH 1, drop lowest 30% by opacity x volume | 33.6 MB | 75.4% | 28.96 / 26.68 | 0.9304 |
    | SH 1 + `vq_sh` 256 | 48.0 MB | 64.8% | 32.67 / 27.78 | 0.9724 |

  - **`.spz`** (existing `to_spz.mjs`, Spark encoder): from the SH 1 PLY **9.1 MB** (93.4% smaller than the input), from the SH 3 PLY **10.1 MB** (92.6%). So for `.spz` delivery SH reduction saves only 1 MB while costing the quality in the table; quality of the `.spz` files not measured. `.ksplat`: not measured.
- **Verdict:** kept as the first GPU measurement of v3; inconclusive for OD-1 (`.spz` vs `.ksplat`): needs the `.spz` quality number, `.ksplat` on the same scan, and a second scan. Nothing was decided (no D-entry).

### R-150 · 2026-11-30 · Significance pruning against opacity x volume pruning, same drop fractions (v3)
- **Who / machine:** Zaid (agent) · lab PC `gpu-lab-precision-3680` (Ubuntu, RTX 4000 Ada), code in `~/zaid_compress`, scan read from Umair's dataset (read only)
- **Branch / commit:** `feat/splat-compress` @ 891399a (uncommitted changes: no); re-run on 45d4042
- **Dataset:** `scan_003_6de634cbb8b2/work_r061c1_sfm/gs_r061c1/splat.ply` (550,379 splats, 136.5 MB, SH 3) and its `frames.json`
- **Command(s):** `python -m splat_compress.v3_gpu.compress_gpu <splat.ply> out/<name> --device cuda --set 'pipeline=["significance","sh_reduce"]' --set sh_reduce.sh_degree=3 --set sh_reduce.drop_normals=false --set significance.frames_json=<frames.json> --set significance.drop_fraction=<f>` against `--set 'pipeline=["prune","sh_reduce"]' --set prune.min_opacity=0 --set prune.importance_quantile=<f>`, f in 0.1 / 0.3 / 0.5 / 0.7; each scored with `evaluate.py` (20 held-out views, original vs compressed)
- **Goal:** does the render-based score (gradient of the rendered image sum w.r.t. each splat's opacity, 60 views) keep more quality than opacity x volume when the same number of splats is removed? Also: time of the new stage on the GPU, and its first correctness check (it was never run before).
- **Start → end:** 2026-11-30, about 13:00 - 13:25 (lab PC clock); stage time in the result
- **Errors during the run:** none (a fairness problem found and fixed during it: see the result)
- **Result:** `~/zaid_compress/out/` on the lab PC (not in git), scan #3 `gs_r061c1`, SH 3 and normals kept so only the pruning differs. `significance` stage: 60 views (`stride` 5 or `stride` 10 + `offset` 5 of `frames.json`, half resolution), **0.58 - 0.70 s** on the RTX 4000 Ada; scores p10 / p50 / p90 = 0.052 / 0.38 / 2.63, 2,010 splats never visible in the 60 views. Quality = `evaluate.py` against the original at the 20 held-out views (every 10th frame): compression loss only, not accuracy against photos.

  | Dropped | Splats | PLY MB | Significance, scoring views include the evaluation views (PSNR mean / min dB, SSIM) | **Significance, scoring views disjoint from the evaluation views** | Opacity x volume (same count) |
  |---|---|---|---|---|---|
  | 10% | 495,341 | 122.8 | 50.15 / 41.45, 0.9987 | **49.17 / 35.96, 0.9980** | 41.35 / 38.71, 0.9945 |
  | 30% | 385,265 | 95.5 | 36.66 / 32.55, 0.9831 | **36.37 / 29.86, 0.9819** | 31.36 / 29.09, 0.9542 |
  | 50% | 275,189 | 68.2 | 30.71 / 27.65, 0.9461 | **30.42 / 26.54, 0.9438** | 24.44 / 18.28, 0.8688 |
  | 70% | 165,114 | 40.9 | 26.64 / 23.58, 0.8814 | **26.36 / 23.22, 0.8775** | 13.82 / 8.12, 0.6331 |

  The first run scored on frames that evaluation also uses (stride 5 includes every 10th frame), which could flatter the result; the disjoint re-run (code change: `significance.offset`, commit 45d4042) lowers it by 0.3 - 1.0 dB and the gap to opacity x volume stays 5 - 13 dB. Evaluation still uses the capture's own camera path, and other viewpoints (the room seen from places the camera never went) were not tested; one scan only.
- **Verdict:** kept: the significance score is much better than opacity x volume at removing splats (the `importance_quantile` rule, v1-style pruning is not changed). Not yet combined with SH reduction or the `.spz` / `.sog` encoders (next run); no default changed, no decision made (the preset is Zaid's choice).

### R-151 · 2026-11-30 · `.spz` size and decoded quality after significance pruning, SH 3 and SH 1 (v3 + `spz_quality.py`)
- **Who / machine:** Zaid (agent) · lab PC `gpu-lab-precision-3680` (Ubuntu, RTX 4000 Ada), code in `~/zaid_compress`, scan and `to_spz.mjs` / Spark read from Umair's checkout (read only)
- **Branch / commit:** `feat/splat-compress` @ 55d21bd (uncommitted changes: no); `src/arcore3dgs/spz_quality.py` from the same tree
- **Dataset:** `scan_003_6de634cbb8b2/work_r061c1_sfm/gs_r061c1/splat.ply` (550,379 splats, 136.5 MB) and the work folder `work_r061c1_sfm`
- **Command(s):** `compress_gpu <splat.ply> out/<name> --device cuda --set 'pipeline=["significance","sh_reduce"]' --set significance.drop_fraction=<f> --set significance.stride=10 --set significance.offset=5 --set sh_reduce.sh_degree=<3|1> --set 'write.formats=["ply","spz"]' --set write.spz.script=<Umair checkout>/src/arcore3dgs/to_spz.mjs --set write.spz.cwd=<Umair checkout>/prototype/web-ui`, then `spz_quality.py --ply <original splat.ply> --spz out/<name>/splat.spz --work <work_sfm> --out out/<name>/spzq.json`; f in 0 / 0.2 / 0.3 / 0.4 / 0.5, SH 3 and SH 1
- **Goal:** the real delivered file: how small is the `.spz` and how far does its render drift from the ORIGINAL splat, as pruning and SH detail vary. Baseline: R-139 (`.spz` of the unpruned model, 92.3 % smaller, ~36 dB) and R-149 (`.spz` 9.1 / 10.1 MB).
- **Start → end:** 2026-11-30, about 13:45 - 14:05 (lab PC clock)
- **Errors during the run:** none
- **Result:** `.spz` made by the existing `to_spz.mjs` (Spark encoder, from the PLY that v3 writes), decoded by `spz_quality.py` and rendered against the ORIGINAL `splat.ply` at 87 held-out frames (every 10th): compression loss only, not accuracy against photos. Significance scoring used views disjoint from the held-out frames (`stride` 10, `offset` 5). Scan #3, 550,379 splats, 136.5 MB. The `f 0.0` rows already drop 2,338 splats that no scoring view sees.

  | SH | Dropped | Splats | `.spz` MB | Smaller | PSNR mean / min (dB) | SSIM |
  |---|---|---|---|---|---|---|
  | 3 | 0 % | 548,041 | 10.6 | 92.2 % | 36.95 / 34.65 | 0.9860 |
  | 3 | 20 % | 440,303 | 8.5 | 93.8 % | 35.89 / 33.66 | 0.9814 |
  | 3 | 30 % | 385,265 | 7.4 | 94.6 % | 34.42 / 32.35 | 0.9731 |
  | 3 | 40 % | 330,227 | 6.3 | 95.4 % | 32.54 / 30.67 | 0.9593 |
  | 3 | 50 % | 275,189 | 5.2 | 96.2 % | 30.72 / 28.99 | 0.9410 |
  | 1 | 0 % | 548,041 | 9.5 | 93.0 % | 33.94 / 29.70 | 0.9749 |
  | 1 | 20 % | 440,303 | 7.6 | 94.4 % | 33.34 / 29.42 | 0.9702 |
  | 1 | 30 % | 385,265 | 6.6 | 95.1 % | 32.49 / 28.94 | 0.9621 |
  | 1 | 40 % | 330,227 | 5.7 | 95.8 % | 31.29 / 28.17 | 0.9489 |
  | 1 | 50 % | 275,189 | 4.7 | 96.5 % | 29.97 / 27.22 | 0.9314 |

  Reading: `.spz` size is roughly proportional to the splat count (about 19 - 20 kB per 1,000 splats at SH 3, 17 at SH 1). Cutting SH to 1 costs about 3 dB for 1 MB, while pruning 20 % with SH 3 saves 2.1 MB for 1.06 dB: SH 3 + pruning is better than SH 1 at the same size (SH 3, 20 % dropped: 8.5 MB, 35.89 dB vs SH 1, 0 % dropped: 9.5 MB, 33.94 dB; SH 3 30 % dropped 7.4 MB 34.42 dB vs SH 1 20 % dropped 7.6 MB 33.34 dB). The unpruned SH 3 row (10.6 MB, 36.95 dB) agrees with R-139's `.spz` numbers on other models (about 36 dB). The cost of any pruning here is real (-1 dB at 20 %, -2.5 dB at 30 %): how much detail may go is Zaid's choice. `.sog`: not measured (converter not installed on the lab PC); browser load time: not measured yet.
- **Verdict:** kept as the first size / quality curve of the delivered `.spz` with the new pruning stage; one scan, one camera path. No default changed and no decision made (OD-1 and the preset stay open).

### R-152 · 2026-11-30 · `.sog` against `.spz` and PLY: size, picture quality and depth difference in mm (v3 + splat-transform)
- **Who / machine:** Zaid (agent) · lab PC `gpu-lab-precision-3680` (Ubuntu, RTX 4000 Ada); `@playcanvas/splat-transform` 3.12.0 installed in `~/zaid_compress/node` only (`npm install --ignore-scripts`, no sudo, 265 MB; Zaid approved the install; Umair's files untouched)
- **Branch / commit:** `feat/splat-compress` @ e9c068f (uncommitted changes: only these records)
- **Dataset:** the PLYs of R-151 (`out/d_sh3-f0.0`, `f0.2`, `f0.3`: significance-pruned, SH 3) from scan #3 `gs_r061c1`, original `splat.ply` (550,379 splats, 136.5 MB) as reference, `frames.json` for the views
- **Command(s):** per input `splat-transform -w -g 1 splat.ply splat.sog` (GPU adapter 1 = RTX 4000 Ada) and again with `--sh-color-error 2`; the R-151 `.spz` (Spark encoder) and each `.sog` decoded back with `splat-transform x.spz|x.sog x_dec.ply`; every PLY (pruned, decoded spz, decoded sog) scored with `evaluate.py` (original vs file, 20 held-out views, now with the depth difference in mm)
- **Goal:** (1) is `.sog` smaller than `.spz` and by how much; (2) how much picture quality and, above all, **how many mm does it move surfaces** (the measurement accuracy must not be lost: `.spz` and `.sog` both quantise); (3) how much of any loss comes from pruning and how much from the encoder; (4) conversion time with the GPU.
- **Start → end:** 2026-11-30, about 14:30 - 14:45 (lab PC clock)
- **Errors during the run:** none (see the process note in the result)
- **Result:** `~/zaid_compress/out/r152/` on the lab PC (not in git). Reference = the original `splat.ply` (550,379 splats); every row is a PLY rendered with gsplat at the same 20 held-out views as R-150 (compression loss only, not accuracy against photos; depth = rendered expected depth where both renders are solid, in the splat's units = metres in this pipeline). The scoring views of the significance stage are disjoint from these views.

  | Variant | Size | Convert (GPU) | PSNR mean / min (dB) | SSIM | Depth difference vs original: median / p95 / worst view p95 (mm) | Median depth, % |
  |---|---|---|---|---|---|---|
  | PLY, 0 % pruned (control; only the 2,338 never-seen splats gone) | 129.3 MB | - | 111.6 / 52.5 | 1.0000 | 0.00 / 0.0 / 0.0 | 0.000 |
  | `.spz` (Spark), 0 % | 10.6 MB | - | 35.93 / 33.24 | 0.9840 | 0.51 / 3.70 / 8.38 | 0.017 |
  | `.sog` default (`--sh-color-error` 5), 0 % | **6.9 MB** | 1.96 s | **37.72 / 34.42** | 0.9858 | 0.67 / 5.58 / 18.81 | 0.024 |
  | `.sog` `--sh-color-error 2`, 0 % | 12.3 MB | 6.74 s | 46.52 / 44.56 | 0.9971 | 0.67 / 5.58 / 18.81 | 0.024 |
  | PLY, 20 % pruned | 103.9 MB | - | 40.98 / 32.28 | 0.9925 | 0.00 / 3.54 / 22.48 | 0.000 |
  | `.spz`, 20 % | 8.5 MB | - | 34.35 / 31.26 | 0.9764 | 0.59 / 6.23 / 23.88 | 0.020 |
  | `.sog` default, 20 % | **5.5 MB** | 1.74 s | 35.51 / 31.34 | 0.9776 | 0.81 / 8.48 / 28.51 | 0.030 |
  | `.sog` `--sh-color-error 2`, 20 % | 10.8 MB | 5.95 s | 39.67 / 32.22 | 0.9898 | 0.81 / 8.48 / 28.51 | 0.030 |
  | PLY, 30 % pruned | 90.9 MB | - | 36.37 / 29.86 | 0.9819 | 0.01 / 9.99 / 42.67 | 0.000 |
  | `.spz`, 30 % | 7.4 MB | - | 32.84 / 29.33 | 0.9660 | 0.70 / 11.28 / 43.54 | 0.024 |
  | `.sog` default, 30 % | **4.8 MB** | 1.49 s | 33.72 / 29.38 | 0.9674 | 1.00 / 13.68 / 46.02 | 0.038 |
  | `.sog` `--sh-color-error 2`, 30 % | 9.4 MB | 5.55 s | 35.92 / 29.81 | 0.9793 | 1.00 / 13.68 / 46.02 | 0.038 |

  Reading (one scan, 20 views):
  - **Size:** `.sog` default is 35 % smaller than `.spz` at every pruning level (6.9 vs 10.6, 5.5 vs 8.5, 4.8 vs 7.4 MB), 95 % smaller than the PLY at 0 % pruning and 96.5 % at 30 %. It is the colour palette that drives it: tightening it (`--sh-color-error 2`) makes `.sog` larger than `.spz` (12.3 MB) and lifts PSNR to 46.5 dB, so there is a size / colour-detail dial.
  - **Picture:** at 0 % pruning `.sog` default is 1.8 dB better than `.spz` (37.72 vs 35.93 dB); at 20 / 30 % pruning it is 1.2 / 0.9 dB better, because the PLY loss from pruning is what both inherit.
  - **Geometry (measurement guard):** positions are quantised by both formats and move surfaces by about half a millimetre at the median (`.spz` 0.51, `.sog` 0.67 mm, 0.02 - 0.04 % of the depth), p95 3.7 vs 5.6 mm; the worst single view's p95 is 8.4 mm (`.spz`) and 18.8 mm (`.sog`). The depth difference does not depend on the colour palette setting (the same 0.67 / 5.58 / 18.81 for both `.sog` settings). **Pruning, not the encoder, is what moves surfaces more:** the pruned PLY alone (no quantisation) has p95 3.5 mm at 20 % and 10.0 mm at 30 %, worst view p95 22.5 and 42.7 mm. The median stays near 0 because most pixels are untouched; the p95 outliers are at depth edges and thin structures, not checked pixel by pixel. For orientation only: 1 % of a 4 m wall is 40 mm.
  - **What this does not cover:** the measurements in `scan.json` (wall lengths, areas, fixtures) are computed from the original model before compression and are not changed by it; only the viewer's click-to-measure sees the compressed splats. Not measured: `.sog` loading and decoding in the browser (Spark decodes WebP in the browser, which may cost time that the download saves), a phone, a second scan, viewpoints off the camera path.
  - Process note: one stray `evaluate` call on a not-yet-decoded file ran inside the script and its output was discarded; it did not affect any row.
- **Verdict:** kept: `.sog` default is the smallest and sharpest delivered format measured so far, at sub-millimetre median depth change, but its worst-view depth outliers (18.8 mm unpruned) are larger than `.spz`'s (8.4 mm) and pruning beyond about 20 % moves surfaces more than either encoder. Nothing is decided: OD-1 (format) and the preset (pruning fraction, palette setting) are Zaid's; the browser load time must be measured first.

### R-153 · 2026-11-30 · Big-scan stress test of the v3 stages and the new sweep (scan_008, 621 MB)
- **Who / machine:** Zaid (agent) · lab PC `gpu-lab-precision-3680` (Ubuntu, RTX 4000 Ada 20 GB); code in `~/zaid_compress`, scan read from Umair's dataset (read only)
- **Branch / commit:** `feat/splat-compress` @ 50e3f49 (first sweep), 5325a04 + the `exclude_eval_views` commit (second sweep)
- **Dataset:** `scan_008_7b486c855ed6/work_r1116w9_sfm/gs_r1116w9/splat.ply` (621,548,122 bytes, 2,506,236 splats, SH 3) and the `frames.json` of `work_r1116w9_sfm` (1,118 frames)
- **Command(s):** `~/zaid_compress/sweep.sh <name> scan_008_7b486c855ed6 work_r1116w9_sfm gs_r1116w9 <--set ...>` = `python -m splat_compress.v3_gpu.sweep <splat.ply> out/<name> --frames-json <frames.json> --device cuda` with `write.sog.bin` = splat-transform in `~/zaid_compress/node`, `write.sog.gpu=1`, `write.spz.*` = Umair's `to_spz.mjs`. Run A (`r153_scan008`): `significance.stride=10 offset=5 max_views=60`. Run B (`r153b_scan008_allviews`): `significance.stride=1 max_views=0 exclude_eval_views=true` (every frame that is not an evaluation view). Fractions 0 / 0.1 / 0.2 / 0.3 x PLY, `.spz` (Spark encoder), `.sog` (default palette).
- **Goal:** do `significance`, `evaluate.Reference`, the PLY writer and both encoders work on a 621 MB model inside 20 GB; time and peak memory; first size / quality / depth table on a big scan (before this only scan #3, 136 MB: R-149 - R-152).
- **Start → end:** 2026-11-30 about 13:10 → 13:16 (lab PC clock); run A 72 s wall (`/usr/bin/time`), run B about 1.5 min (rows written 13:14:17 - 13:15:24; its console log was lost, see error 2)
- **Errors during the run:**
  1. 13:10 launcher script — `micromamba.sh: No such file` and `micromamba: command not found` (my script sourced a path that does not exist on the lab PC) → cause: the `labrun.ps1` wrapper had already activated `bs-ns`, so python and gsplat were found anyway and the run was not affected → fix: later scripts do not source it (resolved: yes)
  2. 13:13 run B — I redirected the script's output to `/dev/null`, so its console log (significance time) was lost; the rows and `results.tsv` were written normally → the all-views significance time is taken from the bundle runs of R-154 (6.2 s for 1,098 views) (resolved: yes, lesson: always log to a file)
  3. 13:12 run A result — **found a problem in the stage's default recipe on a big scan**, not a crash: scoring over 60 of the 112 candidate views left holes (see result) → fix: `significance.exclude_eval_views` + `stride 1` (commit "significance can score every non-held-out view"), run B (resolved: yes)
- **Result:** `~/zaid_compress/out/r153_scan008/` and `.../r153b_scan008_allviews/` on the lab PC (not in git). Reference = the original `splat.ply`, 20 held-out views (every 10th frame, half resolution), compression loss only, not accuracy against photos. Cost: peak GPU memory 2.9 GB (torch, whole sweep incl. both encoders' decode and 12 evaluations; limit 20 GB), peak host memory 2.8 GB, `Reference` of the original 2.1 s, `.spz` encode 5.0 - 7.1 s, `.sog` encode (GPU palette) 3.6 - 4.7 s, whole run A 72 s. Nothing had to be chunked or scaled down at 2.5 M splats.

  | Dropped | Encoder | Splats | Size MB | PSNR mean / min dB, **A: 60 scoring views** | PSNR mean / min dB, **B: all 1,098 views** | Depth median / worst-view p95 mm, A | Depth median / worst-view p95 mm, B |
  |---|---|---|---|---|---|---|---|
  | 0 % | PLY | 2,441,441 (A) / 2,505,576 (B) | 605 / 621 | 82.18 / 25.34 | **120.00 / 120.00** | 0.00 / 28.7 | 0.00 / 0.0 |
  | 0 % | `.spz` | same | 46.2 / 47.4 | 33.37 / 25.26 | 34.82 / 33.06 | 0.16 / 29.3 | 0.15 / 4.1 |
  | 0 % | `.sog` | same | 29.1 / 30.2 | 34.64 / 25.03 | **36.54 / 34.05** | 0.33 / 30.4 | 0.32 / 6.4 |
  | 10 % | PLY | 2,255,612 | 559 | 40.75 / 18.05 | 42.42 / 31.36 | 0.00 / 48.8 | 0.00 / 5.5 |
  | 10 % | `.sog` | 2,255,612 | 27.1 / 26.9 | 32.05 / 18.15 | 34.50 / 29.98 | 0.36 / 50.0 | 0.35 / 8.3 |
  | 20 % | PLY | 2,004,989 | 497 | 32.82 / 16.19 | 35.09 / 26.30 | 0.03 / 66.0 | 0.05 / 14.4 |
  | 20 % | `.sog` | 2,004,989 | 24.1 | 29.86 / 16.32 | 31.88 / 25.89 | 0.44 / 66.0 | 0.45 / 14.9 |
  | 30 % | PLY | 1,754,365 | 435 | 28.88 / 15.19 | 30.92 / 23.58 | 0.22 / 70.2 | 0.33 / 24.6 |
  | 30 % | `.sog` | 1,754,365 | 21.1 | 27.60 / 15.15 | 29.31 / 23.42 | 0.64 / 70.5 | 0.72 / 24.6 |

  (`.spz` rows for 10 - 30 % in the lab files: 42.6 / 37.8 / 33.0 MB; B: 33.41 / 31.21 / 28.99 dB.)
  - **Reading:** (1) **scoring over a thinned set of 60 views is not safe on a big scan**: with the "never seen in these views" splats dropped (64,795 splats = 2.6 %) the unpruned PLY already falls to 82 dB mean and 25 dB at its worst view, and the worst-view depth p95 is 29 mm; with every non-held-out view (1,098) only 660 splats are invisible and the unpruned PLY is exact (120 dB cap, 0 mm). At every row B is 1.4 - 2.5 dB better than A and the worst-view depth p95 is 3 - 9 times smaller (0 % PLY: 28.7 mm against 0). Cost of B: significance over 1,098 views takes 6.2 s on this scan (R-154), so there is no reason to thin the views. The 60-view default of R-150 / R-151 / R-152 (scan #3: 88 candidates, 60 used) therefore probably understated what pruning keeps; to be re-run (R-154). (2) `.sog` default is 35 % smaller than `.spz` and 1.7 dB sharper on this scan too (30.2 vs 47.4 MB, 36.54 vs 34.82 dB). (3) Pruning pays little here: 10 % dropped saves 3.3 MB of the `.sog` (30.2 → 26.9) and costs 2.0 dB (36.54 → 34.50); the `.sog`'s worst-view depth p95 grows from 6.4 mm (0 %) to 8.3 / 14.9 / 24.6 mm at 10 / 20 / 30 %.
  - **Not covered:** one camera path, 20 held-out views of 1,118; browser not involved here (R-155).
- **Verdict:** kept: the stages, `Reference` caching and both encoders run on a 621 MB model in about a minute and 3 GB of GPU memory. The 60-view significance setting is **rejected** for scans of this size (run A kept only as the evidence); `exclude_eval_views` + all views is the setting used from here on. No decision made (the preset is Zaid's).

### R-154 · 2026-11-30 · Matrix on four big scans: pruning fraction x encoder dials, and per-group web bundles
- **Who / machine:** Zaid (agent) · lab PC `gpu-lab-precision-3680` (Ubuntu, RTX 4000 Ada), code in `~/zaid_compress`, scans read from Umair's dataset (read only)
- **Branch / commit:** `feat/splat-compress` @ 3 commits after R-153 (`bundle.py`, `config.matrix.json`)
- **Dataset:** scan_003 `gs_r061c1` (550,379 splats, 136 MB), scan_006 `gs_r1119b6` (2,038,998 splats, 506 MB), scan_007 `gs_r1118` (1,840,851 splats, 457 MB), scan_008 `gs_r1116w9` (2,506,236 splats, 621 MB)
- **Command(s):** (a) bundles: `~/zaid_compress/bundle.sh b<scan>_<format>_f<drop> ... --set bundle.format=sog|spz|ply --set bundle.drop_fraction=0.0|0.1|0.2` = `python -m splat_compress.v3_gpu.bundle <splat.ply> <gs>/semantic_v10 out/<name> --frames-json <frames.json> --device cuda` with `significance.stride=1 max_views=0 exclude_eval_views=true` and `bundle.template` = Umair's existing bundle of that scan (for `scan.json` and `mesh.glb`); (b) matrix: `sweep.sh r154_s<N> ... --config src/splat_compress/v3_gpu/config.matrix.json` (fractions 0 / 0.1 / 0.2 / 0.3 x PLY, `.spz`, `.sog`, `.sog` with `--sh-color-error` 2 and 12, `-H 1`, `-H 0`, `--webp-effort 9`), `batch_r154.sh` on the lab PC
- **Goal:** (1) size / quality / depth difference per scan for the delivered formats and every dial, with significance scoring over all non-held-out views; (2) per-label-group bundles as the web viewer loads them (what `export_web.py` + `to_spz.mjs` make today) for the browser tests of R-155; (3) which dial is worth its cost.
- **Start → end:** (a) 2026-11-30 13:17 → 13:35 (lab PC clock, 17 bundles of 20 - 24 s each); (b) 13:36 → 13:49, wall per scan 2:57 (003), 5:50 (006), 5:12 (007), 7:03 (008)
- **Errors during the run:**
  1. 13:49 (found while reading the results) — `-H 1` and `-H 0` rows were the same size as the default `.sog` on all four scans and nearly the same quality → cause: `splat-transform` takes `-H` as an action that applies to the input file named before it; `writers.sog_command` put it before the input, where it does nothing → fix: moved after the input (commit "fix(compress): splat-transform -H is an action after the input file"), rows re-done in R-156; the `sog_H1` / `sog_H0` rows of this run are **invalid** and not used (resolved: yes)
  2. none else; no crash, no out-of-memory, no retry
- **Result:** `~/zaid_compress/out/r154_s{3,6,7,8}/` (`rows.jsonl`, `results.tsv`) and `out/b0*` (bundles) on the lab PC, not in git. Reference = the original `splat.ply`; 20 held-out views (every 10th frame, half resolution); compression loss only, not accuracy against photos. Significance scoring = every non-held-out frame (855 / 1,139 / 1,139 / 1,098 views): **4.4 / 7.0 / 7.5 / 6.2 s**. Peak GPU memory (torch) 1.0 / 2.5 / 2.3 / 3.0 GB, peak host memory 1.6 / 2.6 / 2.6 / 3.0 GB. Encode times: `.sog` default 1.5 - 1.7 s (003) to 3.5 - 4.9 s (008), `.spz` 1.3 - 1.8 s to 5.1 - 7.1 s, `.sog` `--sh-color-error 2` 5 - 35 s, `--webp-effort 9` 14 - 37 s.

  **(a) Per-group web bundles** (all label groups encoded separately, then joined and scored; the mesh.glb is not counted):

  | Scan | `.spz` (what `export_web.py` makes) MB / PSNR (min) / worst-view depth p95 mm | `.sog` 0 % pruned | `.sog` 10 % | `.sog` 20 % |
  |---|---|---|---|---|
  | 003 (549 k splats) | 10.6 / 35.93 (33.24) / 8.4 | **7.2** / 38.39 (35.14) / 17.6 | 6.5 / 37.90 / 20.7 | 5.8 / 36.34 / 27.0 |
  | 006 (2.04 M) | 38.0 / 34.38 (32.91) / 34.8 | **25.3** / 37.48 (33.48) / 36.6 | 22.8 / 36.17 / 49.1 | 20.3 / 33.46 / 75.1 |
  | 007 (1.84 M) | 36.4 / 33.99 (32.41) / 71.9 | **22.6** / 35.69 (33.11) / 51.3 | 20.6 / 34.99 / 55.9 | 18.3 / 33.33 / 103.0 |
  | 008 (2.51 M) | 46.9 / 34.82 (33.06) / 4.1 | **30.9** / 37.30 (34.64) / 4.4 | 27.8 / 35.18 / 6.3 | 24.8 / 32.23 / 14.8 |

  Per-group `.sog` is as small as the whole-file `.sog` (scan_008: 30.2 MB whole file, 30.9 MB in six groups) and slightly sharper. The `.spz` column is what the web viewer loads today (only the splats no training view sees are dropped).

  **(b) Matrix** (whole file, MB / PSNR mean dB / median depth change mm; PLY = pruning alone, `.sog` default = `--sh-color-error` 5):

  | Scan | Encoder | 0 % | 10 % | 20 % | 30 % |
  |---|---|---|---|---|---|
  | 003 | PLY (pruning only) | 136.3 / exact / 0.00 | 122.8 / 50.0 / 0.00 | 109.2 / 41.3 / 0.00 | 95.5 / 36.6 / 0.00 |
  | 003 | `.spz` | 10.7 / 35.9 / 0.51 | 9.6 / 35.6 / 0.53 | 8.5 / 34.5 / 0.58 | 7.4 / 33.0 / 0.68 |
  | 003 | `.sog` | 6.9 / 37.7 / 0.68 | 6.2 / 37.4 / 0.69 | 5.5 / 35.8 / 0.77 | 4.8 / 33.9 / 0.91 |
  | 003 | `.sog` error 2 | 12.3 / 46.5 / 0.68 | 11.5 / 44.3 | 10.7 / 40.0 | 9.6 / 36.1 |
  | 006 | PLY | 505.6 / exact | 455.1 / 43.6 | 404.5 / 36.0 | 354.0 / 31.5 |
  | 006 | `.spz` | 38.7 / 34.4 / 0.14 | 34.8 / 33.7 / 0.15 | 30.9 / 31.8 / 0.19 | 26.9 / 29.6 / 0.30 |
  | 006 | `.sog` | 24.4 / 36.6 / 0.28 | 22.0 / 35.5 / 0.29 | 19.5 / 33.0 / 0.34 | 17.1 / 30.3 / 0.45 |
  | 006 | `.sog` error 2 | 35.3 / 40.9 / 0.28 | 31.8 / 38.3 | 28.9 / 34.4 | 25.1 / 31.0 |
  | 007 | PLY | 456.2 / exact | 410.9 / 47.8 | 365.2 / 39.0 | 319.6 / 33.9 |
  | 007 | `.spz` | 36.7 / 34.0 / 0.20 | 33.2 / 33.6 / 0.21 | 29.5 / 32.2 / 0.28 | 25.8 / 30.4 / 0.43 |
  | 007 | `.sog` | 21.7 / 34.6 / 0.65 | 19.6 / 34.3 / 0.67 | 17.4 / 32.8 / 0.73 | 15.3 / 30.8 / 0.87 |
  | 007 | `.sog` error 2 | 33.8 / 38.2 / 0.65 | 31.4 / 37.2 | 28.9 / 34.8 | 26.6 / 32.0 |
  | 008 | PLY | 621.4 / exact | 559.4 / 42.4 | 497.2 / 35.1 | 435.1 / 30.9 |
  | 008 | `.spz` | 47.4 / 34.8 / 0.15 | 42.6 / 33.4 / 0.18 | 37.8 / 31.2 / 0.28 | 33.0 / 29.0 / 0.54 |
  | 008 | `.sog` | 30.2 / 36.5 / 0.32 | 26.9 / 34.6 / 0.35 | 24.1 / 31.9 / 0.45 | 21.1 / 29.3 / 0.72 |
  | 008 | `.sog` error 2 | 42.8 / 41.6 / 0.32 | 39.2 / 37.7 | 36.1 / 33.6 | 32.8 / 30.3 |

  `--sh-color-error 12`: 0.3 - 0.4 MB smaller than the default and 0.8 - 1.4 dB worse (not worth it). `--webp-effort 9`: 0.2 - 0.3 MB (about 1 %) smaller at 4 - 7 times the encode time (not worth it). (`-H` rows: invalid, see error 1.)
  - **Reading (4 scans, one camera path each, 20 held-out views):** (1) **`.sog` default is 35 - 41 % smaller than the `.spz`** the viewer loads today (6.9 vs 10.7, 24.4 vs 38.7, 21.7 vs 36.7, 30.2 vs 47.4 MB) and **0.6 - 2.2 dB sharper** (+1.8, +2.2, +0.6, +1.7 dB). (2) The median depth change is sub-millimetre for both (`.sog` 0.28 - 0.68 mm, `.spz` 0.14 - 0.51 mm; `.sog` about twice `.spz`); the worst-view p95 is large on scan_006 / scan_007 for **both** encoders and already for the current `.spz` (34.8 / 71.9 mm unpruned; PLY pruning alone 0 mm), so it is not new with `.sog`; its cause was not investigated (not measured). (3) **Pruning pays little on scans this size**: 10 % fewer splats = 10 % smaller files for 0.3 - 1.9 dB (`.sog`: -0.3 / -1.1 / -0.3 / -1.9 dB on 003 / 006 / 007 / 008), 20 % for 1.8 - 4.6 dB, and the worst-view depth change keeps growing (scan_008: 6.4 / 8.3 / 14.9 / 24.6 mm at 0 / 10 / 20 / 30 %). (4) The `--sh-color-error` dial is the cheap quality lever (error 2: +3.6 to +8.8 dB for +42 - 78 % size; the intermediate settings are R-156).
  - **Corrects R-150 / R-152 on one point:** those used 60 scoring views of scan #3 (88 candidates); the all-views scoring (R-153) changes the pruning rows slightly (scan #3, `.sog` 20 % pruned: 35.8 dB now, 35.51 dB in R-152). The ranking did not change.
  - **Not covered:** off-path viewpoints, a phone, photos as ground truth, any scan other than these four.
- **Verdict:** kept. `.sog` per label group is the smallest and sharpest bundle measured on every scan; pruning beyond 10 % is not worth its cost on these scans. Nothing decided: the preset (format, palette error, pruning fraction) is Zaid's (options in STATUS §7.10).

### R-155 · 2026-11-30 · Browser load time of the web viewer: original PLY vs `.spz` vs `.sog` bundles (cold cache, three link speeds); found that SOG v3 renders wrongly in the viewer
- **Who / machine:** Zaid (agent) · Zaid's Windows PC (no NVIDIA GPU: Intel integrated GPU, headless Chrome 1600 x 900, ANGLE D3D11); viewer built from this branch's `prototype/web-ui` (Next 16.3.4, Spark 2.3.1) in a git worktree outside the repo (`D:\FYP\compression_experiments\v3\viewer_wt`): `npm ci`, `next build`, `next start -H 127.0.0.1 -p 4173`; the bundles were made on the lab GPU (R-154) and **copied** (not linked) into that worktree's `public/scans/`
- **Branch / commit:** `feat/splat-compress` @ 2afce09 (viewer code), `scripts/viewer_loadtime.mjs`, `scripts/viewer_shots.mjs`, `scripts/throttle_proxy.mjs` as committed afterwards
- **Dataset:** scan_008 (`s8_spz_current` = Umair's existing bundle, `b008_spz_f00`, `b008_sog_f00` / `f01` / `f02` = `.sog` with 0 / 10 / 20 % pruning) and scan_003 (`b003_ply_f00` = the original splats as PLY per group, `b003_spz_f00`, `b003_sog_f00`, `b003_sog_f02`)
- **Command(s):** `node scripts/viewer_loadtime.mjs http://127.0.0.1:<port>/viewer/run-<bundle> <label> --reps 3 --net "<label>"` (cold Chrome profile per repetition; load = until the "Loading Gaussian splat scan" pill is gone, which is when every splat mesh is decoded; net = last splat-file byte; after-last-byte = load - net); ports 4173 (direct), 4174 / 4175 = `node scripts/throttle_proxy.mjs 4174 4173 50 40` / `... 4175 4173 10 40` (50 / 10 Mbit/s shared link, +40 ms); `node scripts/viewer_shots.mjs <dir> <bundles...>` for same-camera pictures
- **Goal:** load time of the original against the compressed files in a real browser, with the viewer that will ship (Zaid, 2026-11-30); does decoding `.sog` (WebP) in the browser cost what the download saves?
- **Start → end:** 2026-11-30 about 13:20 → 14:10 (the clocks of Zaid's PC and the lab PC agree)
- **Errors during the run:**
  1. first harness version: `loaded=false` after 240 s, 0 splat files seen → cause: Spark downloads the splat files inside a Web Worker and the page's DevTools Network domain does not report worker requests (and `--timeout` per repetition hid it for 4 minutes) → fix: the harness attaches to worker targets (`Target.setAutoAttach`) and reads Chrome's own request timestamps (resolved: yes)
  2. new bundle folders returned the 404 page (`Unexpected token '<'` when the viewer read `scan.json`) → cause: `next start` does not see files added to `public/` after it started → fix: restart the server after copying bundles (resolved: yes; the first throttled matrix collected only failures and was stopped)
  3. throttling by Chrome's network emulation: the 50 Mbit/s run hung for 19 minutes → cause: the emulation does not reach the Spark worker and my attach code left the worker waiting for the debugger → fix: throttle outside Chrome with `scripts/throttle_proxy.mjs`; its first version corrupted bodies (`ERR_CONTENT_LENGTH_MISMATCH`: chunk timers with sub-millisecond differences fired out of order) → fixed with a promise chain (resolved: yes)
  4. process clean-up: I tried `taskkill /IM chrome.exe` to remove test browsers; the permission system refused (it would also have closed Zaid's own Chrome windows) and nothing was killed; later a clean-up filter matched shells whose command line contained "throttle_proxy": only my own shells and proxies were stopped, the viewer server and Zaid's browser were not touched. Since then test processes are stopped only by their own PID (resolved: yes, lesson)
  5. **picture check (found after the timing runs):** the `.sog` bundles render **wrongly** in the viewer: long needles on the door, 23.9 dB against the PLY screenshot at the same camera (`.spz` 38.5 dB) → cause: Spark 2.3.1 does not decode SOG **v3**, the version `splat-transform` writes by default; `--sog-version 2` renders correctly (39.5 dB, see R-157) → every `.sog` number of R-152 – R-156 was measured by decoding with splat-transform, which reads v3 correctly, so the size and quality tables are right for the files but **those files do not display correctly in the viewer**; the `.sog` rows below are valid as load-time of a file of that size and decode work, not as a display check (resolved: yes, R-157)
- **Result:** logs `D:\FYP\compression_experiments\v3\browser_r155.log` (unthrottled) and `browser_r155_throttled.log` (not in git); screenshots `shots2/` (not in git). Cold cache, 3 repetitions (10 Mbit/s: 2), **median load seconds** (min - max); the bundle size is the splat files only (the viewer also loads `mesh.glb`, 8 MB, on demand, and the viewer's own JavaScript: the 7.2 MB bundle needs 1.2 s of transfer at 50 Mbit/s but loads in 3.6 s, so about 2 s of the load is fixed):

  | Bundle | MB | Unthrottled | 50 Mbit/s | 10 Mbit/s |
  |---|---|---|---|---|
  | 003 original PLY | 136.3 | 2.04 (1.90 - 2.28) | 25.35 (25.34 - 25.62) | 111.6 (111.4 - 111.6) |
  | 003 `.spz` | 10.6 | 1.82 (1.69 - 1.98) | 3.76 (3.75 - 3.98) | 11.04 (10.96 - 11.04) |
  | 003 `.sog` v3 (0 % pruned) | 7.2 | 2.03 (1.75 - 2.08) | 3.63 (3.50 - 3.94) | 8.36 (8.35 - 8.36) |
  | 003 `.sog` v3 (20 % pruned) | 5.8 | 1.66 (1.64 - 1.90) | - | - |
  | 008 current `.spz` bundle (Umair's) | 46.9 | 3.06 (2.31 - 3.10) | 9.48 (9.48 - 9.58) | 40.19 (40.07 - 40.19) |
  | 008 `.spz` (v3 engine, same content) | 46.9 | 2.93 (2.87 - 3.20) | - | - |
  | 008 `.sog` v3 (0 % pruned) | 30.9 | 2.92 (2.80 - 3.21) | 7.81 (7.75 - 8.02) | 28.04 (27.95 - 28.04) |
  | 008 `.sog` v3 (10 % pruned) | 27.8 | 2.86 (2.50 - 2.86) | - | - |
  | 008 `.sog` v3 (20 % pruned) | 24.8 | 2.48 (2.38 - 2.81) | 6.59 (6.57 - 6.60) | 22.90 (22.81 - 22.90) |

  Time after the last byte (decode, upload, first frame; unthrottled): `.spz` 0.5 - 0.95 s, `.sog` 0.3 - 1.5 s (scan_008: 1.48 s `.sog` against 0.95 s `.spz`: WebP decoding of 2.5 M splats costs about 0.5 s more than `.spz`); with a slow link the decode overlaps the download and shows 0.1 - 1.0 s after the last byte for both.
  - **Reading:** (1) on this PC and a fast link every format loads in 1.7 - 3.1 s, even the 136 MB original PLY (2.0 s from localhost): the time is dominated by work that does not depend on the format (JavaScript, WebGL set-up, sorting), so **compression does not change load time on a fast link**; the 0.5 s of extra `.sog` decode is below the spread of this PC (up to 0.8 s between repetitions of `s8_spz_current`, measured while other work ran). (2) **On a slower link the size is the load time**: scan_003 original PLY 25 s at 50 Mbit/s and 112 s at 10 Mbit/s against 3.8 s / 11.0 s for `.spz` (about 7 - 10 times faster); `.sog` is another 0.1 s / 2.7 s faster than `.spz` on scan_003 (-24 % at 10 Mbit/s) and **1.7 s / 12.2 s faster on scan_008** (-18 % at 50, -30 % at 10 Mbit/s); 20 % pruning gives a further 1.2 s / 5.1 s. These follow the byte counts (the browser spends about 0.5 s more on the WebP decode). (3) Not measured: a phone (CPU and GPU decode, memory), the mesh and the plan view in the load, a real mobile network (the proxy is a fixed-rate link with a fixed 40 ms), frame times on a discrete GPU (this PC has none; R-143 has the 3070 numbers for `.spz`).
  - **Pictures:** `.ply` and `.spz` look the same at the default camera (screenshot difference 38.5 dB, 36.6 dB from above); `.sog` v3 is visibly wrong (error 5 above); SOG v2: R-157.
- **Verdict:** kept for what it measures: the timing method and the `.ply` / `.spz` rows are valid; the `.sog` rows are load-time of a v3 file that the viewer renders wrongly and are replaced by R-157. The finding that Spark 2.3.1 cannot display the default SOG v3 is the important result of this run. Nothing decided.

### R-156 · 2026-11-30 · `.sog` dials after the `-H` fix: palette error 3 / 4 and SH bands 2 / 1 / 0, four big scans
- **Who / machine:** Zaid (agent) · lab PC `gpu-lab-precision-3680` (RTX 4000 Ada), code in `~/zaid_compress`, scans read only
- **Branch / commit:** `feat/splat-compress` (commit "fix(compress): splat-transform -H is an action after the input file")
- **Dataset:** scan_003 `gs_r061c1`, scan_006 `gs_r1119b6`, scan_007 `gs_r1118`, scan_008 `gs_r1116w9` (as R-154)
- **Command(s):** `~/zaid_compress/sweep.sh r156_s<N> <scan> <work> <gs> --config src/splat_compress/v3_gpu/config.dials.json` (fractions 0 / 0.1 x `.sog` default, `--sh-color-error` 3 and 4, `-H` 2 / 1 / 0), `batch_r156.sh`
- **Goal:** R-154 found that `-H` had no effect (it was placed before the input file); after the fix, how much do SH bands cost / save in the `.sog`, and is there a palette error between 2 (R-154: +5 dB, +40 % size) and 5 (default) that is a better trade.
- **Start → end:** 2026-11-30 13:50 → 13:55 (lab PC clock; about 1 - 2 min per scan)
- **Errors during the run:** none
- **Result:** `~/zaid_compress/out/r156_s{3,6,7,8}/` on the lab PC (not in git), same reference and views as R-154 (compression loss only; 20 held-out views). Cells: MB / PSNR mean dB.

  | Scan | `.sog` default (error 5) | error 4 | error 3 | `-H 2` | `-H 1` | `-H 0` (colour only) |
  |---|---|---|---|---|---|---|
  | 003, 0 % pruned | 6.9 / 37.7 | 7.1 / 40.4 | **8.1 / 43.7** | 6.7 / 34.2 | 6.8 / 32.4 | 6.4 / 30.8 |
  | 006, 0 % | 24.4 / 36.5 | 25.0 / 38.0 | **26.3 / 39.5** | 24.2 / 34.1 | 24.4 / 32.2 | 23.1 / 30.9 |
  | 007, 0 % | 21.7 / 34.6 | 22.6 / 36.0 | **25.4 / 37.5** | 21.3 / 32.1 | 21.5 / 30.6 | 20.3 / 29.4 |
  | 008, 0 % | 30.2 / 36.5 | 31.0 / 38.3 | **32.7 / 40.1** | 30.0 / 34.9 | 30.3 / 33.3 | 28.6 / 32.0 |
  | 003, 10 % pruned | 6.2 / 37.2 | 6.4 / 39.8 | 7.4 / 42.4 | 6.1 / 34.0 | 6.1 / 32.2 | 5.8 / 30.7 |
  | 006, 10 % | 22.0 / 35.4 | 22.5 / 36.6 | 23.7 / 37.6 | 21.8 / 33.4 | 22.0 / 31.8 | 20.8 / 30.6 |
  | 007, 10 % | 19.6 / 34.2 | 20.4 / 35.4 | 23.0 / 36.6 | 19.3 / 31.8 | 19.4 / 30.3 | 18.3 / 29.2 |
  | 008, 10 % | 27.0 / 34.5 | 27.6 / 35.8 | 29.3 / 36.9 | 26.8 / 33.3 | 27.0 / 32.1 | 25.5 / 31.0 |

  Depth change (median / worst-view p95) is the same for every encoder setting of a scan and pruning level (the palette and the SH bands do not move surfaces): scan_008 0.32 / 6.4 mm at 0 %, 0.35 / 8.3 mm at 10 %. Encode time of error 3 and 4: 1.2 - 9 s.
  - **Reading:** (1) **cutting SH bands is a bad trade**: `-H 2` saves 0.1 - 0.4 MB (1 - 3 %) for 2.4 - 3.5 dB, `-H 0` saves 0.8 - 1.5 MB (3 - 7 %) for 5 - 6.9 dB (`-H 1` is even 0.1 MB larger than the default on scan_008: the palette codes fewer bands with a different size); the SH palette of the `.sog` is already small (1.6 MB of 30 on scan_008). Keep SH 3. (2) **`--sh-color-error 3` is the best lever**: +2.9 to +6.0 dB for +1.9 to +3.7 MB (+8 % to +17 % size). (3) It is also a better use of bytes than pruning: **error 3 with 10 % pruned is smaller than the default unpruned file and sharper** on 006 (23.7 vs 24.4 MB, 37.6 vs 36.5 dB) and 008 (29.3 vs 30.2 MB, 36.9 vs 36.5 dB); on 003 and 007 it is 7 % and 6 % larger (7.4 vs 6.9 MB, 23.0 vs 21.7 MB) and 4.7 and 2.0 dB sharper. The cost is the depth change from pruning (worst-view p95 from 6.4 to 8.3 mm on scan_008, 45.9 to 61.3 mm on scan_006).
  - **Not covered:** the same four scans, one path each; no browser involved.
- **Verdict:** kept: SH stays at 3. Options for the preset: "default error 5, 0 - 10 % pruned" (smallest), "error 3, 10 % pruned" (about the same size as the default unpruned, 0.4 - 1.1 dB sharper on 006 / 008, and 6 - 7 % larger but 2 - 4.7 dB sharper on 003 / 007), "error 2, 0 %" (+42 - 78 % size, +3.6 - 8.8 dB). No decision made.

### R-157 · 2026-11-30 · SOG v2 for Spark 2.3.1: bundles, matrix and browser re-run (scans 003, 007, 008; matrix also 006)
- **Who / machine:** Zaid (agent) · lab PC `gpu-lab-precision-3680` (bundles, matrix; RTX 4000 Ada) and Zaid's Windows PC (browser, headless Chrome, Intel integrated GPU, viewer as in R-155)
- **Branch / commit:** `feat/splat-compress` (commit "fix(compress): .sog is written as SOG v2 by default (Spark 2.3.1 renders v3 files wrongly)"; `write.sog.sog_version` setting, default 2)
- **Dataset:** scan_003 `gs_r061c1`, scan_006 `gs_r1119b6`, scan_007 `gs_r1118`, scan_008 `gs_r1116w9` (matrix); bundles and browser: 003, 007, 008
- **Command(s):** `sweep.sh r157_s<N> ... --config src/splat_compress/v3_gpu/config.v2.json` (0 / 10 / 20 % x PLY, `.spz`, `.sog` v2 error 5 / 3 / 2, `.sog` v3 for comparison); `bundle.sh b<scan>_v2_sog[3]_f<drop> ...` (new default `write.sog.sog_version=2`; `sog3` = `--set write.sog.sh_color_error=3`), `batch_r157.sh`; then `scripts/viewer_shots.mjs`, `scripts/viewer_loadtime.mjs` and `scripts/throttle_proxy.mjs` as in R-155
- **Goal:** the `.sog` the viewer can display: size, quality and depth change of SOG v2 against v3 and `.spz`; same-camera pictures; load time at three link speeds.
- **Start → end:** 2026-11-30 about 14:10 → 14:55 (bundles 14:12 - 14:16, matrix 14:16 - 14:25 lab clock; browser on Zaid's PC afterwards)
- **Errors during the run:** none
- **Result:** (compression loss = against the original `splat.ply`, 20 held-out views; one camera path per scan; not accuracy against photos)

  **(a) Matrix, SOG v2** (whole file, MB / PSNR mean dB; depth change median / worst-view p95 mm is the same for every `.sog` setting of a scan):

  | Scan | `.spz` 0 % | `.sog` v2 error 5, 0 % | 10 % | 20 % | `.sog` v2 error 3, 0 % | 10 % | `.sog` v2 error 2, 0 % | v3 error 5, 0 % |
  |---|---|---|---|---|---|---|---|---|
  | 003 | 10.7 / 35.9 | **7.1 / 37.7** | 6.4 / 37.4 | 5.7 / 35.8 | 8.3 / 43.7 | 7.7 / 42.4 | 9.9 / 45.3 | 6.9 / 37.7 |
  | 006 | 38.7 / 34.4 | **25.3 / 36.6** | 22.8 / 35.4 | 20.3 / 33.0 | 27.1 / 39.5 | 24.5 / 37.6 | 29.5 / 40.3 | 24.4 / 36.6 |
  | 007 | 36.7 / 34.0 | **22.3 / 34.5** | 20.2 / 34.2 | 17.9 / 32.8 | 26.0 / 37.5 | 23.6 / 36.6 | 26.4 / 37.6 | 21.7 / 34.5 |
  | 008 | 47.4 / 34.8 | **31.1 / 36.6** | 27.9 / 34.6 | 25.0 / 31.8 | 33.7 / 40.2 | 30.3 / 36.9 | 36.0 / 40.9 | 30.1 / 36.5 |

  Depth change (median / worst-view p95 mm), v2 against v3: 003 0.59 / 8.5 vs 0.68 / 16.7; 006 0.27 / 42.1 vs 0.28 / 45.9; 007 0.65 / 67.7 vs 0.65 / 68.9; 008 0.31 / 5.0 vs 0.32 / 6.4 (`.spz`: 0.51 / 8.4, 0.14 / 34.8, 0.20 / 71.9, 0.15 / 4.1). **v2 costs about 3 % more bytes than v3 (+0.2 - 1.0 MB) for the same picture quality and equal or smaller depth change.** `--sh-color-error 2` is smaller in v2 than in v3 (9.9 vs 12.3 MB on 003) because v2 caps the SH palette at 65,536 entries. v2 error 3: +2.9 to +6.0 dB for +7 - 17 % bytes (as in R-156).

  **(b) Per-group bundles, SOG v2** (merged decoded groups against the original, mesh.glb not counted):

  | Scan | bundle | MB | PSNR mean (min) dB | SSIM | depth median / worst-view p95 mm |
  |---|---|---|---|---|---|
  | 003 | `.sog` v2 error 5, 0 % | 7.4 | 38.53 (35.21) | 0.9873 | 0.57 / 15.2 |
  | 003 | error 5, 20 % pruned | 6.0 | 36.32 (33.43) | 0.9802 | 0.59 / 17.6 |
  | 003 | error 3, 10 % pruned | 7.9 | 42.53 (39.29) | 0.9939 | 0.54 / 9.8 |
  | 007 | `.sog` v2 error 5, 0 % | 23.4 | 35.65 (33.07) | 0.9810 | 0.32 / 52.7 |
  | 007 | error 3, 10 % pruned | 25.2 | 37.73 (34.98) | 0.9868 | 0.35 / 56.6 |
  | 008 | `.sog` v2 error 5, 0 % | 31.9 | 37.27 (34.39) | 0.9864 | 0.21 / 4.3 |
  | 008 | error 5, 10 % pruned | 28.9 | 35.17 (30.16) | 0.9754 | 0.24 / 6.3 |
  | 008 | error 5, 20 % pruned | 25.7 | 32.19 (25.97) | 0.9472 | 0.34 / 14.8 |
  | 008 | error 3, 10 % pruned | 31.2 | 37.53 (30.82) | 0.9823 | 0.24 / 6.3 |

  **(c) Pictures in the real viewer** (`scripts/viewer_shots.mjs`, default camera and the viewer's "Top" view, 1600 x 900, scene area without the UI; difference of the screenshot against a reference screenshot): scan_003 against the original PLY bundle: `.spz` 38.5 dB (3D) / 36.6 dB (top); SOG v3 **23.9 / 23.6 dB (wrong)**; **SOG v2 40.1 / 38.8 dB; v2 error 3 + 10 % pruned 41.4 / 39.6 dB**. Scan_007 and scan_008 against the current `.spz` bundle (not the original, so this is a difference, not a quality score): v2 32.4 / 34.6 dB (007), 33.2 / 36.6 dB (008), 20 % pruned 31.0 / 36.1 dB (008), error 3 + 10 %: 33.1 / 36.5 dB (008); SOG v3 on 008: 22.1 / 22.1 dB (wrong). By eye (panels of the same crop of scan_003 and scan_008): original, `.spz` and SOG v2 look the same: no needles, holes, banding or colour shift seen at these cameras; 20 % pruning is slightly softer on scan_008. **Not verified:** other cameras (one default view and the top view per scan), motion (floaters flickering while moving), a phone.

  **(d) Browser load time, SOG v2** (cold cache, median of 3 (10 Mbit/s: 2), seconds; same method as R-155; bundle MB = splat files; spread in `browser_r157.log`):

  | Scan, bundle | MB | Unthrottled | 50 Mbit/s | 10 Mbit/s |
  |---|---|---|---|---|
  | 003 `.spz` | 10.6 | 1.37 | 3.95 | 10.95 |
  | 003 `.sog` v2 error 5 | 7.4 | 1.43 | 3.78 | **8.78** |
  | 003 `.sog` v2 error 3, 10 % pruned | 7.9 | 1.38 | 3.78 | 9.22 |
  | 007 `.spz` | 36.3 | 2.40 | 7.85 | 31.61 |
  | 007 `.sog` v2 error 5 | 23.3 | 2.31 | 6.79 | **21.82** |
  | 007 `.sog` v2 error 3, 10 % pruned | 25.1 | 2.38 | 6.99 | 23.27 |
  | 008 current `.spz` bundle | 46.9 | 2.29 | 9.88 | 40.16 |
  | 008 `.sog` v2 error 5 | 31.9 | 2.25 | 8.46 | 28.73 |
  | 008 `.sog` v2 error 5, 10 % pruned | 28.9 | 2.08 | 7.56 | 26.29 |
  | 008 `.sog` v2 error 3, 10 % pruned | 31.2 | 2.68 | 8.14 | 28.13 |

  Time after the last byte (decode, upload, first frame; unthrottled): `.spz` 0.4 - 0.7 s, `.sog` v2 0.3 - 1.3 s (scan_008 1.1 s vs 0.6 s: WebP decoding costs about 0.5 s more on 2.5 M splats).
  - **Reading:** (1) **SOG v2 renders correctly in Spark 2.3.1 and SOG v3 does not**: the default of `splat-transform` must not be used for this viewer (or Spark must be upgraded: untested). (2) On a fast link the format makes no difference to load time (1.4 - 2.7 s for every bundle, spread of 0.1 - 0.3 s between repetitions): the fixed work of the viewer dominates, and the `.sog`'s extra decode (+0.5 s on 2.5 M splats) is paid back by the shorter download already at 50 Mbit/s. (3) **At 50 Mbit/s `.sog` v2 is 4 - 14 % faster than `.spz`** (003 3.78 vs 3.95 s, 007 6.79 vs 7.85 s, 008 8.46 vs 9.88 s) **and at 10 Mbit/s 20 - 31 % faster** (003 8.8 vs 11.0 s, 007 21.8 vs 31.6 s, 008 28.7 vs 40.2 s); with 10 % pruning another 2.4 s (008 at 10 Mbit/s). The 136 MB original of scan_003 needs 25 s at 50 and 112 s at 10 Mbit/s (R-155). (4) Error 3 with 10 % pruning loads as its file size says: on 008 (0.7 MB smaller than error 5 unpruned) 0.6 s faster at 10 Mbit/s and 0.3 s faster at 50 Mbit/s; on 003 / 007 (0.5 / 1.8 MB larger) 0 - 0.4 s slower at 50 and 0.4 / 1.5 s slower at 10 Mbit/s; unthrottled it was 0.4 s slower on 008 (2.68 s against 2.25 s; its three runs, 2.54 - 2.82 s, all lie above the others, so the extra SH palette decode may be real). (5) A 30 - 47 MB bundle still needs 7 - 10 s at 50 Mbit/s and 22 - 40 s at 10 Mbit/s: size, not decoding, is the load time on a slow link; LoD / streaming (Spark `lod`, splat-transform `lod-meta.json`) was not measured.
  - **Not covered:** a phone and its decode time, real mobile networks (fixed-rate proxy, 40 ms), frame times (R-143), scan_006, the `.ksplat` format, the mesh load.
- **Verdict:** kept. SOG v2 per label group is the smallest bundle the viewer displays correctly: 34 - 39 % smaller than the current `.spz` bundles (7.1 / 25.3 / 22.3 / 31.1 MB against 10.7 / 38.7 / 36.7 / 47.4), 0.5 - 2.2 dB sharper than `.spz` in the evaluation and picture-equal in the viewer, load time equal on a fast link and 4 - 14 % (50 Mbit/s) to 20 - 31 % (10 Mbit/s) shorter. Nothing decided; options in STATUS §7.10.

### R-161 · 2026-12-01 · The `webc` stage of `run_full.sh` end to end on the lab PC (scan_003, then scan_008)
- **Who / machine:** Zaid (agent) · lab PC `gpu-lab-precision-3680` (Ubuntu, RTX 4000 Ada), own folder `~/zaid_compress/e2e/` (a throw-away repo skeleton: `scripts/run_full.sh` from the branch, `src` linked to `~/zaid_compress/src`, input files of Umair's scans linked read-only, `tools/splat-transform` installed with the command of `setup_linux.sh` step 9)
- **Branch / commit:** `feature/webc-stage` @ ea28599 for the real runs (guard runs A - C and the first scan_003 run ran on earlier commits of the same branch, see errors 1 - 4) (uncommitted changes: no, except this record)
- **Dataset:** scan_003 `gs_r061c1` (136 MB PLY, template bundle = Umair's `scan_003_6de634cbb8b2_r061c1`), then scan_008 `gs_r1116w9` (621 MB, 2.5 M splats)
- **Command(s):** `GPU_EVERY=0 scripts/run_full.sh dataset/scan_003_6de634cbb8b2 e2e --from webc` in `~/zaid_compress/e2e`; guard paths: `WEBC=0`, the tool missing, a failing bundle (frames.json missing); then the same for scan_008
- **Goal:** check that the stage does what STATUS 7.10 proposed: replaces the bundle's `.spz` by `.sog` v2 in place, `scan.json` urls updated, mesh kept, old `.spz` moved to `gs_<tag>/web_spz/`, a missing tool / `WEBC=0` / a failure keeps the `.spz` bundle and the run goes on; time and GPU memory of the stage; whether `splat-transform` without `-g` picks the RTX. Compared with the sizes of R-157 (bundle MB, `.sog` v2 error 3: 8.3 / 33.7 MB whole file for 003 / 008).
- **Start → end:** 2026-12-01 16:51 → about 17:06 (lab clock; the stage itself takes 16 s on scan_003 and 24 s on scan_008)
- **Errors during the run:**
  1. 16:51 guard C (bundle fails because `frames.json` is missing) — the failure was caught and the `.spz` bundle kept, but the log said `webc done in 0 min 0 s` and `stages.tsv` got a `webc` row, as if the stage had worked → cause: my first version ran `webc_run` through `stage()` and returned 0 on a skip or failure → fix: `webc_run` returns 1 then, the stage writes its row only on success and otherwise prints `webc not done` (commit 2fd22e9) (resolved: yes)
  2. 16:52 (found by reading the file, before it ran) — my fix wrote a raw tab and newline into the `awk` format string of that `stages.tsv` row (the escapes were lost while generating the edit) → fix: commit 2989b5e; no run used the broken line (resolved: yes)
  3. 16:52 guard C again — exit status 1 although the stage handled the failure → cause: the last line of `run_full.sh`, `cat "$M/stages.tsv"`, fails when the only stage that ran (`--from webc`) wrote no row, and `set -e` ends the script → fix: `cat ... 2>/dev/null || true` (resolved: yes)
  4. 16:53 first scan_003 run — the bundle folder got `report.json` with the absolute input path of the lab account in it; `publish_scan.py` uploads every file of the bundle folder to the public bucket → fix: the stage moves it to `gs_<tag>/webc_report.json` (commit ea28599); the later runs have it there (resolved: yes)
  5. ~16:58 GPU adapter test — `splat-transform -g 0` (the Intel iGPU) did not finish in 5 min and `-g cpu` / `-g 2` (llvmpipe) not in 100 s on scan_003; I stopped my own processes on the lab PC by their command line (`t.sog`) → with no `-g` it takes 2.7 s, the same as `-g 1` (the RTX 4000 Ada, 2.7 s), so the default (`write.sog.gpu` unset) is right on this machine; the stage needs an NVIDIA GPU that splat-transform picks, other machines not tested (resolved: not a stage bug, a limit of the tool)
  6. `fatal: Needed a single revision` in the log header: the throw-away `e2e` folder is a git repo without a commit (harmless, only the commit hash in the header is missing)
- **Result:** (compression loss against the original `splat.ply`, 20 held-out views per scan, one camera path per scan; not accuracy against photos; lab GPU numbers)

  **(a) Guard paths** (scan_003, `--from webc`): tool not installed → warning, `webc` skipped, exit 0; `WEBC=0` → skipped, exit 0; bundle fails → warning, exit 0 (after errors 1, 3); in all three the `.spz` bundle and its `scan.json` were unchanged.

  **(b) The stage** (preset `config.web.json`: SOG v2, palette error 3, 0 % pruning, `splat-transform` 3.12.0 installed with the command of `setup_linux.sh` step 9 into `tools/splat-transform`, no `-g`):

  | Scan | splats in → kept | `.spz` bundle (before) | `.sog` bundle (after) | smaller | PSNR mean (min) dB | SSIM | depth median / worst-view p95 mm | stage time (scoring) |
  |---|---|---|---|---|---|---|---|---|
  | 003 | 550,379 → 549,433 | 10.59 MB | 8.74 MB | 17.4 % | 44.06 (41.30) | 0.9952 | 0.57 / 15.2 | 16 s (4.4 s, 855 views) |
  | 008 | 2,506,236 → 2,505,576 | 46.88 MB | 34.40 MB | 26.6 % | 41.06 (38.64) | 0.9934 | 0.21 / 4.3 | 24 s (6.2 s, 1,098 views); peak resident memory of the run 2.1 GB (GNU time); GPU memory not measured |

  Sizes are the splat files only (`mesh.glb` 8.5 / 8.3 MB is unchanged). The per-group bundle is larger than the single `.sog` file of R-157 (003: 8.74 against 8.3 MB), so the saving over the `.spz` bundle is **17 % on scan_003 and 27 % on scan_008**, not the 22 – 30 % of the whole-file matrix quoted in D-115. Two runs of the same input give sizes 0.4 % apart (8.77 and 8.74 MB on 003; k-means start). Only 946 / 660 splats (0.17 % / 0.03 %) are invisible and dropped. `scan.json`: group urls `*.sog`, splat counts of the kept splats, `mesh.glb` kept; a second `--from webc` on the same folder works (the `.sog` template is read, the six `.spz` files stay in `gs_e2e/web_spz/`).

  **(c) In the real viewer** (scan_003, the bundle the stage wrote, copied to Zaid's PC; `viewer_shots.mjs`, default and "Top" camera, 1600 x 900 headless Chrome, Intel iGPU; PSNR of the scene area only (a 1400 x 630 crop without the UI) against the screenshot of the original-PLY bundle `b003_ply_f00`): `.spz` bundle 38.41 dB (3D) / 36.48 dB (top); **this stage's `.sog` 42.22 / 40.01 dB**; no needles, door and screen look right. The crop differs from R-157's, so the values are not comparable with it. Screenshots in `D:/FYP/compression_experiments/v3/shots_e2e/` (outside the repo). scan_008 not opened in the viewer in this run.

  **(d) Not covered:** the Windows RTX 3070 PC (the `.cmd` shim lookup is only unit-tested), `scripts/buildscan run` and the server path, `setup_linux.sh` as a whole (only step 9's command was run by hand), a machine whose default `splat-transform` adapter is not the NVIDIA GPU, GPU memory, a phone.
- **Verdict:** kept. The `webc` stage does what STATUS 7.10 proposed and fails safe; it is on `feature/webc-stage`, not merged or pushed (Umair / Tayyab own the files). Decision D-115 (Zaid, 2026-12-01) is the reason for the stage.

### R-162 · 2026-12-01 · Where the worst-view depth difference of 35 - 70 mm on scans 006 / 007 comes from (diagnostic)
- **Who / machine:** Zaid (agent) · lab PC `gpu-lab-precision-3680` (RTX 4000 Ada), own folder `~/zaid_compress/`
- **Branch / commit:** `feature/webc-stage` @ dba2833 for the probe; the depth cap runs used 47fdafb (`evaluate.depth_max_m`) (uncommitted changes: no; the probe script `depth_probe.py` is a helper kept outside the repo, in `D:/FYP/compression_experiments/v3/`)
- **Dataset:** scan_007 `gs_r1118` and scan_006 `gs_r1119b6` (Umair's files, read only)
- **Command(s):** `python depth_probe.py <splat.ply> <frames.json> out/r162_<scan> spz sog` (the PLY encoded as `.spz` and as `.sog` v2 error 3, decoded with splat-transform, both rendered at the 20 evaluation views as in `evaluate.py`; per view p95, the difference by original depth, and for the worst views alpha and image position; picture of the worst view)
- **Goal:** R-154 / R-157 found a worst-view p95 depth difference of 35 - 70 mm on scans 006 / 007 for every encoder (already for today's `.spz`) while the median is sub-millimetre; say what those pixels are (far surfaces, edges, thin or transparent splats, one bad view) before deciding whether it matters for measuring.
- **Start → end:** 2026-12-01 about 17:10 → 17:14 (lab clock; probe 1 - 2 min per scan, cap runs about 15 s per row)
- **Errors during the run:**
  1. 17:12 cap runs — all twelve `evaluate.py` calls failed with `FileNotFoundError: .../scan_00x_.../frames.json` → cause: my loop looked for `frames.json` in the scan folder, it lives in `work_*_sfm/` → fix: path corrected, rerun (resolved: yes; nothing was measured by the failed calls)
- **Result:** (20 held-out views per scan, 947 x 530 render; the original splat against its `.spz` (Spark encoder) and against its `.sog` SOG v2 palette error 3 (= preset A of D-115), both decoded with splat-transform; lab GPU; depth difference only where both renders are solid (alpha > 0.5))

  **(a) The error grows with distance.** p95 difference in mm by the ORIGINAL depth of the pixel (all 20 views together):

  | Scan, encoder | < 4 m | 4 - 6 m | 6 - 8 m | 8 m and more |
  |---|---|---|---|---|
  | 007 `.spz` | 0.7 - 2.2 | 15.6 | 90.1 | 115.7 |
  | 007 `.sog` | 2.5 - 5.1 | 28.2 | 127.1 | 125.6 |
  | 006 `.spz` | 0.4 - 1.2 | 9.5 | 58.9 | 119.9 |
  | 006 `.sog` | 1.0 - 1.6 | 11.9 | 70.5 | 165.4 |

  (the `< 4 m` cell is the range of the three bins 0 - 1 / 1 - 2 / 2 - 3 / 3 - 4 m, 006 from 1 m). Pixels at 6 m and farther are 2.3 % (007) and 2.5 % (006) of the evaluation pixels, 4 - 6 m another 7.0 % and 4.4 %.

  **(b) It is a few views that look out of the room.** Worst views, p95: scan_007 frame 900: 71.9 mm (`.spz`) / 65.4 (`.sog`), the next view 15.3 / 25.2 mm, the median view 1.2 / 4.0 mm; scan_006 frame 420: 34.8 / 42.1 mm and frame 300: 29.9 / 35.2 mm, the median view 0.9 / 1.3 mm. In those views the pixels that differ by more than 20 mm have a median original depth of 7.9 - 10.2 m (the view's own median is 2.2 - 3.4 m) and alpha 1.00 (solid, not edges). Pictures of the worst views (original on the left, depth difference clipped at 100 mm on the right; `D:/FYP/compression_experiments/v3/r162/`): scan_007 frame 900 looks up through the open roof at the sky and the edge of the brick wall, the difference sits on the sky haze and the wall edge; scan_006 frame 420 looks out of a window at rubble and buildings 9 - 10 m away, the difference sits only inside the window opening and the room's own walls show none.

  **(c) With a depth cap on the original depth** (`evaluate.depth_max_m`, off by default, real `evaluate.py` on the decoded files; median / p95 mean over views / worst-view p95, mm):

  | Scan, encoder | no cap | cap 6 m | cap 4 m |
  |---|---|---|---|
  | 007 `.spz` | 0.20 / 6.29 / 71.93 | 0.18 / 3.16 / 27.49 | 0.16 / 1.94 / 10.96 |
  | 007 `.sog` | 0.67 / 8.45 / 65.36 | 0.64 / 5.10 / 26.22 | 0.63 / 3.54 / 8.59 |
  | 006 `.spz` | 0.14 / 4.16 / 34.82 | 0.13 / 1.27 / 7.48 | 0.12 / 1.01 / 4.68 |
  | 006 `.sog` | 0.27 / 5.26 / 42.10 | 0.27 / 1.83 / 10.38 | 0.26 / 1.52 / 6.91 |

  **Reading:** the 35 - 70 mm worst-view figure of R-154 / R-157 is the depth of far surfaces seen through openings or the sky (open-top and window views of the two unfinished brick rooms), for `.spz` as much as for `.sog`; inside the room (original depth under 4 m) the p95 is 0.4 - 5.1 mm for both encoders, and the worst view falls to 4.7 - 11 mm. `.sog` is a little worse than `.spz` at depth (e.g. 4 - 6 m on 007: 28 against 16 mm; 8 m and more on 006: 165 against 120 mm), better in picture quality (R-157). Why far splats move (position, scale or rotation precision of the encoders) was **not separated**: only where it happens was measured. Not measured: scans 003 / 008 (their worst-view p95 is 15.2 / 4.3 mm in R-161; their views were not looked at), a second camera path, other depths than 4 / 6 m.
- **Verdict:** kept (diagnostic). Not a defect of the compression that touches measuring inside the room; the metric `depth_mm_worst_p95` (and so `bundle.budget` if a value N mm is ever set) is dominated by look-out views unless `evaluate.depth_max_m` is set (a proposal for Zaid, nothing decided; default stays off).

### R-163 · 2026-12-01 · The compression matrix and the preset bundle on the three smaller scans (001, 002, newRoomAttemptSadness)
- **Who / machine:** Zaid (agent) · lab PC `gpu-lab-precision-3680` (RTX 4000 Ada), own folder `~/zaid_compress/`
- **Branch / commit:** `feature/webc-stage` @ 08a51ff (uncommitted changes: no)
- **Dataset:** scan_001 `gs_umair` (116 MB PLY), scan_002 `gs_r1106lev` (155 MB), newRoomAttemptSadness `gs_r1112nr` (144 MB); Umair's files, read only. Bundles of 001 / 002 take Umair's existing bundle of the scan as template (`scan_001_..._umair`, `scan_002_..._r1106lev`); none for `gs_r1112nr` (the existing `newRoomAttemptSadness_r1119c` bundle belongs to a different model).
- **Command(s):** `sweep.sh r163_s001|r163_s002|r163_nr <scan> <work> <gs> --config src/splat_compress/v3_gpu/config.v2.json` (0 / 10 / 20 % x PLY, `.spz`, `.sog` v2 error 5 / 3 / 2, `.sog` v3), then `bundle.sh b001_web|b002_web <scan> <work> <gs> <template> --set write.sog.sh_color_error=3` (preset A of D-115: the `webc` stage's settings), `batch_r163.sh`
- **Goal:** the missing rows of the size / quality table for the report (COMPLETION_PLAN 5.4 / E6) with the same method as R-154 / R-157, and whether the preset's saving over the `.spz` bundle (R-161: 17 % / 27 %) holds on three more rooms.
- **Start → end:** 2026-12-01 17:15:53 → 17:18:47 (lab clock, 3 min for the whole batch)
- **Errors during the run:** none
- **Result:** (compression loss against the original `splat.ply`, 20 held-out views per scan, one camera path per scan; not accuracy against photos; lab GPU)

  **(a) Matrix at 0 % pruning** (whole file, MB / PSNR mean dB; depth change median mm is the same for every `.sog` setting of a scan; `sog_e3` = palette error 3 = preset A of D-115):

  | Scan | PLY MB | `.spz` | `.sog` v2 error 5 | `.sog` v2 error 3 | `.sog` v2 error 2 | `.sog` v3 error 5 | depth median mm `.spz` / `.sog` | worst-view p95 mm `.spz` / `.sog` |
  |---|---|---|---|---|---|---|---|---|
  | 001 (`gs_umair`) | 111.1 | 8.85 / 37.12 | 5.72 / 39.32 | **6.21 / 44.07** | 8.27 / 47.78 | 5.53 / 39.54 | 0.59 / 0.58 | 18.3 / 27.4 |
  | 002 (`gs_r1106lev`) | 160.3 | 12.10 / 36.58 | 7.96 / 37.23 | **8.36 / 42.77** | 9.85 / 46.40 | 7.70 / 37.46 | 0.20 / 0.19 | 8.3 / 6.6 |
  | newRoom (`gs_r1112nr`) | 149.7 | 11.60 / 35.63 | 7.90 / 37.85 | **8.96 / 43.94** | 10.88 / 46.40 | 7.66 / 37.75 | 0.37 / 0.29 | 8.0 / 6.9 |

  Preset A (error 3) is 29.8 / 31.0 / 22.8 % smaller than `.spz` and 7.0 / 6.2 / 8.3 dB higher; error 5 is 35.3 / 34.2 / 31.9 % smaller and 2.2 / 0.65 / 2.2 dB higher; against the PLY the preset is 94.4 / 94.8 / 94.0 % smaller. With the four scans of R-157 the saving of preset A over `.spz` is **22.4 - 31.0 %** on seven scans (whole file). Pruning rows (10 / 20 %) are in `results.tsv` of the three runs on the lab PC. For `.sog` error 3: 10 % pruning saves 1.9 / 8.6 / 7.4 % of the bytes (001 is low because the 8.1 % of splats no view sees are already dropped at 0 %) for 0.0 / 0.3 / 1.0 dB, 20 % saves 11.8 / 18.2 / 16.7 % for 0.2 / 1.9 / 4.6 dB (001 / 002 / newRoom).

  **(b) The preset as a per-group bundle** (`bundle.sh`, `config.web.json` settings; splat files against the `.spz` files of Umair's existing bundle of that scan; mesh unchanged):

  | Scan | splats in -> kept | `.spz` bundle | `.sog` bundle | smaller | PSNR mean (min) dB | SSIM | depth median / worst-view p95 mm | peak resident memory |
  |---|---|---|---|---|---|---|---|---|
  | 001 | 487,188 -> 447,922 | 9.53 MB | 6.33 MB | 33.6 % | 44.07 (42.43) | 0.9964 | 0.57 / 27.9 | 1.25 GB |
  | 002 | 652,392 -> 646,417 | 12.15 MB | 8.56 MB | 29.6 % | 42.94 (39.30) | 0.9956 | 0.18 / 7.5 | 1.33 GB |

  On scan_001 the preset removes 8.1 % of the splats (no training view sees them; the `.spz` bundle keeps them), on 002 0.9 %, which is part of 001's larger saving. The worst-view p95 of 27.9 mm on scan_001 was not looked into (the look-out cause of R-162 would fit; its views were not examined). newRoom has no bundle row (no template of the same model). Not run: viewer pictures and load times for these three scans.
- **Verdict:** kept. The table of the report (COMPLETION_PLAN 5.4 / E6) has seven scans now; nothing decided.

### R-164 · 2026-12-01 · `.ksplat` (the proposal's format) against `.spz` and `.sog` on the same scans with the same scoring
- **Who / machine:** Zaid (agent, at Zaid's request: "run the same code on ksplat") · lab PC `gpu-lab-precision-3680` (RTX 4000 Ada), own folder `~/zaid_compress/`
- **Branch / commit:** `feat/splat-compress` @ 8717048 + `config.ksplat.json` (uncommitted changes: the new config file only)
- **Dataset:** scans 003 `gs_r061c1`, 006 `gs_r1119b6`, 007 `gs_r1118`, 008 `gs_r1116w9` (Umair's files, read only)
- **Command(s):** `sweep.sh r164_s<N> <scan> <work> <gs> --config src/splat_compress/v3_gpu/config.ksplat.json --set write.ksplat.converter=$HOME/zaid_compress/ksplat/util/create-ksplat.local.js` (PLY, `.spz`, `.sog` v2 error 3 = preset A, `.ksplat` level 0 / 1 / 2 with SH 3, level 2 with SH 1 and SH 0 = the v1 README's setting; 0 % pruning; each file decoded back with splat-transform and scored against the original at the 20 held-out views). Converter = GaussianSplats3D `util/create-ksplat.js` (46 lines, read before use, fetched from GitHub raw into `~/zaid_compress/ksplat/`), library build from npm `@mkkellogg/gaussian-splats-3d` 0.4.7, `three` 0.169.0; the local copy only changes its `three` import path (the npm package does not ship `build/demo/lib/three.module.js`). Node from `bs-ns`.
- **Goal:** the `.ksplat` row that was missing from every table (D-115 left it "never measured"): size, picture quality and depth change of `.ksplat` against `.spz` and preset A on the same scoring.
- **Start → end:** 2026-12-01 17:35:39 → 17:43:26 (lab clock, 8 min for the four scans; converter set-up about 17:30 - 17:35)
- **Errors during the run:**
  1. ~17:31 set-up — `npm pack @mkkellogg/gaussian-splats-3d` contains only `build/` (no `util/create-ksplat.js`) → the 46-line script was fetched from the GitHub repo (raw file) into `~/zaid_compress/ksplat/util/` and read before use (resolved: yes)
  2. ~17:33 set-up — the script imports `../build/demo/lib/three.module.js`, which the npm package does not ship, and the library imports the bare module `three` → `three` 0.169.0 installed next to it (`--ignore-scripts`), the local copy `create-ksplat.local.js` imports `three` instead; a test conversion of scan_003 worked (1.4 s, 37.5 MB) (resolved: yes)
  3. the sweep itself: no errors
- **Result:** (compression loss against the original `splat.ply`, 20 held-out views per scan, 0 % pruning, one camera path per scan; whole file MB / PSNR mean dB; lab GPU; `.ksplat` decoded back with splat-transform's `.ksplat` reader; the converter drops splats below its own alpha threshold 13 / 255 by default, the number dropped was not counted)

  | Scan | PLY MB | `.spz` | `.sog` v2 error 3 (preset A) | `.ksplat` level 0, SH 3 | level 1, SH 3 | level 2, SH 3 | level 2, SH 1 | level 2, SH 0 |
  |---|---|---|---|---|---|---|---|---|
  | 003 | 136.3 | 10.66 / 35.93 | **8.37 / 43.82** | 72.85 / 37.17 | 37.49 / 37.16 | 25.00 / 37.14 | 17.20 / 32.76 | 12.52 / 30.79 |
  | 006 | 505.6 | 38.66 / 34.38 | **27.16 / 39.50** | 272.1 / 36.77 | 140.0 / 36.73 | 93.39 / 36.68 | 64.23 / 32.76 | 46.74 / 31.22 |
  | 007 | 456.2 | 36.69 / 33.99 | **25.97 / 37.49** | 238.9 / 35.36 | 123.0 / 35.33 | 82.00 / 35.34 | 56.40 / 31.32 | 41.04 / 29.69 |
  | 008 | 621.4 | 47.39 / 34.82 | **33.65 / 40.17** | 332.9 / 37.49 | 171.3 / 37.44 | 114.3 / 37.36 | 78.59 / 33.78 | 57.19 / 32.11 |

  Reading: the smallest `.ksplat` that keeps SH 3 (level 2) is **2.2 - 2.4 times the size of `.spz`** and **3.0 - 3.4 times the size of `.sog`**, for +1.2 / +2.3 / +1.4 / +2.5 dB over `.spz` and -6.7 / -2.8 / -2.1 / -2.8 dB against `.sog` (003 / 006 / 007 / 008). Level 2 with SH 1 (the v1 README's setting) is still 1.5 - 1.7 times the `.spz` and 1.0 - 3.2 dB worse than it. At about the `.spz` size (level 2, SH 0: 1.1 - 1.2 times) it is 2.7 - 5.1 dB worse. Level 0 is 8.7 - 10.0 times the `.sog` size for the same picture quality as level 2. **`.ksplat` keeps positions more precisely:** median depth change 0.06 - 0.25 mm (against 0.14 - 0.51 for `.spz`, 0.27 - 0.65 for `.sog`) and worst-view p95 1.6 / 37.4 / 26.2 / 2.1 mm at level 0 (`.spz` 8.4 / 34.8 / 71.9 / 4.1, `.sog` 8.5 / 42.1 / 67.7 / 5.0; scans 006 / 007 are the look-out views of R-162). That is the one thing it does better, and it does not make up for 2 - 3 times the bytes.
- **Verdict:** kept. `.ksplat` is now measured: larger than `.spz` and `.sog` at every setting that keeps comparable quality, so the choice of D-115 (Zaid) is supported by the numbers. Nothing decided in this run. Not measured: the `.ksplat` load / decode time in the viewer, a picture check in Spark, a phone.

### R-165 · 2026-12-01 · Full pipeline with the `webc` stage on scan 002 (R-030's room and recipe), from the raw recording
- **Who / machine:** Zaid (agent, at Zaid's request: "run the full pipeline with webc and test it") · lab PC `gpu-lab-precision-3680` (Ubuntu, RTX 4000 Ada 20 GB, 30 GB RAM), in `~/zaid_compress/full/` (a copy of this branch's `src/`, `scripts/`, `server/`, `envs/`; Umair's `semantic-env`, `tools/colmap_dl`, `prototype/web-ui/node_modules` linked read-only, the recording's files linked read-only, outputs only in our folder; shared micromamba envs `bs-ns` / `bs-system` / `bs-colmap` as every run there)
- **Branch / commit:** `feat/splat-compress` @ 040ade9 (uncommitted changes: no)
- **Dataset:** scan 002 `scan_002_646070948603` (computer lab, 97.3 s, 2,899 ARCore poses, app <= v0.3.4 so no `camera.csv` / `anchors.csv`), same recording as R-030
- **Command(s):** `cd ~/zaid_compress/full && nohup scripts/run_full.sh dataset/scan_002_646070948603 webc1 -- --sfm_args "--retrieval 20" --init fmvs --planar 0.2 --blur 0.0222 --pgsr > ../logs/r165_webc1.log 2>&1 &` (the default recipe of `scripts/buildscan run`, R-023 / R-030, not `--auto`)
- **Goal:** (1) the whole pipeline raw recording -> web bundle runs on this branch with the new last stage `webc`, which turns the `.spz` bundle into `.sog` in place; (2) the stage times and results against R-030 (same room and recipe on the earlier commit `718f884`: 50.2 min, run_v8 41.7 min, model 162 MB, 482 frames, layout height 1.50 m, 8 fixtures, bundle 20.4 MB); (3) the bundle opens in the real viewer.
- **Start → end:** 2026-12-01 18:05:58 → 18:48:08 (**42.2 min**, lab clock). Stage times (min): select 0.22, SfM 5.57, export 0.01, prior 1.71, init 6.14, train 19.63, ply 0.30 (run_v8 total 33.6), layout 0.1, sem2d 7.7, sem3d 0.1, verify 0.2, sem3d2 0.1, mesh 0.1, meshlabels 0.0, web 0.1, plan 0.0, **webc 0.2 (14 s)**. COLMAP map phases (s): global positioning 54.1, bundle adjustment 91.8, retriangulation 84.0, total 232.1. GPU during training 94 - 100 %, 2.0 - 3.7 GB of 20.5 GB, 72 - 75 °C.
- **Errors during the run:**
  1. 18:04 set-up (my copy, not the pipeline) — `bash -n scripts/run_full.sh` failed on the lab PC with `syntax error near unexpected token else` at line 65 although the file passes on Zaid's PC and the committed blob has no carriage returns → cause: `git archive` on Windows (`core.autocrlf=true`) wrote the files with CRLF into the tar → fix: carriage returns removed with sed over `src scripts server envs` on the lab PC before starting (resolved: yes; a note for anyone who ships the repo to Linux this way)
  2. the run itself (all 17 stages) and the three restarts below: no error, no warning of ours; the log has only the usual library warnings (a search for traceback / error: / failed finds 0 lines)
- **Result:** `~/zaid_compress/full/dataset/scan_002_646070948603/work_webc1_sfm/gs_webc1/` (model, layout, semantics, mesh, `webc_report.json`, `web_spz/`) and the bundle `~/zaid_compress/full/prototype/web-ui/public/scans/scan_002_646070948603_webc1/`; logs `~/zaid_compress/logs/r165_*.log`; 2.6 GB on the lab PC (kept for now). No human check of fixtures, layout or model quality (no held-out split, no tape): the numbers below are what the pipeline reports.

  **(a) Pipeline against R-030 (same recording and recipe, earlier commit `718f884`):**

  | | R-030 | R-165 |
  |---|---|---|
  | total / run_v8 / after-model (min) | 50.2 / 41.7 / 8.5 | **42.2** / 33.6 / 8.4 (+ webc 0.2) |
  | SfM / prior / init / train (min) | 4.93 / 1.92 / 6.57 / 27.76 | 5.57 / 1.71 / 6.14 / **19.63** |
  | COLMAP map phases gp / ba / retri / total (s) | 49.6 / 69.5 / 76.5 / 197.6 | 54.1 / 91.8 / 84.0 / 232.1 |
  | frames registered; Sim3 scale; inliers; median error | 482; 0.0937; 242; 5.25 cm | 482; 0.0825; 220 / 482; 6.5 cm (ARCore gravity 0.00° from +Y) |
  | model | 162 MB | 167.0 MB, 673,548 splats |
  | layout | 2 walls (3.86, 4.45 m), height 1.50 m | 4 walls (0.33, 1.31, 1.03, 0.82 m), height 1.15 m, closed, warning "room height 1.13 m is below 2.2 m: check the ceiling" |
  | fixtures | 8 | 8 (window 1, power socket 4, lamp 3; 13 accepted before the CLIP check) |
  | mesh | 663,551 -> 576,792 triangles | 237,229 -> 215,616 triangles |
  | web bundle (splat files) | 20.4 MB (`.spz`, whole bundle) | `.spz` 12.25 MB -> `.sog` 8.94 MB |

  Training is 8 min faster for the same recipe on a newer commit (not investigated why). **The layout is wrong for this room in both runs** (the model is about 3.1 m tall and the room about 4.4 m wide, R-030 follow-up): the scale of the model differs between the two runs (Sim3 0.0937 against 0.0825, "scale not stable between runs", STATUS §3) and the ceiling plane is taken from the wrong place; this is the layout / scale problem of this recording, not of the compression, and was not touched.

  **(b) The `webc` stage in the full run:** ran last (after `plan`), 14 s, no warning. 673,548 -> 666,974 splats (1.0 % that no training view sees are dropped), 462 scoring views in 2.7 s, bundle `.sog` v2 error 3: **8.94 MB against 12.25 MB `.spz` = 27.0 % smaller**, 43.42 dB (min 41.39) against the original splat at 20 held-out views, SSIM 0.9960, depth median 0.13 mm, worst-view p95 4.3 mm. `scan.json` urls `*.sog`, `mesh.glb` kept, the six `.spz` in `gs_webc1/web_spz/`, `report.json` moved to `gs_webc1/webc_report.json`.

  **(c) Restarts on the finished run:** `--from webc` (14 s) and `--from web` (re-exports the `.spz` bundle, then `plan`, then `webc` again: 4 s + 14 s) both end with the same bundle (six `.sog`, `scan.json` urls `.sog`, `web_spz/` unchanged, 8.93 MB) and exit 0; `stages.tsv` gets a repeated row for each rerun stage (old behaviour of the file).

  **(d) In the real viewer** (Zaid's PC, headless Chrome, Intel iGPU, bundles copied down; the `.spz` copy rebuilt from `web_spz/` with the `scan.json` urls changed back): load time unthrottled, median of 3: `.spz` 12.3 MB 1.32 s, `.sog` 8.9 MB 1.37 s (as in R-157: equal on a fast link). Both bundles load and look alike by eye; the screenshot difference `.sog` against `.spz` (scene-area crop) is 22.63 dB at the default camera and 33.17 dB from the top. The low first value comes from the default camera standing in the middle of large blurry splats of this room: they are visible in the `.spz` picture (upper left) and absent in the `.sog` one, so they seem to belong to the 1.0 % invisible splats the preset drops (not measured further). **The model looks poor in the viewer: a small coherent core (desks, red chairs) inside many large spiky floaters; Umair's earlier model of the same scan (`gs_r1106lev`, the bundle of R-163) looks the same way**, so this is a property of this recording's reconstruction (glass partition, reflections), not of this run or of `webc`. Pictures in `D:/FYP/compression_experiments/v3/shots_r165/` (outside the repo).

  **(e) Not covered:** `scripts/buildscan run`, the server path (`BUILDSCAN_PIPELINE=v9`), `--auto`, the Windows RTX 3070 PC, a phone, a second room (so "works on one room" still holds), model quality against photos.
- **Verdict:** kept. The full pipeline with `webc` runs end to end without errors on the lab PC, and the new stage, its guards and its restarts work in a real run; the compressed bundle is 27 % smaller and displays like the `.spz` one. The poor layout and the floaters of this particular recording are old (R-030, the R-163 model) and untouched. Nothing decided.



**Renumbered (2026-12-01).** Tayyab's session of 2026-11-30 took R-148, R-149 and D-101 – D-106 while Umair (R-148, D-101 –
D-114; R-148 and D-101 already on `master`) and Zaid (R-149 – R-157) used them too. Ours move, as in D-091: **R-148 → R-180,
R-149 → R-181, D-101 – D-106 → D-120 – D-125** (same order). Commits e2198b7, c071bcc, 9649875, 8f346ac and 9c057b1 and the
file names `*r148*` / `*r149*` in `dataset/` keep the old numbers. Next free: see below.

**Renumbered (2026-12-02, evening).** Zaid pushed his own R-201 / R-202 (viewer) two minutes before Tayyab's; Tayyab's R-201 - R-205 are
R-220 - R-224 (scripts and status files in `dataset/` keep the old names: `night_r201.sh` = R-220, `night_r198t.sh` = R-221, `night_r203.sh` = R-222). Tayyab's side
continues at R-225; R-203 - R-219 are left to Zaid and Umair.

**Renumbered again (2026-12-01, evening).** Zaid's push of 17:54 uses R-161 - R-164. Our three were first moved to
R-161 / R-162 / R-163 the same afternoon (commits 03c23b8, 6437e30, e16192e); they are now **R-180 / R-181 / R-182** (the
line above already shows the final numbers). Tayyab's side continues at R-186, D-127; R-166 - R-179 are left to Zaid and Umair.

### R-180 · 2026-11-30 · layout: R-147's free-standing rule made two-sided, real before / after on nine models (layout only)

- **Who / machine:** Tayyab (agent; Tayyab: "ok immediately start") · RTX 3070 PC
- **Branch / commit:** `feature/auto-pipeline`; before = `layout.py` of 5e1b146, after = e554fd8 + this change
- **Dataset:** the nine models of R-147
- **Command(s):** `dataset/r148_layout.sh`: both versions with `--raised_max 1.5 --infer_gap 6 --debug` on every model, output
  in `dataset/layout_test_r148/{before,after}_<name>/`; stored layouts not touched
- **Goal:** R-147's test was `cams_inside < 0.8`, so a surface with nearly all cameras on its *other* side (R-145: 13 %) was
  dropped as "cameras on both sides". Now 20 - 80 %. R-147's "identical" was inferred, not measured: here both versions run.
- **Start → end:** 2026-11-30 08:02:32 → 08:55:00 (52.5 min, 18 layouts)
- **Errors during the run:** v9_e2e, R-069 and scan_3028 exit 1 in both versions after `layout.json` (the `corners.jpg`
  crash on deleted keyframes, as R-137). The report build (CPU) ran at the same time.
- **Result:** every key of `layout.json` compared, before / after:

  | Model | Dropped (length, top, cameras on the inner side) | Before | After |
  |---|---|---|---|
  | R-146 | 2.25 m, 1.83 m, 41 % | 4.374 m only, far wall missing, `room_closed` True | 6.553 x 4.374 m |
  | R-144 | 5.04 m, 1.84 m, 54 % | diagonal wall through the room, no dimensions, 2.772 m high, `room_closed` True | 6.582 x 4.367 m, 2.785 m high |
  | R-136, v9_e2e, R-134, R-069, scan_3028 | none | | identical in every key (measured) |
  | R-145 | 1.37 m / 1.96 m / 70 %; 2.68 m / 2.16 m / 53 % | 10 walls, 4 corners, open | 9 walls, 2 corners, open; same dimensions; the 13 % surface stays |
  | R-135 | four (1.75 - 2.67 m long, 0.42 - 2.32 m high, 47 - 79 %) | 9 walls, 7 corners, open | 8 walls, 5 corners, open; same dimensions |

  Plans of all four changed models viewed (R-146's in R-147, the same dimensions). Whether the pieces dropped on
  scan_009 are real walls cannot be told (no tape, outline open). **`room_closed` was True on both wrong plans**, so it
  does not show that a plan is right (R-147's "no closed rectangle" for R-144 was wrong in that sense). The slanted
  wall at one corner of the tape room remains.
- **Verdict:** kept on `feature/auto-pipeline` in place of R-147's rule (Tayyab asked for the fix; open to his review).
  Evidence is one room: both repairs are on newRoomAttemptSadness, the thresholds (20 / 80 %, 75 %) were chosen on R-146,
  and no L-shaped room was tested.

### R-181 · 2026-11-30 · scan_009: `--auto --weak_aliked` (`auto6`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC (the PC is in use for other things)
- **Branch / commit:** `feature/auto-pipeline` @ the commit that adds this entry
- **Dataset:** `dataset/scan_009_057ed3beb4fc`, raw video
- **Command(s):** `dataset/day_r149.sh`: `SEMANTICS=0 GPU_EVERY=120 bash scripts/run_full.sh
  dataset/scan_009_057ed3beb4fc auto6 -- --auto --weak_aliked --split dataset/scan_009_057ed3beb4fc/s10_test.txt`, then
  `eval_align.py`
- **Goal:** D-121: does the retry (SIFT SfM, sensor route chosen, SfM again with ALIKED) run end to end, and does it
  reach R-145 (ALIKED from the start: 25.68 on 61 common frames, 25.10 on all 69)? Expected cost: SIFT SfM (R-135: 3.9 min).
- **Start → end:** 2026-11-30 11:27:53 → 12:38:51 (71.0 min), ended inside the sensor path, step 7 (loop closure). Stage
  times (`timing.json`): select 1.75, SfM 29.51 (SIFT 3.8, then ALIKED 25.7), analyze 0.01; sensor-path steps
  (`sensor_path.log`): gyro bias 3.8, rot_sfm 4.0, prior BA 5.2, video tracks 5.0, mid export 4.1, scale drift 7.6, loop
  closure unfinished.
- **Errors during the run:**
  1. 12:38:51 sensor / loop_path: the log stops in the middle of the bundle adjustment (iteration 13 of round 2, 1.085 px),
     no error message. The agent's Claude Code session, whose background task this was, ended before it was finished
     (reported on 2026-12-01); that its end killed the run is likely but not proven. No Windows restart event was found
     between 11:00 and 14:00. Not resumed.
  2. `day_r149.status` says `exit 0` although the run died: the `EXIT` trap of `run_full.sh` passes on the status it
     finds when a signal arrives, which can be 0. Fixed 2026-12-01: INT / TERM / HUP exit with 130 / 143 / 129.
- **Result:** no model. What it did show: the retry itself works (SIFT, sensor route chosen, SIFT files moved to
  `work_auto6_sfm_sift`, ALIKED SfM, analyzer again, sensor path started). Quality against R-145: not measured.
- **Verdict:** stopped, inconclusive. `--weak_aliked` stays off (D-121). Can be resumed with `--from sensor`.

### R-182 · 2026-12-01 · Zaid's compression v3 on the RTX 3070: `.sog` bundles of three automatic models
- **Who / machine:** Tayyab (agent) · RTX 3070 PC (Windows; Tayyab's other software running too)
- **Branch / commit:** `feature/auto-pipeline` after the merge of `origin/feat/splat-compress`; `scripts/compress_bundle.sh` uncommitted
- **Dataset:** newRoomAttemptSadness `auto1` (R-136), scan_009 `auto4` (R-145), roomAttemptSadness2 `auto1` (R-134)
- **Command(s):** `dataset/r163.sh` = `bash scripts/compress_bundle.sh <dataset> <tag>` for each (SOG v2, `--sh-color-error` 3,
  0 % pruning, all non-held-out views; `@playcanvas/splat-transform` 3.12.0)
- **Goal:** does the merged engine run on this PC (8 GB, Windows) and give on our models what R-154 - R-157 gave on Umair's
  scans; `.sog` against the `.spz` bundles in use
- **Start → end:** 2026-12-01 17:43:20 → 17:45:17 (43 / 30 / 44 s per scan); `.spz` reference through the same engine
  17:45:28 → 17:46:38 (`dataset/r163_spz/`)
- **Errors during the run:** none (exit 0 three times)
- **Result:** compression loss against the original `splat.ply`, 20 held-out views, half resolution; not accuracy against
  photos. "`.spz` in use" = size of the viewer's bundle today; its quality is measured on the engine's `.spz` (12.1 / 7.3 /
  25.4 MB, the same content without the splats no view sees).

  | Model | Splats dropped (seen by no scoring view) | `.spz` in use MB | `.spz` PSNR (min) / SSIM / depth median / worst p95 mm | `.sog` MB | `.sog` PSNR (min) / SSIM / depth median / worst p95 mm |
  |---|---|---|---|---|---|
  | newRoomAttemptSadness `auto1` | 2,561 of 637,000 | 12.12 | 35.45 (32.88) / 0.9798 / 0.34 / 6.1 | **9.93** (-18 %) | **43.72** (41.26) / 0.9954 / 0.25 / 6.7 |
  | scan_009 `auto4` | 14,962 of 387,444 | 7.53 | 34.71 (31.72) / 0.9892 / 2.29 / 60.9 | **5.44** (-28 %) | **43.05** (39.18) / 0.9969 / 3.06 / 78.3 |
  | roomAttemptSadness2 `auto1` | 8,426 of 1,425,538 | 25.56 | 36.33 (32.52) / 0.9905 / 0.45 / 8.8 | **18.29** (-28 %) | **42.88** (39.89) / 0.9975 / 0.35 / 4.2 |

  Merged viewer (`next build` ok), headless Chrome: all four bundles of newRoom and scan_009 load; `.sog` next to `.spz`,
  looked at: same picture on newRoom; on scan_009 small colour differences at the default and top cameras. Screenshot
  difference `.sog` to `.spz` (not a quality score, UI included): 33.2 / 34.4 dB (newRoom, 3D / top), 32.2 / 30.5 dB
  (scan_009). Load time from localhost, bedroom, 3 repetitions: `.spz` 2.42 s, `.sog` 2.08 s median; after the last byte
  0.55 vs 0.80 s. The default camera of scan_009 stands against a wall and the top views look through floaters in **both** formats.
  **Not covered:** a phone, a slow link on this PC, off-path viewpoints (the dropped splats were unseen by the scoring
  views, not necessarily by a user walking elsewhere), measuring in a `.sog` bundle.
- **Verdict:** kept as an opt-in step (`COMPRESS=sog`, `scripts/compress_bundle.sh`). It reproduces Zaid's finding on this PC
  and on our models. The format stays open (OD-1). On scan_009 the `.sog` changes depth a little more than `.spz`.

### R-183 · 2026-12-01 · layout: our rule (R-180) and Umair's phantom-wall fix (R-159) together, nine models (layout only)
- **Who / machine:** Tayyab (agent) · RTX 3070 PC (in use for other things)
- **Branch / commit:** `exp/layout-combined` (worktree `../FYP-int`): `feature/auto-pipeline` + Umair's 4ff52d4 (cherry-picked)
- **Dataset:** the nine models of R-180, outputs in `dataset/layout_test_r165/` (gitignored; the file names keep the number
  planned first)
- **Command(s):** `dataset/r165_layout.sh`; baseline = R-180's own outputs (`layout_test_r148/after_*`: the same `layout.py`
  without Umair's fix)
- **Goal:** R-159 asks for Umair's fix on R-146 / R-144 (and R-136, v9_e2e, scan_009) before a merge; feeds D-105 (deadline
  2026-12-02 12:00). Does it drop any real wall on these models, and do the two rules disturb each other?
- **Start → end:** 2026-12-01 17:59:57 → 18:35:33 (35.6 min; memory nearly full, a Gradle build ran at the same time, so the
  times are not comparable with R-180's)
- **Errors during the run:** scan_3028, v9_e2e and R-069 exit 1 after `layout.json` (the `corners.jpg` crash on deleted
  keyframes, as in R-137 / R-180).
- **Result:** every key of `layout.json` against R-180:

  | Model | Dropped lines | Change |
  |---|---|---|
  | R-146 | 5.84 m (gap 3.38, area 25,496), 4.68 m (gap 3.62, area 15,118) | **worse:** closed → open, 6 → 7 walls (a false 1.90 m piece), end wall 4.40 → 3.79 m, a third "dimension" 3.978 m |
  | R-144 | 6.09 m, 4.68 m, 5.04 m | one wall 6.40 → 6.38 m, 4.367 → 4.369 m; same shape |
  | R-145 | 2.65 m (gap 1.62) | 9 → 8 walls, still open |
  | R-069 | 2.91 m (gap 2.58) | a wall 0.97 → 0.96 m, 2.685 → 2.684 m |
  | R-136 | 4.12 m, 4.68 m | identical |
  | v9_e2e, R-134, R-135, scan_3028 | none that matters | identical |

  Cause on R-146 (`--debug` candidates): the 4.68 m line used to merge with a 0.79 m furniture piece and was dropped with it as
  "front"; without it the 0.79 m piece becomes a wall. The plans of R-146 and R-144 were looked at.
- **Verdict:** rejected as it is (before and inside the merge): it breaks a closed room. Led to R-184.

### R-184 · 2026-12-01 · layout: Umair's phantom-wall test (R-159) applied later, nine models (layout only)
- **Who / machine:** Tayyab (agent) · RTX 3070 PC (in use for other things)
- **Branch / commit:** `exp/layout-combined` + a change written for this run (`dataset/layout_test_r184/code/layout.py`)
- **Command(s):** `dataset/r184.sh` (waits for R-183), the nine models and options of R-183; outputs `dataset/layout_test_r184/`
- **Goal:** R-183 shows that dropping phantom lines before the merge opens R-146's closed room (a 0.79 m furniture piece that the
  phantom line used to absorb becomes a wall). Same test (gap > 1.5 m and area < 5 %), but a phantom only loses the right to
  hide other surfaces and to become a wall. Does that leave all nine models as in R-180? (Scan #6, the case Umair's fix is
  for, is not on this PC: Umair has to run it there.)
- **Start → end:** 2026-12-01 18:35:37 → 19:07:37 (32.0 min)
- **Errors during the run:** the same three exit 1 after `layout.json` as in R-183.
- **Result:** against R-180: **R-146, R-144, R-136, v9_e2e, R-134, R-069, R-135 and scan_3028 identical in every key; R-145 loses the
  2.65 m piece** (gap 1.62 m, area 6,095; 9 → 8 walls, still open, height unchanged). Not tested: scan #6 (not on this PC), where
  Umair's version gave the L-shape (R-159); by construction a phantom line can no longer hide the walls behind it, but that is
  reasoning, not a measurement. Also not tested: a long real wall that is both weakly seen and broken.
- **Verdict:** kept, D-126 (`src/arcore3dgs/layout.py`, Umair's commit 4ff52d4 plus this change). Umair to run it on scan #6.

### R-185 · 2026-12-01 · Zaid's `webc` stage of `run_full.sh` on the RTX 3070 PC (Windows)
- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `feature/integration` (worktree `../FYP-int`)
- **Dataset:** a copy of R-136's `splat.ply`, `semantic_v10/`, `frames.json` (`dataset/webc_test/newRoomAttemptSadness`), and a
  copy of its web bundle in the worktree; R-136's own files are not touched
- **Command(s):** `dataset/r184.sh`: `GPU_EVERY=0 bash scripts/run_full.sh <copy> auto1 --from webc`
- **Goal:** does the stage run on Windows (Git Bash, `.cmd` launcher), and give R-182's numbers (9.93 MB, 43.72 dB)?
- **Start → end:** 2026-12-01 19:07:37 → 19:07:52 (failed), 19:08:12 → 19:08:27 (forced failure, as a test of the clean-up), 19:08:28 →
  19:09:06 (37 s, ok)
- **Errors during the run:**
  1. 19:07:52 webc — `OSError: [WinError 193] %1 is not a valid Win32 application` → cause: npm installs a Unix script
     `splat-transform` next to `splat-transform.cmd`; `writers._tool` took the `.cmd` only when the other did not exist → fix: on
     Windows the `.cmd` is preferred (resolved: yes)
  2. 19:07:52 webc — the failed stage left `_floor.ply` (25 MB) in the bundle folder, which the viewer serves and
     `publish_scan.py` publishes → fix: `run_full.sh` removes `_*.ply` there when the stage fails (resolved: yes, checked by
     taking the encoder away: warning, `.spz` kept, no `_*.ply`, "all done")
- **Result:** after the fixes: `.sog` 9.92 MB (`.spz` 12.12), 43.71 dB (min 41.06), SSIM 0.9955, depth median 0.25 mm, worst-view
  p95 6.7 mm (R-182: 9.93 MB, 43.72 dB); `scan.json` points to the `.sog` files, the `.spz` are in `web_spz/`, exit 0.
- **Verdict:** kept.

### R-186 · 2026-12-01 · scan_009, SfM only: SIFT with contrast-enhanced feature images (CLAHE) and / or a lower peak threshold

- **Who / machine:** Tayyab (agent; Tayyab: "start 1-8", item 5) · RTX 3070 PC (in use for other things)
- **Branch / commit:** `feature/robust-capture` (`sfm_colmap.py --enhance / --extract_args`, `enhance.py`, new)
- **Dataset:** scan_009_057ed3beb4fc, the 894 keyframes of R-142 (`work_e1vis`)
- **Command(s):** `dataset/night_r186.sh`: `sfm_colmap.py --pairs arcore --retrieval 20 --stage {extract, match, map}` five times
  (control; `--enhance clahe`; peak threshold 0.002 instead of 0.00667; both; `level_clahe` + peak), then
  `dataset/sfm_probe_r186.py`
- **Goal:** does SIFT place more of a low-texture recording without ALIKED's unclear licence (OD-17)? Judged by the frames whose
  rotation the gyroscope confirms (frame score <= 2 deg, `gyro_check.py`), not by placed frames: measured before this run on
  the same keyframes, R-135's SIFT model places 409 (45.7 %), 337 of them gyro-confirmed (37.7 %); R-145's ALIKED model places
  761 (85.1 %), 472 confirmed (52.8 %). The gyro checks rotation within 1 s only, not position or scale.
- **Start → end:** 2026-12-01 20:27:49 → 21:26:15 (58.4 min); per variant extract + match + map: control stopped after 33 s,
  clahe 483 s, peak 512 s, clahe + peak 1274 s, level_clahe + peak 1084 s (unit tests and a browser ran at the same time)
- **Errors during the run:**
  1. 20:28:21 control, matching: COLMAP aborts, `essential_matrix.cc:252] Check failed: cam_rays1_with_jac.size() >= kMinNumSamples
     (4 vs. 5)` (11564 of 11864 pairs done) → cause: a pair with almost no matches in the essential-matrix refinement → fix:
     `colmap_match` in `sfm_colmap.py` starts the matcher again, finished pairs are kept (102f858; resolved, tested with a fake COLMAP).
     The control was not repeated: the same keyframes and settings gave 409 placed twice before (R-135, R-142).
- **Result:** (gyro-confirmed = frame score <= 2 deg; 894 keyframes)

  | Variant | Placed | Gyro-confirmed | Pair error median / p90 | 3D obs per camera |
  |---|---|---|---|---|
  | SIFT, R-135's model | 409 (45.7 %) | 337 (37.7 %) | 0.43 / 6.4 deg | 74 |
  | ALIKED, R-145's model | 761 (85.1 %) | 472 (52.8 %) | 1.04 / 14.7 deg | 61 |
  | `--enhance clahe` | 235 (26.3 %) | 218 (24.4 %) | 0.45 / 2.4 deg | 93 |
  | peak 0.002 | 536 (60.0 %) | 413 (46.2 %) | 0.63 / 6.3 deg | 57 |
  | clahe + peak 0.002 | 779 (87.1 %) | 616 (68.9 %) | 0.79 / 6.7 deg | 46 |
  | **level_clahe + peak 0.002** | **801 (89.6 %)** | **650 (72.7 %)** | 0.72 / 6.3 deg | 55 |

  CLAHE alone is worse (ten components, the largest 235 frames); with the lower threshold the model is nearly one piece (801 / 8 / 4).
  Only rotations within 1 s are checked: position and scale are not, 151 placed frames are not confirmed, and it is one recording.
- **Verdict:** inconclusive. First written (2026-12-01 21:27) as "kept, better than ALIKED"; **withdrawn at 22:05**: the gyro check only
  looks 1 s ahead. The level_clahe + peak model is globally wrong (gravity tilt median 39 deg, p90 164 deg, i.e. parts upside
  down; gyro over 15 s 136 deg off). Its image matches are good (R-191), its camera model is not. `--weak_sift` stays off; its choice by the
  1 s check is not reliable.

### R-187 · 2026-12-01 · newRoomAttemptSadness under simulated light, SfM only (lighting test)

- **Who / machine:** Tayyab (agent; "start 1-8", item 6) · RTX 3070 PC (in use for other things)
- **Branch / commit:** `feature/robust-capture` (`relight.py`, new)
- **Dataset:** newRoomAttemptSadness, the 1005 keyframes of R-136 / R-142 (`work_e1vis`); copies and results on C: in
  `dataset/relight_r187/` (the room itself is on G:, 10.9 GB free)
- **Command(s):** `dataset/night_r187.sh` (after R-186): `relight.py --mode dim | jumps | cast | blown` (dim: -2.5 stops with noise;
  jumps: +-1.25 stops every 8 s and -2 stops in the second half; cast: warm - cold every 20 s; blown: +1.75 stops every other
  6 s), then `sfm_colmap.py --pairs arcore --retrieval 20 --stage {extract, match, map}` on a control (original images) and the
  four copies, and on dim / jumps again with SIFT peak threshold 0.002; `sfm_probe_r186.py`, `sfm_compare.py` against R-136
- **Goal:** what does changing light do to the cameras? No recording we have is dark or overexposed (quality.csv of four
  recordings, 2026-12-01: no frame under the app's "too dark" limit of 35). A simulation: no longer exposure, no shadows, no
  lamp glare; it does not replace a dim recording.
- **Start → end:** 2026-12-01 21:26:24 → 21:40 paused → ended 23:45
- **Errors during the run:**
  0. 23:45 the suspended control was ended and the queue restarted (`dataset/night_r188c.sh`: R-188, R-190, then R-187 with the five
     base cases, without the peak-threshold cases); checked with `camdiag_r191.py` (gravity, gyro to 15 s, loops), not the 1 s check
  1. 21:40 paused, resume time still open on 2026-12-01 22:05 (Tayyab: "pause current runs"): control, mapping; `colmap.exe` and its Python process suspended, not killed
     (`dataset/pause_runs.py`); times of this run include the pause
- **Result:** none
- **Verdict:** stopped in the control; no lighting case was run
- **Queued again 2026-12-03 00:30** in `dataset/night_q3.sh` / `queue_q3.txt` (after R-225).

### R-188 · 2026-12-01 · newRoomAttemptSadness: the merged code from the raw video, everything new switched on (`auto7`)

- **Who / machine:** Tayyab (agent; "start 1-8", item 8) · RTX 3070 PC (in use for other things)
- **Branch / commit:** `feature/robust-capture` @ eb9c73a or later
- **Dataset:** newRoomAttemptSadness; the work folders are junctions to `dataset/r188/` on C:
- **Command(s):** `dataset/night_r188.sh`: `scripts/run_full.sh dataset/newRoomAttemptSadness auto7 -- --auto --weak_sift
  --recorded_exposure --split offpath_test_auto1.txt`, `eval_align.py`, `tape_check.py`
- **Goal:** nothing got worse on a good room: R-136 25.33 dB on the same held-out frames, tape -1.86 %. Also the first run of the
  merged code from a raw video (STATUS: not done since the merge of 2026-12-01). The room has no `camera.csv`, so the recorded
  exposure cannot change it; `--weak_sift` only acts when normal SfM does not place the recording.
- **Start → end:** 2026-12-01 23:45:07 → 2026-12-02 00:10:11 (select 2.45 min; R-192 ran at the same time on 3 threads)
- **Errors during the run:**
  1. 00:10:11 sfm, `model_converter`: CalledProcessError, exit 1 → cause: at the moment the run was stopped, most likely the stop itself (not verified)
- **Result:** no model; capture check passed, SfM mapping placed 1005 of 1005
- **Verdict:** stopped by Tayyab ("ok stop"); resume with `--from sfm`
- **Resumed:** 2026-12-02 00:50:40 at `sfm` (`dataset/night_r188d.sh`, commit aaa4b70; Tayyab: "ok resume ... you have the entire night"); two CPU agents
  (R-193, R-194) run at the same time, so its stage times are not comparable. The verdict above is of the stopped part.
- **Result of the resumed run:** exit 0, 2026-12-02 00:50:40 → 02:43:12 (112.5 min; evaluation and tape to 02:52:49). Stage minutes: select 2.45 (first part), sfm
  21.93, densify 2.09, prior 2.16, init 19.38, train 39.86, ply 1.11; layout 6.1, sem2d 15.3, sem3d 0.4, verify 0.3, sem3d2 0.3, mesh 0.7, meshlabels 1.8,
  web 0.1, webc 0.8. CPU agents ran at the same time. Held-out, same 62 frames as R-136: raw 24.55 (24.61), aligned 25.44 (25.34); SSIM 0.8165 / 0.8351; test
  camera correction 0.14 deg median. Room 6.576 x 4.371 m (tape -1.85 %; R-136 -1.86 %), closed, height 2.771 m (2.811). `quality.json`: scale ok, no
  warnings. Started at aaa4b70: the camera check of 31b67d9 was not part of it.
- **Found:** the layout has a 4 cm "wall 4" at a corner (corner angles 57.5 and 31.7 deg): a remnant that a filter should drop.
- **Clean test of R-195's `wall_refine.py` (a model its rules never saw):** room length 6.576 → 6.647 m (tape -1.85 → -0.79 %), width 4.371 → 4.411: only two of
  five walls moved, because moving the other two would turn the 4 cm remnant inside out. Worse than R-195's -0.06 % on the layouts it was chosen on.
- **Verdict of the resumed run:** kept.

### R-189 · 2026-12-01 · scan_009: `--auto --weak_sift` from the raw video (`auto8`)

- **Who / machine:** Tayyab (agent; item 5) · RTX 3070 PC
- **Branch / commit:** `feature/robust-capture` @ eb9c73a or later
- **Dataset:** scan_009_057ed3beb4fc, raw video, R-128's split
- **Command(s):** `dataset/night_r188.sh`: `scripts/run_full.sh dataset/scan_009_057ed3beb4fc auto8 -- --auto --weak_sift --split
  s10_test.txt`, `eval_align.py`
- **Goal:** the low-texture recording without ALIKED, end to end: R-135 (SIFT) 23.07, R-145 (ALIKED) 25.68 on the 61 common frames
- **Start → end:** not run
- **Errors during the run:** none (not run)
- **Result:** none
- **Verdict:** cancelled 2026-12-01 23:45 before it started: its choice between two SfM solutions uses the 1 s gyro check that R-191 showed to
  be unreliable (the agent's recommendation; Tayyab: "ok resume")

### R-190 · 2026-12-01 · scan_009: training with the recorded exposure times on R-145's cameras (`auto9`)

- **Who / machine:** Tayyab (agent; item 7) · RTX 3070 PC
- **Branch / commit:** `feature/robust-capture` @ eb9c73a or later
- **Dataset:** scan_009_057ed3beb4fc; cameras, priors and start cloud copied from R-145 (`work_auto4_sfm`)
- **Command(s):** `dataset/night_r188.sh`: `blur_motion.py --exposure 0.01999 --per_frame_exposure`, then `run_full.sh ... auto9 --from
  train -- --auto --recorded_exposure` (`SEMANTICS=0`), `eval_align.py`
- **Goal:** only the exposure differs from R-145 (25.68): the phone's recorded times (median 20.0 ms) instead of 1/45 s for every frame
- **Start → end:** not run
- **Errors during the run:**
- **Result:** none
- **Verdict:** not started (stopped by Tayyab)
- **Queued again 2026-12-03 00:30** in `dataset/night_q3.sh` / `queue_q3.txt` (after R-225).

### R-191 · 2026-12-01 · scan_009: gravity and gyro-gated pairs in the global mapper, on R-186's level_clahe + peak matches (CPU)

- **Who / machine:** Tayyab (agent; after Tayyab's look at R-145: duplicated walls / doors) · RTX 3070 PC, CPU (the GPU runs are paused)
- **Branch / commit:** `feature/robust-capture`, `dataset/r191_gravity.py`
- **Dataset:** scan_009_057ed3beb4fc, database of `work_lt_levelpeak`
- **Command(s):** `python dataset/r191_gravity.py`; checked with a camera diagnosis (loops, gravity, gyro over 1 / 5 / 15 s)
- **Goal:** measured before this run: R-186's level_clahe + peak model is locally good but globally wrong (gravity tilt median 39 deg, p90
  164 deg; gyro over 15 s 136 deg off): parts of it are upside down, which R-186's 1 s check cannot see. R-145's final cameras have the right
  rotations (gravity 1.7 deg, gyro over 15 s 1.7 deg) but wrong positions (pairs over 15 s apart: 14.9 px median, 22 % under 4 px). Do
  gravity (COLMAP `ra_use_gravity`) and rejecting pairs the gyro contradicts give both?
- **Start → end:** 2026-12-01 about 21:47 → 21:55:27 (part 1), about 21:58 → 22:05:24 (part 2, `dataset/r191b_known_rot.py`); start
  times from the files' times. Then stopped (Tayyab: "ok stop at next pause point").
- **Errors during the run:** none; `known.db` lost 890 of 7439 pairs to the 12-inlier limit (rotation moved by the fit: p90 7.4 deg).
- **Result:** 894 keyframes. Pairs = verified matches of R-186's database, checked against R-145's rotations (gyro in between):
  inside the limit 99.5 % (under 2 s), 98.5 % (2 - 15 s), 97.9 % (15 - 60 s), 96.4 % (over 60 s); with a random rotation 27 - 53 %, so the test
  separates but is not sharp for long pairs. COLMAP's own rotation averaging marks 1356 of 7374 pairs as wrong (gated + gravity).

  | Model | Frames | Gravity tilt median / p90 | Gyro over 15 s median / p90 | Pairs over 15 s (ALIKED's, independent) under 4 px |
  |---|---|---|---|---|
  | R-145 final (shown in the viewer) | 673 | 1.7 / 3.0 deg | 1.7 / 3.0 deg | 36 % of the placed (median 6.6 px); R-186's pairs 22 % (14.9 px) |
  | R-186 level_clahe + peak | 801 | 39 / 164 | 136 / 180 | 79 % |
  | + gravity | 414 + 236 + 99 + ... | 1.4 / 3.7 (largest) | 3.7 / 29 | 73 % |
  | gated pairs, no gravity | 801 | 40 / 122 | 117 / 155 | 77 % |
  | gated + gravity, piece 1 | 414 | 1.2 / 3.5 | 6.1 / 30 | 78 % |
  | gated + gravity, piece 2 | 236 | 1.5 / 4.4 | 2.4 / 8.1 | 95 % |
  | gated + gravity, piece 3 | 99 | 1.8 / 4.4 | 9.7 / 12 | none |
  | known rotations written into the pairs + gravity | 367 + 217 + 79 + 17 + ... | not measured | not measured | not measured |

  Also measured on the held-out scores (`eval_r145.csv`, `eval_r136.csv`): the alignment of the test camera moves it 1.21 deg
  (p90 9.8 deg) on scan_009 and adds 4.0 dB (21.07 → 25.10 on 69 frames); on newRoom 0.15 deg and 0.7 dB. The 25.68 of R-145 therefore
  hides misplaced cameras; the raw score should be reported next to it.
- **Verdict:** inconclusive. R-145's rotations are right and its positions wrong (the same place at different times is off by 6.6 - 14.9 px):
  the cause of the duplicated walls and doors. Not tried: positions solved with R-145's rotations held and R-186's pairs as loops.

### R-192 · 2026-12-01 · scan_009 cameras: rotations corrected at revisited places, then positions (CPU)

- **Who / machine:** Tayyab (agent; "ok resume") · RTX 3070 PC, CPU with 3 threads (R-188 on the GPU)
- **Branch / commit:** `feature/robust-capture`, `dataset/r192_loops.py`
- **Dataset:** scan_009_057ed3beb4fc, R-191's gated pairs of R-186's level_clahe + peak matches; start rotations: R-145
- **Command(s):** `python dataset/r192_loops.py`, then `camdiag_r191.py` with ALIKED's matches (R-145's database, not used here)
- **Goal:** `rot_sfm.py` integrates the gyro once over 188 s and never corrects it at revisited places (its direction residual p90 is 47 deg in
  R-145). Rotation averaging over gyro steps + loop pairs + gravity, then positions. Better than R-145 (pairs over 15 s apart on ALIKED's
  matches: median 6.6 px, 36 % under 4 px) before anything is trained. Also fixes part 2 of R-191, whose robust loss also acted on the prior.
- **Start → end:** 2026-12-01 about 23:47 → 2026-12-02 about 00:08 (start from file times)
- **Errors during the run:**
  1. `r192c_mapper.py` stopped at `project.ini` in the output folder (FileNotFoundError) before its stricter variant: that variant was not run
- **Result:** 1043 loop rotations. Heading does not drift (yaw median about 0 for every place pair). Tilt error, which gravity fixes: 0.5 - 2.2 deg
  for 0 - 20 s with 170 / 180 s, 60 / 70 with 170, 90 with 140; 2.5 - 8.8 deg for nearly all pairs with 110 s or 150 s: most likely look-alike
  places matched to each other. 9 clean place pairs kept (10 s bins; chosen on the same matches), 1020 image pairs removed. On ALIKED's
  matches over 15 s apart between clean places (553 pairs):

  | Model | Frames | Error median | Under 4 px (of placed / of all) | Gravity tilt median | Gyro over 15 s median / p90 |
  |---|---|---|---|---|---|
  | R-145 (ALIKED is its own input) | 673 | 7.1 px | 42 / 33 % | 1.7 deg | 1.7 / 3.0 deg |
  | own positions, tight / mid accelerometer | 894 | 9.0 / 5.2 px | 36 / 46 % of all | 0.8 deg | 0.9 / 1.7 deg |
  | R-191 gated + gravity, piece 1 | 414 | 1.0 px | 93 / 63 % | 1.2 deg | 6.1 / 29.6 deg |
  | clean pairs + gravity, piece 0 | 141 | 1.0 px | 100 / 51 % | 0.8 deg | 2.2 / 17.5 deg |
  | clean pairs + gravity, piece 1 | 84 | 1.5 px | 97 / 31 % | 0.6 deg | 0.9 / 1.0 deg |
  | clean pairs + gravity, piece 2 | 191 | 0.9 px | 89 / 7 % | 1.2 deg | 2.9 / 9.9 deg |

  The clean SfM is eight pieces of 29 - 191 frames (757 of 894); they are not joined. R-191's figures for pairs over 15 s include the look-alike
  places, so its "22 % / 36 %" for R-145 is too pessimistic; the clean value is 42 %. A pair error cannot see scale.
- **Correction 2026-12-02 (R-193):** the pairs at 110 / 150 s are real revisits, not look-alike places; the "clean" figures below / above are a selection.
- **Verdict:** inconclusive, stopped by Tayyab. Next: join the pieces with the gyro, gravity and accelerometer between them; nothing trained.

### R-193 · 2026-12-02 · scan_009: one metric camera model from the clean pieces of R-192 (CPU)

- **Who / machine:** Tayyab (subagent; "create other agents if needed") · RTX 3070 PC, CPU, 3 threads
- **Branch / commit:** `feature/robust-capture`, `dataset/r193_*.py`
- **Goal:** pieces, gyro, accelerometer, ARCore segments and clean loops in one model; judged by gravity, gyro to 15 s, held-out loops, scale
- **Start → end:** 2026-12-02 00:51 → about 02:28 (97 min; 3 threads, briefly more)
- **Errors during the run:** (subagent's list) KLT array layout, GP stopping at once, MemoryError in s3, s7 rescaling the model to 0.58 (killed, scale held):
  all worked around in its own scripts. An intermediate model had every loop at 1 px and metre-sized jumps: loop error cannot see them.
- **Result:** `dataset/scan_009_057ed3beb4fc/work_r193/sfm_well` (A: SIFT + KLT + IMU, 705 frames), `sfm_all` (894, 189 weak), `sfm_b_well` (with ALIKED).
  Visual-inertial BA in `dataset/r193_lib.py`: rolling shutter, pre-integrated gyro + accelerometer between all keyframes, bias knots, IMU-camera
  rotation, lever arm, time offset, intrinsics. Checked by the coordinating agent: `camera_check.py` confirms 705 of 705 (893 of 894); the top view
  shows one room instead of R-145's overlapping parts. The rest is the subagent's measurement.

  | Check (true frame times) | R-145 (673) | A (705) |
  |---|---|---|
  | ALIKED pairs >= 15 s, all 1034 (independent of A): median, < 4 px of placed / of all | 6.57 px, 36.5 / 28.2 % | 1.56 px, 91.0 / 87.5 % |
  | own held-out pairs >= 15 s, the 204 R-192 removed as look-alike | 25.9 px, 11.4 % | 1.20 px, 96.0 % |
  | gravity tilt median / p90 | 1.72 / 3.22 deg | 0.95 / 2.28 deg |
  | gyro 15 s / 60 s median | 1.86 / 2.56 deg | 0.82 / 1.04 deg |
  | accelerometer, 3 s windows: correlation, m per unit | 0.78, 0.49 | 0.98, 1.04 (part of the BA, not independent) |

  - **R-192 was wrong:** the pairs at 110 / 150 s are real revisits (same AC, curtain, socket in the images); R-145's 42 % "clean" value used that filter.
  - **True frame times are in the mp4** (stream 1, field 2.5): frames.json `pts` differs by -89 ms on scan_009, -62 ms on newRoom. Rolling shutter runs along
    the rows, 19 ms (R-087's probe said columns).
  - Scale trusted to about 20 % only (accelerometer 1.02, ARCore where it fits 1.19; local minima; partly by construction). 36 - 52 s (77 frames) rests on
    the IMU. Hand-driven on this one recording: no pipeline stage yet. `meta.npy` came from a throwaway script.
- **Verdict:** kept; training: R-199.

### R-194 · 2026-12-02 · Metric scale: where its error comes from, repeatability over existing models (CPU)

- **Who / machine:** Tayyab (subagent) · RTX 3070 PC, CPU, 2 threads
- **Branch / commit:** `feature/robust-capture`, `src/arcore3dgs/scale_check_metric.py` (new)
- **Goal:** a repeatable scale from the recording alone; the tape is looked at once, at the end
- **Start → end:** 2026-12-02 about 00:51 → 01:23 (32 min, 2 threads, next to R-188)
- **Errors during the run:** none reported
- **Result:** checked by the coordinating agent: the 20 tests pass; R-142's artefact reproduced with other code (one fit 0.228 m median, trimmed
  0.5 cm; `sfm_compare.py`'s new robust fit 0.64 cm, 982 of 1005 cameras). The rest is the agent's measurement (`dataset/scale_r194/`).
  - **Scale:** six sources (Sim3, 10 s windows, ARCore stretches, ARCore points, ARCore depth, accelerometer) on 12 newRoom and 3 bedroom
    models: combined factor 0.994 - 1.005, sigma about 0.6 %, verdict "ok, no correction is justified" on all. Implied size over the 8 sound
    newRoom runs: current method 0.09 % std / 0.30 % range (camera Sim3) or 0.26 / 0.82 (local), combined 0.18 / 0.54 or 0.17 / 0.46: no clear
    gain. scan_009 and scan_3028: scale unknown to worse than 5 %. About 25 variants looked at, chosen on repeatability.
  - **Tape (6.700 m, at the end):** layout 6.553 - 6.617 (-2.2 to -1.2 %); SfM-point walls on 7 sound runs 6.686 m on average (-0.21 %, std
    0.34 %); with the combined factor -0.19 %, std 0.52 %.
  - **Layout:** same cameras, different layouts differ by 0.9 %. Of 24 long walls 23 have their SfM points 1 - 10 cm behind the layout plane
    (bedroom too). Expected minus median depth 1 - 9 cm towards the camera on auto1 / auto5, none on v9e2e.
  - **Artefacts in the records:** P&S 4.15 / 4.16 (0.981 / 0.973 / 0.953 → 0.999 / 0.998 / 1.006 with a robust fit), R-142's 0.23 m, R-141's medians
    (0.245 / 0.690 → 0.038 / 1.033; bedroom 0.138 / 0.337 → 0.038 / 0.189 m: ARCore is close most of the time and jumps 1.17 m at 53.9 s).
  - **Clock:** ARCore's pose belongs to PTS + 62 ms on newRoom (ARCore and gyro agree), 42 - 48 ms on the bedroom; effect on the scale <= 0.1 %, on
    keyframe choice and blur terms not measured.
  - Not verified: absolute scale beyond one taped room; what a median depth in `layout.py` does.
- **Verdict:** kept: no scale correction; `scale_check_metric.py` as a check. Next: wall positions (R-195).

### R-195 · 2026-12-02 · Wall positions from SfM points and Gaussian centres (`wall_refine.py`)

- **Who / machine:** Tayyab (subagent) · RTX 3070 PC, CPU, 2 threads
- **Branch / commit:** `feature/robust-capture`, `src/arcore3dgs/wall_refine.py` (new), `dataset/r195_*.py`
- **Goal:** the walls of a finished layout moved to the true surface; judged by repeatability over runs and layouts, tape once at the end
- **Start → end:** 2026-12-02 about 01:25 → 01:58 (33 min, 2 threads, next to R-188)
- **Errors during the run:** none reported
- **Result:** the subagent's measurements; the coordinating agent ran its 29 tests (pass).
  - **Cause (corrects R-194):** the splat surface of plain walls bulges into the room: 1 cm off within 15 cm of texture, 5 - 10 cm at 0.8 - 1.5 m, up
    to 10 - 20 cm beyond (expected depth is secondary). R-194's "Gaussian-centre walls" are no valid evidence (hidden Gaussians, door leaves).
  - **Method:** SfM points above 1.2 m near the layout's wall decide the offset (nearest strong peak), the model's surface at the same cells must
    agree within 3 cm; offset only; a wall without good evidence stays, with the reason.
  - **newRoom, 8 layouts, 4 SfM runs:** length 6.553 - 6.675 → 6.673 - 6.717 m (tape 6.700), width 4.358 - 4.429 → 4.435 - 4.458. Wall 3 gets worse
    (0.77 → 1.16 cm std). Height does not improve. The rules were chosen on these same layouts (60 settings, by their spread, not by the tape).
  - **Bedroom:** two walls per run move (-7.2 / -6.6 cm agree between runs); not taped. scan_3028, scan_009: nothing moves. 54 layouts, no crash.
  - Labels follow the rendered surface: the refined layout is for numbers (dimensions, areas, plan), not for `semantic3d.py` / `mesh_labels.py`.
- **Verdict:** kept, not called by the pipeline yet; a second taped room is needed before it is on by default. Next: the bulge itself (R-198).

### R-196 / R-197 · 2026-12-02 · newRoomAttemptSadness: training without camera refinement; with clock-corrected blur velocities

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `feature/robust-capture` @ 31b67d9; `dataset/r196_train.py`, `dataset/night_r196.sh`
- **Dataset:** R-188's cameras, priors, split and start cloud (`work_auto7_sfm`)
- **Command(s):** `r196_train.py nopose` (R-196: no `--pose_opt`), `r196_train.py clock` (R-197: `blur_motion.py` reads every ARCore pose 64 ms
  later, the offset of R-194, measured again on these cameras: 64 ms, residual 0.13 deg), `eval_align.py`, `layout.py`
- **Goal:** raw (unaligned) held-out PSNR / SSIM against R-188: the automatic recipe lost 0.55 dB raw against v9 (R-136 24.61, v9_e2e 25.16; other
  differences too), and the gap between raw and aligned is 0.7 dB. One difference at a time. One run each: no repeat to measure the noise.
- **Start → end:** R-196 2026-12-02 03:42:19 → 04:13:34; R-197 04:26:28 → 04:58:35 (evaluation and layout after each)
- **Errors during the run:** none
- **Result:** same 62 held-out frames as R-188. R-196 (no `--pose_opt`): raw 25.36 (R-188 24.55; 54 of 62 frames better), aligned 25.55 (25.44), SSIM
  0.834 / 0.836 (0.817 / 0.835); layout 6.577 x 4.377 m, 2.788 m. R-197 (blur velocities at +64 ms): raw 24.53, aligned 25.41, SSIM 0.818 / 0.836; layout
  6.603 x 4.367 m plus a false third dimension 4.727 m. One run each, no repeat.
- **Verdict:** R-196 kept as evidence: `--pose_opt` (R-120, chosen on scan_009 with the sensor chain) costs 0.8 dB raw where SfM cameras are good; whether `--auto` should drop it for the normal route is Tayyab's decision (OD-23). R-197 rejected.

### R-198 · 2026-12-02 · Plain walls bulge into the room: the depth priors, corrected by planes known before training (CPU part)

- **Who / machine:** Tayyab (subagent) · RTX 3070 PC, CPU, 2 threads
- **Branch / commit:** `feature/robust-capture`, `src/arcore3dgs/plane_consistency.py` (new), `dataset/r198_*.py`
- **Goal:** verify the cause of R-195's bulge; correct the priors only where SfM supports a plane; judged on held-out SfM points and by eye
- **Start → end:** 2026-12-02 about 02:00 → 05:15 (stopped by the usage limit), resumed 20:30 → 20:33
- **Errors during the run:** 05:15 the subagent stopped on the usage limit ("monthly spend limit"); resumed at 20:30, no work lost
- **Result:** subagent's measurements; the coordinating agent ran the 16 tests (pass) and read `dataset/r198_train.py`.
  - **Cause:** the per-frame DA3 priors are 5 - 17 cm off the SfM wall planes on plain walls; far from texture (0.8 - 1.5 m) the rendered surface and the
    fused prior are off in the same direction on 5 of 5 walls (newRoom wall 1: per cell |render - prior| median 1.4 cm). Near texture the photometric
    loss wins. Frames disagree: per-cell spread 3 - 17 cm. Verified as a contributor; its share of the bulge needs the training.
  - **`plane_consistency.py`:** planes from SfM points only (floor / ceiling levels, walls in three passes, gravity prior, uncertainty); per-cell and
    per-pixel gates (relief, points in front / behind, rays through doorways, connectivity, >= 2.2 m2, view angle, trend); untouched pixels bit-identical.
  - **Held-out SfM points (30 %, fixed first), changed pixels, median old → new cm:** newRoom walls 3.0 / 11.3 / 11.8 → 0.6 / 1.5 / 1.4 (near / mid / far
    from texture; 257 / 24 / 9 points), floor 1.7 → 0.6; bedroom wall 1.0 → 0.3, floor 1.8 → 1.1. Worse by > 3 cm: 0.4 / 0.2 % of changed pixels.
    Changed: 26.7 % (newRoom), 15.0 % (bedroom), 0 % (scan_009). Ceiling never supported, never changed.
  - **Risks:** a step at the border of corrected pieces (median 7.8 cm on newRoom); framed pictures flattened 2 - 4 cm (about 20 % of checked pieces);
    0 of 40 checked pieces on a wrong surface. Rules were added after looking at the same recordings' sheets, not at the reported numbers or the tape.
- **Verdict:** kept as a module, off by default; training R-221.

### R-199 · 2026-12-02 · scan_009: training on R-193's cameras (`auto10`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `feature/robust-capture`; `dataset/night_r199.sh`
- **Dataset:** scan_009_057ed3beb4fc; cameras A (SIFT + KLT + IMU, no ALIKED), 701 frames after the export, 57 of R-128's 69 held-out frames present
- **Command(s):** `sfm_colmap.py --stage undistort / export --sim3 none`, `run_full.sh ... auto10 --from export -- --auto --split s10_test.txt`, `eval_align.py`
- **Goal:** raw and aligned held-out PSNR on the frames shared with R-145 / R-128 (raw 21.3), and the look: duplicated walls gone?
- **Start → end:** 2026-12-02 02:53:02 → 03:36:54 (43.9 min), eval to 03:42:19
- **Errors during the run:** none
- **Result:** `gs_auto10`, 701 frames trained (route "sensor path" by the analyzer but `--from export`: the sensor chain did not run). Held-out
  (57 of R-128's 69 frames are in the model): raw 22.99, aligned 25.72, SSIM 0.880 / 0.916, correction 0.53 deg. On the 56 frames shared with R-145 and
  R-128: raw 22.91 / 21.02 / 20.77, aligned 25.68 / 25.44 / 23.98. Layout: closed, 3.81 x 2.69 m, height 2.73 m (warning: ceiling taken as the strongest
  candidate). `quality.json`: doubtful (15 % of the cameras agree with ARCore: ARCore tracked a quarter of this walk). Scale from the accelerometer, ~20 %.
  Not yet looked at in the viewer.
- **Verdict:** kept: the best scan_009 model so far by every measure; its cameras were made by hand (R-193), R-200 is the pipeline version.

### R-200 · 2026-12-02 · The visual-inertial cameras of R-193 as an unattended stage (`vi_path.py`, `frame_times.py`)

- **Who / machine:** Tayyab (subagent) · RTX 3070 PC, CPU, 3 threads
- **Branch / commit:** `feature/robust-capture`, new files only
- **Goal:** no hand-set factors; scan_009 again, newRoom (also with stretches of matches removed), bedroom, scan_3028; scale checked on newRoom
- **Start → end:** 2026-12-02 about 02:35 → 05:15 (stopped by the usage limit), 20:30 → about 21:40
- **Errors during the run:** development runs counted by the subagent: scan_009 three (one stopped: its first join shrank components), newRoom blind four
  (focal length sent to 1.5, then to 9223 on a 180 deg axis candidate: fixed with bounds and choice by starting cost; one stopped for a stale KLT cache).
- **Result:** new `frame_times.py`, `vi_path.py`, `vi_ba.py`, `vi_init.py`, `vi_tracks.py`, 21 tests (pass here). Unattended, identical settings:
  scan_009 (full database of R-186): 796 of 894 placed, camera_check 794 confirmed (coordinator's check: gyro 15 s 0.51 deg, tilt 0.93 deg), 2.6 cm
  median from R-193's hand-made cameras, scale 0.982 of them (starts agree, uncertainty 2.5 %), 13 min. newRoom: 992 of 1005, 1.0 cm from SfM (robust),
  accelerometer scale 0.9 % small against the ARCore-scaled SfM, 38 min. newRoom with 85 s of matches removed: seen frames 0.8 cm; scale 1.3 % off
  (claimed 0.8 %). IMU alone over a gap: ~3 cm at 10 s, 13.5 cm median at 25 s, 82 cm at 50 s; frames > 2 s from image support are left out.
  sensor_path.py's scan_009 cameras are 0.69 m (median) from R-193. Frame times: pts are 45 - 86 ms early on all four recordings; rolling shutter along
  rows, ~19.3 ms, on scan_009 and newRoom. Not run: bedroom, scan_009 from the plain SIFT database; scan_3028 has no database.
- **Verdict:** kept; wired into `run_v8.py` as `--vi_path` (sensor route only, sensor_path.py as fallback), off by default; end to end: R-222.

### R-220 · 2026-12-02 · roomAttemptSadness2: camera refinement in training or not, second room for OD-23

- **Who / machine:** Tayyab (agent; "ok resume", 2026-12-02 20:29) · RTX 3070 PC
- **Branch / commit:** `feature/robust-capture` @ 8e2efbd; `dataset/r201_train.py`, `dataset/night_r201.sh`
- **Dataset:** roomAttemptSadness2, R-134's cameras, priors, start cloud; held-out split by `make_split.py` (6 x 3 s, new: R-134 had none)
- **Command(s):** `r201_train.py nopose`, `r201_train.py pose` (only `--pose_opt` differs), then `eval_align.py` on both
- **Goal:** does R-196's +0.8 dB raw without `--pose_opt` hold on another room? One run per arm.
- **Start → end:** 2026-12-02 20:30:12 → 23:51:10. nopose 20:30 → 21:41, pose 21:41 → 23:21 (the user played a game on the same GPU: times not comparable),
  evaluation 23:21 → 23:51
- **Errors during the run:** none
- **Result:** split by `make_split.py`: 976 train / 68 held out (6 x 3 s). `eval_r201.csv`: without `--pose_opt` raw 23.23 / aligned 23.36 dB, SSIM 0.9224 / 0.9239,
  test-camera correction 0.07 deg; with it raw 21.80 / aligned 23.39, SSIM 0.8824 / 0.9204, correction 0.18 deg. 56 of 68 frames better without.
- **Verdict:** kept: two rooms of two (newRoom +0.81, bedroom +1.43 dB raw; aligned equal) favour training without camera refinement where SfM placed the
  recording. Recommendation for OD-23: `--auto` drops `--pose_opt` on the normal route. Tayyab decides.

### R-221 · 2026-12-02 · newRoomAttemptSadness: R-196's recipe (no `--pose_opt`) with R-198's plane-corrected priors (`planes_nopose`)

- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `feature/robust-capture`; `dataset/r198_train.py planes_nopose`, `dataset/night_r198t.sh`
- **Dataset:** R-188's cameras, start cloud, split; priors `dataset/plane_r198/auto7_all/priors` (all SfM points)
- **Goal:** against R-196 (raw 25.36): flatter walls (rendered offset far from texture, R-188 +6.4 cm), raw PSNR not worse by more than ~0.3 dB, seams?
- **Start → end:** 2026-12-02 23:51:38 → 2026-12-03 00:34:00 (42.4 min); evaluation and layout to 00:55:11
- **Errors during the run:** none
- **Result:** same 62 frames as R-196: raw 25.41 (R-196 25.36; 36 of 62 frames better), aligned 25.60 (25.55), SSIM 0.8338 / 0.8363 (0.8337 / 0.8361),
  correction 0.12 deg. Layout 6.582 x 4.388 m, height 2.778 m. The rendered wall offset far from texture (the goal) is measured by R-225.
- **Verdict:** inconclusive: no cost in image quality; flatness pending.

### R-166 · 2026-12-01 · Viewer level of detail (Spark `lod`): frame time, load time and image difference, LoD off against on
- **Who / machine:** Zaid (agent) · Zaid's PC (Windows, no discrete GPU: headless Chrome on the Intel integrated GPU, ANGLE D3D11); the lab PC is only used if a GPU result is needed
- **Branch / commit:** `feature/viewer-lod` (from `origin/master` 9e2b674), commits 5ef2838 ... bbe6000 (the viewer was rebuilt and restarted after each code change; the logs name the setting, not the commit); `next build` then `next start -p 4173`. The two pruned bundles were made on the lab PC (`~/zaid_compress`, RTX 4000 Ada, `bundle.sh` with `config.web.json`, `bundle.drop_fraction` 0.6 / 0.8, 19 s and 17 s) and copied down
- **Dataset:** four published `.sog` v2 bundles copied into `prototype/web-ui/public/scans/` (gitignored): `b003_v2_sog_f00` (549,433 splats), `full_sog` (R-165, 666,974), `b007_v2_sog_f00` (1,832,293), `b008_v2_sog_f00` (2,505,576)
- **Command(s):** `node scripts/viewer_perf.mjs "http://127.0.0.1:4173/viewer/run-<bundle>?lod=off&stats=1" <label>` and the same with `lod=on` and other budgets (`lodCount`, `lodScale`, `lodRender`); screenshots with `scripts/viewer_shots.mjs`
- **Goal:** FR9 / NFR5 (adaptive splat budget; viewer FPS on a weak device): measure load time, frame time (idle, drag, hover) and the image difference with LoD off and on, and try budgets, to see whether LoD should be on by default and with which setting
- **Start → end:** 2026-12-01 21:17 → 22:56 (Zaid's PC clock; many headless-Chrome runs of 40 - 60 s: the 35-run matrix, the variants, experiments 3 - 6 and the measuring checks, each listed in its log)
- **Errors during the run** (in the order they happened; the times were not written down):
  1. auto mode, first version (budget cut by a fixed 0.7 every 30 moving frames): drag median 50 - 66 ms and the splats drawn were still 1.5 M at the end of a 6 s drag (cut only after the drag) → cause: too slow a loop for a short drag (30 frames at 50 ms = 1.5 s per step) → fix: cut in proportion to the slowness (target / median, 0.5 - 0.9) every 12 frames, then steer the smallest splat size instead of the count (resolved: yes; commits d5afe33, 283b6c9)
  2. auto mode with 1 knob at the 8 Mpx stress window: median 66 - 83 ms although the budget was at its minimum → cause: the cost is per pixel there, not per splat → fix: second knob, the render resolution, lowered only when the detail is at its minimum (resolved: yes; 70fd070; p95 at that window is still 130 - 170 ms, see result (f))
  3. measuring check, first version: one distance per setting only → cause: my script pressed Escape between pairs and Escape stops measuring when no first point is pending; then `Input.dispatchKeyEvent` refused `text: "Escape"` ("Invalid 'text' parameter") → fix: no Escape between pairs, no text for named keys (resolved: yes)
  4. **measuring under LoD gave other distances** (one pair 2.68 m against 2.18 m, two pairs without a hit) → cause: with LoD on, Spark raycasts against a separate subset of at most 25,000 LoD splats (`lodRaycast`, refreshed every 500 ms), not against the splats that are drawn → fix: `lodRaycast: 0` (picks come from the drawn splats): 10 of 12 pairs then agree with LoD off to 0 - 9 cm, two pairs still hit nothing (resolved: partly; see result (g))
  5. tried `mesh.enableLod = false` while measuring to pick from every splat: no pair registered at all → cause not found (probably the full-detail array is not kept once the LoD tree exists) → removed again (resolved: no, abandoned)
  6. `?stats=1` showed "drawn of total" with total = drawn under LoD (a mesh reports only what it draws) → total now read from `scan.json` (resolved: yes)
  7. housekeeping: `next start` does not see bundles added later (as in R-155), so the server was restarted after copying the pruned bundles; `tsc` and `next build` rewrite the tracked file `prototype/web-ui/tsconfig.tsbuildinfo`: it was restored before each commit and is not part of any commit
- **Result:** logs, screenshots and the shots for the image differences are in `D:/FYP/compression_experiments/v3/lod/` (outside the repo; `matrix_r166.log`, `variants_r166.log`, `exp3_*`, `exp4_*`, `exp5_*`, `exp6_*`, `measure4_r166.log`, `q_b008/`). Code: `prototype/web-ui/src/components/Viewer3D/lodConfig.ts`, `adaptiveBudget.ts` (+ `tests/adaptiveBudget.test.mjs`, 9 tests pass), `SplatCanvas.tsx`; scripts `scripts/viewer_perf.mjs` (prints the splats drawn, `PERF_SIZE` / `PERF_DPR`), `viewer_lod_quality.mjs`, `viewer_lod_compare.py`, `viewer_lod_measure.mjs`. All numbers: **Intel Iris Xe integrated GPU, headless Chrome (ANGLE D3D11), 1600 x 900 unless stated, a 6 s mouse drag, medians in ms.** Frame times sit on multiples of 16.7 ms (60 Hz): a difference of one step is within the noise; repeated runs (2) agreed except where stated. No phone, one room per image test.

  **(a) The scans and what the viewer costs without LoD** (drag median / p95, load seconds): 2,505,576 splats 33.3 / 66.8, 2.3 s (idle and hover 16.7 - 25); 1,832,293 splats 33.2 / 66.7, 2.0 s; 666,974 splats 16.7 / 16.9, 1.8 s; 549,433 splats 16.7 / 17.0, 2.2 s. So on this GPU the viewer already holds about 30 FPS at 2.5 M splats and 60 FPS under 0.7 M; idle frames are one refresh at every size (nothing is re-sorted at rest), the cost shows while the camera moves.

  **(b) Spark's LoD with the standard tree walk, budget sweep** (`lodSplatCount`; drag median / p95; load; 2 runs each; "default" = Spark's 2.5 M desktop budget):

  | Scan | off | LoD default | 1.5 M | 1.0 M | 750 k | 500 k | 250 k |
  |---|---|---|---|---|---|---|---|
  | 2.5 M splats | 33.3 / 66.8 | 66.6 / 116.5 (1.70 M drawn) | 58.2 / 108.3 | 33.2 / 66.7 | 16.9 / 52.6 | 16.7 / 33.5 | 16.7 / 17.0 |
  | 1.8 M splats | 33.2 / 66.7 | 50.0 / 108.2 (1.34 M drawn) | 50.0 / 100.3 | 33.5 / 83.2 | 17.2 / 66.7 | 16.7 / 49.8 | 16.7 / 17.0 |
  | 0.67 M splats (1 run) | 16.7 / 16.9 | 16.7 / 33.3 | 16.7 / 33.3 | 16.7 / 33.5 | 16.7 / 33.3 | 16.7 / 17.8 | 16.7 / 16.9 |

  Load time with LoD: 7.5 - 9.9 s on the two big scans (2.0 - 2.3 s without), 3.6 - 4.2 s on the small one (1.8 s): Spark builds the LoD tree in the browser. **A large budget makes the viewer slower than no LoD** (66.6 against 33.3 ms), and only about 0.75 M splats or fewer reach 60 FPS in drags.

  **(c) Image difference against LoD off** (2.5 M scan, six fixed camera poses from the viewer's default camera: four turns of 90 degrees, 1.5 m forward and back; scene area 1400 x 630 px; mean over the poses; `viewer_lod_compare.py`; one of the six poses is nearly unaffected, 45 dB, so the means are not worst cases; the worst pose is in the third column):

  | Setting | splats drawn (typical) | PSNR mean | SSIM mean | worst pose PSNR |
  |---|---|---|---|---|
  | standard walk, default | 1.3 - 2.0 M | 33.84 | 0.932 | 26.43 |
  | standard walk 1.0 M | 1.0 M | 37.06 | 0.968 | 29.96 |
  | standard walk 750 k / 500 k / 250 k | 0.75 / 0.5 / 0.25 M | 33.99 / 30.81 / 27.71 | 0.932 / 0.860 / 0.719 | 27.36 / 24.92 / 22.19 |
  | dynamic walk 1.5 M | 1.5 M | 42.12 | 0.993 | 37.18 |
  | dynamic walk 1.0 M | 1.0 M | 37.09 | 0.969 | 30.05 |
  | dynamic walk 750 k / 500 k | 0.75 / 0.5 M | 34.01 / 30.83 | 0.933 / 0.862 | 27.36 / 24.97 |
  | dynamic walk, smallest splat 3 px, budget 1.5 M or 3 M | 0.33 - 1.08 M by pose | 35.64 | 0.964 | 30.85 |
  | dynamic walk, smallest splat 3 px, budget 1.0 M | 0.33 - 1.0 M | 35.36 | 0.961 | 29.99 |
  | dynamic walk, smallest splat 5 px, budget 1.0 M | 0.15 - 0.62 M | 30.38 | 0.866 | 25.19 |
  | offline pruning, 60 % dropped (1.0 M splats), LoD off | 1.0 M | **22.17** | **0.713** | 19.48 |
  | offline pruning, 80 % dropped (0.5 M splats), LoD off | 0.5 M | **17.87** | **0.521** | 16.83 |

  Same splat count: LoD at 1.0 M is 37 dB, deleting the least significant splats offline (R-149 / R-163 pruning, render-based significance, `webc` preset with `drop_fraction` 0.6 / 0.8) is 22 dB (the bundle step's own check on the 20 held-out views: 22.77 dB, SSIM 0.708 and 18.56 dB, SSIM 0.532). Pruning gives load 2.1 / 1.7 s and 14.2 / 7.3 MB splat files, but the picture is far worse: **offline pruning is rejected as a way to reach a small splat count.**

  **(d) Other Spark settings at a 1.0 M budget** (standard walk unless stated; drag median / p95; PSNR against LoD off): smallest splat 2 px: 32.9 / 66.6, 37.04 dB (no change from 1 px); smallest splat 3 px: 16.8 / 50.2, 35.35 dB (673 k drawn); `lod: "quality"`: 33.4 / 83.3, 37.93 dB (+0.9 dB) but **50.0 s load** (rejected); `lodInflate`: 33.3 / 83.1, 37.07 dB (no effect); **dynamic tree walk: 16.7 / 50.1, 37.09 dB, the same picture in half the frame time.** Dynamic walk across budgets (1 run each, drag median / p95): 3 M (1.80 M drawn) 29.4 / 83.1; 1.5 M 16.9 / 66.9; 1.0 M 16.7 / 50.0; 750 k 16.7 / 33.3; 500 k 16.7 / 17.1. Dynamic walk with smallest splat 3 px, budget 3 M / 1.5 M / 1.0 M: 16.7 / 17.2, 16.7 / 17.3, 16.7 / 17.2 (0.69 - 0.76 M drawn at every budget: the pixel limit binds, not the count).

  **(e) The finished `?lod=auto`** (dynamic walk; the smallest splat size is steered between 1 and 6 px from the frame times of moving frames, phones start at 3 px, desktops 1.5 px; below 1.0 M splats LoD is not used; the render resolution is lowered only at the minimum detail; commits 283b6c9, 70fd070): normal window, 2 runs each, drag median / p95, load: 2.5 M scan **16.7 / 33.5, 9.4 s** (off: 33.5 / 83.3, 2.6 s); 1.8 M scan **16.7 / 33.5, 8.7 s** (off: 33.3 / 66.7, 2.7 s); 0.67 M and 0.55 M scans: LoD stays off, 16.7 / 17.1 and 16.7 / 18.1, load 2.1 and 1.8 s (the same as off). Smallest splat size at the end of a drag: 2.4 - 5.9 px (2.5 M: 2.4 - 2.8 px, 1.8 M: 4.1 - 5.9 px; about 0.36 - 0.87 M drawn).

  **(f) A weaker GPU, emulated by pixels** (window 2560 x 1440 at pixel ratio 1.5, 5.8 times the pixels of the normal one; it is not a phone): off 83.2 / 183.2 (2.5 M) and 100.0 / 200.1 (1.8 M); LoD with a fixed 3 px limit 66.8 / 199.9 and 99.7 / 283.2; auto with one knob (splat detail only) 66.5 / 249.8 and 83.4 / 300.2; **auto with the resolution knob 16.9 / 141.9 and 25.2 / 158.6** (2 runs; the first seconds of a drag stutter while it adapts: 35 of 140 frames over 50 ms). Experiment 5 at that window, fixed settings, drag median / p95: pixel ratio 1.5 / 1.0 / 0.75 / 0.5: off 83.1 / 183.3, 50.1 / 100.0, 50.0 / 83.3, 49.7 / 67.5; LoD (3 px, dynamic) 66.7 / 199.9, 33.2 / 83.0, **16.8 / 50.0, 16.7 / 33.5**. So splat count and resolution are separate limits: lowering the resolution alone stops at about 50 ms (the 2.5 M splats still have to be sorted), LoD alone does little at 8 Mpx, together they reach 60 FPS.

  **(g) Does LoD change what the measuring tool reports?** (`viewer_lod_measure.mjs`: 12 fixed pairs of screen points, two camera directions, the viewer's own distance in m): LoD off, run twice: identical (0.0 cm). With Spark's default pick subset (25,000 splats) one pair moved by 50 cm (2.68 m against 2.18 m) and two pairs found nothing. With `lodRaycast: 0` (picks from the drawn splats, the committed code): dynamic 1.0 M and dynamic 3 px: 10 of 12 pairs agree with LoD off within 0 - 9 cm (the 9 cm one is 1.82 m against 1.91 m, 5 %), `auto` within 0 - 3 cm; **2 of 12 pairs hit nothing under LoD (not under off)**. So LoD makes measuring slightly less exact and can miss a point: this is why it is off by default, and a person measuring against tape (NFR6, 5 %) should do it with LoD off. Not measured: tape, a different scan, picking while the camera moves.

  **(h) Not covered:** a phone or any real mid-range Android GPU (the only weak-GPU evidence is (f)), GPU memory, battery, a second room for the image differences, the hover readout and picking time under LoD, `.rad` files built in advance (Spark's streaming format; `build-lod` is a Rust tool from the Spark repository, not in the npm package, not tried), headed Chrome, a 120 Hz screen, a view that never settles.
- **Verdict:** kept as an opt-in feature on `feature/viewer-lod` (default **off**, nothing changes for normal use; not merged, not pushed). Findings: (1) on this GPU LoD only pays off with the **dynamic tree walk** and a budget of about 0.75 M splats or a 3 px limit: then the 2.5 M and 1.8 M scans drag at 16.7 ms instead of 33 ms (p95 33 against 67 - 83 ms) at 34 - 36 dB against LoD off; (2) it costs 6 - 8 s of load on the big scans and nothing on small ones, so `auto` leaves scans under 1 M splats alone; (3) offline pruning to the same splat count is far worse (22 dB against 37 dB); (4) at high resolution the resolution is the second limit; (5) measuring under LoD is not exact (up to 9 cm, two misses in 12). Whether LoD (auto) becomes the default, for which devices (for example only phones), and whether measuring switches it off, is **not decided**: OD-22 in DECISIONS.md.

### R-222 · 2026-12-02 · scan_009 from the raw video, pipeline only (`--auto --weak_sift --vi_path`, `auto11`)

- **Who / machine:** Tayyab (agent; Tayyab asked whether R-199 was hand-made or pipeline) · RTX 3070 PC
- **Branch / commit:** `feature/robust-capture` (with `--vi_path`); `dataset/night_r203.sh`
- **Dataset:** scan_009_057ed3beb4fc, raw video, R-128's split
- **Goal:** the pipeline alone against R-199 (hand-made cameras): raw 22.91 / aligned 25.68 on 56 frames, room height 2.73 m; camera_check
- **Start → end:** first try 2026-12-03 02:59:23 → 03:47:24 (48.0 min; queue `night_q3.sh`). Stage times: SfM 18.4 min (weak_sift retry included),
  sensor (vi_path) 15.1, densify 0.7, prior 1.7, init 5.6, train failed at once.
- **Errors during the run:**
  - 03:47, train: `AssertionError: The size of image (1836, 1042) loaded does not match the camera parameters ((1904, 1064))`. Cause: `sfm_colmap.py`
    keeps `<out>/images/` from the first undistortion and its export copies only missing files; vi_path refines the lens (OPENCV k1 0.131 → 0.102,
    undistorted size 1836 x 1042 → 1904 x 1064), the undistort runs again, but the old images stay. sensor_path.py keeps the calibration, so it never showed.
    Fix (b485c35): the undistort stage removes `<out>/images/` first. Tests: test_robust_run + test_vi_path pass (98). Second try `R-222b`
    (`dataset/night_r222b.sh`): undistort + export again with the fix, then `run_full.sh --from export`, eval, camera_check, scale_check_metric.
- **Result:** route sensor path: SfM placed 794 of 894 keyframes (89 %), windows textured 14 / weak 15 / featureless 5 / hole 4; vi_path ran (its
  accelerometer gate passed); 206 frames densified. No model in the first try.
- **R-222b (second try):** 2026-12-03 05:07:17 → 06:00:30 (53.2 min; `dataset/night_r222b.sh`, log `dataset/scan_009_057ed3beb4fc/r222b.log`, commit c983499).
  Undistort + export again with the fix: one camera PINHOLE 1904 x 1064, all images 1904 x 1064. Then `run_full.sh --from export`: run_v8 export → ply 31.6 min
  (prior 1.6, init 5.5, train 24.0, ply 0.5; camera refinement on, sensor route, D-130), layout 2.8, sem2d 11.5, sem3d / verify / sem3d2 0.5, mesh 0.3,
  meshlabels 0.5, web 0.1, webc 0.4 (bundle 5.0 MB, 44.35 dB against the splat). timing.json (both tries' stages): SfM 21.7, sensor 15.3, densify 1.0.
  No stage failed. WALL_REFINE was not set for this run.
- **Result:**
  - Held-out (R-128's split, 63 frames placed): raw 23.76 / aligned 25.76 dB, SSIM 0.889 → 0.916, correction median 0.66 deg.
  - Against R-199 (hand-made cameras, R-193) on the 57 frames both have: raw 23.49 vs 22.99 (40 of 57 better), aligned 25.51 vs 25.72.
  - camera_check: 1000 of 1004 frames confirmed (tilt median 0.93 deg, p90 2.25; 5 / 15 s median 0.41 deg).
  - Scale: `quality.json` "doubtful" (14 % of the cameras agree with ARCore; ARCore lost tracking for 64 % of the recording); `scale_check_metric`:
    imu 1.034, combined 1.049, "unsure: +4.94 %, 2 sigma 7.31 %". Room height 2.88 m against R-199's 2.73 m (+5.2 %): consistent with a model about 5 % large.
  - Layout: 9 walls, not closed; height 2.877 m.
- **Verdict:** kept. The pipeline alone (`--auto --weak_sift --vi_path`) now gives scan_009 a model as good as the hand-made R-199 (raw +0.50, aligned -0.21 dB);
  its scale is probably about 5 % large (height and the scale check agree; not measured with a tape). The answer to Tayyab's question "is this after manual
  hardcoding or through pipeline": R-199 was hand-made, R-222b is the pipeline.

### R-223 · 2026-12-02 · `vi_path.py` unattended on the recordings R-200 did not reach (CPU)

- **Who / machine:** Tayyab (subagent; "add more agents as needed") · RTX 3070 PC, CPU, 2 threads
- **Goal:** bedroom against its SfM and scale; scan_009 from the plain SIFT database; newRoom with a second set of blind stretches. Settings as committed.
- **Start → end:** 2026-12-02 22:13 → 23:08 (55 min; 2 pinned CPUs, next to R-220's training)
- **Errors during the run:** the subagent's first launch failed before vi_path started (`FileNotFoundError`, relative interpreter path in its
  watchdog); fixed. No vi_path crash. Peak memory 1.22 GB.
- **Result:** settings as committed (e925960).
  - **Bedroom:** 1049 of 1060 placed, 1049 confirmed (coordinator's camera_check run by the subagent, not repeated); 0.6 cm median / 1.7 cm p90 from its SfM;
    20 frames > 5 cm, all at 231 - 240 s, where the SfM's own camera_check is also unsure; scale 0.06 % off the ARCore-scaled SfM (claimed 0.2 %). 25 min.
  - **scan_009 from the plain SIFT database: failed silently.** 753 placed, 752 confirmed, exit 0, no warning; but 9.7 cm median / 60 cm p90 from R-193 and 25 % small.
    Each visual piece is right alone (0.2 - 1.5 cm after its own fit), the pieces have two scales about 20 % apart; the rounds ran 4 times without converging
    (accelerometer factor 1.33, 1.25, 1.23, 1.27) and the final factor was 1.21. camera_check cannot see it (rotations only).
  - **newRoom, second blind set (30 - 80, 105 - 130, 205 - 215 s, chosen before the run):** seen frames 0.9 cm; scale 0.76 % off (claimed 0.7 %); R-200's 1.29 % does
    not repeat. The IMU-only error grows as in R-200 (1 cm at < 1 s from a seen frame, 92 cm at 16 - 40 s).
- **Fix (coordinator, after the run):** `vi_path.check_accel_scale`: a final accelerometer factor more than 5 % from 1 fails the run (the pipeline then falls back
  to sensor_path.py); a warning when the rounds did not converge. Recorded factors: good runs 1.0015 - 1.025, the failed one 1.21. Not re-run on the four good
  recordings (their factors are in their vi_path.json).
- **Verdict:** kept; `--vi_path` stays off by default; R-222 (queued) runs with the gate.

### R-224 · 2026-12-02 · Layout: wall remnants at corners (`layout_clean.py`) and their effect on `wall_refine.py` (CPU)

- **Who / machine:** Tayyab (subagent) · RTX 3070 PC, CPU, 2 threads
- **Goal:** R-188's 4 cm wall blocked `wall_refine.py` (-0.79 % instead of about -0.1 %); a general cleaning rule, measured on all layouts
- **Start → end:** 2026-12-02 about 22:10 → 22:20 (CPU, 2 threads)
- **Errors during the run:** none reported
- **Result:** subagent's measurements; the coordinator ran the tests (13 + wall_refine's 29, pass). Cause (R-146's `--debug` log): a 0.57 m
  candidate surface at newRoom's corner near (-3.9, -2.2) passes every wall rule and, in the angular order, sits between the two real walls,
  which then meet it instead of each other; its trim makes it 1.6 - 25 cm long. `layout_clean.py` drops a wall < 0.30 m and < 0.1 x its neighbours
  whose ends are both measured corners (no openings) and joins the neighbours (move <= 0.30 m), or drops a step < 0.08 m between parallel walls.
  60 layouts: 8 change. R-188 (never used to choose rules): wall_refine moves 4 of 4 walls instead of 2 of 5; length 6.576 → 6.685 m (tape -0.22 %,
  without cleaning -0.79 %), width 4.371 → 4.440. v9planar: corner moved 20.8 cm, length unchanged after refine. scan_009 auto10: a 1.1 cm step and a
  made-up 1.086 m dimension removed. Not changed (on purpose): longer slanted pieces with a free end at the same corner (R-136 / R-144 / auto1,
  gs_clock, gs_nopose): these need area and height, which layout.json does not keep.
- **Verdict:** kept; to be called in layout.py before `json.dump`, behind a switch (Tayyab decides the default).
### R-201 · 2026-12-02 · Viewer `?lod=auto`: the stutter at the start of a drag (time-bounded decision windows)
- **Who / machine:** Zaid (agent) · Zaid's PC (Windows, no discrete GPU: headless Chrome on the Intel integrated GPU, ANGLE D3D11, as R-166)
- **Branch / commit:** `feature/lod-startup` (from `feature/viewer-lod` 067906a); baseline = 067906a unchanged, then the change (commit named below)
- **Dataset:** the R-166 bundles in `prototype/web-ui/public/scans/` (gitignored): `b008_v2_sog_f00` (2,505,576 splats), `b007_v2_sog_f00` (1,832,293)
- **Command(s):** `next build` then `next start -p 4173`; `PERF_SIZE=2560,1440 PERF_DPR=1.5 node scripts/viewer_perf.mjs "http://127.0.0.1:4173/viewer/run-<bundle>?lod=auto&stats=1" <label>` (the stress window of R-166 (f)); the normal window (no `PERF_*`) as a check that nothing got worse
- **Goal:** R-166 left "the first seconds of a drag stutter while `auto` adapts" open (2.5 M scan at 2560 x 1440 @ 1.5: median 16.9 ms but p95 133 - 150 ms, 35 - 36 of about 140 frames over 50 ms). The controller decides every 12 *moving frames*, so at 150 ms per frame one decision takes about 1.8 s. Change tried: a decision window also closes after about 600 ms of moving frames (at least 3). Compared by frames over 50 ms and frames drawn in the 6 s drag, 2 runs each, before and after
- **Start → end:** 20:56 → 21:12 (Zaid's PC clock; two `next build`s of about 1.5 min each, 4 baseline runs, 12 A/B runs of 40 - 60 s each; about 75 min with the code change and tests)
- **Errors during the run:**
  1. 21:00 baseline, unchanged code (067906a) at the stress window: much worse than R-166 (load 22 - 46 s against 9 s; 1.8 M scan drag median 100 ms against 17 - 33 ms; drawn 1.22 M at the minimum detail against 0.45 M) → cause: not found for certain; the PC was busier than in R-166 (CPU 38 % with VS Code, a Java process and a Chrome window open; Spark sorts splats on a CPU worker; "Balanced" power plan) → workaround: no comparison with R-166's absolute numbers; the change is switchable (`?lodWindowMs=0` = the old behaviour) so old and new were run alternately on one build (resolved: workaround)
  2. 21:03 after the change, 2.5 M scan at the stress window: the single worst frame got longer (450 and 483 ms against 269 and 317 ms) → cause: not investigated; probably the resolution change (`setPixelRatio` + `setSize` reallocate the canvas) now happens earlier in the drag, together with the splat sort (resolved: no)
- **Result:** the change is in `adaptiveBudget.ts` (`windowMs` 600, `minSamples` 3: a decision window also closes after 600 ms of moving frames), `lodConfig.ts` (`?lodWindowMs=`, 0 = frames only), `SplatCanvas.tsx` (passes it on); `tests/adaptiveBudget.test.mjs` 13 pass (9 before; one test now feeds 60 ms frames instead of 200 ms; 4 new). Logs and screenshots outside the repo (session scratch folder `lodstart`). Drag of 6 s, stress window 2560 x 1440 @ 1.5, `?lod=auto&stats=1`, 2 runs each (old = `lodWindowMs=0`, new = default), frames drawn / median ms / p95 ms / frames over 50 ms / worst frame ms:

  | Scan | old | new |
  |---|---|---|
  | 2.5 M (b008) | 107, 111 / 33.4, 33.3 / 167, 167 / 39, 36 / 269, 317 | **149, 159 / 17.0, 17.1 / 134, 133 / 27, 27** / 450, 483 |
  | 1.8 M (b007) | 67, 82 / 99.0, 48.5 / 183, 200 / 41, 38 / 266, 267 | **133, 137 / 18.9, 33.2 / 167, 167 / 26, 29** / 317, 300 |

  Frames drawn in the same 6 s rise by 40 - 100 %, the frames over 50 ms fall by about a quarter to a third. Not solved: 26 - 29 frames over 50 ms (about one in five) and p95 still 133 - 167 ms, so the first seconds still stutter, only shorter; the worst single frame is not better. Normal 1600 x 900 window (2 runs each, both scans): old 281 - 299 frames and 6 - 10 over 50 ms, new 271 - 308 and 7 - 12: no difference, median 16.7 ms both. Not measured: the picture (the controller ends at similar settings, 0.35 - 0.67 M splats drawn, but no image comparison was made), a phone, a headed browser.
- **Verdict:** kept: `windowMs` 600 is the default; `?lodWindowMs=0` gives the old behaviour. An improvement of the first seconds, not a cure. Next step if wanted: when frames are very slow let the resolution be cut at the same time as the splat detail (today the resolution waits until the detail is at its minimum), and look at the longest frame.

### R-202 · 2026-12-02 · Viewer: pre-built level-of-detail files (`.rad`, Spark `build-lod`) against the in-browser tree build
- **Who / machine:** Zaid (agent) · build on the lab PC (`gpu-lab-precision-3680`, over Tailscale, only inside `~/zaid_compress`: Rust toolchain in `~/zaid_compress/rust`, Spark source in `~/zaid_compress/spark`, nothing in Umair's checkouts); load time measured on Zaid's PC (Intel iGPU, headless Chrome, as R-166 / R-201)
- **Branch / commit:** `feature/lod-startup` @ 1b006fa (uncommitted changes: no at the start)
- **Dataset:** the R-166 bundle `b008_v2_sog_f00` (2,505,576 splats, label groups as `.sog` v2, 31.9 MB); b007 was not used
- **Command(s):** Rust via `rustup` into `~/zaid_compress/rust` (CARGO_HOME / RUSTUP_HOME there, minimal profile, `--no-modify-path`; 620 MB); `git clone --depth 1 --branch v2.3.1 https://github.com/sparkjsdev/spark` (24 MB); `cargo build --release --no-default-features` in `rust/build-lod` (29 s, linker `x86_64-conda-linux-gnu-gcc` from `bs-ns`); `build-lod --quick <group>.sog` (all six groups, 17 s) = bundle `r202_b008_radq`; `build-lod --quick --cluster-sh-cpu <groups>` (under 20 min on the CPU) = bundle `r202_b008_radc`; both in `~/zaid_compress/out/`, copied to `prototype/web-ui/public/scans/` (gitignored) with `scan.json` urls changed to `<group>-lod.rad`; `node scripts/viewer_loadtime.mjs "http://127.0.0.1:<port>/viewer/run-<bundle>?lod=auto" <label> --reps N` (port 4173 direct, 4174 / 4175 behind `scripts/throttle_proxy.mjs` at 50 / 10 Mbit/s), `viewer_perf.mjs` and `viewer_lod_quality.mjs` + `viewer_lod_compare.py` (Python 3.13, which has numpy and Pillow)
- **Goal:** R-166 found that `?lod=auto` costs 6 - 8 s of load on the big scans because Spark builds the LoD tree in the browser (2.3 s without LoD, 9.4 s with). Spark's docs call a pre-built `.rad` file the recommended way (`SplatMesh({ url: "x-lod.rad" })`, optionally `paged: true` to stream). Compared by: load time, file size, frame time in a drag, picture and measuring, against the `.sog` bundle with the in-browser tree
- **Start → end:** about 21:10 → 21:47 (Zaid's PC clock)
- **Errors during the run:**
  1. 21:10 first read-only check of the lab PC from PowerShell: `grep` is not a PowerShell command, the output was lost → my mistake, the check was run again with `Where-Object` (resolved: yes)
  2. every `labrun.ps1` call prints `bash: line 1: <BOM>: command not found` → cause: a byte-order mark at the start of the script it pipes to bash; harmless, the commands run (resolved: no, ignored; not Zaid's helper to change here)
  3. the `build-lod` binary was built with `--no-default-features`, so without the GPU feature (wgpu): `--cluster-sh` (GPU) is not available and `--cluster-sh-cpu` took 231 s for one 11.8 MB group, under 20 min for the bundle → workaround: ran it in the background; a GPU build was not tried (resolved: workaround)
  4. 21:44 `viewer_lod_compare.py`: `No module named 'numpy'` (default Python is the MSYS one), then `No module named 'PIL'` (Python 3.14) → used the Python 3.13 install, which has both; nothing installed (resolved: yes)
  5. `scripts/viewer_loadtime.mjs` did not count `.rad` files as splat files (its `SPLAT` pattern), so "net" would have been wrong → `rad|radc` added to the pattern (resolved: yes)
- **Result:** Spark v2.3.1's `build-lod` builds on the lab PC (Rust 1.100.1) and reads our `.sog` v2 groups; the viewer needs one change to load the result (`SplatCanvas.tsx`: no `lod` flag for `.rad` urls; a `.rad` has the tree in it).

  **Size** (the six groups of b008, `.sog` total 31.9 MB): `--quick` 126.6 MB (4.0 x; `--quality` 132 MB, `--csplat` the same), `--quick --cluster-sh-cpu` **69.4 MB** (2.2 x), `--max-sh=1` on `walls` 26.5 MB (not used: R-157 says SH bands are not to be cut), the deprecated `--spz` output 21.1 MB for `walls` (11.8 MB as `.sog`). Build time: 6 s (quick) to 16 s (quality) per big group on the CPU, 231 s with `--cluster-sh-cpu`.

  **Load time** (headless Chrome on Zaid's PC, cold cache, `?lod=auto`; median; "after last byte" = decode and tree work the browser still does after the last download):

  | Bundle | Local (3 reps) | 50 Mbit/s (2 reps) | 10 Mbit/s (1 rep) |
  |---|---|---|---|
  | `.sog`, no LoD (`?lod=off`) | 2.87 s (after last byte 1.29) | not measured | not measured |
  | `.sog`, LoD tree built in the browser | 9.33 s (7.79) | 16.12 s (8.68) | 37.90 s (9.48) |
  | `.rad` quick, 126.6 MB | 4.13 s (0.56) | 22.91 s (0.41) | 104.67 s (0.52) |
  | `.rad` clustered, 69.4 MB | **2.73 s** (0.40) | **13.72 s** (0.33) | 58.76 s (0.41) |

  **Picture** (six same-camera screenshots, `?lod=auto`, against the `.sog` bundle with LoD off, mean PSNR / SSIM): `.sog` with browser tree 43.20 dB / 0.9946; `.rad` quick 42.91 / 0.9942; `.rad` clustered 40.52 / 0.9921 (worst pose 39.68 dB). **Drag** (normal window, 2 runs, quick bundle only): median 16.7 ms like the browser-tree bundle; 293 - 299 frames against 312 - 320 and 8 - 9 frames over 50 ms against 5 - 6 (noise level). Not measured: drag and measuring on the clustered bundle, measuring accuracy under a `.rad`, a second scan, `paged: true` streaming and `--rad-chunked` (first picture before the last byte), a GPU build with `--cluster-sh`, a phone, the pipeline.
- **Verdict:** inconclusive as a default, useful as an option. A pre-built `.rad` removes the browser's tree build completely (after-last-byte 7.8 s → 0.4 s; locally the clustered bundle loads as fast as no LoD at all, 2.73 against 2.87 s), but it is 2.2 - 4.0 times the bytes of the `.sog` bundle, so it only wins on a fast link: clustered, 50 Mbit/s is 2.4 s better than the browser tree, 10 Mbit/s is 21 s worse; quick (the size that builds in seconds) loses at 50 Mbit/s already (22.9 against 16.1 s). Clustering costs 2.4 dB against the quick file (2.7 dB against the browser tree). So: not for the online site (R2 + Vercel, unknown links), possible for the local / LAN viewer; no pipeline stage was added. The viewer change is kept (it only acts on `.rad` urls); no decision was made.

### R-225 · 2026-12-03 · Messier models from the automatic pipeline than from the old hand-tuned recipes: verify, causes, fix

- **Who / machine:** Tayyab (subagent; Tayyab: "the pipelines are producing very messy models compared to the manual hardcoded ones way back ... floating
  splats ... cloudy up close and from abnormal angles ... picture frames not intact ... walls and door frames worse ... floor stringy") · RTX 3070 PC
- **Models:** newRoom v3 / v6 / v9_e2e / v9 PGSR (hand-tuned) against R-136 / R-188 / R-196 / R-197 / R-221 (automatic); bedroom R-220 arms
- **Measures:** free-space floaters, large low-opacity Gaussians, anisotropy, unseen Gaussians, novel-view renders at spots fixed beforehand, held-out scores
- **GPU:** the queue (R-222, R-187, R-190) is held after R-221 for this investigation; restarted afterwards
- **Start → end:** 2026-12-03 about 00:20 → 02:23 (GPU only after R-221 ended at 00:55)
- **Errors during the run:** none reported. 4 of 8 close-up views (chosen before rendering) missed their target; reported anyway.
- **Result:** (subagent's measurements; the coordinator re-checked R-231's held-out numbers and looked at `dataset/mess_r225/sheet_final.jpg`: the needle / shard
  streaks under the ceiling in R-196's top views are absent in v9_e2e and R-231.) Every model mapped into R-188's world (Sim3 on camera centres, 2.3 mm for v9).
  Free space carved from R-188's 881k SfM observations. Full tables: `dataset/mess_r225/table_newroom.md`, `table_bedroom.md`.

  | measure | v9_e2e | v9 + PGSR (same split) | R-136 | R-188 | R-196 | R-221 | R-231 no PGSR | R-232 planes no PGSR |
  |---|---|---|---|---|---|---|---|---|
  | opaque floaters (n) | 3995 | 5120 | 5888 | 6164 | 5558 | 5789 | 4844 | 4991 |
  | cloud, area-weighted | 1.75 % | 2.25 % | 2.33 % | 2.19 % | 2.35 % | 2.07 % | 1.81 % | 1.69 % |
  | largest scale p99 | 93 mm | 112 | 110 | 107 | 111 | 110 | 93 | 93 |
  | strings (largest / middle > 5) | 8.9 % | 12.7 % | 11.7 % | 11.8 % | 12.8 % | 12.8 % | 9.0 % | 8.9 % |
  | floor strings | 5.5 % | 7.8 % | 7.8 % | 7.9 % | 8.8 % | 8.8 % | 5.8 % | 5.5 % |
  | wall bulge far from texture (0.8 - 1.5 / > 1.5 m) | +5.8 / +9.0 cm | | | | +8.0 / +10.1 | +4.8 / +6.2 | +6.7 / +12.1 | +3.1 / +7.0 |

  Causes: (1) PGSR-lite, always on in `--auto` (run_v8.py): v9_e2e against v9 + PGSR on the same split: +28 % opaque floaters, strings 8.9 → 12.7 %, cloud
  1.75 → 2.25 %; flat discs seen edge-on render as needles. (2) Camera refinement: +10 % floaters (R-188 vs R-196; removed by D-130). (3) Other inputs (DA3,
  frames, SfM): +9 %. The training recipe of `--auto` is otherwise identical to hand-set v9 (config dumps). Picture and door close-ups: no visible difference.
  Bedroom: complaint not confirmed (old v9pgsr8 5140 floaters, R-220 nopose 4217). Free-space cleanup after training: rejected (it removes content seen through
  glass and doorways).
- **Verdict:** confirmed on newRoom; fix = train without PGSR (R-231), -0.18 dB raw, one room. `--no_pgsr` added to run_v8.py (off by default). Open for Tayyab:
  the default and the mesh (PGSR exists for its unbiased depth): R-234 measures the mesh, R-233 checks the bedroom (OD-24).

### R-233 · 2026-12-03 · Bedroom without PGSR-lite (second room for R-225's fix)

- **Who / machine:** Tayyab (agent), RTX 3070 PC, branch `feature/robust-capture` at 6a0c476.
- **Command:** `python dataset/r225_train.py bed_nopgsr`, then `eval_align.py --work dataset/roomAttemptSadness2/work_auto1_sfm --models
  bed_nopgsr=dataset/mess_r225/gs_bed_nopgsr/splat.ply --csv dataset/mess_r225/eval_bed_nopgsr.csv` (queue `night_q3.sh`).
- **Goal:** R-220's no-refinement arm (same cameras, split and priors) trained without `--pgsr`: does the fix cost PSNR on a second room?
- **Start → end:** 2026-12-03 02:26:25 → 02:59:22 (32.9 min including the eval).
- **Errors during the run:** none.
- **Result:** 68 held-out frames: raw 23.28, aligned 23.39 dB; R-220 nopose (with PGSR) 23.23 / 23.36. Floater / string counts were not measured for this model.
- **Verdict:** kept as evidence for OD-24: no PSNR cost on the bedroom (+0.05 dB raw, within noise).

### R-234 · 2026-12-03 · Mesh flatness without PGSR-lite

- **Who / machine:** Tayyab (agent), RTX 3070 PC.
- **Command:** `bash dataset/r234_mesh.sh` (mesh.py on R-196's splat with `--depth unbiased`, R-231's with `--depth expected` and `--depth unbiased`,
  work dir `dataset/newRoomAttemptSadness/work_auto7_sfm`, out `dataset/mess_r225/mesh_r234/`).
- **Goal:** PGSR was kept for the mesh (unbiased depth, P&S 4.17); measure what the mesh loses without it (OD-24).
- **Errors during the run:** 2026-12-03 02:59:23, the first try exited at once with 127: the script `dataset/r234_mesh.sh` had been queued but never
  written (the coordinator's mistake). Fix: script written at 03:50, queued again as `R-234b` after R-222.
- **Start → end:** second try (`R-234b` in the queue) 2026-12-03 03:47:26 → 03:49:04 (fusion 0.4 - 0.5 min per mesh); the meshes were written
  without a score (no `--layout` given), so the coordinator scored them on the CPU at about 04:20: `mesh.py --eval_only --layout
  dataset/newRoomAttemptSadness/work_auto7_sfm/gs_nopose/layout/layout.json` (R-196's layout, from the PGSR model: if anything this favours R-196).
  Logs `dataset/mess_r225/mesh_r234/*.eval.log`.
- **Result:** median distance of the mesh vertices from each layout plane (cm) / share within 1 cm:

  | surface | R-196 PGSR, unbiased depth (what `--auto` does now) | R-231 no PGSR, expected depth | R-231 no PGSR, unbiased depth |
  |---|---|---|---|
  | floor | 1.41 / 37.3 % | 1.49 / 34.3 % | 1.71 / 28.1 % |
  | ceiling | 4.08 / 11.4 % | 3.62 / 13.9 % | 3.93 / 12.3 % |
  | wall_0 | 2.45 / 19.6 % | 2.47 / 22.7 % | 1.40 / 38.6 % |
  | wall_1 | 1.77 / 27.5 % | 1.67 / 30.4 % | 1.46 / 36.4 % |
  | wall_2 | 0.33 / 77.0 % | 0.35 / 80.9 % | 0.72 / 63.5 % |
  | wall_3 | 2.91 / 13.7 % | 2.10 / 23.3 % | 2.69 / 15.7 % |
  | wall_4 | 0.90 / 54.3 % | 0.70 / 65.7 % | 0.85 / 56.7 % |

  Triangles after cleaning: 1.88 M / 1.89 M / 2.02 M.
- **Verdict:** kept as evidence for OD-24: without PGSR the mesh from expected depth is as flat as today's (floor 0.08 cm worse, ceiling and 4 of 5 walls
  equal or better). One room (newRoom), one layout. Note: `run_full.sh` asks mesh.py for `--depth unbiased` whenever `--auto` is given; with
  `--no_pgsr` it should ask for `expected` (not changed: only if Tayyab chooses option (a)).

### R-239 · 2026-12-04 · More training frames without the RAM limit (`--stream_images`)

- **Who / machine:** Tayyab (agent; Tayyab: "why does training keep only 10% of the frames, thats just wrong ... use some technique to run the entire thing to bypass RAM restrictions") · RTX 3070 PC · `feature/robust-capture`
- **Code:** commits 0bb4f85, 9a95569 (agent): `stream_datamanager.py` keeps the image files' bytes in RAM and decodes each image when a step uses it (2 threads, 3 ahead); `lazy_prior.py` reads the priors per frame. CPU checks by the agent: scan_014 1063 frames 685 MB streamed vs 5,938 MB cached; byte-identical batches over 2 epochs on 60 frames; decode 19 ms, next batch 1 ms with prefetch; 11 tests pass. Default path unchanged (reviewed by the coordinator).
- **Command:** `dataset/r239.sh` (work folders on C:): A `run_v8.py --dataset dataset/newRoomAttemptSadness --tag s7 --auto --split offpath_r239.txt`; B the same with `--tag s3 --window 3 --stream_images --frame_budget 3000`; both scored with `eval_offpath.py` on their own held-out frames.
- **Split:** `dataset/newRoomAttemptSadness/offpath_r239.txt`: every video frame in the 6 held-out stretches of `offpath_test_auto1.txt` (424-497, 1672-1755, 2925-3008, 4182-4260, 5430-5446, 6681-6765, ±2 frames; 447 names), so both runs hold out the same parts of the walk whichever keyframes they pick. 15,000 iterations in both (B sees each frame fewer times; not compensated).
- **Start → end:** never started. Queued after R-229b; the queue was stopped 2026-12-05 00:36 (Tayyab needed the PC) and all queued runs were aborted on 2026-12-06 (Tayyab: "abort all runs for now, we will run them later"). Rerun later with `dataset/r239.sh`.
- **Errors during the run:**
- **Result:** nothing measured.
- **Verdict:** not run (aborted).

### R-238 · 2026-12-04 · scan #14 with visual pairs only (no ARCore in matching)

- **Who / machine:** Tayyab (agent; "fix scan 14, get most output") · RTX 3070 PC · `feature/robust-capture`
- **Why:** the realme's ARCore drifts against the gyro (R-236 investigation, second part); R-237 showed ARCore-chosen pairs make the solution worse.
- **Command:** `dataset/r238.sh` = `WALL_REFINE=1 run_full.sh dataset/scan_014_f00644930565 q3v -- --auto --weak_sift --vi_path --sfm_args="--pairs visual --retrieval 20"`, then camera_check, scale_check_metric, `dataset/gyro_long.py`.
- **Judged by:** gyro agreement at 30 - 120 s against R-236 (2.49 / 3.13 / 2.32°), layout closed or not, duplicates in the viewer and mesh views (Tayyab), scale checks. Not by the ARCore bend check (invalid on this phone).
- **Start → end:** 2026-12-04 17:59:44 → 19:28:08 (88.4 min), exit 0; commit 2c777ee. The principal point was also refined (`--mapper_args=--GlobalMapper.ba_refine_principal_point=1`, ARCORE_IMU_INVESTIGATION P2): two changes at once.
- **Errors during the run:** none (exit 0); warnings below.
- **Result:** `timing.json`: select 2.6, **SfM 17.4** (R-236: ≈ 21.6 without its pause), prior 1.8, init 17.7, train 29.0, ply 0.7 (total 69.2); `stages.tsv`: run_v8 70.2, layout 1.3, sem2d 12.5, sem3d / verify / sem3d2 0.4, mesh 0.5, meshlabels 1.4, web 0.1, webc 0.5 min. Route normal SfM, 1074 of 1092 placed (R-236: 1063), 95,284 points; lens fx 1572 / fy 1570, **cx 966.4** (R-236: held at ARCore's 1024.7), cy 541.7.
  - Gyro (`gyro_long.py`, 5 / 15 / 30 / 60 / 120 s): R-238 0.25 / 0.78 / 2.37 / **8.58** / 3.14° against R-236 0.35 / 0.94 / 2.49 / 3.13 / 2.32°: better over short spans, but some part of the walk turned wrong at 60 s; camera_check_final 974 / 1092 (R-236 1032).
  - Layout: **closed**, 4 walls 5.08 / 5.99 / 5.40 / 5.48 m, floor 29.91 m² (R-236: open, 5 walls) but **height 1.85 m** (warning "below 2.2 m").
  - Scale: **wrong, about a third too small**: `scale_check_metric` combined 1.320 ± 2.6 % (windows 1.339, segments 1.293, depth, points, imu; Birge 2.6) "+32.03 % ... probably wrong"; **`object_scale.py` (doors, no ARCore) 1.407 ± 3.1 %, "+40.74 % ... probably wrong"**; the Sim3 scale to ARCore was 0.560. Two independent methods agree that the pipeline's ARCore-based scale failed on this phone. Scaled by 1.32 - 1.41 the room is about 6.7 - 8.4 m × 7.1 - 7.7 m, height 2.44 - 2.60 m (not applied: no tool rescales a finished model).
  - Not judged yet: duplicates in the viewer / mesh (Tayyab). Two changes at once (pairs, principal point): which one helped is not separated.
- **Verdict:** inconclusive: closed outline and a fast SfM, but a wrong scale and a 60 s rotation error; needs Tayyab's look in the viewer and a rescale before any number is used.

### R-237 · 2026-12-04 · scan #14 without image-retrieval pairs

- **Who / machine:** Tayyab (agent; Tayyab 2026-12-04 ~13:00: "if you have a decent solution then try it") · RTX 3070 PC · `feature/robust-capture`
- **Why:** R-236's map is bent (pieces turned 10 - 33°, scale 0.49 - 0.89 m per unit); likely false matches from image retrieval between identical seat rows.
  Within D-014 / D-020: ARCore only chooses which frames are matched; the poses stay SfM's.
- **Command:** `dataset/r237.sh` (queued after R-235 so it does not disturb the benchmark's times): (1) copy of R-236's database with the retrieval-only pairs
  removed (32,233 pairs → 24,951 from ARCore's pairing; dry run on a copy), `sfm_colmap.py --stage map --pairs arcore --retrieval 0`; (2) bend check
  `dataset/r237_traj.py`; (3) only if it passes: `run_full.sh ... q3r0 -- --auto --weak_sift --vi_path --sfm_args=--retrieval 0`, then camera_check,
  scale_check_metric, bend check.
- **Rule fixed before the run** (bend check on two good realme rooms: newRoom v9e2e 78 % within 2 %, residual median 3.6 cm, window turn median 1.8°;
  roomAttempt2 81 %, 4.4 cm, 2.3°; R-236: 15 %, 2.82 m, 13.1°): passes if >= 60 % of cameras within 2 %, residual median <= 0.15 m, window turn median <= 4°.
  Window maxima are not used (short or straight windows give unstable fits: up to 164° on the good room).
- **Start → end:** 2026-12-04 13:10:48 → 13:18:37: map step 7.6 min, then the bend rule failed and the script ended itself (exit 3) before the full run; the coordinator's kill came after that and stopped nothing.
- **Errors during the run:** none in the run itself; the test was overtaken by new evidence (below).
- **Result:** map step: all 1092 frames in one component (retrieval-only pairs removed: 32,233 → 24,951). Bend check against ARCore: 14.5 % within 2 %, residual median 3.07 m, window turn median 17.0° (R-236: 15 %, 2.82 m, 13.1°) → fails the rule. **But the rule itself is invalid for this phone:** the same afternoon the gyroscope showed that the realme's ARCore is the path that drifts (R-236 investigation, second part). Against the gyro (`dataset/gyro_long.py`, median error at 5 / 15 / 30 / 60 / 120 s): R-237 0.36 / 1.21 / 3.34 / 4.17 / 3.37° vs R-236 0.35 / 0.94 / 2.49 / 3.13 / 2.32°: matching only ARCore-chosen pairs made the solution worse.
- **Verdict:** rejected (premise wrong: ARCore, not SfM, drifts on scan #14); replaced by R-238 (`--pairs visual`, no ARCore in matching).

### R-236 · 2026-12-04 · scan #14 (new upload): the newest pipeline as a test

- **Who / machine:** Tayyab (agent; Tayyab 2026-12-04 ~00:50: "i want to transfer new dataset, push it at top of priority and run our latest best pipeline
  to test on it") · RTX 3070 PC
- **Dataset:** `dataset/scan_014_f00644930565` (uploaded over Wi-Fi to the server in dry_run mode, 1631 MB in 41 s, 01:02:04), realme RMX5111.
  Capture check: 10,983 frames, 29.9 fps, 367 s, luma median 131 (108 - 153), nothing dark or overexposed, 10,936 poses, camera travel 10.07 m,
  ARCore tracking lost 0 %.
- **Command:** `bash dataset/q3_room.sh scan_014_f00644930565 R-236 g` = `WALL_REFINE=1 scripts/run_full.sh dataset/scan_014_f00644930565 q3 -- --auto
  --weak_sift --vi_path`, then camera_check and scale_check_metric. Default (CPU) COLMAP; PGSR on (OD-24 open). No held-out split (a production model).
- **Queue:** paused (`dataset/pause_queue.py suspend`, about 01:07) with R-227b in sensor_path step 4 (video_tracks) so only one GPU job runs;
  resumed after R-236.
- **Start → end:** 2026-12-04 01:04 → 04:11 (exit 0). Wall clock 187 min, of which 87.7 min suspended (01:09:01 → 02:36:44, Tayyab's pause, during SfM matching): **about 99 min of work.**
- **Errors during the run:** no errors (exit 0); layout warnings under Result. Paused (suspended, `pause_queue.py suspend`) about 01:10 on Tayyab's word ("pause run ill tell you when to start everything") during SfM matching (matches_importer); resumes when he says. Resumed 2026-12-04 about 02:37 (Tayyab: "ok you can start all tasks now im going to sleep"); R-227b stays suspended until R-236 ends (`dataset/after_r236.sh`), then R-235 and the rest follow.
- **Result:** stage times (`stages.tsv`, `timing.json`): select 2.9, SfM 109.3 (≈ 21.6 without the pause), prior 1.9, init 17.7, train 29.9, ply 0.9 min (run_v8 163.8 with the pause); layout 2.5, sem2d 13.7, sem3d / verify / sem3d2 0.2 each, mesh 0.8, meshlabels 4.2, web 0.1, webc 0.7 min. Route **normal SfM** (97 % of keyframes placed; no weak windows, no densify); DA3 priors aligned median error 4.3 % (raw Metric3D 11.0 %). camera_check_final: 1032 / 1092 confirmed, tilt median 1.53° (p90 3.10°). Scale: `quality.json` **doubtful** ("only 6% of the cameras agree with ARCore's positions"); scale_check_metric: window factor 1.0135 ± 0.020 (82 windows, 30 rejected, spread 8.4 %), verdict "unsure: the scale is not known to 5 % (+1.34 %, 2 sigma 6.28 %)"; sfm_scale_check ok (ratio median 1.31). Layout: height 2.43 m (ceiling: no clean candidate, strongest plane taken, warning), outline **not closed** (5 walls 7.25 / 6.06 / 7.30 / 3.88 / 2.70 m, 3 corners), floor area not computed. Semantics found doors, ceiling lights, a ceiling fan, an air conditioner. Web: 630,618 splats → SOG groups (webc). Not measured: held-out PSNR (no split).
- **Investigation 2026-12-04 (Tayyab: "looks coherent but not good, many faults and duplicates, chunks missing in the mesh"):** the SfM map is bent. After one Sim3 fit to ARCore, only 168 of 1088 cameras are within 2 % (residual median 2.8 m, up to 5.9 m); fitted in 30 s windows each piece matches ARCore to about 5 cm, but the pieces disagree in scale (0.49 - 0.89 m per unit) and are turned 10 - 33° against each other, mostly about the vertical axis. camera_check cannot see this (it checks tilt against gravity and 5 / 15 s gyro rotations; a slow yaw bend passes), which is why it confirmed 1032 frames. Likely cause: a lecture room with rows of identical seats and desks and plain walls. Features median 2627 per frame, 650 observations per frame (scan #8: 8150). Image retrieval (20 per frame) added 2320 verified pairs that ARCore did not propose; all 512 verified pairs between cameras > 5 m apart are from retrieval, and 99 % of them disagree with ARCore's relative pose (median epipolar error 6.9° against 0.5° for pairs < 1 m apart). Caveat: the ARCore-epipolar control is not clean (0.5° on neighbours: clock offset / crop), so "false matches between identical rows" is likely but not proven. Not tested yet: SfM with ARCore pairs only (`--retrieval 0`), or the sensor route on this scan. Mesh holes: floor under the seats never seen; double surfaces from the bent map.
- **Investigation, second part (2026-12-04 ~13:20; Tayyab: "after app updates ARCore tracking on my realme has stopped working properly, the blue dots drift"):** tested which path agrees with the raw gyroscope (`dataset/gyro_long.py`, independent of ARCore's VIO; median error at 5 s / 120 s): scan #14 SfM 0.35 / 2.3°, **ARCore 3.5 / 20.2°** (269 of 1088 frames confirmed). So the first part's "bent SfM map" was mostly ARCore drifting; SfM's rotations agree with the gyro. Same test on older scans: realme roomAttempt2 (video 2026-10-07) SfM 0.37 / 2.1, ARCore 0.43 / 6.0; realme newRoom (2026-10-10) SfM 0.35 / 1.3, ARCore 0.32 / 1.9 (healthy); realme scan_009 (2026-11-15) SfM 0.29 / 1.5, ARCore 6.1 / 161 with poses for 208 of 1000 frames (broken); Infinix scan #7 (2026-11-15) SfM 5.2 / 30, ARCore 4.4 / 29: **both** independent paths disagree with the gyro equally → on the Infinix the IMU data is the suspect, not SfM (evidence for the open Infinix camera_check question). The realme's ARCore broke between 2026-10-10 and 2026-11-15; an agent is reading the app history and every dataset's logs (read-only, `docs/progress/ARCORE_IMU_INVESTIGATION_2026-12-04.md`). Duplicates in R-236 remain unexplained by rotation; candidates: wrong ARCore-chosen pairs (R-237 supports this), scale or translation from ARCore.
- **Verdict:** kept as a test of the pipeline on a new realme room: it ran end to end unattended, but scale is doubtful and the layout is open (same failure kind as R-230); not a report number until the scale is understood.

### R-235 · 2026-12-03/04 · SfM speed: same cameras in a fraction of the time (scan #8)

- **Who / machine:** Tayyab (agent; Tayyab 2026-12-03 ~23:00: "is there no way we can reasonably fit stuff into the vram we have and gain insane speedups
  while preserving most of the quality", then "yes try the best approaches and figure this out overnight ... ill tell you when to start") · RTX 3070 PC
- **Branch / commit:** `feature/robust-capture`; new `src/arcore3dgs/sfm_bench_compare.py`, `src/arcore3dgs/arcore_tri.py` (tests 7, pass);
  `dataset/bench_r235.sh`, `dataset/bench_r235_select.py`, `dataset/q3_room_nr.sh` (reads `dataset/sfm_fast.env`).
- **Why:** on the Infinix construction sites the SfM stage takes 167 - 199 min, all on the CPU: COLMAP 4.2.0 for Windows has Ceres without CUDA, and
  the scans give ~8,150 observations per frame (scan #8: 1012 frames). Reference map step (R-227b, `dataset/bench_r235/ref/global_mapper.log`): global
  positioning 81.7 min, bundle adjustment 31.3, retriangulation 27.8; total 141.6 (SfM stage 167.1).
- **Reference:** R-227b's first SfM (8192 SIFT, full tracks, CPU), saved before vi_path replaced it: `dataset/bench_r235/ref/` (database, sparse0,
  logs; 1012 of 1012 placed; 0.484 m per model unit from 347 ARCore-consistent cameras).
- **Variants** (in this order; each on the same keyframes; map-only ones on a copy of the reference database):
  1. `thin200`: `--GlobalMapper.track_required_tracks_per_view 200` (positioning and BA on a subset of tracks, all points back in the retriangulation)
  2. `arcore_tri`: ARCore poses → point_triangulator → bundle adjustment, 2 rounds (`arcore_tri.py`; would need pipeline code, so reported only)
  3. `cap4096`: 4096 SIFT per frame (extraction + matching + map)
  4. `thin100`
  5. with the Windows CUDA + cuDSS COLMAP (path in `dataset/bench_r235/gpu_colmap.txt`, set 2026-12-03 23:10):
     `gpu_full`, `gpu_thin200`, `gpu_cap4096`
  6. `cap2048`
- **Rule fixed before the run** (`sfm_bench_compare.LIMITS`): a variant gives "the same cameras" if it places >= 98 % of the reference's frames and,
  after a robust Sim3 to the reference, camera centres agree to median <= 1 cm and p90 <= 3 cm, rotations to median <= 0.1 deg and p90 <= 0.3 deg.
  `bench_r235_select.py` then takes the fastest passing variant that is only options (map-only variants are charged the ~25 min extraction and
  matching they skipped), if it is at least 15 % faster than 167.1 min, and writes `dataset/sfm_fast.env`; R-228b / R-229b (`q3_room_nr.sh`) use it.
  Not measured: the run-to-run spread of the reference itself (a second full CPU solution would take 2.4 h); held-out PSNR of the models.
- **Set-up: the Windows GPU COLMAP** (agent, 2026-12-03 22:38 → 23:05, Tayyab: "get the windows CUDA exact same build"): COLMAP 4.2.0 built from source
  against `ceres-solver 2.3.0dev1 gpugplh83757e5_200` (conda-forge/label/ceres_solver_dev: CUDA + cuDSS on, as Linux `bs-colmap2`), libcudss 0.8.0.10,
  **CUDA 13.2** (not 12.9 as on Linux), MSVC 14.51 (Visual Studio 2026), arch 86; micromamba env + build in `tools/colmap2-build/` (5.2 GB; notes in
  `BUILD_NOTES.md`, scripts `build_windows.ps1/.bat`, env `colmap2-win-cu13.yml`). Use: `BUILDSCAN_COLMAP=<repo>	ools\colmap2-build\install\colmap_cudss.bat`.
  Checked: "COLMAP 4.2.0 ... with CUDA"; Ceres config.h without CERES_NO_CUDA / CERES_NO_CUDSS, ceres.dll links cudss64_0.dll; `global_mapper -h` has
  gp_use_gpu / ba_ceres_use_gpu. Errors: (1) 22:44 configure with CUDA 12.9: `C1189: unsupported Microsoft Visual Studio version`, then STL static
  asserts with -allow-unsupported-compiler; cause: nvcc 12.9 accepts MSVC < 19.50 and MSVC 14.51's STL needs CUDA >= 13.2 (STL1002); fix: CUDA 13.2 env with
  the CUDA 13 build of the same Ceres (resolved). (2) 23:05 first run exit 0xC0000135 (DLL not found): `cmake --install` overwrote the wrapper with
  COLMAP's own COLMAP.bat; fix: wrapper `colmap_cudss.bat` (resolved). Not yet tested: a GPU mapping run (R-235's gpu_* variants are the first; with
  8 GB VRAM the cuDSS global positioning may run out of memory as in R-109; sfm_colmap.py then reruns the map on the CPU).
- **Start → end:** 2026-12-04 10:59:16 → 13:10:48 (R-235: thin200, arcore_tri, cap4096, thin100, gpu_full stopped) and 13:18:38 → 17:59:43 (R-235c: gpu_thin200, gpu_cap4096, cap2048; paused 14:11 → 17:32 for Tayyab). Go given by Tayyab 2026-12-04 02:36.
- **Errors during the run:** gpu_full (Windows CUDA + cuDSS COLMAP, full tracks): **GPU out of memory after 272.9 s** (cudssExecute CUDSS_PHASE_FACTORIZATION ALLOC_FAILED, global positioning, 8 GB); sfm_colmap's fallback then reran it on the CPU, which only repeats the reference, so the coordinator stopped the bench at 13:10 (status shows `done R-235 exit 0`). Resumed as R-235c (`dataset/bench_r235c.sh`, 13:18:38) with `--gpu_fallback 0` for the remaining variants gpu_thin200, gpu_cap4096, cap2048; the finished variants are kept (thin200 31.0 min pass, arcore_tri 19.2 fail, cap4096 37.9 stage pass, thin100 33.4 pass). gpu_thin200 (GPU build, 200 tracks per view): exit 0 in 25.3 min (global positioning 43 s, bundle adjustment 87 s on the GPU; retriangulation on the CPU), not yet compared. 2026-12-04 ~14:20: paused on Tayyab's word ("pause everything i need to use pc for an hour") during gpu_cap4096's map step: its time will include the pause (recorded, not comparable); paused 14:11:01 → resumed 17:32:33 (Tayyab: "ok resume"), 3 h 21 min. gpu_thin200 compared: 1012 placed, centre 0.5 / 1.1 mm, rotation 0.011 / 0.022 deg (median / p90): passes.
- **Result:** (`dataset/bench_r235/results.tsv`; reference R-227b: map 141.6 min, SfM stage 167.1 min; same 1012 keyframes)

  | Variant | What | Map min | Whole SfM stage min | Placed | Centre median / p90 | Rotation median / p90 | Rule |
  |---|---|---|---|---|---|---|---|
  | thin200 | `track_required_tracks_per_view 200`, CPU | 31.0 | (≈ 56 with extraction + matching) | 1012 | 0.6 / 1.4 mm | 0.014 / 0.028° | pass |
  | thin100 | 100 tracks per view, CPU | 33.4 | (≈ 58) | 1012 | 2.1 / 8.7 mm | 0.068 / 0.294° | pass |
  | cap4096 | 4096 SIFT per frame, CPU | 32.2 | 37.9 | 1012 | 1.4 / 3.2 mm | 0.067 / 0.097° | pass |
  | **cap2048** | **2048 SIFT per frame, CPU** | **14.5** | **17.3** | 1012 | 2.4 / 4.1 mm | 0.090 / 0.128° | **pass (winner)** |
  | gpu_thin200 | Windows CUDA + cuDSS COLMAP, 200 tracks | 25.3 (positioning 43 s, BA 87 s on the GPU) | (≈ 50) | 1012 | 0.5 / 1.1 mm | 0.011 / 0.022° | pass |
  | gpu_cap4096 | GPU build, 4096 SIFT | 231.4 (includes the 3 h 21 min pause: ≈ 30 without) | 237.4 (≈ 36) | 1012 | 1.5 / 2.8 mm | 0.072 / 0.096° | pass, time not comparable |
  | gpu_full | GPU build, full tracks | out of memory after 4.5 min (cuDSS, 8 GB) | – | – | – | – | fail |
  | arcore_tri | ARCore poses + triangulation + BA (reported only) | 19.2 | – | 1002 | 0.59 / 2.06 m | 34.4 / 79.6° | fail |

  `bench_r235_select.py`: winner **cap2048** (17.3 min, 9.7x faster than 167.1 min), written to `dataset/sfm_fast.env` (`SFM_ARGS='--max_features 2048'`, default COLMAP); R-228b / R-229b (`q3_room_nr.sh`) use it. Not tested: cap2048 combined with thin200; cap2048 on textureless or realme rooms (tested on one Infinix construction site); held-out PSNR of models trained from the faster solutions; the reference's own run-to-run spread. arcore_tri's failure is consistent with the later finding that ARCore's stored calibration is off on both phones (ARCORE_IMU_INVESTIGATION).
- **Verdict:** kept: cap2048 is the setting for the Infinix reruns (rule fixed before the run); whether it becomes the pipeline default is Tayyab's decision (open).

### R-226 - R-230 · 2026-12-03 · Overnight: the newest pipeline on the other rooms (scans #5 - #8, lecture hall)

- **Who / machine:** Tayyab (agent; Tayyab: "execute a few runs on other rooms like lecture hall and the construction site scans too ... ive added 4 new datasets
  ... run it on them too ... queue up everything") · RTX 3070 PC
- **Branch / commit:** `feature/robust-capture` (D-130 default; `--vi_path` gated, R-223); `dataset/q3_room.sh`, `dataset/queue_q3.txt`, `dataset/night_q3.sh`
- **Datasets:** scan_005 - scan_008 (Umair's recordings, copied by Tayyab to `G:\Software\FYPDataset\dataset` on 2026-12-03 ~00:48 - 01:00, junctions in
  `dataset/`); lecture hall scan_3028a4de8fa0. Capture check (2026-12-03): all usable; scans #5, #6, #8 warn "the light changes strongly".
- **Command(s):** `WALL_REFINE=1 scripts/run_full.sh dataset/<scan> q3 -- --auto --weak_sift --vi_path`, then `camera_check.py` and `scale_check_metric.py`.
  Work folders: #7 / #8 on C: (`dataset/runs_q3/`), #5 / #6 / lecture hall on G:; a job is skipped with less than 8 GB free.
- **Goal:** production models of every room we have; which route each takes; scale checks; layout with refined walls. No held-out split (no scores).
- **Start → end:** R-230 started 2026-12-03 03:49:06.
- **Errors during the run:** **2026-12-04, R-227b (scan #8):** suspended 01:04 (for R-236) and caught again by the 01:09 pause, so Windows counted two suspensions; the 04:12 resume (`after_r236.sh`) undid only one, and run_v8 / sensor_path / video_tracks stayed frozen at 0 % CPU until about 04:20, when the coordinator resumed them again (video_tracks back at ~420 % CPU). Cause: `pause_queue.py suspend` does not skip processes that are already suspended. Cost: about 8 min. Not fixed in the script; resume twice if a process was paused twice. The same left run_full.sh / q3_room.sh / night_q3.sh (bash) suspended: run_v8 ended 10:04 and run_full.sh stood still until the coordinator resumed every queue process again at 10:35 (layout and semantics then went on). Cost: about 31 min more.
  - 03:47 - 03:49, R-226 - R-229 failed within a second each (exit 1): the links `dataset/scan_005 ... scan_008` made at 01:03 pointed to the literal path
    `G:/Software/FYPDataset/dataset$s` (a quoting mistake by the coordinator), so the folders were empty. Fix 04:09: Windows junctions to
    `G:\Software\FYPDataset\dataset\<scan>` (`toolpaths.link_dir`; a first `ln -s` in Git Bash copied the folders instead, 5.6 GB, removed at once,
    originals on G: untouched). Requeued as R-226b - R-229b after R-222b.
  - R-226b (scan #7, construction site, phone INFINIX X6833B; the earlier scans are realme): SfM 199.2 min (CPU global positioning and bundle adjustment,
    COLMAP's Ceres has no CUDA; 771k tracks from 11 M observations) placed 1022 of 1023 keyframes, but camera_check confirmed only 41 (tilt median 8.6 deg,
    p90 13.7; gyro 15 s median 13.3 deg). The SIFT retry (127.4 min) gave the same picture: 35 confirmed, tilt median 7.9 deg. Two independent SfM solutions
    agree with each other, so camera_check may be wrong for this phone (not checked yet: IMU / gravity axes or the time offset of the Infinix recording).
  - **Pipeline bug found (not fixed tonight):** run_v8.py sets the route to "sensor path" when camera_check confirms < 80 % of the placed frames, but after
    the retry it takes the retry's analysis (`an = new`), whose route says "normal SfM" again; the confirmation test is not repeated on the retry. So an
    unconfirmed SfM goes on as normal SfM (here: no sensor route, no vi_path). Not changed during the queue: the fix would send scans #8, #6, #5 to the
    sensor route, which is worse if camera_check is what is wrong on the Infinix. For Tayyab.
  - **R-226b result:** 2026-12-03 06:00:30 → 13:34:56 (454.4 min; commit c983499). `stages.tsv`: run_v8 select → ply 394.2 min (timing.json: select 2.2,
    SfM 326.6 = 199.2 + 127.4, prior 2.1, init 19.5, train 38.1, ply 1.6; total 390.2, the other 4.0 min are the four camera_check runs, not in the stage timers),
    layout 43.7 (!), sem2d 11.5, sem3d / verify / sem3d2 0.6, mesh 0.5, meshlabels 1.8, web 0.2, webc 0.8. Exit 0, no stage failed, no densify (all windows textured).
    Capture: 269 s, 26.9 fps, luma median 145. Route normal SfM (100 % placed, 3D obs per camera median 8668, ARCore tracked 96 %).
    camera_check: 35 of 1023 confirmed (tilt median 7.9 deg). `quality.json`: scale "doubtful" (21 % of cameras agree with ARCore; 3 % of directions confirmed).
    `scale_check_metric`: "ok: no correction is justified (-1.45 %, 2 sigma 2.80 %)". Layout: closed, 4 walls 4.36 / 4.42 / 4.17 / 4.14 m (refined 4.37 / 4.43 /
    4.19 / 4.16, 3 of 4 moved), floor 18.23 → 18.37 m², height 3.19 m (ceiling "the strongest one is taken", warning), 3 openings, no fixtures.
    Web bundle `scan_007_e6d4f090f88e_q3`. Verdict: kept as scan #7's model; whether its camera directions are right is open (Tayyab: look at it in the viewer).
    `run_times.py check`: the camera_check allowance was raised to 5 min (it runs up to four times).
  - 2026-12-03 about 14:50: the queue was paused (Tayyab needed the PC), then stopped on his request with the viewer server: R-227b (scan #8,
    on G:) stopped in SfM after select (3.1 min), no model; R-228b, R-229b, R-187, R-190 not started. Rerun later with `dataset/night_q3.sh`.
  - 2026-12-03 19:1x, resumed (Tayyab: "ok resume"). First the clean-up Tayyab asked for (`dataset/cleanup_2026_12_03.py`, list in
    `dataset/cleanup_2026-12-03.txt`: 168 regenerable intermediates, 67.5 GB; C: 5.6 → 41 GB free, G: 13 → 30 GB). Error at the restart: `night_q3.sh` wrote its
    status file with `>`, so the finished ids were lost and the queue began again with R-233 (19:19:23); stopped about 20 s later, before the export. R-233's
    model and eval (02:53 / 02:59) are unchanged, but its `gs_bed_nopgsr/train.log` was emptied (the original training log is lost). Fix: the script appends;
    the status file was rebuilt from TRAINING.md. The queue restarted with R-227b.
  - R-227b (scan #8, Infinix like #5 - #7): SfM 167.1 min on the CPU, 1012 of 1012 placed, camera_check 23 confirmed (tilt median 7.6 deg) → the SIFT
    retry started about 22:10. 2026-12-03 about 22:45, on Tayyab's word ("drop the 2nd scan if its solving nothing"), the coordinator killed the retry's
    `colmap global_mapper` (pid 48664): run_v8 logged "sfm failed (1)", kept the first solution, and because that one failed camera_check the run took the
    sensor route: `vi_path.py` on the first solution (the first time vi_path runs on an Infinix recording; it falls back to sensor_path.py if it fails).
  - R-228b / R-229b now run `dataset/q3_room_nr.sh` (same as q3_room.sh without `--weak_sift`: no second SfM). Tayyab also asked for the Windows GPU
    (CUDA + cuDSS Ceres) COLMAP, the same build as Linux `bs-colmap2` (R-061): being built by an agent under `tools/colmap2-build/` (not used by the
    queue until it is built and tested). The feature cap (4096) is not applied (Tayyab: only if it does not hurt quality; not measured).
  - 2026-12-03 23:17, R-227b, sensor stage: `vi_path.py` built all 1012 cameras (points 749,588, error 0.34 px, rounds converged, path rotation vs gyro
    0.01 deg at the start) and then failed its own final check: "Fail: camera_check: only 37 of 1012 frames confirmed by gravity and gyro". run_v8 fell
    back to `sensor_path.py` (warning in run_warnings). A camera path whose rotations come from the gyroscope cannot disagree with the gyroscope by 8 deg:
    strong evidence that camera_check.py, not the SfM, is wrong on the Infinix recordings (axis or time convention of its IMU, or its ARCore
    intrinsics fx 1377 / fy 1597 against SfM's 1428 / 1438). Not investigated tonight; for Tayyab.
  - **2026-12-04, R-228b (scan #6, Infinix, with D-131 and cap2048):** camera_check 1011 / 1013 confirmed → normal SfM (25.8 min). Error in training: steps 0.14 s up to step 7,000, then **2 - 3.7 s from step ~8,000** (ETA about 5.7 h at 21:26). Cause: at step 7,500 training switches to full resolution (`--dash_res_steps 7500`) with **2,116,952 Gaussians** (step-7500 checkpoint); that does not fit the 3070's 8 GB (7.9 GB in use, power 80 W) and Windows spills into shared memory. Growth already stops at 7,500 (`--stop_split_at` = iters / 2), so a split cap would not help (the coordinator first proposed it, then withdrew it). The same happened to R-227b scan #8 (2.84 M Gaussians, training 298 min); scan #7 (1.89 M) fitted (38 min). Tayyab (21:40): let it finish; an opt-in prune-to-budget at the resolution switch is to be built and tested on this checkpoint afterwards.
  - 2026-12-04 about 22:56, R-228b stopped on Tayyab's word ("Stop it, finish later") at step 9,380 / 15,000 (2.3 s/step, ETA 3 h 40 min). `night_q3.status` says "done R-228b exit 0": the exit code of a killed run is not passed on (see `fix/run-full-exit-code` on origin, not merged here). No `splat.ply`, no `stages.tsv`; `timing.json` select 2.35, SfM 25.84, prior 2.56, init 19.42 min. Step-7,500 checkpoint (2,116,952 Gaussians) copied to `dataset/ckpt_r228_7500/` for the `--gauss_budget` resume test (not run yet). Verdict: stopped, no model.
  - **R-229b (scan #5, Infinix, D-131 + cap2048, work folder on C: `dataset/runs_q3/`):** 2026-12-04 22:56:31 → 2026-12-05 00:36:05, stopped by the coordinator in the mesh-label stage on Tayyab's word ("stop everything rn i need the pc"), together with the upload server, the viewer dev server and adb. `stages.tsv`: run_v8 select → ply 85.9 min; `timing.json` select 3.29, SfM 22.00, prior 1.63, init 17.72, train 38.48, ply 1.64 (total 84.8). camera_check 996 / 999 confirmed (tilt median 1.50°, p90 2.73; 5 s 0.27°, 15 s 0.41°). Layout failed: "the room layout could not be computed: no walls, areas, labels or floor plan" (`run_warnings.txt`); semantics fell back; `mesh/mesh.ply` written; no web bundle. Scale not checked. Verdict: stopped; `splat.ply` kept, to be finished later (mesh labels, web) and the layout failure looked at.
  - 2026-12-06: the rest of the queue (R-239, R-187, R-190) aborted on Tayyab's word ("abort all runs for now we will run them later when we have the time"); `dataset/queue_q3.txt` emptied (old lines kept in `dataset/queue_q3_aborted_2026-12-06.txt`).
- **R-227b (scan #8) result:** 2026-12-03 19:20 → 2026-12-04 10:59:14, exit 0 (commit e10c4ca at the start). Wall clock includes about 188 min suspended (01:04 → 04:12, R-236 first and Tayyab's pause), 8 + 31 min stalls (double suspension, see Errors) and the killed retry (22:10 → 22:45). `timing.json`: select 3.3, SfM 334.1 (first solution 167.1 + retry until killed + the pause), sensor 341.7 (vi_path, then sensor_path; includes the pause), prior 1.6, init 1.7, train 298.0 (about 2 s/step with 7.8 - 7.9 of 8 GB in use), ply 2.7; total 983.2. `stages.tsv`: run_v8 914.2, layout 0.2, sem2d 12.6, sem3d 0.4, verify 0.2, sem3d2 0.4, mesh 2.5, meshlabels 5.3, web 0.3, webc 1.4 min.
  - Route: sensor-path chain (vi_path failed its camera_check, 37 / 1012; sensor_path.py used). camera_check_final: **18 of 1012** confirmed (610 frames checked), tilt median 8.4° (p90 12.3), gyro 5 s median 4.5°.
  - Scale: `quality.json` doubtful (18 % agree with ARCore, path partly rebuilt from the sensors, 3 % of directions confirmed, floor not seen, height 7.82 m implausible); `scale_check_metric` **"WRONG SCALE: -71.80 %, 2 sigma 2.90 %"** (points only, factor 0.282 from 310 frames); sfm_scale_check ok (ratio 1.00).
  - Layout: height 7.82 m (floor not seen, assumed 1.4 m below the cameras), 6 walls 3.65 / 7.00 / 5.94 / 3.84 / 0.96 / 9.26 m, outline not closed, no floor area. Warnings: strong light change during the recording; vi_path failed.
  - **Verdict: rejected** (scale wrong by about -72 %, height implausible). Scan #8 has no usable model; the sensor route made it worse than the normal SfM solution would likely have been, which again points at camera_check on the Infinix (open for Tayyab).
- **R-230 (lecture hall) result:** 2026-12-03 03:49:06 → 05:07:17 (78.2 min; `stages.tsv`: run_v8 select → ply 59.8 min = select 1.4, SfM 8.3, densify 2.0,
  prior 1.9, init 12.6, train 31.6, ply 0.8; layout 0.6, sem2d 12.4, sem3d / verify / sem3d2 0.4, mesh 0.8, meshlabels 2.5, web 0.1, webc 0.6). Exit 0, no stage failed.
  - Route normal SfM, 96 % of keyframes placed; densify on 13 weak / featureless windows of 36; camera refinement off (D-130).
  - camera_check: 1045 of 1092 frames confirmed (tilt median 1.8 deg, p90 3.6; 5 / 15 s median 0.8 deg).
  - Scale: `quality.json` "doubtful" (only 11 % of the cameras agree with ARCore's positions); Sim3 scale 0.950; `scale_check_metric`: "unsure: the scale is
    not known to 5 % (-16.02 %, 2 sigma 17.16 %)". The viewer shows "Sizes not verified".
  - Layout: 6 walls 9.12 / 4.97 / 5.41 / 7.87 / 0.70 / 3.05 m, 3 corners, outline not closed (no floor area), height 2.63 m (ceiling: "the strongest one is taken",
    possible floaters); wall_refine moved 1 of 6 walls (4.97 → 4.96, 7.87 → 7.89 m). Semantics: 1 window, 2 sockets, 3 ceiling lights, 1 ceiling fan.
  - Web bundle `prototype/web-ui/public/scans/scan_3028a4de8fa0_q3`. No held-out split, so no PSNR.
  - Timing: run_v8's line (59.8 min) is 1.2 min more than its stage timers (58.6): camera_check.py runs twice (after the analysis and after densify)
    outside them (D-128). `run_times.py check` failed on it; it now reports this as a WARN when auto.json shows camera_check ran.
  - Verdict: kept as the lecture hall's production model; its sizes are not verified (the room is larger than the walk, ARCore drifts).
- **Result:**
- **Verdict:**


### R-240 · 2026-12-07 · scan #5 with full features (comparison for the 2048 cap)
- **Who / machine:** Tayyab (agent) · RTX 3070 PC
- **Branch / commit:** `feature/robust-capture` (commit in `dataset/night_q3.status` at the start); `dataset/r240.sh`
- **Dataset:** scan_005_4aadb16181d9 (Infinix, 352.2 s); work folders on C: (`dataset/runs_q3/scan_005_4aadb16181d9/work_q3f*`)
- **Command(s):** `bash dataset/r240.sh` = `WALL_REFINE=1 scripts/run_full.sh dataset/scan_005_4aadb16181d9 q3f -- --auto --vi_path`, then camera_check and scale_check_metric
- **Goal:** Tayyab asked to inspect the 2048-capped splat (R-229b, finished first as R-229c: mesh labels and web export only) next to a full-feature one of the same recording. Compare SfM time, cameras, the splat by eye in the viewer.
- **Before the run (2026-12-07):** R-229b finished from `--from meshlabels` (log `dataset/r229c_finish.log`) so its web bundle exists for the viewer: 12:58:54 → 13:00:12, exit 0; meshlabels was not run by the script (no stage line; layout had failed), web 0.2 min, webc 1.1 min (bundle 27.1 MB, 1,975,369 splats, 41.75 dB against the trained model). Bundle `scan_005_4aadb16181d9_q3`, viewer on 127.0.0.1:4173.
- **Start → end:** 2026-12-07 13:00:22 → 13:25:34 (25.2 min), commit 31fa112, C: 13 GB free at the start
- **Stage times (from the COLMAP log time stamps and `gs_q3f/timing.json`):** select 3.92 min (999 frames, 980 with an ARCore pose); SfM not finished: feature extraction 13:04:26 → 13:05:17 (0.9 min), ARCore-guided pairs (23,503, same as R-229b) 13:05:17 → 13:09:21 (4.1 min), retrieval matching 13:09:22 → 13:25:26 (16.1 min), global_mapper started 13:25:27 and was stopped at 13:25:31 while loading the image features.
- **Errors during the run:**
  - 2026-12-07 13:25:31, sfm (global_mapper): the run stopped with no error message; `run_full.log` and `dataset/R-240.log` end at `> global_mapper`, `sparse/` is empty. **Cause:** the run was a background command of the agent session that started it; that session ended at about 13:25 and its background command was stopped with it (the next session was told "Background shell command didn't finish before the previous session ended", status stopped). It was not a pipeline or memory failure (no Windows application or system event between 13:20 and 13:30). `dataset/night_q3.status` says "done R-240 exit 0", which is wrong: the kill did not reach the outer script, which then ran its two checks and wrote that line. **Not resolved:** rerun needed, started so that it survives the agent session (detached).
  - 13:25:3x, after the run: camera_check (`FileNotFoundError ... work_q3f_sfm/sparse/0\images.txt`) and scale_check_metric (`FileNotFoundError ... work_q3f_sfmrames.json`) failed because there was no model. Follow-on errors only.
- **Result:** no model, no splat, so the splat comparison Tayyab asked for was not possible. One partial measurement on the same 999 frames and the same 23,503 guided pairs:
  - Feature extraction + matching: 20.9 min with full features vs 3.1 min with the 2048 cap (R-229b: 23:00:00 → 23:03:05 on 2026-12-04), about 6.7×.
  - Database: 2.71 GB vs 0.63 GB.
  - The mapper step itself (18.1 min in R-229b) was not reached, so the SfM stage total is not measured.
- **Verdict:** stopped; comparison not done. Rerun with the same command started detached from the agent session (e.g. `setsid nohup bash dataset/r240.sh &`) when Tayyab wants it.
