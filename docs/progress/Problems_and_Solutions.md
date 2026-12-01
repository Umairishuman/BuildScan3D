# BuildScan3D: Problems Encountered and Solutions

This log covers the ARCore → metric 3D Gaussian Splatting pipeline, developed and tested on the `roomAttemptSadness` capture (166 s handheld video, 1920×1080, about 30 fps). Each entry records the symptom, the root cause, how the cause was confirmed, the fix and the measured result. Code lives in `src/arcore3dgs/` unless stated otherwise.

---

## 1. Data alignment and coordinate systems

### 1.1 No evidence that the IMU/pose data matched the video
- **Symptom:** There was no way to tell whether `poses.csv` lined up with the video frames.
- **Investigation:** We compared camera rotation speed from the poses with image motion measured from the video (phase correlation between consecutive frames), and scanned over time offsets.
- **Finding:**
  - The two signals correlate at r ≈ 0.76–0.79 when the offset is about 0.00 s (±0.05 s).
  - So pose timestamps (ARCore `frame.getTimestamp()`) match video PTS to within about one frame.
- **Result:** The sync was fine. The earlier "MediaRecorder lag" theory was wrong, because the ARCore Recording API writes video and poses from the same frames.

### 1.2 Ghosting / duplicated geometry caused by frame-index matching
- **Symptom:** Room geometry was smeared into duplicated, overlapping copies.
- **Root cause:** `fusion_pipeline.py` paired video frame *k* with pose row *k*.
  - Poses are only logged while ARCore is `TRACKING`, so `poses.csv` has gaps of up to 0.44 s, 25 out-of-order or duplicate timestamps, and 62 fewer rows than the video has frames.
  - The index error grew from about −0.5 s at the start to about +2 s (58 frames) by the end.
  - A constant `POSE_OFFSET` cannot fix error that grows over time.
- **Fix:**
  - Read each frame's PTS with ffprobe.
  - Sort and de-duplicate the poses.
  - Interpolate the pose at each frame's timestamp (linear for position, slerp for rotation).
  - Skip frames that fall inside tracking gaps longer than 0.12 s.
- **Result:** Pose-to-motion correlation rose from 0.17–0.23 with index matching to 0.76–0.79.

### 1.3 Video appeared rotated 90°; unclear which frame the poses refer to
- **Symptom:** The video plays rotated 90° anticlockwise. It was unclear whether geometry should use the rotated or the raw image.
- **Finding:**
  - The video is stored in the sensor's native landscape orientation.
  - `camera.getPose()` refers to that same landscape camera frame, in OpenGL axes (x right, y up, looking along −z).
  - The motion correlation confirmed it: image-x motion follows camera-Y rotation and image-y follows camera-X, both with positive sign, and the cross terms are about 0.
- **Fix:** Do all geometry on the raw landscape image. Rotate only for display.

---

## 2. Depth estimation

### 2.1 Metric3D output was not metric
- **Symptom:** Depth scale was wrong.
- **Root cause:**
  - The torch-hub Metric3D model ignores the `intrinsic` argument the scripts passed in.
  - It returns depth for a canonical camera with focal length 1000 px.
  - The official recipe has three steps the scripts skipped: resize the image to fit 616×1064 and pad it, then multiply the output by `fx × resize_scale / 1000`.
- **Fix:** Implemented the full official preprocessing and the de-canonical rescaling (`prepare.py`).

### 2.2 VRAM overflow at native resolution
- **Symptom:** Metric3D ViT-Large at 1080p spilled out of the RTX 3070's 8 GB into system RAM and ran very slowly.
- **Fix:** This is solved by 2.1. The model's fixed 616×1064 input keeps memory bounded, and the depth is upsampled afterwards.

### 2.3 "Painting broken into pieces": per-frame scale inconsistency
- **Symptom:** Each view lined up from its own camera, but surfaces sat at different depths across views.
- **Root cause:**
  - Monocular depth is predicted independently for every frame.
  - Against ARCore's metric feature points, the per-frame scale varied from 0.85× to 1.50× (5th–95th percentile).
  - That is about ±25% disagreement between views of the same wall.
- **Fix (`align_fuse.py`):**
  - Rescale each frame's depth to the ARCore points visible in it, with outlier rejection and temporal smoothing.
  - Fuse all frames into one TSDF volume.
  - Ray-cast the fused mesh back into every camera, so the depth supervision is consistent across views by construction.
- **Result:** Per-frame depth agrees with the fused surface to within 5.3% (median), and rendered depth matches it to within 2.1% on held-out views.

---

## 3. Camera poses

### 3.1 ARCore pose error blurred fine texture
- **Symptom:** Fine patterns (bedsheet, wall art) were smeared even when the overall geometry was right.
- **Investigation:**
  - SIFT tracks were matched across keyframes and triangulated with the raw ARCore poses.
  - Median reprojection error was 2.32 px (p90 5.41 px) at full resolution.
  - Pose jitter was small (under 3 mm locally), so the error came from slow drift.
- **Fix (`ba.py`):** Bundle adjustment of all keyframe poses and 3D points, as PocketGS does. ARCore enters as priors:
  - tight on frame-to-frame relative motion, which keeps metric scale;
  - weak on absolute pose, which fixes the overall position and orientation of the solution while allowing drift correction.
- **Result:**
  - Reprojection error fell to 0.61 px median (p90 1.50 px).
  - Trajectory length is 0.998× ARCore's, so metric scale is preserved.
  - Corrections were 1–5 cm and about 1°, varying over time with a mean rotation under 0.1°. That rules out a systematic intrinsics error.

### 3.2 Bundle adjustment solver problems
| Problem | Cause | Fix |
|---|---|---|
| scipy `least_squares` ran 15+ min without finishing one round | A generic sparse solver doesn't exploit BA structure | Custom Levenberg–Marquardt with the Schur complement (points eliminated as 3×3 blocks, dense 3402×3402 camera system) |
| Schur product still took minutes | CPU sparse product cost grows with track length squared; some tracks span hundreds of frames | Accumulate the Schur complement on the GPU in dense chunks of points |
| Every LM step returned NaN | The rotation exponential map takes `sqrt(θ²)`, whose derivative is infinite at θ = 0, and all cameras start at the identity | Clamp θ² before the square root; reject non-finite steps |
| vmap crash | In-place writes inside `torch.func.vmap` | Build the skew matrix out of place (`torch.stack`) |
| Matching took 4 min on every rerun | Features were recomputed each time | Cache tracks in `ba_tracks.npz` |

Final BA runtime is about 2 minutes, plus a one-time 4 minutes for features.

---

## 4. Multi-view geometry

### 4.1 Wavy, lumpy walls from monocular depth
- **Fix (`mvs.py`):** GPU plane-sweep multi-view stereo:
  - 5 source views per frame, chosen from BA covisibility;
  - 64 depth hypotheses per pixel within ±35–55% of the Metric3D depth;
  - 7×7 NCC cost, using the best 3 of 5 sources;
  - a geometric consistency check (forward-backward reprojection under 1 px and depth error under 1%, in at least 2 views).
- **Limitation found:** Only about 11% of pixels per frame are measured, because the room has a lot of plain wall.
- **Mitigation:**
  - Fill the rest with Metric3D corrected by a smooth quadratic field (in log-depth) fitted to the measured pixels.
  - This corrects Metric3D's tilt and bending as well as its scale.
  - Its error against MVS dropped from 2.4% (single scale factor) to 1.1%.

### 4.2 Floating copies of the curtain and cupboard above the bed
- **Symptom:** After the MVS run, pieces of curtain and cupboard floated in the air above the bed.
- **Wrong first diagnosis:**
  - 98.6% of splats lie within 10 cm of the fused surface, so the floaters were first blamed on real objects seen against the uncaptured ceiling.
  - That was wrong: bad frames had baked the ghost copies into the fused surface itself.
- **Investigation (`consistency.py`):**
  - Free-space test: project each frame's depth into neighbouring cameras and count points that land in front of what those cameras saw through.
  - The worst frames contradicted 50–99% of what neighbouring cameras saw, and had 0% MVS-measured depth.
  - Example: frame 1282 looks across the bed at the curtain. Metric3D placed the curtain at about 1.2 m, too close, so its copy landed above the bed. That frame was also motion-blurred and had only 32 BA observations.
- **Fix: two-pass fusion (`align_fuse.py`):**
  1. Fuse only the 419 frames that have at least 3% MVS-measured depth into a trusted surface.
  2. Fit every other frame's depth to that surface with the same smooth correction (148 frames re-anchored).
  3. Drop frames that still disagree by more than 5% from fusion (85 frames). They still contribute colour in training.
- **Result:**
  - Fused room height dropped from 5.5 m to 3.9 m, which is realistic.
  - Per-frame depth agrees with the fused surface to within 2.2% (median).
  - Retraining on the cleaned surface is still pending (see `TODO.md`).

---

