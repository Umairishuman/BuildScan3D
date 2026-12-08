# Defense Q&A content (2026-12-08). Answers are drawn from the final report of 6 December 2026 and the project records;
# results after the report (branch feature/robust-capture) are marked "branch". "!" before a question = must know.
# Format: list of (section title, [ (question, answer_html), ... ]).

S = []

S.append(("1. Must-know questions", [
("!Your title says \"Mobile-to-Cloud\", yet no end-to-end phone-to-cloud run was executed (TC-31) and RunPod still runs the old recipe. How can you claim a mobile-to-cloud system?",
"""We claim it as the <b>architecture</b>, not as a finished result, and the report says so in three evidence levels.
<ul><li><b>Demonstrated:</b> the local workflow from the recorded video to the web bundle, run by one command on two GPU PCs.</li>
<li><b>Component-tested:</b> the upload server (without a GPU), the RunPod client in unit tests, the compression engine.</li>
<li><b>Pending:</b> the integrated phone-to-cloud run (TC-31).</li></ul>
Every link exists: the app records and uploads (the classroom recording came in through the server's USB upload), the server runs the pipeline, and the viewer is live with eight published scans. Two things are missing: one recorded integration run, and a GPU Docker image updated to the current pipeline (OD-7). That is FYP-2 Gate A, end of week 3, led by Umair. <i>Don't overclaim; say "architecture built, integration run pending".</i>"""),

("!Your AI disclosure says Claude Code (L3) wrote a large part of the code and drafted the report, and you dropped the Co-Authored-By trailers by team rule. What did you actually build, and why hide the trailers?",
"""Nothing is hidden. The disclosure is in the report itself: Table 11.4, Form 13 (Claude Code core-assist L3) and the AI-usage log (Appendix L). The report states that some early commits carry the trailer, later ones do not by team rule, <i>"so the trailer does not show the extent of use"</i>. We chose to disclose in the report, not in commit metadata.
<br>What the members did: set the goals, chose between options (every decision has a "By" field in DECISIONS.md), recorded every room, took the tape measurements, judged every run (190 runs, each with a verdict), and answer for the results. The AI wrote much of the code under that direction.
<br><i>Each member: name your modules and be ready to open one file and explain it line by line (see the last question in this section).</i>"""),

("!You combine ARCore, COLMAP, nerfstudio, DA3, Grounding DINO, SAM, CLIP, Open3D, Spark... Why isn't this an integration/wrapper, and where is the Complex Computing Problem?",
"""The report says plainly that we invented none of the methods (Chapter 2, "Methods Used in the Pipeline"); our work is the combination, the checks around it and the evaluation. The CCP is turning <b>casual monocular budget-phone video</b>, with noisy and silently re-anchoring ARCore poses, no lens model, motion blur and blank walls, into a <b>metrically scaled, measurable, labelled</b> 3DGS model <b>automatically</b>. No off-the-shelf tool does that. The work the tools don't do:
<ul><li>Diagnosing ARCore re-anchoring (a 1.17 m jump at 54 s in the main room) and replacing its poses with self-calibrated SfM plus a gravity-levelled Sim3 (fixed 9.1° / 12.1° tilts).</li>
<li>A recording analyzer that labels every 5-second window and picks the camera route by itself.</li>
<li>A sensor-assisted / visual-inertial camera chain for walls where SfM places 87 of 5,629 frames.</li>
<li>Layout extraction from rendered depth, with rules learned from failures (two-sided wall rule, plausibility check).</li>
<li>An evaluation protocol that separates fixed-pose from aligned scores.</li></ul>
CCP attributes: conflicting requirements (quality vs. time vs. 8 GB of VRAM vs. scale), no single known solution, depth of analysis (about 190 logged runs, root causes in Problems &amp; Solutions)."""),

("!The automatic pipeline misses your targets: 24.61 dB fixed-pose (target 25) and SSIM 0.822 / 0.835 (target 0.85). Why is it worse than the mid-evaluation v6 (26.52 dB / 0.8886)?",
"""First, admit the miss: on the main room the automatic run does not meet PSNR ≥ 25 fixed-pose or SSIM ≥ 0.85.
<br>Second, v6 and the automatic pipeline were <b>not scored on the same test</b> (the report says they are not directly comparable):
<ul><li>v6: 42 held-out frames of an older list, pose-aligned only (the raw score was not recorded), and frames on which every compared model was below 17 dB were left out.</li>
<li>v9 / automatic: a 79-frame list (62 mapped to the automatic keyframes) that deliberately holds out <b>off-path</b> views, which are harder. Nothing is dropped.</li></ul>
Third, the automatic pipeline trades a little quality for having no hand-set options. A diagnostic run without camera refinement (R-196) reaches <b>25.36 dB</b> fixed-pose (SSIM 0.8337) on the same 62 frames. The change is on a branch (D-130)."""),

("!Held-out frames went through SfM and depth-prior estimation before being excluded from training. Isn't that data leakage?",
"""Partly yes, and the report states it (Section 10.3, "Which stages saw the held-out frames"). The held-out list is applied when the training set is built, after SfM. The held-out frames are <b>unseen by the optimiser, not by the pose estimation</b>. This was read from the code and not tested by a rerun.
<ul><li><b>Not leaked:</b> the held-out pixels never enter the Gaussian optimisation, so the appearance of the model is not fitted to them.</li>
<li><b>Bias:</b> their camera poses are estimated jointly with the training views, so they are slightly better than for a truly new view. That favours the fixed-pose score. The standard 3DGS benchmark protocol (COLMAP on all images, every n-th image held out) has the same property.</li>
<li><b>FYP-2 fix:</b> run SfM without the held-out frames, register them afterwards, and report both numbers.</li></ul>"""),

("!Explain fixed-pose vs. pose-aligned PSNR. Doesn't 6-DoF alignment mask registration errors (the +4 dB on scan_009)?",
"""<b>Fixed-pose:</b> render at the camera the pipeline produced, with only a per-channel colour gain fitted. <b>Aligned:</b> each held-out camera is first moved (6 DoF) until the render best fits the photo. That is common for models whose training refines cameras, because training can shift all cameras together.
<br>Yes, alignment hides misplaced cameras. That is exactly why we report both. On the main room the shift is small (median 0.15°, +0.7 dB). On scan_009 it is large (median 1.2°, worst tenth 9.8°, +4.0 dB in R-145). The gap between the two scores is itself a diagnostic of camera quality. The final slides show the fixed-pose score."""),

("!13 recordings and ~190 runs, but tape accuracy on ONE room (plus a drawing check on scan #8) and labels scored only on the tuning room. How can you claim it generalizes?",
"""We don't, and the report says so in several places: metric accuracy is checked on the taped room and the scan #8 drawing (2.2–3.3 % on two walls and a door). The 15/15 fixture result is <i>"not a general accuracy figure"</i>. Fixture counts on other rooms (classroom 21, scan #6 11, bedroom 22 / 19) are unchecked. Precision and recall on unseen rooms (E3) are not measured.
<br>FYP-2 Gate B (Tayyab, week 7): at least five rooms other than the main room, each with a tape sheet and a hand-checked fixture sheet. Pass if the median error is within 5 % and no room is above 10 %. Failures are reported, not removed."""),

("!The proposal promised 15 min for a 60 s video (mid report: 35 min) on an RTX 4090; you measured 72–112 min on a 3070 and 99–148 min on an RTX 4000 Ada. How is this viable, and how will you cut it 4–6×?",
"""NFR3 is <b>not met and untested</b> on a 4090; the report says so. Context:
<ul><li>Our videos are 188–260 s, not 60 s.</li>
<li>As-built documentation is a batch job (record today, review later), not a real-time one.</li></ul>
Savings already <b>measured</b>, stage by stage:
<ul><li>GPU COLMAP: 183.8 → 148.2 min on scan #6 (R-059, R-101).</li>
<li>SIFT capped at 2048 features: SfM 167.1 → 17.3 min on scan #8, within 4.1 mm of the full solution (R-235, branch).</li>
<li>Photometric initialisation: 17.5 → 7.5 min at −0.22 dB (R-144, kept out of the default by D-125).</li>
<li>A Gaussian budget, so training stays out of the 8 GB slowdown (built, not tested).</li></ul>
Training, initialisation and SfM are the largest stages. We don't promise a factor. FYP-2 measures each saving on the same recordings, and NFR3 is reported as untested if no 4090 is available."""),

("!Why switch from ARCore poses to COLMAP, and if R-142 shows ARCore-guided matching doesn't register more frames than retrieval SfM, what does ARCore actually do?",
"""D-014 (11 Oct): ARCore re-anchors silently (main room: 1.17 m jump at 54 s, a tenth of the cameras more than 1.03 m off) and reports no lens distortion. Self-calibrated SfM poses raised the training-view fit from 21.9 to 28 dB and held-out SSIM from 0.78 to 0.86.
<br>R-142 is an honest negative result: with image retrieval, ARCore-guided pairs place the same frames (1005 of 1005; 409 of 894 on scan_009), and the two solutions agree within 0.6 cm (median). ARCore's role is therefore:
<ul><li><b>Metric scale and gravity</b> through the Sim3. A visual-only model has neither.</li>
<li>The <b>IMU and pose stream</b> that the sensor-assisted chain uses when SfM fails.</li>
<li>On the phone: tracking state, depth for the live coverage map, and re-anchor logging.</li></ul>"""),

("!scan_002: the same recording gave a 12 % different scale (0.0937 vs 0.0825). How can anyone trust the 5 % accuracy claim?",
"""The report states the 12 % with "cause not found", and notes that scan_002's layout is wrong in both runs (a short 97 s walk with a glass partition). On the main room, R-194 checked eight sound SfM models: the scale repeats to <b>0.09 %</b> (standard deviation), and the −1.9 % length error comes from the layout's walls sitting 1–10 cm inside the real ones. A wall refinement (R-195, experiment) brings it to −0.06 %.
<br>So the 5 % claim holds only for the checked lengths. Scale stability is open item O-3. The pipeline now runs a scale check (scale_check_metric) that flags a doubtful scale instead of passing it silently, e.g. scan #14 marked "wrong scale (+32 %)"."""),

("!Featureless walls (scan_009) still give duplicated walls, raw PSNR 21.3–22.9 dB, untrustworthy height (5.25–7.28 m) and ~20 % scale uncertainty. Is it solved?",
"""<b>Report (6 Dec): not solved, one recording.</b> Normal SfM placed 87 of 5,629 frames. The hand-placed visual-inertial cameras (R-193, R-199) cut the revisit match error from 6.6 to 1.6 px and the room height from 4.27 to 2.73 m; scale rests on the accelerometer (about 20 %).
<br><b>Since the report (branch feature/robust-capture, 3 Dec, R-222b):</b> the pipeline alone, from the raw video, built the room. 1000 of 1004 frames passed the camera check, one room instead of overlapping copies, 23.39 dB fixed-pose on the same 56 frames (hand VI cameras 22.91, R-145 21.02, R-128 20.77), height 2.88 vs. 2.73 m (scale about 5 % uncertain).
<br><b>Still open:</b> one recording, two options off by default (<code>--weak_sift</code>, <code>--vi_path</code>), no tape in that room. Answer: <i>"significant progress, not solved in general"</i>."""),

("!scan #6: the automatic pipeline turned a 19.78 m² L-shaped room into a 10.7 m² rectangle and passed the closed-room check. How can a surveyor trust the floor plan?",
"""Today they should not trust an unchecked plan, and the report says so. Cause (R-159): a line of small patches metres apart was taken for one 8.16 m wall, which hid the real walls behind it.
<br>The first fix restored the L but opened the main room in another model (R-183). Applied after the wall merge, the rule leaves 8 of 9 models identical and removes one false piece on scan_009 (R-184). It has not yet been re-run on scan #6.
<br>Lesson: "closed" is necessary but not sufficient. Proposed checks for FYP-2: the camera path must lie inside the outline, and the floor area must agree with the reconstructed floor footprint. Plans are output as model results with a warning, not as survey documents."""),

("!NFR1 failed, NFR2/3/5 unmeasured, NFR-R1 never tested on a live pod. Why weren't basic phone benchmarks measured?",
"""Facts:
<ul><li>NFR1: 28.9 FPS with 3.3 % gaps (not met).</li>
<li>NFR2: logged by the app but not measured on a phone.</li>
<li>NFR3: no 4090.</li>
<li>NFR5: desktop only.</li>
<li>NFR4 met (92–95 %), NFR6 met on the checked lengths.</li>
<li>Pod termination: unit-tested; TC-14 not executed on a live pod.</li></ul>
Priority went to the core risk, reconstruction quality and an automatic pipeline, because without a good model nothing else matters. That was a choice, and NFR2 in particular is cheap to measure: we should have done it. It is scheduled in FYP-2 weeks 3–4 ("complete requirement table")."""),

("!You published a classroom and a computer lab without permission and a construction site with only verbal consent, with no face/screen blurring. How do you justify it?",
"""We don't justify it; the report admits <i>"FYP-1 itself did not follow these rules"</i>. Section 1.12 sets the FYP-2 rules:
<ul><li>Written agreement from the person in charge of a room, kept with the scan record.</li>
<li>Only the team's own rooms are public; all others stay on the team's PCs.</li>
<li>A scan is removed from the site and the bucket on request.</li>
<li>No people in recordings until blurring exists. The one visible person, a team member in scan #8, agreed.</li></ul>
Offer the concrete remedy: the scans can be unpublished immediately. <i>(Team decision: consider taking scans #2 and #3 offline before the defense.)</i>"""),

("!You committed your RunPod key to a public repo, the upload token is optional, Wi-Fi is plain HTTP, and depth.zip has no unpacked-size limit. Why wasn't security enforced?",
"""Facts from the report:
<ul><li>The key was committed on 18 Oct, untracked and ignored on 22 Oct, revoked on 6 Nov and rotated by 1 Dec. The old key in history is dead, so purging history (a force-push rewrite of a shared repository) would not reduce the risk further.</li>
<li>CI now rejects a tracked <code>.env</code> and scans for common key patterns.</li></ul>
The other three are <b>known gaps listed in the report</b> (Section 11.10, FYP-2 security item): token required instead of optional, limits on unpacked archives, encrypted transport. Mitigations today:
<ul><li>The server runs on the team's PCs, not on the internet.</li>
<li>USB upload is preferred over Wi-Fi.</li>
<li>Uploads are checked for token, size and name (18 unit tests, D-111).</li>
<li>The public site only serves static bundles, behind a content security policy.</li></ul>"""),

("!You dropped Redis, Node.js, MongoDB, MEP / materials, X-ray overlay and .ksplat (C1–C8) without written supervisor approval. Why?",
"""Each change (C1 to C8) has its reason and decision in the change table of Chapter 3. The report says they are team decisions and no written approval is claimed, so we were transparent. The main reasons:
<ul><li>A Redis / Node queue adds nothing when one GPU runs one job; FastAPI with a GPU lock does it (D-034, D-105).</li>
<li>There are no user records to store, so bundles are files listed by the site (D-074, D-076).</li>
<li><code>.ksplat</code> was <b>measured</b> at 2.2–2.4× the size of <code>.spz</code> (R-164), so <code>.sog</code> / <code>.spz</code> are used.</li>
<li>The scope was narrowed to built sites.</li></ul>
Action: ask the supervisor to sign the change table now."""),

("!Why are web sign-in, capture pathfinding, LoD measuring and D-130 on unmerged branches, and why does v0.3.10 have no device tests and no upload token?",
"""By rule (D-126) a branch is merged only after its owner's decision and a named test (Chapter 12, branches table):
<ul><li>Sign-in: attack tests (TC-38).</li>
<li>Pathfinding: use on a phone.</li>
<li>LoD measuring: phone test and D-129.</li>
<li>D-130: re-run on the main room.</li></ul>
<code>master</code> is the tested state; merging untested work into the submitted system would be worse. The token field is on the app-pathfinding branch (75 JUnit tests pass), so the released v0.3.10 cannot send it. Merging and device tests are FYP-2 weeks 1–2."""),

("!Why use CLIP ViT-B/16 when its model card excludes deployed use, and why are the Metric3D and ALIKED licences unresolved?",
"""CLIP only verifies crops in the labelling stage. Its model-card restriction is recorded as an exception (D-121, D-124), acceptable for an academic prototype, and its replacement is an FYP-2 item. Metric3D's weights are non-commercial and only a fallback; the automatic recipe uses Depth Anything 3 weights for commercial use (D-098). ALIKED is off by default. Form 13 says honestly where no licence check is recorded. <i>A candidate replacement for CLIP is an openly licensed model (an OpenCLIP or SigLIP variant), chosen by measuring switch and socket precision on the per-room fixture sheets.</i>"""),

("!Why not benchmark against Polycam, Luma AI or Scaniverse on the same room instead of vendor pages?",
"""It wasn't done, and that is a fair criticism. Table 2.1 was re-sourced from vendor pages on 6 Dec and says "not stated" where a vendor makes no claim, rather than guessing. A same-room comparison with the same tape lengths is listed as FYP-2 baseline 5 (Section 12.3, "the team decides whether to add it"). It is cheap and we recommend doing it."""),

("!Walk us through your module from first principles. Could you modify an equation or function right now without Claude Code?",
"""<i>Preparation advice, not an answer to read out.</i> Pick 2–3 files you own and rehearse them live. For Tayyab:
<ul><li><code>sfm_colmap.py</code> (the Sim3, below)</li>
<li><code>geo_splatfacto.py</code> (the loss terms)</li>
<li><code>analyze_recording.py</code> (the route choice)</li></ul>
Example, the Sim3 in <code>sfm_colmap.py</code>:
<ol><li>Collect the COLMAP and ARCore camera centres.</li>
<li>Level the COLMAP world with ARCore's median up vector.</li>
<li>Run RANSAC, 2000 iterations: fit scale, yaw and translation (<code>umeyama_yaw</code>) on 4 random cameras and count inliers within 10 cm.</li>
<li>Refit on all inliers.</li></ol>
Typical live edits: change the inlier threshold, the iteration count, or switch to a full-rotation Umeyama. Know where the 10 cm and the 2000 are."""),
]))

