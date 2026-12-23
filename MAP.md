# BuildScan3D: Map of the repository

**What is where, and what each file does.** Read this first in a new session (human or agent), then
[CLAUDE.md](CLAUDE.md) (how we work) and [docs/progress/STATUS.md](docs/progress/STATUS.md) (where the project stands).
Last checked against the code: 2026-12-01 (web bundle compression: `webc` stage of `run_full.sh`, `config.web.json`, `tools/splat-transform/`, D-115, branch `feature/webc-stage`; earlier 2026-11-19: online site: `publish_scan.py`, `remoteBundles.ts`, D-076, branch `feature/vercel-deploy`; web UI: `/api/scans` lists every scan bundle, D-074; earlier 2026-11-12: branch `feature/iqa-timing`: app changelog `android/CHANGELOG.md`, update checks on start and return, `iqa_ms`; earlier: app moved to `android/` §6, USB upload, light UI).
When you add, move, retire or repurpose a file, update this map in the same commit.

Markers: **[v9]** = part of the current best pipeline (v9 processing + v10 semantics) · [eval] = evaluation /
diagnostics · [v3] = the older SfM pipeline the server still runs · [legacy] = the ARCore-pose pipeline from before
2026-10-11, kept for the record · [exp] = experiment, not used by any pipeline · [dead] = backup copy, unused.

## 0. Where is ...? (quick finder)

| Looking for | Folder | Section |
|---|---|---|
| **Mobile app UI** (screens, buttons, menus, colours) | `android/app/src/main/` → screens in `java/com/buildscan3d/app/*Activity.java`, layouts in `res/layout/`, colours in `res/values/colors.xml`, logo `res/drawable-nodpi/logo.png` | 6 |
| Mobile app logic (recording, IQA, coverage, upload, USB / Wi-Fi link, updates) | same `java/com/buildscan3d/app/` folder | 6 |
| Reconstruction pipeline + "models" code (SfM, priors, 3DGS training, semantics, mesh) | `src/arcore3dgs/` | 2, 3 |
| AI model weights (Metric3D, Grounding DINO, SAM, CLIP) | not in git: `~/.cache/torch/hub`, `~/.cache/huggingface` (downloaded on first use) | 9 |
| Trained 3D models (results) | not in git: `saved_models/`, `dataset/<capture>/work_*` | 9 |
| Phone-upload server | `server/` (start: `scripts/start_server.sh`) | 4, 5 |
| Web dashboard + 3D viewer | `prototype/web-ui/` | 7 |
| **One command for everything** (server, runs, viewers, status) | `scripts/buildscan` (`scripts/buildscan help`) | 5 |
| **Which command, which arguments** (cheat sheet) | [docs/COMMANDS.md](docs/COMMANDS.md) | 8 |
| **How to run the full pipeline** | [docs/RUN_PIPELINE.md](docs/RUN_PIPELINE.md) | 8 |
| Launch / setup scripts | `scripts/` | 5 |
| Python environments | `envs/linux/` (Linux), `requirements*.txt` (Windows) | 1 |
| Tests | `tests/` | 11 |
| CI/CD (GitHub Actions) and APK checks | `.github/` | 11 |
| Project records (status, decisions, log, runs) | `docs/progress/` | 8 |
| Reports for evaluations | `docs/report/` | 1 |

## 1. Top level

| Path | What it is |
|---|---|
| `MAP.md` | This file |
| `CLAUDE.md` | Team workflow, logging rules, git rules, per-member preferences |
| `AGENTS.md` | Brand assets, UI theme, five-stage architecture, commit conventions |
| `README.md` | Overview and setup (its folder tree is out of date, STATUS §7.1) |
| `src/arcore3dgs/` | **The reconstruction pipeline** (all Python stages, section 3) |
| `src/Metric3D_v2/`, `src/process_dataset.py`, `src/visualize_trajectory.py` | First prototype (Sept 2026): Metric3D depth + ARCore poses → dense cloud. Superseded; `process_dataset.py` still has a test |
| `src/splat_compress/` | **Compression** (Zaid, branch `feat/splat-compress`): `v1_ply_prune_sh_ksplat/` (numpy prune + SH reduce, notes), `v2_ksplat_high_fidelity/` (notes only), **`v3_gpu/`** (config-driven torch engine, run on the lab GPU since 2026-11-30, R-149 - R-154): `PLAN.md`, `config.default.json` (all settings), `config.matrix.json` / `config.dials.json` / `config.v2.json` (the sweeps of R-154 / R-156 / R-157), **`config.ksplat.json` (R-164: `.ksplat` levels / SH degrees against `.spz` and `.sog`; needs the GaussianSplats3D converter outside the repo), **`config.web.json`** (the web preset, D-115: `.sog` as SOG v2, palette error 3, no pruning beyond invisible splats; used by the `webc` stage), `compress_gpu.py` (CLI: stages -> PLY / `.spz` / `.sog`), `pipeline.py`, `stages.py` (prune, sh_reduce, vq_sh), `significance.py` (render-based pruning: scores every splat over the training views with gsplat; `exclude_eval_views` keeps the scoring views away from the held-out ones), `writers.py` (PLY, `.spz` via `to_spz.mjs`, `.sog` via PlayCanvas splat-transform written as **SOG v2** because Spark 2.3.1 renders v3 wrongly (R-155), `.ksplat` wrapper; `decode_to_ply`), `evaluate.py` (original vs compressed rendered at the held-out views: PSNR, SSIM, depth difference in mm, optional `depth_max_m` cap; `Reference` caches the original's renders), **`sweep.py`** (one scan: pruning fraction x encoder, each row decoded back and scored against the original), **`bundle.py`** (web bundle per label group like `export_web.py`, with `scan.json` / `mesh.glb` from a template bundle, merged-bundle quality), `splat_io.py`, `config.py`. **[current]** (the viewer's bundles are first made by `arcore3dgs/export_web.py` as `.spz`; the `webc` stage of `scripts/run_full.sh` then rewrites them as `.sog` with `bundle.py`, on branch `feature/webc-stage` since 2026-12-01, not merged, R-161)
| `docs/progress/MERGE_NOTE_2026-12-01.md` | What the merge of 2026-12-01 into `master` contains, what was chosen, what each member has to do, what was not tested |
| `docs/progress/MERGE_NOTE_2026-12-02.md` | What the merge of 2026-12-02 into `master` contains, defaults, what is not tested |
| `scripts/legacy/` | Retired scripts (README inside): `compress_bundle.sh`, replaced by the `webc` stage (D-115) |
| `server/` | Phone-upload processing server (FastAPI) + RunPod / remote-GPU runners (section 4) |
| `scripts/` | Windows `.bat` launchers + the job-manager CLI (section 5) |
| `android/` | **The capture app** (Android, our code; moved here from `googleARCore/samples/hello_ar_java/` on 2026-11-12, D-063), section 6 |
| `googleARCore/` | Google's ARCore SDK and samples, vendored and unused (`samples/hello_ar_java/MOVED.md` points to `android/`) |
| `prototype/web-ui/` | Next.js dashboard + 3D scan viewer (section 7) |
| `prototype/requirements.md`, `prototype/POC_requirements.md` | Early product / POC requirements |
| `tests/` | pytest suite (CPU-only logic, runs in CI) |
| `docker/Dockerfile.gpu` | GPU image for RunPod (`umairishuman/buildscan-gpu:latest`); **out of date** (STATUS §6) |
| `.github/` | CI (`ci.yml`), CD (`cd.yml`), Docker build (`docker-gpu.yml`), APK checks (`android/`), PR template |
| `docs/` | Records, guides, proposal, papers (section 8) |
| `docs/report/mid-eval/` | Everything submitted for the FYP-1 mid evaluation (frozen) |
| `docs/report/final-eval/` | FYP-1 final report (due 2026-12-06), LaTeX draft started 2026-11-28 from the mid report's source; README inside; `DEMO_SCRIPT.md`, `UAT_SHEET.md` (drafts, 2026-11-30); **`REPORT_PLAN.md`** (2026-12-04, planner: what each chapter needs, format gaps, facts with sources, contradictions, two-day work plan), `WRITER_PROMPT.md` (prompt for the Sonnet writer session); `BuildScan3D_Final_Report/ThesisFigs/screens/` (screenshots of the running web UI, dated) |
| `docs/final-submission/` | FYP-1 final report PDF and presentation (drafts, 2026-12-01); README inside |
| `UI designs/` | Two design reference images for the web UI |
| `scratch/` | One-off Python scripts that once patched web-UI files (dashboard, logo, login image). Not used; to be archived once the owner agrees (D-049) |
| `envs/linux/` | Linux micromamba env files (`colmap.yml` → `bs-colmap`, `colmap2.yml` → `bs-colmap2` [exp, D-078: Ceres 2.3 cuDSS build env for `scripts/build_colmap_cudss.sh`], `nerfstudio.yml` → `bs-ns`, `system.yml` → `bs-system`) `requirements-nerfstudio.txt` (the Windows freeze minus Windows-only packages) and `bs-ns-activate.sh` (CUDA paths for gsplat's JIT build, copied into the env's `activate.d`). Used by this PC and, later, the Docker image (D-047, D-048) |
| `requirements.txt` | `nerfstudio-env` (Windows `pip freeze`) |
| `requirements-system.txt` | System Python 3.10: `run_v8.py`, COLMAP wrappers, Metric3D |
| `requirements-semantic.txt` | `semantic-env`: Grounding DINO, SAM, CLIP |
| `pytest.ini`, `.coveragerc`, `ruff.toml` | Test / lint config |
| `.env.example` | Template for `.env` (RunPod key, processing mode, upload token and size limit); `.env` is never committed |