### 4.3 A second capture of the same room came out worse (roomAttemptSadness2)
- **Symptom:** Following the new filming checklist (ceiling and floor sweeps, walls at two heights) produced blurrier, messier results than the first capture.
- **Investigation:** Per-keyframe comparison of the two captures, then the dropped (inconsistent) frames correlated against texture, sharpness, IQA level, time since tracking loss and viewing direction.
- **Finding:**
  - The new footage had much more blank surface: 49% flat pixels vs 38%; stereo measured 5% of pixels vs 9.5%; fusion dropped 28% of keyframes vs 15%.
  - Inconsistency followed viewing direction: floor/down 11–23%, level 40%, up 50%, ceiling 94%. The walls and ceiling are plain white.
  - It also followed tracking loss: all 4 losses (233–292 s) happened while looking up; 91% of keyframes within 2 s after a loss were inconsistent, and ARCore's pose jumped 21–115 cm across the gaps.
  - Blur and the live IQA level did *not* predict it (drop rate 24–30% at every level).
- **Fix:**
  - `prepare.py --settle` / `filter_frames.py`: skip frames within 3 s after a tracking loss (read from `tracking.csv`).
  - `ba.py`: no frame-to-frame motion prior across a tracking gap, so ARCore's relocalisation jump isn't baked into the poses.
  - `mvs.py`: ARCore depth anchoring on by default (it agrees with stereo within 2.7%).
  - `train.py`: training steps scale with the number of frames (the second capture had 40% more frames on the same 7k-step budget).
  - App: new "too plain / low texture" IQA warning, calibrated on this capture to fire before tracking is lost.
  - Capture guidance: in plain rooms, keep an edge, corner or object in view when sweeping walls/ceiling.
- **Lesson:** Coverage advice has to account for texture. A blank ceiling adds frames that hurt rather than help, unless the reconstruction has a planar prior for it.

### 4.4 The baseline itself underfits ("cotton" texture): wrong depth supervision target
- **Symptom:** Blurry, cotton-like, messy renders in both rooms; ARCore depth made no visible difference.
- **Investigation (`diagnose.py`, render only):** colour-fit PSNR on the model's *own training views* was only 21–22 dB (healthy 3DGS: ~28–35 dB); render sharpness was 4–11% of the photo's; ~48% of splats were near-transparent. Train ≈ test, so the trainer underfits.
- **Root cause:**
  - The depth loss uses the fused TSDF mesh rendered into each view as its target.
  - Fusion carves away thin/foreground objects that other views see through (e.g. a mesh chair back is measured by MVS but absent from the target).
  - Where stereo measured the true depth, the target was off by >5% on ~30% of pixels and lay *behind* the real surface ~25% of the time.
  - The depth loss then drags those splats onto the wall/floor behind them, fighting the photometric loss; the 10 cm post-prune deletes the remainder.
- **Planned fix:** supervise with per-frame depth weighted by the MVS mask, keep the fused mesh for initialisation only, weaken/shorten the depth loss, drop the mesh-distance prune, train the last phase at full resolution; verify with `diagnose.py` (train-view PSNR > 27 dB) before re-adding ARCore depth.
- **Lesson:** a geometrically "clean" fused surface is not automatically a good per-pixel training target; check that the model can fit its training views before judging extra inputs.
- **Result after the fix (`gs_fixed2`):** training-view PSNR 21.36 → 23.60 dB; visibly sharper. Further experiments:
  - Overfit tests: 20 frames fit at 31.15 dB, 100 frames at 26.81 dB (15 steps/frame) / 28.15 dB (30 steps/frame) → the trainer works; the whole room is limited by **capacity** (one 3.2M-splat budget on 8 GB VRAM), and the sharpest frames fit worst.
  - Per-frame fit was uniform except the last 30 s after the tracking losses (14 dB) → automatic outlier-frame rejection (dropped 16 frames, 13 from that tail).
  - MCMC densification was unstable with this setup (photo error rose to 0.16–0.23) and overflowed VRAM at 3.5M splats; default densification kept.
  - Trainer memory: images/depths moved to pinned RAM (VRAM 7.4 GB → ~4.5 GB), splat cap, SH degree 2.
  - Learned pose corrections were not exported, so evaluation rendered at slightly wrong poses → now saved to `frames_refined.json`.
  - Next: block-wise training to raise the effective splat budget.

### 4.5 Our trainer produced degenerate, half-transparent splats (worse than plain splatfacto)
- **Symptom:** Even after 4.4, `gs_fixed2` looked worse ("cotton", hazy, messy) than the very first Nerfstudio splatfacto runs.
- **Investigation (no training; details in `docs/Training_Analysis.md`):**
  - Re-read PocketGS, VIGS-SLAM and the original 3DGS paper for their initialisation, losses and schedules.
  - Compared splat-shape statistics of every model we have trained:

    | | Splatfacto (earlier) | Ours (all versions) |
    |---|---|---|
    | Thickness ÷ width, median | 0.13–0.25 | 0.000 |
    | Splats thinner than 1% of width | 2–12% | 77–100% |
    | Opacity < 0.1 | 11–19% | 48–51% |
    | Opacity > 0.9 | 33–55% | 12–17% |
    | Typical width | ~7 mm | 13–15 mm |

  - Checked initialisation accuracy against bundle-adjustment points (≥ 3 views, 0.6 px): 19–26% lie more than 5 cm from the TSDF mesh used for initialisation.
- **Root causes:**
  1. **Flattening regulariser × Adam.** On a face-on disc the photometric gradient on the thin axis is ~0, so the regulariser is the only gradient there. Adam rescales it to full step size, driving every splat to zero thickness. PocketGS: normals "only for initialization, never as training constraints"; VIGS-SLAM uses the opposite (anti-elongation) term.
  2. **Anti-aliased rasterisation × zero-thickness splats.** gsplat's opacity compensation scales opacity by how much screen area the splat covers; a zero-thickness splat covers almost none, so its opacity collapses and the optimiser piles on semi-transparent sheets.
  3. **Initialisation from a single-image-depth surface** (TSDF mesh) instead of triangulated / multi-view-measured points; the ~110k BA points were never used.
  4. **Depth loss including single-image fill**, which none of the image-only methods use; metric scale already comes from the BA poses.
  5. **Joint pose refinement after BA**: poses drifted up to 73 mm to absorb other errors.
  6. Initial opacity 0.5 instead of 0.1.
- **Fix (implemented next, see below):**
  - Initialisation from BA triangulated points + MVS-measured points only, voxel-balanced, PocketGS-style discs (normals from 16-NN, width from 3-NN, thickness 0.2 × width), opacity 0.1.
  - No flattening / needle terms; depth loss off by default; classic rasterisation; poses fixed after BA.
  - Standard 3DGS schedule (densify until 50% of steps, opacity reset every 3000, 30 steps per frame).
  - Sanity baseline: Nerfstudio splatfacto trained on the same poses and initial points.
- **Acceptance:** `diagnose.py` train-view PSNR > 27 dB, thickness/width median > 0.05, < 25% of splats with opacity < 0.1.
- **Result (2026-10-10):**

| `diagnose.py`, roomAttemptSadness2 | Old baseline | `gs_fixed2` | Our trainer, new recipe (`gs_v4`) | **Splatfacto on our inputs** |
|---|---|---|---|---|
| Training views, colour-fit PSNR | 21.36 dB | 22.16 dB | 26.06 dB | **28.08 dB** |
| Held-out views, colour-fit PSNR | 21.48 dB | 21.65 dB | 24.70 dB | **27.81 dB** |
| Render/photo sharpness ratio | 0.04 | 0.07 | 0.36 | **0.49** |
| Splat thickness ÷ width | 0.000 | 0.000 | 0.08 | **0.11** |
| Opacity < 0.1 / > 0.9 | 48% / 12% | 48% / 17% | 59% / 15% | **21% / 55%** |

  - New measured-only initialisation (`make_init.py`): 662k points (BA points in ≥ 3 views + MVS-measured pixels, 1 cm voxels, room-box filter); realistic extent 5.2 × 3.2 × 4.4 m.
  - Our trainer with the plain recipe improved a lot (100-frame benchmark 26.81 → 28.03 dB).
  - Nerfstudio splatfacto trained on exactly the same BA poses and initial points (`export_nerfstudio.py`) is better still, and meets every acceptance criterion.
  - **Decision:** our pipeline does the phone-specific preprocessing (sync, tracking-loss filtering, metric BA, MVS, measured initialisation); splatfacto does the training. `run_arcore3dgs.bat` now does this by default. `train.py` remains for experiments.
- **Lesson:** every "physically motivated" extra term (flatness, depth, pose refinement) needs an ablation against the plain recipe. Here, all of them together made the result worse than doing nothing.