S.append(("2. Problem statement, scope, novelty and business case", [
("Why would a firm use a 1.5-hour phone pipeline with 2–3 % error instead of a Matterport Pro3 (±20 mm at 10 m) or an iPhone Pro with LiDAR and Polycam?",
"Different buyer and price point. A Matterport kit and LiDAR iPhones cost money and need scheduled sessions; most site supervisors already carry an Android phone. Our target is \"good enough to check and communicate\" (NFR6 ≤ 5 %), not survey grade. Honestly: the advantage is cost and access, not accuracy, and it is unproven with users (no interviews; the UAT is in FYP-2)."),
("What is your cost per scan on RunPod, and how do you know it's viable?",
"Not measured (risk R1), stated in Section 1. We have no price and no customer interviews; the project is an academic prototype. The cost can be estimated as GPU-hour price × processing time, but we have not measured it on a pod. That is part of the FYP-2 cloud run."),
("Section 1.4 says you never re-checked the 2021 Autodesk/FMI study. What evidence proves a real need?",
"Only secondary evidence; the report does not overclaim it. The stakeholder evidence we have is the construction-site contact who let us scan scan #8 and gave verbal feedback; a user acceptance test with that stakeholder and five or more outside users is Gate C in FYP-2."),
("Why Android/ARCore only, when iOS/ARKit dominates and Pro iPhones have LiDAR?",
"Scope choice: budget phones are what site staff in our context carry, and the hard case (no LiDAR) is the research problem. The pipeline reads plain files (video, poses, IMU), so another tracker such as ARKit can feed it (risk R11 mitigation). LiDAR would make the problem easier, not different."),
("Why a single room or a small group of rooms, when real buildings are multi-room and multi-floor?",
"Feasibility in FYP-1: GPU memory (8 GB above about 2 M Gaussians), processing time, and scale and layout validation all get harder with size. The report states single-floor and room-scale limits (Section 11.11). Multi-room capture is a later step once single rooms are validated."),
("How does the system cope with dust, poor lighting, moving workers, scaffolding and bare drywall?",
"Partly measured, partly not. Bare walls: the featureless-wall chain, with one recording. Construction site: scan #7 (brick, no roof) was reconstructed; R-226b gave a closed room with 4 walls and a height of 3.19 m. Lighting was not recorded for any scan, and the relighting test (R-187, TC-36) is not complete. Moving people break the static-scene assumption, so recordings should not include people."),
("Why 3DGS over MVS meshes or NeRF if the goal is metric measurement and floor plans?",
"3DGS gives photoreal, real-time browser viewing (the reviewer's need) and trains in minutes, not hours. We still extract geometry: layout from rendered depth, and a TSDF mesh fused from PGSR-lite depth. The MVS points initialise the splats. NeRF is too slow to render in a browser."),
("How do you differ from PocketGS, VIGS-SLAM and PGSR?",
"<ul><li>PocketGS: on-device training on short, small scenes, with no metric scale.</li><li>VIGS-SLAM: real-time VI splatting, but it needs custom hardware integration.</li><li>PGSR: a planar surface method; we use a single-view \"lite\" version.</li></ul>Our contribution is the whole chain: phone video plus ARCore in, a metric, labelled, measurable model in a browser out, with one command."),
("Why wasn't the literature review systematic?",
"It was a focused review of 2023–2025 work on 3DGS, on-device reconstruction and VI-SLAM, plus empirical testing. The report labels it \"not a systematic one\". Fair point. A systematic search log (queries, databases, dates) can be added for the FYP-2 report."),
("Table 2.1 lists \"No\" / \"Not stated\" for untested competitors. Isn't that unfair?",
"\"Not stated\" means exactly that: the vendor makes no claim. We removed claims we could not source, e.g. the old \"$6000+\" and \"no automatic process\". The fair fix is a same-room test (FYP-2 baseline 5)."),
("How do you define \"metric-grade\"? Is 5 % (33 cm on 6.7 m) acceptable for surveying?",
"Our target is NFR6 ≤ 5 %, and measured errors on the checked lengths are much smaller: 0.19 % on four tape lengths (v3), −1.86 % room length (automatic), 2.2–3.3 % on the drawing check. 5 % is not survey grade; it is for remote review and quantity checks. Say so plainly."),
("Why is BIM/IFC export out of scope?",
"Scope and time. The pipeline already outputs walls, openings and dimensions (layout) and SVG / DXF plans; IFC would be a writer on top of that layout. It would only make sense once the layout is validated on several rooms."),
]))

