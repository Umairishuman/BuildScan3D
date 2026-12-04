# Literature search for a possible paper: BuildScan 3D (2026-12-04)

Prepared 2026-12-04 by an AI agent working for Muhammad Tayyab. Read-only search; nothing was run on the GPU.

**How this was done.** Web searches on the technical topics only (no names or project names in queries). The column
"Checked" says how deep each work was verified: **abs** = abstract / landing page opened and read (arXiv, ISPRS, IAARC,
Aalto portal, PMC), **full** = the relevant section of the full text read, **snip** = only search-engine results
(title, venue and summary seen in several results, page not opened; well-known works such as ScanNet++, ARKitScenes,
Hilti, ConSLAM). Before citing a **snip** entry in a paper, open it. Numbers quoted from papers are the papers' own
numbers, copied from the page that was opened. No BuildScan numbers are given here: they must come from
TRAINING.md / runs.tsv / P&S when the paper is written.

**Limits of this search.** About 45 searches and 35 page reads in one session. Paywalled journals (Elsevier, ASCE,
Springer) were not opened beyond what the search engine showed, so construction-journal coverage (Automation in
Construction, J. Computing in Civil Engineering) is the weakest part. "No prior work found" below means "not found in
this search", not "does not exist". Before submission, do one more pass in Google Scholar / Scopus on the chosen angle.

---

## 1. Summary: which angles are most publishable

| Rank | Angle (candidates combined) | Verdict | Why |
|---|---|---|---|
| 1 | **"Trust nothing from the phone": cross-checking SfM, the phone's AR poses and the raw IMU against each other, and routing the pipeline from the result** (candidates 1 + 3, our findings (a) and (c)) | **Open gap (partly done in pieces)** | Pieces exist: gravity-magnitude / timing-drift gates for IMU scale on a 360 camera (Cuttini et al. 2026), gravity priors with refinement of "error-prone gravity" in global SfM (Pan et al. 2024), ground-truth-free SfM quality (Fontan et al. 2024), pre-SfM capture screening (PoolNet 2025), ARCore/ARKit accuracy benchmarks (ADVIO 2018, Kim et al. 2022). **Not found:** any work that treats the AR framework's own poses as a possibly faulty sensor, detects that they drift against the gyro (e.g. after an app update) while SfM agrees, or that diagnoses which of the three sources is wrong. That observation is ours and is concrete. |
| 2 | **Metric scale with a verdict: fuse independent scale sources (AR Sim3, IMU, monocular depth, windows, doors, brick courses) with uncertainty, and say "verified / not verified / wrong"** (candidate 2, finding (b)) | **Partly done, recently.** Must be positioned against METRIC-GS | METRIC-GS (Yang & Choi, arXiv 2026-11-04) already does *selective* (abstaining) metric scale for indoor 3DGS from semantic size priors (doors, tables, floor-to-ceiling), with robust ML fusion and an inlier-mass abstention test. Cuttini et al. 2026 compare IMU scale with AR-pose scale and LiDAR. Object-size scale priors are old (Frost et al. 2016, Sucar & Hayet 2017, Zhang et al. 2020, Kadamen & Sithole 2016). **Still open:** fusing *sensor* sources (AR, IMU) with *semantic* sources (doors, bricks, windows) and *depth* in one uncertainty model, a verdict that can also say "wrong scale" (not only abstain), and construction-specific objects (brick courses in bare masonry). |
| 3 | **Dataset + accuracy study: phone video + ARCore poses + raw IMU of South-Asian built sites (rooms, lecture halls, bare-brick sites) with measured dimensions, and an accuracy study of 3DGS-derived measurements** (candidates 5 + 6) | **Open gap for the data; partly done for the method** | Indoor phone datasets with good ground truth are iPhone / LiDAR, in Europe/US homes and offices (ARKitScenes, ScanNet++, MuSHRoom). Construction datasets use LiDAR rigs, not phones (Hilti 2021–2023, ConSLAM). ADVIO has ARCore poses but no construction and no dimensions. No South-Asian construction 3D dataset was found; the OpenConstruction survey of 51 datasets does not mention geography in its abstract. Accuracy studies of Gaussian splats exist for buildings from outside (McNally et al. 2026) and rooms (DN-Splatter / AGS-Mesh on MuSHRoom), not for active construction interiors from non-LiDAR phones. |

**Not recommended as a main contribution:** repetitive structures (candidate 4). Well covered (Doppelgangers ICCV 2023,
Doppelgangers++ CVPR 2025, XDG arXiv 2026, Heinly 2014, Wilson & Snavely 2013, TC-SfM 2022, review by Perda et al.
2025), and using VIO pose priors to reject false matches is already published (Jiang et al., ICIT 2021). Our lecture-hall
seat case can be a figure / failure example inside paper 1 or 3.

### Recommended combination