**Not in git (gitignored), on the RTX 3070 PC only:** `dataset/`, `saved_models/`, `outputs/`, `tools/colmap_dl/`
(COLMAP 4.2 CUDA + vocabulary trees), `tools/cudnn9/`, `tools/splat-transform/` (npm, setup step 9), `nerfstudio-env/`, `semantic-env/` (section 9).

## 2. The current pipeline (v9 processing + v10 semantics), in order

Commands with all flags: STATUS §5. Python environment in brackets.

```
phone app (android/) ──── dataset/<capture>/  (dataset.mp4, poses.csv, ...)
   │  check_capture.py                                  [system]  sanity check before processing
   ▼
run_v8.py  [system Python; calls nerfstudio-env for export/train]
   select   select_sharp.py      gyro-aware sharpest frame per 0.2 s            -> dataset/<c>/work_v9/
   sfm      sfm_colmap.py        COLMAP 4.2 SfM, lens, undistort, Sim3 to ARCore -> dataset/<c>/work_v9_sfm/
   analyze  analyze_recording.py 5 s windows textured / weak / featureless / hole, route   (--auto only, D-099)
   sensor   sensor_path.py       camera chain from gyro / IMU + tracks when SfM fails      (--auto, sensor route)
   densify  densify_frames.py    extra video frames in weak windows, SfM export again     (--auto only)
   export   export_nerfstudio.py transforms.json for nerfstudio
   prior    mono_prior.py        Metric3D depth + normals aligned to SfM points (--auto: DA3-BASE + confidence cut-off)
            plane_seg.py         planar regions (CPU, in parallel)               (--planar)
            blur_motion.py       camera motion during exposure (in parallel)     (--blur)
   init     fast_mvs.py          fast PatchMatch dense init (or mono_init.py)    (--init fmvs)
   train    geo_splatfacto.py    splatfacto + DashGaussian + priors (+ --pgsr)   [nerfstudio-env]
   ply      ns-export            -> work_v9_sfm/gs_v9/splat.ply, timing.json
   ▼
layout.py          walls / floor / ceiling / corners / dimensions          [nerfstudio-env] -> gs_v9/layout/
semantic2d.py      2D fixture masks (Grounding DINO + SAM)                  [semantic-env]   -> work_v9_sfm/semantic2d_v10/
semantic3d.py      labels on the Gaussians, walls with areas, fixtures      [nerfstudio-env] -> gs_v9/semantic_v10/
verify_fixtures.py CLIP check of switches / sockets -> verdicts.json        [semantic-env]
semantic3d.py      again with --verdicts
mesh.py            TSDF mesh of rendered depth                              [nerfstudio-env] -> gs_v9/mesh/
mesh_labels.py     labels onto the mesh, areas, .glb                        [nerfstudio-env]
export_web.py      .spz groups + scan.json + mesh for the viewer (to_spz.mjs, Node) -> prototype/web-ui/public/scans/<name>/
plan_export.py     floor plan                                               [nerfstudio-env] -> gs_v9/layout/
webc               splat_compress.v3_gpu.bundle: the groups as .sog v2, in place [bs-ns, GPU]  (D-115, optional: WEBC=0 / no tools/splat-transform = skipped; .spz -> gs_v9/web_spz/)
```

## 3. `src/arcore3dgs/`, file by file

Scripts call each other by path from `run_v8.py` (`HERE = src/arcore3dgs`); the shared modules are `common.py`
(imported by 7 scripts), `imu.py` and `toolpaths.py` (tool locations per OS). Each script's docstring has its full usage.

**Capture loading and frame selection**

| File | Does | Status |
|---|---|---|
| `toolpaths.py` | Where COLMAP and the nerfstudio env live on Windows (old layout) or Linux (micromamba envs); `BUILDSCAN_COLMAP` / `BUILDSCAN_NS_ENV` / `BUILDSCAN_MAMBA` override; `ns_cmd()` runs nerfstudio programs inside the activated `bs-ns` env on Linux (needed for gsplat); directory link helpers. Used by `run_v8.py`, `sfm_colmap.py`, `fast_mvs.py`, `mvs_init.py`, `colmap_mvs.py` | **[v9]** shared |
| `common.py` | Loads a capture (video + poses + points), pose interpolation at frame time, intrinsics, OpenGL→OpenCV, tracking gaps | **[v9]** shared |
| `check_capture.py` | Validates a recording before processing (files, sync, tracking, dropped frames, blur, exposure, re-anchors) | **[v9]** |
| `capture_gate.py` | Seconds-long check at the start of `run_full.sh`: stops unusable recordings (no / cut-off / black / frozen video, no poses, full disk) with the reason, warns about the rest (dark, overexposed, light changes, lost tracking) | **[v9]** |
| `select_sharp.py` | Gyro-aware keyframes: least predicted blur per window, uses `camera.csv` exposure | **[v9]** |
| `prepare.py` | Laplacian keyframes + Metric3D depth cache, tracking-loss settle | [v3] [legacy] |
| `filter_frames.py` | Drops post-tracking-loss frames from an existing work dir | [legacy] |
| `imu.py` | Extracts gyro + accelerometer from the ARCore MP4's protobuf tracks | used by fallback / select |

**Camera poses**

| File | Does | Status |
|---|---|---|
| `sfm_colmap.py` | COLMAP 4.2: features, ARCore-guided / retrieval pairs, global mapper, lens self-calibration, undistortion, Sim3 to ARCore (levelled with ARCore gravity since D-071), mis-registration filter; if `global_mapper` runs out of GPU memory, reruns the map step on the CPU (`--gpu_fallback`, `gpu_fallback.json`, D-093). COLMAP path from `toolpaths.py`; `tools/cudnn9` only for the rejected ALIKED path | **[v9]** [v3] |
| `fallback.py` | IMU featureless-tracking fallback: bridge tracking gaps, detect heading jumps | [v3] [legacy]; not in `run_v8.py` (OD-6) |
| `relocalize_pnp.py` | Re-aligns post-gap segments to the map with PnP | [legacy] |
| `relocalize.py` | Earlier image-content relocalisation of post-gap segments | [legacy] |
| `validate_realign.py` | Checks the re-alignment with independent SIFT matches | [eval] [legacy] |
| `ba.py` | Own GPU bundle adjustment (Schur LM) with ARCore priors | [legacy] |

**Depth, priors, initialisation**

| File | Does | Status |
|---|---|---|
| `mono_prior.py` | Metric3D depth + normals per frame, aligned to SfM points (fp16 default); `--fill_scale`: frames with < 5 SfM points get a time-interpolated scale instead of no prior (R-092); `--da3 <weights>`: Depth Anything 3 (DA3-BASE, Apache 2.0, D-098) in overlapping chained chunks instead of Metric3D, `--da3_conf_min` (R-133: 1.1) no prior where DA3 is unsure, `--da3_poses` (tested, not used) | **[v9]** |
| `plane_seg.py` | Per-frame planar regions for the planar prior (empty refit skipped, R-132) | **[v9]** |
| `blur_motion.py` | Per-frame camera motion during exposure for the blur model; `--source gyro --gyro_calib --per_frame_exposure` for captures without ARCore (`run_v8.py --blur_gyro`, FEATURELESS 10.f) | **[v9]** |
| `fast_mvs.py` | Fast dense init: PatchMatch on every 7th frame at 640 px | **[v9]** |
| `mono_init.py` | Dense init from aligned mono depth (12 s, loses few-view detail) | [exp] option `--init mono` |
| `mvs_init.py` | Dense init from a full COLMAP PatchMatch (v6, 2 h 15 min) | [exp] v6 recipe |
| `colmap_mvs.py` | COLMAP PatchMatch on our fixed BA poses | [legacy] |
| `mvs.py` | Own plane-sweep MVS guided by Metric3D | [legacy] |
| `align_fuse.py` | Per-frame Metric3D scale + two-pass TSDF fusion | [legacy] |
| `pocket_prior.py` | PocketGS-style keyframes + dense consistent prior | [legacy] |
| `make_init.py` | Init from BA + MVS-measured points | [legacy] |