S.append(("3. AI usage, originality and external dependencies", [
("What percentage of the code was written by humans vs. Claude Code?",
"Not measured, and the records don't separate it; we said so instead of inventing a number. Commits are by the member whose session it was. What is recorded is who decided (DECISIONS.md \"By\"), who ran and judged each run, and Form 13's level (core-assist L3)."),
("Where does \"Core-Assist L3\" end and \"Core-Replacement\" begin?",
"Under L3, humans keep the goals, the choice between options, the data (recordings, tape) and acceptance of results; the tool implements and drafts. Replacement would mean the tool decides what the project is and whether results are acceptable. Every decision record names a person."),
("Many runs were executed in agent sessions. How did you prevent silent bugs or cherry-picked metrics?",
"<ul><li>Every run is logged with its command, errors and verdict, failures included: 190 runs, many rejected.</li><li>Comparisons use paired held-out frame sets, and raw and aligned scores are reported side by side.</li><li>621 unit tests run in CI.</li><li>Negative results are kept: ALIKED gave no gain on textured rooms, R-142 showed no gain from ARCore pairs, and the scan #6 failure is in the report.</li></ul>"),
("The report was drafted and reviewed by Claude. How can we be sure every number was verified?",
"Every number in the report carries a run ID or record (R-NNN, D-NNN, P&S) that points to the run's own files. The rule was \"never invent a number; write 'not measured'\", visible in the many \"not measured\" cells. Members can show a run folder live."),
("Form 13 says \"None recorded\" for licence checks. Why weren't licences verified?",
"The report says no check is recorded and claims no verification. We don't claim commercial readiness; the system is an academic prototype. Most components are permissive. Recorded exceptions: Metric3D (non-commercial, fallback only), CLIP (model card), ALIKED (off by default)."),
("No checkpoint hashes for DA3, Grounding DINO, SAM, ALIKED. How is it reproducible?",
"Fair; this is a known gap in Appendix I. Code and environments are pinned (e.g. nerfstudio 1.1.5), and reference results per recording are given. Pinning weight hashes is a small FYP-2 fix."),
("If everything core is \"Core-Assist\", what is original engineering?",
"The method combination and the parts no tool provides: the Sim3 with gravity levelling, the recording analyzer and route choice, the sensor-assisted / VI camera chain, the layout rules, the evaluation protocol and the capture app's guidance (coverage map, IQA)."),
("Can each member explain the math of their files without the code?",
"<i>Prepare.</i> Tayyab: Sim3 / Umeyama, SfM vs. ARCore, the 3DGS losses, the sensor chain, layout from depth. Umair: the app (CoverageMap, CaptureLogger), the server, USB upload. Zaid: compression (significance pruning, SOG palette), CI, viewer LoD."),
("Why were Copilot, ChatGPT and Gemini disclosed but not in the AI-usage log?",
"Their use was minor (auto-completion, explanations, research), confirmed by the team on 6 Dec, and has no per-activity record to cite. The report says \"no entry in Appendix L\" explicitly rather than inventing entries."),
("Gravity levelling (D-071) is marked \"agent's recommendation\" with no single run. How did you validate it?",
"By its effect: before it, models were tilted 9.1° and 12.1° (R-032). With it, they are level to 0.06° and 0.00° (R-033), and the layout of scan #3 went to 4 walls with 3 corners at about 90° (R-035). Ask Umair; it is his decision."),
]))

