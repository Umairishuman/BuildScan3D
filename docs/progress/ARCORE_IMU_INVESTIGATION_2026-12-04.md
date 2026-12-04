# ARCore / IMU data-quality investigation (2026-12-04)

Read-only investigation for Muhammad Tayyab, 2026-12-04, by an agent. Nothing in `android/`, `src/` or `scripts/` was
changed, nothing ran on the GPU. All numbers below were measured on 2026-12-04 from the files in `dataset/` (several
are junctions to `G:\Software\FYPDataset\dataset`); the scripts that produced them are listed in section 6.
Background: TRAINING.md R-236 / R-237 ("Investigation, second part"), `dataset/gyro_long.py`.

## 1. Summary

**Two separate problems, neither caused by a change in our app's code.**

1. **realme RMX5111: ARCore's own camera / IMU calibration changed and is now wrong.** Every ARCore recording stores
   the calibration ARCore used in `dataset.mp4` (a protobuf in the `moov/uuid` and `moov/trak/uuid` boxes, decoded
   here for the first time; section 3.2). Together with the "Google Play Services for AR" (ARCore service) version
   that the same box records:

   | | ARCore service | ARCore focal (1920x1080) | SfM self-calibrated focal | ARCore vs gyro: rotation-rate scale needed |
   |---|---|---|---|---|
   | Sept 26 / Oct 7 / Oct 10 (healthy) | 1.56.262080393 | 1564 - 1567 | 1568 - 1573 | 0.999 - 1.012 |
   | Nov 12 (`scan_3028`) | 1.57.262640293 | 1516 (-3 %) | 1575 | 1.05 - 1.10 |
   | Nov 14 (`scan_009`) | 1.57.262640293 | 1693 (+8 %), cx 1052 | 1568 (cx 971 when freed) | 0.99 - 1.11 |
   | Dec 3 (`scan_014`) | 1.58.263130293 | 1734 (+10 %), cx 1025 | 1578 | 1.02 - 1.11 |

   Since the 1.57 update ARCore's stored calibration is saved at float32 precision (doubles before), the IMU-to-camera
   translation moved from about 0.4 cm to 7 cm along z, and the accelerometer scale is 0.916 / 0.900 on two axes
   (1.56: 0.987 - 1.004). The IMU part is **bit-for-bit the same** in `scan_009` (2026-11-14) and `scan_014`
   (2026-12-03), so ARCore seems to keep this state between sessions. SfM, which calibrates the lens from the images,
   finds the same lens in all six realme recordings: the optics did not change, ARCore's numbers did. Wrong focal
   length, principal point and camera-IMU offset make ARCore's tracking drift and its feature dots slide, which is what
   Tayyab sees, and matches the gyro test (ARCore 3.5 / 20 deg at 5 / 120 s on `scan_014`; 64 % of `scan_009` not
   tracking).
   **Confidence:** high that ARCore's calibration on the realme is wrong since November (measured, 3 independent
   signs: intrinsics vs SfM, implausible IMU values, ARCore-vs-gyro rotation scale). Medium on *why*: it coincides
   with the ARCore service update 1.56 -> 1.57 (phone firmware `V.R4T2.48dd70d` was the same before and after; it
   changed only later, `V.R4T2.25c3663` on 2026-12-03). That ARCore persists an online calibration and that clearing
   its data resets it is a **hypothesis, not tested**.