A single paper "**Self-verifying smartphone reconstruction of built environments**" built on angle 1 + angle 2, with the
dataset of angle 3 as the evaluation set, is the strongest story: *the pipeline checks its sensors, its camera solution
and its scale, and it says when it cannot be trusted*. If time is short, angle 3 alone (dataset + accuracy study) is the
lowest-risk paper for a construction venue (ISARC / CV4AEC / ISPRS), because its value does not depend on beating a
method.

### Experiments each angle needs (ground truth first)

**Angle 1: sensor / pose self-verification and routing**
- *Ground truth needed:* for each capture, which source is wrong. Two ways to get it:
  1. **Controlled corruption (cheap, convincing):** take good captures and inject known faults: IMU time offset
     (e.g. 10–200 ms steps), axis swap / sign flip, gyro bias, slow yaw drift added to the AR poses, wrong gravity.
     Report detection rate vs. false-alarm rate (ROC) per fault type and size. This is fully reproducible on existing data.
  2. **Real faults with an independent reference:** the realme ARCore-vs-gyro drift case and the second phone's IMU case,
     plus captures with an independent rotation reference (e.g. AprilTags / checkerboard visible at start and end, or a
     tripod with known rotation steps) so "who is right" is measured, not inferred.
- *Downstream effect:* show that routing on the verdict (normal SfM / IMU-chain / densify) lowers final error
  (room dimensions vs tape / laser distance meter) compared with always running one route.
- *Baselines:* plain COLMAP / GLOMAP reports (registered images, reprojection error), the gravity-magnitude gate of
  Cuttini et al., Fontan et al.'s ground-truth-free score if it can be run.
- *Must report:* phones, Android / ARCore versions (the app-update effect is the hook), number of captures per phone.

**Angle 2: scale with a verdict**
- *Ground truth needed:* tape and laser-distance-meter measurements of room width / length / height, door heights,
  window sizes and brick-course heights, repeated (≥2 people or ≥2 readings) so their own uncertainty is known.
- *Evaluation:* per-source scale error and its predicted uncertainty (is the uncertainty calibrated?); fused error;
  a **risk–coverage curve** (error of scenes accepted vs. fraction accepted) in the same form METRIC-GS uses, so the two
  can be compared directly; rate of "wrong scale" verdicts that were really wrong.
- *Baselines:* ARCore Sim3 alone, IMU alone (Mustaniemi et al. style), monocular metric depth alignment alone, a
  door-height heuristic, and ideally METRIC-GS's estimator or MASt3R if code is available.
- *Construction-specific part:* brick-course scale needs the local standard brick + mortar course height **measured on
  site** (do not use a nominal value without measuring); report how often courses are detectable (plastered walls hide them).

**Angle 3: dataset + accuracy study**
- *Ground truth needed:* at minimum tape / laser-distance-meter dimensions with stated repeatability; better, a few
  control distances or a terrestrial laser scan of 2–3 scenes (borrowed scanner or total station) so point-to-surface
  errors can be given, as in MuSHRoom / ScanNet++. Without a scan, the paper must say "dimensions only".
- *Content:* per scene: video, ARCore poses, raw IMU, device / OS / ARCore version, capture instructions, measured
  dimensions, scene type (room / hall / bare-brick site), consent / privacy handling (faces, sites).
- *Benchmark:* SfM success rate, scale error, room-dimension error of 3DGS / mesh / floor plan, per scene type; show where
  the existing methods fail (featureless walls, repetitive seats, bare brick, dust / low light).
- *Licence and release:* decide where the data is hosted (R2 is capped at 10 GB, D-077; a dataset needs Zenodo or
  similar).

---

## 2. Candidate tables

### Candidate 1: self-verification / failure detection of SfM or VIO with IMU (gravity, gyro); choosing visual vs inertial; reliability of phone reconstruction