### 4.6 The best model still "looked like a mess" in the viewer
- **Symptom:** The splatfacto model (held-out PSNR 27.8 dB) looked smeared and full of streaks in the viewer, especially at the edges of the screen and near the ceiling.
- **Investigation:** Rendered off-path viewpoints three ways: the viewer's settings, a phone-like field of view with a near clip, and a floater-pruned model.
- **Findings:**
  - **Field of view (main cause).** The viewer used a 75° vertical FOV (~113° horizontal in a 2:1 window), while the phone frames cover ~63° × 38°. The edges of the screen showed directions and distances never filmed, where any 3DGS smears; free movement also put the virtual camera inside near floaters. At 45° with a 15 cm near clip the same model is clean.
  - **Floater pruning (`clean_splats.py`).** Measured-depth evidence removes 1.4% of splats for −0.3 dB and no visible change. Adding filled (ARCore/Metric3D) depth as evidence removed 9.8% but deleted real surfaces (held-out 27.8 → 22.4 dB). Pruning is not used by default; filled-depth evidence is off.
  - **Coverage (remaining limit).** Upward views of the ceiling / wardrobe top stay poor in every variant: plain, barely filmed areas.
- **Fix:** Viewer defaults to a 45° FOV and 15 cm near clip, with sliders to adjust both.
- **Lesson:** Judge a splat model at camera settings close to the capture before blaming the reconstruction.

### 4.7 Sharp near the camera path, incoherent away from it: copying PocketGS's workflow
- **Symptom:** The splatfacto model scored best on held-out frames (27.8 dB) but still looked like a mess when navigating; an earlier, blurrier model (`gs`) looked more coherent. PocketGS gets clean results from phone video in minutes.
- **Investigation:** Rendered all six room-2 models at the same off-path viewpoints (45° FOV, 15 cm near clip).
- **Finding: a trade-off.**
  - Photometric-only training (splatfacto, `gs_v4`) is sharpest near recorded viewpoints, but only textured spots were initialised, so walls and empty space are free for the optimiser to fill with floaters.
  - The early depth-supervised model was blurry (degenerate splats, wrong prior) but its geometry was held in place, so it stayed coherent off-path.
  - PocketGS gets both: a **dense, multi-view-consistent, spatially balanced prior** (walls included) plus a **short** optimisation that stays close to it.
- **Fix (`pocket_prior.py` + `train.py --frames_file --init_ply`):**
  1. **Keyframe gate** as in PocketGS: keep a frame only if the camera moved ≥ 8 cm or turned ≥ 6° (342 of 759 frames).
  2. **Dense prior:** each frame's full depth (stereo + ARCore-anchored fill), keeping pixels that ≥ 2 of 6 neighbouring views reproduce (< 2 px, < 2% depth). Median 70% of pixels kept, vs ~5% from stereo alone; voxel-fused at 2 cm (890k points, voxels seen from ≥ 2 frames).
  3. Surface-aligned discs (16-NN normals, 3-NN width, thickness 0.2), opacity 0.1, photometric loss only.
  4. Short training: 8k steps, last 30% at full resolution.
- **Result:**
  - Off-path views are as coherent as the early depth-supervised model and much sharper; no large floaters or wall streaks.
  - Training takes 12.7 min (3k half-res steps: 2.3 min), vs 32 min for our previous trainer and ~45 min for splatfacto.
  - Still softer than splatfacto at recorded viewpoints; ceiling / wardrobe-top areas remain weak (coverage).
  - Now the default in `run_arcore3dgs.bat` (output `work/gs_pocket`).
- **Lesson:** Held-out PSNR near the camera path does not measure what a user sees when navigating. Judge off-path coherence too, and give the optimiser a correct dense prior rather than leaving free space unconstrained.

### 4.8 Audit: is the recording pipeline bugged? Is PocketGS implemented fully?
**Recording checks on roomAttemptSadness2** (all passed):

| Check | Result |
|---|---|
| Video ↔ pose sync (optical flow vs pose angular velocity) | Best offset +0.05 s (~1.5 frames), r = 0.72 |
| Bundle adjustment residual | 0.62 px median over 626k observations |
| Lens distortion (radial residual vs distance from centre) | ±0.25 px, no monotonic trend; negligible |
| Rolling shutter (residual vs row × angular velocity) | Fitted readout 0.4 ms; explains 0% of residual; negligible |
| Metric scale | BA trajectory length 1.000–1.003 × ARCore |

Conclusion: the capture app and the preprocessing produce correct, synchronised, metric data. The remaining limits are the *content* of the recording (plain walls/ceiling, 4 tracking losses, coverage along a single walking path), not a bug.

**PocketGS fidelity:**

| PocketGS component | Ours |
|---|---|
| Information-gated keyframes (displacement + sharpness) | Yes (8 cm / 6° gate + sharpest-in-window) |
| GPU global BA from VIO poses | Yes (Schur-complement LM, ARCore priors) |
| Single-reference cost-volume MVS, **Census + SGM**, depth range from BA points, confidence ≥ 0.4 | **Different:** multi-source NCC plane sweep around the Metric3D depth + strict consistency, then ARCore/Metric3D fill verified across views |
| Surface-aligned init (16-NN normal, 3-NN width, thin), opacity 0.1 | Yes |
| Photometric loss, normals never a training constraint | Yes |
| **500-iteration budget, 33–77k Gaussians** | **Different:** 8k steps, ~1–3M Gaussians, densification |
| Mobile-GPU kernels | Not applicable (desktop) |

PocketGS's own reported quality is 22–23.5 dB PSNR on near-path test views (LLFF / Mip-NeRF 360 / MobileScan). Our models already score 24.7–27.8 dB on near-path views, so copying it more literally would not fix free-navigation quality. No 3DGS method reconstructs reliably far from where the camera went.

### 4.9 Capture guidance: show what is unmapped while recording
- **Problem:** Off-path quality is limited by coverage (surfaces filmed from one direction only, plain ceiling barely filmed), and the user cannot see coverage while recording.
- **Fix (app):**
  - `CoverageMap` accumulates ARCore raw depth (5 Hz) into 10 cm voxels and stores, per voxel, the set of directions it was seen from.
  - `CoverageOverlayView` draws the visible voxels over the camera image (red 1 direction, yellow 2–3, green 4+, none = unmapped), with a coarse screen-space z-buffer so hidden voxels are not drawn.
  - The end-of-recording dialog reports the share of well-covered cells.
- **Fix (desktop):** `check_capture.py` validates a recording in ~1–2 min before the 1.5 h pipeline is run.

### 4.10 Novelty: featureless-tracking fallback (IMU bridging + re-alignment on re-tracking)
- **Problem:** On plain surfaces ARCore loses tracking (INSUFFICIENT_FEATURES). Those frames had no poses and were thrown away. Worse, after re-tracking ARCore sometimes continued in a **shifted/rotated world frame**: on roomAttemptSadness2, 3 of 4 gaps ended with pure heading jumps of 109°, 31° and 35° about gravity. Even the "clean" gap left a position offset: post-gap frames disagreed with earlier frames by 50–650 px epipolar error, while pre-gap pairs agree to 3.8 px (raw) / 0.7 px (BA).
- **Approach:**
  1. **IMU from the recording itself** (`imu.py`): ARCore's MP4 stores gyroscope + accelerometer at 201 Hz (protobuf data tracks), on the same clock as the frames. No app change needed.
  2. **Self-calibration** (`fallback.py`): IMU→camera rotation by Kabsch on gyro vs ARCore angular velocity (correlation 0.99, residual 0.010 rad/s, time offset 0 ms), plus gyro/accelerometer biases.
  3. **Gap bridging** (lower-confidence fallback poses):
     - rotation by gyro integration;
     - position by accelerometer integration with the minimal cubic correction matching position and velocity at both anchors.
  4. **Jump detection:** a yaw mismatch between the gyro-propagated orientation and ARCore at re-tracking reveals a new-map frame; the post-gap segment is re-aligned (heading + translation) and corrections chain.
  5. **Visual re-alignment** (`relocalize_pnp.py`): post-gap keyframes are matched to the BA map (≥ 3 agreeing PnP solutions required), the segment gets one rigid correction, and BA re-runs from the corrected poses. Segments with no familiar view are flagged *unverified* and kept out of the prior and training.
- **Validation:**

  | Simulated gap (cut from tracked data) | IMU fallback: position median / max | rotation | Interpolation: position median / max | rotation |
  |---|---|---|---|---|
  | 2 s | 0.6 / 2.8 cm | 0.16° | 5.0 / 12.3 cm | 3.14° |
  | 5 s | 1.5 / 3.4 cm | 0.34° | 20.6 / 52.4 cm | 11.8° |
  | 9 s | 3.8 / 8.5 cm | 0.38° | 30.6 / 75.9 cm | 17.3° |

  - Real gaps: all 3 heading jumps detected (axis ‖y‖ = 1.00). The segment after the first gap was relocalised by 14/14 PnP keyframes; its epipolar error against earlier frames fell 49.7 → 8.2 px (PnP) → 15.1 px after BA. BA's starting reprojection error fell 3.37 → 0.85 px, with 23% more verified observations (786k vs 640k).
  - The 3 short ceiling-facing segments had no familiar view; they are flagged unverified (the frames that previously caused ghosts).