**Training**

| File | Does | Status |
|---|---|---|
| `run_v8.py` | One-command driver for the v9 pipeline, times every stage. Finds the nerfstudio env through `toolpaths.py`; `--pose_opt`, `--train_args`, `--blur_gyro`, `--prior_args` (FEATURELESS 10.d – 10.f); **`--auto`** (D-099): the recipe + stages `analyze` / `densify`, DA3 priors, frame budget, choices in `gs_<tag>/auto.json`; `--stream_images` (low-RAM training, lets `--frame_budget` go above 1100) | **[v9]** |
| `geo_splatfacto.py` | Splatfacto subclass: DashGaussian, depth / normal / planar priors, blur model, PGSR-lite, checkpoints + `--resume`; `--pose_opt` (SO3xR3, applied once per view incl. blur / PGSR passes); `--path_prune <r>` (removes Gaussians reaching into the camera path every 500 steps); `--stream_images` (opt-in, low RAM: `stream_datamanager.py` + `lazy_prior.py`); `--gauss_budget N` (opt-in: prune to N Gaussians at `--stop_split_at`, `gauss_budget.py`) | **[v9]** `--plane_anchor` (R-126), `--blur_learn` (R-129). |
| `stream_datamanager.py` | `geo_splatfacto.py --stream_images`: FullImageDatamanager subclass that keeps the image files' bytes in RAM and decodes each training image when a step uses it (thread prefetch); same batches as the cached path; distorted cameras fall back to the cached path | [exp] (2026-12-04, not yet tested in a GPU run) |
| `lazy_prior.py` | `geo_splatfacto.py --stream_images`: per-frame reads from the packed prior `.npz` (byte ranges of the uncompressed members) instead of holding it in RAM; `ram_report()` (psutil) | [exp] (2026-12-04) |
| `gauss_budget.py` | `geo_splatfacto.py --gauss_budget N`: once densification stops, prunes the lowest-opacity Gaussians to N through gsplat's `ops.remove` (Adam moments + strategy state stay aligned); `rebind_optimizers` re-attaches the optimizers to the Gaussians after a checkpoint `--resume` | [exp] (2026-12-04, R-228b; CPU tests only, not yet tested in a GPU run) |
| `export_nerfstudio.py` | Writes `transforms.json` for nerfstudio | **[v9]** [v3] |
| `train.py` | Own gsplat trainer (experiments only, D-010) | [exp] |
| `train_fixed2_backup.py`, `train_v3_backup.py` | Old copies of `train.py` | [dead] |

**Structure, semantics, mesh, export**