S.append(("4. Camera poses, SfM, ARCore and metric scale", [
("!Explain the 7-DoF Sim3 alignment (RANSAC + Umeyama). Why 4-point samples and a 10 cm threshold?",
"""We look for x<sub>ARCore</sub> ≈ s·R·x<sub>COLMAP</sub> + t over camera centres. Umeyama solves it in closed form: subtract the centroids, take the SVD of the cross-covariance to get R, then s = trace term / source variance, and t = mean<sub>dst</sub> − sR·mean<sub>src</sub>.
<br>In our code the world is first <b>levelled</b> with ARCore's gravity, so only scale, yaw and translation remain (<code>umeyama_yaw</code>).
<br>RANSAC with 2000 iterations: fit on 4 random cameras (3 is the minimum; 4 is more stable against near-collinear samples), count inliers within 10 cm, refit on all inliers. 10 cm sits above ARCore's normal noise (median about 4 cm on textured rooms) and well below a re-anchor jump (about 1 m), so only ARCore's largest self-consistent segment is used."""),
("!How did you diagnose ARCore's silent re-anchoring, and how does anchors.csv detect it?",
"Symptom: parts of the room were doubled. Comparing ARCore against SfM cameras showed a jump of about 1 m and 28° at around 54–60 s, after which every pose was offset (P&S). Anchors placed in the world have fixed physical positions; when ARCore corrects its world frame, the anchors' reported poses jump. Logging them per frame (anchors.csv) makes the jump directly visible."),
("Why did your own GPU bundle adjustment (ba.py) fail to beat COLMAP, even at 0.61 px?",
"Low reprojection error can be reached by bending the cameras around a wrong lens model and ARCore's re-anchors. It couldn't fix the missing distortion or the frame jumps, so the models stayed blurry (best 22.67 dB / 0.782). COLMAP with lens self-calibration fixed the cause. Parked (Table 2.2)."),
("Why does ARCore lack k1, k2, and how much did barrel distortion cost?",
"ARCore exposes pinhole intrinsics for AR overlay, where edge distortion matters little. COLMAP self-calibration found k1 ≈ 0.09 and k2 ≈ −0.22. Together with the re-anchoring, moving to self-calibrated SfM raised the training-view fit from 21.9 dB (12–30 px misaligned) to 28 dB (2–3 px)."),
("Explain the ARCore (OpenGL) ↔ COLMAP / nerfstudio (OpenCV) convention.",
"OpenGL cameras look down −Z with +Y up; OpenCV cameras look down +Z with +Y down. The conversion flips the Y and Z camera axes (diag(1, −1, −1)). Both systems are right-handed. Get it wrong and the cameras face backwards or the scene is mirrored; we saw a rotated scene early on (P&S 5.1)."),
("Why did a Sim3 from camera centres alone tilt rooms by 9.1° and 12.1°, and how does D-071 fix it?",
"A walk at nearly constant height leaves the rotation about the walk's main direction weakly determined by centres alone, so the fit can roll the room. D-071 takes \"up\" from ARCore's orientation in every frame (gravity-aligned, even across re-anchors), levels the model first, and only then fits scale, yaw and translation. Result: 0.06° and 0.00°."),
("GLOMAP vs. incremental SfM, and why the \"mini-room\" on the lecture hall (R-066, OD-11)?",
"GLOMAP solves global rotations and positions jointly, then refines; incremental SfM adds images one by one with BA. On the tiered hall, repeated seat rows and the tiers gave a global solution where part of the scene collapsed to a small scale (a small room inside the room). Incremental mapping fixed that recording (R-067). Which mapper to make the default is open (OD-11)."),
("Why select keyframes by blur = ω × t<sub>exp</sub> × f instead of Laplacian variance?",
"Motion blur in pixels is angular velocity (gyro) × exposure time × focal length, a physical prediction per frame. Laplacian variance mixes blur with scene texture (a blank wall looks blurry), and its correlation with true blur was only r = 0.20. Gyro-based selection gave +0.26 dB."),
("Is select_sharp.py actually running in --auto?",
"No. The report says so: it was validated for v4–v6, but the one-command pipeline uses prepare.py's sharpest frame per window. Wiring it in is a small open item."),
("Why wasn't the 2048-feature SIFT cap (9.7× faster SfM, 4.1 mm deviation) merged into master?",
"It was measured on 3–5 Dec on the robust-capture branch after the run catalogue froze (R-235), on one recording. It needs a check on the main room's held-out score before it becomes the default (D-126)."),
("ALIKED was worse on textured rooms but helped a lot on scan_009. Why?",
"On texture SIFT already has plenty of good matches, and ALIKED costs time (extraction 25.2 vs. 0.6 min) for no gain (25.24 vs. 25.33 dB). On blank walls, learned features find repeatable points where SIFT finds almost none, so SfM placed 78 % of keyframes instead of 41 %. Use it only where the analyzer says the walls are weak."),
("How does the scale check decide ok / doubtful / unknown? Why did scan #14 get +32 %?",
"scale_check_metric combines several scale sources (ARCore Sim3, accelerometer, known heights) with their uncertainties and says whether a correction is justified (e.g. scan #7: −1.45 %, 2σ 2.80 % → no correction). On scan #14, rows of identical seats give repeated structure that confuses matching, and SfM ran without ARCore pairs; the check flagged \"wrong scale\" (+32 %, doors +41 %). It flagged the problem instead of hiding it."),
("R-194 says scale repeats to 0.09 %, yet scan_002 drifted 12 %. Reconcile.",
"Different conditions. R-194 is eight sound models of a well-textured, 240 s, fully placed room. scan_002 is short (97 s), has a glass partition, and its layout is wrong in both runs; the cause there was not found. Scale is stable when SfM is sound, and the open job is detecting when it isn't (O-3)."),
("Why is the room length consistently shorter than the tape?",
"R-194: not the scale but the layout. Walls are fitted to splats that sit 1–10 cm inside the real surface (floaters, soft edges). The wall refinement from SfM points (R-195) removes most of it."),
("How does wall_refine.py reduce the error from −1.49 % to −0.06 %, and why isn't it default?",
"It re-fits each wall plane to the SfM points (sharper than the splat surface) near that wall. It is an experiment checked on one taped room, so making it default before Gate B would be tuning on one room again."),
("What if ARCore re-anchors several times and splits the trajectory?",
"RANSAC keeps the largest self-consistent segment and uses it for scale. Gravity still works because it comes from orientations, which remain gravity-aligned across re-anchors. If no segment is large enough, the scale check reports the scale as doubtful."),
]))

S.append(("5. 3D Gaussian Splatting, priors and training", [
("!What caused the \"cotton-like\" zero-thickness splats in your own trainer?",
"The flattening regulariser pushed one scale axis towards zero. Adam normalises each parameter's gradient by its running magnitude, so tiny but consistent regulariser gradients produce full-size steps. The thin axis collapsed far faster than the photometric loss could resist, giving zero-thickness, half-transparent splats. Fix: nerfstudio's splatfacto with measured (MVS) point initialisation."),
("!R-196: turning off camera refinement improved fixed-pose PSNR by 0.8 dB. Why is it still on by default in master?",
"One run on one room. Where SfM cameras are good, refinement moves the model away from them; where they are weak (scan_009), refinement helped (+0.33 dB, R-120). D-130 (branch) turns it off only when SfM placed the recording; it needs a re-run on the main room before merging (OD-23)."),
("Explain each loss term in geo_splatfacto.py.",
"<ul><li><b>Depth prior:</b> L1 between rendered depth and the monocular depth aligned to SfM points.</li><li><b>Normal prior:</b> agreement of rendered and predicted normals.</li><li><b>Planar-region prior:</b> flatness inside segmented planes.</li><li><b>PGSR-lite:</b> flat Gaussians, so each one has a well-defined normal and depth.</li><li><b>Motion-blur model:</b> renders a blurred image from the recorded exposure and camera motion.</li><li><b>DashGaussian schedule:</b> low resolution first, raised over training, for speed.</li></ul>"),
("PGSR-lite vs. full PGSR?",
"We keep PGSR's flat Gaussians and unbiased single-view depth, not its multi-view geometric consistency term (cost and memory on 8 GB). Reflective and glossy surfaces are a known weak point of planar methods (mirrors and glass are a listed limit)."),
("How does the DashGaussian schedule work?",
"It trains at low image resolution early and raises it as the model grows, so the early iterations are cheap. Adopted in v9 (D-021). <i>A separate saving figure for it is not in the report; don't quote one.</i>"),
("Why did your own plane-sweep MVS measure only ~11 % of pixels, and what improved it?",
"Plane sweep on phone frames fails on blur, low texture and occlusion; consistency checks then reject most pixels. A PatchMatch MVS (fast_mvs) with geometric consistency over neighbouring views gives a far denser, filtered point set: 19 min vs. 2 h 15 min for full MVS."),
("Photometric-only PatchMatch saved 10 min at −0.22 dB. Why keep it out of the default (D-125)?",
"One room, and quality is the stated priority until targets are met. It is the first candidate for the processing-time work in FYP-2."),
("Why did MCMC densification fail (R-042, R-070)?",
"At our Gaussian budget it gave softer models (sharpness 0.64–0.69) than the default densification. It was rejected on measured quality."),
("How does mono_prior.py align monocular depth (z<sub>sfm</sub> = a·z<sub>mono</sub> + b)? Why affine, and what is the confidence cut-off?",
"Monocular networks give depth up to an unknown scale and shift (relative depth). A per-frame least-squares fit to the SfM points visible in that frame recovers a and b. With <code>--da3_conf_min</code>, DA3 pixels below the confidence get no prior: on blank walls the network is unsure, and a wrong prior is worse than none."),
("Why did Metric3D v2 give wavy walls, and why is DA3 better?",
"Its per-frame depth was inconsistent between neighbouring frames, so the prior pulled the surface in different directions (waves, duplicated furniture). DA3 BASE was 2–5× more consistent and has commercial-use weights (D-098)."),
("Why did depth supervision fight the photometric loss in Iteration 1 but work in Iteration 2?",
"In Iteration 1 the cameras were wrong (ARCore jumps, no lens model), so depth and photometric losses disagreed about where the surface was. With correct SfM cameras and priors aligned to SfM points, they agree."),
("How do bilateral-grid exposure compensation and the blur model handle auto-exposure and rolling shutter?",
"<ul><li><b>Bilateral grid:</b> learns a smooth per-image colour transform, so exposure and white-balance changes aren't baked into the Gaussians.</li><li><b>Blur model:</b> uses the recorded exposure time and camera motion.</li><li><b>Rolling shutter:</b> modelled in the visual-inertial camera solve for scan_009, not in training.</li></ul>"),
("Above ~2 M Gaussians training steps collapse on 8 GB (scan #8: 298 min). Why wasn't the budget cap tested?",
"Found on 3–5 Dec (R-227b, R-228b), after the freeze. The budget at the resolution switch is built but not yet tested. It is an FYP-2 item."),
("Why were planarize.py and clean_splats.py rejected?",
"<ul><li><b>Floater clean-up:</b> it removed 1.4 % of splats for −0.3 dB and no visible change. With filled depth as evidence it removed 9.8 %, but deleted real surfaces.</li><li><b>planarize.py:</b> snapping walls flat after training was parked; flatness belongs in training (PGSR-lite, planar prior), where the images can push back.</li></ul>"),
("What is \"off-path\" evaluation, and why can 27.8 dB on-path still look like a mess from the room centre?",
"On-path views are close to training cameras, and 3DGS interpolates them well even with wrong geometry (floaters arranged to look right from the path). Off-path views (e.g. the room centre) expose duplicated or floating geometry. That's why the v9 held-out list includes off-path views, and why the featureless slides show room-centre renders."),
]))