- **Limits:**
  - IMU-only *position* is reliable only when both ends are anchored (forward-only 9 s: 33 cm median).
  - Re-alignment needs the user to come back to a mapped area; the app now says so during tracking loss and the coverage overlay shows where "mapped" is.
- **Pipeline:** `fallback.py` → `prepare.py` (gap frames included, flagged) → `ba.py` → `relocalize_pnp.py` → `ba.py` again (starts from `c2w_init`).

### 4.11 ROOT CAUSE: ARCore poses and calibration are not good enough for 3DGS (2026-10-11)
- **Symptom:** On newRoomAttemptSadness every model:
  - moved objects with the viewing angle;
  - had splats hanging in the air;
  - was far blurrier than the video.

  Tuning did not help: dense priors, sparse depth loss, COLMAP depth, floater pruning and near-camera removal were each tried in turn.
- **Diagnosis** (`fit_diag.py`: full-resolution renders of *training* views against their photos, with optical flow between them):
  - **Training views only reached 22–24 dB.** A model cannot reproduce its own inputs when they are geometrically inconsistent.
  - **The scene itself was misplaced.** Median misalignment was 7–30 px, and some training frames rendered a completely different part of the room.
- **Causes:**
  1. **Silent ARCore map correction at about 60 s.** There was no tracking loss. Every pose before 60 s is rigidly off by **about 1.0 m and 28°** from the image-based (COLMAP) solution; after 60 s the two agree within 2–4 cm. Our BA starts from ARCore and keeps ARCore priors, so it kept the wrong segment. The first part of the room existed twice in every model, giving ghosts, moving objects and floaters. This was invisible to our geometry check, because its reference points were triangulated with the same wrong poses.
  2. **Lens model.** ARCore's intrinsics have no distortion. Self-calibration finds k1 = 0.093, k2 = −0.22 (several px at mid-image) and f +0.3–1%. Every view was slightly misaligned, so 3DGS averaged them into blur.
  3. **49 of 592 keyframes (8%) never registered in our BA.** They were still trained on with raw ARCore poses.
  4. **Training mostly at half resolution.** Renders cannot be as sharp as the 1080p video.
- **Fix: `sfm_colmap.py`.** This is the standard phone-video recipe; ARCore is used only for metric scale and gravity.
  - Pipeline: COLMAP 4.2 SIFT → exhaustive GPU matching (23 min) → `global_mapper` (6 min).
  - Lens and poses are estimated from the images: one OPENCV camera.
  - Images are undistorted.
  - A RANSAC Sim3 fit to the ARCore/BA camera centres gives metric scale (inlier median 2.5 cm).
  - 18 SfM mis-registrations (jumps > 30 cm between consecutive keyframes, impossible when walking slowly) are dropped.
  - Training: splatfacto at **full resolution**.
- **Result** (same room and recording):

  | | Training views (full res) | Held-out colour-fit PSNR | SSIM | Sharpness vs photo | Misalignment |
  |---|---|---|---|---|---|
  | best previous (`gs_colmap_nc`) | 21.9 dB | 22.7 dB | 0.782 | 0.11 | 12–30 px |
  | **`work_sfm/gs_sfm`** | **28.2 dB** | **27.2 dB** | **0.864** | 0.41 | 2–3 px |

  Views from the room centre (never visited) are now coherent: the door, fridge, sofa, pictures and cupboard are recognisable.
- **Follow-up: cloudy, mottled plain walls.** Phone auto-exposure and white balance change from frame to frame. Plain splatfacto bakes those changes into the splats, which shows up as cloudy walls and swirls on the floor.
  - Splatfacto's **bilateral grid** (`--pipeline.model.use-bilateral-grid True`, per-image learned colour correction, BilaRF) absorbs them; the exported splat keeps a clean, consistent colour.
  - **Scale regularisation** removes needle splats.
  - **Do not use the SO3xR3 camera optimiser:** unanchored, it shifts the scene (v2b renders 3–16 px off the photos).
  - **`splatfacto-big` thresholds run out of the 8 GB VRAM at full resolution.**

  | newRoom, held-out (nerfstudio 10%) | Colour-fit PSNR | SSIM | Geometry median / > 25% off | Look |
  |---|---|---|---|---|
  | v1 (plain splatfacto) | 27.22 | 0.864 | 1.02% / 5.2% | cloudy walls, floor swirls |
  | v2b (+ bilateral grid, scale reg., SO3xR3) | 24.46 | 0.824 | 0.74% / 2.6% | clean, but shifted |
  | **v3 (+ bilateral grid, scale reg., no camera opt.)** | 25.57 | 0.857 | **0.59%** / 3.1% | **clean and aligned** |

  PSNR against the photos favours v1 because the photos contain the exposure flicker that v1 memorised. At full resolution, v3's renders match the source frames almost pixel for pixel, and are sometimes sharper (multi-view averaging removes motion blur and noise). Before/after sheets are in `newRoomAttemptSadness/before_after/`.
