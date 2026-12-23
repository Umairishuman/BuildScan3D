# BuildScan3D: Decision Log

Every decision that shaped the project: what was decided, why, the evidence, what was rejected, and who decided.
Newest decisions are added at the end with the next free number. A decision is never deleted: when it is replaced,
its status becomes **Superseded by D-xxx** and the new entry says what changed. Rules: [CLAUDE.md](../../CLAUDE.md).

- **Status:** Active · Superseded by D-xxx · Rejected (an option that was tried and dropped) · Parked.
- **By:** the person who decided, when recorded. Entries D-001 to D-043 were backfilled on 2026-11-06 from
  `Problems_and_Solutions.md` (P&S), the old `TODO.md` ([archive/TODO.md](archive/TODO.md)), the mid-evaluation
  summary, proposal v4 and the report fix brief. Where the source does not name a person, "By" gives the
  commit author of that work; "the user" means the person running that session, as the source says.
- **Open decisions** that still need the team are at the end (OD-x). Agents must not settle them on their own.

| # | Date | Decision (short) | Status |
|---|---|---|---|
| D-001 | 2026-08-22 | Original plan from proposal v4 | Partly superseded |
| D-002 | 2026-10-07 | Pose per video frame by timestamp interpolation | Active |
| D-003 | 2026-10-07 | All geometry on the raw landscape image | Active |
| D-004 | 2026-10-07 | Metric3D only with the official preprocessing, and anchored to metric data | Active |
| D-005 | 2026-10-07 | Own GPU bundle adjustment with ARCore priors | Superseded by D-014 |
| D-006 | 2026-10-07 | Own plane-sweep MVS with Metric3D fill | Superseded by D-018 / D-023 |
| D-007 | 2026-10-07 | Two-pass depth fusion | Superseded by D-014 |
| D-008 | 2026-10-09 | Skip frames after tracking loss; no motion prior across gaps | Active in the legacy pipeline |
| D-009 | 2026-10-09 | Supervise depth with each frame's own MVS depth | Superseded by D-010 |
| D-010 | 2026-10-10 | Splatfacto trains; our code does the phone-specific preprocessing | Active |
| D-011 | 2026-10-10 | Every extra loss term must be ablated against the plain recipe | Active (rule) |
| D-012 | 2026-10-10 | Viewer defaults: 45° FOV, 15 cm near clip | Active |
| D-013 | 2026-10-10 | PocketGS-style dense prior + short training as default | Superseded by D-014 |
| D-014 | 2026-10-11 | Poses from COLMAP SfM; ARCore only for scale, gravity, guidance, fallback | Active |
| D-015 | 2026-10-11 | Bilateral grid + scale regularisation, no camera optimiser | Active |
| D-016 | 2026-10-10 | IMU featureless-tracking fallback as a project novelty | Active (not in v9) |
| D-017 | 2026-10-12 | Post-hoc wall / floor flattening rejected; structural layer for measurement | Active |
| D-018 | 2026-10-12 | v6: gyro-aware frames + dense MVS init + grad 0.0006 | Superseded by D-023 |
| D-019 | 2026-10-12 | Evaluation rules: trimmed Sim3, pose refinement, off-path split, visual check | Active |
| D-020 | 2026-10-21 | v7 fast pipeline rejected; ARCore-guided matching kept | Active |
| D-021 | 2026-10-24 | v8: DashGaussian + SfM-anchored priors 0.05 / 0.05, 15k iterations | Active (part of v9) |
| D-022 | 2026-10-26 | SfM with vocabulary-tree retrieval; ALIKED + LightGlue rejected | Active |
| D-023 | 2026-10-26 | v9 recipe: fast MVS init, planar 0.2, motion blur 1/45 s | Active |
| D-024 | 2026-10-26 | Room layout from planar regions (`layout.py`) | Active |
| D-025 | 2026-10-27 | PGSR-lite kept for the final model although the gain is marginal | Active |
| D-026 | 2026-10-27 | Semantics = 2D proposals + 3D verification, decoy classes, own env | Active |
| D-027 | 2026-11-03 | Semantics v10 changes | Active |
| D-028 | 2026-10-27 | Priors matched by frame name; don't use the v8_geofast15 model | Active |
| D-029 | 2026-10-27 | Checkpoint every 2500 steps, `--resume` | Active |
| D-030 | 2026-10-24 | Web viewer renders splats in the browser (Spark) from `.spz` | Active (Spark); bundle format `.sog` v2 since D-115 |
| D-031 | 2026-10-12 | App logs exposure, rolling shutter, anchors and lens calibration | Active |
| D-032 | 2026-10-23 | App: predicted-blur IQA, lighter recording; overlay features reverted | Active |
| D-033 | 2026-10-22 | Scope and claims fixed for the mid report | Active |
| D-034 | 2026-10-12 | Processing server: FastAPI + subprocesses, four modes, RunPod safety | Active |
| D-035 | 2026-10-19 | Prebuilt GPU Docker image for RunPod | Active (image outdated) |
| D-036 | 2026-10-10 | CI/CD on GitHub Actions, branch-and-PR workflow | Active |
| D-037 | 2026-11-06 | Three Python environments with their own requirements files | Active |
| D-038 | 2026-10 | Environment fixes on the RTX 3070 PC | Active |
| D-039 | 2026-10-11 | Median filtering only on depth, never on images | Active |
| D-040 | 2026-10-11 | No floater pruning by default | Active |
| D-041 | 2026-10-09 | MCMC densification off | Active |
| D-042 | 2026-10-12 | Exposure lock not pursued | Parked |
| D-043 | 2026-10-12 | Folder clean-up | Superseded by D-044 |
| D-044 | 2026-11-06 | Project records: STATUS / DECISIONS / LOG / TRAINING; mid-eval to `report/`; archive | Active |
| D-045 | 2026-11-06 | Pipeline must run on this PC, a friend's PC and RunPod; Docker not installed here yet | Active |
| D-046 | 2026-11-06 | Umair's next focus: semantic labelling, after the organisation work | Active |
| D-047 | 2026-11-06 | Set up this PC first, same versions as the 3070 PC, in conda envs; Docker after | Active |
| D-048 | 2026-11-06 | One setup script for this PC, the friend's PC and the Docker image | Active |
| D-049 | 2026-11-06 | Reorganise in two steps; never delete files, archive them | Active |
| D-050 | 2026-11-06 | `MAP.md` is the first file every session reads | Active |
| D-051 | 2026-11-06 | Merge `feature/semantics-mesh` + organisation + Linux port into `master` by PR | Active |
| D-052 | 2026-11-06 | Delete only fully merged branches, never unmerged ones | Active |
| D-053 | 2026-11-06 | This PC: no auto-suspend; remote access by Tailscale (plan) | Active |
| D-054 | 2026-11-06 | CI coverage gate lowered 40% → 35% until the tests are written | Active (temporary) |
| D-055 | 2026-11-06 | Unused 12.5 MB `newroom_v6.spz` out of git, kept locally | Active |
| D-056 | 2026-11-06 | The GitHub repository stays public | Active |
| D-057 | 2026-11-06 | Linux upload server: own env `bs-server` + `scripts/start_server.sh`, `dry_run` by default | Active |
| D-058 | 2026-11-06 | App package name `com.buildscan3d.app` instead of Google's sample name | Active |
| D-059 | 2026-11-06 | Release APKs signed with a private key kept in GitHub Secrets | Active |
| D-060 | 2026-11-06 | App fixes ship by PR → merge → CD release | Active |
| D-080 | 2026-11-18 | Featureless tracking: option 1 first (test set, gyro rotation check, app prompt), then continue with plan steps 2–5 if time allows (OD-14 closed) | Active |
| D-081 | 2026-11-21 | Run the downloaded VGGT code and weights for FEATURELESS_TRACKING_PLAN §11.a (research licence, outside the repo) | Active |

---

## D-001 · 2026-08-22 · Original plan (proposal v4)
- **Decision:** Android ARCore capture with live IQA → upload to object storage → Redis-queued, Dockerised cloud GPU
  workers (RunPod) that fuse ARCore with COLMAP, train 3DGS, run 2D CNN material segmentation (drywall, wiring) and
  project it to 3D, prune and compress to `.ksplat` → Next.js dashboard with a Three.js viewer, adaptive splat budget,
  measurement and an "X-ray / rough-in" overlay. Ownership: Umair mobile capture, Tayyab cloud orchestration + 3DGS,
  Zaid semantics + compression + web.
- **Why:** ARCore gives metric scale and gravity directly; VIGS-SLAM motivates visual-inertial tracking on plain
  surfaces; GSemSplat motivates decoupling semantics from training; 3DGS output is too large for browsers uncompressed.
- **Status:** partly superseded: poses (D-014), semantics scope (D-033), compression format (D-030, OD-1), queue (D-034, OD-2).
- **Source:** `docs/proposal/BuildScan3D_FYP_Proposal_v4.docx`. **By:** team (proposal).

## D-002 · 2026-10-07 · Pose per video frame by timestamp interpolation
- **Decision:** read every frame's PTS (ffprobe), sort and de-duplicate poses, interpolate the pose at each frame time
  (linear position, slerp rotation), skip frames inside tracking gaps > 0.12 s.
- **Why:** `fusion_pipeline.py` paired frame *k* with pose row *k*; poses are only logged while tracking, so the index
  error grew to +2 s. A constant `POSE_OFFSET` (the earlier "MediaRecorder lag" theory in
  [archive/FYP Problems Faced.docx](archive/)) cannot fix growing error.
- **Evidence:** pose-to-image-motion correlation 0.17–0.23 → 0.76–0.79; sync offset 0.00 ± 0.05 s. **Rejected:** POSE_OFFSET.
- **Source:** P&S §1.1–1.2. **By:** committed by Tayyab (BlazingBeam).

## D-003 · 2026-10-07 · All geometry on the raw landscape image
- **Decision:** the video is stored sideways in sensor orientation and `camera.getPose()` refers to that frame (OpenGL
  axes), so geometry uses the raw landscape image; rotate only for display (and for detectors, `semantic2d.py`).
- **Evidence:** motion correlation signs and near-zero cross terms. **Source:** P&S §1.3.

## D-004 · 2026-10-07 · Metric3D only with official preprocessing, anchored to metric data
- **Decision:** resize/pad to 616×1064 and rescale by `fx × scale / 1000`; never use Metric3D depth raw: align it to metric
  points (ARCore points then, SfM points per frame since v8: 19.5% → 2.7% median error).
- **Why:** torch-hub Metric3D ignores the intrinsics; per-frame scale varied 0.85–1.50×. Lesson: "monocular depth is a prior, not a measurement".
- **Source:** P&S §2.1–2.3, §4.15.

## D-005 · 2026-10-07 · Own GPU bundle adjustment with ARCore priors — Superseded by D-014
- **Decision:** custom Schur-complement Levenberg–Marquardt on the GPU; tight ARCore relative-motion priors (keep
  scale), weak absolute priors.
- **Evidence:** reprojection 2.32 → 0.61 px, trajectory 0.998× ARCore. **Why superseded:** it starts from and keeps
  ARCore's poses, so it kept the 1 m / 28° re-anchor error (D-014). **Rejected along the way:** scipy `least_squares` (too slow). **Source:** P&S §3.

## D-006 · 2026-10-07 · Own plane-sweep MVS + Metric3D fill — Superseded
- **Decision:** 5-source NCC plane sweep around Metric3D depth with strict consistency; fill unmeasured pixels with
  Metric3D corrected by a smooth log-depth field. **Limit:** only ~11% of pixels measured on plain walls.
- **Superseded by:** COLMAP PatchMatch dense init (D-018), then `fast_mvs.py` (D-023). **Source:** P&S §4.1.

## D-007 · 2026-10-07 · Two-pass depth fusion — Superseded by D-014
- **Decision:** fuse only frames with ≥ 3% MVS-measured depth, fit the rest to that surface, drop frames > 5% off.
- **Evidence:** fused room height 5.5 → 3.9 m; curtain/cupboard ghosts gone. **Source:** P&S §4.2.

## D-008 · 2026-10-09 · Skip frames after tracking loss; no motion prior across gaps
- **Decision:** `prepare.py --settle` / `filter_frames.py` drop frames within 3 s after a tracking loss; no BA
  relative-motion prior across a gap; ARCore depth anchoring on by default; training steps scale with frame count;
  new "too plain / low texture" IQA warning; capture advice: keep an edge or object in view in plain rooms.
- **Why:** roomAttemptSadness2: 91% of keyframes within 2 s after a loss were inconsistent; inconsistency followed viewing
  direction (ceiling 94%), not blur or IQA level. **Source:** P&S §4.3. Applies to the legacy pipeline; v9 relies on SfM.

## D-009 · 2026-10-09 · Depth supervised by each frame's own MVS depth — Superseded by D-010
- **Decision:** replace the fused-TSDF depth target by per-frame `depth_mvs` weighted by `mvs_mask`; fused mesh only for
  init; weaker depth loss; full-res last phase; outlier-frame rejection; pinned RAM + splat cap.
- **Why:** the fused target was wrong on ~30% of measured pixels and lay behind real surfaces (cotton texture).
- **Evidence:** train-view PSNR 21.36 → 23.60 dB. On ARKitScenes (Zaid, Kaggle) the depth target alone made no measurable
  difference (`origin/exp/trainer-arkitscenes`). **Source:** P&S §4.4.

## D-010 · 2026-10-10 · Splatfacto trains; our code does the phone-specific preprocessing
- **Decision:** our pipeline does sync, tracking-loss filtering, poses, MVS, measured initialisation; Nerfstudio
  splatfacto does the training (now via `geo_splatfacto.py`, a splatfacto subclass). Own `train.py` stays for experiments.
  Init from triangulated + MVS-measured points only, PocketGS discs, opacity 0.1; no flattening / needle terms, depth
  loss off, classic rasterisation, BA poses fixed.
- **Why:** six root causes of degenerate, half-transparent splats in our trainer (flattening × Adam, anti-aliasing ×
  zero-thickness splats, init from single-image depth, mono depth loss, pose drift, opacity 0.5).
- **Evidence (roomAttemptSadness2):** held-out 21.48 → 24.70 dB (own trainer, new recipe) vs **27.81 dB** (splatfacto, same inputs).
- **Source:** P&S §4.5, [archive/Training_Analysis.md](archive/Training_Analysis.md).

## D-011 · 2026-10-10 · Ablate every extra term against the plain recipe (rule)
- **Decision:** a "physically motivated" extra (flatness, depth, pose refinement, priors) is only kept if it beats the
  plain recipe in a controlled comparison. **Why:** all of them together made results worse than none. **Source:** P&S §4.5 lesson.

## D-012 · 2026-10-10 · Viewer defaults: 45° FOV, 15 cm near clip
- **Why:** a 75° vertical FOV showed directions never filmed (smears); at 45° the same model is clean. Lesson: judge
  a model at capture-like camera settings. **Source:** P&S §4.6.

## D-013 · 2026-10-10 · PocketGS-style dense prior + short training — Superseded by D-014
- **Decision:** 8 cm / 6° keyframe gate, multi-view-consistent dense prior (70% of pixels), discs, 8k steps (12.7 min).
- **Why:** photometric-only training left walls free for floaters; a correct dense prior keeps off-path views coherent.
- **Rejected:** a literal PocketGS copy (500 iterations): its own quality is 22–23.5 dB, below ours. **Source:** P&S §4.7–4.8.

## D-014 · 2026-10-11 · Poses from COLMAP SfM; ARCore for scale, gravity, guidance and fallback
- **Decision:** COLMAP 4.2 (SIFT, global mapper, one OPENCV camera with self-calibrated distortion, undistortion); a
  RANSAC Sim3 to ARCore camera centres gives metric scale and up; mis-registrations (> 30 cm jumps) dropped; training at full resolution.
- **Why:** a silent ARCore re-anchor at ~60 s put every earlier pose ~1.0 m / 28° off (part of the room existed twice);
  ARCore intrinsics have no distortion (k1 = 0.093, k2 = −0.22); 8% of frames never registered; half-res training.
  Invisible to the earlier geometry check because its reference points used the same wrong poses.
- **Evidence (newRoom):** training views 21.9 → 28.2 dB, held-out 22.7 → 27.2 dB, SSIM 0.782 → 0.864, misalignment
  12–30 → 2–3 px; tape mean error 4.8 mm. **Thesis finding:** ARCore is a good live tracker but not an offline scanning system.
- **Source:** P&S §4.11–4.12, mid-evaluation summary §5–6. **By:** committed by Tayyab (BlazingBeam).