S.append(("6. Featureless walls and the sensor-assisted / visual-inertial path", [
("!Walk through the sensor-assisted chain (gyro_loop_bias, rot_sfm, prior_ba, video_tracks, loop_path).",
"""<ol><li><b>gyro_loop_bias:</b> estimate the gyroscope bias from far-apart frame pairs that see the same place.</li>
<li><b>rot_sfm:</b> solve all camera rotations from the integrated gyroscope plus the image pairs that do match.</li>
<li><b>prior_ba:</b> bundle adjustment with gyroscope and accelerometer priors, tight where images give few observations and loose where they give many.</li>
<li><b>video_tracks:</b> point tracks through the extra video frames between keyframes, so weak stretches get more constraints.</li>
<li><b>loop_path:</b> close loops on the camera centres with the rotations held fixed.</li></ol>
Then the scale is fixed and the cameras go to training. Since 2–3 Dec, a visual-inertial BA (<code>vi_path.py</code>: gyroscope, accelerometer and rolling shutter in one solve) replaces the positional steps (branch)."""),
("!How does analyze_recording.py choose normal SfM vs. the sensor chain? Why <95 % placed or holes ≥ 5 % on 5 s windows?",
"After SfM it labels every 5 s window textured / weak / featureless / hole from the placed frames and the 3D observations per camera. If fewer than 95 % of keyframes are placed, or holes cover ≥ 5 % of the time, it takes the sensor route. Otherwise it stays on SfM and only densifies weak windows with extra video frames. The thresholds are initial values: a textured room places about 100 % (main room 1005 of 1005, bedroom 97 %), scan_009 places 41 %. They were set on these recordings, not on a large set; every choice is written to auto.json."),
("Why did ARCore fail on scan_009 (26 % tracked)?",
"ARCore's visual-inertial tracker needs visual features too; on blank walls it loses tracking (64 % of the walk without ARCore tracking, R-222b). The poses it does produce re-anchor."),
("Why adaptive position priors in prior_ba.py? What went wrong in R-073 to R-078?",
"One weight cannot fit both kinds of stretch: a tight prior overrides good image evidence where the walls are textured, and a loose one lets the blank stretches drift. Adaptive weighting (tight where images are few, loose where many) was the result (R-052, R-078). <i>Read the R-073 to R-078 entries in TRAINING.md before the defense for the exact failures.</i>"),
("Why does loop_path.py solve centres with rotations fixed, not a joint SE(3) loop closure?",
"The rotations were the reliable part (gyroscope plus images; R-145's rotations were within 1.7° of gravity); the error was in the positions. With rotations fixed, the solve for centres is small and well-conditioned. A full SE(3) loop closure was later folded into the visual-inertial BA (vi_path.py)."),
("Why did the automatic sensor path (R-135, R-145) drift to 6.6 px with about 2× scale and duplicated walls?",
"The rotations were right, but the positions came from gyroscope / accelerometer priors and loop pairs that were too weak to pin the path. Re-visits after more than 15 s missed by 6.6 px (median of 1034 pairs), and the scale from integration came out about 2× too large."),
("How did the VI BA cut 6.6 → 1.6 px and fix the height 4.27 → 2.73 m? Why isn't vi_path.py default?",
"It optimises all frames with image reprojection, gyroscope and accelerometer pre-integration and a rolling-shutter model in one solve, so the accelerometer constrains the positions jointly with the images rather than by dead reckoning. The re-visit pairs went to 1.6 px (91 % within 4 px). As of R-222b it is a pipeline stage (branch), still behind the <code>--vi_path</code> flag: one recording, not yet default."),
("Why is accelerometer scale only trusted to ~20 %, and why does double integration blow up?",
"Position is the double integral of acceleration minus gravity and bias. A constant bias b gives an error of ½·b·t², so small bias and noise grow quadratically. Gravity leakage from small rotation errors adds to it. The scale then rests on how well the bias is estimated (about 20 % for R-199; about 5 % in R-222b, branch)."),
("Why did the Infinix's 2.6°/s gyroscope bias break camera_check.py, and how did it go unnoticed until 3 Dec?",
"ARCore stores the uncalibrated gyroscope together with a bias estimate; the pipeline used the raw values without subtracting it. The bias only became visible when the camera check, which compares SfM rotations with the gyroscope, was run on the Infinix scans (3 Dec) and rejected sound solutions. With the bias subtracted, 1009 of 1023 frames are confirmed on scan #7."),
("Why did VGGT and DA3's built-in camera estimators fail on blank walls (R-093, R-130)?",
"They still infer cameras from image content; blank walls give them nothing, as with SIFT. Their output was not usable on the plain stretch."),
("What if a long plain corridor is scanned without ever closing a loop?",
"Then only the gyroscope / accelerometer constrain the plain stretch, and drift grows with time. The capture guidance should ask the user to return to a textured start point. This is untested; we have no such recording."),
("scan_009 is the only featureless recording. How do you know the chain isn't overfitted to it?",
"We don't. It is stated as a limit. The thresholds and the chain were developed on it. A second featureless room is needed in FYP-2."),
]))

