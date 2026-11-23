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

**Renumbered runs (2026-11-23, D-091).** Tayyab's branch `docs/featureless-tracking-plan` (pushed 2026-11-18 – 22) already
used R-047 – R-052, R-071 – R-100 and D-080 / D-081. Umair chose to renumber ours: **R-071 → R-101** (scan #6 GPU COLMAP;
tag `r071g6` and screen `run-r071g6` keep the old name), **R-072 → R-102**, the Step 4 session's R-085 / R-086 → R-103 /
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
| R-053 | 2026-11-19 | Layout re-runs on six rooms, no-roof check (#8), scratch output | this PC (Ubuntu, RTX 4000 Ada) | 8.8 min | scan #7: no roof, walls 3.12 m (was ceiling 3.435 m); 5 other rooms unchanged | Kept (#8) |
| R-054 | 2026-11-19 | scans #7 / #3: layout (#8 #9 #10) → semantics → mesh labels → web, tag `r1119a` | this PC (Ubuntu, RTX 4000 Ada) | 8.1 min | #7 no roof, 1 doorway + 3 window openings, open outline; #3 open outline flagged, triangle area gone, 4 false openings | Superseded (#9 fixed after it) |
| R-055 | 2026-11-19 | Layout on six rooms, `--debug`, default vs `--raised_max 1.5 --infer_gap 6` | this PC (Ubuntu, RTX 4000 Ada) | 16.9 min | scan #3 no false openings; `--raised_max` closes #7 and #8 (4 walls, 88–90°), drops nothing real | Kept (findings) |
| R-056 | 2026-11-19 | Four rooms, layout → web → plan with the 2026-11-19 defaults, tag `r1119b` | this PC (Ubuntu, RTX 4000 Ada) | 15.6 min | #7 no roof + 2 openings; #3 no false openings; newRoom closed, 29.41 m²; #8 open, 2 doorways | Kept (for Umair's checks) |
| R-057 | 2026-11-19 | Four rooms, layout → web → plan with the D-075 defaults, tag `r1119c` | this PC (Ubuntu, RTX 4000 Ada) | 16.7 min | #7 / #8 closed rectangles (17.99 / 26.44 m²); #3 tilt 0.29°; ceilings 4.3 → 0.04 cm; #8 lost a switch + socket | Kept (scan #8 corner = furniture, Umair) |
| R-058 | 2026-11-19 | scan #6 `scan_006_1e457a214ce1` (259.8 s), full pipeline, R-023 recipe + D-075 (`r1119`) | this PC (Ubuntu, RTX 4000 Ada) | 45.5 min, did not finish | 1159 frames, 12.56 M observations; COLMAP `global_mapper` killed by OOM (26.4 GB) at 16:14:39 while the agent ran web work | Failed (OOM in SfM) |
| R-059 | 2026-11-19 | scan #6 rerun after R-058, same recipe, PC kept quiet (`r1119b6`) | this PC (Ubuntu, RTX 4000 Ada) | 183.8 min (run_v8 162.5) | 1159/1159 frames; height 3.05 m, closed, 7 walls; 11 fixtures, 84 rejected | Kept (not checked by a person) |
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
- **Branch / commit:** `exp/first-linux-run` @ `76a68cc` (uncommitted changes: no)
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
- **Branch / commit:** `exp/first-linux-run` @ `84a267f` (uncommitted changes: no)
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
- **Result** (written up 2026-11-23 from the run's files): `work_r1119b6_sfm/gs_r1119b6/` (`splat.ply`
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
  switches, 1 crop check, 1 ceiling light). Not measured: tape (room height, wall lengths), fixture correctness (check sheet: R-085 on
  `feature/step4-triage`), render quality (no held-out split).
- **Verdict:** kept as the first model of scan #6 (#19); fixtures and dimensions not checked by a person yet.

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
- **Branch / commit:** `exp/colmap-cudss` @ `9f067d3` (uncommitted changes: no)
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