| Work | Venue, year | What it does | Overlap with us | Checked |
|---|---|---|---|---|
| Cuttini, Di Tommaso, Antoniacomi, Simonetti, *Metric Scale for Insta360 Structure-from-Motion from the Camera's Embedded IMU* | arXiv 2610.35554, 2026-10 | Linear visual-inertial scale from SfM poses + 1 kHz IMU of a 360 camera. **Failure gates:** runs with recovered gravity outside 9.3–10.3 m/s² discarded ("wrong timing model, wrong camera-IMU rotation or defective reconstruction"); failure if timing drift > 60 ms, standard error > 2.5 % or < 4 usable runs. Compares with ARKit/ARCore-pose scale and LiDAR. | Closest to our self-checks: uses IMU physics to reject bad solutions. But checks only the scale solve, on a 360 camera; does not check gyro vs camera rotation, does not test the AR poses themselves, no routing. | full (sec. 3.5–4.2) |
| Pan, Pollefeys, Baráth, *Gravity-aligned Rotation Averaging with Circular Regression* | ECCV 2024 (arXiv 2410.12763) | Uses phone/IMU gravity in global SfM rotation averaging (in GLOMAP); includes a mechanism to refine error-prone gravity. | Uses gravity as a *prior*, we use it as a *check*. Their gravity refinement is relevant to (c). | abs |
| Fontan, Civera, Fischer, Milford, *Look Ma, No Ground Truth! Ground-Truth-Free Tuning of SfM and Visual SLAM* | arXiv 2412.01116, 2024 | Ground-truth-free quality estimate from sensitivity to image noise; correlates with GT benchmarks. | Another way to judge an SfM result without GT; no inertial data. Possible baseline. | abs |
| Kaul, Luna, Arora, *PoolNet: Deep Learning for 2D to 3D Video Process Validation* | arXiv 2512.05362, 2025 | Classifies frames/scenes as fit or unfit for SfM before running it. | Pre-SfM screening of crowd captures; no sensor checks. | abs |
| Palanisamy et al., *When pose graphs are not enough: a failure analysis of pose-graph-based camera estimation for Gaussian splatting* | arXiv 2610.14090, 2026 | Manual post-mortem of pose-graph failures for drone 3DGS; suggests Sim(3) and uncertainty-aware weights. | Failure analysis but manual, drone/GPS, no IMU checks. | abs |
| Troiani et al., 2-point RANSAC with gyroscope data | ICRA 2014 | Uses gyro rotation to test motion hypotheses / reject outliers in VO. | Gyro-vs-vision consistency at the matching level (old, per frame), not whole-solution verification. | snip (EPFL record) |
| Patent US10890600B2, *Real-time visual-inertial motion tracking fault detection* | Google patent | Sub-detectors that flag when a VIO estimator fails (e.g. IMU saturation). | Shows VIO fault detection is an industrial concern; patent, not peer-reviewed. | snip |
| Hasler, Blaser, Nebiker, *Implementation and First Evaluation of an Indoor Mapping Application Using Smartphones and AR Frameworks* | ISPRS Archives XLII-2/W17, 2019, doi 10.5194/isprs-archives-XLII-2-W17-135-2019 | AR-framework phone mapping app; absolute 3D tracking accuracy ≈ 1 % of travelled distance, local accuracy sub-decimetre. | Reliability numbers for phone AR tracking indoors; no self-check. | abs |

**Gap judgment: partly done → open for our specific contribution.** IMU-based sanity gates exist for scale estimation
(Cuttini 2026) and gravity is used as a prior in SfM (Pan 2024). Not found: (i) a three-way consistency test between
SfM, AR-framework poses and raw IMU that tells *which* source failed; (ii) automatic routing between a visual pipeline,
an IMU/AR-pose chain for featureless rooms, and densification, driven by that test; (iii) an evaluation on
consumer phones across OS / ARCore versions.

### Candidate 2: metric scale for phone / monocular reconstruction, and its verification

| Work | Venue, year | What it does | Overlap with us | Checked |
|---|---|---|---|---|
| Yang, Choi, *METRIC-GS: Selective Metric-Scale Estimation for 3D Gaussian Splatting* | arXiv 2611.06020, 2026-11-04 | Scale for indoor 3DGS from semantic size priors (doors, tables, floor-to-ceiling gap) fused by robust ML; **abstains** when inlier mass is low and routes refusals to MASt3R. 47 ScanNet++ scenes (laser GT), 13 own phone/drone captures, 5 scenes with tape-measured ceilings. Mean error 16.6 % overall, 9.3 % on the 28 scenes it acts on; reports a door-heuristic baseline (door error 21 cm vs 35 cm median). | **Strongest overlap with our scale verdict.** Differences: no sensor sources (AR, IMU), no "wrong scale" verdict, no construction objects (bricks), ScanNet++ homes/offices. Must be cited and compared. | abs (door numbers: snip) |
| Cuttini et al. 2026 (above) | arXiv 2610.35554 | IMU scale vs AR-pose scale vs LiDAR: AR-pose scale MAE 1.94 %, IMU 0.81 % on 9 LiDAR surveys; on 50 production surveys the two agree to 2.3 % SD. | Two independent sensor sources compared, with failure gates. No semantic sources, no fusion verdict. | full |
| Mustaniemi, Kannala, Särkkä, Matas, Heikkilä, *Inertial-Based Scale Estimation for SfM on Mobile Devices* | arXiv 1611.09498 (IROS 2017: check) | Phone IMU → metric scale of SfM, frequency domain, robust to timestamps; ≈ 1 % scale error. | Our IMU scale source. | abs |
| Ham, Lucey, Singh, *Hand Waving Away Scale* | ECCV 2014, doi 10.1007/978-3-319-10593-2_19 | IMU scale for SfM on smart devices; which motions give good scale; when enough data is collected. | Classic IMU-scale reference. | snip (several index pages) |
| Frost, Kähler, Murray, *Object-aware bundle adjustment for correcting monocular scale drift* | ICRA 2016 (journal version: Frost, Prisacariu, Murray, IEEE T-RO 34(3) 2018) | Object size expectations in BA fix monocular scale. | Object-size scale prior. | snip (ORA + catalogue) |
| Sucar, Hayet, *Probabilistic Global Scale Estimation for MonoSLAM Based on Generic Object Detection* | CVPR 2017 Workshop on Visual Odometry (arXiv 1705.09860) | Bayesian global scale from class height priors of detected objects. | Probabilistic object-size scale. | abs |
| Zhang, Li, Liu, Fu, *Scale-aware Insertion of Virtual Objects in Monocular Videos* (Metric-Tree) | ISMAR 2020 (arXiv 2012.02371) | Bayesian global scale from a size database of 900+ categories. | Object priors with uncertainty, AR use case. | abs |
| Kadamen, Sithole, *Automatically Determining Scale Within Unstructured Point Clouds* | ISPRS Archives XLI-B3, 2016, doi 10.5194/isprs-archives-XLI-B3-617-2016 | Scale from height ratios of indoor objects (desks, chairs); max 3.96 % (2.93 cm) error. | Indoor known-size scale; no doors/bricks, single room. | abs |
| Barbas Laina et al., *Scalix: Uncertainty-Aware Scale-Consistent Monocular SLAM* | arXiv 2608.17553, 2026 | Per-frame scale uncertainty of depth foundation models as factors in a factor graph. | Uncertainty-aware fusion of monocular-depth scale; no sensors / objects. | abs |
| Aung, Kocur, Ding, Sattler, Kukelova, *DGSfM: Depth-Guided Scale-Aware Global SfM* | ACCV 2026 (arXiv 2607.09507) | Monocular depth as prior in global SfM, global scale averaging, depth-consistency pruning of false matches. | Depth as a scale source inside SfM (also relevant to candidate 4). | abs |
| Brick measurement by photogrammetry (e.g. ISPRS Archives XLII-2/W11 2019, Vimercate brickwork) | ISPRS 2019 | Measures individual bricks in point clouds for dating heritage walls. | Uses bricks as the *object measured*, not as a *scale reference*. | snip |