S.append(("7. Room layout, semantics, mesh and floor plan", [
("!How does layout.py extract floor, ceiling, walls, corners and doors? Why rendered depth instead of fitting planes to Gaussian centres?",
"It renders depth and normals from the trained model at the camera views, back-projects them into points, finds the floor and ceiling (horizontal surfaces along gravity), fits vertical wall planes, merges them, and intersects them into corners and an outline. Openings are gaps in walls. Rendered depth is the surface the model actually shows, already blended over many Gaussians. Gaussian centres are noisy, include floaters, and lie inside thick splats."),
("!Why was furniture taken for a wall (R-144, R-146), and how does the two-sided rule fail on dividers, pillars or tall shelves?",
"A free-standing furniture face looked like a wall plane and hid the real wall behind it. The rule: a surface with 20–80 % of the cameras on each side and a top below 75 % of the room height is not a wall. It would fail on a full-height divider or pillar (top near the ceiling) that has cameras on both sides; it might be dropped or kept wrongly. The thresholds were chosen on one room."),
("Why did the L-room fix break the main room before merging (R-183), and why hasn't the final rule been re-run on scan #6?",
"Before merging, wall pieces are fragments, so removing \"weak broken lines\" also removed legitimate fragments of a real wall, and the main room's outline opened. After merging, a real wall is one strong line and the rule only hits phantom lines (R-184). The re-run on scan #6 was not done before the freeze; it is first in line."),
("Why does layout fail when the floor or ceiling isn't visible (scan_009)?",
"The height comes from the floor and ceiling peaks. In scan_009 a layer of floaters 3.4 m below the cameras was taken as the floor (7.28 m). The plausibility check (camera 0.5–2.2 m above the floor, room 2–5 m high) replaces such a floor, but floaters made the walls look 4.4 m tall, and the rule that the ceiling may not be below the wall tops raised it to 5.25 m. With the newer cameras the height is 2.73 m (R-199) / 2.88 m (R-222b, branch)."),
("How do you detect doors and windows from wall gaps vs. Grounding DINO, and tell a doorway from an occlusion gap?",
"openings.py looks for gaps in the wall surface with a view-through test: the space behind the gap must be seen through it from the cameras, not just missing. That's what removed the false openings in the classroom (R-055). Grounding DINO detections give the label (door / window); the two are combined."),
("How do semantic2d / semantic3d / verify_fixtures lift 2D detections to 3D? How are --min_frac and --min_votes chosen?",
"<ol><li>Grounding DINO with text prompts gives boxes, and SAM gives masks, per frame.</li><li>The masks are projected onto Gaussians, and each Gaussian collects votes.</li><li>A fixture is kept if enough views agree (min_votes) and a large enough fraction of its views label it (min_frac).</li><li>verify_fixtures renders a crop and checks it with CLIP.</li></ol>The thresholds were tuned on the main room (hence \"not a general figure\")."),
("What are decoy classes (v10), and why did cabinets hide doors in v9?",
"Decoys are extra prompt classes (e.g. cabinet, wardrobe) that compete for look-alike objects. Without them, a wooden cabinet face was labelled \"door\", and the real door lost the vote. With decoys, the look-alike gets its own label and is dropped."),
("Why did scan #7 (unplastered brick) detect 0 fixtures in R-040?",
"There were none to find: on a building under construction, switches, sockets and lights aren't installed. The detectors are trained on finished interiors, so their behaviour on construction elements is untested. Structural layout (walls, openings) is the relevant output there."),
("How are gross, opening and net wall areas computed, and validated?",
"Gross = wall length × height; openings = detected opening rectangles; net = gross − openings. Not validated against ground truth."),
("What will replace CLIP ViT-B/16, and how will you verify small-fixture precision?",
"Not decided. Candidates are openly licensed CLIP-style models (OpenCLIP, SigLIP). Verify on the per-room fixture sheets (precision and recall for switches and sockets) against the current CLIP on the same rooms."),
("Explain mesh.py: TSDF fusion of PGSR-lite depth, marching cubes, labelled .glb. Voxel size and truncation?",
"Rendered depth from each camera is fused into a truncated signed distance volume (Curless–Levoy), marching cubes extracts the surface, and each triangle takes the label of the nearest labelled Gaussians. Defaults: voxel 1.5 cm (<code>--voxel 0.015</code>), truncation 6 cm (<code>--trunc 0.06</code>)."),
("Why black holes and bowed walls, and why no mesh accuracy evaluation?",
"Holes are surfaces never seen (and sky through openings); bowing comes from depth errors on low-texture walls. The mesh is not checked against a reference (stated in Figure 10.4). Mesh evaluation needs a reference scan, which we lack."),
("How does plan_export.py make SVG and DXF? Verified at 1:1 in AutoCAD?",
"It writes the layout outline, openings and dimensions in metres as SVG and DXF. Unit tests check the file content. <i>Opening the DXF in a CAD tool at 1:1 is not recorded; don't claim it.</i>"),
("Why did layout fail on scan #5 (\"no walls\") and not close on scan #8 (R-227b)?",
"scan #5: the run stopped in the mesh stage after the layout found no walls; the cause is not analysed in the report. scan #8 in R-227b had the wrong scale (−71.8 %) from the sensor route, chosen because of the gyroscope-bias bug, so the layout was built on wrong cameras."),
("Why is there still a slanted wall piece in the main room (O-10), and why isn't layout_clean.py default?",
"A short wall remnant at a corner survives the merge. Removing short remnants (R-224) changed 8 of 60 layouts. It needs the multi-room check before becoming default."),
]))

S.append(("8. Optimization, GPU COLMAP, compression and web viewer", [
("!GPU COLMAP: why 13.6–14.8 GB of VRAM for global positioning, and why was CPU BA faster than full GPU mapping?",
"Global positioning solves a large sparse system over all cameras and points at once; cuDSS's direct factorisation fills in memory. For BA, the CPU solver with many threads was competitive, while the GPU path paid for memory transfers and factorisation. That is why the split (GPU positioning, CPU BA) was tested. A GPU out-of-memory error repeats the step on the CPU (D-093). One run per case, so the spread is unknown (BA varied 620–1,250 s over repeats, R-114)."),
("!Compare .ply, .ksplat, .spz, .sog v2/v3 and .rad. Why was .sog both smaller and closer to the trained model?",
"<ul><li><b>.ply:</b> raw floats.</li><li><b>.ksplat:</b> 2.2–2.4× the size of .spz (R-164).</li><li><b>.spz:</b> quantised attributes plus gzip.</li><li><b>.sog:</b> attributes in WebP images with a learned palette (k-means codebooks) for colour and spherical harmonics; v3 is drawn wrongly by Spark 2.3.1, so we write v2.</li><li><b>.rad:</b> pre-built LoD, 2.2–4.0× larger than .sog.</li></ul>.sog spends bits adaptively through its palette, while .spz quantises every value uniformly. That gives a smaller file (18–28 %) and a closer render (43–44 vs. 35–36 dB, R-182)."),
("How does v3_gpu score significance, prune and encode to .sog? Why did >10 % pruning or dropping SH hurt?",
"Significance = how much each Gaussian changes the rendered views (render-based, better than opacity × volume: 36.4 vs. 31.4 dB at 30 % dropped, R-150). Then optional pruning, and the palette encoding to WebP. Beyond about 10 %, pruning removes visible detail; dropping SH loses view-dependent colour. Both cost more quality than they save bytes."),
("Why did .spz PSNR for R-136 differ between Tables 10.8 (36.49) and 10.9 (35.45)?",
"Different tests: 62 held-out frames with the viewer's .spz (R-139) vs. 20 held-out views at half resolution with the engine's own .spz (R-182). The table caption says so."),
("Why does Spark 2.3.1 render SOG v3 with \"needles\"?",
"A decoding difference in the viewer library for version 3 of the format (found in R-155). We write version 2, which it draws correctly."),
("Does compression affect measurements? 35–70 mm depth shifts on far surfaces?",
"The large shifts were on far surfaces seen through openings, where few bits matter visually. Closer than 4 m, the 95th percentile is 0.4–5.1 mm (R-162). For room-scale measurement that is below the layout error."),
("Explain the viewer lag bug (195–290 ms frames).",
"Hover raycasting against every splat ran on every mouse move. The fix raycasts only when needed. Result: 168 → 1,174 frames in a 6 s drag, worst frame 195 → 15 ms on scan #7 (desktop Chrome)."),
("How does adaptiveBudget.ts (?lod=auto) work? Why 4× load time and up to 9 cm measuring error?",
"It lowers the splat budget while the camera moves and restores it when still. That halved the median drag frame time (33.3 → 16.7 ms, R-166, laptop iGPU). Building the LoD structure costs load time (2.3 → 9.4 s), and measuring against a reduced splat set picked slightly different surfaces (up to 9 cm). Exact measuring under LoD is on feature/lod-measure; LoD is optional."),
("How do you measure point-to-point on a splat with no triangles?",
"<i>Check the MeasurementTool code before the defense:</i> the click is ray-picked against the rendered splats (or the mesh in mesh mode), and the distance is computed in metric model units."),
("Not tested on a phone browser (NFR5). Won't 1.8–2.5 M splats crash a mid-range phone?",
"Possibly; untested. Mitigations exist (.sog is smaller, LoD, pruning) but none were measured on a phone. That is FYP-2 weeks 3–4."),
("Why does the local dashboard show fake example data (D-110) while Vercel shows real counts?",
"The local dashboard page is a design placeholder (fixed example content), labelled as such in the user manual. The deployed site shows real counts and no demo panels."),
("Why no progressive streaming / tiled LoD for slow networks?",
"Not built. On 10 Mbit/s, .sog loading was 20–31 % shorter (R-149 to R-157). Streaming is a candidate after phone measurements."),
("The 9.5 GB R2 cap: how many scans fit?",
"Bundles are about 5–35 MB each (.sog 5.4–18.3 MB in R-182; .spz up to 25.6 MB), plus mesh and plan, so hundreds of bundles fit if only web bundles are stored. Raw recordings stay on the processing PCs. <i>That is an estimate from the measured bundle sizes, not a test.</i>"),
("Why one trial per configuration in Tables 7.1 and 10.7?",
"GPU time; each run is 1–3 hours. The report states \"one run per case\" and notes the BA variation (620–1,250 s, R-114). Repeats are needed before claiming small speed-ups."),
]))