2. **Infinix X6833B: the IMU data is fine; the pipeline ignores the gyro bias that the recording stores.** ARCore
   records the *uncalibrated* gyroscope (Android sensor type 16) on both phones. On the realme its bias is about
   0.1 deg/s; on the Infinix it is (0.0415, 0.0163, -0.0057) rad/s = **2.6 deg/s**, and the recording stores exactly
   that value in a bias field of the first gyro sample, which `src/arcore3dgs/imu.py` does not read. With a 2.6 deg/s
   bias, `gyro_check.check()` fits a camera-IMU rotation that is 8 deg off and a bias of only 1.25 deg/s. Subtracting
   the stored bias before the same `camera_check` (no other change) on scan #7:

   | scan #7 SfM (`work_q3_sfm/sparse/0`) | confirmed | gyro error 5 / 15 / 30 / 60 / 120 s (deg) | `check()` R off the axis permutation |
   |---|---|---|---|
   | gyro as recorded (today's pipeline) | 7 / 1023 | 4.87 / 12.98 / 21.50 / 27.29 / 28.35 | 0.142 |
   | gyro minus the stored bias | **1009 / 1023** | **0.29 / 0.44 / 0.62 / 0.81 / 1.18** | 0.007 |

   So SfM on the Infinix is as good as on the realme; `camera_check` rejected it because of the bias. Timestamps, axes
   and sample rate are correct (section 4). ARCore itself is also poor on the Infinix (still 1.93 / 21.2 deg with the
   bias removed): its stored calibration has fy / fx = 1.16 (1376.7 / 1596.8 px), where SfM finds 1426 / 1449.
   **Confidence:** high (one scan tested end to end, scan #7; the same bias was fitted independently on scans #5 - #8
   from ARCore poses, section 4.1).

**App history (question 1):** between 2026-10-10 and today the app never changed the camera config selection, the fps
filter, focus, depth mode, the recording path (ARCore Recording API since 2026-09-14), the pose / timestamp format or
the IMU logging (the app does not log the IMU; ARCore's recorder chooses the sensors). The ARCore SDK stayed
`com.google.ar:core:1.54.0`. The only `Config` changes are in `6d0cab5` (2026-10-26): vertical planes on, light
estimation off, instant placement always off; plus a reference anchor every 10 s since `8f610dd` (2026-10-12). None
of these can change ARCore's camera intrinsics, which is where the realme regression shows. Not tested: recording
with an October build on the current ARCore service (proposed below as the decisive test).

### What to change, and who (options; the decisions are Tayyab's and Umair's)

Pipeline (Tayyab, `src/arcore3dgs/`):
- **P1 (recommended, small):** read the gyro bias field in `imu.py` (store it in `imu.npz`) and subtract it in
  `fallback.Imu.gyro()`, or let `gyro_check.check()` estimate the bias *before* the Kabsch fit. Without it every
  Infinix scan fails `camera_check`. The realme is barely affected (bias 0.1 deg/s; result for `scan_014` in 4.2).
- **P2 (recommended):** stop trusting ARCore intrinsics from November-on realme scans and all Infinix scans. SfM
  already refines the focal length, but in most runs keeps the principal point at ARCore's value (`scan_014`:
  cx held at 1024.7 px; the only run that freed it, `scan_009/work_auto11`, found cx 971.4). Use the factory /
  October value or refine cx, cy. Also treat ARCore scale and gravity from these phones as suspect.
- P3 (optional): use the per-frame sensor timestamps stored in the MP4 instead of the video packet pts; the pts are
  32 - 89 ms off (constant per scan, absorbed by the offset search) with p99 jitter of 22 - 99 ms (section 4.3).

Phone / ARCore (Tayyab for the realme, Umair for the Infinix; no code):
- **T1 (recommended first, 10 minutes):** Settings > Apps > Google Play Services for AR > Storage > clear storage and
  cache, restart, record 30 - 60 s, then decode the calibration (section 6, `calib.py`) and run
  `q3_arcore.py`: if the focal length is back near 1565 px and the rate scale near 1.00, the persisted calibration
  was the cause. If not, see T2.
- T2 (decisive app-vs-ARCore test): record the same room with an October APK (e.g. release v0.3.2 of 2026-10-18, old
  package name, installs next to the current app since D-058) and with the current app on the same day. If both
  have the bad calibration, the app is cleared.
- T3: uninstalling ARCore service updates is possible but the Play Store updates it again; not recommended.

App (Umair, `android/`):
- **A1 (recommended, small):** write the ARCore service version and `camera.getImageIntrinsics()` into `meta.json`,
  and warn at the start of a recording if the focal length differs from the Camera2 factory value
  (`camera_characteristics.json`) by more than a few percent. Today this can only be found by decoding the MP4.
- A2 (side finding): `depth/timestamps.csv` in `scan_014` has 0 of 1626 depth maps "matched": the depth image's
  timestamp is the camera sensor timestamp, about 10 ms off ARCore's frame timestamp on the realme, so the pairing
  added in `f5255aa` (2026-11-15) never finds its frame. Not verified on the Infinix (no v0.3.8 Infinix scan here).

## 2. App history (question 1)

The app lived in `googleARCore/samples/hello_ar_java/app/src/main/java/com/google/ar/core/examples/java/helloar/`
(`HelloArActivity.java`, `CaptureLogger.java`, ...) until `1fef714` (2026-11-12, Umair, D-063) moved it to
`android/app/src/main/java/com/buildscan3d/app/` (`CaptureActivity.java`). Commands used:
`git log --all -- <old path> android`, `git log --all -G'setCameraConfig|TargetFps|setFocusMode|setDepthMode|...'`.

| Commit | Date | Author | What touches ARCore / logging |
|---|---|---|---|
| `0639a45` | 2026-08-28 | BlazingBeam | App start. `build.gradle`: `implementation 'com.google.ar:core:1.54.0'` (never changed since) |
| `2e7e39f` | 2026-09-14 | BlazingBeam | Record / stop: ARCore Recording API (`session.startRecording(RecordingConfig...setMp4DatasetUri)`), camera config = highest resolution then fps, `TARGET_FPS_60, TARGET_FPS_30` filter. Unchanged since |
| `5ef6d4c`, `4a894df`, `2fe889a` | 2026-10-07 .. 10-09 | BlazingBeam | `CaptureLogger` on a background thread, `meta.json`, IQA. Version used for the healthy October scans (local builds; exact commit per scan not recorded) |
| `d20392c` | 2026-10-11 | BlazingBeam | Coverage map fed from raw depth; overlay every 200 ms |
| `8f610dd` | 2026-10-12 | BlazingBeam | `camera.csv` (per-frame `getImageMetadata()`), `anchors.csv`: `session.createAnchor(camera.getPose())` every 10 s (max 40), logged at 5 Hz |
| `915fc6d` | 2026-10-18 | UmairisHuman | Camera background drawn during recording too (before, the GL thread returned before drawing it) |
| `b75e016` | 2026-10-18 | UmairisHuman | Gallery, trim (MediaMuxer on a copy, `ScanDetailActivity`), upload; no session change |
| `6d0cab5` | 2026-10-26 | BlazingBeam | `configureSession()`: `-setLightEstimationMode(ENVIRONMENTAL_HDR)` `+setLightEstimationMode(DISABLED)`; `+setPlaneFindingMode(HORIZONTAL_AND_VERTICAL)` (default was horizontal); instant placement always `DISABLED` (was `LOCAL_Y_UP` when enabled in the menu); demo pawn / tap anchors removed |
| `7a296f5`, `9e4fb0c` | 2026-11-06 | UmairisHuman | Update checker, package name; upload of camera.csv / anchors.csv / lens files |
| `9592c59` .. `860fc09` | 2026-11-12 | UmairisHuman | USB upload, move to `android/`, light UI, `iqa_ms`, update check on start; no session change |
| `c0d6b07` | 2026-11-14 | BlazingBeam | Blur warning / vibration |
| `f5255aa` | 2026-11-15 | BlazingBeam | `FeatureMap` (steady dots, preview only), coverage dots drawn by the GL renderer every frame, depth named and posed by `depth.getTimestamp()` + `depth/timestamps.csv` |
| `1c7d6c3`, `bb23a4a` | 2026-11-28, 12-01 | BlazingBeam | Usability pass, then reverted for the merge (app held at v0.3.10) |
| `a75b79d`, `7fa4d11` | 2026-11-30 | UmairisHuman | Guidance planner / live guidance (UI only) |

Not changed at any time: camera config choice (`applyCameraSettings`), depth mode (`AUTOMATIC` when supported), focus
(ARCore default; `camera.csv` shows a constant 1.00 dioptre on both phones), update mode, recording settings,
`poses.csv` / `tracking.csv` format and timestamp (`frame.getTimestamp()`), IMU (never logged by the app). No
MediaRecorder / SharedCamera / Camera2 capture runs alongside ARCore; the only Camera2 use is reading
`CameraCharacteristics` once per recording. ARCore image stabilisation (`EisSettings`) is sample code never enabled.

Which app version made which scan (from the files present, not from a record): October scans: local builds of
2026-10-07 .. 10-09 (no `camera.csv`); `scan_009` and the Infinix scans #5 - #8: `iqa_ms` in `quality.csv` but no
`depth/timestamps.csv` -> v0.3.7 or a local build between 2026-11-12 and 2026-11-15; `scan_014`: has
`depth/timestamps.csv` -> v0.3.8 or later.

## 3. Data side (question 2)

### 3.1 Per recording

Recording time = `creation_time` in `dataset.mp4` (UTC). `meta.json` is identical in every field except `device` for
all recordings that have it: `cpu_image_size` [1920, 1080], `texture_size` [1920, 1080], `fps_range` [30, 30],
`intrinsics_image_dimensions` [1920, 1080], same `pose_convention` and `depth_format` text. So `meta.json` shows no
change; the change is in fields it does not record.

| Recording | Device | Recorded (UTC) | ARCore service | Phone build | ARCore fx, fy, cx, cy (poses.csv) | TRACKING share (tracking.csv) | Failure reasons (frames) | mp4 frames with an ARCore pose |
|---|---|---|---|---|---|---|---|---|
| roomAttemptSadness | realme RMX5111 | 2026-09-26 12:25 | 1.56.262080393 | V.R4T2.3cea5c9 | 1564.9, 1561.2, 980.1, 545.2 | no tracking.csv | - | 97.6 % |
| roomAttemptSadness2 | realme | 2026-10-07 10:13 | 1.56.262080393 | V.R4T2.48dd70d | 1566.6, 1560.5, 975.9, 542.8 | 92.6 % | INSUFFICIENT_FEATURES 575 | 83.9 % |
| newRoomAttemptSadness | realme | 2026-10-10 13:18 | 1.56.262080393 | V.R4T2.48dd70d | 1564.1, 1557.9, 979.7, 543.0 | 100.0 % | - | 98.1 % |
| scan_3028a4de8fa0 | realme | 2026-11-12 08:20 | **1.57.262640293** | V.R4T2.48dd70d | **1516.4, 1523.8**, 962.0, 543.0 | 97.8 % | INSUFFICIENT_FEATURES 113 | 88.0 % |
| scan_009_057ed3beb4fc | realme | 2026-11-14 15:08 | **1.57.262640293** | V.R4T2.48dd70d | **1693.2, 1679.6, 1052.5, 526.6** | **36.3 %** | INSUFFICIENT_FEATURES 3473, INSUFFICIENT_LIGHT 83 | **35.9 %** |
| scan_014_f00644930565 | realme | 2026-12-03 08:08 | **1.58.263130293** | V.R4T2.25c3663 | **1734.2, 1704.9, 1024.7, 518.3** | 100.0 % | - | 99.5 % |
| scan_005_4aadb16181d9 | Infinix X6833B | 2026-11-16 05:38 | 1.57.262640293 | 250217V908 (Android 14) | **1376.7, 1596.8**, 945.4, 542.2 | 100.0 % | - | 98.3 % |
| scan_006_1e457a214ce1 | Infinix | 2026-11-16 05:51 | 1.57.262640293 | same | same | 100.0 % | - | 98.1 % |
| scan_007_e6d4f090f88e | Infinix | 2026-11-16 05:57 | 1.57.262640293 | same | same | 100.0 % (1 frame PAUSED) | - | 97.7 % |
| scan_008_7b486c855ed6 | Infinix | 2026-11-16 05:45 | 1.57.262640293 | same | same | 100.0 % | - | 99.1 % |

ARCore's intrinsics are constant within each recording (1 distinct value per `poses.csv`). The ARCore SDK string in
every MP4 is 1.54.260760000 (the app's SDK). `ARCoreAccuracyTest(_2)` (2026-09-14) used a 640x480 CPU image and an
older MP4 layout; left out.

SfM self-calibration (COLMAP OPENCV model, `report.json` / `cameras.txt`):

| Run | fx, fy | cx, cy | ARCore fx, fy of that scan |
|---|---|---|---|
| roomAttemptSadness2 `work_auto1_sfm` | 1568.4, 1570.8 | 975.9, 542.8 (held) | 1566.6, 1560.5 |
| newRoomAttemptSadness `work_auto1_sfm` / `work_v9e2e_sfm` | 1571.5, 1565.0 / 1573.3, 1566.6 | held | 1564.1, 1557.9 |
| scan_3028 `work_q3_sfm` | 1575.5, 1565.4 | held | 1516.4, 1523.8 |
| scan_009 `work_auto11_sfm` (pp refined) | 1568.4, 1560.8 | **971.4, 551.1** | 1693.2, 1679.6 (cx 1052.5) |
| scan_009 `work_v9pf_sfm` (pp held) | 1672.7, 1599.2 | 1052.5, 526.6 | same |
| scan_014 `work_q3_sfm` | 1578.1, 1567.7 | 1024.7, 518.3 (held at ARCore's) | 1734.2, 1704.9 |
| scan_007 `work_q3_sfm` (Infinix) | 1426.3, 1448.7 | 945.4, 542.2 (held) | 1376.7, 1596.8 |
| scan_008 `work_q3_sfm` (Infinix) | 1427.9, 1438.4 | held | same |

Camera metadata (`camera.csv`, only scans from v0.3.5+ uploads): realme `scan_009` / `scan_014`: exposure median
20.0 ms (p90 30.0), frame duration 33.35 ms, rolling-shutter skew 19.52 ms, ISO 689 / 615. Infinix: exposure median
2.3 - 20 ms, rolling-shutter skew 28.21 ms, frame duration reported 33.35 ms but frames actually arrive every
35.7 - 38.5 ms (28.0 fps in `tracking.csv`; 26.9 - 28.6 fps video), although `fps_range` is [30, 30].

### 3.2 ARCore's stored calibration (MP4 `moov/uuid`, `moov/trak/uuid`)

Field meanings are inferred (they reproduce `poses.csv` exactly: 640x480 focal x 3 = 1920x1080 focal, cy x 3 - 180),
not documented by Google. "f32" = every value is exactly a float32.

| Recording | 640x480 focal | pp | IMU->camera translation (m) | accel scale | gyro scale | gyro bias (rad/s) | precision |
|---|---|---|---|---|---|---|---|
| roomAttemptSadness (1.56) | 521.64, 520.41 | 326.38, 241.40 | 0.0183, 0.0014, -0.0040 | 1.004, 0.997, 0.987 | 1.001, 0.999, 0.997 | -0.0011, -0.0008, -0.0009 | double |
| roomAttemptSadness2 (1.56) | 522.20, 520.16 | 324.98, 240.58 | 0.0182, 0.0014, -0.0039 | 1.004, 0.997, 0.987 | 1.001, 0.999, 0.998 | -0.0020, 0.0031, 0.0000 | double |
| newRoomAttemptSadness (1.56) | 521.35, 519.29 | 326.24, 240.65 | 0.0183, 0.0014, -0.0038 | 1.004, 0.997, 0.987 | 1.001, 1.000, 0.998 | -0.0001, 0.0011, 0.0005 | double |
| scan_3028 (1.57) | 505.47, 507.94 | 320.34, 240.66 | 0.0194, 0.0010, -0.0098 | 1.012, 1.004, 0.997 | 1.000, 0.999, 1.002 | -0.0001, 0.0001, 0.0009 | double |
| scan_009 (1.57) | 564.39, 559.87 | 350.49, 235.19 | 0.0042, 0.0161, **-0.0702** | **0.916, 0.900**, 0.999 | 1.005, 1.001, 0.990 | -0.0067, 0.0082, 0.0015 | f32 |
| scan_014 (1.58) | 578.08, 568.30 | 341.24, 232.44 | 0.0106, 0.0056, **-0.0717** | **0.916, 0.900**, 0.999 | 1.005, 1.001, 0.989 | 0.0202, -0.0042, 0.0004 | f32 |
| Infinix #5 - #8 (1.57, identical in all four) | 458.91, **532.27** | 314.80, 240.40 | -0.0140, -0.0017, -0.0287 | 0.999, **0.901**, 0.962 | **0.966**, 1.019, 1.009 | 0.0423, 0.0118, -0.0199 | f32 |

The lens distortion in this box is the same double-precision value on every realme recording (0.1062, -0.3237,
-0.0032) and the noise densities are the same device-profile constants; only focal, principal point, extrinsics and
IMU scale / bias moved. Whether ARCore writes these values at session start or at the end is not known; `poses.csv`
shows the same intrinsics from the first frame.

### 3.3 IMU in the MP4 (both phones)

| Recording | Sensor types (gyro / accel) | Gyro rate | Gyro dt p1 / p99 / max (ms) | IMU start / end vs frames (ms) | Stored gyro bias (rad/s) |
|---|---|---|---|---|---|
| realme, all six | 16 / 35 (uncalibrated) | 201.2 Hz | 4.97 / 4.97 / 5.0 - 19.9 | starts 42 - 118 after the first frame, ends 81 - 134 after the last | about (-0.0015, 0.0007, -0.0015), 0.1 deg/s |
| Infinix #5 - #8 | 16 / 35 (uncalibrated) | 210.7 - 210.8 Hz | 4.74 / 4.75 / 4.8 | 60 - 73 / 106 - 127 | (0.0415, 0.0163, -0.0057), 2.6 deg/s |

Each sample has two timestamps: field 6 (regular, same clock as ARCore's frame timestamps; used by `imu.py`) and
field 7 (bursty, about 74 - 103 ms later in another clock; arrival time). Gyro and accelerometer share field-6 times.
No change between October and November on the realme apart from the calibration above.

## 4. Is the Infinix IMU wrong? (question 3)

### 4.1 Gyro against ARCore poses at 30 Hz (`q3_arcore.py`; no video pts, no SfM)

Offset searched over +-500 ms (4 ms, then 0.5 ms steps); Kabsch rotation; then per-IMU-axis scale and bias (trimmed
least squares, in-sample).

| Recording | Best offset | R imu->cam (GL) | Residual raw / bias only / scale+bias (deg/s) | Fitted scale (IMU x, y, z) | Fitted bias (rad/s) |
|---|---|---|---|---|---|
| roomAttemptSadness | 0.0 ms | [[0,-1,0],[1,0,0],[0,0,1]] | 0.33 / 0.23 / 0.20 | 0.999, 1.007, 1.011 | -0.0017, 0.0011, -0.0009 |
| roomAttemptSadness2 | 0.0 ms | same | 0.27 / 0.22 / 0.21 | 1.000, 1.003, 1.012 | -0.0005, -0.0003, -0.0008 |
| newRoomAttemptSadness | 0.0 ms | same | 0.26 / 0.23 / 0.20 | 1.001, 1.006, 1.011 | -0.0007, 0.0003, -0.0008 |
| scan_3028 | -0.5 ms | same | 2.53 / 2.24 / 1.26 | **1.073, 1.098**, 1.053 | 0.0013, -0.0063, -0.0017 |
| scan_009 | +0.5 ms | same | 2.09 / 1.98 / 0.91 | **1.087, 1.115**, 0.992 | -0.0005, -0.0045, 0.0000 |
| scan_014 | 0.0 ms | same | 1.45 / 1.07 / 0.27 | **1.098, 1.112**, 1.023 | -0.0007, -0.0001, -0.0027 |
| scan_005 (Infinix) | 0.0 ms | same | 2.73 / 0.72 / 0.46 | 1.003, 1.075, 1.045 | **0.0415, 0.0170, -0.0058** |
| scan_006 | -1.5 ms | same | 2.38 / 0.96 / 0.77 | 0.990, 1.083, 1.050 | 0.0368, 0.0199, -0.0066 |
| scan_007 | 0.0 ms | same | 2.81 / 0.96 / 0.67 | 0.999, 1.095, 1.048 | 0.0395, 0.0159, -0.0047 |
| scan_008 | 0.0 ms | same | 2.26 / 0.93 / 0.70 | 0.994, 1.076, 1.044 | 0.0371, 0.0193, -0.0062 |

- No clock offset (0 +- 1.5 ms), same axis mapping on both phones, no sign flip; sample rate consistent with the
  timestamps. The fitted Infinix bias matches the bias stored in the MP4 (scan #5: 0.0415, 0.0170, -0.0058 vs 0.0415,
  0.0163, -0.0057).
- The 4 - 11 % "scale" on the Infinix and on the November / December realme scans is ARCore's rotation disagreeing
  with the gyro, not the gyro: SfM agrees with the bias-corrected Infinix gyro to 0.29 deg at 5 s (4.2), and in
  October ARCore agreed with the realme gyro to 1 %.

### 4.2 SfM and ARCore at keyframes (`gyro_long_bias.py` = `dataset/gyro_long.py` + the stored bias removed)

| Path | Gyro | confirmed | tilt median (deg) | gyro error 5 / 15 / 30 / 60 / 120 s (deg) | `check()`: offset, bias, R off permutation, 1 s pair error |
|---|---|---|---|---|---|
| scan #7 SfM | as recorded | 7 / 1023 | 7.86 | 4.87 / 12.98 / 21.50 / 27.29 / 28.35 | +70 ms, 1.25 deg/s, 0.142, 1.15 deg |
| scan #7 SfM | minus stored bias | **1009 / 1023** | 1.66 | **0.29 / 0.44 / 0.62 / 0.81 / 1.18** | +80 ms, 0.04 deg/s, 0.007, 0.17 deg |
| scan #7 ARCore | as recorded | 1 / 987 | 5.63 | 4.41 / 10.53 / 16.35 / 24.32 / 29.34 | +0 ms, 1.69 deg/s, 0.160, 1.36 deg |
| scan #7 ARCore | minus stored bias | 362 / 987 | 2.00 | 1.93 / 5.05 / 7.71 / 14.32 / 21.22 | +0 ms, 0.09 deg/s, 0.007, 0.27 deg |
| scan_014 SfM (realme) | as recorded | 1039 / 1092 | 1.53 | 0.35 / 0.94 / 2.49 / 3.13 / 2.32 | +35 ms, 0.08 deg/s, 0.028, 0.11 deg |
| scan_014 SfM | minus stored bias | 1038 / 1092 | 1.55 | 0.30 / 0.79 / 2.47 / 2.91 / 2.34 | +30 ms, 0.04 deg/s, 0.025, 0.09 deg |
| scan_014 ARCore | as recorded | 269 / 1088 | 1.76 | 3.45 / 6.19 / 8.09 / 11.67 / 20.24 | +0 ms, 0.18 deg/s, 0.028, 0.44 deg |
| scan_014 ARCore | minus stored bias | 223 / 1088 | 1.75 | 3.48 / 6.26 / 8.47 / 12.81 / 20.43 | +0 ms, 0.10 deg/s, 0.026, 0.43 deg |

On the realme the bias correction changes little (as expected for 0.1 deg/s), so P1 is safe there; the realme's
ARCore error is not a bias problem.

The coordinator's figure for scan #7 SfM was 5.2 / 30 deg; this run gives 4.87 / 28.35 with the same script logic
(`work_q3` + `work_q3_sfm/sparse/0`); the work / sparse folders used for the earlier figure were not recorded.
`check()`'s time offset for SfM (+70 / +80 ms) is the video-pts offset of 4.3 (-78 ms), as expected.

Why the current check fails: with a 2.6 deg/s bias left in, `check()`'s Kabsch fit absorbs part of the bias into the
camera-IMU rotation (8 deg off the clean axis permutation) and the trimmed least-squares bias after it finds only
1.25 deg/s. A first-half fit of per-axis scale and bias against SfM (`q3_sfm.py`) did not fix it either (second half
6.34 / 17.34 deg) because it kept `check()`'s wrong rotation. Removing the bias *before* the fit is what works.

### 4.3 Video pts vs real frame times (`ptscheck2.py`)

The pipeline gives keyframe k the time `pts[k]` of the video stream (`common.Capture.pts`). The per-frame metadata
track (stream 1, one message per video frame) holds the sensor timestamp, which matches `tracking.csv` to about
-0.5 .. -1.5 ms.

| Recording | pts - (ARCore ts - t0), median | IQR around median | p99 | frame spacing real / pts |
|---|---|---|---|---|
| roomAttemptSadness2 | -47.0 ms | -4.3 .. 5.7 | 98.8 | 33.32 / 33.30 ms |
| newRoomAttemptSadness | -61.4 ms | -2.2 .. 2.1 | 22.1 | 33.32 / 33.58 |
| scan_3028 | -82.0 ms | -3.8 .. 5.1 | 29.5 | 33.32 / 33.38 |
| scan_009 | -89.2 ms | -3.4 .. 3.9 | 24.3 | 33.32 / 33.46 |
| scan_014 | -32.3 ms | -3.5 .. 5.6 | 32.9 | 33.32 / 33.42 |
| scan_007 (Infinix) | -78.3 ms | -3.0 .. 4.9 | 87.6 | 35.74 / 36.70 |

Constant per scan (inside `check()`'s +-200 ms search), similar on both phones: not the cause of either problem, but a
few-percent of keyframes get a time 20 - 100 ms off (P3).

## 5. What is verified and what is not

Verified (measured today): ARCore service and firmware versions per recording; the stored calibration values; SfM
focal lengths; the ARCore-vs-gyro fits on 10 recordings; the bias test on scan #7; the app diffs.
Not verified: why ARCore 1.57+ produces these values (persisted online calibration is a hypothesis); whether clearing
ARCore's data or an October APK restores good tracking (T1 / T2 not done, needs the phone); the meaning of the MP4
calibration fields beyond focal / principal point (inferred from matching `poses.csv`); the bias fix on Infinix
scans other than #7 (#5, #6, #8 have no full SfM model here; scan #8 only `sensor_path`); scans #1 - #3 (Infinix,
not on this PC). The Infinix "fy" error could also be an ARCore device-profile problem independent of 1.57: no
pre-1.57 Infinix recording is on this PC to compare.

## 6. Scripts (scratchpad, not in the repo)

All read-only on `dataset/`, CPU only, in the session scratchpad: `dump_streams.py` (decodes every MP4 data track,
incl. per-frame metadata and the gyro bias field), `calib.py` (ARCore calibration and versions from `moov`),
`clocks.py`, `drift.py`, `imutable.py` (IMU timing), `csvstats.py` (tracking / camera / quality CSVs),
`ptscheck2.py` (video pts), `q3_arcore.py` (gyro vs ARCore poses), `q3_sfm.py`, `gyro_long_bias.py` (section 4.2).
If they are wanted for P1 / A1 or the T1 check, they should be copied into `src/arcore3dgs/` or `scripts/` in a
normal commit.