**Gap judgment: partly done.** Object-size scale and abstaining scale (METRIC-GS) exist; IMU-vs-AR scale comparison
exists (Cuttini). **Open:** one uncertainty model over sensor + semantic + depth sources with a three-way verdict
(verified / not verified / wrong); brick-course scale for bare masonry (no prior work found using brick courses as a scale
reference); evaluation on construction sites. Novelty claim must be framed against METRIC-GS (posted one month ago).

### Candidate 3: detecting bad sensor data (VIO drift, IMU timestamp / axis errors) in phone captures

| Work | Venue, year | What it does | Overlap with us | Checked |
|---|---|---|---|---|
| Cortés, Solin, Rahtu, Kannala, *ADVIO: An authentic dataset for visual-inertial odometry* | ECCV 2018 (arXiv 1807.09828) | iPhone + Pixel (ARCore) + Tango, indoor/outdoor, independent GT; compares ARCore, ARKit, Tango tracks. | Shows AR frameworks differ and fail; does not detect faults in the field. | abs |
| Kim, Kim, Song, Lee, Jung, Kim, *A Benchmark Comparison of Four Off-the-Shelf Proprietary VIO Systems* | Sensors 22(24):9873, 2022, doi 10.3390/s22249873 | ARKit, ARCore, T265, ZED 2. ARCore final drift e.g. 0.12 m over 145 m corridor but 3.98 m on stairs and 140 m on a 3 km road. | Evidence that ARCore drift is scene-dependent; no OS/version effect, no detection. | full (table 1) |
| Huai, Zhang, Yilmaz, *The Mobile AR Sensor Logger for Android and iOS Devices* (MARS logger) | IEEE Sensors 2019 (arXiv 2001.00470) | Logger aiming at best camera–IMU sync on phones; analyses sensor characteristics. | Our capture side has the same sync issues; no automatic quality verdict. | abs |
| Qin, Shen, *Online Temporal Calibration for Monocular Visual-Inertial Systems* | IROS 2018 (arXiv 1808.00692) | Estimates camera–IMU time offset online (VINS-Mono). | Tool for estimating offsets; not a data-quality screen. | abs |
| PoolNet 2025, Cuttini 2026 (above) | | Capture screening; gravity / timing-drift gates. | Partial. | |

**Gap judgment: open.** Offset estimation and AR-framework benchmarks exist, but not found: screening of *field* phone
captures for faulty AR poses or IMU logs, and no report of an AR framework's rotations drifting against the raw gyro
after a software update. Our observation (one phone: ARCore drifts vs gyro while SfM agrees with gyro; another phone:
both disagree with gyro → IMU logging suspect) is a publishable finding if it is shown on several captures with the
versions recorded and with an independent reference. Treat it as a measurement finding, not a general claim, until
repeated.

### Candidate 4: repetitive structures / doppelgangers, and inertial / pose priors against false matches