## D-015 · 2026-10-11 · Bilateral grid + scale regularisation, no camera optimiser
- **Decision:** `--pipeline.model.use-bilateral-grid True` (absorbs auto-exposure / white balance), scale regularisation
  (no needles), **no SO3xR3** camera optimiser, default densify thresholds.
- **Rejected:** SO3xR3 (shifts the scene 3–16 px); `splatfacto-big` thresholds (OOM on 8 GB at full res).
- **Evidence:** v3 25.57 dB / 0.857, geometry median 0.59%, "clean and aligned" (v1 had cloudy walls). **Source:** P&S §4.11.

## D-016 · 2026-10-10 · IMU featureless-tracking fallback as a novelty
- **Decision:** IMU from the ARCore MP4 (201 Hz), self-calibrated IMU→camera rotation, gap bridging (gyro rotation,
  accelerometer position with cubic correction), heading-jump detection, PnP re-alignment of post-gap segments;
  unverified segments are excluded.
- **Evidence:** simulated 9 s gap 3.8 cm vs 30.6 cm interpolation; post-gap epipolar error 49.7 → 8.2 px.
- **Status:** in `run_arcore3dgs.bat` and the server pipeline, **not in `run_v8.py`** (see OD-6). **Source:** P&S §4.10.

## D-017 · 2026-10-12 · Post-hoc flattening rejected; structural layer for measurement
- **Decision:** don't snap splats onto planes after training (`planarize.py`); use the structural layer
  (`structure.py`, later `layout.py`) for measurements, openings and floor plans; get visual flatness from training priors.
- **Why:** flattening killed the glossy floor's reflections and crushed door frames. **By:** rejected by the user after a visual check.
- **Source:** archive/TODO.md "Parked", mid-evaluation summary §9.