S.append(("9. Android capture app, live IQA, coverage map and IMU fallback", [
("!Why did the app fail NFR1 (28.9 FPS, 3.3 % gaps), and why weren't FPS / NFR2 re-measured after the fast path?",
"Recording runs ARCore tracking, depth, IQA, the coverage overlay and the encoder on a budget phone; the drops show where these compete. The fast path came later, and no re-measurement is recorded. That is FYP-2 weeks 3–4, with per-stage frame timing to find the culprit (render thread, depth, IQA)."),
("!Explain CoverageMap.java (10 cm voxels, 16 direction bins, thresholds, caps, 5 m depth).",
"<ul><li>ARCore raw depth (160×90, every 3rd pixel, confidence ≥ 128 of 255) is back-projected; each point between 0.2 and 5 m marks a 10 cm voxel.</li><li>For each voxel the app records from which directions it was seen: 8 azimuth × 2 elevation = 16 bins.</li><li>Colour shows how many directions have seen it: 1 = red, 2–3 = yellow, ≥ 4 = green. Multi-view coverage is what 3DGS needs.</li><li>Caps (5,000 voxels drawn, 2 Hz updates) keep the GPU and UI thread light.</li><li>5 m: phone ToF / stereo depth is unreliable beyond that.</li></ul>"),
("How are 30 FPS frames synchronised with ARCore poses during tracking loss? Why linear + SLERP and a 0.12 s cutoff?",
"Each frame gets the pose interpolated at its timestamp: linear for position, SLERP for rotation (the shortest-path interpolation on the rotation sphere). If the nearest poses are more than 0.12 s apart (<code>max_pose_gap=0.12</code>, about 3–4 frames), interpolation isn't trusted and the IMU fallback bridges the gap."),
("How does QualityMonitor compute blur, brightness, motion and low texture without stalling the GL thread?",
"<i>Umair's module; ask him for exact details.</i> In outline: on a downsampled frame, a few times a second, off the render thread — brightness from the mean luminance, motion from the gyroscope, predicted blur from ω × exposure, texture from gradient energy."),
("Fast path skips plane detection and PBR. Why still 3.3 % drops?",
"Not diagnosed; no profiling after the fast path is recorded. Encoder, depth and the coverage update remain candidates."),
("Explain the math of fallback.py.",
"<ul><li>Rotation: the gyroscope (bias removed) is integrated forward from the last good pose A and backward from the next good pose B, and the two are SLERP-blended so the drift is spread.</li><li>Position: accelerometer double integration with gravity removed.</li><li>A cubic correction forces the path to meet both A and B.</li><li>PnP relocalisation re-anchors when the images match again.</li></ul>"),
("Table 6.1: 3.8 cm vs. 30.6 cm over 9 s. How many trials, and doesn't anchoring both ends assume relocalisation?",
"The report says the number of trials is not recorded, so treat it as indicative. Yes, it assumes both ends are known. It bridges gaps, it doesn't extend open-ended tracking; simulated gaps were cut from tracked data."),
("What if tracking is lost for more than 9 s, or the user never returns?",
"Untested beyond 9 s. Error grows quadratically, so long gaps aren't trusted. Without a return to known ground, there is no end anchor. The sensor-assisted chain in the pipeline (with loops and the VI solve) is the robust route for such recordings."),
("Success criterion 4 claims IQA reduces errors by ≥ 50 % with no metric or user test. Why?",
"It is a target from the proposal. The report marks it \"not yet tested\" and says the error outcome and the comparison condition must be defined before the device trial (UAT, Gate C)."),
("Why Java (from hello_ar_java) instead of Kotlin, and why no Java unit tests in master?",
"The app grew from Google's ARCore Java sample; rewriting it would add risk for no user benefit. 75 JUnit tests exist on feature/app-pathfinding and pass in CI; they arrive with that merge."),
("Do you expect supervisors to install adb and enable USB debugging?",
"No. USB upload is a lab convenience (fast, no network); Wi-Fi upload exists, and the target is the cloud upload. For field users, Wi-Fi or cloud upload with the token over HTTPS (an FYP-2 security item)."),
("How does UpdateChecker work, and is auto-installing APKs from GitHub secure?",
"It checks GitHub Releases over HTTPS (HTTPS-only since the security pass), and Android itself asks the user to confirm an install. APKs are signed with the team key, and Android refuses an update signed with a different key."),
]))

S.append(("10. Server, cloud (RunPod), security and privacy", [
("!Explain the server (FastAPI, single GPU lock, subprocess run_full.sh, \"=== all done\"). Why replace Redis + Node + MongoDB?",
"<ul><li>Upload: POST /upload checks the token, size and name, and saves the files.</li><li>One job thread per recording; a GPU lock lets one job use the GPU at a time.</li><li>The job runs run_full.sh as a subprocess with argument lists (no shell strings) and parses the stage lines for progress.</li><li>A job counts as done only after \"=== all done\" (D-105).</li></ul>With one GPU, a distributed queue adds services to run and secure with no gain (D-034). Bundles are files, so no database is needed (D-074, D-076)."),
("!5 supervisors upload at once: with ~100 min per run, the 5th waits 8 hours?",
"On one GPU, yes: the jobs queue. That is a property of one GPU, not of the code. Scaling means more GPUs: a RunPod pod per job is the cloud mode's design. The queue logic would then hand jobs to pods instead of the local lock. Not built or tested at that scale."),
("Why detect success via \"=== all done\" instead of exit codes alone (R-181: a killed run exited with 0; R-161)?",
"Exactly because exit codes lied: a killed run ended with status 0 (R-181), and a failed late stage could still produce a 0. Requiring both a clean exit and the final marker (written only after every stage) is stricter than either alone. A structured status file per stage (stages.tsv) also exists."),
("How does runpod_client.py guarantee termination within 60 s? What if the local server crashes?",
"try / finally plus a watchdog thread terminate the pod on every exit path of the client, unit-tested. If the server process itself dies (power cut), that code can't run, so a leak is possible. Mitigations to add: a pod-side self-terminate timer, or a startup sweep that ends orphaned pods. <i>Not tested on a live pod (TC-14).</i>"),
("You never tested terminate_pod() or timeouts on a live pod. How are you sure there are no billing leaks?",
"We aren't; it is untested and listed so. It is part of the FYP-2 integration work."),
("Why no unpacked-size limit on depth.zip (O-6)? Zip bomb?",
"A real gap, listed in the report. The upload size is limited (4096 MB default) but not the unpacked size. Fix: check the total of the uncompressed sizes in the zip directory before extracting, and stream with a byte cap."),
("Why not purge the leaked key from history (filter-repo / BFG)?",
"The key was revoked (6 Nov) and rotated, so the string in history grants nothing. Rewriting the history of a shared public repository forces every clone to re-sync and breaks references, which is a high cost for no remaining risk. Purging is still possible if the panel requires it."),
("Why were fake \"256-bit encrypted\" / \"SOC 2\" badges there at all?",
"They should not have been there: the sign-in page was a mock-up and the badges were not true. The security review (D-100) found and removed them. That is the reason the review was done."),
("Why plain HTTP over Wi-Fi for sensitive indoor footage?",
"The local-network server has no certificate set up yet; USB upload (no network) is preferred, and HTTPS / encrypted transport is an FYP-2 security item."),
("How do you defend publishing scans without permission on a public URL?",
"We don't defend it (see the must-know answer). The rules are written, they can be applied now, and scans can be removed on request."),
("Why no face / screen blurring or access control before going public?",
"Not built. The interim rule is that recordings must not include people. Web sign-in exists on a branch (feature/web-auth) pending attack tests."),
("How do capture_gate.py and D-128 decide fatal vs. non-fatal failures? What breaks downstream if layout fails?",
"Before the model exists, a failure stops the run (no model, nothing to show). After the model exists, a failing stage is reported and the run goes on, and the run still ends with \"all done\" with the .spz bundle kept. If layout fails, the stages that need walls (plan, wall labels in semantics) produce less or nothing; the splat bundle is still delivered."),
("Why do RunPod and remote_gpu modes still run the old v3 recipe, and why wasn't the Docker image updated (OD-7)?",
"The image was built before the automatic pipeline existed, and rebuilding and testing it on a pod competed with the pipeline work. It is open (OD-7) and part of Gate A."),
("What is your rollback strategy if a push breaks the viewer or a bundle? Rehearsed?",
"Appendix H.6 gives the plan. <ul><li>Code: <code>git revert -m 1 &lt;merge&gt;</code>, and the site redeploys from master.</li><li>App: install the previous APK from the releases page.</li><li>Run: every run has its own tag and folder, so a published scan is replaced by publishing the earlier run again.</li><li>Web bundle: the .spz files are kept in web_spz/ and can be put back.</li></ul>The report states the plan was written down, <b>not rehearsed</b>."),
("Explain your STRIDE model. Which trust boundary is weakest?",
"<ul><li>Boundaries: phone → server, server → GPU process, PC → storage, storage → browser.</li><li>Weakest today: phone → server. The token is optional, Wi-Fi is plain HTTP, and the unpacked archive size is unlimited.</li><li>Browser side: static files behind a content security policy and no framing.</li></ul>"),
]))