| Work | Venue, year | What it does | Overlap with us | Checked |
|---|---|---|---|---|
| Cai, Tung, Wang, Averbuch-Elor, Hariharan, Snavely, *Doppelgangers: Learning to Disambiguate Images of Similar Structures* | ICCV 2023 oral (arXiv 2309.02420) | Pair classifier same-surface vs look-alike; COLMAP integration, code public. | Directly applicable to rows of seats. | abs |
| Xiangli, Cai, Chen, Byrne, Snavely, *Doppelgangers++* | CVPR 2025 (arXiv 2412.05826) | MASt3R-feature classifier, everyday scenes, less threshold-sensitive. | Same. | snip (arXiv + CVF listing) |
| Chen et al., *XDG: Accelerated Visual Disambiguation* | arXiv 2608.29733, 2026 | Doppelganger classifier on Depth Anything 3 with LoRA; > 3× faster. | Uses DA3, which we already run. | abs |
| Heinly, Dunn, Frahm, *Correcting for Duplicate Scene Structure in Sparse 3D Reconstruction* | ECCV 2014, doi 10.1007/978-3-319-10593-2_51 | Post-hoc detection of duplicate-structure errors via conflicting observations. | Classic. | snip (UNC page) |
| Wilson, Snavely, *Network Principles for SfM: Disambiguating Repeated Structures with Local Context* | ICCV 2013 | Local visibility-graph context to find confusing tracks. | Classic. | snip (CVF page) |
| Wang et al., *TC-SfM: Robust Track-Community-Based SfM* | arXiv 2206.05866, 2022 | Track communities, ambiguous segment detection, merge. Search snippet says it uses indoor datasets with repetitive seating (Auditorium, Meetingroom); not confirmed in the abstract. | Very close scene type (repetitive seats). | abs (+ snip) |
| Jiang, Taira, Miyashita, Okutomi, *VIO-Aided Structure from Motion Under Challenging Environments* | ICIT 2021 (arXiv 2101.09657) | VIO poses as prior; geometric verification filters mismatches using the prior pair configuration; search snippet says it targets repetitive structures. | **Already does "pose prior rejects false matches".** Our ARCore-guided pair selection is close to this. | abs (+ snip) |
| Perda, Morelli, Remondino, *Orientation of ambiguous image sequences with similar and repeated structures* | ISPRS Archives XLVIII-1/W4, 2025, doi 10.5194/isprs-archives-XLVIII-1-W4-2025-95-2025 | Review + graph-based method for doppelgangers. | Up-to-date review to cite. | abs |

**Gap judgment: largely done.** Only a narrow addition remains (e.g. evaluating doppelganger classifiers vs AR-pose priors
on lecture halls). Use as a section or failure case, not as the headline.

### Candidate 5: 3DGS / NeRF for construction and building interiors; measurement accuracy; phone (non-LiDAR) accuracy

| Work | Venue, year | What it does | Overlap with us | Checked |
|---|---|---|---|---|
| McNally, Jabari, McGrath, Masry, *A Comprehensive Evaluation of the Spatial Accuracy of Building Gaussian Splatting* | ISPRS Annals XI-M-1-2026, doi 10.5194/isprs-annals-XI-M-1-2026-31-2026 | Two buildings; TLS, images, phone LiDAR, targets; image-based beats phone LiDAR; accuracy depends on poses, point cloud, iterations; 2DGS fewer floaters. | Accuracy study of splats vs TLS, but building exteriors, no construction, no phone-video-only pipeline. | abs |
| Jeon, Kulinan, Tran, Park, Park, *NeRF-Con: Neural Radiance Fields for Automated Construction Progress Monitoring* | ISARC 2024, doi 10.22260/ISARC2024/0149 | NeRF from handheld phone video on construction sites; compares with mobile / static LiDAR and BIM for progress. | Phone video + construction, but NeRF and progress, not dimensions / scale verification. | abs |
| Ren et al., *MuSHRoom: Multi-Sensor Hybrid Room Dataset for Joint 3D Reconstruction and NVS* | WACV 2024 (arXiv 2311.02778) | 10 rooms, iPhone + Azure Kinect, Faro laser GT. | Room-scale GT protocol to copy. | snip |
| Turkulainen, Ren, Melekhov, Seiskari, Rahtu, Kannala, *DN-Splatter: Depth and Normal Priors for Gaussian Splatting and Meshing* | WACV 2025 (arXiv 2403.17822) | Depth + normal priors for indoor 3DGS; evaluated on MuSHRoom vs Faro GT. | Same family as our depth-prior / flat-surface 3DGS. | snip |
| Ren et al., *AGS-Mesh: Adaptive Gaussian Splatting and Meshing with Geometric Priors for Indoor Room Reconstruction Using Smartphones* | 3DV 2025, doi 10.1109/3DV66043.2025.00104 | Filters inconsistent depth/normal priors; scale-aware meshing; phone rooms. | Close method; uses phone depth sensors. | abs |
| Han et al., *LighthouseGS: Indoor Structure-aware 3DGS for Panorama-Style Mobile Captures* | WACV 2026 (arXiv 2507.06109) | Phone poses (AR) + monocular depth as rough priors, plane scaffold, drift correction. | Uses AR poses as priors like us; no metric accuracy study found in the abstract. | abs |
| Kim et al. 2022, Hasler et al. 2019 (above) | | Phone AR tracking accuracy. | | |