## D-018 · 2026-10-12 · v6: gyro-aware frames + dense MVS init + grad 0.0006 — Superseded by D-023
- **Decision:** least-blurred frame per 0.2 s from the gyro (`select_sharp.py`, 1166 frames registered into v3's model),
  COLMAP PatchMatch dense init (~460k points), densify grad 0.0006.
- **Why:** gyro shows 6–12 px median blur; Laplacian sharpness hardly tracks it (r = 0.20).
- **Evidence:** v3 26.04 → v6 26.52 dB / 0.8886 (mid-report headline). Cost: ~4 h end to end. **Source:** P&S §4.13.

## D-019 · 2026-10-12 → 10-24 · Evaluation rules
- **Decision:** compare on frames no model trained on; map test poses with a **trimmed** Sim3 (untrimmed cost 3 dB);
  refine test-camera poses photometrically for models from different SfM runs (`fair_compare.py`); judge off-path
  quality on the 79-frame off-path split (`eval_offpath.py`) plus off-path flatness; the visual check decides.
- **Why:** held-out frames on the walked path hide off-path failures; unaligned SfM runs made v7 look 5 dB worse.
- **Source:** P&S §4.13–4.16.

## D-020 · 2026-10-21 · v7 fast pipeline rejected; ARCore-guided matching kept
- **Decision:** reject the 25-min v7 recipe (24.83 dB vs 26.45, fine detail lost, off-path views worse); keep
  `sfm_colmap.py --pairs arcore` (matching 54 s instead of 23 min). **By:** rejected by the user. **Source:** P&S §4.14.

## D-021 · 2026-10-24 · v8: DashGaussian + SfM-anchored priors, 15k iterations
- **Decision:** DashGaussian resolution schedule, Metric3D depth/normal priors 0.05 / 0.05 aligned to SfM points,
  15k iterations, `--no_eval`; Metric3D fp16 by default.
- **Rejected:** stronger priors 0.1 / 0.2 (over-smooth); mono-depth dense init alone (loses few-view detail).
- **Evidence:** 30.2 vs 64.3 min training, SSIM 0.8281 vs 0.8241, only model keeping the hardest frame's painting. **Source:** P&S §4.15.

## D-022 · 2026-10-26 · SfM with vocabulary-tree retrieval; ALIKED + LightGlue rejected
- **Decision:** `sfm_colmap.py --retrieval 20` (+ `--bridge 1`). **Evidence:** one component, 1164/1166 frames, 5.8 cm /
  0.52° from v6. **Rejected:** ALIKED + LightGlue (slower, folded reconstruction, 74 cm off). Lesson: compare whole
  trajectories, not only Sim3 inliers. **Source:** P&S §4.16.

## D-023 · 2026-10-26 · v9 recipe
- **Decision:** `run_v8.py --sfm_args "--retrieval 20" --init fmvs --planar 0.2 --blur 0.0222` (fast PatchMatch on every
  7th frame, planar-region prior, motion-blur model at 1/45 s).
- **Evidence:** 96 min end to end; 25.16 dB / 0.8247, sharpness 0.80, flatness 0.77 cm, hardest frame complete for the
  first time. **Open:** scale 1.9% smaller than v6 (7.4 in STATUS). **Source:** P&S §4.16.

## D-024 · 2026-10-26 · Room layout from planar regions
- **Decision:** `layout.py`: planar regions lifted with rendered depth → floor / ceiling / wall lines (any number, any
  angle), furniture fronts and see-through surfaces dropped, corners from wall intersections. **Evidence:** 6.675 × 4.406 m
  on v9planar (tape 6.70). **Source:** P&S §4.16.

## D-025 · 2026-10-27 · PGSR-lite kept in the final model
- **Decision:** `geo_splatfacto.py --pgsr` (flat discs, unbiased depth, single-view consistency) for the final model and
  `mesh.py --depth unbiased`. **Why:** sharper splats (0.88 vs 0.80), slightly flatter on 4 of 6 surfaces; the verdict
  was "marginal". Multi-view terms not implemented. **Source:** P&S §4.17.

## D-026 · 2026-10-27 · Semantics: 2D proposals + 3D verification
- **Decision:** Grounding DINO tiny + SAM on gravity-upright frames with decoy classes; Gaussians vote with the 2D
  labels; structure from the layout; fixtures must be seen in ≥ 6 frames and pass class geometry rules; separate
  `semantic-env`. Follows the proposal's decoupled-semantics decision (GSemSplat). **Source:** P&S §4.17.

## D-027 · 2026-11-03 · Semantics v10
- **Decision:** wardrobe / cabinet decoys stop competing with "door"; door fragments merge; tube-light class; a tiled
  second detector pass; fallback to the next most voted class; CLIP crop check of switches / sockets (threshold 0.5);
  > 25% switch votes → switchboard. **Evidence:** 15/15 correct, 15/17 found, but tuned on the same 17 fixtures.
  Cost: 2D stage 8 → 38 min. **By:** fixes against the user's room check (2026-11-02). **Source:** P&S §4.18.

## D-028 · 2026-10-27 · Priors matched by frame name; don't use v8_geofast15
- **Decision:** the dataparser uses `eval_mode="all"`; packed priors store frame names and are checked against the
  trainer's image order. `saved_models/2026-10-24_v8_geofast15` was trained with misaligned priors: don't use it.
- **Why:** without a split, nerfstudio held out 10% itself, so 1039 of 1049 cameras got another frame's priors. **Source:** P&S §4.17.

## D-029 · 2026-10-27 · Checkpoint every 2500 steps, `--resume`
- **Why:** a power cut at 83% of the final run lost it. Resumed runs get only the remaining steps (nerfstudio adds
  `max_num_iterations`). Earlier rule: checkpoint every 1000 steps in `train.py`, stages cache outputs. **Source:** P&S §4.17, §6.

## D-030 · 2026-10-24 · Browser-side splat rendering with Spark and `.spz`
- **Decision:** replace the server-rendered viser viewer by Spark (World Labs, Three.js) in `prototype/web-ui`, deliver
  compressed `.spz` (148 → 12.5 MB), labelled groups via `export_web.py`.
- **Why:** viser rendered on the server and streamed JPEGs (lag). **Note:** the proposal named `.ksplat`; Zaid's branch
  evaluates `.ksplat` — see OD-1. **Source:** Research_Notes §5, P&S §4.15, prototype/web-ui/STATUS.md.

## D-031 · 2026-10-12 · App logging for blur, re-anchors and lens
- **Decision:** `camera.csv` (exposure, rolling-shutter skew, ISO, focus), `anchors.csv` (re-anchor detection),
  `lens_metadata.json` / `camera_characteristics.json`, raw depth saved only when new; `select_sharp.py` uses real exposure.
- **Why:** inputs for blur / rolling-shutter modelling and for detecting silent re-anchors. **Source:** archive/TODO.md 2026-10-12.

## D-032 · 2026-10-23 · App capture-quality audit; overlay features reverted
- **Decision:** predicted-blur IQA ((angular + linear/2.5 m speed) × exposure × focal; warn > 5 px, bad > 10 px) replaces
  the 30 / 60 °/s limits; environmental-HDR light estimation off; IQA reads every 8th pixel; demo pawn and its rendering removed.
- **Also:** surface map, room-layout overlay, autofocus toggle, feature-starvation warning and vertical plane finding were
  built the same day and **reverted at the user's request** (the layout overlay was messy). Notes kept in archive/TODO.md (OD-5).
- **Source:** archive/TODO.md 2026-10-23.

## D-033 · 2026-10-22 · Scope and claims fixed for the mid report
- **Decision (team, "final"):** processing time reported as measured (~75 min, RTX 3070); FYP-2 target < 35 min on an
  RTX 4090, labelled a projection; accuracy target 5%; v6 (26.52 / 0.8886) is the headline; 27.81 dB only as the
  splatfacto-vs-own-trainer result; second room SSIM 0.91 / 1%; **MEP / material semantic segmentation removed, replaced by
  the structural layer**; **X-ray dropped**; 3D mesh creation in scope; Iteration 1 = "core pipeline complete, refinement
  ongoing"; exactly two supervisor meetings, no claimed approvals; tests reported only as executed; commit counts reflect
  commit granularity, not effort; never invent a number.
- **Source:** [report/mid-eval/report-fix-notes/REPORT_FIX_BRIEF.md](../report/mid-eval/report-fix-notes/REPORT_FIX_BRIEF.md). **By:** team.

## D-034 · 2026-10-12 → 10-18 · Processing server design
- **Decision:** FastAPI server (`server/main.py`) runs pipeline steps as subprocesses with per-step timeouts; modes
  `local`, `runpod`, `remote` (SSH to a friend's GPU), `dry_run` (default); RunPod pods are always terminated in a
  `finally`, plus a lifetime watchdog; the API never returns the RunPod key; `.env` is untracked (`.env.example` template, 2026-10-22).
- **Differs from the proposal:** no Redis / Node queue (OD-2). **By:** Umair (commits). **Source:** docs/PROCESSING_GUIDE.md, archive/TODO.md.

## D-035 · 2026-10-19 · Prebuilt GPU Docker image for RunPod
- **Decision:** `docker/Dockerfile.gpu`, built and pushed by `.github/workflows/docker-gpu.yml` as
  `umairishuman/buildscan-gpu:latest`, to skip ~5 min of setup per pod. **Status:** outdated vs the current pipeline (STATUS §6).
- **By:** Umair (commit 70001af).

## D-036 · 2026-10-10 → 10-18 · CI/CD and branch workflow
- **Decision:** GitHub Actions CI on every branch / PR (ruff errors, pytest with a 40% coverage gate, web build, APK
  build + signing with a shared debug key + manifest checks, repo hygiene, actionlint); CD on `master` (artifacts,
  `latest` pre-release, tagged releases, auto-versioned APKs). `master` is stable; work on `feature/`, `fix/`, `exp/`,
  `ci/`, `docs/` branches and merge by PR.
- **By:** Zaid (CI/CD, tests), Umair (CD auto-versioning). **Source:** docs/CI_CD.md.

## D-037 · 2026-11-06 · Three Python environments
- **Decision:** system Python 3.10 (`requirements-system.txt`: driver, COLMAP wrappers, Metric3D), `nerfstudio-env`
  (`requirements.txt`), `semantic-env` on the system torch (`requirements-semantic.txt`, transformers pinned 4.46.3).
- **Why:** Metric3D, nerfstudio and transformers need incompatible versions on torch 2.1.2. **Source:** requirements files, README.

## D-038 · 2026-10 · Environment fixes on the RTX 3070 PC
- Open3D 0.19 for TSDF (0.20 returns empty meshes); prebuilt gsplat module + loader shim (no 15-min recompiles);
  viewer on port 7010 (Steam owns 8080); nerfstudio pin-memory patch above 4 GB; `PYTHONUTF8=1`. **Source:** P&S §6–7, §4.13.

## D-039 · 2026-10-11 · Median filtering only on depth
- **Decision:** a 5×5 hole-aware median on stereo depth (`colmap_mvs.py --median`); never median-filter images (removes
  the texture 3DGS needs). **Why:** tested on the suggestion of the user's uncle; > 25% outliers 3.3 → 2.4–2.7%; no effect on COLMAP depth.
- **Source:** archive/TODO.md 2026-10-11.

## D-040 · 2026-10-11 · No floater pruning by default
- **Decision:** `clean_splats.py` stays optional. **Why:** post-hoc pruning made every model worse (−0.3 to −1.6 dB;
  with filled-depth evidence it deleted real surfaces). Removing near-camera splats *during* training (`--near_cam`) helped
  the own trainer. **Source:** P&S §4.6, archive/TODO.md.

## D-041 · 2026-10-09 · MCMC densification off
- **Why:** unstable (photo error rose to 0.16–0.23) and overflowed VRAM at 3.5M splats. **Source:** P&S §4.4.

## D-042 · 2026-10-12 · Exposure lock not pursued — Parked
- **Why:** not possible through the normal ARCore session API (needs the Shared Camera API); the bilateral grid already
  absorbs exposure changes. **Source:** archive/TODO.md.

## D-043 · 2026-10-12 · Folder clean-up — Superseded by D-044
- `.bat` launchers to `scripts/`, proposal docs to `docs/proposal/`, progress docs to `docs/progress/`, `docs/Flow.md` added.

## D-044 · 2026-11-06 · Project records and folder organisation
- **Decision:** four maintained records in `docs/progress/`: `STATUS.md` (done + left; absorbs `TODO.md`),
  `DECISIONS.md`, `LOG.md`, `TRAINING.md` (every run and every error during it). `Problems_and_Solutions.md` stays as the
  detailed technical reference. Unused files go to `docs/progress/archive/` (old `TODO.md`, `Training_Analysis.md`,
  `FYP Problems Faced.docx`, `To Dos and some future Plans.docx`); `TODO.md` and `Training_Analysis.md` leave one-line
  pointers because the mid report cites them. All mid-evaluation material moves to `report/mid-eval/`. Logging rules and
  per-member preferences live in `CLAUDE.md`.
- **Why:** the old organisation mixed task lists, history and run notes; the team needs one flow everyone follows.
- **By:** Umair. Work on branch `docs/project-organisation` (off `feature/semantics-mesh`).

## D-045 · 2026-11-06 · Target machines; Docker not installed on this PC yet
- **Decision:** the pipeline must work on this PC (Ubuntu, RTX 4000 Ada), a friend's PC and RunPod. Docker is not to
  be installed on this PC for now; updating the image's dependencies is a to-do. **By:** Umair.

## D-046 · 2026-11-06 · Umair's next focus
- **Decision:** semantic labelling, after the organisation work; processing-time optimisation added as a priority to-do. **By:** Umair.
- **Updated by D-047:** the setup of this PC and the Docker rebuild come first.

## D-047 · 2026-11-06 · Set up this PC first, with the same versions, in conda envs
- **Decision:** step 1 is getting the pipeline running on this Ubuntu PC (RTX 4000 Ada); the Docker image comes after.
  Use the **same versions as the RTX 3070 PC** (Python 3.10, torch 2.1.2 + cu121, nerfstudio 1.1.5, gsplat 1.4.0,
  Open3D 0.19, transformers 4.46.3) in **micromamba / conda envs** that also provide CUDA toolkit 12.1, gcc 11, ffmpeg
  and Node.js. Only the NVIDIA driver is installed system-wide (Umair, with sudo). Plan: STATUS §7.1 step 1.
- **Why:** this PC has Python 3.14, no compiler and no CUDA toolkit, and gsplat / tiny-cuda-nn compile CUDA code
  that needs a gcc CUDA 12.1 accepts. Equal versions keep results comparable with the 3070 PC. The conda recipe also
  becomes the Docker recipe.
- **Rejected:** uv + system CUDA and gcc from apt (needs sudo, and Ubuntu 26.04's gcc is likely too new for CUDA 12.1);
  upgrading the stack on Linux (easier install, but the two machines would diverge and every result would need re-checking).
- **By:** Umair.

## D-048 · 2026-11-06 · One setup script for every machine and the Docker image
- **Decision:** the setup of this PC is written as a script plus env files (`scripts/setup_linux.sh`, planned); the
  friend's PC runs it, and the new `docker/Dockerfile.gpu` runs the same script.
- **Why:** dependencies are written down in one place, so this PC, the friend's PC and RunPod get identical environments;
  the old image drifted from the pipeline because it was maintained separately.
- **Rejected:** a separately written Dockerfile. **By:** Umair.

## D-049 · 2026-11-06 · Reorganise in two steps; never delete, archive
- **Decision:** step 1 now: `MAP.md` with status markers for every file; unused files are **archived, never deleted**
  (`git mv` into an archive / legacy folder with a note), once their owner agrees. Step 2, after the pipeline runs on
  Linux: regroup `src/arcore3dgs/` by stage (proposal in MAP.md §10) on its own branch, verified with a real run.
- **Why:** moving code changes script paths in `run_v8.py`, imports, the server, launchers and tests; with no working
  GPU setup here, moves could only be checked by CI. Umair: "deleting never ends well".
- **Rejected:** regrouping the code now; keeping the flat layout with a map only. **By:** Umair.

## D-050 · 2026-11-06 · `MAP.md` is the first read
- **Decision:** a root `MAP.md` says what is where and what every file does (status markers v9 / eval / v3 / legacy / exp /
  dead); every session (person or agent) reads it first, then CLAUDE.md and STATUS.md. Whoever adds, moves or retires a
  file updates MAP.md in the same commit. **By:** Umair.

---

## D-051 · 2026-11-06 · Merge the v9/v10 work and the organisation into `master`
- **Decision:** one PR from `feature/linux-port` into `master`, which brings in `feature/semantics-mesh` (Tayyab's v9 + v10,
  5 commits), `docs/project-organisation` and the Linux port (22 commits, no conflicts: none of the branches is behind
  `master`). Merge method: merge commit, so every small commit stays revertible. CI must pass first (CLAUDE.md §4).
- **Why:** `master` (2026-10-23) had neither v9 nor v10 nor the new records. Settles OD-3. **By:** Umair; Tayyab informed.

## D-052 · 2026-11-06 · Delete only fully merged branches
- **Decision:** after the merge, delete the branches whose every commit is in `master` (local and on GitHub); never a
  branch with unmerged commits (Zaid's `feat/splat-compress` and `exp/trainer-arkitscenes` stay). Deleting a merged
  branch loses nothing: its commits live in `master`. **By:** Umair.

## D-053 · 2026-11-06 · This PC stays awake; remote access by Tailscale
- **Decision:** GNOME auto-suspend on AC turned off (`sleep-inactive-ac-type 'nothing'`; the timeout was already 0 =
  never). Remote access from Umair's laptop by Tailscale (SSH over the tailnet), to be set up with Umair's sudo; long
  runs inside `tmux` / `screen`. Other lab PCs have the same home directory `/home/i230662` when access is given, so the
  setup can also be copied between them. Screen lock after 5 min idle kept on purpose (lab PC; locking does not stop runs or Tailscale). Remote power-on: **not set up** — Umair has no BIOS access (needed for Wake-on-LAN or Intel AMT); instead the PC is
  left switched on, which Umair asked the lab about (2026-11-06). Options kept in STATUS §7.1. **By:** Umair.

## D-054 · 2026-11-06 · Coverage gate 40% → 35%, temporarily
- **Decision:** `ci.yml` `--cov-fail-under=35` (was 40); docs/CI_CD.md updated. Back to 40% once the tests are written
  (planned for the end of the project).
- **Why:** `master` itself has failed the 40% gate since 2026-10-19 (38%), so CD has published no APK / web bundle since
  then; the PR #1 merge brings it to 37.4% (`sfm_colmap.py` +45 untested lines from v9). 35% leaves headroom while
  still catching a real drop. **Rejected:** writing the missing tests now; merging with CI red. **By:** Umair.

## D-055 · 2026-11-06 · Unused `newroom_v6.spz` out of git
- **Decision:** `prototype/web-ui/public/splats/newroom_v6.spz` (12.5 MB, added in `6d0cab5`) is no longer tracked; the
  unused `splatUrl` line is gone from `mockData.ts`. Local copy: `saved_models/web/newroom_v6.spz` (Ubuntu PC). Git
  history still has it (never-delete rule, D-049).
- **Why:** CI's 10 MB file limit; the viewer loads `newroom-scan` from the labelled bundle `/scans/newroom/` and never
  read this file. **Rejected:** exempting `public/splats/` from the limit; Git LFS. **By:** Umair.

## D-056 · 2026-11-06 · The repository stays public
- **Decision:** `Umairishuman/BuildScan3D` stays public. The RunPod key that commit `00bc021` exposed was revoked by Umair
  the same day; secrets go only in the untracked `.env` (`.env.example` is the template). docs/CI_CD.md no longer
  calls the repo private. Removing the revoked key from history is optional (STATUS §7.1). **By:** Umair.

## D-057 · 2026-11-06 · Linux upload server in its own env, `dry_run` by default
- **Decision:** on Linux the phone-upload server runs from `scripts/start_server.sh` in a small micromamba env
  `bs-server` (Python 3.10 + `server/requirements.txt`), not in the pipeline envs; mode defaults to `dry_run`. The
  server logs each device that connects, uploads while they arrive (progress, cut off), and every failed request.
- **Why:** Umair asked for a separate small env or venv and for upload / error / device messages in the server
  terminal. A venv is not possible without sudo (system Python 3.14 has no `ensurepip`).
- **Rejected / deferred:** a venv (needs `sudo apt install python3-venv`); a pipeline env; Docker for the server
  (asked by Umair; deferred, Docker is not installed on this PC for now, D-045, STATUS §7.1). **By:** Umair.

## D-058 · 2026-11-06 · App package name `com.buildscan3d.app`
- **Decision:** the Android `applicationId` changes from Google's sample name `com.google.ar.core.examples.java.helloar`
  to `com.buildscan3d.app`. The Java package / Gradle `namespace` stay as they are for now (moving the code is part of
  the D-049 reorganisation).
- **Why:** Android warns the APK "may be dangerous" on install; an app using Google's own sample package name is
  a main reason Play Protect flags it. **Cost:** Android sees a new app: it installs **next to** the old one (no
  uninstall needed); recordings made in the old app stay in the old app until it is uninstalled, which deletes them
  (upload them first). **Rejected:** keeping the name. **By:** Umair.

## D-059 · 2026-11-06 · Release APKs signed with a private key
- **Decision:** CD signs release APKs with a new private release key, stored only as GitHub Actions secrets (and a
  backup copy kept by Umair). `.github/android/debug.keystore` (public password) stays for the CI check builds of pull
  requests only, which are not distributed.
- **Why:** with the key and its password public in the repository, anyone can sign an APK that installs as an update
  of ours; a public debug key also adds to Play Protect's warning. **Risk:** losing the key means phones cannot update
  to new builds (uninstall needed again). **Rejected:** keeping the public key. **By:** Umair.

## D-060 · 2026-11-06 · App fixes ship through PR → merge → CD release
- **Decision:** the app fixes (server discovery, in-app updates, D-058, D-059) go on `fix/android-app`, through a pull
  request with CI green, merged into `master`; CD then bumps the version and publishes the APK on GitHub Releases.
- **Rejected:** also building locally first (would need JDK + Android SDK on this PC); PR only with Umair merging.
  **By:** Umair.

## D-061 · 2026-11-12 · Per-run web bundles stay out of git
- **Decision:** `prototype/web-ui/.gitignore` ignores `public/scans/scan_*/`, the bundle the `web` stage of
  `scripts/run_full.sh` writes for every run (`<scan>_<tag>/`, ~20 MB each). Only demo bundles that are picked on purpose,
  such as `public/scans/newroom/`, are tracked; a scan is shown in the dashboard by adding it to `mockData.ts`.
- **Why:** each run added an untracked ~20 MB folder (R-029 `scan_056fe94d3399_umair/`, the unrecorded `r1106` run
  `scan_646070948603_r1106/`); no single file passes CI's 10 MB limit, so one could be committed by mistake.
- **Rejected:** `export_web.py` writing to `saved_models/web/` instead and copying demos by hand; committing every bundle
  (~20 MB of repo growth per scan). **By:** Umair.
- **Addendum 2026-11-16:** the pattern `public/scans/scan_*/` missed bundles of datasets not named `scan_*`
  (`newRoomAttemptSadness_r1112nr/` from R-037 showed as untracked). Now `public/scans/*/` is ignored with
  `!public/scans/newroom/` as the exception; further demo bundles need their own `!` line. Rejected: adding only
  `newRoomAttemptSadness_*/` (the next oddly named dataset would leak again). **By:** Umair.

## D-062 · 2026-11-12 · Uploads over a USB cable, preferred over Wi-Fi
- **Decision:** the app uploads over a USB cable when one is connected: `scripts/usb_link.sh` (started by
  `scripts/start_server.sh`) keeps `adb reverse tcp:8000 tcp:8000` set while a phone is plugged in, and the app's
  `ServerLink` tries `http://127.0.0.1:8000` before the saved and recent Wi-Fi servers. The Scans screen shows the route
  (USB / Wi-Fi / not connected, with the reason), uploads show MB/s and time left, fail within 30 s when the link drops,
  and restart by themselves up to 3 times.
- **Why:** on 2026-11-12 uploads ran at ~1.4 MB/s on the lab Wi-Fi (772.5 MB recording, ~9 min) and ~1 MB/s on the
  phone hotspot (PC Wi-Fi signal −76 dBm); the PC's address changed four times that day, so the app kept losing the
  server; the app's write timeout of 10 min hid dropped connections.
- **Rejected:** resumable (chunked) uploads (server change, later if needed); a fixed IP from lab IT (not in our
  control); asking the user to pick USB by hand. **By:** Umair.

## D-063 · 2026-11-12 · The capture app lives in `android/` with its own Java package
- **Decision:** the app moved from `googleARCore/samples/hello_ar_java/` to `android/` (`git mv`, history kept), Java
  package `com.buildscan3d.app` (was Google's `com.google.ar.core.examples.java.helloar`), `HelloArActivity` renamed
  `CaptureActivity`, Google's helpers under `com.buildscan3d.app.common`. CI, CD, `scripts/release.bat`, the APK
  expectations and the manifest test follow the new path; `googleARCore/samples/hello_ar_java/MOVED.md` points to it.
  `applicationId` stays `com.buildscan3d.app` (D-058), so installed apps update in place.
- **Why:** asked by Umair on 2026-11-06 ("the app UI is hard to find", STATUS 7.7) and again on 2026-11-12 ("give
  the folder proper structure"); MAP §10 had planned it. **Evidence:** CI green after the move (Android build + APK
  checks + Python tests, run 43189543479).
- **Rejected:** `app/android/` (MAP §10's example; one level deeper for no gain); sub-packages per feature (several
  classes share package-private constants, so a split needs more refactoring than it is worth now). **By:** Umair.

## D-064 · 2026-11-12 · App UI: light theme from the logo, bottom navigation, checked and stoppable uploads
- **Decision:** the app uses a light theme taken from the logo and the web UI (AGENTS.md §2): background `#F8FAFC`, white
  cards, primary `#2563EB`, navy `#1B4B8A`, text `#0F172A` (`res/values/colors.xml`); the logo is in the screen headers
  and on the capture screen. Bottom navigation Capture / Scans / Server (hidden while recording); a new Server tab
  (connection, USB steps, Wi-Fi address with save-and-test and search, updates) replaces the server dialog. Before an
  upload the app checks the recording's files, then the connection: no server -> it asks to connect the USB cable or
  the Wi-Fi; Wi-Fi only -> it offers the cable first; then the progress bar starts. Uploads can be stopped (Scans tab
  and processing screen).
- **Why:** asked by Umair on 2026-11-12; the dark sample UI did not match the brand, and the slow, dropping Wi-Fi
  uploads of that day (D-062) needed the user to be told what to connect before an upload starts.
- **Rejected:** Material `BottomNavigationView` (would need a newer Material library than the app's 1.1.0); keeping the
  server dialog on the capture screen. Not tested on a device yet. **By:** Umair.

## D-065 · 2026-11-12 · Recordings are numbered 1, 2, 3 in the order they arrived
- **Decision:** every recording in `dataset/` has a fixed number, kept in `dataset/.scan_numbers.tsv`
  (`server/scan_numbers.py`). New uploads are saved as `scan_<NNN>_<id>` (e.g. `scan_004_6de634cbb8b2`) and the
  server answers with the number; the app shows it ("Saved on the PC as scan #4", badge "UPLOADED #4"). The three
  earlier recordings keep their folder names and are #1 `scan_056fe94d3399`, #2 `scan_646070948603`, #3
  `scan_6de634cbb8b2` (arrival order). `scripts/buildscan` lists the numbers and accepts them (`run 4 mytag`); `latest`
  is the highest number. Folders copied in by hand get the next number on first sight.
- **Why:** asked by Umair on 2026-11-12, to see which recording is the latest. The folder names were random ids, and
  `buildscan` picked "latest" by folder date, which every processing run changes (an old recording became "latest"
  after being processed).
- **Rejected:** renaming the three earlier folders (TRAINING.md R-028 to R-030 and the web bundles use those names);
  numbering by date at display time only (a copied-in or processed folder would shift the numbers). **By:** Umair.
- **Status:** the "keep the old names" part superseded by D-066 the same day.

## D-066 · 2026-11-12 · The three earlier recordings renamed with their numbers
- **Decision:** `scan_056fe94d3399` → `scan_001_056fe94d3399`, `scan_646070948603` → `scan_002_646070948603`,
  `scan_6de634cbb8b2` → `scan_003_6de634cbb8b2`, so every folder in `dataset/` starts with its number. The folder paths
  stored in the working files (`frames.json`, COLMAP `project.ini`, `semantic.json`, `mesh_*.json`) were updated; the
  run logs were left as written. Web bundles renamed to match (`scan_001_056fe94d3399_umair`,
  `scan_002_646070948603_r1106`). TRAINING.md and LOG.md keep the old names (history) with a note.
- **Why:** asked by Umair (2026-11-12) after D-065. **Checked:** `buildscan results 1 umair` finds the model; no old
  path left in the working files. **By:** Umair.

## D-067 · 2026-11-12 · Close the stale ARCore depth bug (COMPLETION_PLAN 1.7) as not reproduced
- **Decision:** the "ARCore depth was stale" item (newRoomAttemptSadness, 2026-10-10) is closed without a code fix.
- **Why:** the newest recording does not show it, and the old recording is on the RTX 3070 PC only.
- **Evidence:** scan #3 (`scan_003_6de634cbb8b2`, classroom, Infinix X6833B, app v0.3.6, R-031): 782 depth maps (160 × 90,
  4.2 / s), all 782 different (MD5), median valid fraction 0.86–0.87, median depth 0–5.5 m across maps, mean confidence
  0–81. In newRoomAttemptSadness (realme RMX5111, older app) every map was identical, median 9.3 m, confidence ≈ 0
  (R-007). The cause was not found; it was the other phone, the older app, or both.
- **Rejected:** investigating further on newRoomAttemptSadness now (needs the 3070 PC, Should-priority, no current
  recording shows it); turning depth off for this reason (1.12 stays open, decided on the NFR1 numbers instead).
- **If it comes back:** `check_capture.py` warns when depth maps are invalid; reopen this item.
- **By:** Umair · **Source:** session 2026-11-12, agent check of scan #3 (classroom, 2026-11-12) · **Status:** Active

## D-068 · 2026-11-12 · The app checks for updates on start and on return, and every release says what changed
- **Decision:** (1) the app checks GitHub Releases when it starts and whenever the user comes back to it (at most every
  6 h per app process, never while recording) and prompts to install; after the "install unknown apps" permission the
  update continues by itself. (2) Every app release carries a changelog: PRs that change the app add lines under
  "Unreleased" in `android/CHANGELOG.md`; CD turns that section into the new version's entry at the auto-bump and uses
  it as the GitHub release notes; the app shows those notes in the update dialog and once after an update.
- **Why:** Umair asked for automatic update prompts and a record of what changed in each update. Before, the check ran
  only in `CaptureActivity.onCreate`, the dialog said only the version, and the release notes were GitHub's generated
  PR list.
- **Evidence:** `UpdateChecker.java` before the change; `cd.yml` used `generate_release_notes` only. `changelog.py`
  tested by `tests/test_changelog.py` (6 tests, run locally without pytest); the CD step itself runs only on `master`,
  so it is first exercised by the merge of this branch.
- **Rejected:** forced updates (the app blocks until updated): would stop a capture in a room without a connection;
  release notes from commit messages only (written for developers, not for the person using the app); checking on
  every resume (a GitHub API call each time, 60 per hour per IP without a token).
- **Limits:** v0.3.6 and older still show the old dialog without notes; "What's new" first appears on the update after
  the first build with this code (it needs the previous version stored). Not tested on a device.
- **By:** Umair · **Source:** session 2026-11-12 · **Status:** Active

## D-069 · 2026-11-12 · Step 3 speed and noise runs on scan #3, not scan #2
- **Decision:** the run-to-run noise repeats (COMPLETION_PLAN 3.6) and every speed change (3.3 / 3.4) are run on
  scan #3 (`scan_003_6de634cbb8b2`, classroom, 185 s, 885 frames selected), one change at a time.
- **Why:** Umair chose scan #3 over scan #2. Scan #3 is the first recording with `camera.csv` / `anchors.csv` (v0.3.6)
  and is about 3 min long, closer to a real room capture; scan #2 has the wrong 1.50 m layout ceiling (R-030).
- **Evidence:** R-031 (scan #3 run with the default recipe) is the baseline for the stage times.
- **Rejected:** scan #2 (482 frames, 41.7 min run_v8 in R-030): about half the GPU time per run, so cheaper, but
  Umair did not want it.
- **Limits:** each run on scan #3 takes longer than on scan #2 (R-031 total to fill in when it ends), so the planned
  runs need more GPU hours.
- **By:** Umair · **Source:** session 2026-11-12 · **Status:** Active

## D-070 · 2026-11-12 · Speed and noise runs on scan #3 are scored on a fixed held-out split
- **Decision:** every Step 3 noise and speed run on scan #3 (D-069) uses `run_v8.py --split
  dataset/scan_003_6de634cbb8b2/offpath_test.txt` and is scored with `eval_offpath.py` (PSNR, SSIM, sharpness,
  flatness on the held-out frames). The list holds 6 contiguous 3 s stretches spread over the middle 90% of the walk,
  written by the new `src/arcore3dgs/make_split.py` from R-031's `frames.json`: 87 of 875 frames (9.9%).
- **Why:** without held-out frames a speed change can only be timed, not judged (R-030 / R-031: "model quality not
  measured"). The same kind of split as `offpath_test.txt` in R-014 / R-020, so the numbers are comparable in kind.
- **Rejected:** scoring on training frames (measures fit, not quality); a random 10% of frames (test frames would sit
  next to training frames and flatter the model); R-031 itself as the quality baseline (it trains on all frames).
- **Limits:** the R-031 model cannot be scored (no split); the split's PSNR is not comparable in value with
  newRoomAttemptSadness (different room). If a later run's selection drops a listed frame, it is just not held out.
- **By:** Umair (agent's recommendation) · **Source:** session 2026-11-12 · **Status:** Active

## D-071 · 2026-11-12 · Models are levelled with ARCore gravity: in the SfM export, and once for scans #2 / #3
- **Decision:** (1) `sfm_colmap.py` (export) takes gravity from ARCore's camera orientations: the up direction in
  the COLMAP world is the mean over the registered frames of each frame's ARCore up vector; the world is rotated so
  that it is +Y, and only then are scale, yaw and translation fitted to the ARCore camera centres (RANSAC as before,
  rotation about Y only). (2) The two existing models (scan #2 R-030, scan #3 R-031) are not retrained: a new
  `src/arcore3dgs/level_model.py` rotates the trained `splat.ply` (positions, orientations and the degree-3 colour
  coefficients) and `frames.json` with the same gravity and writes them under a new tag; then `run_full.sh --from
  layout` re-runs layout → web on the levelled copy. The originals stay as they are.
- **Why:** the Sim3 rotation came from camera centres only, which cannot fix the tilt when the walk is short (scan #2:
  0.8 × 0.7 m) or the inlier set is close to a line (scan #3: 268 / 885 frames). Every later stage assumes +Y is up.
- **Evidence:** R-032: ARCore gravity is 9.11° (scan #2) and 12.10° (scan #3) from the model's +Y, the same in every
  frame (spread < 1°); floor, desk and ceiling planes are tilted the same way. Levelled in a prototype, scan #3's
  layout goes from 2 walls / 0 corners to 4 walls / 3 corners at 89.5°, 89.8°, 88.9° with one clean ceiling peak.
- **Rejected:** retraining scans #2 / #3 from the export stage (~45 / ~65 min GPU each; the rotation is rigid, so
  the trained model can be rotated instead); levelling only inside `layout.py` (semantics, mesh labels and the web
  export would each need the same rotation, and the model would stay tilted in the viewer); waiting for Tayyab's Step 3
  work (the new rooms recorded on 2026-11-13 would come out tilted).
- **Limits:** relies on ARCore's gravity, which is accurate on the phones used so far (per-frame spread < 1°); if
  ARCore orientations are missing the export falls back to the old centre-only rotation and says so. Touches the export
  part of `sfm_colmap.py`, which Tayyab is also changing (mapper settings) for Step 3: told in LOG for the merge.
- **By:** Umair (agent's recommendation) · **Source:** session 2026-11-12 (Step 4), R-032 · **Status:** Active

## D-072 · 2026-11-12 · The layout ceiling may not lie below the top of the walls
- **Decision:** `layout.py` ignores horizontal ceiling candidates below the top of the highest wall (98th percentile
  height of its points); among the rest the strongest cluster is the ceiling, as before. If none is left, the wall
  top is used. `layout.json` records where the height came from (`ceiling_source`) and warnings when the height is
  < 2.2 m or the ceiling is < 0.3 m above the highest camera.
- **Why:** a white, textureless ceiling can be reconstructed too close to the cameras, and glass reflects it (scan #2):
  the strongest horizontal plane above the cameras was then 1.50 m above the floor, though the walls reach higher.
- **Evidence:** R-032: scan #2 levelled: strongest ceiling plane 1.79 m (0.4 m above the cameras), walls reach 2.28 m;
  with this rule 2.41 m. Scan #3 levelled: no change (one ceiling peak at 2.52 m above wall tops of 2.36–2.44 m).
- **Rejected:** highest strong peak (≥ 10% of the strongest): 1.72 m on scan #2; splat top percentile (depends on
  floaters and on what is seen through doors); only a warning (leaves a wrong number in the plan and the semantics).
- **Limits:** the wall top is a lower bound: walls seen only at grazing angles near the ceiling end lower than the
  real wall. Scan #2's ceiling model stays wrong; the right fix there is a better capture (look up, walk around).
  No tape check yet.
- **By:** Umair (agent's recommendation) · **Source:** session 2026-11-12 (Step 4), R-032 · **Status:** Active

## D-073 · 2026-11-16 · Long recordings: fewer frames (larger select window) so SfM fits in memory
- **Decision:** when a recording gives far more frames than the rooms that fitted, re-run with a larger
  `select_sharp` window (`run_v8.py --window`) instead of changing the SfM settings. For scan_008 (10,255 frames):
  `--window 9` instead of 6, ~1,140 frames, close to R-037's 1,166; the rest of the R-023 recipe is unchanged.
- **Why:** R-038 (window 6, 1,639 frames) was killed by the OOM killer in COLMAP `global_mapper` (global positioning on
  the CPU, 26.1 GB resident on a 30 GB PC); R-037 with 1,166 frames ran on the same PC.
- **Evidence:** R-038 (kernel log, `global_mapper.log`: 1,265,512 tracks, 16.2 M observations). Peak memory of
  R-037 / R-031: not measured, so where the limit lies is not known.
- **Rejected:** 4,096 SIFT features instead of 8,192 (keeps the frames but moves SfM away from the tested recipe);
  incremental `mapper` (much slower, untested here); more swap (not tried).
- **Limits:** frames are ~0.3 s apart instead of ~0.2 s, so fewer views per surface for training; not yet compared.
  A fixed rule (window from frame count) is not made yet.
- **By:** Umair (agent's recommendation) · **Source:** session 2026-11-16, R-038 · **Status:** Active

## D-074 · 2026-11-19 · The Projects tab lists every processed scan bundle by itself
- **Decision:** the web UI lists every folder in `prototype/web-ui/public/scans/` that has a `scan.json` as a project
  (route `/api/scans`, `src/lib/scanBundles.ts`), opened at `/viewer/run-<folder>`. Card numbers come from the
  bundle's `scan.json`, the scan number from `dataset/.scan_numbers.tsv` (D-065), the run ID and date from the
  TRAINING.md heading that names the tag, the thumbnail from the run's `layout/plan.png`. Hand-written projects in
  `mockData.ts` stay; a bundle one of them already shows (`newroom-scan`, `scan-008`) is not listed twice.
- **Why:** Umair asked for every scan to be viewable from the Projects tab (2026-11-19); this settles the 2026-11-16
  question "scan picker or `mockData.ts` by hand" (STATUS §7.10) and COMPLETION_PLAN 5.3 for this machine.
- **Evidence:** 2026-11-19: 9 bundles on this PC listed, 7 new cards (newroom and scan #8 already had one);
  `/viewer/run-…` 200, unknown non-`run-` ids still 404, a `../` folder name 404 (headless Chrome screenshot of
  `/projects`; tsc / build pass, eslint 0 errors + the known warning).
- **Rejected:** adding each scan to `mockData.ts` by hand (every run needs an edit and a commit); a separate scan
  picker inside the viewer (the Projects tab is where the team looks).
- **Limits:** bundles are gitignored (D-061), so each machine lists only its own runs; needs `next dev` / `next start`
  (not a static export). Room names are not known, so cards say "Scan #N · tag". The splats of an auto-listed scan
  were not seen rendering in a real browser (headless software rendering was still loading after 60 s).
- **By:** Umair (his ask; the auto-listing approach is the agent's) · **Source:** session 2026-11-19 · **Status:** Active

## D-075 · 2026-11-19 · Step 4 options on by default; older web bundles out of the Projects tab
- **Decision:** settles OD-13. The no-roof rule, wall-gap openings (≥ 10 Gaussians behind per open cell), floor area
  only for a closed outline and the plan.json / .svg / .dxf export stay on. `scripts/run_full.sh` now also passes
  `layout.py --raised_max 1.5 --infer_gap 6`, `semantic3d.py --floor_win 0.06` (both sem3d passes),
  `mesh_labels.py --clean_ceiling 0.04` and `plan_export.py --square`. The scripts' own defaults are unchanged (off),
  so a script called by hand behaves as before. Older web bundles (`newRoomAttemptSadness_r1112nr`,
  `scan_002_…_r1106`, `scan_003_…_r1112`, `_r1112lev`, `_r1119a`, `scan_007_…_r1118`, `_r1119a`) moved (not deleted,
  D-049) from `prototype/web-ui/public/scans/` to `prototype/web-ui/scans_archive/` (gitignored, not served), so the
  Projects tab shows the newest bundle per scan. `newroom` and `scan_008_…_r1116w9` stay: hand-written projects in
  `mockData.ts` use them.
- **Why:** Umair: "turn the options on, lose the previous web sessions" (2026-11-19).
- **Evidence:** R-055 (`--raised_max 1.5`: scans #7 / #8 closed, no real wall dropped on six rooms; `--infer_gap 6`
  inferred nothing on these rooms), #17 (`--floor_win 0.06`: scan #3 tilt 1.95° → 0.29°, measured on scan #3 only),
  #18 (`--clean_ceiling 0.04`: ceilings 4.3 cm → 0.04 cm roughness), #12 (`--square`: wall ends move 1–5 cm on newRoom).
- **Limits / not verified:** the five options have not yet run together through the full pipeline; `--floor_win
  0.06` only checked on scan #3 and the platform in scan #3 is not confirmed by tape; the cleaned ceiling mesh not
  looked at by a person. First check: the next session reruns the four rooms (R-057) with these defaults.
- **Rejected:** keeping them off until more rooms are checked (agent had recommended looking at the mesh before
  `--clean_ceiling` and keeping `--infer_gap` / `--square` off); deleting the old bundles (D-049).
- **By:** Umair · **Source:** session 2026-11-19 · **Status:** Active

## D-076 · 2026-11-19 · Online site: web UI on Vercel, scan bundles on Cloudflare R2
- **Decision:** the team shares processed scans through a deployed website, not by copying datasets. The web UI
  (`prototype/web-ui`) is deployed on Vercel (Hobby plan); each run's web bundle (`.spz` groups, `scan.json`,
  `mesh.glb`, plus `plan.png` as its thumbnail) is uploaded to a public Cloudflare R2 bucket, with an `index.json` that
  lists them for the Projects tab. Recordings (`dataset/`) and `splat.ply` stay on the machine that made them. Work:
  issues #26 (accounts, Umair) and #27 – #30 (code), branch `feature/vercel-deploy`.
- **Why:** Umair wants Tayyab (and evaluators) to see the scans in the browser without sharing datasets (2026-11-19).
- **Evidence:** sizes measured on this PC 2026-11-19: scan #7 recording 16 GB, `splat.ply` 457 MB, web bundle 43 MB;
  the eight bundles in `public/scans/` are 18 – 53 MB. Free tiers from third-party pricing pages (not Cloudflare's /
  Vercel's own, to be checked at sign-up): R2 10 GB storage, egress free without a cap; Vercel Blob (Hobby) 1 GB
  storage, 10 GB transfer a month, blocked for 30 days when exceeded; Backblaze B2 10 GB, egress up to 3× storage.
- **Rejected:** opening this PC's dev server over Tailscale (agent's first recommendation; works only while this PC
  runs); sending bundle folders by hand; Vercel Blob (too small); Backblaze B2 (egress capped; kept as the fallback if
  R2's payment method is a problem); committing bundles to git (D-061, CI rejects binaries); bundles inside the Vercel
  deployment (a redeploy per scan); a public tunnel (the login is a mock).
- **Limits / not verified:** the bucket is public, so every published scan can be downloaded by anyone with the URL;
  which scans may be published is Umair's choice (#26). R2's `r2.dev` URL is rate-limited (fine for a demo). Nothing
  built or deployed yet.
- **By:** Umair (storage: R2, over the agent's B2 / Vercel Blob alternatives) · **Source:** session 2026-11-19 ·
  **Status:** Active
- **Addendum (2026-11-19, Umair):** every scan so far (scans #1 – #8 on this PC) may be public. Tayyab may publish
  his scans to the same site, and names must not clash. Scan numbers and run IDs are per machine (OD-12), so the
  bucket is split by person: `scans/<owner>/<capture>_<tag>/`, one `index.json` per owner (`scans/<owner>/index.json`)
  and `owners.json` at the top, so two people publishing at once never overwrite each other's list. Cards name the
  owner ("Umair · scan #7"). The publish tool is a Python script so it also runs on Tayyab's Windows PC (#29). The
  Vercel project is `https://build-scan-3d.vercel.app/` (deployed by Umair from `master`). Tayyab has not been asked
  yet: his part (own R2 token, publishing from the 3070 PC) needs his agreement.

## D-077 · 2026-11-19 · Online storage never above the 10 GB free tier; publish every scan
- **Decision:** the R2 bucket (D-076) must never pass 10 GB, Cloudflare's free storage, at any time. No upload may
  happen if the bucket total afterwards would be above it. `scripts/publish_scan.py` measures the whole bucket (every
  owner and `archive/`, since archived scans are still stored) before uploading and refuses above a cap of **9.5 GB**
  (0.5 GB headroom for the index files and for two people publishing at once); `R2_MAX_BYTES` in `.env` may only lower
  the cap, never above 10 GB. Every processed scan is published (Umair: "publish all always"), within the cap.
- **Why:** Umair: "make sure that nothing crosses 10GB … I don't have money left to allow that to happen" (2026-11-19).
- **Evidence:** bundles measured on this PC: 18 – 55 MB each with plan.png, so ~170 bundles fit; bucket 0.05 GB after
  the first upload (scan #7 `r1119c`, 45.4 MB).
- **Limits / not verified:** the check runs in the publish script only: an upload made another way (dashboard, another
  tool) is not checked. Two people publishing at the very same moment could each pass the check (headroom 0.5 GB,
  more than any bundle). Unpublishing archives and does not free space (D-049); deleting from `archive/` needs Umair.
  Cloudflare's free tier also limits operations (reads by viewers); not capped by the script, not measured.
- **Rejected:** a cap exactly at 10 GB (no headroom); counting only the live scans (archive is billed too).
- **By:** Umair · **Source:** session 2026-11-19 · **Status:** Active

## D-078 · 2026-11-19 · How to get a cuDSS (GPU) COLMAP: conda-forge deps + COLMAP 4.2.0 built from source, in `bs-colmap2`
- **Decision:** build a new env `bs-colmap2` from the same conda-forge dependencies as `bs-colmap` (CUDA 12.9,
  suitesparse 7.10.1, eigen 5.0.1, ...) plus `ceres-solver 2.3.0dev1` GPU build (`conda-forge/label/ceres_solver_dev`,
  with `libcudss` 0.8), and compile only COLMAP **4.2.0** (the version in `bs-colmap`) against it, CUDA arch 89. The
  build is scripted so Docker / RunPod can repeat it. This only chooses the build path: **switching the pipeline to the
  new binary is a separate decision**, made only after the R-061 accuracy test (accuracy before speed, Umair 2026-11-19).
  `bs-colmap`, `toolpaths.py` and `run_full.sh` stay unchanged. Env install waits until no run is in SfM; the compile
  waits until no run is going.
- **Why:** no conda package exists: every linux-64 `colmap` 4.2.0 / 4.2.1 build on conda-forge (49 builds checked)
  depends on `ceres-solver <2.3`, and Ceres's cuDSS sparse path needs ≥ 2.3. Reusing conda-forge for everything except
  COLMAP keeps one compile and the same library versions as the working env.
- **Evidence:** STATUS §7.2 cuDSS item (anaconda.org API, `bs-colmap/conda-meta`, 2026-11-19); R-059 `global_mapper.log`
  fallback warning.
- **Limits / not verified:** Ceres 2.3.0dev1 is a master snapshot (upstream latest tag is 2.2.0); whether COLMAP 4.2.0
  compiles against it unpatched, build time, disk use, speed-up and VRAM are not measured yet.
- **Rejected:** (B) building Ceres from source too: second build, more detection problems (kept as fallback if A
  fails); (C) waiting for conda-forge: no date, nothing before 2026-12-04.
- **By:** Umair · **Source:** session 2026-11-19 (options by the agent, A recommended) · **Status:** Active

## D-079 · 2026-11-19 · Run IDs that clashed between the two PCs: Tayyab's R-032 – R-040 become R-062 – R-070
- **Decision:** when `master` (Tayyab's PR #7, runs on the RTX 3070 PC) and `feature/vercel-deploy` / `feature/step4-layout`
  (Umair's runs on the Ubuntu PC) were merged, both had used R-032 – R-040 for different runs. Tayyab's nine got the next
  free numbers R-062 – R-070 (R-060 = scan #5, R-061 = the cuDSS test on `exp/colmap-cudss`); every reference in the
  records and code comments was changed (branch `docs/renumber-3070-runs`), with an old → new table at the top of
  TRAINING.md's run index. Umair's R-032 – R-040 and Tayyab's R-041 – R-046 keep their numbers. Next free run: R-071.
- **Why:** Umair's numbers are cited by D-071, D-073, STATUS, LOG and the R-061 plan; Tayyab's by fewer places. One
  numbering for the whole team; a table keeps old commit messages and file names (`topdown_vs_R-036.jpg`) readable.
- **Evidence:** merge of `origin/master` into `feature/vercel-deploy` (PR #39), 2026-11-19: TRAINING.md conflicts with two
  R-032 … R-040 sets; no decision IDs clash.
- **Rejected:** renumbering Umair's runs (more references); suffixes like R-032T (breaks the R-NNN rule); not merging yet
  (the deployed site would stay behind).
- **Limits:** commit messages, GitHub issues and Tayyab's local folders keep the old numbers. Tayyab has to be told
  (his branches made before 2026-11-19 still say R-032 – R-040). To avoid it again: check `origin/master`'s TRAINING.md
  for the next free number before starting a run (OD-12).
- **By:** Umair (option chosen from the agent's three, renumber Tayyab's recommended) · **Source:** session 2026-11-19 ·
  **Status:** Active

## D-080 · 2026-11-18 · Featureless tracking: option 1 first, then continue

- **Decision:** build FEATURELESS_TRACKING_PLAN.md option 1 first: step 0 (test set), step 1 (gyro rotation check in
  `sfm_colmap.py`), step 6 (app prompt "keep a room corner or edge in view"), each measured. Then continue with steps 2–5
  (dense matchers / VGGT, gyro rotation for unplaced frames, lines + layout placement, joint refinement) as far as time
  allows next to the COMPLETION_PLAN Musts.
- **Why:** steps 0, 1 and 6 are cheap (~3 days) and fix R-046's misplaced cameras; the line / layout method is the
  stronger novelty but ~2 weeks, overlapping the evaluation week.
- **Evidence:** `texture_probe.py` (plan §1.1): scan_009's ARCore-lost frames have SIFT median 39 (bedroom 526) and
  long lines 6 (good rooms 5–12); gyro rotation error 0.38° over a 9 s gap (P&S §4.10).
- **Rejected alternatives:** option 2 (the full method now: risks the Musts), option 3 (capture guidance only: leaves
  scan_009-type rooms unsolved).
- **By:** Muhammad Tayyab (answer to the agent's question, 2026-11-18). Closes OD-14; touches D-022 (ALIKED, re-tested
  in step 2) and OD-6 (the gyro enters `sfm_colmap.py`).
- **Status:** Active.

## D-081 · 2026-11-21 · Run VGGT for the featureless test (§11.a)

- **Decision:** run Meta's VGGT (`facebookresearch/vggt` at commit `a288dd0`, weights `model.pt` 4.7 GB) from
  `C:/Users/tyb/.cache/buildscan/` (outside the repo, not committed) for FEATURELESS_TRACKING_PLAN §11.a: a
  feasibility test on one scan_009 chunk across the textureless 45 – 60 s stretch. Weights loaded with
  `torch.load(weights_only=True)`.
- **Why:** no matching-based step in §10 gave the 45 – 60 s cameras image support (R-085, R-091); a learned
  multi-view model may place them and give depth that agrees across views; re-recording is not possible.
- **Evidence:** FEATURELESS_TRACKING_PLAN §10 / §11; TRAINING R-091, R-092.
- **Rejected alternatives:** skipping VGGT (11.d with the room planes only).
- **Licence:** VGGT License v1 (research materials, Meta): fine for this research use; any use in a shipped product
  needs a licence check first (open, not decided here).
- **By:** Muhammad Tayyab ("ok start 11.a", 2026-11-21, after the agent named the OK to run the downloaded code as
  the step's requirement). Answers the open VGGT question in plan §9.3 / STATUS.
- **Status:** Active.

## D-090 · 2026-11-23 · Run times in one structured table, `docs/progress/runs.tsv`, filled from the run files
- **Decision:** every run (R-NNN) has one row per room in `docs/progress/runs.tsv` (tracked): who, machine, state
  (done / failed / stopped / not run / running), model folder, start / end, wall, model and after-model minutes, the
  minutes of every stage (select … ply, layout … plan) and the COLMAP map phase seconds. `scripts/run_times.py update`
  fills the time columns from the run's own `timing.json`, `stages.tsv` and `global_mapper.log`; runs without such
  files (RTX 3070 PC, Kaggle, scratch output, R-001 – R-027) are written by hand from TRAINING.md (`source` =
  TRAINING; ranges / approximations stay as text in `note`; empty = not measured). `run_times.py check` is the test:
  runs in TRAINING.md without a row and the reverse, timing totals that do not add up, `stages.tsv` vs `timing.json`,
  runs that are over but still open in TRAINING.md, rows marked running whose files say finished, run folders with
  timing files but no row, measured totals that TRAINING.md does not quote. TRAINING.md stays the written record.
- **Why:** Umair (2026-11-23): run times were not stored in one structured place (per-run files on this PC only, not
  tied to run IDs; the TRAINING index time column is free text, e.g. R-061's held a folder path); R-059 had stayed
  "running" for four days.
- **Evidence:** first fill 2026-11-23: 80 rows for R-001 – R-086 (old numbers), then 116 with Tayyab's unmerged runs (D-091); every total measured from the files on this PC
  matches the TRAINING.md index (R-029 – R-040, R-054 – R-059, R-061); fixed on the way: R-059 total 183.8 min not
  quoted, R-061's index time cell; then `check` over `origin/master`, `origin/docs/featureless-tracking-plan`,
  `exp/colmap-cudss` and this branch: 0 FAIL, 0 WARN.
  `tests/test_run_times.py` 12 / 12 (scratch runner: no pytest in the project envs).
- **Rejected:** `run_full.sh` appending to the tracked table itself (writes into whatever branch the main checkout is
  on, mid-run, and does not know the run ID); a JSON / SQLite store (harder to diff and read on GitHub); copying
  times by hand only (how R-059 was missed).
- **Limits:** the run-folder files exist only on the machine that ran them (this PC: R-028 – R-101); 3070 PC runs are
  as precise as their TRAINING entries; `stages.tsv` minutes are rounded to 0.1, start = first stage's end − its
  minutes.
- **By:** Umair ("fix all this the best way possible", 2026-11-23; format chosen by the agent) · **Source:** session
  2026-11-23 · **Status:** Active

## D-091 · 2026-11-23 · Run / decision IDs that clashed with Tayyab's pushed branch: ours move after his
- **Decision:** Tayyab's branch `docs/featureless-tracking-plan` (pushed 2026-11-18 – 22, not on `master`) numbers his
  scan_009 / newRoom runs R-047 – R-052 and R-071 – R-100 and his decisions D-080 / D-081. Ours with the same numbers
  are renumbered: R-071 (scan #6 on the GPU COLMAP, tag `r071g6`) → **R-101**, R-072 (stopped scan #3 series) →
  **R-102**, the Step 4 session's R-085 (scan #6 fixture sheet) / R-086 (wall roughness) → **R-103 / R-104**, the
  pending GPU-COLMAP switch decision D-080 → **D-082**. The speed session's planned R-073 – R-084 are dropped; it takes
  R-105 and up, decisions D-092 and up. Folder tags, screen names and `scripts/r072_series.sh`'s file name keep their
  old names; a comment in `sfm_colmap.py` keeps "R-072" until R-101 has finished.
- **Why:** his runs are pushed and more (36 runs, many references); ours are few and not on `master` yet. Found by
  checking every branch's TRAINING.md before merging `feature/run-times` (D-090).
- **Evidence:** `git show origin/docs/featureless-tracking-plan:docs/progress/TRAINING.md` (R-047 – R-052, R-071 –
  R-100) and `DECISIONS.md` (D-080, D-081), 2026-11-23.
- **Rejected:** Tayyab renumbers his (needs him, many references); merging first and fixing later (two meanings per ID
  on `master`).
- **Limits:** Tayyab has to be told; before taking a number, check every branch, local and remote
  (`git branch -a`), not just `origin/master` (D-079's rule missed unmerged pushed branches).
- **By:** Umair (option chosen from the agent's three, "renumber ours" recommended) · **Source:** session 2026-11-23 ·
  **Status:** Active

## D-095 · 2026-11-22 · (numbered D-082 until 2026-11-23, D-096) Plan an analyzer-driven pipeline; processing time a primary target; finish scan_009 steps 4 and 3 first

- **Decision:** the featureless work moves towards one pipeline that decides its route by itself: an analyzer stage
  labels the recording (textured / weak / featureless per time window) and picks the camera route; every corrective
  step keeps itself only when a measured check improves; the rules are set on a four-recording test bench, not on
  scan_009. Total processing time is a primary target alongside quality. Plan recorded in
  [PIPELINE_ANALYZER_PLAN.md](PIPELINE_ANALYZER_PLAN.md), status planned. For now: plan step 4 (pose refinement in
  training, R-120) then step 3 (second loop round with a pair check) on scan_009, as before.
- **Why:** the scan_009 recipe is hand-tuned to one recording and runs from hand-written scripts outside `run_v8.py`;
  it must work on textured and featureless recordings alike, and the processing time has to reach good numbers by
  the end of the project.
- **Evidence:** R-096 – R-100 (scan_009 chain and its checks); processing times in PIPELINE_ANALYZER_PLAN §4.
- **Rejected alternatives:** continuing scan_009-only fixes without a pipeline plan; starting the analyzer before
  steps 4 and 3 (Tayyab chose to finish them first).
- **By:** Muhammad Tayyab ("record plan for an eventual pipeline/analyzer, also we need to consider total processing
  time very much ... for now continue the step 4 and then 3 as we were", 2026-11-22).
- **Status:** Active.

## D-096 · 2026-11-23 · Tayyab's new run / decision numbers: R-120 – R-122 and D-095, a separate block from Umair's

- **Decision:** Tayyab's three runs of 2026-11-22 / 23, first numbered R-101, R-102, R-103 on the unpushed branch,
  become **R-120, R-121, R-122**; his decision D-082 (analyzer plan) becomes **D-095**; this decision is D-096. Umair's
  side keeps R-101 – R-104 and D-082 (D-091) and takes R-105 and up next (his notice of 2026-11-23). Tayyab's next runs
  continue at R-123, his next decisions at D-097, until the two sides agree on blocks; check every branch first (D-091).
- **Why:** after D-091 moved Umair's numbers past Tayyab's pushed ones (R-100, D-081), Tayyab's unpushed session had
  taken R-101 – R-103 and D-082 too. Umair's speed session takes R-105+ and may hold numbers not yet pushed, so the
  next free numbers on the remote (R-105, D-092) could clash again; a gap avoids it.
- **Evidence:** `docs/progress/archive/NOTICE_TAYYAB_2026-11-23.md`; highest numbers on every
  branch on 2026-11-23: R-104 / D-091 (`origin/master`, `origin/feature/run-times`, `origin/docs/tayyab-notice`).
- **Rejected alternatives:** R-105 – R-107 / D-092 (likely clash with Umair's session); waiting for Umair to assign.
- **By:** Muhammad Tayyab ("ok do whats best", 2026-11-23, after the agent recommended a separate block).
- **Status:** Active.

## D-097 · 2026-11-25 · Run Depth Anything 3 for the featureless test (outside the repo)

- **Decision:** test ByteDance's Depth Anything 3 (`depth_anything_3` 0.1.1 wheel from PyPI, Apache-2.0 code; model
  weights from Hugging Face, `depth-anything/DA3-LARGE`) on scan_009 chunks with `vggt_chunk.py --da3`, the same
  checks as VGGT in R-093. Installed outside the repo and outside `nerfstudio-env`: `C:/Users/tyb/.cache/buildscan/da3`
  (package) and `…/da3_deps` (einops, addict, omegaconf + antlr4 4.9.3, huggingface_hub 0.25.2, safetensors, with
  `pip --target --no-deps`); modules only its export helpers need (moviepy, pycolmap, evo) are replaced by empty
  stand-ins at import (`src/arcore3dgs/da3_loader.py`). Weight licences per model card (the largest DA3 models are
  CC BY-NC: fine for this research test; a shipped product needs a licence check).
- **Why:** VGGT could not place the blank-wall frames (R-093); DA3 reports better pose and geometry than VGGT and gives
  depth consistent across frames, which targets the detached splat layers (Metric3D priors disagree 7 – 15 % between
  frames). Literature search 2026-11-25 (LOG).
- **Rejected alternatives:** installing DA3 with all its dependencies into `nerfstudio-env` (xformers, open3d,
  gradio, moviepy: risk to the training environment); MapAnything first (kept as the second candidate).
- **By:** Muhammad Tayyab ("ok complete these", 2026-11-25, the list included the DA3 test with its download).
- **Status:** Active; the model choice is narrowed by D-098.

## D-098 · 2026-11-26 · Only models whose weights allow commercial use go into the pipeline

- **Decision:** the featureless work uses only models whose **weights** (not just code) are licensed for commercial
  use. Depth Anything 3: DA3-BASE / DA3-SMALL (Apache 2.0, any-view) and DA3Metric-Large (Apache 2.0, single image)
  are allowed; DA3-LARGE / DA3-GIANT (CC BY-NC 4.0, used in R-130) are research comparison only. Next candidate if
  they fall short: MapAnything's Apache-2.0 checkpoint (`facebook/map-anything-apache`, accepts known poses and
  intrinsics, so ARCore can be fed in). VGGT-1B-Commercial (Meta's own licence, gated, military use excluded) is
  possible but second choice. The licence of every model already in the pipeline (Metric3D first) is to be checked.
- **Why:** Tayyab: "these are not viable because our project has to be deployed". Training our own depth / pose model
  is not feasible (data and GPU: 8 GB RTX 3070); our own part is the combination with ARCore, the analyzer and the
  densify step.
- **Evidence:** model cards checked 2026-11-26 (DA3-BASE, DA3-SMALL `license: apache-2.0` in the downloaded
  README.md); web search for MapAnything, VGGT-1B-Commercial, MoGe-2 (MoGe code MIT, weights' licence not confirmed).
  **Metric3D** (`mono_prior.py`, `torch.hub.load("yvanyin/metric3d")`, the current depth priors of v9): code
  BSD-2-Clause, but the README marks it for non-commercial use and asks commercial users to contact the authors; no
  separate weights licence found. So the current pipeline already has this problem: replacing Metric3D is part of
  this work. First test: R-131.
- **Rejected alternatives:** keep DA3-LARGE (non-commercial; a public non-commercial FYP demo would be allowed, but
  the project is meant to be deployable); train a model from scratch (not feasible).
- **By:** Muhammad Tayyab ("ok but these are not viable because our project has to be deployed, can we build our own
  or do something with similar tools?", then "ok try", 2026-11-26).
- **Status:** Active.

## D-099 · 2026-11-27 · One automatic pipeline: `run_v8.py --auto`, the analyzer makes the per-recording choices

- **Decision:** the user path is `scripts/run_full.sh <recording> <tag> -- --auto` (video in, web bundle with
  splats, semantics and mesh out). `--auto` fixes the general recipe (frames without ARCore pose kept, retrieval
  pairs, fast-MVS init, planar prior, blur model, PGSR-lite, camera refinement in training) and adds two stages:
  `analyze` (`analyze_recording.py`: 5 s windows labelled textured / weak / featureless / hole, route) and `densify`
  (extra video frames in weak / featureless windows, R-128). Depth priors: DA3-BASE with the confidence cut-off
  (R-133, D-098) when the weights are present, else Metric3D. Every choice and its reason go to
  `gs_<tag>/auto.json`. No hand-picked time ranges anywhere. Recordings normal SfM cannot place (route "sensor
  path") are reported; the sensor-path camera chain (R-096) is not automated yet and comes next.
- **Why:** Tayyab (2026-11-26): "currently we are nitpicking on the dataset by manually selecting what to run in which
  parts of the video, i need this to be a generic pipeline or there to be an analyzer that can carry this out
  properly ... the end goal is the user inputs video -> gets web viewer output with splat and semantics and mesh".
- **Evidence:** R-128 (densify, +0.29 dB, +3.6 min), R-133 (DA3 + cut-off = best score, commercial-use model), R-120
  (`--pose_opt`), R-023 (recipe). Test bench: R-134 onwards.
- **Rejected alternatives:** a separate driver script (two places to keep in step with `run_v8.py`); automating the
  sensor-path chain first (assembled over ~20 runs, never run end to end; too large for one night, PIPELINE_ANALYZER_PLAN).
- **By:** Muhammad Tayyab (design proposed 2026-11-26, "ok continue and keep working over this night", 2026-11-27).
- **Status:** Active.

## D-100 · 2026-11-28 · Information security framework and usability review for the apps and the pipeline

- **Decision:** the project follows the security framework in [docs/SECURITY.md](../SECURITY.md) (assets, nine
  principles, data flow and trust boundaries, STRIDE threats, controls with their status, a PR checklist, a findings
  log) and the usability principles in [docs/HCI.md](../HCI.md) (Nielsen's heuristics, WCAG 2.2 AA, Material touch
  targets). First pass done on branch `feature/ux-security`: web viewer (load progress, recoverable errors, keyboard
  shortcuts + Controls panel, Esc, phone layout, focus / reduced motion / contrast; CSP and security headers; the
  sign-in page's untrue "256-bit encrypted" / "SOC 2 compliant" badges replaced by a true note), app (48 dp touch
  targets, labelled record button with a 1 s double-tap guard, actionable error messages, screen-reader fixes,
  network security config with HTTPS-only GitHub updates), pipeline (`weights_only=True` for VGGT weights).
- **Why:** Tayyab (2026-11-28): "look into refining the web viewer and the mobile app in terms of usability, ensure
  good HCI principles, also establish a decent framework of information security principles in our pipeline and
  apps". The review found the server reachable by anyone on the LAN with no authentication, a configurable SSH target
  and RunPod key behind an open `/config`, no web security headers, and false compliance claims on the sign-in page.
- **Evidence:** docs/SECURITY.md §5 and §7 (findings with file / line), docs/HCI.md §2 – §3; web checks in
  prototype/web-ui/STATUS.md (headless Chrome: policy enforced with no violation on three pages, phone layout).
  Not tested with users, a screen reader or a real phone; the app changes were not compiled on this PC at the time
  of writing.
- **Rejected alternatives:** changing the upload server now (Umair's area, and he works on it from 2026-11-30: the
  server items are findings S1 – S8 with proposed fixes, OD-20); real user accounts (W7, out of scope for the FYP
  prototype); a strict nonce-based CSP (needs middleware and dynamic rendering of every page; the current policy
  already blocks third-party scripts, framing and plugins).
- **By:** Muhammad Tayyab (asked for the framework and the review, 2026-11-28); contents written by his agent; the
  server controls are proposals for Umair (OD-20).
- **Status:** Active.

## D-092 · 2026-11-23 · Bundle adjustment on the CPU, global positioning on the GPU (Step 3.19 T1), after two checks
- **Decision:** the option to make the default is T1: `--GlobalMapper.ba_ceres_use_gpu 0` with the GPU COLMAP
  (`bs-colmap2`), i.e. global positioning on the GPU and bundle adjustment on the CPU. Before it is built in, two
  checks run: R-114 (T1 repeated, timing noise and accuracy again) and R-115 (downstream on T1's map: train, layout,
  fixtures, render score vs R-059 / R-101). The build itself (I2 in COMPLETION_PLAN 3.19) goes on a feature branch and
  is tested by Umair before any merge. T2 (skip fixed-rotation pass), T3 (2 BA rounds) and T4 (cuDSS CPU threads) are
  not adopted.
- **Why:** R-105: BA 620.6 s on the CPU vs 1,073.2 s on the GPU (`r061g6`), reconstruction 25.1 vs 37.2 min (R-059
  CPU 75.6 min); BA on the CPU is also the only way an 8 GB GPU runs it with GP on the GPU (BA needs < 0.65 GB VRAM).
- **Evidence:** R-105 – R-108, `dataset/r105/compare_scan6_t1t4.json`: every maximum (0.066 cm, 0.017°), size ratio
  and ARCore Sim3 inside the R-059-vs-`r061c6b` band; medians against c6b 2 µm and fx 0.003 px outside it (one-pair
  band). T2 BA 854.9 s, T3 914.9 s, T4 1,115.1 s (all on the GPU).
- **Rejected:** T2 / T3 / T4 (slower than T1 or no gain); keeping BA on the GPU (slower); adopting T1 from one run
  without a downstream check (offered, not chosen).
- **Limits:** one scan (#6); T1 + T2 together not tested; downstream not yet checked (R-115); RTX 3070 / RunPod not
  tested.
- **By:** Umair ("Okay than do that gpu + cpu", after the agent's three options with "T1 after a repeat and a
  downstream check" recommended; the agent read it as that option) · **Source:** session 2026-11-23 · **Status:**
  Active (default only once R-114 / R-115 pass and Umair has tested the build)
- **Update 2026-11-23 18:47 (agent, new evidence; the decision is Umair's):** R-114 (T1 repeated) took BA 1,251.5 s
  on the CPU, reconstruction 36.8 min, not R-105's 620.6 s / 25.1 min. R-105 had stopped BA after 2 of 3 rounds; per
  round, CPU and GPU BA take about the same time (R-114 entry). The check D-092 required did not pass on speed.
  **Status: under review**, waiting for Umair's answer.
- **Update 2026-11-30:** Umair: "No, keep BA as is" (agent recommended no, citing R-114). **Status: Rejected**
  (not built in; BA stays where the GPU COLMAP puts it). The 8 GB case is covered by the D-093 fallback (D-082).

## D-093 · 2026-11-23 · When global positioning runs out of GPU memory, rerun the map step on the CPU
- **Decision:** `sfm_colmap.py` (branch `feature/gpu-oom-fallback`, `b613bc6`): if `global_mapper` exits with a GPU
  out-of-memory error (`ALLOC_FAILED`, `out of memory`, `cudaErrorMemoryAllocation` in its log), keep the log as
  `global_mapper_gpu_failed.log`, write `gpu_fallback.json` (also into `report.json`) and rerun the map step with
  `--GlobalMapper.gp_use_gpu 0 --GlobalMapper.ba_ceres_use_gpu 0` (replacing those two options if given). Any other
  error fails as before; `--gpu_fallback 0` switches it off. With the CPU `bs-colmap` this never triggers.
- **Why:** R-109: scan #6 with 8.2 GB VRAM free (an RTX 3070's size) stops with `CUDSS_STATUS_ALLOC_FAILED`, no
  model and no CPU fallback; with the GPU COLMAP (D-082) every scan too large for the GPU would fail the pipeline.
- **Evidence:** R-109 (fails after ~1.5 min of GP, 3.4 min in all); unit test `tests/test_sfm_gpu_fallback.py`
  (fake COLMAP); real check R-116 (queued).
- **Rejected (for now):** predicting the VRAM need before starting and choosing GPU / fewer tracks / CPU up front
  (COMPLETION_PLAN I3): needs the T6 / T7 numbers and is Umair's choice; the fallback stays useful as the safety net
  under it.
- **Limits:** the failed GPU attempt costs ~2 min (rotation averaging, track establishment, first factorization) on
  scan #6; not tested on a real 8 GB card; the error text is matched, so a COLMAP / Ceres update with other wording
  would need the pattern updated.
- **By:** Umair (asked for the fix: "Fix this, please"); the approach (fallback on the error) was the agent's, to be
  confirmed by Umair when he tests the branch · **Source:** session 2026-11-23 · **Status:** Active on the branch, not
  merged (Umair tests before any merge)


## D-101 · 2026-11-30 · Scan #6 test copies deleted (exception to D-049)

- **Decision:** the work folders of 12 scan #6 test runs (r061c6b, r061g6, r105t1 – t4, r109v8, r111k4, r112k2, r113c,
  r114t1, r116fb) deleted; R-059 (`r1119b6`), R-101 (`r071g6`) and R-058 (`r1119`) kept.
- **Why:** disk 92 % full (37 GB free); 149 GB free afterwards. Databases were copies of R-059's.
- **Evidence kept:** logs, camera models and reports under 5 MB, and R-115's `splat.ply`, in
  `saved_models/2026-11-30_scan006_test_records/`. Not recoverable: the larger files.
- **Rejected:** archiving everything (no second disk offered).
- **By:** Umair ("delete the test copies of scan 6", 2026-11-30) · **Status:** Active

## D-082 · 2026-11-30 · GPU COLMAP (`bs-colmap2`) is the default on this PC, with the D-093 CPU fallback

- **Decision:** on this PC the pipeline runs COLMAP from `~/micromamba/envs/bs-colmap2/bin/colmap` (cuDSS GPU build,
  R-061) by default; when global positioning runs out of GPU memory, D-093 reruns the map step on the CPU. Other
  machines keep their COLMAP until tested. (Number reserved for this choice since 2026-11-19, D-091.)
- **Why:** R-101: scan #6 end to end 148.2 min vs R-059 183.8, SfM 50.4 vs 86.1 min, same layout, 11 fixtures and
  render score. R-116: the fallback works (GPU failed after 191.7 s, CPU rerun, model inside the CPU band).
- **Rejected:** staying on the CPU `bs-colmap` (slower); GPU without fallback (R-109: no model on 8.2 GB free).
- **Limits:** one scan (#6) end to end; not tested on the RTX 3070 or RunPod; the merged `--auto` pipeline has not run
  with it yet (R-149 will).
- **By:** Umair ("Yes, with fallback", agent recommended yes) · **Source:** session 2026-11-30 · **Status:** Active

## D-102 · 2026-11-30 · Website header: real counts from the listed scans, "BuildScan team" instead of the demo user

- **Decision:** the Projects header counts (sites, ready, processing, signed off) and the Dashboard tiles are computed
  from the projects the page lists; the user chip shows "BuildScan team" (there is no login, so no real user).
- **Why:** the header showed fixed demo numbers ("32 sites captured · 12 ready") and a demo person, which a visitor
  of the deployed site reads as real.
- **Rejected:** real counts with the demo user; leaving the demo header.
- **By:** Umair ("Real counts, team name", agent's recommendation) · **Source:** session 2026-11-30 · **Status:** Active

## D-103 · 2026-11-30 · Demo cards hidden on the deployed site, kept on local PCs

- **Decision:** the six demo projects without a real scan (Sector 4 MEP Room, Tower A, West Wing, Parking Garage,
  North Tower, East Wing) are not listed on the deployed site; on a PC that serves its own scans they stay. Nothing is
  removed from `mockData.ts`.
- **Why:** the deployed site shows only what it can open (Umair, 2026-11-19); their pictures were never committed
  (the 10 HTTP 400 thumbnails found 2026-11-30).
- **Rejected:** keeping them with a placeholder picture; removing them everywhere.
- **By:** Umair ("Hide on deployed site", agent's recommendation) · **Source:** session 2026-11-30 · **Status:** Active

## D-104 · 2026-11-30 · Scan #8 stays public

- **Decision:** both published copies of scan #8 (`r1116w9`, `r1119c`) stay in the R2 bucket and on the site,
  although a person is visible in the recording.
- **Rejected:** unpublishing both; deciding later.
- **By:** Umair ("Keep public"; the agent gave no recommendation) · **Source:** session 2026-11-30 · **Status:** Active

## D-105 · 2026-11-30 · Server recipe for new rooms: `--auto` if R-149 passes by Wednesday noon, otherwise v9 (settles OD-7, OD-16)

- **Decision:** the processing server runs the v9 pipeline (OD-7: yes). It uses `run_v8.py --auto` (D-099) for new
  rooms if R-149 (scan #6, `--auto`, GPU COLMAP) passes by 2026-12-02 12:00 against R-101 / R-059: room height,
  closed walls, fixtures, render score, time; otherwise the hand-set v9 recipe. Both stay selectable on the server.
- **Why:** `--auto` is kept on R-134 / R-136 / R-145 (OD-16) but has never run on this PC (R-148 stopped in matching).
- **Rejected:** v9 now with `--auto` only as an option; `--auto` now without R-149.
- **Limits:** R-149 compares a different keyframe selection (1,013 frames) with R-101; one room.
- **By:** Umair ("--auto if R-149 passes", agent's recommendation) · **Source:** session 2026-11-30 · **Status:**
  Active (choice of recipe pending R-149)

## D-106 · 2026-11-30 · Capture guidance for this submission: the "walk, don't spin" hint and the position count only

- **Decision:** of COMPLETION_PLAN 1.15 only the "walk, don't spin" hint and the position count are built before the
  feature freeze (2026-12-03 evening); mini-map and arrows go to future work. The change is under `android/`, so its
  merge releases a new app version.
- **Rejected:** nothing more from 1.15; the full 1.15 (risk for the freeze).
- **By:** Umair ("Hint + position count", agent's recommendation) · **Source:** session 2026-11-30 · **Status:** Superseded by D-107

## D-107 · 2026-11-30 · Capture guidance: full pathfinding in the app (supersedes D-106)

- **Decision:** the app guides the person while recording: where to walk next (along the walls), how to tilt the
  phone (up for the ceiling, down for the floor), and which parts of the room are still unrecorded or seen from too
  few directions; the "good / bad quality" banner is replaced by clearer feedback (what is wrong and what to do).
  Built on the existing CoverageMap (10 cm voxels, 8 x 2 view directions) and QualityMonitor.
- **Why:** recording sessions showed that walking along the walls while recording works better than standing in one
  place and turning, and the person cannot tell which areas are not yet recorded.
- **Rejected:** D-106 (hint and position count only).
- **Limits:** under `android/`, so its merge releases a new app version; this PC has no Android SDK, so it is built by
  CI and must be tested on the phone.
- **By:** Umair · **Source:** session 2026-11-30 · **Status:** Active

## D-108 · 2026-11-30 · Next session may push branches and open PRs, never merge

- **Decision:** the agent session started from docs/progress/NEXT_SESSION_PROMPT.md may push `feature/`, `fix/`,
  `docs/`, `ci/` branches and open PRs so CI builds the APK and runs the tests. It never merges, never pushes to or
  touches `master`, never force-pushes.
- **Rejected:** also merging when CI is green; local commits only.
- **By:** Umair (agent's recommendation) · **Source:** session 2026-11-30 · **Status:** Active for that session

## D-109 · 2026-11-30 · "Run it" for R-149

- **Decision:** Umair gives the "run it" for R-149 (scan #6, `run_v8.py --auto`, `BUILDSCAN_COLMAP` = bs-colmap2, a new
  tag, not `auto1`). The next session starts it when no other job uses the GPU, writes the TRAINING entry and the
  runs.tsv row first and keeps the PC quiet during SfM. Feeds D-105.
- **Rejected:** waiting for a further confirmation.
- **By:** Umair (agent's recommendation) · **Source:** session 2026-11-30 · **Status:** Active

## D-110 · 2026-11-30 · Dashboard demo panels: real data where we have it, otherwise hidden on the deployed site

- **Decision:** the Dashboard's demo content (status pills 98.7 % / 60 FPS / iPad Pro, "+2 this month", "Flagged
  issues 2", Recent Activity naming Ahmad Raza, Worker Status RTX 4090 68 %) shows real values where the site has
  them (scan count, dates, server status) and is hidden on the deployed site otherwise; local mode keeps it (D-103).
- **Rejected:** removing the panels everywhere; keeping them as they are.
- **By:** Umair (agent's recommendation) · **Source:** session 2026-11-30 · **Status:** Active

## D-111 · 2026-11-30 · Upload-server security: shared token, `/config` from the PC only, size limits (settles OD-20)

- **Decision:** implement docs/SECURITY.md S1 – S4: a shared upload token (server env var; a field in the app's Server
  tab; the app sends it on every request), `/config` writes only from the PC itself, a name check on `/reprocess`,
  upload size limits. Real user accounts on the web (W7) stay out of scope.
- **Why:** anyone on the same network can upload, cancel, reprocess and change the processing target / RunPod key
  (D-100).
- **Limits:** the app part ships in the same app release as D-107.
- **Rejected:** keeping the server open on the home network only.
- **By:** Umair (agent's recommendation) · **Source:** session 2026-11-30 · **Status:** Active

## D-112 · 2026-11-30 · At most 2 agents at a time

- **Decision:** an orchestrator session runs at most two subagents at the same time (the brief said "about 3"); a new
  one starts only when fewer than two run. The three started first in the 2026-11-30 night session finish as planned.
  Small git / CI / record steps are done by the orchestrator itself; pipeline and CI watchers are not agents.
- **Why:** Umair has to keep his usage limit in check.
- **Rejected:** three agents in parallel (NEXT_SESSION_PROMPT.md §1).
- **By:** Umair ("after these agents finish … limit it to 2 agents") · **Source:** session 2026-11-30 night · **Status:** Active

## D-113 · 2026-11-30 · Pathfinding (D-107): minimal core before the freeze, spin warning until the loop is closed, dots at 3 directions, scan #2 pose trace as test data

- **Decision:** from `docs/progress/PATHFINDING_PLAN.md` (§11 questions) only the **minimal core** is built before the
  feature freeze (floor grid, coverage % and "room done", spin warning, walk-next arrow, tilt hint, simple mini-map,
  quality card, summary card, JUnit tests + CI step); the "still missing" list before Stop, `guidance.csv` and the other
  nice-to-haves are future work. The spin warning shows only until the walk along the walls has closed the loop (the
  §7.8 360° turns stay allowed after that). The coverage dots turn green at ≥ 3 directions, the same rule as the %.
  A short camera-pose trace from scan #2 (text only, no images) may be committed as a unit-test fixture.
- **Why:** one phone test is possible before 2026-12-03; screen and % must agree; the protocol's middle turns are
  useful once the walls are done; a real walk tests the spin detector better than synthetic rooms.
- **Rejected:** always / never warn; dots at 4; core + "still missing" list; everything in the plan; synthetic tests only.
- **By:** Umair (all four as the agent recommended) · **Source:** session 2026-11-30 night · **Status:** Active

## D-114 · 2026-11-30 · Pathfinding planner as built: second spin rule, walk 0.8 m from the wall, "room done" at 65 %

- **Decision:** the spin warning has two rules: the plan's (> 90° in 3 s, < 0.3 m moved) and a slow one (> 75° in
  10 s, < 0.5 m moved). The walk target is 0.8 m from the wall (plan: 1.2 m) and "room done" needs 65 % coverage
  from ≥ 3 directions (plan: 75 %). All are initial values, to be tuned after Umair's phone test.
- **Why / evidence:** replaying recorded camera paths, the plan's rule never fired, not even on scan #2 (704° in 97 s
  inside ~1.1 × 1.3 m); with both rules it warns on 28 % of scan #2 (3 warnings), 0 % of scan #3, 7 % of scan #6 (4);
  the Java test on the scan #2 fixture gives the same. In a perfect synthetic box room a loop 1.0 m from the walls
  reaches only 57 % at ≥ 3 directions (0.5 m: 78 %). Real rooms will score lower. Not tested on a phone.
- **Rejected:** the plan's spin rule only; "room done" at 50 % or at 75 %.
- **By:** Umair (both as the agent recommended) · **Source:** session 2026-11-30 night, `feature/app-pathfinding`
  PATHFINDING_PLAN.md §12 · **Status:** Active

## D-115 · 2026-12-01 · Web bundles as `.sog` (SOG v2), palette error 3, no pruning beyond invisible splats; written by a `webc` stage

- **Decision:** the web viewer's per-label-group splat files are delivered as `.sog` written as **SOG v2**
  (PlayCanvas splat-transform, `--sog-version 2`), with `--sh-color-error 3` and 0 % significance pruning (only splats
  that no training view sees are dropped). Preset file: `src/splat_compress/v3_gpu/config.web.json` (option A of
  STATUS 7.10). Zaid also allowed the integration as a `webc` stage of `scripts/run_full.sh` (feature branch, nothing
  pushed; the files belong to Umair / Tayyab, who review it before it reaches `master`). `export_web.py` and its `.spz`
  stay as they are and remain the fallback.
- **Why:** against today's `.spz` bundles, whole-file matrix of R-157 (a), scans 003 / 006 / 007 / 008: 8.3 / 27.1 / 26.0 /
  33.7 MB against 10.7 / 38.7 / 36.7 / 47.4 MB (22 – 30 % smaller) and 3.5 – 7.8 dB higher PSNR against the original
  splat (43.7 / 39.5 / 37.5 / 40.2 dB against 35.9 / 34.4 / 34.0 / 34.8 dB). Pruning beyond the invisible splats costs
  more quality than the bytes it saves (R-154, R-156, R-157).
- **Evidence:** TRAINING R-152 – R-157 (compression loss against the original `splat.ply`, 20 held-out views per scan,
  one camera path per scan, lab GPU for the numbers, desktop headless Chrome on an Intel iGPU for the viewer; **not
  measured on a phone, not accuracy against photos**). Spark 2.3.1 renders SOG v3 (the splat-transform default)
  wrongly, hence v2 (R-155, R-157).
- **Rejected alternatives:** (B) error 5, 0 – 10 % pruning (smallest, 2.9 – 6.0 dB lower than A at 0 % pruning); (C) error 2 (+3 – 8 dB
  and +16 – 39 % bytes over B, R-157 (a)); (D) stay on `.spz` (34 – 39 % larger than B, 0.5 – 2.2 dB worse, but works in
  every Spark version); `.ksplat` (converter missing, not measured).
- **By:** Zaid Fareed (2026-12-01, chose option A and allowed the `webc` stage) · **Status:** Active. Settles OD-1 for the
  bundle format of the viewer (`.ksplat` stays unmeasured); the depth budget `bundle.budget` stays unset (no N mm chosen).

## D-120 · 2026-11-30 · `--auto` is the default recipe for new rooms (OD-16)

- **Decision:** a new recording is processed with `--auto` (D-099). `scripts/run_full.sh <dataset> <tag>` without
  run_v8 arguments now means `--auto`; explicit arguments still win, and a hand-set run resumed with `--from` without
  arguments is not changed.
- **Why:** the product is "the user inputs video -> gets web viewer output".
- **Evidence:** R-134 (bedroom), R-136 (tape room: 25.35 vs hand-set 25.51 dB on the same 49 frames, tape -1.86 %),
  R-145 (scan_009, with ALIKED). Cost against the hand recipe: that -0.16 dB and no tuning per room.
- **Not changed:** the server (`server/pipeline.py`) and `scripts/buildscan` are Umair's and still pass the hand-set
  v9 arguments: FINAL_PLAN M1.
- **Rejected alternatives:** keeping the hand recipe as the default.
- **By:** Muhammad Tayyab (2026-11-30: "all as recommended", answering the agent's table of OD-10, OD-16, OD-17,
  OD-18, OD-19 and OD-21).
- **Status:** Active.

## D-121 · 2026-11-30 · ALIKED matching only for weak-texture recordings (OD-17; licence part open)

- **Decision:** SIFT stays for textured recordings. ALIKED is for recordings normal SfM cannot place. Built as
  `run_v8.py --auto --weak_aliked`: when the analyzer picks the sensor route, SfM is repeated with ALIKED and the SIFT
  solution is kept in `work_<tag>_sfm_sift`. **Off by default.**
- **Why:** R-145 (scan_009) 25.68 vs 23.07 with SIFT; R-146 (textured) no gain, SfM 52.6 vs 28.4 min.
- **Why off:** the recommendation Tayyab accepted was "weak-texture recordings only, *if the licence is clear enough
  for you*". It is not stated for the weights (read 2026-11-30): ALIKED's repository is BSD-3-Clause and says only
  "The pretrained ALIKED models are provided in `models/`"; the files come from
  `github.com/colmap/colmap/releases/download/3.13.0/` (`aliked-n16rot.onnx`, `aliked-lightglue.onnx`, names and
  SHA-256 in COLMAP's binary), whose release notes name no origin or licence. D-098 therefore keeps it off until
  Tayyab says the licence is enough (OD-17).
- **Rejected alternatives:** ALIKED for every recording (R-146); ALIKED never.
- **By:** Muhammad Tayyab (2026-11-30: "all as recommended", answering the agent's table of OD-10, OD-16, OD-17,
  OD-18, OD-19 and OD-21).
- **Status:** Active (the default waits for OD-17).

## D-122 · 2026-11-30 · scan_009 in the final demo: R-145, without its room height (OD-18)

- **Decision:** the demo shows R-145 (`scan_009_057ed3beb4fc_auto4`). Its room height is not shown: no ceiling height,
  no wall heights and no wall areas (`--height_unknown` in `export_web.py` / `plan_export.py`; the viewer's layer panel
  writes "height unknown").
- **Why:** best scan_009 model (25.68 dB on 61 common frames, best hand-made 24.46); height 4.27 m is not trustworthy
  (floaters; no reliable ceiling).
- **Limits to say in the demo:** it used ALIKED (licence open, D-121); the outline is not closed; fixture heights above
  the floor are still shown and are unchecked.
- **Rejected alternatives:** R-133 (hand-made, lower score).
- **By:** Muhammad Tayyab (2026-11-30: "all as recommended", answering the agent's table of OD-10, OD-16, OD-17,
  OD-18, OD-19 and OD-21).
- **Status:** Active.

## D-123 · 2026-11-30 · Final report in LaTeX, chapters by proposal workflow (OD-19)

- **Decision:** `report/final-eval/BuildScan3D_Final_Report/` (LaTeX, mid report's template). Chapters are owned by
  proposal workflow: Umair capture and server (A), Tayyab reconstruction (B), Zaid semantics, compression and web
  delivery (B / C).
- **Why:** the draft exists in the same template as the mid report.
- **Rejected alternatives:** Word.
- **By:** Muhammad Tayyab (2026-11-30: "all as recommended", answering the agent's table of OD-10, OD-16, OD-17,
  OD-18, OD-19 and OD-21).
- **Status:** Active (Umair and Zaid to be told; they were away until 2026-11-30).

## D-124 · 2026-11-30 · CLIP stays for the demo, replaced before any deployment (OD-21)

- **Decision:** the fixture check keeps CLIP ViT-B/16 for the FYP demo; the report states the limit; it must be
  replaced before any deployment. An exception to D-098 for the demo only.
- **Why:** the model card puts "any deployed use case ... currently out of scope"; replacing it in the last week would
  need the fixture check tuned and scored again.
- **Rejected alternatives:** dropping the check (its effect would have to be measured); replacing it now.
- **By:** Muhammad Tayyab (2026-11-30: "all as recommended", answering the agent's table of OD-10, OD-16, OD-17,
  OD-18, OD-19 and OD-21).
- **Status:** Active.

## D-125 · 2026-11-30 · The photometric initialisation stays out of `--auto` for now (OD-10)

- **Decision:** `--auto` keeps the full fast-PatchMatch initialisation.
- **Why:** R-144: -7.1 min net but -0.22 dB (25.11 vs 25.33 aligned on the same 62 frames), one room, one run each;
  too little evidence to change the recipe days before the freeze. R-063 found equal quality on the older recipe.
- **Rejected alternatives:** adopting it. Still available as `--init_args=--photometric`.
- **By:** Muhammad Tayyab (2026-11-30: "all as recommended", answering the agent's table of OD-10, OD-16, OD-17,
  OD-18, OD-19 and OD-21).
- **Status:** Active ("for now").

## D-126 · 2026-12-01 · Everything merged into `master`; the better layout rule kept; the app held back

- **Decision:** `feature/integration` (Umair's #45 - #49, Zaid's `feat/splat-compress`, Tayyab's branches) goes into `master`. Of
  the layout versions, the one that does best on the nine models is kept: R-180's rule plus Umair's phantom-wall test applied
  after the merge step (R-184), instead of Umair's version as pushed (R-183) or none. `android/` stays at v0.3.10.
- **Why:** one tested code base before the freeze; R-183 / R-184. Any change under `android/` on `master` publishes an app release
  and those changes never ran on a phone.
- **Evidence:** TRAINING R-183 - R-185, [MERGE_NOTE_2026-12-01.md](MERGE_NOTE_2026-12-01.md).
- **Not decided here:** the server's recipe (D-105, OD-16: its default stays v9), ALIKED (OD-17), PR #50.
- **By:** Muhammad Tayyab ("keep whats better, and merge that to origin master and leave a note in some document", 2026-12-01). Which
  layout is better was the agent's reading of R-183 / R-184; holding the app was the agent's, as a precaution, told to Tayyab
  before the merge. Umair and Zaid were not asked by the agent. **Status:** Active.

## D-127 · 2026-12-01 · `report/` moved to `docs/report/`

- **Decision:** the evaluation material (`mid-eval/`, `final-eval/`) is under `docs/report/`; no `report/` folder at the repository
  root. The PDF and slides to hand in stay in `docs/final-submission/`. Changes the folder named in D-044 and CLAUDE.md section 3.
- **Why:** report material was in two places (root and `docs/`).
- **Evidence:** none needed; only moved with `git mv`, the contents of the frozen `mid-eval/` are unchanged. Older records and the mid
  report's files still say `report/...` (and `docs/report/` for the fix notes before 2026-11-06).
- **By:** Muhammad Tayyab ("move redundant report stuff into docs", 2026-12-01). The path in the shared part of CLAUDE.md was updated
  with it; Umair and Zaid have not confirmed that line yet. **Status:** Active.

## D-128 · 2026-12-01 · Robustness work before the freeze: edge cases, lighting, low texture (items 1 - 8)

- **Decision:** on `feature/robust-capture`: (1) check the recording before the run and stop only unusable ones, (2) a failed
  stage after the model no longer ends the run and the sensor path falls back to SfM, (3) tests with damaged recordings, (4) sizes
  marked unverified when the scale is doubtful, (5) low texture without ALIKED, (6) lighting test under simulated light,
  (7) recorded exposure in the blur model, (8) a full run of newRoomAttemptSadness. What has not passed by the freeze of
  2026-12-03 stays off by default (`--weak_sift`, `--enhance`, `--recorded_exposure` are off).
- **Why:** Tayyab: "we need to work on functional requirements so they are all met, lighting variation, low texture surfaces, and
  edge cases must be dealt with immediately".
- **Evidence:** TRAINING R-186 - R-190 (running on 2026-12-01). Item 5 is judged by the frames the gyroscope confirms, not by placed
  frames as first proposed: ALIKED on scan_009 places 85.1 % and 52.8 % are confirmed. (2026-12-01 22:05: this 1 s test is not
  enough either, R-191: a model can pass it with parts upside down.)
- **Not decided here:** ALIKED's licence (OD-17), the server's recipe (OD-16), whether the new options become defaults.
- **By:** Muhammad Tayyab ("start 1-8", 2026-12-01, on the agent's list). **Status:** Active.
## D-129 · 2026-12-02 · The viewer's level of detail stays opt-in (OD-22)

- **Decision:** `?lod=` stays off by default for everyone; the viewer behaves as before unless the page address asks for level
  of detail. A default that depends on the device is not built for now.
- **Why:** measuring under level of detail is less exact (R-166) and it has not been tried on a phone.
- **Evidence:** TRAINING R-166.
- **Rejected alternatives:** on for everyone; on by default only for phones and weak devices (needs a phone test and a way to
  recognise the device first).
- **By:** Zaid Fareed (2026-12-02).
- **Status:** Active; can be reopened after a phone test.

## D-130 · 2026-12-03 · `--auto` trains without camera refinement when SfM placed the recording (OD-23)

- **Decision:** `run_v8.py --auto` passes `--pose_opt` only on the sensor route (featureless recordings, R-120); on the normal SfM route training keeps the
  SfM cameras. `--pose_opt` forces it, `--no_pose_opt` switches it off everywhere.
- **Why:** held-out frames without moving the test cameras: newRoom 25.36 vs 24.55 dB (R-196, 54 of 62 frames better), bedroom 23.23 vs 21.80 (R-220, 56 of
  68); aligned scores equal; SSIM 0.834 vs 0.817 and 0.922 vs 0.882.
- **Rejected:** off everywhere (the sensor route was not tested without it); on everywhere (the old default).
- **Not verified:** one run per arm, no repeat; two rooms. The server passes its own hand-set recipe and is not affected.
- **By:** Muhammad Tayyab ("do whats best", 2026-12-03, on the agent's recommendation). **Status:** Active.

## D-131 · 2026-12-04 · FYP-1 final report: structure, budget, appendices, build place and claims (U1 - U12)

- **Decision:** Umair accepted every recommendation of `docs/report/final-eval/REPORT_PLAN.md` §2:
  U1 (a) keep the mid order and add two chapters, Implementation Details and User Manual; U2 (a) body about 100 pages plus
  generated appendices about 60; U3 (a) run catalogue and decision log generated from `runs.tsv` / DECISIONS.md;
  U4 (b) final build on Tayyab's 3070 PC, (a) a TeX env here as a backup (needs his OK before installing);
  U5 (a) mid-feedback e-mail confirmed by Umair with a screenshot; U6 (a) Umair lists the real supervisor meetings
  (undated ones say "date not recorded"); U7 (a) + (c) Claude Code is Core-assist L3 with a per-module list;
  U8 (a) AI-usage log generated from the records; U9 (a) Form 10 owner = the member whose module it is, due in FYP-2 week;
  U10 (a) `feature/web-auth` and `feature/app-pathfinding` described as built on a branch, not merged, not tested on a phone;
  U11 (a) headline models R-136 and R-196 (main room), R-199 and R-145 (featureless), raw PSNR next to aligned;
  U12 viewer screenshots use views without people (main room or scan #6).
- **Why:** it keeps the mid structure the committee asked for, adds what Form 5 scores, and keeps the report equal to the demo.
- **Evidence:** REPORT_PLAN.md §2, §3.2.
- **Rejected alternatives:** see the options in REPORT_PLAN.md §2.
- **By:** Umair (2026-12-04, "go with all the recommended stuff").
- **Status:** Active. (D-130 is taken on `feature/robust-capture`, so this entry uses D-131.)

## D-133 · 2026-12-04 · Subtract the stored gyro bias before every IMU check; rerun the Infinix scans

- **Decision:** `imu.extract_imu()` reads the gyro bias that ARCore's recording stores with each uncalibrated-gyro event (first value) and returns
  the gyro with it subtracted; the cache keeps the raw gyro (`g`) and the bias (`gb`). Every IMU consumer (camera_check, gyro_check, select_sharp,
  sensor_path, vi_path, scale_check_metric) gets the corrected gyro. The Infinix reruns (R-228b scan #6, R-229b scan #5, scan #8 again) run after it.
- **Why:** camera_check rejected every Infinix SfM solution (35 / 1023 on scan #7, 23 / 1012 on scan #8), which sent scan #8 down the sensor route
  (scale -71.8 %, R-227b). Cause: ARCore records the *uncalibrated* gyroscope; the Infinix bias is 2.6 deg/s and was never subtracted, so
  `gyro_check.check()` fitted a camera-IMU rotation 8 deg off.
- **Evidence:** `docs/progress/ARCORE_IMU_INVESTIGATION_2026-12-04.md` §2, §4; verified by the coordinator after the change (commit 79ccaf0): scan #7
  SfM camera_check **1009 / 1023** confirmed (was 35), gyro error 0.29 / 0.44 / 0.62 / 0.81 / 1.18 deg at 5 / 15 / 30 / 60 / 120 s. Realme: bias about
  0.1 deg/s, scan_014 SfM 1038 vs 1039 confirmed (investigation §4.2). Tests: `tests/test_imu_bias.py` + 43 existing IMU / camera_check / fallback tests pass.
- **Rejected:** estimating the bias inside `gyro_check.check()` before the rotation fit (would fix camera_check only, not the sensor chain);
  leaving it (every Infinix scan keeps failing camera_check).
- **Not verified:** scans #5, #6, #8 (no full SfM model yet: the reruns test it); whether older Infinix recordings (scans #1 - #3) carry the bias field.
- **By:** Muhammad Tayyab (2026-12-04, chose "Fix and rerun", the agent's recommendation). **Status:** Active.
- **Number:** was D-131 on this branch until 2026-12-23; `master`'s D-131 is the final report and D-132 is on `feature/demo-merge`. Commits and messages
  from before that date (`79ccaf0`, `03631d2`, `cfccec3`, `14a6591`) still say D-131.

## Open decisions (need the team; agents must not decide these)

| # | Question | Context |
|---|---|---|
| ~~OD-1~~ | ~~`.spz` (in the viewer now) or `.ksplat` (proposal, Zaid's `feat/splat-compress`)?~~ Settled for the web bundles by D-115 (Zaid, 2026-12-01: `.sog` v2); `.ksplat` first measured later the same day (R-164: larger than `.spz` and `.sog`) | `.spz` 148 → 12.5 MB; `.ksplat` v2-A 40 MB visually lossless, v1 18 MB with a small loss |
| OD-2 | Keep the FastAPI + thread server, or build the proposal's Redis / Node queue (FR4)? | Proposal CCP claim 5 ("beyond standard practice") cites the queue |
| ~~OD-3~~ | ~~When to merge `feature/semantics-mesh` into `master`?~~ | Settled by D-051 (2026-11-06) |
| OD-4 | Merge, keep or close `origin/feat/splat-compress` and `origin/exp/trainer-arkitscenes`? | Both by Zaid, unmerged |
| OD-5 | Re-implement any of the app overlay features reverted on 2026-10-23? | Notes in archive/TODO.md; the patch is lost |
| OD-6 | Should the v9 pipeline use the IMU fallback (the stated novelty)? | SfM now registers 1165/1166 frames on newRoom |
| ~~OD-7~~ | ~~Server / RunPod: wire in the v9/v10 pipeline?~~ Settled by D-105 (2026-11-30) for this PC's server; RunPod not decided. | The image's torch / CUDA base is settled by D-047 / D-048 (same versions, same script) 2026-11-30 survey (LOG): RunPod / remote SSH run the v3 steps (`server/runpod_client.py:314`), the image has no v9 parts; options (a) port to v9, (b) keep v3 *(agent's recommendation for the freeze)*, (c) hide the remote modes; Umair to decide |
| OD-8 | Archive (never delete, D-049) `train_fixed2_backup.py`, `train_v3_backup.py`, the old `run_*.bat`, `scratch/`, `ViewerHUD.tsx`? Into which folder? | Owners must agree |
| OD-9 | Update README / AGENTS.md content that no longer matches (MEP layers, ~75 min, `structure.py`)? | Facts changed by D-023, D-024, D-033 |
| OD-10 | **Decided 2026-11-30: D-125.** Adopt the fast recipe (normal SfM + `--init_args=--photometric` + the `geo_splatfacto.py` speed-ups) as the default? | Same quality on newRoom's SfM (TRAINING R-062, R-063); ~67 min instead of 96 end to end (estimate from measured stages); 48.8 min on the new room (R-066). The SfM shortcut was rejected (R-065). Recommended: yes. Tayyab to decide |
| OD-11 | SfM on hard captures: keep GLOMAP (`global_mapper`, ~9 min) and add a scale check that falls back to the incremental `mapper` (25 min on 842 frames, R-067) when part of the model is shrunken; or switch to the incremental mapper always; or keep GLOMAP and only warn? | GLOMAP shrank ~175 frames of the lecture hall into a "mini room" (TRAINING R-066, R-067); incremental mapper gave a correct but partial model (R-068); on newRoom GLOMAP is fine (scale check: 0 shrunken frames). Recommended: check + fallback. Tayyab to decide |
| ~~OD-12~~ | ~~How to merge `origin/master` (Tayyab's PR #7) with Umair's Step 4 branches: run IDs R-032 … R-040 given to different runs on both sides~~ | IDs settled by **D-079** (2026-11-19, Umair: Tayyab's nine renumbered R-062 – R-070; D-069 did not clash after all: master has no D-069). Still open: `layout.py` now runs Tayyab's ceiling candidates (`d052301`, `--above_frac`) first and the D-072 wall-top rule after them; re-run the four R-057 rooms to check the heights (not done, GPU busy with R-061) |
| ~~OD-13~~ | ~~Step 4 defaults from 2026-11-19 (issues #8 – #18)~~ | Settled by D-075 (2026-11-19, Umair: all options on) |
| ~~OD-14~~ | Closed 2026-11-18 by D-080 (Tayyab): option 1, then continue | — |
| OD-15 | scan_009 / captures where SfM fails: (a) add the sensor-path recipe (`gyro_loop_bias.py` → `rot_sfm.py --bg_json --max_dt 300` → `prior_ba.py`) as a pipeline option used when the SfM scale check fails; (b) keep it as a manual experiment; (c) drop it and re-record such rooms. Also: which scan_009 model to show (`scan-009-gyro` R-047 or `scan-009-loop` R-071)? | R-071: loop closed, 680 frames, scale check ok, training-view PSNR ≈ R-047 (370 frames), scale ~2× off; R-072: position error 72 → 31 cm median on newRoom, still far worse than normal SfM. Recommended: (a) as an opt-in fallback, with the scale shown as unknown; show R-071. 2026-11-22 (R-096): with the loops closed (`loop_path.py` + `prior_ba.py --pair_priors`) the recipe gains +0.96 dB aligned on scan_009's held-out frames; if (a), the loop step belongs in it. Show R-099 (R-096's recipe on all frames). Tayyab to decide |
| ~~OD-20~~ | ~~Upload-server security (docs/SECURITY.md S1 – S4, A8): shared upload token, `/config` only from the PC itself, name check on `/reprocess`, upload size limits? Real user accounts on the web (W7)?~~ Settled by D-111 (2026-11-30) | Found 2026-11-28 (D-100): anyone on the same network can upload, cancel, reprocess and change the processing target / RunPod key. Umair's area; the token needs a field in the app's Server tab |
| OD-16 | **Two answers, to be settled by Tayyab and Umair:** D-120 (Tayyab: `--auto` is the default of `run_full.sh`) and D-105 (Umair: the server uses `--auto` only if the scan #6 run passes by 2026-12-02 12:00, otherwise v9; R-158 was inconclusive). Make `--auto` (D-099) the recipe for every new room and for the server (OD-7)? | R-134 bedroom end to end, kept; R-136 tape room: 25.35 vs hand-set v9 25.51 dB on the same 49 frames, tape -1.86 %, 106 min; R-145 scan_009 with ALIKED: 25.68 vs best hand-made 24.46 (2026-11-28) |
| OD-17 | **Scope decided 2026-11-30: D-121 (weak-texture only). Still open: is the licence of the ALIKED weights clear enough (D-098) to switch `--weak_aliked` on by default?** ALIKED matches (`--sfm_args "--feature aliked"`) for sensor-route recordings, or for every recording? | R-145: scan_009 25.68 vs 23.07 with SIFT (R-135) and 24.46 best hand-made; SfM 20.5 vs 3.9 min; `--track_dirs` rejected (R-140). **Textured room (R-146, 2026-11-28):** newRoomAttemptSadness 25.24 vs SIFT 25.33 aligned on the same 62 frames, same room size (end walls about 6.56 vs 6.575 m), SfM 52.6 vs 28.4 min (extraction 25.2 vs 0.6, matching 18.4 vs 1.0, mapper 5.8 vs 21.4 min). Agent's recommendation: ALIKED only on the sensor route / weak-texture recordings; SIFT on textured ones (no gain, slower). **Licences read 2026-11-30:** LightGlue code and weights Apache-2.0; ALIKED repository BSD-3-Clause, no separate statement on its weights; the exact ONNX files COLMAP downloads were not traced. Enough for D-098? Tayyab's call |
| OD-21 | **Decided 2026-11-30: D-124.** CLIP (`openai/clip-vit-base-patch16`, fixture check; D-098): keep, replace or drop? | Model card read 2026-11-30: "Any deployed use case of the model - whether commercial or not - is currently out of scope"; no licence field on the page. Grounding DINO tiny and SAM ViT-B: Apache-2.0 on their cards. Agent's recommendation: keep for the FYP demo and state it as a limit; replace before any deployment |
| OD-23 | **Decided 2026-12-03: D-130.** Should `--auto` train without camera refinement (`--pose_opt`) when normal SfM placed the recording? | R-196: +0.81 dB raw, +0.11 aligned, SSIM 0.834 vs 0.817 on newRoom (one run, one room); R-120 chose it on scan_009 with the sensor chain. R-220 (bedroom): +1.43 dB raw (23.23 vs 21.80, 56 of 68 frames better), aligned equal, SSIM 0.922 vs 0.882. Agent's recommendation: yes for the normal route, keep it for the sensor route; confirm on the bedroom first |
| OD-18 | **Decided 2026-11-30: D-122.** Which scan_009 model goes into the final demo? | R-145 (automatic, ALIKED, 25.68 on 61 common frames, bundle `scan_009_057ed3beb4fc_auto4`) is now above R-133 (24.47); its room height is not trustworthy |
| OD-19 | **Decided 2026-11-30: D-123.** Final report format and ownership of the chapters (LaTeX draft started in `report/final-eval/`, copy of the mid report) | FINAL_PLAN.md section 2 suggests owners by proposal workflow |
| OD-24 | **New 2026-12-03.** Should `--auto` train the viewing model without PGSR-lite (`--no_pgsr`)? | R-225 / R-231: the mess Tayyab saw (needles, clouds, strings) comes from PGSR; without it newRoom returns to v9_e2e's level at -0.18 dB raw. PGSR was kept for the mesh (P&S 4.17): R-234 measures the mesh without it, R-233 the bedroom. Options: (a) no PGSR; (b) no PGSR for the splat + a PGSR training only for the mesh (+30 min); (c) keep. **Agent's recommendation (2026-12-03, after R-233 / R-234): (a)**: the bedroom loses nothing without PGSR (R-233: raw 23.28 vs 23.23), newRoom -0.18 dB (R-231), and the mesh from expected depth is as flat (R-234); with (a), `run_full.sh` must pass `--depth expected` to mesh.py. Not yet tested on a scan through the full pipeline. Tayyab decides |
| OD-22 | **Decided 2026-12-02: D-129 (stays opt-in).** Viewer level of detail (FR9 / NFR5), measured in R-166 on `feature/viewer-lod` (not merged): should `?lod=auto` become the viewer's default? (a) keep it off for everyone, the viewer is unchanged; (b) on only for phones and other weak devices (it needs a way to know: coarse pointer / device memory / a first-seconds frame test), off on desktops, with a switch in the Controls panel; (c) on for everyone. | On an Intel Iris Xe GPU the 2.5 M and 1.8 M-splat scans drag at 33 ms without it and at 16.7 ms with it (p95 67 - 83 → 33 ms), at 34 - 36 dB against the full model; load grows from 2 s to 9 s on those scans; scans under 1 M splats run at 60 FPS without it and are left alone. Measuring under it is slightly less exact (0 - 9 cm on 10 of 12 pairs, 2 pairs missed) and Spark 2.3.1 cannot draw full detail on demand. Not tested on a phone. Recommended: (b), after one phone test (the 2 December test day). Zaid and Tayyab to decide |