- **Metric accuracy (tape measure vs the viewer's measure tool, newRoomAttemptSadness v3):**

  | Object | Model | Tape | Error | Relative |
  |---|---|---|---|---|
  | Table (short side) | 0.458 m | 0.459 m | −1 mm | −0.22% |
  | Chair (soft edge) | 0.361 m | 0.368 m | −7 mm | −1.90% |
  | Rug, 2 points (soft edge) | 0.858 m | 0.870 m | −12 mm | −1.38% |
  | Table (long side) | 1.748 m | 1.750 m | −2 mm | −0.11% |
  | Wall | 2.792 m | 2.800 m | −8 mm | −0.29% |
  | Room length | 6.692 m | 6.700 m | −8 mm | −0.12% |

  - Rigid objects: mean 4.8 mm / 0.19%.
  - The error does not grow with length (−8 mm at both 2.8 m and 6.7 m), so the ARCore-derived scale is good to about 0.1%.
  - The small, consistent negative offset is most likely endpoint picking in the viewer.
  - Result: room-scale dimensions within ≤ 8 mm over 6.7 m, from a casual video on a mid-range Android phone with no LiDAR.

### 4.12 Current best result (2026-10-11): SfM v3, the best model so far
- **Best model:**
  - `saved_models/2026-10-11_sfm_v3/newRoomAttemptSadness/splat.ply` (also at `dataset/newRoomAttemptSadness/work_sfm/gs_sfm_v3/`), viewer default;
  - the same recipe on `roomAttemptSadness2`: held-out SSIM 0.912, geometry median 0.45%.
  - Checkpoints, camera poses, metrics and before/after sheets are saved alongside (see the README.txt there).
- **Why it beats every earlier attempt** on this recording, including the pocket prior, sparse depth loss, COLMAP-depth (`colmap_mvs.py`) and near-camera pruning:
  - camera poses and the lens model come from the images (COLMAP), not from ARCore, which removes the 1 m / 28° re-anchor ghost and the distortion blur;
  - training at full resolution;
  - a per-image colour correction (bilateral grid) that keeps auto-exposure flicker out of the splats.
- **Reproduce:** `run_arcore3dgs.bat dataset\newRoomAttemptSadness`. It takes about 75 min on an RTX 3070: matching 23, mapping 6, training about 45.

### 4.13 Improving v3: motion blur, frame choice and dense initialisation (overnight, 2026-10-12)
- **Problem:** v3 was good but softer than "great", even though camera poses and the lens were now right.
- **Diagnosis — motion blur.**
  - From the 201 Hz gyroscope, the median keyframe blur is **~6–12 px** (exposure 1/60–1/30 s, which ARCore does not record) and **89–97% of keyframes exceed 3 px**.
  - Rotation dominates: 9.7°/s median while walking, versus 0.13 m/s translation.
  - The old keyframe choice (sharpest Laplacian in an 8-frame window) barely tracks this (r = 0.20 with gyro blur): Laplacian measures texture more than stillness.
  - 3DGS averages blurred views into a soft model.
- **Fixes (no change to the training recipe):**
  1. **Gyro-aware frame selection** (`select_sharp.py`): the least-blurred frame per 0.2 s window, giving 1166 frames instead of 574. They were **registered into v3's existing COLMAP model** (CPU SIFT, time-neighbour pairs, `image_registrator`, global BA with fixed intrinsics) rather than re-running exhaustive SfM, which keeps the same world frame and took ~16 min.
  2. **Dense MVS initialisation** (PocketGS operator G / their 3DGS-MVS baseline): COLMAP PatchMatch + fusion on the SfM model gives 1.15M points. These are mapped into the training world by a trimmed Sim3 and voxelised at 1 cm (~460k start points versus ~69k SfM points), so plain walls and the floor start covered instead of relying on densification.
  3. **Slightly finer densification:** grad threshold 0.0006. The "big" setting 0.0005 + cull 0.005 runs out of memory on 8 GB.
- **Fair evaluation** (`fair_compare.py`): 42 frames that no model trained on (2 dropped where every model fails, i.e. the reference pose was wrong). Poses are mapped into each model's world by a trimmed Sim3 (~1 mm residual). An untrimmed fit gave a 1.5 cm offset, which made the better model look 3 dB worse.

  | Model | Frames | Init | PSNR (cf) | SSIM |
  |---|---|---|---|---|
  | v3 | 574 (Laplacian) | SfM 69k | 26.04 | 0.8756 |
  | v4_sharp | 1108 (gyro) | SfM | 26.30 | 0.8849 |
  | v5 | 1108 (gyro) | dense 459k | 26.51 | 0.8879 |
  | **v6** | 1108 (gyro) | dense, grad 0.0006 | **26.52** | **0.8886** |

  The full-res crops show the finest detail in v6 (printer vents, tablecloth lace), and the room-centre views are clean. The lower "sharpness ratio" of v4–v6 (0.48 vs 0.68) is less sensor noise, not blur. The best model is in `saved_models/2026-10-12_sharp_mvs_v6/`.
- **Environment issues hit:**
  - Nerfstudio pins the cached images in page-locked RAM; with > 1000 full-res frames (~6.7 GB) that fails on Windows with "CUDA error: out of memory" and breaks the CUDA context. Patched in nerfstudio-env to skip pinning above 4 GB.
  - COLMAP PatchMatch caches ~7 GB of RAM, so never train alongside it on a 16 GB machine.
  - COLMAP writes PLY headers with `\r\n`.
- **Next:** model the remaining blur explicitly (IMU-driven motion-blur + rolling-shutter, TODO step 3). The gyro data quantifies exactly how much there is.
- **Lesson:** ARCore's VIO world frame is not globally consistent. It re-anchors silently, and its factory intrinsics ignore distortion. Both are harmless for AR overlays and fatal for 3DGS. Poses for 3DGS must come from image-based SfM with lens self-calibration; ARCore should provide scale, gravity and a fallback only.

### 4.14 Fast pipeline attempt v7: under 25 min, but quality not acceptable (2026-10-21)
- **Goal:** under 15 min from video to model (v3 took ~75 min, v6 ~4 h) without losing quality.
- **What was tried:**
  - gyro frame selection (592 frames);
  - **ARCore-guided matching**: each frame is matched only to its time neighbours and its 20 nearest cameras by ARCore pose, giving 13.3k pairs instead of 175k;
  - global SfM, no dense MVS;
  - splatfacto for 10k iterations with its schedule scaled down.
- **Result:**
  - 24 min 56 s in total. SfM took 5 min 15 s (matching **54 s instead of 23 min**, 586/592 frames registered); training took ~17 min, the bottleneck at ~100 ms/step on the RTX 3070.
  - Quality on held-out frames: 24.83 dB / SSIM 0.848, against 26.45 / 0.883 for v6.
  - Fine detail is lost, and **views off the camera path are clearly worse.** Rejected.
- **Evaluation lesson:** models from independent SfM runs differ by ~0.1–0.2° and mm–cm per camera. Scored without aligning the test cameras, v7 appeared 5 dB worse. `fair_compare.py` now refines each test camera's pose photometrically before scoring, equally for every model. Off-path views also need their own check, since held-out frames lie on the walked path.
- **Kept:** ARCore-guided matching (`sfm_colmap.py --pairs arcore`), a safe and large speed-up.
- **Next ideas** (TODO "Fast pipeline v7"): half-resolution training with a full-resolution finish, a fast dense initialisation (what keeps off-path views coherent), keeping ~1100 frames with guided matching, faster 3DGS training methods, cloud GPU, and an off-path quality metric.

### 4.15 v8: half the training time, same or better off-path quality (overnight, 2026-10-24)
- **Goal:** faster training, cleaner far walls and corners from views off the camera path. Research behind each idea: `docs/progress/Research_Notes_2026-10-24.md`.
- **New off-path test** (`eval_offpath.py`): six contiguous 3 s stretches of the walk (79 frames) are held out of training (`transforms_offpath.json`), so test views look at the room from places the training cameras did not. It reports colour-fit PSNR, SSIM and a sharpness ratio, plus sheets: one frame per stretch, full-resolution crops, and four views from the room centre. All runs share the same SfM solution, so no pose refinement is needed.
- **What was implemented** (`src/arcore3dgs/geo_splatfacto.py`, a splatfacto subclass):
  - **DashGaussian resolution schedule** (CVPR 2025): train at 1/8 resolution first and step up to full resolution along the image-spectrum energy curve, reaching full resolution at half the iterations;
  - **SfM-anchored monocular priors** (`mono_prior.py`): Metric3D depth for every frame, aligned per frame to that frame's metric SfM points by robust least squares (raw median error 19.5% → **2.7%**), normals from the aligned depth;
  - **two training losses**: relative depth L1, and an edge-aware depth–normal consistency (PGSR form, weighted by (1−|∇I|)² so real edges and corners are not smoothed);
  - **mono dense init** (`mono_init.py`): back-project the aligned depth of every 6th frame, keep 1.5 cm voxels that ≥ 6 frames agree on at 6 cm. 12 s instead of 2 h PatchMatch; unlike PatchMatch it covers the plain walls.
- **Results on newRoomAttemptSadness** (79 off-path frames, RTX 3070, training time only):

  | Run | Recipe | Train | PSNR(cf) | SSIM |
  |---|---|---|---|---|
  | R0 | v6 recipe (30k, MVS init) | 64.3 min | 25.13 | 0.8241 |
  | v8dash30 | + DashGaussian | 55.5 min | 25.28 | 0.8267 |
  | v8geo | + priors 0.05/0.05, 30k | 69.6 min | **25.43** | 0.8272 |
  | v8fast15 | DashGaussian, 15k | 27.9 min | 24.82 | 0.8227 |
  | **v8geofast15** | **priors + DashGaussian, 15k** | **30.2 min** | 25.27 | **0.8281** |
  | strong20 | priors 0.1/0.2, 20k | 38.1 min | 25.03 | 0.8219 |
  | mono15 | v8geofast15 with mono init | 27.8 min | 24.84 | 0.8210 |

- **Visual check (the deciding factor):**
  - **v8geofast15 is the winner.** On the hardest off-path frame (high picture at the wall–ceiling junction) it is the only model where the painting stays whole and the wall plain. Its room-centre views are as clean as R0's, minus R0's floater by the door.
  - The priors do their job at normal strength; at 0.1/0.2 (strong20) they over-smooth and the high picture falls apart.
  - Mono init alone loses things seen by few frames (the high picture, the strip beside the printer): the multi-view filter drops them, and PatchMatch had them. Not a replacement for MVS yet.
  - Fine detail (printer vents) is gone in every model, including R0: it comes from motion blur in the frames (see 4.13), not from v8.
- **Profiling:** ~75 ms/step at low resolution, 110–130 ms at full resolution, ~20 s start-up, and nerfstudio's eval passes cost 2–3 min per run (now `--no_eval`).
- **Final model:** the v8geofast15 recipe retrained on all 1108 frames → `saved_models/2026-10-24_v8_geofast15/`.
- **Metric3D speed** (100 frames, 3070): ViT-L 75 s, ViT-L fp16 39 s, ViT-S fp16 14 s; aligned error 1.8 / 1.8 / 2.0%. fp16 is now the default (1108 frames: 14 → ~6 min).
- **End-to-end fast pipeline** (`run_v8.py`: selection → ARCore-guided SfM → fp16 priors → mono init → v8 training, nothing reused): **44 min total** (select 1.7, SfM 9.6, prior 6.2, init 0.1, train 26.0, export 0.6) vs ~4 h for v6. **Quality not yet acceptable:** the door wall seen from the room centre breaks apart, and few-view areas smear. Two causes: guided SfM from scratch registered only 956 frames (+20 dropped) vs 1108 for v6 (which registered into v3's exhaustive model), and the mono init (see above). Sheets: `dataset/newRoomAttemptSadness/work_v8e2e_sfm/gs_v8e2e/eval/`.
- **So the remaining time sinks are SfM coverage and the dense init**, not training: the 2 h PatchMatch is still what gives v8final its quality.

### 4.16 v9: processing-stage experiments (overnight, 2026-10-26, branch `feature/processing-v9`)
User request: better 3D in less processing time, checking (1) IMU motion-blur modelling, (3) planar priors,
(4) a fast init that keeps detail, (5) SfM coverage on the fast path, (6) learned features / retrieval for plain
walls, (8) corner / room-layout detection. All training runs use the same SfM solution and off-path split as
4.15 (79 held-out frames) and are compared with **v8geofast15** (30.2 min, 25.27 dB / SSIM 0.8281).

**New metric: off-path flatness.** `eval_offpath.py` now also reports the median rms (cm) of the rendered
surface around its best-fit plane inside every planar region (walls, floor, ceiling, doors from `plane_seg.py`),
rendered from the held-out viewpoints. This measures "walls are not flat from off-path views" directly.
R0 (v6 recipe) **4.31 cm**, v8geofast15 **1.43 cm**: the v8 priors already made surfaces 3× flatter.

**(5) Why the fast SfM lost 15% of frames, and the fix.** The global mapper split the scene into two
components (976 + 190 frames, a 39 s stretch of the walk) and only the largest was exported. ARCore-pose
neighbours cannot close the loop where ARCore drifted. Pose agreement with v6's exhaustive-matching
solution (`sfm_cmp`, after Sim3) also showed the fast solution was distorted: 14.2 cm / 3.5° median, scale
0.953. New `sfm_colmap.py` options:
| Variant (1166 frames) | SfM time | Registered | vs v6: centre / rotation / scale |
|---|---|---|---|
| guided pairs (4.15) | 9.6 min | 956 (2 components) | 14.2 cm / 3.46° / 0.953 |
| + `--bridge 1` (re-match the cut-off frames against the main model, re-map) | 24.6 min | 1142 | 8.5 cm / 1.01° / 0.973 |
| + `--retrieval 20` (vocabulary-tree loop pairs, faiss tree) | 21.8 min | **1164 (one component)** | **5.8 cm / 0.52° / 0.981** |
| `--feature aliked` (ALIKED-N16rot + LightGlue, COLMAP 4.2 ONNX) | 33.1 min | 1159 (one component) | 74 cm / 15.7° / 0.959 |
Retrieval is the fix: one component straight away. A 1.9% scale difference to v6 remains (v6 is the
tape-validated one); exhaustive matching is still the most accurate. **ALIKED + LightGlue is rejected**:
slower (extraction 12 min, matching 17 min) and the reconstruction is folded (74 cm median disagreement,
although its Sim3 to ARCore looked fine at 3.1 cm on the inlier subset -- always compare whole trajectories).
Setup notes: COLMAP's ONNX models need cuBLAS 12 + cuDNN 9 DLLs (`tools/cudnn9` from NVIDIA's
`nvidia-cudnn-cu12` wheel + torch/lib, added to PATH by `sfm_colmap.py`); COLMAP ≥ 3.12 needs faiss vocabulary
trees (`tools/colmap_dl/vocab/`, from the COLMAP 3.11.1 / 3.13.0 releases).

**(4) Fast dense init** (`fast_mvs.py`): COLMAP PatchMatch on every 7th frame (152) at 640 px, sources chosen
among the same subset by shared SfM points. ~19 min instead of 2 h 15 min, 310k fused points (init 230k vs 459k).
`--mono` adds mono-depth points where the MVS has nothing (hybrid).

**(3) Planar prior** (`plane_seg.py` + `geo_splatfacto.py --planar_lambda`): per-frame planes by 1-point
RANSAC on the aligned Metric3D depth + normals (median 4 planes, 52% of pixels; borders eroded so corners stay
free); in training the rendered points of each region are pulled onto their own best-fit plane (only the mask
comes from the prior). ~0.6 s/frame on the CPU.

**(1) Motion-blur model** (`blur_motion.py` + `--blur_exposure`): per-frame camera velocity from the 30 Hz
ARCore poses (rotational blur at 1/45 s: median 5.8 px, p90 12.6 px); a training frame is rendered at 2–5
poses spread over the exposure and averaged ("Gaussian Splatting on the Move"); densification gradients are
rescaled by the number of sub-renders.

| Run (15k, DashGaussian, depth+normal priors) | Train | PSNR(cf) | SSIM | flat cm |
|---|---|---|---|---|
| R0 (v6 recipe, 30k) | 64.3 min | 25.13 | 0.8241 | 4.31 |
| v8geofast15 (full MVS init) | 30.2 min | **25.27** | **0.8281** | 1.43 |
| v9planar (+ planar 0.2) | 30.1 min | 25.02 | 0.8241 | **0.85** |
| v9fmvs (fast MVS init) | 27.7 min | 24.88 | 0.8232 | 1.39 |
| v9fmvsmono (fast MVS + mono walls) | 28.0 min | 24.85 | 0.8203 | 1.23 |
| v9blur (+ motion-blur model, 1/45 s) | 40.0 min | 25.00 | 0.8205 | 1.34 |
Visual (sheets `work_sharp_sfm/v8/eval_v9/`): room-centre views are close for all; v9planar's walls are the
smoothest. On the hardest off-path frame (the high picture) v8geofast15 is best, v9fmvs keeps most of the
painting, v9planar and the hybrid lose more of it. One run per setting: this frame has varied between runs.
v9blur renders **43% sharper** (render/photo Laplacian ratio 0.80 vs 0.56): pillows, frames, rug and table
edges are visibly crisper from the room centre. Its PSNR/SSIM drop is expected -- the held-out photos are
themselves blurred, so a sharper render matches them less well pixel by pixel. The printer vents are still
lost (too fine for any model at this blur). The first blur run died of CUDA OOM because a layout check ran on
the GPU at the same time; never share the GPU with a blur run (up to 5 sub-renders per step).

**(8) Room layout** (`layout.py`, any number of walls, any angle): planar regions lifted to world with the
model's rendered depth → horizontal ones give floor / ceiling, vertical ones are clustered into wall lines;
furniture fronts (something parallel behind them) and surfaces seen through doorways are dropped; corners =
intersections of walls in angular order around the room centre. On v8final: 4 walls, 4 corners (~88°),
height 2.70 m, wall-to-wall 6.616 × 4.429 m. On **v9planar: 6.675 × 4.406 m, height 2.74 m** (tape: 6.70 m,
−2.5 cm), rendered planes 0.7 cm rms vs 3.4 cm (ceiling 0.8 vs 6.5 cm). Outputs: `layout.json`, `plan.png`,
`corners.jpg` in `work_sharp_sfm/v9/layout_*`.

**End to end (the result of the night).** `run_v8.py --tag v9e2e --split <offpath_test.txt> --sfm_args
"--retrieval 20" --init fmvs --planar 0.2 --blur 0.0222`, from the raw capture, nothing reused:
**96 min** (select 1.9, SfM 22.4, prior 8.1, fast init 20.4 with plane_seg in parallel, train 42.5, export
0.7) vs ~4 h for v6 and 44 min for the failed v8 fast run. SfM: one component, 1165/1166 frames, poses
5.5 cm / 0.42° from v6. On the same 79 held-out frames: **PSNR 25.16, SSIM 0.8247, sharpness 0.80, flatness
0.77 cm** -- better than the v6 recipe on every number, the sharpest and flattest model so far, and the
**hardest off-path frame (the high picture) is complete for the first time** (every earlier model smeared or
lost it). Likely cause: the retrieval SfM registers frames the old pipeline lost (1086 training frames vs
1029), plus the blur and planar terms. Weak spot: a smear at the right edge of the printer frame.
Saved: `saved_models/2026-10-26_v9_e2e/` (held-out frames NOT used for training).
**Open issue -- metric scale:** this SfM is 1.9% smaller than v6's after both are aligned to ARCore; the
layout gives 6.617 m for the room length (tape 6.70 m, v6-based models 6.675 m). The Sim3-to-ARCore step
needs a more robust scale (e.g. several ARCore segments, anchors.csv corrections) before relying on it.
**Resolved 2026-12-02 (R-194): the scale is fine, the layout is not.** The 1.9 % (and 4.15's 0.981 / 0.973 / 0.953) come from one untrimmed
Sim3 fit over frames that include misplaced ones: robust fits give 0.999 / 0.998 / 1.006. Over eight sound SfM runs of the room the
implied scale repeats to 0.09 % (std). SfM points near the walls give a room length of 6.686 m on average (-0.21 %, std 0.34 %) against
the tape's 6.700 m; the layout's walls sit 1 - 10 cm too far inside (6.553 - 6.617 m), from expected depth and from surfaces
in front of the walls.

### 4.17 Semantic labelling, PGSR-style training and meshing (overnight, 2026-10-27, branch `feature/semantics-mesh`)
Scope (user): label built rooms -- walls, floor, ceiling, doors / windows, switches, sockets, lights -- and turn
the model into a mesh the PGSR way. Model: the v9 end-to-end scan (`work_v9e2e_sfm`, 4.16).

**Semantic labelling = 2D proposals, 3D verification.**
- `semantic2d.py` (separate `semantic-env`: a venv on the system PyTorch 2.1 with transformers 4.46;
  `truststore` because this network re-signs TLS): every 2nd frame (583) is rotated upright by gravity (the
  phone video is stored sideways), Grounding DINO tiny finds the fixtures from one text prompt, SAM ViT-B
  makes masks. 7-8 min. At a permissive threshold (0.28) it over-detects: framed pictures -> "window",
  microwave -> "socket", wardrobe -> "door", rug -> "ceiling fan". **Decoy classes** in the same prompt
  (picture frame, wardrobe, cabinet, TV, microwave, mirror, clock, rug, curtain) absorb most of these: a
  detection goes to the best-scoring class including the decoys (window detections 328 -> 184).
- `semantic3d.py` (seconds): every frame's depth is rendered; Gaussians on the visible surface vote with the
  2D label under them. Structure comes from the room layout (`layout.py`): floor / ceiling planes refit on the
  model (the floor is 0.6 deg off gravity -- enough to leave a flat band over 7 m), walls from the layout lines.
  Fixtures become instances (4 cm connected components) and must be **seen in >= 6 frames and pass class
  geometry**: a room door is tall, reaches the floor and sits in the wall (signed distance -0.35..+0.15 m:
  doors are recessed up to a 9-inch brick wall's depth behind the wall face, wardrobe fronts stand ~0.5 m in
  front of it); windows have a sill >= 0.5 m; switches / sockets are small and on a wall; ceiling lights are
  >= 8 cm and at the ceiling; fans are >= 0.6 m wide and away from walls.
- Result on newRoom: **floor 29.2 m², ceiling 2.72 m, 4 walls with gross / opening / net areas** (e.g. wall 0:
  6.69 x 2.72 m, 18.2 m² gross, 2 doors 3.4 m², **14.8 m² net**), and 15 fixtures: 4 doors, 1 high window,
  2 light switches (1.35 / 1.40 m above the floor), 3 sockets (0.28 / 0.82 / 1.80 m; two of these are false, see the room check below), the pendant light over the table, 2 wall lights and a 1.1 m tube light, a table lamp.
  45 candidates rejected with the reason recorded (`semantic.json`). Outputs: `semantic.json`, `labels.npy`
  (per Gaussian), `semantic.ply` (coloured by class), `plan_semantic.png`, `views_semantic.jpg`.
- **Room check by the user (2026-11-02, final model, `gs_v9final/semantic/audit_ground_truth.json`): 13 of 15 detected
  fixtures are correct.** Doors 4/4, window 1/1, light switches 2/2, ceiling lights 4/4, lamp 1/1, **power sockets 1/3**:
  the "socket" at 1.80 m is a hanging mirror piece (an earlier note here called it an AC socket: that was a guess, and
  wrong) and the one at 0.81 m is a bottle label. Both passed because the rule only asks for small + near a wall.
  **Missed (user): 4 -> recall 13/17** (doors 4/6, ceiling lights 4/5, sockets 1/2). Sockets hidden behind furniture are excluded.
  - Tube light on wall 0: detected in 56 views but as "ceiling fan", then rejected by the fan rule "away from walls".
    I added that rule after wrongly judging this candidate to be the same object as ceiling_light_3; they are 3.5 m apart.
  - Door next to the fridge: an open doorway. The masks only cover strips of its frame (0.11 m wide) plus the room
    behind it (3 m past the wall), so it fails the door width rule.
  - Door left of door_2: not identified with certainty; only a fragment of its top frame is among the rejected candidates.
    Possibly absorbed by the wardrobe / cabinet decoys (door detections fell from 534 to 366 when they were added): unverified.
  - Socket under the ironing table: not among the rejected switch / socket candidates with >= 4 views; cause not checked.
  One room only, and the rules were tuned on it, so these are not general accuracy figures.
- Limits: open doorways without a door leaf
  are not detected (no 2D detection) -- the layout's wall gaps could provide them; switch plates are 8-14 cm
  and need ~30 confirming frames, so a fast walk past a switch may miss it.

**Meshing (`mesh.py`).** Every 2nd training view is rendered (colour + depth) at half resolution and fused
into a TSDF volume (Open3D 0.19 in nerfstudio-env -- Open3D 0.20's TSDF returns empty meshes here), marching
cubes, small floating pieces removed: 20 s, 1.9 M triangles. Shell flatness (each wall / floor / ceiling
region fitted with its own plane): walls 0.7-1.3 cm median deviation (40-64% of vertices within 1 cm),
wall 3 3.0 cm, floor 1.5 cm, ceiling 3.9 cm (the ceiling is only ever seen at grazing angles from chest
height -- a capture limit). `mesh_labels.py` labels the mesh (structure by plane + normal, fixtures from the
verified fixture Gaussians), reports surface area per class and writes 400k-triangle `.glb` files (8 MB).

**PGSR-lite (`geo_splatfacto.py --pgsr`).** PGSR (Chen et al. 2024) without its multi-view terms: Gaussians
flattened into discs (min-scale loss, weight 100), a second pass at 1/4 resolution renders the disc normals and
camera-to-plane distances -> PGSR's unbiased depth (ray / plane intersection, on the surface); the depth,
normal and planar losses use it, plus single-view depth-normal consistency. splatfacto's scale regulariser
(max/min < 10) forbids discs and is replaced by a max/middle limit. `mesh.py --depth unbiased`.
Results (v9pgsr vs v9e2e: same SfM, split and recipe; 46 vs 42.5 min training):
- held-out frames: PSNR 25.09 vs 25.16, SSIM 0.8254 vs 0.8247, sharpness **0.88 vs 0.80**; the hardest
  off-path frame is complete in both.
- mesh shell flatness, median deviation (v9e2e expected-depth mesh -> v9pgsr unbiased-depth mesh): floor
  1.54 -> 1.42 cm, ceiling 3.88 -> 3.57, walls 0.86 -> 0.77, 1.29 -> 1.21, 0.72 -> 1.94, 3.02 -> 3.28. Meshed
  with alpha-blended depth instead, the PGSR model's walls are 2.1-2.2 cm: the unbiased depth is what makes a
  disc model mesh well. The meshes look nearly identical; both show faint vertical stripes on plain walls
  (views disagree by ~1 cm), which is what PGSR's multi-view terms target -- not implemented yet.
- semantics: both models give the same 15 fixtures, matched within 0.1-9.5 cm (most within 2.6 cm), heights
  within 3 cm -- repeatable, but not independent evidence of correctness: all models share the same 2D detections, so they repeat the same mistakes.
- **Verdict: marginal.** The Metric3D depth / normal + planar priors already do most of what PGSR's
  single-view terms do. Kept for the final model (sharper splats, slightly flatter on 4 of 6 surfaces).
**Shell denoising (`mesh_labels.py --clean 0.01`)**: floor / ceiling / wall vertices are pulled onto their
surface's best-fit plane within 1 cm, fading out by 2.5 cm (only the mesh copy). Floor 1.42 -> **0.34 cm**,
walls 0.77 -> **0.03**, 1.21 -> **0.17**, 1.94 -> **0.78 cm**; the ceiling and wall 3 (rougher than 2.5 cm) are
untouched; door frames, the rug's edge and furniture keep their relief.

**BUG found and fixed: per-frame priors on the wrong images when training without a split.**
`geo_splatfacto.py` looks the priors (Metric3D depth / normals, plane masks, blur motion) up by the training
camera's index. They were packed for every frame of the json, but a json without train/val/test lists makes
nerfstudio hold out 10% of the frames by itself (`eval_mode="fraction"`), so the training images were a
subset and **1039 of 1049 cameras got another frame's priors** (offset growing to > 100 frames). Symptom: the
first all-frames v9 model came out far worse than its held-out twin (walls 1.9-5.0 cm instead of 0.8-3.3 cm,
a "ceiling" at 2.42 m, a 3.89 m room width). Fix: the dataparser uses `eval_mode="all"` (split lists in the
json still win), the packed prior stores its frame names, and before training they are compared with the
trainer's actual image order (rebuilt if different). **Affected earlier:** `saved_models/2026-10-24_v8_geofast15`
(trained on transforms_mvs.json, no split) -- its priors were misaligned; every model trained with a split
(all v8 / v9 experiments, v9e2e, v9pgsr) was correct. run_v8.py without --split would have been affected.

**Power cut at 83% of the final run (no checkpoint: only the last step was saved).** `geo_splatfacto.py` now
checkpoints every `--save_every` 2500 steps (only the latest kept) and `--resume` continues a run name from its
latest checkpoint; rerunning the same command after a power cut loses at most ~8 min. Two nerfstudio details
found while testing it: a resumed trainer runs `max_num_iterations` MORE steps (so a resumed run is now given
only the remaining steps), and `--no_eval` used to schedule the first eval at step iters + 1 -- an over-long run
then cached every eval image (with `eval_mode="all"` a second copy of all frames) and stalled; eval is now off.

**Final model (all 1165 frames, v9 recipe + PGSR-lite, 46 min) -> `saved_models/2026-10-27_v9_semantic_pgsr/`.**
Layout: 4 walls, 6.60 x 4.36 m (tape 6.70 m), ceiling 2.72 m. Mesh (unbiased depth): walls 0.69-1.01 cm median
from flat, wall 3 2.63, floor 1.60, ceiling 3.91 cm; after shell denoising walls 0.03-0.34 cm, floor 0.59 cm.
Semantics: floor 28.8 m², 4 walls (net 52.6 m²), the same 15 fixtures as on v9e2e / v9pgsr. It is the web demo.

**Web viewer.** `export_web.py` splits the labelled model into 6 groups (floor, ceiling, walls, openings,
electrical, other; .spz, 12 MB together) + `scan.json` + the mesh; the BuildScan viewer's new Scan Layers
panel shows / hides / tints the groups, lists walls with net areas and the fixtures (click to fly there), and
the render dropdown switches between splats and the mesh (`prototype/web-ui/STATUS.md`).

### 4.18 Semantics v10: fixes against the user's room check (2026-11-03)
Same model as 4.17 (only the labels change, `gs_v9final/semantic_v10`, 2D masks in `semantic2d_v10`).
| | v9 labels | v10 labels |
|---|---|---|
| Detections correct | 13/15 | 15/15 (3 new ones judged by me from images, not yet confirmed by the user) |
| Visible fixtures found | 13/17 | 15/17 |
| 2D stage | 8 min | 38 min (tiles) |
What changed: wardrobe / cabinet decoys no longer compete with "door" (they hid a real door; geometry separates them);
door fragments along a wall merge into one opening (open doorway by the fridge); overlapping doors de-duplicated; a
"tube light" class and "long, thin, on a wall" fans become tube lights; a second detector pass on zoomed tiles for
small objects; a candidate failing its class rule tries its next most voted class; `verify_fixtures.py` checks
switch / socket candidates with CLIP on sharp crops (removed the mirror piece and the bottle label); a plate with
> 25% switch votes counts as a switchboard.
Still missed: the socket under the ironing table (never a good candidate) and the round light #14 (the "clock" decoy
wins its votes: letting clocks count as lights would likely make the real clock a false light).
**These numbers are not a general accuracy figure:** the fixes were made and scored against the same 17 fixtures. Margins
are thin: the false sockets scored 0.45-0.47 in the crop check against a 0.5 threshold (real plates 0.69-0.88), and
the 25% rule rests on 3 plates. The tile pass also caused new errors that the fallback rule then repaired. Next test: a second room.

## 5. 3DGS training quality

### 5.1 Scene rotated in the Nerfstudio viewer
- **Cause:** Training ran with `--orientation-method none`, so the viewer's assumed up direction didn't match ARCore's +Y-up world.
- **Fix:** Rotation-only orientation in Nerfstudio. Later the custom viewer simply set +Y up.

### 5.2 Slow training: about 25 min for 30k splatfacto steps
- **Cause:** Initialisation from a 1.3M-point prior, too many iterations, Windows without `torch.compile` (no Triton), and densification growth.
- **Fix:**
  - Custom gsplat trainer (`train.py`).
  - Initialisation from 300k points sampled on the fused surface.
  - 7k steps, with densification stopping at 70% of training.
- **Result:** About 5–8 min of actual training. Earlier "18–20 min" timings included gsplat recompiles or VRAM contention (see 6.x).

### 5.3 Fuzzy surfaces at grazing angles; exposure drift
- **Fixes in `train.py`:**
  - Gaussians start as flat discs aligned to the fused-surface normals.
  - A flatness regulariser.
  - Per-image exposure and white-balance gains to absorb ARCore auto-exposure.
  - Optional per-camera pose refinement.
  - Depth loss against the fused depth, decaying from 0.5 to 0.05 over training.
- **Evaluation pitfall:** Plain PSNR got worse (19.90 → 18.95), because test images get no learned exposure correction. Fair evaluation fits only a per-image colour affine on each test image, with no geometry change (`compare.py`).
- **Result (fair metric):** PSNR 20.39 → 21.74 dB and SSIM 0.737 → 0.769, close to PocketGS's reported 22–23.5 dB on easier benchmark scenes. Visibly sharper ironwork, wall art and fabric patterns.

### 5.4 Remaining limitations, which come from the capture rather than processing
- The ceiling was never filmed, so objects near it are surrounded by black void.
- Close-ups beyond what the 1–2 m capture distance supports stay blurry.
- Grazing views were never captured.
- These are addressed by the new capture protocol and the live IQA / coverage-guidance item in `TODO.md`.

---

## 6. Environment and tooling

| Problem | Cause | Fix |
|---|---|---|
| Nerfstudio dataparser flags rejected | tyro needs dataparser options after the `nerfstudio-data` subcommand | Reordered the arguments |
| `UnicodeEncodeError` when logging to a file | Rich console under Windows cp1252 | `PYTHONUTF8=1`, `PYTHONIOENCODING=utf-8` |
| `FileNotFoundError: images_2/...` | Nerfstudio doesn't generate downscaled folders itself | Generated `images_2/` manually |
| `where cl` failed; gsplat couldn't build | MSVC not on PATH | Launch through `vcvars64.bat` (VS 18) |
| CUDA 12.8 folder empty; CUDA 13.2 rejected the MSVC preprocessor | Leftover install; CCCL requires a conforming preprocessor | Use 13.2 with `CL=/Zc:preprocessor`, `TORCH_CUDA_ARCH_LIST=8.6` |
| gsplat recompiled for ~15 min on almost every launch | The torch JIT rebuilds whenever the shell environment differs; two processes compiling at once deleted each other's lock | Prebuilt module plus a loader shim (`gsplat/csrc.py` with `_prebuilt/gsplat_cuda.pyd`); loads in about 6 s from any shell |
| Empty TSDF mesh | Open3D 0.20 `ScalableTSDFVolume` is broken on this Windows build (fails even on a synthetic plane) | Run fusion with Open3D 0.19 from `nerfstudio-env`; removed the pandas dependency |
| Nearest-neighbour init hung training | Brute-force `cdist` on 300k points overflowed VRAM into system RAM | scipy `cKDTree` on the CPU (about 1 s) |
| Output appeared only at the end | Python block-buffers stdout when redirected | `print(..., flush=True)` / `python -u` |
| Training 10× slower at times | The viewer and training together exceeded 8 GB VRAM | Close the viewer before training |
| Two power outages killed long jobs | — | Checkpoint every 1000 steps; stages cache their outputs (`frames.json`, depth folders, `ba_tracks.npz`) |

---

## 7. Viewer (`view.py` / `view_splat.bat`)

| Symptom | Cause | Fix |
|---|---|---|
| `localhost:8080` showed a "Steam … Inspectable WebContents" page | Steam's built-in browser debugger owns port 8080 | Viewer moved to port 7010; it now prints the port it actually got |
| Blank page, 100% GPU, 7 GB RAM | The background-image depth map hid the frame; every tiny camera event triggered a full render | Dropped the depth map; renders now run from a single loop |
| Still blank | The first gsplat call (CUDA extension load) stalls when made from a worker thread on Windows | Warm-up render on the main thread at startup |
| Browser connected to a stale instance | viser silently moves to the next free port | Print `server.get_port()` |
| Mouse drag only placed measurement points | viser disables orbit controls while a click listener exists | Measuring became a toggle button; the listener is removed after two points |
| Lag that grew until it felt like 0 fps | The browser receives frames in a web worker, so it never tells the server to slow down; frames queued up faster than they could be shown | At most 15 fps at half resolution while moving, one full-resolution frame after stopping, no rendering when idle, and splats with opacity under 0.02 dropped at load |

---

## 8. Android capture app (`googleARCore/samples/hello_ar_java`)

| Problem | Fix (`CaptureLogger.java`, wired into `HelloArActivity`) |
|---|---|
| Pose and point files were opened and closed on every frame on the GL thread, which blocked rendering and could drop frames | Buffered writers on a background thread; safe shutdown when recording stops (late frames are dropped, not crashed on) |
| No record of tracking quality | `tracking.csv`: state and failure reason for every frame |
| Point IDs and confidence discarded | `points.csv` now includes `id` and `confidence` |
| ARCore depth enabled but never saved | Raw depth and confidence saved at 5 Hz (`depth/*.depth`, `*.conf`) |
| Camera config and intrinsics resolution unknown at processing time | `meta.json` with device, CPU image and texture size, fps range and intrinsics dimensions |

The app compiles (Gradle, Android Studio's bundled JDK). It has **not** yet been tested on a device.

---

## 9. Lessons learned

1. **Measure before fixing.** Several plausible stories were wrong: MediaRecorder lag, a constant pose offset, floaters being real objects. A quantitative check settled each one.
2. **Monocular depth is a prior, not a measurement.** It needs anchoring to metric data (ARCore points, BA points, MVS). Frames without an anchor caused most of the remaining artifacts.
3. **Phone VIO poses are a starting point.** Bundle adjustment with VIO priors cut reprojection error by about 4× while keeping metric scale.
4. **Evaluate fairly.** Exposure differences can hide real improvement in plain PSNR.
5. **Capture coverage limits everything.** Anything the camera never saw (ceiling, grazing angles, close-ups) can't be reconstructed. This motivates the live capture guidance planned for the app.