| File | Does | Status |
|---|---|---|
| `layout.py` | Room layout: any number of walls, floor, ceiling, corners, dimensions, `plan.png`; since 2026-11-19 also no-roof detection (`open_top`, #8), wall-gap openings (`openings.py`, #9), `room_closed` + warnings (#10); options `--debug`, `--raised_max`, `--infer_gap` (off) | **[v9]** |
| `openings.py` | Doorways and window openings without a leaf / frame from gaps in each wall's surface with the model seen through them; used by `layout.py` (#9) | **[v9]** shared |
| `plan_export.py` | As-built floor plan from `layout.json` (+ `semantic.json`): `plan.json`, `plan.svg`, `plan.dxf` (R12, layers WALLS / OPENINGS / FIXTURES / TEXT); `--square` turns near-right-angle walls and writes `plan_square.json|svg|dxf` instead (on in `run_full.sh` since D-075) (#12, plan 4.9) | **[v9]** stage `plan` of `run_full.sh` |
| `level_model.py` | Levels an already trained model with ARCore gravity (rotates splats incl. colour coefficients and poses) into a new tag, for models exported before D-071 (2026-11-12) | **[v9]** one-off tool |
| `semantic2d.py` | Grounding DINO + SAM fixture masks on upright frames, decoy classes, tile pass | **[v9]** semantic-env |
| `semantic3d.py` | Votes 2D labels onto Gaussians, structure from layout, fixture instances + geometry rules | **[v9]** |
| `verify_fixtures.py` | CLIP crop check of switch / socket candidates | **[v9]** semantic-env |
| `mesh.py` | TSDF mesh from rendered depth (Open3D 0.19), PGSR unbiased depth, shell flatness | **[v9]** |
| `mesh_labels.py` | Labels onto the mesh, shell denoising, areas, `.glb`; `--clean_ceiling` own radius for the ceiling (off, #18) | **[v9]** |
| `export_web.py` | Splits the model into label groups (`.spz`), `scan.json`, mesh for the viewer | **[v9]** |
| `to_spz.mjs` | PLY → `.spz` with Spark's encoder (run from `prototype/web-ui`, Node) | **[v9]** |
| `structure.py` | Older box-room structural layer (planes, walls, openings) | [exp] superseded by `layout.py` (its ceiling-height item marked obsolete 2026-11-19, #18) |
| `planarize.py` | Post-hoc snapping of splats to planes | [exp] rejected (D-017) |
| `clean_splats.py` | Floater pruning by measured free space; `--mono` uses the depth priors for sensor-path models, `--exclude` leaves held-out frames out (R-100) | [exp] not default (D-040) |

**Evaluation, diagnostics, viewing**

| File | Does | Status |
|---|---|---|
| `eval_offpath.py` | Off-path split metrics (PSNR, SSIM, sharpness, flatness, blocked views) + sheets | [eval] current |
| `eval_align.py` | Held-out PSNR / SSIM after test-pose alignment (model frozen, 6-DoF + colour per frame), for models trained with `--pose_opt` (R-084) | [eval] current |
| `prune_near_path.py` | Removes Gaussians reaching within a radius of the camera path from a trained `splat.ply` (blocked views, R-087 / R-089); `path_points()` is also used by `geo_splatfacto.py --path_prune` | [eval] current |
| `room_planes.py` | Room planes (walls / floor / ceiling) from plane_seg regions lifted with the depth priors + SfM points, before training; top-view `room_plan.png` (FEATURELESS §11.b, R-094) | [v9] experiment |
| `plane_prior.py` | Rewrites the depth / normal priors from the room planes: per-frame scale tied to the planes, plane depth + normal on agreeing planar pixels; before / after cross-frame consistency (FEATURELESS §11.c) | [v9] experiment |
| `prior_consistency.py` | Switches off depth-prior pixels that other views contradict (free space in front of them in time neighbours / loop partners); each frame keeps its own depth (FEATURELESS §11.c second form, R-098) | [v9] experiment |
| `scale_drift.py` | Corrects the scale drift of a sensor camera path with the room height (floor / ceiling distances per frame), re-triangulates the points (R-094); its `read_model` / `write_model` are used by loop_path.py | [v9] experiment |
| `loop_path.py` | Closes the loops of a camera path: camera centres solved again from the path's steps + the direction of verified image pairs >= 5 s apart (validation on held-out pairs), points re-triangulated, `loop_pairs.json` for `prior_ba.py --pair_priors` (FEATURELESS §11.d, R-096) | [v9] experiment |
| `analyze_recording.py` | Analyzer, first part (D-095): per 5 s window placed share, 3D observations, blur, ARCore; labels textured / weak / featureless / hole; path holes; suggested camera route; writes `analysis.json` (R-124); the `analyze` stage of `run_v8.py --auto` (D-099) | **[v9]** |
| `plane_snap.py` | Room-plane anchoring preview: one shared plane per wall / floor / ceiling from the trained splats (copies merged by footprint), splats near it snapped on, no training (R-125) | [exp] |
| `plane_anchor.py` | Room-plane anchoring during training (`geo_splatfacto.py --plane_anchor`): planes refitted from the splats (copies merged by footprint, one floor / ceiling), splats moved onto them every 100 steps (R-126) | [exp] |
| `arcore_fill.py` | Places unplaced ARCore-tracked keyframes in path holes with a local ARCore → model Sim3 per ARCore segment, checked by image matches (R-127: rejected on scan_009, ARCore positions unreliable); also `sampson_check`, `write_with_new` helpers | [exp] |
| `direction_fill.py` | Places unplaced keyframes in path holes from image-pair directions with gyro rotations, checked by Sampson error (R-127: 29 placed, model −0.74 dB) | [exp] |
| `densify_frames.py` | Adds video frames between placed keyframes in weak / featureless windows (gyro rotation, interpolated position) (R-128: +0.29 dB, +3.6 min, kept); the `densify` stage of `run_v8.py --auto` (D-099) | **[v9]** |
| `sensor_path.py` | The scan_009 camera chain as one stage (gyro bias, gyro rotations, prior BA, video tracks, mid export, scale drift, loop closure; R-071 → R-096) for recordings normal SfM cannot place; `--track_dirs` adds R-079's track-direction rot_sfm (R-140); the `sensor` stage of `run_v8.py --auto` (D-099, R-135) | **[v9]** |
| `vi_path.py` (+ `vi_ba.py`, `vi_init.py`, `vi_tracks.py`, `frame_times.py`) | Cameras by a visual-inertial bundle adjustment (gyro, accelerometer, rolling shutter, true frame times from the mp4) for recordings SfM cannot place; `run_v8.py --auto --vi_path` uses it on the sensor route, sensor_path.py as fallback (R-193, R-200) | [experiment] |
| `sem2d_empty.py` | Stand-in for `semantic2d.py` when fixture detection is skipped (`run_full.sh` with `SEMANTICS=0`): an empty detections file, so `semantic3d.py` labels the structure only | **[v9]** |
| `wall_refine.py` | Moves a finished layout's walls to the SfM points (R-195): dimensions, areas and plan; not called by `run_full.sh` yet | [experiment] |
| `layout_clean.py` | Drops short wall remnants at corners and tiny steps from a layout.json, joins the neighbours (R-224); not called by layout.py yet | [experiment] |
| `plane_consistency.py` | Puts the planar parts of the depth priors onto planes from the SfM points, before training (R-198); off by default, not called by the pipeline | [experiment] |
| `semantic_fallback.py` | Stand-in for `semantic3d.py` when the layout or the labelling failed: everything "other", so the web bundle is still made | **[v9]** |
| `scan_quality.py` | Can the sizes be trusted? ok / doubtful / unknown from the run's own files; collects the warnings of the capture check and the run; `export_web.py --quality` puts both into `scan.json` | **[v9]** |
| `da3_loader.py` | Imports Depth Anything 3 from outside the repo with stand-ins for its unused export modules (D-097); numpy Umeyama in place of DA3's evo-based pose alignment | **[v9]** (`mono_prior.py --da3`) |
| `prior_vs_model.py` | Depth-prior variants against a trained model's rendered depth, or (`--consistency`) neighbour agreement with our cameras (R-133) | [eval] |
| `loop_match.py` | Second loop round: picks pairs that see the same surfaces at different times with the corrected cameras + depth priors, matches them (ALIKED + LightGlue, copy of the database), pair directions in the model's world (R-097) | [v9] experiment |
| `offpath_views.py` | Fixed off-path views of trained splats: 8 views from the room centre (colour + depth) and a top view of a horizontal slice (walls as lines vs ghost copies) (FEATURELESS §11.e) | [eval] |
| `vggt_chunk.py` | VGGT (downloaded, outside the repo, D-081) on a chunk of keyframes or dense video frames: rotation vs the gyro / an SfM model, positions vs the model, depth consistency vs the Metric3D priors (R-093) | [experiment] `--da3`: Depth Anything 3 instead of VGGT (R-130). |
| `eval_perframe.py` | Per held-out frame: PSNR of a held-out model vs a model that saw the frame, 3D support, time (R-084's per-stretch table) | [eval] current |
| `stretch_stats.py` | Per SfM model: 3D observations per camera, path smoothness, overall and in time stretches; movement vs a reference model | [eval] current |
| `track_dir_check.py` | Agreement of video-track pair directions with a model's path, by support and time stretch (R-077 – R-079) | [eval] current |
| `render_compare.py` | Two models on their common training views: PSNR per model and a photo / A / B sheet (R-081) | [eval] current |
| `compare_sfm.py` | Compares SfM runs of the same database (R-061, CPU vs GPU solver): registered images, points, observations, track length, reprojection error, lens, ARCore Sim3, and per pair the camera-pose differences after a Sim3 alignment and of the exported metric poses; writes a JSON | [eval] current |
| `fixture_checklist.py` | Fixture check sheet for one room from `semantic.json` (+ layout): every accepted fixture with height, size, wall, a real / wrong class / false column, a missed table and per-class summary; `--rejected` also lists the rule-rejected candidates (plan 4.2, E3) | [eval] current |
| `make_split.py` | Writes the held-out list for `run_v8.py --split` / `eval_offpath.py`: 6 × 3 s stretches of the walk (D-070); `--add` merges another held-out list (still frames) | [eval] current |
| `sfm_scale_check.py` | Finds parts of an SfM model rebuilt at the wrong scale ("mini room"): per-frame SfM depth / Metric3D depth from `mono_prior` (TRAINING R-066, R-067) | [eval] diagnostic |
| `enhance.py` | Contrast-enhanced copies of the keyframes for feature extraction (`sfm_colmap.py --enhance`, R-186) | [experiment] |
| `relight.py` | Copies of a keyframe folder under simulated light (dim, exposure jumps, colour cast, overexposed) for the lighting test (R-187) | [eval] |
| `scale_check_metric.py` | Metric scale of a finished SfM model from six sources (Sim3, windows, ARCore stretches, points, depth, accelerometer) with an uncertainty; changes nothing (R-194) | [eval] |
| `object_scale.py` | Metric scale of a finished model from known-size objects, without ARCore: door head height / width from `semantic.json` (accepted and rejected candidates, scale-free gates), brick course period from the wall Gaussians in `splat.ply`; factor + sigma in scale_check_metric's convention; not called by the pipeline ([OBJECT_SCALE_2026-12-04](docs/progress/OBJECT_SCALE_2026-12-04.md)) | [experiment] |
| `texture_probe.py` | Per keyframe: SIFT keypoints, LSD long lines, faint / strong gradient share; grouped by ARCore pose state and by whether a model kept the frame (FEATURELESS_TRACKING_PLAN §1.1) | [eval] diagnostic |
| `gyro_check.py` | Gyro rotation check of an SfM model: IMU→camera rotation + time offset from the model, per-frame rotation disagreement with the gyroscope; `fill_rotations` gives rotations for frames SfM could not place. Used by `sfm_colmap.py --gyro_thr` (FEATURELESS_TRACKING_PLAN step 1, R-047) | **[v9]** option, default off |
| `camera_check.py` | Are the camera rotations right over the whole walk: gravity per frame and the gyroscope over 5 / 15 s (gyro_check.py only looks 1 s ahead, R-191). Decides the `--weak_sift` retry, sends a "fully placed" but wrong SfM to the sensor path (`--auto`), feeds `scan_quality.py` | **[v9]** |
| `known_rot_pnp.py` | Places a camera from >= 2 matched 3D points with its rotation fixed (gyro); cut-gap test vs PnP. Used by `sfm_colmap.py --place_unplaced` (R-049) | [experiment] option, default off |
| `imu_scale.py` | Metric scale of an SfM model from the accelerometer (pre-integrated over keyframe triplets, VINS-style), gravity and bias; `--gyro_orient` | [eval] diagnostic |
| `gyro_pairs.py` | Rejects image pairs whose matches contradict the gyro rotation; `Orientation` (gyro integrated once over a capture, bias removable) | [experiment] |
| `rot_sfm.py` | SfM with gyro rotations + positions from pair directions and the accelerometer (one linear system), then COLMAP triangulation / BA (R-051: rejected on scan_009); `--bg_json` (bias from `gyro_loop_bias.py`), `--max_dt 300` for loop pairs (R-071); `--extra_pairs` / `--extra_w` / `--extra_min_inliers`: pair directions from `video_tracks.py` (R-077, R-079) | [experiment] |
| `arcore_tri.py` | SfM map step from ARCore poses: point_triangulator with the poses fixed, then bundle adjustment (lens too), `--rounds` times; for well-tracked textured recordings (R-235) | [experiment] |
| `sfm_bench_compare.py` | Cameras of a candidate SfM model against a reference of the same keyframes, in metres (scale from ARCore) and degrees; `LIMITS` = R-235's same-cameras rule | [eval] |
| `prior_ba.py` | Bundle adjustment of a COLMAP text model with soft gyro / accelerometer priors on consecutive keyframes (rotation 0.1° + 0.1°/s, position 0.02 + 30% of the step); same LM / Schur solver as `ba.py` (R-052, R-071, R-072); `--adapt_n`: position prior tight where a pair has few 3D observations, loose where it has many (R-078); `--pair_priors`: keeps the relative position of loop pairs from loop_path.py (R-096) | [experiment] |
| `video_tracks.py` | KLT point tracks through every video frame, checked against the gyro rotation (2-point RANSAC), triangulated into a COLMAP text model; `--pairs_out` writes keyframe-pair correspondences for `rot_sfm.py` (R-073 – R-080) | [experiment] |
| `rs_rectify.py` | Rolling-shutter rectification of keyframes with the gyro (per-row rotation, lens distortion kept); `--probe_only` finds the readout direction from the video; `rectify_points` used by `video_tracks.py --rs 1` (FEATURELESS 10.b, not trained yet) | [experiment] |
| `track_loop.py` | Rounds of video tracks → `rot_sfm.py` → adaptive `prior_ba.py` until the kept cameras stop rising (FEATURELESS 10.c, not run yet) | [experiment] |
| `still_frames.py` | Still stretches of a capture from the gyro; held-out list of sharp frames for `make_split.py --add` (FEATURELESS 10.a) | [experiment] |
| `gyro_loop_bias.py` | Gyro bias from the 5-point rotations of all verified image pairs (far-apart pairs see the drift); writes the bias for `rot_sfm.py --bg_json` (R-071, R-072) | [experiment] |
| `vggt_poses.py` | VGGT (learned poses) on chunks of keyframes, chained, checked against gyro / accelerometer / ARCore, written in the export layout. Needs VGGT outside the repo; **never run** (needs Tayyab's OK) | [experiment] not run |
| `gap_test.py` | Cut-gap test: removes windows of keyframes from a trusted model and predicts their rotation from the gyro (plan step 0 / 3) | [eval] |
| `tape_check.py` | Model vs tape table for a room (`<dataset>/tape.csv`: layout room length / width / height or values measured in the viewer), mean / max error, NFR6 (≤ 5%) check (COMPLETION_PLAN E2) | [eval] current |
| `spz_quality.py` | Web `.spz` splats against the trained `.ply`: decodes Spark's spz (v2 / v3), renders both from the same cameras, PSNR / SSIM of the compression alone and the size (COMPLETION_PLAN 5.4, E6; R-139) | [eval] current |
| `sfm_compare.py` | Two SfM models of the same keyframes: frames placed (overall and per 15 s) and camera disagreement after a Sim3 fit; E1 visual-only vs ARCore-guided (`sfm_colmap.py --pairs visual`, R-142) | [eval] current |
| `fair_compare.py` | Compares models from different SfM runs (trimmed Sim3 + test-pose refinement) | [eval] current |
| `compare_models.py` | Photometric + geometric metrics and sheets on held-out frames | [eval] |
| `compare.py` | Older held-out comparison | [eval] [legacy] |
| `fit_diag.py` | Full-res fit on training views + optical-flow misalignment | [eval] |
| `diagnose.py` | Render-only "why is it blurry" check (train vs held-out, splat stats) | [eval] |
| `consistency.py` | Finds frames whose depth contradicts other views | [eval] [legacy] |
| `before_after.py`, `grazing_views.py` | Comparison image sheets | [eval] |
| `view.py` | gsplat browser viewer with measure tool, port 7010 | viewer |

## 4. `server/`

| File | Does |
|---|---|
| `main.py` | FastAPI app: `/upload`, `/status`, `/jobs`, `/logs`, `/retry`, `/datasets`, `/reprocess`, `/download`, `/config`, `/health`; modes local / runpod / remote / dry_run. Logs devices that connect, uploads while they arrive and every failed request; answers the app's server search on UDP 8001 (D-057). Saves uploads as `dataset/scan_<NNN>_<id>` and answers with the scan number (D-065). Security (D-111): shared token `BUILDSCAN_UPLOAD_TOKEN` in header `X-BuildScan-Token` on every POST that changes something (open with a start-up warning when unset), `POST /config` only from 127.0.0.1 / ::1, dataset-name check on `/reprocess` and `/run-on-pod`, upload size limit `BUILDSCAN_MAX_UPLOAD_MB` (default 4096) |
| `scan_numbers.py` | Scan numbers: every recording in `dataset/` numbered 1, 2, 3 in arrival order, register `dataset/.scan_numbers.tsv`; folders without capture files (e.g. `dataset/r061/` test logs) get no number; used by `main.py` and `scripts/buildscan` (D-065) |
| `pipeline.py` | Local runner: `scripts/run_full.sh` (v9 pipeline, default since D-105; recipe `BUILDSCAN_RECIPE` v9 / auto), own tag per job, one GPU run at a time, done only on `=== all done`, optional auto-publish to R2 (`BUILDSCAN_AUTOPUBLISH`, #32). `BUILDSCAN_PIPELINE=v3` keeps the old fallback → prepare → COLMAP → splatfacto steps |
| `runpod_client.py` | RunPod API: create pod from `umairishuman/buildscan-gpu:latest`, setup script (skipped if nerfstudio exists), SCP up, run, SCP down, always terminate, watchdog |
| `remote_gpu.py` | Same flow over SSH to an always-on machine (a friend's GPU) |
| `test_upload.py` | Manual test: upload a dataset to a running server and poll |
| `requirements.txt` | Server-only deps (fastapi, uvicorn, ...) |

## 5. `scripts/` (Windows `.bat`, plus the Linux setup)

| File | Does |
|---|---|
| `buildscan` | **Linux: one command for everything**: `status`, `server start/stop/log`, `datasets`, `check`, `run` (calls `run_full.sh` in screen `run-<tag>`), `watch`, `results`, `view` (port 7010; lists only runs with their own `splat.ply`, with date, state, R-number and the note from gitignored `dataset/run_notes.tsv`; replaces an open viewer), `web` (port 3000), `publish` / `unpublish` / `published` (online site, D-076), `attach`, `stop`, `ip`, `gpu`. `latest` = newest recording. The recording menu shows each recording's latest run (R-number, tag, date, "RUNNING now", "(map test)" for map-stage tests without a `gs_` folder) |
| `watch_run.py` | Live view behind `buildscan watch`: stage n of 15 and what it does, time vs R-030, training step, GPU, last message without paths (reads `run_full.log` / `train.log`; standard library only); also a map-stage test folder (`work_<tag>_sfm` with `r061/test.log`: the sfm stage only) |
| `run_full.sh` | **Linux: the whole pipeline in one command**, recording → 3DGS → layout → semantics → mesh → web bundle, each stage in its env; the last stage `webc` writes the web bundle as `.sog` (D-115, skipped without `tools/splat-transform` or with `WEBC=0`); `--from <stage>` restarts; prints GPU use / temperature / training progress every 30 s (`gpu.csv`). Guide: [docs/RUN_PIPELINE.md](docs/RUN_PIPELINE.md) |
| `setup_linux.sh` | **Linux setup** (no sudo): micromamba, envs `bs-colmap` / `bs-ns` / `bs-system`, `semantic-env`, vocabulary tree, web-ui packages, `tools/splat-transform` (step 9, PlayCanvas splat-transform 3.12.0 for the `webc` stage), then checks (GPU, COLMAP, gsplat, Open3D). `--check` = checks only. Same script for the Docker image (D-048) |
| `r061_extra.sh` | **[exp]** R-061 follow-up after `r061_series.sh`: a third CPU and a second GPU map run on scan #3, then `compare_sfm.py` on all five; log `dataset/r061/extra.log` |
| `r061_evals.sh` | **[exp]** R-061 error 11 workaround: `eval_offpath.py` on the three scan #3 downstream runs (`r061c1`, `r061c2`, `r061g`) after `r061_extra.sh` ends; log `dataset/r061/evals.log` |
| `r061_series.sh` | **[exp]** The R-061 test series in one go (run in `screen`): scan #3 map stage CPU ×2 + GPU, scan #6 GPU, scan #3 downstream + `eval_offpath.py` on the three copies, scan #6 CPU repeat, `compare_sfm.py`; log `dataset/r061/series.log` |
| `r072_series.sh` | **[exp]** (file name keeps "r072"; the run is R-102 since D-091) (scan #3 version, never run: stopped 2026-11-23, Umair does not want scan #3; to be rewritten for scan #6 tests T1–T4, COMPLETION_PLAN 3.19) R-102 (CPU / GPU split step A, run in `screen`): waits for running pipeline jobs, scores R-101 vs R-059, then six map-stage configurations of scan #3 via `sfm_map_test.sh` + `compare_sfm.py`; log `dataset/r072/series.log` |
| `r105_series.sh` | **[exp]** Step 3.19 T0 – T4 on scan #6 (run in `screen r105`): waits for running pipeline jobs, scores R-101 vs R-059 (`eval_offpath.py` on training views, `compare_sfm.py`), then four map-stage tests on copies of R-059's database (R-105 – R-108: BA on CPU, no fixed-rotation pass, 2 BA rounds, cuDSS CPU threads) with a free-RAM guard; log `dataset/r105/series.log` |
| `r109_series.sh` | **[exp]** Step 3.19 T5 – T8 (run in `screen r109`, after `r105_series.sh`): scan #7 GPU map (VRAM model), scan #6 GP with ~8 GB VRAM free (torch filler), `keep_max_num_tracks` 400 k / 200 k, all-CPU `GLOG_v=2` report (R-109 – R-113) with a free-RAM guard; log `dataset/r109/series.log` |
| `r116_fallback_test.sh` | **[exp]** R-116 (on `feature/gpu-oom-fallback`, run from its worktree in `screen r116` after the r105 / r109 / r114 series): unit test of the GPU out-of-memory fallback, then R-109's setup (VRAM filled to 8 GB free) with the fixed `sfm_colmap.py`: GP fails on the GPU, reruns on the CPU; `compare_sfm.py`; log `dataset/r116/series.log` |
| `r114_series.sh` | **[exp]** D-092 checks (run in `screen r114`, after `r109_series.sh`): T1 repeat on scan #6 (R-114), downstream `run_full.sh --from export` on R-105's T1 map + `eval_offpath.py` on R-101's 116 training views + `compare_sfm.py` (R-115); log `dataset/r114/series.log` |
| `sfm_map_test.sh` | **[exp]** Reruns only map + undistort + export of a processed scan on a copy of its database with a chosen COLMAP binary (new tag, source folders untouched); times, peak RAM / GPU memory, `model_analyzer`. For the CPU-vs-GPU solver test R-061 |
| `build_colmap_cudss.sh` | **[exp]** Builds COLMAP 4.2.0 against Ceres 2.3.0dev1 (CUDA + cuDSS GPU solver) into env `bs-colmap2` (env from `envs/linux/colmap2.yml`, source + build in gitignored `tools/colmap2-build/`); refuses while a run is going. Not used by the pipeline until Umair decides after R-061 (D-078) |
| `run_arcore3dgs.bat` | [v3] pipeline: fallback → prepare → sfm_colmap → export_nerfstudio → ns-train → ns-export |
| `run_arcore3dgs_legacy.bat` | [legacy] ARCore-pose pipeline: fallback → prepare → ba → relocalize_pnp → ba → mvs → pocket_prior → train.py |
| `view_splat.bat` | Starts `view.py` (http://localhost:7010) |
| `start_server.bat` | Loads `.env`, starts the FastAPI server on port 8000, prints the IP for the phone |
| `start_server.sh` | Linux twin of `start_server.bat`: loads `.env`, mode defaults to `dry_run`, runs uvicorn on port 8000 in the small `bs-server` micromamba env (not the pipeline envs), prints the phone URLs. Detached: `screen -dmS bs-server scripts/start_server.sh` |
| `run_times.py` | **Run times table**: `update` fills `docs/progress/runs.tsv` from each run's `timing.json` / `stages.tsv` / `global_mapper.log`; `check` tests it against the files and TRAINING.md (open runs, totals that do not add up, runs without a row, run folders without a row); `show <text>` prints a comparison; standard library only (D-090) |
| `viewer_loadtime.mjs` | Cold-cache load time of one viewer page, repeated: load (pill gone = all splat meshes decoded), time of the last splat-file byte (also from Spark's download worker), time after it, bytes; screenshot at the default camera (compression test R-155, R-157) |
| `throttle_proxy.mjs` | Rate-limiting reverse proxy (`node scripts/throttle_proxy.mjs <listen> <target> <mbit/s> [rtt ms]`): one shared slow link in front of a local viewer, for `viewer_loadtime.mjs` (Chrome's own throttling does not reach Spark's worker) |
| `viewer_lod_quality.mjs`, `viewer_lod_compare.py`, `viewer_lod_measure.mjs` | Level of detail of the viewer (R-166): same-camera screenshots under several `?lod=` settings, their PSNR / SSIM against LoD off, and the distances the measuring tool reports for fixed point pairs |
| `viewer_shots.mjs` | Same-camera PNG screenshots of viewer bundles (default camera and the "Top" view) to compare an original and its compressed versions by eye (R-155) |
| `viewer_perf.mjs` | Web viewer load time and frame times through the Chrome DevTools protocol (headless Chrome on the GPU): load, idle, drag, hover; frame intervals, long tasks, context losses, a screenshot (viewer lag fix 2026-11-26, R-143) |
| `publish_scan.py` | Puts a run's web bundle + plan.png on the online site: R2 bucket `scans/<owner>/<capture>_<tag>/` + that owner's `index.json`; `unpublish` archives in the bucket, `list`; Python + boto3 (Linux and Windows), keys from `.env`; `--target dir:` for tests (D-076). Linux: `scripts/buildscan publish / unpublish / published` |
| `jobs.bat` / `jobs.py` | Job manager CLI (list, watch, logs, retry, reprocess, mode); sends the upload token from the env or `.env` (D-111) |
| `release.bat` | Bumps the app version and tags a release |
| `run_train.bat`, `run_train_fast.bat`, `run_post.bat`, `run_post_fast.bat`, `run_viewer.bat` | [dead] first splatfacto runs on roomAttemptSadness (Sept/Oct 2026): ns-train / ns-eval / ns-export / ns-viewer with MSVC set up |

## 6. Android capture app: `android/`

Our app, built on Google's `hello_ar_java` sample; moved out of `googleARCore/` on 2026-11-12 with its own Java package
`com.buildscan3d.app` (D-063; `applicationId` unchanged since D-058, so installed apps update in place). Light theme
from the logo with bottom navigation Capture / Scans / Server (D-064). Code in
`app/src/main/java/com/buildscan3d/app/`:

| File | Does |
|---|---|
| `CaptureActivity.java` | Capture tab (was `HelloArActivity`, Google's sample heavily modified): ARCore session, recording, rendering, ⋮ menu |
| `GalleryActivity.java` | Scans tab: recordings, connection bar, upload with checks first (files, then USB / Wi-Fi), progress with MB/s and time left, Stop, automatic restart after a lost link |
| `ServerActivity.java` | Server tab: live connection, USB steps, Wi-Fi address (save and test, network search), app updates |
| `ProcessingActivity.java` | Upload & process screen after a recording: same checks, progress, Stop; then job status polling |
| `ScanDetailActivity.java` | One recording: video preview, trim |
| `ServerLink.java` | Which route reaches the server now: USB cable (`127.0.0.1:8000` via `adb reverse`) first, then saved / recent Wi-Fi servers; plain reason when none answers (D-062) |
| `ServerDiscovery.java` | Server search (USB, UDP broadcast, saved and recent servers, /24 sweep) and the recent-servers list |
| `BottomNav.java` | The bottom navigation bar (`res/layout/view_bottom_nav.xml`) |
| `CaptureLogger.java` | Writes poses, tracking, points, depth, `camera.csv`, `anchors.csv`, lens metadata on a background thread |
| `QualityMonitor.java` | Live IQA: predicted blur, dark / overexposed, low texture, tracking; `quality.csv` |
| `CoverageMap.java`, `CoverageOverlayView.java` | Live coverage map (red / yellow / green dots). Since 2026-11-15 the dots are drawn by the GL renderer every frame (`CaptureActivity.drawCoverage`, shader `assets/shaders/coverage_point.frag`); `CoverageOverlayView` only gets cleared |
| `FeatureMap.java` | Persistent, smoothed map of ARCore feature points for the camera preview (by point id, shown after 3 observations, reset on a > 15 cm jump); replaces drawing ARCore's per-update point set (2026-11-15) |
| `UpdateChecker.java` | Update check against GitHub Releases at start and on return to the app (at most every 6 h, not while recording) and from the Server tab / menu; the dialog shows the release notes ("What's new"), after an update the installed version's notes are shown once; downloads the APK and opens Android's installer (FileProvider `res/xml/update_paths.xml`), continuing by itself after the "install unknown apps" permission |
| `common/` | Google's helpers (rendering, camera permission, display rotation, ...), sample code, only the package renamed |

**App UI files** (`app/src/main/`):

| File | Screen / use |
|---|---|
| `res/values/colors.xml`, `res/values/styles.xml` | Light palette from the logo (`bs_*` colours) and `AppTheme` / `AppTheme.Capture` |
| `res/drawable-nodpi/logo.png` | The logo (cropped from `prototype/web-ui/public/images/logo-new-removebg-preview.png`); launcher icons in `res/mipmap-*` |
| `res/drawable/bg_card.xml`, `bg_button*.xml`, `bg_pill.xml`, `bg_bottom_nav.xml`, `ic_nav_*.xml` | Cards, buttons, badges, bottom bar and its icons |
| `res/layout/activity_main.xml` | Capture tab (`CaptureActivity`): camera view, logo badge, record button, IQA / coverage text, ⋮ menu, bottom bar |
| `res/layout/activity_gallery.xml`, `res/layout/item_scan.xml` | Scans tab (`GalleryActivity`) and one recording card |
| `res/layout/activity_server.xml` | Server tab (`ServerActivity`) |
| `res/layout/view_bottom_nav.xml` | Bottom navigation, included in the three tabs |
| `res/layout/activity_scan_detail.xml` | One recording's details (`ScanDetailActivity`) |
| `res/layout/activity_processing.xml` | Upload & processing status (`ProcessingActivity`) |
| `res/menu/settings_menu.xml` | ⋮ menu on the Capture tab: camera, depth, Server (opens the Server tab), Check for updates |
| `res/xml/update_paths.xml` | Folder shared with the installer for in-app updates |
| `res/xml/network_security_config.xml` | Network rules: plain HTTP only for the PC server, GitHub (updates) HTTPS-only, system CAs only (docs/SECURITY.md A2, 2026-11-28) |
| `assets/models/`, `assets/shaders/` | Google's sample 3D models and shaders for the AR rendering |
| `AndroidManifest.xml` | Screens, permissions, update file provider |

What changed in each release: [android/CHANGELOG.md](android/CHANGELOG.md); every PR that changes the app adds its
lines under "Unreleased" (D-068). Uploads send every recorded file since v0.3.5 (PR #4). Build: Android Studio (open `android/`) or
`./gradlew assembleDebug` in `android/` with JDK 21; CI builds it on every push (docs/CI_CD.md).

A recording (`dataset/<capture>/`): `dataset.mp4` (video + IMU tracks), `poses.csv`, `tracking.csv`, `points.csv`,
`quality.csv`, `camera.csv`, `anchors.csv`, `depth/` (5 Hz), `meta.json`, `lens_metadata.json`, `camera_characteristics.json`.

## 7. Web UI: `prototype/web-ui/`

Own status file: [prototype/web-ui/STATUS.md](prototype/web-ui/STATUS.md) (and its own AGENTS.md / CLAUDE.md).

| Path | What |
|---|---|
| `src/app/` | Routes: `/` login, `/dashboard`, `/projects`, `/projects/new`, `/viewer/[id]`, `/floorplan/[id]`, `/workspace/boiler-room` |
| `src/app/api/scans/route.ts`, `src/app/api/scans/[folder]/plan/route.ts` | Lists every bundle in `public/scans/` as a project (JSON) and serves each run's `layout/plan.png` as its thumbnail (D-074) |
| `src/lib/scanBundles.ts` | Server side: reads the bundles' `scan.json`, `dataset/.scan_numbers.tsv` and the TRAINING.md headings (run ID, date) into project cards |
| `src/lib/useAllProjects.ts`, `src/lib/mergeProjects.ts` | Client hook: `mockData.ts` projects + the listed bundles (no duplicates; a hand-written card opens the published copy when its folder is not on the server, and that copy's id stays an alias of the card); on the deployed site only openable scans, no demo cards (D-103); also returns `demos` (from `/api/local`), which `/dashboard` uses to show its demo panels only on a local PC (D-110); used by `/projects`, `/dashboard` and `/viewer/run-<folder>` |
| `src/app/api/local/route.ts`, `src/lib/siteMode.ts` | `/api/local`: the local splat files (`public/splats/`) and whether demo cards show; `listLocal()` decides local PC vs deployed site (`VERCEL`, `SCANS_LOCAL`) for this route and `/api/scans` (2026-11-30) |
| `src/components/ScanThumbnail.tsx` | Card picture with a plain placeholder when the image is missing (Projects and Dashboard cards, 2026-11-30) |
| `src/lib/remoteBundles.ts` | Server side: scans published to the R2 bucket (`SCANS_BASE_URL`: `owners.json`, `scans/<owner>/index.json`) as project cards, id `run-<owner>-<folder>` (D-076) |
| `src/components/Viewer3D/SplatCanvas.tsx` | **Real scan viewer** (Spark, `.spz` / `.sog`, label groups, mesh mode, measuring; opt-in level of detail `?lod=`, `?stats=1`) |
| `src/components/Viewer3D/lodConfig.ts`, `adaptiveBudget.ts` | Level-of-detail settings read from the page address (off by default) and the adaptive controller behind `?lod=auto`; `tests/adaptiveBudget.test.mjs` (`node --test`, 9 tests) (`feature/viewer-lod`, R-166, OD-22) |
| `src/components/Viewer3D/Canvas3D.tsx`, `SceneBuilder.ts`, `MeasurementTool.ts` | Mock 3D scene (procedural room) and measuring for mock projects |
| `src/components/ProjectDetail/ScanLayersPanel.tsx` | Scan Layers panel for real scans |
| `src/components/ProjectDetail/ViewerChrome.tsx` | Floating controls of the full-window viewer (D10): title chip, icon buttons, toolbar, details card, Controls (keys and gestures) panel |
| `next.config.ts` | Security headers for every page: Content-Security-Policy, no framing, nosniff, referrer and permissions policy (docs/SECURITY.md W1 – W3) |
| `src/components/...` | Dashboard, projects, floor plan, notifications, modals (mostly mock data) |
| `src/lib/mockData.ts` | Mock projects and the hand-written real ones (`newroom-scan`, `scan-008`); other processed scans are listed automatically (`scanBundles.ts`) |
| `public/scans/newroom/` | The real labelled scan bundle (from `export_web.py`) |
| `public/scans/scan_<id>_<tag>/` | Per-run bundles written by every `run_full.sh` run; gitignored (D-061), live only on the machine that ran it; each one appears in the Projects tab by itself (D-074) |
| `scans_archive/` | Older per-run bundles moved out of `public/scans/` (not served, not listed in Projects); gitignored, this PC only (D-075) |
| `public/splats/` | Empty. The old v6 splat (`newroom_v6.spz`, 12.5 MB, unused since the labelled bundle) was taken out of git on 2026-11-06 (D-055); local copy in `saved_models/web/` on the Ubuntu PC |

## 8. `docs/`

| Path | What |
|---|---|
| `progress/STATUS.md`, `DECISIONS.md`, `LOG.md`, `TRAINING.md` | The four live project records (CLAUDE.md §1) |
| `progress/PIPELINE_ANALYZER_PLAN.md` | **current** · Plan (2026-11-22, D-095, not started): analyzer stage that labels a recording and picks the camera route, self-checking correction steps, four-recording test bench, processing-time rules |
| `progress/FEATURELESS_TRACKING_PLAN.md` | **current** · Draft plan (2026-11-18) for placing cameras in featureless stretches: gyro rotation, lines / junctions, the room layout as a map, dense matchers; measurements, steps, options (OD-14) |
| `progress/COMPLETION_PLAN.md` | **current** · Plan to finish by 2026-12-04: every open task by pipeline step, with done-when, dependencies, priority, week; snapshot of the shared doc (link inside) |
| `progress/FINAL_PLAN.md` | **current** · Plan to the final submission (2026-12-06), 2026-11-28: state of each part, work by person and day, branches to merge, choices for Tayyab (follows COMPLETION_PLAN) |
| `progress/FINAL_DEFENSE_FEEDBACK.md` | **current** · Feedback of the FYP-1 final defense (written 2026-12-23): what the evaluators asked for, what is known, what the team has to settle; open items in STATUS §7.12 |
| `progress/archive/NOTICE_TAYYAB_2026-11-23.md` | **archived** 2026-11-23 · Umair's notice for Tayyab's agent (D-091 renumbering, D-090 runs.tsv, merge advice); acted on in the merge of 2026-11-23 (D-096) |
| `progress/runs.tsv` | **current** · One row per run and room with start / end, wall, model and after-model minutes, every stage's minutes and COLMAP map phase seconds; filled from the run's files by `scripts/run_times.py update`, older / other-PC runs by hand from TRAINING.md (`source` column); empty = not measured (D-090) |
| `progress/CHECKS_FOR_UMAIR.md` | **current** · Step 4 checks only Umair can do, on one page (and, from PR #49, section G: the 2026-12-02 end-to-end phone test, exit gate a) (room names #23, fixture sheets #21, newRoom detections #22, tape #20, browser #24, scan #3 platform #17), with the pipeline values to compare; written 2026-11-23 |
| `progress/WEEK_PLAN_2026-11-30.md` | Umair's plan for 2026-11-30 → 2026-12-06 (proposal) |
| `progress/NEXT_SESSION_PROMPT.md` | Prompt for the 2026-12-01 orchestrator session: agents per track, models per task, rules and the work queue (D-107 – D-111) |
| `progress/Problems_and_Solutions.md` | Technical evidence for every problem and fix (P&S §x) |
| `progress/ARCORE_IMU_INVESTIGATION_2026-12-04.md` | Why ARCore drifts on the realme since Play Services for AR 1.57 (its stored calibration changed; the app did not) and why camera_check rejects the Infinix (stored gyro bias not subtracted); options P1 - P3, A1, T1 |
| `progress/OBJECT_SCALE_2026-12-04.md` | object_scale.py: method, priors, per-scan results against scale_check_metric |
| `progress/Research_Notes_2026-10-24.md` | Literature behind v8/v9 |
| `research/LITERATURE_2026-12-04.md` | Literature check for an FYP-2 paper: closest prior work per candidate contribution (self-verification with IMU, scale with a verdict, repetitive structures, datasets), venues; each reference marked how it was checked |
| `progress/archive/` | Retired files (old TODO, Training_Analysis, early notes) |
| `Flow.md` | System flow app → server → GPU → model |
| `COMMANDS.md` | **Cheat sheet**: every `scripts/buildscan` command, what to type for each argument, examples |
| `RUN_PIPELINE.md` | **How to run the full pipeline on Linux** (`scripts/run_full.sh`): setup, upload, check, run, watch, restart, results, known problems |
| `PROCESSING_GUIDE.md` | Using the phone-upload server and job manager |
| `CI_CD.md` | What CI/CD checks and how to run it locally |
| `SECURITY.md` | **current** · Information security framework (2026-11-28, D-100): assets, principles, data flow and trust boundaries, STRIDE threats, every control with its status (web W, app A, server S findings for Umair, pipeline P, privacy PR, CI C), PR checklist, findings log |
| `HCI.md` | **current** · Usability principles (Nielsen heuristics, WCAG 2.2 AA, Material) and the 2026-11-28 review of the web viewer and the app: what was found, what changed, what is open |
| `proposal/` | Proposal v1–v4 (+ unversioned copy), defence slides, guidelines, POC plans, workflow docs |
| `Research Papers/` | 3DGS, PGSR, PocketGS, VIGS-SLAM papers and notes |

## 9. Data and outputs on disk (gitignored)

| Path | What |
|---|---|
| `dataset/<capture>/` | A recording (section 6). Captures: `roomAttemptSadness`, `roomAttemptSadness2`, `newRoomAttemptSadness` |
| `dataset/<c>/work/` | [legacy] work dir |
| `dataset/<c>/work_sfm/gs_sfm*` | [v3] SfM work dir and models |
| `dataset/<c>/work_sharp_sfm/` | v6 work dir; v8 / v9 experiments under it (`v8/`, `v9/`, `eval_v9/`, `layout_*`) |
| `dataset/<c>/work_<tag>/`, `work_<tag>_sfm/gs_<tag>/` | `run_v8.py --tag <tag>` output (e.g. `work_v9e2e_sfm/gs_v9e2e/`, `gs_v9final/`) |
| `outputs/v8/splatfacto/<name>/` | nerfstudio run folder (`config.yml`, checkpoints deleted after export) |
| `saved_models/YYYY-MM-DD_<tag>/` | Kept models with a `README.txt` (best: `2026-10-27_v9_semantic_pgsr/`) |
| `tools/colmap_dl/`, `tools/cudnn9/` | COLMAP 4.2 CUDA for Windows + vocabulary trees; cuDNN 9 DLLs |
| `nerfstudio-env/`, `semantic-env/` | Python venvs (Windows) |

## 10a. Tests, CI and other folders

| Path | What |
|---|---|
| `tests/conftest.py` | Shared fixtures (synthetic captures) |
| `tests/test_common_*.py`, `test_imu.py`, `test_fallback.py`, `test_relocalize_and_sfm.py` | Pipeline maths: capture loading, poses, IMU, fallback, SfM helpers |
| `tests/test_process_dataset.py` | First-prototype script |
| `tests/test_run_times.py` | `scripts/run_times.py`: times from the files, map log only for its own tag, hand values kept, every check (D-090) |
| `tests/test_server_api.py`, `test_server_security.py`, `test_server_pipeline.py`, `test_runpod_client.py`, `test_scan_numbers.py` | Upload server, its security checks (token, `/config` from the PC only, dataset names, size limit; D-111), local runner, RunPod client, scan numbers |
| `tests/test_apk_checks.py` | APK / manifest checker and signing keys |
| `tests/test_openings.py`, `tests/test_plan_export.py` | Wall-gap openings and the floor-plan export on synthetic rooms (#9, #12) |
| `tests/test_capture_gate.py`, `tests/test_robust_run.py`, `tests/test_relight.py`, `tests/test_camera_check.py`, `tests/test_scale_check_metric.py`, `tests/test_object_scale.py` | Damaged recordings; stages that fail on purpose in `run_full.sh`, `run_v8.py --auto` and the COLMAP matcher (real scripts, fake stages); scale verdict; scale from known-size objects (synthetic doors, brick walls); simulated light |
| `tests/test_publish_scan.py` | `publish_scan.py` against a folder bucket: index, owners, republish, unpublish to archive, refusals (D-076) |
| `tests/test_splat_compress_v3.py` | `src/splat_compress/v3_gpu` on CPU torch with synthetic splats (skipped where torch / plyfile are missing, so CI without torch skips it) |
| `tests/test_changelog.py` | App changelog tool (`.github/android/changelog.py`) and that `android/CHANGELOG.md` has the current version |
| `tests/test_sources_compile.py` | Every Python file compiles |
| `tests/test_stream_images.py` | `--stream_images`: lazy prior frames equal `np.load`; stream datamanager gives the cached path's batches on a synthetic dataset (nerfstudio tests skipped where nerfstudio is missing, i.e. in CI); `build_prior(low_ram=True)` writes the same arrays |
| `tests/test_sfm_gpu_fallback.py` | `sfm_colmap.py --stage map` with a fake COLMAP: GPU out of memory → rerun on the CPU (options replaced, not doubled), other errors and `--gpu_fallback 0` still fail (D-093) |
| `tests/requirements.txt` | Light test dependencies (no GPU) |
| `.github/workflows/ci.yml` | CI: lint, tests (Python 3.10–3.12), web build, Android debug + release build, repo hygiene |
| `.github/workflows/cd.yml` | CD on `master`: version bump + changelog entry (D-068), release APK signed with the private key (D-059), GitHub Release with the changelog as its notes |
| `.github/workflows/docker-gpu.yml` | Builds / pushes the RunPod GPU image |
| `.github/android/` | `check_apk.py` + `apk_expectations.json` (what a correct APK looks like), `debug.keystore` (CI builds only), `changelog.py` (CD: "Unreleased" in `android/CHANGELOG.md` → the new version's entry and the release notes) |
| `envs/linux/` | Linux env files (section 1) |
| `docker/` | `Dockerfile.gpu` (out of date, STATUS §6) |
| `docs/report/mid-eval/` | FYP-1 mid evaluation: LaTeX report, fix notes (frozen) |
| `docs/report/final-eval/BuildScan3D_Final_Report/chapters/chapter_implementation.tex`, `chapter_usermanual.tex`, `appendix_form10.tex`, `appendix_form13.tex`, `appendix_ai_log.tex`, `appendix_problems.tex`, `appendix_evolution.tex`; generated `appendix_runs.tex`, `appendix_decisions.tex` (by `docs/report/final-eval/tools/gen_appendices.py`); charts in `ThesisFigs/charts/` (`tools/make_charts.py`) | New in the final report, 2026-12-04 (D-131) |
| `docs/report/final-eval/tools/pageshot.mjs` | headless-Chrome screenshot script for the report (`node pageshot.mjs out.png url w h waitMs [js]`); screenshots in `BuildScan3D_Final_Report/ThesisFigs/screens/` (dated names) | New 2026-12-04 |
| `docs/report/final-eval/` | FYP-1 final evaluation: LaTeX report draft (`BuildScan3D_Final_Report/`), not frozen until submitted |
| `UI designs/`, `.vscode/`, `scratch/` | Design images, editor settings, old one-off scripts (section 1) |

## 10. Reorganisation plan (agreed 2026-11-06, DECISIONS D-049)

The flat `src/arcore3dgs/` mixes the current pipeline with legacy, experiments and backups, which is why it is hard to
tell what is current. **Nothing is ever deleted: retired files are archived** (`git mv` into an `archive/` or
`legacy/` folder, with a note of why). Two steps:

1. **Now, low risk:** this map plus the status markers. Archive the `[dead]` files (`train_*_backup.py`, the five old
   `run_*.bat`, `scratch/`) once their owners agree.
2. **After the pipeline runs on Linux** (STATUS §7.1 step 1, so every move can be checked with a real run): group the
   code by stage and move the legacy pipeline out of the way, e.g.

   ```
   src/arcore3dgs/
     capture/    common.py imu.py check_capture.py select_sharp.py
     poses/      sfm_colmap.py fallback.py relocalize_pnp.py
     priors/     mono_prior.py plane_seg.py blur_motion.py fast_mvs.py mono_init.py mvs_init.py
     train/      run_v8.py geo_splatfacto.py stream_datamanager.py lazy_prior.py gauss_budget.py export_nerfstudio.py
     scene/      layout.py semantic2d.py semantic3d.py verify_fixtures.py mesh.py mesh_labels.py
     export/     export_web.py to_spz.mjs
     eval/       eval_offpath.py eval_align.py prune_near_path.py make_split.py sfm_scale_check.py tape_check.py spz_quality.py fair_compare.py compare_models.py fit_diag.py diagnose.py view.py ...
     legacy/     ba.py mvs.py align_fuse.py pocket_prior.py make_init.py colmap_mvs.py train.py prepare.py ...
   ```

   This touches `run_v8.py` (script paths), the 7 `from common import` lines, `server/pipeline.py`, the `.bat`
   launchers, `tests/` and every command in STATUS / README, so it should be one dedicated branch and PR.
   Moving the capture app out of the vendored `googleARCore/` was done on 2026-11-12: it is in `android/` (D-063).