**Gap judgment: partly done.** Splat accuracy vs TLS exists for buildings (McNally 2026) and rooms (MuSHRoom-based
work); phone NeRF exists for construction progress (NeRF-Con). Not found: dimension accuracy of 3DGS / mesh / floor
plans from **non-LiDAR Android phones** on **active construction interiors** (bare brick, no plaster).

### Candidate 6: datasets (phone video + AR poses + IMU of built environments with measured dimensions)

| Dataset | Venue, year | Device / poses | GT | Construction? | Region | Checked |
|---|---|---|---|---|---|---|
| ARKitScenes (Baruch et al.) | NeurIPS 2021 D&B (arXiv 2111.08897) | iPad/iPhone LiDAR, ARKit | Laser scans, 3D boxes for furniture | No (homes) | Not stated | snip |
| ScanNet++ (Yeshwanth et al.) | ICCV 2023 (arXiv 2308.11417) | DSLR + iPhone RGB-D | Faro laser scans | No (indoor) | Europe (TUM) | snip |
| MuSHRoom (Ren et al.) | WACV 2024 | iPhone + Kinect | Faro laser | No (10 rooms) | Finland | snip |
| ADVIO (Cortés et al.) | ECCV 2018 | iPhone, Pixel ARCore, Tango, raw IMU | Inertial + fixation points | No (offices, mall, metro) | Finland | abs |
| Objectron (Ahmadyan et al.) | CVPR 2021 (arXiv 2012.09988) | Phone video with ARKit/ARCore session metadata (poses, planes) | 3D boxes, metric | No (objects) | Multi-country (not checked) | snip (CVF + blog) |
| Hilti SLAM Challenge 2021/2022/2023 (Helmberger et al.; Nair et al.) | RA-L 2022 (arXiv 2109.11316); arXiv 2404.09765 | Handheld multi-camera + IMU + LiDAR rig | Total station / TLS, mm control points | **Yes** | Europe | snip |
| ConSLAM (Trzeciak et al.) | ECCV 2022 W / J. Comput. Civ. Eng. | Handheld camera + LiDAR + IMU | TLS scan | **Yes** (one site, monthly) | UK | snip |
| OpenConstruction survey (Xiong et al.) | arXiv 2508.11482, 2025 | Catalogue of 51 open visual construction datasets (2005–2024) | – | – | Geography not discussed in abstract | abs |

**Gap judgment: open, with caveats.** No dataset found that combines (i) consumer **Android** phone video, (ii) the
phone's **ARCore poses and raw IMU**, (iii) **construction / bare-brick** and public interiors (lecture halls), (iv)
**South Asia**, (v) measured dimensions. The caveat: tape-measured dimensions are a much weaker GT than the laser
scans of ScanNet++ / MuSHRoom / Hilti; reviewers will ask for at least repeated laser-distance-meter readings and ideally a
few scanned scenes. The novelty is the setting and the sensor logs, not the GT quality, and the paper should say so.

---

## 3. Venues

| Venue | Scope (what we found) | Deadline status | Fit |
|---|---|---|---|
| **ISARC 2027** (44th Int. Symposium on Automation and Robotics in Construction), Odense, Denmark, 2027-06-28 – 07-01 | Automation and robotics in construction; NeRF-Con (phone video, construction) was published at ISARC 2024. | **Full paper 2026-12-10** (IAARC page, read 2026-12-04), notification 2027-03-14. Six days from today: only feasible with an existing draft. | Angles 3, 2 |
| **CV4AEC workshop at CVPR** ("Computer Vision for the Built World") | 2026 edition (5th): as-built data, multimodal scene understanding (3D, imagery, sensors), benchmarking. Archival 8 pages, non-archival 4 pages. | 2026 deadlines were archival 2026-03-15, non-archival 2026-04-15. **2027 edition: check** (not announced when searched). | Angles 1+2, 3 |
| **ISPRS Geospatial Week 2027**, Warsaw, 2027-09-19 – 24 (ISPRS Annals / Archives) | Photogrammetry; most accuracy studies above (McNally 2026, Hasler 2019, Perda 2025, Kadamen 2016) are in ISPRS Annals / Archives. | Call for papers opens 2026-12-01 per ISPRS announcement; **paper deadlines: check** (workshop-specific). Possibly the last Geospatial Week (annual congress from 2029). | Angles 3, 2, 1 |
| **EC3** (European Conference on Computing in Construction) | Computing in construction; 2026 edition in Corfu, July 2026, double-blind full papers. | **2027: check** (no call found). | Angle 3 |
| **Automation in Construction** (Elsevier) / **J. Computing in Civil Engineering** (ASCE) | Journals; construction NeRF work appears in Automation in Construction (per search snippet), ConSLAM in J. Comput. Civ. Eng. | Rolling submission; long review (**check** current times). | Full version after a conference paper |
| **arXiv** (cs.CV / cs.RO) | Preprint. | Any time. | Post first to fix the date of the ARCore-drift finding and the scale-verdict method, since close work (METRIC-GS, Cuttini) appeared in Oct–Nov 2026 |