S.append(("11. Evaluation methodology, testing, reproducibility and software engineering", [
("!Table 9.4 drops frames where every model scored below 17 dB, without stating how many. Isn't that cherry-picking?",
"The filter applied to all compared models equally (a frame is dropped only if <i>every</i> model fails it), so it doesn't favour one model in the ranking. But it does raise the absolute numbers, and the count wasn't recorded, which is a weakness. That's why later evaluations drop nothing and report fixed-pose and aligned scores on paired frame sets."),
("!You emphasise reproducibility, yet recordings aren't in the repo, weights aren't pinned, GPU training isn't bit-identical, scale moved 12 %, and nobody outside the team ran setup_linux.sh. Is it reproducible?",
"Partly, and the report frames it that way. Every run has its command, commit, stage times and outputs, and Table I.3 gives reference results to compare a repeat with. Datasets are kept out of git by size and privacy and live on named machines. Gaps: weight hashes, an outside rerun, run-to-run variance. FYP-2: publish one recording with consent, pin weights, ask someone outside the team to run the setup."),
("Why compare R-145 (61/63 frames) and R-199 (56) across mismatched cohorts?",
"Each model is scored on the frames it contains; captions state the frame sets and say they are not a paired comparison. The final presentation fixes this: the same 56 frames for all four models (R-128, R-145, R-199, R-222b), fixed-pose."),
("Why evaluate at half resolution? Doesn't that inflate PSNR / SSIM?",
"Yes, absolute values rise (downsampling averages noise and blur), so they aren't comparable to full-resolution numbers in papers. It is applied identically to every model, so the comparisons between our models hold. It halves the evaluation cost."),
("scan #8: \"drawn width + 1 ft\" rests on the contractor's remark, and the 5 % approval was verbal. Is that rigorous?",
"No. It is a secondary check, and the report labels it as such. The main numbers (2.2–3.3 % on two walls and a door) come from the drawing itself; the window line is reported both ways (1.9 % vs. drawing at the straight top, 1.8 % vs. drawing + 1 ft at the widest point), with the remark marked as a statement, not a record. Tape sheets per room are Gate B."),
("621 tests pass in CI, yet 4 fail on Windows (O-8) and the 3070 PC runs Windows. Why not fixed?",
"The four use a Unix shell script as a fake COLMAP, or need symlink rights. They are test-harness assumptions, not pipeline bugs. The pipeline itself runs on the Windows PC (R-136, R-188). It is an open item: portable fakes in Python."),
("Why are TC-1 to TC-3 (pose logging, IQA blur, coverage counting) unautomated, with no recorded device run?",
"They need a device and ARCore, which CI can't provide. Instrumented tests on a phone or emulator with recorded sessions are FYP-2 work. The data these features produce was used in every recording, but a formal test run isn't recorded."),
("Why was lighting never recorded, and why wasn't relight.py (R-187, TC-36) run?",
"An oversight in the capture metadata. The relighting test was built but not completed before the freeze. Add a lighting field to the scan record."),
("Only two budget phones. How do you know it generalises across sensors, rolling shutters and FOVs?",
"We don't. Lens self-calibration and per-recording analysis are designed to adapt, and the gyroscope-bias bug was exactly a phone difference found by the second phone."),
("You have a PR template and CI, yet merged locally without PRs and master had failing runs. Why no branch protection?",
"Honest: early work merged locally and master had failing CI runs (Oct and Nov; the causes are listed in Appendix D). All eight master runs from 30 Nov to 5 Dec succeeded. Branch protection with required CI is a one-setting fix for FYP-2."),
("Why did run numbers clash and need renumbering, and why are some runs without an author?",
"Two machines and three members worked in parallel on long-lived branches, each taking the \"next free\" number. They were renumbered and the clash rule recorded in DECISIONS.md. Early runs were backfilled from notes that didn't name the person, and the catalogue says \"not named\" rather than guessing."),
("Requirement IDs and statuses shift between Appendix B, Chapter 4 and Appendix G. How do you keep traceability?",
"The traceability matrix (Appendix G, 1 Dec) is the canonical one; Appendix B is an earlier list kept for history, and the report says so. FYP-2: one requirements file."),
("roomAttemptSadness2: SSIM 0.91 but PSNR and tape never computed. Why?",
"It was the second room in Iteration 1; the work moved to the main room and the automatic pipeline. Splatfacto reached 27.81 dB held-out on it in Iteration 1, but there is no tape sheet."),
("Figures show bundles whose run ID is \"not recorded in scan.json\". How do you trace them?",
"Older bundles predate writing the run ID into scan.json; the report says so instead of guessing. Newer bundles carry their tag and run. Tracing is by tag in the run log."),
]))

S.append(("12. Team contributions, scope changes and FYP-2 plan", [
("!Commits 497 / 289 / 130, runs heavily Tayyab's. Is the workload balanced?",
"Commit counts reflect working style, not weight: Umair commits in small steps by preference; Tayyab works in large batches. Ownership by module:<ul><li>Umair: app, server, release / CD, Linux setup, project organisation.</li><li>Tayyab: reconstruction pipeline v1–v9, the automatic pipeline, semantics, mesh, viewer, featureless walls.</li><li>Zaid: tests and CI, compression engine, web LoD, sign-in.</li></ul>FYP-2 gates each have one lead (A Umair, B Tayyab, C Zaid)."),
("!12 weeks for integration, 4090 tests, 5+ rooms, CLIP replacement, mirrors, lighting, phone viewer, security and UAT. What do you cut if behind?",
"The gates set the priority: A (phone-to-viewer, week 3), B (5 rooms with tape, week 7), C (UAT, week 10) are kept. Cut first: mirror / glass masking, lighting experiments, LoD measuring, the commercial-app comparison. The NFR3 4090 test is not a gate."),
("Why set an RTX 4090 target you might not access?",
"It came from the proposal (the RunPod GPU class). We kept it rather than quietly changing the target, and state that it is reported as untested if no 4090 is used."),
("How will you handle mirrors and glass (R4)?",
"Planned: detect reflective regions (a segmentation prompt for mirror / glass plus SfM outlier statistics) and mask them from depth priors and layout. Not started."),
("Why build FYP-2 features (viewer, mesh, semantics, plan, LoD) while FYP-1 gates were incomplete?",
"They were needed to show that the model is useful (measuring, labels), and several exposed real bugs (scale and layout errors only show when you measure). The cost was integration time. TC-31 slipped, and we would order that differently."),
("How will the UAT be statistically meaningful and prove a 50 % error reduction? Control group?",
"With 5+ users it measures task completion (≥ 90 %), not a population effect. For the 50 % claim: the same users record with guidance on and off (counterbalanced order), and errors are measured by the capture checks (blur, coverage, tracking loss). Five users can show a large effect, not prove a small one."),
("Why are five feature branches unmerged right before the defense?",
"D-126: no merge without the named test. None is blocked by conflicts that we know of; they are blocked by tests that need a phone or a re-run. Better unmerged than untested in master."),
("Who owns the phone-to-cloud gap (R16), and what blocked TC-31 on 2 Dec?",
"Gate A is led by Umair. The 2 Dec result was not supplied by the time of the report (\"no recorded result\"). The cloud image still runs the old recipe (OD-7). <i>Ask Umair what happened on 2 Dec.</i>"),
("Plan to debug the 12 % scale drift (O-3)?",
"Repeat scan_002 SfM several times to separate SfM randomness from the Sim3 input. Compare the Sim3 inlier sets and ARCore segments between the two runs. Check the scale against the accelerometer and a tape length. And rely on the automatic scale check to flag such runs."),
("Live demo right now: which steps work live, which are pre-recorded?",
"<ul><li>Live: the app records; the viewer shows the published scans with measuring and layers; one-command processing can be started.</li><li>Pre-processed: the model itself, since a run takes 1–2 hours.</li><li>The demo uses a recorded workflow video plus the live viewer; the report says the mid evaluation was shown the same way.</li></ul>"),
("Biggest technical failure, the lesson, and what you'd architect differently?",
"Trusting ARCore poses for training: two months of blurry \"cotton\" models while we tuned losses on top of wrong cameras. Lesson: measure the inputs first (camera error, lens model) before tuning the model. Differently: an evaluation harness (held-out raw + aligned) from day one, and the phone-to-cloud integration earlier."),
("Gate B allows up to 10 % per room while NFR6 is ≤ 5 %. Why?",
"The gate is a project-progress check, not the requirement. NFR6 is still reported per room as met or not met. The 10 % ceiling only stops one bad room from failing the whole gate while the median holds the 5 % target."),
]))
