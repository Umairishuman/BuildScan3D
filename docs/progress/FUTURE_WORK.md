# Future work after the FYP-1 report (written 2026-12-06, Tayyab)

What to target in FYP-2 to improve model quality, metric accuracy, speed, ease of use and the research output. Each point names the runs
(TRAINING.md) or decisions (DECISIONS.md) behind it. Not a decision record: choices still go to the team and into DECISIONS.md.

**Note on branches.** Several items below rest on work that is only on `feature/robust-capture` (Tayyab's PC, 2026-12-03 – 12-05, not yet
pushed): R-226 – R-239, the Infinix gyro-bias fix, `object_scale.py`, `--stream_images`, `--gauss_budget`, and the notes
`docs/progress/ARCORE_IMU_INVESTIGATION_2026-12-04.md` and `docs/research/LITERATURE_2026-12-04.md`. That branch numbers its Infinix decision
D-131, which clashes with `master`'s D-131 (final report); it must be renumbered before the merge.

## 1. Model quality

1. **Camera directions on the Infinix recordings.** ARCore stores the *uncalibrated* gyroscope with its bias; the bias (2.6 °/s on the
   Infinix X6833B) was not subtracted, so `camera_check` rejected every Infinix SfM solution. Fixed in `imu.py` on the branch: scan #7 41 →
   1009 / 1023 frames confirmed, scan #6 1011 / 1013, scan #5 996 / 999.
   - Rerun scan #8 with the fix (R-227b was rejected: scale −71.8 %, sensor route taken because of the false camera_check failure).
   - Fix the retry-route bug: after the SIFT retry, `run_v8.py` takes the retry's analysis and does not repeat the camera_check test.
2. **realme ARCore drift.** Since Google Play Services for AR 1.57 / 1.58 (from about 2026-11-15) the realme's ARCore uses a stored focal
   length of 1693 – 1734 px against about 1565 px, and its rotations drift against the gyro. Test: clear that app's storage on the phone,
   record one room again, compare. Until then do not use realme ARCore poses beyond scale and gravity.
3. **Off-angle quality** (scan #14, R-236 / R-238: duplicates, needles, clouds).
   - PGSR-lite causes the needles (R-225, R-231 – R-233). Open decision OD-24: train the viewing model without `--pgsr`.
   - Capture: views never recorded cannot be filled by training. Capture guidance should ask for arcs, two heights and downward views.
4. **More training frames.** Training keeps about one frame in ten (keyframe window from `--frame_budget 1100`) because of RAM (about
   5.8 MB per cached frame). `--stream_images` (JPEG bytes in RAM, decoded per step) is built and opt-in; R-239 (newRoom, window 3 vs
   default, same held-out stretches) is written but not run.
5. **GPU memory on large rooms.** Above about 2 M Gaussians the full-resolution phase does not fit the RTX 3070's 8 GB; Windows spills into
   shared memory and steps slow from 0.14 s to 2 – 3.7 s (R-227b: 2.84 M Gaussians, training 298 min; R-228b stopped at step 9,380).
   `--gauss_budget N` (prune at the resolution switch) is built and unit-tested; the resume test on R-228b's step-7,500 checkpoint
   (2,116,952 Gaussians, `dataset/ckpt_r228_7500/`) is not run.
6. **Flat walls.** Plain-wall bulge comes from the depth priors (R-198). Plane-corrected priors gave the flattest walls (R-232); not the default.
7. **False matches between repeated structures** (identical seat rows, scan #14). Tried: no retrieval pairs (R-237), no ARCore in matching
   (R-238). Neither settled it.

## 2. Metric accuracy and evaluation

1. **Scale.** Hard scans still get a wrong scale (scan #14 R-238: `scale_check_metric` +32 %, doors +41 %; lecture hall R-230 ±17 %).
   - Add `object_scale.py` (door heights, brick courses, no ARCore) as a source in `scale_check_metric`.
   - A rescale step when the sources agree the scale is wrong.
2. **Layout.** Scan #5 (R-229b): no walls found; scan #8 (R-227b): outline not closed. The room-length error comes mostly from the layout
   (R-195).
3. **Evaluation breadth** (needed for any paper): tape measurements exist for one room. Not measured: spread of repeated runs, semantics on
   unseen rooms, frame rate on a phone (NFR5), time on an RTX 4090 (NFR3). Plan: tape and fixture sheets for 3 – 5 rooms, repeated runs, one
   baseline (plain splatfacto or COLMAP + MVS), one public dataset if possible.

## 3. Speed and optimisation

1. **SfM.** `--max_features 2048` took 17.3 min against 167.1 min on scan #8 with cameras within 4.1 mm / 0.128° (p90) (R-235). Check on
   one or two more rooms, then decide whether it becomes the default.
2. **Other slow stages** (stage times in runs.tsv): layout up to 43.7 min (scan #7, R-226b), sem2d about 12 min on every run, fast-MVS init
   17 – 20 min. A typical automatic run is 70 – 90 min on the 3070; the proposal target is 15 min on an RTX 4090 (NFR3, not met).
3. **Pipeline robustness.**
   - `run_full.sh` reports exit 0 for a killed run (`fix/run-full-exit-code` exists on origin).
   - `dataset/pause_queue.py` can suspend a process twice, so one resume leaves it frozen (seen in R-227b).
   - A run should resume by itself after a stop or power cut.

## 4. Ease of use

1. **App** (Umair's area, his decision):
   - log the ARCore / Play Services for AR version and the stored intrinsics in every recording;
   - warn during capture when tracking drifts;
   - capture guidance for more viewing angles.
2. **Server and dashboard:** one-click processing from the dashboard without a team member's PC.
3. **Viewer:** level of detail is opt-in (D-129); decide whether it becomes the default.
4. **Semantics** (Umair's next focus): more fixture classes and rooms beyond the one checked (15 / 15 correct, 15 / 17 found, P&S §4.18);
   labels on the mesh.

## 5. Research directions (FYP-2, possible paper)

In order of novelty and of the evidence we already have:

1. **IMU as an independent check of SfM camera poses.** Gravity and the integrated gyro test a model's camera rotations without ground truth
   (`camera_check.py`). It caught upside-down parts (R-186 / R-191) and the realme ARCore drift; it also exposed that ARCore's stored gyro
   bias and calibration must be handled. Works on any phone with an IMU.
2. **Sensor fallback when SfM fails** (the proposal's IMU-fallback novelty, STATUS §7.9): the gyro / visual-inertial camera path on
   featureless rooms (scan_009). Needs a fair comparison on three or more scenes.
3. **Metric scale with uncertainty from several sources** (ARCore, windows, wall segments, depth, IMU, object sizes; sigma and Birge ratio):
   report when the scale is unknown instead of a silent error.
4. **Gaussian splatting for building interiors and sites:** planar priors without PGSR's artefacts, measured against tape.
5. **ARCore behaviour across phones and app versions** (realme drift after the 1.57 / 1.58 update, Infinix uncalibrated gyro): a
   measurement study; needs more phone models.

ISARC 2026-12-10 is likely too soon for a solid submission; FYP-2 is the realistic place for it.

## 6. First steps when the PC is free

1. `--gauss_budget 1800000` resume test on R-228b's checkpoint, then finish scan #6.
2. Finish scan #5 (mesh labels, web) and look at its layout failure.
3. R-239 (`--stream_images`).
4. Scan #8 with the gyro-bias fix.
5. Renumber the branch's D-131, then push `feature/robust-capture` and open a PR.