Not available this cycle: 3DV 2027 (paper deadline was 2026-08-28).

---

## 4. References (all opened as stated in the tables)

1. Cuttini D., Di Tommaso D., Antoniacomi A., Simonetti L. Metric Scale for Insta360 Structure-from-Motion from the Camera's Embedded IMU. arXiv:2610.35554, 2026. https://arxiv.org/abs/2610.35554
2. Pan L., Pollefeys M., Baráth D. Gravity-aligned Rotation Averaging with Circular Regression. ECCV 2024. https://arxiv.org/abs/2410.12763
3. Fontan A., Civera J., Fischer T., Milford M. Look Ma, No Ground Truth! Ground-Truth-Free Tuning of Structure from Motion and Visual SLAM. arXiv:2412.01116, 2024. https://arxiv.org/abs/2412.01116
4. Kaul S., Luna J., Arora S. PoolNet: Deep Learning for 2D to 3D Video Process Validation. arXiv:2512.05362, 2025. https://arxiv.org/abs/2512.05362
5. Palanisamy S., Sabik A., Dolhasz A., Slavcheva M. When pose graphs are not enough: a failure analysis of pose-graph-based camera estimation for Gaussian splatting. arXiv:2610.14090, 2026. https://arxiv.org/abs/2610.14090
6. Hasler O., Blaser S., Nebiker S. Implementation and First Evaluation of an Indoor Mapping Application Using Smartphones and AR Frameworks. ISPRS Archives XLII-2/W17, 2019. https://doi.org/10.5194/isprs-archives-XLII-2-W17-135-2019
7. Troiani C. et al. (gyro-aided 2-point RANSAC for VO), ICRA 2014. https://infoscience.epfl.ch/record/199742 (record only; full title not verified)
8. Google LLC. Real-time visual-inertial motion tracking fault detection. US Patent 10,890,600 B2. https://patents.google.com/patent/US10890600
9. Yang S., Choi J. B. METRIC-GS: Selective Metric-Scale Estimation for 3D Gaussian Splatting. arXiv:2611.06020, 2026. https://arxiv.org/abs/2611.06020
10. Mustaniemi J., Kannala J., Särkkä S., Matas J., Heikkilä J. Inertial-Based Scale Estimation for Structure from Motion on Mobile Devices. arXiv:1611.09498, 2016/2017. https://arxiv.org/abs/1611.09498
11. Ham C., Lucey S., Singh S. Hand Waving Away Scale. ECCV 2014, LNCS 8692, pp. 279–293. https://doi.org/10.1007/978-3-319-10593-2_19
12. Frost D. P., Kähler O., Murray D. W. Object-aware bundle adjustment for correcting monocular scale drift. ICRA 2016, pp. 4770–4776. Journal version: Frost, Prisacariu, Murray, Recovering Stable Scale in Monocular SLAM Using Object-Supplemented Bundle Adjustment, IEEE T-RO 34(3), 2018. https://ora.ox.ac.uk/objects/uuid:580d2b5d-f8a0-44bb-bb8b-cd7518b97b16
13. Sucar E., Hayet J.-B. Probabilistic Global Scale Estimation for MonoSLAM Based on Generic Object Detection. CVPR Workshops 2017. https://arxiv.org/abs/1705.09860
14. Zhang S., Li X., Liu Y., Fu H. Scale-aware Insertion of Virtual Objects in Monocular Videos. ISMAR 2020. https://arxiv.org/abs/2012.02371
15. Kadamen J., Sithole G. Automatically Determining Scale Within Unstructured Point Clouds. ISPRS Archives XLI-B3, 2016. https://doi.org/10.5194/isprs-archives-XLI-B3-617-2016
16. Barbas Laina S. et al. Scalix: Uncertainty-Aware Scale-Consistent Monocular SLAM. arXiv:2608.17553, 2026. https://arxiv.org/abs/2608.17553
17. Aung S., Kocur V., Ding Y., Sattler T., Kukelova Z. DGSfM: Depth-Guided Scale-Aware Global Structure-from-Motion. ACCV 2026. https://arxiv.org/abs/2607.09507
18. Cortés S., Solin A., Rahtu E., Kannala J. ADVIO: An authentic dataset for visual-inertial odometry. ECCV 2018. https://arxiv.org/abs/1807.09828
19. Kim P., Kim J., Song M., Lee Y., Jung M., Kim H.-G. A Benchmark Comparison of Four Off-the-Shelf Proprietary Visual–Inertial Odometry Systems. Sensors 22(24):9873, 2022. https://doi.org/10.3390/s22249873
20. Huai J., Zhang Y., Yilmaz A. The Mobile AR Sensor Logger for Android and iOS Devices. IEEE Sensors 2019. https://arxiv.org/abs/2001.00470
21. Qin T., Shen S. Online Temporal Calibration for Monocular Visual-Inertial Systems. IROS 2018. https://arxiv.org/abs/1808.00692
22. Cai R., Tung J., Wang Q., Averbuch-Elor H., Hariharan B., Snavely N. Doppelgangers: Learning to Disambiguate Images of Similar Structures. ICCV 2023. https://arxiv.org/abs/2309.02420
23. Xiangli Y., Cai R., Chen H., Byrne J., Snavely N. Doppelgangers++: Improved Visual Disambiguation with Geometric 3D Features. CVPR 2025. https://arxiv.org/abs/2412.05826
24. Chen G. et al. XDG: Accelerated Visual Disambiguation. arXiv:2608.29733, 2026. https://arxiv.org/abs/2608.29733
25. Heinly J., Dunn E., Frahm J.-M. Correcting for Duplicate Scene Structure in Sparse 3D Reconstruction. ECCV 2014. https://doi.org/10.1007/978-3-319-10593-2_51
26. Wilson K., Snavely N. Network Principles for SfM: Disambiguating Repeated Structures with Local Context. ICCV 2013. https://openaccess.thecvf.com/content_iccv_2013/html/Wilson_Network_Principles_for_2013_ICCV_paper.html
27. Wang L., Ge L., Luo S., Yan Z., Cui Z., Feng J. TC-SfM: Robust Track-Community-Based Structure-from-Motion. arXiv:2206.05866, 2022. https://arxiv.org/abs/2206.05866
28. Jiang Z., Taira H., Miyashita N., Okutomi M. VIO-Aided Structure from Motion Under Challenging Environments. ICIT 2021. https://arxiv.org/abs/2101.09657
29. Perda G., Morelli L., Remondino F. Orientation of ambiguous image sequences with similar and repeated structures. ISPRS Archives XLVIII-1/W4, 2025. https://doi.org/10.5194/isprs-archives-XLVIII-1-W4-2025-95-2025
30. McNally S., Jabari S., McGrath H., Masry M. A Comprehensive Evaluation of the Spatial Accuracy of Building Gaussian Splatting. ISPRS Annals XI-M-1, 2026. https://doi.org/10.5194/isprs-annals-XI-M-1-2026-31-2026
31. Jeon Y., Kulinan A. S., Tran D. Q., Park M., Park S. NeRF-Con: Neural Radiance Fields for Automated Construction Progress Monitoring. ISARC 2024. https://doi.org/10.22260/ISARC2024/0149
32. Ren X. et al. MuSHRoom: Multi-Sensor Hybrid Room Dataset for Joint 3D Reconstruction and Novel View Synthesis. WACV 2024. https://arxiv.org/abs/2311.02778
33. Turkulainen M., Ren X., Melekhov I., Seiskari O., Rahtu E., Kannala J. DN-Splatter: Depth and Normal Priors for Gaussian Splatting and Meshing. WACV 2025. https://arxiv.org/abs/2403.17822
34. Ren X., Turkulainen M., Wang J., Seiskari O., Melekhov I., Kannala J., Rahtu E. AGS-Mesh: Adaptive Gaussian Splatting and Meshing with Geometric Priors for Indoor Room Reconstruction Using Smartphones. 3DV 2025. https://doi.org/10.1109/3DV66043.2025.00104
35. Han S. et al. LighthouseGS: Indoor Structure-aware 3D Gaussian Splatting for Panorama-Style Mobile Captures. WACV 2026. https://arxiv.org/abs/2507.06109
36. Baruch G. et al. ARKitScenes: A Diverse Real-World Dataset for 3D Indoor Scene Understanding Using Mobile RGB-D Data. NeurIPS 2021 Datasets and Benchmarks. https://arxiv.org/abs/2111.08897
37. Yeshwanth C. et al. ScanNet++: A High-Fidelity Dataset of 3D Indoor Scenes. ICCV 2023. https://arxiv.org/abs/2308.11417
38. Ahmadyan A. et al. Objectron: A Large Scale Dataset of Object-Centric Videos in the Wild with Pose Annotations. CVPR 2021. https://arxiv.org/abs/2012.09988
39. Helmberger M. et al. The Hilti SLAM Challenge Dataset. RA-L 2022. https://arxiv.org/abs/2109.11316 ; Nair A. D. et al. Hilti SLAM Challenge 2023. https://arxiv.org/abs/2404.09765
40. Trzeciak M. et al. ConSLAM: Construction Data Set for SLAM. ECCV 2022 Workshops / J. Comput. Civ. Eng. https://hal.univ-cotedazur.fr/hal-04039392v1
41. Xiong R. et al. OpenConstruction: A Systematic Synthesis of Open Visual Datasets for Data-Centric AI in Construction Monitoring. arXiv:2508.11482, 2025. https://arxiv.org/abs/2508.11482
42. ISARC 2027 page (IAARC): https://www.iaarc.org/isarc-2027 ; CV4AEC workshop: https://cv4aec.github.io/ ; 3DV 2027 call: https://3dvconf.github.io/2027/call-for-papers ; ISPRS announcements: https://www.isprs.org/news/announcements ; EC3: https://ec-3.org

Author lists marked "et al." were not all copied in full; copy them from the arXiv / DOI page when writing the paper.
