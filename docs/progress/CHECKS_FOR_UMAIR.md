# Checks for Umair (Step 4)

Everything in COMPLETION_PLAN Step 4 that only Umair can do, on one page, in the order that unblocks the most.
Written 2026-11-23 by an agent for Umair (R-103); values come from each room's current run (named per room). Rooms in
the order Umair prefers: scans #6, #7, #8, newRoom, then scan #3 (poor recording, last). Scan #5 has no model yet.

How to use it: fill in the blanks (here, or on paper and an agent copies them in). Write the **tape value first, then
look at the pipeline value**, so the reading is not steered by it. When a section is done, tell the agent: it fills in
the issue, TRAINING / STATUS, and the precision / recall and threshold tables that wait on it.

| Section | Unblocks | Issue | Time (guess) |
|---|---|---|---|
| A. Room names | web cards, records | #23 | 2 min |
| B. Fixture sheets | found / missed / false per room (4.2, E3), thresholds (4.7, 4.8), are the wall gaps real (4.5) | #21 | 10–15 min per room, at the PC |
| C. newRoom: three detections | 4.4 | #22 | 3 min |
| D. Tape | room heights (4.1), size card (4.3), NFR6 (E2) | #20 | 15 min per room, in the room |
| E. Browser check | 4.3, web delivery | #24 | 5 min |
| F. scan #3 floor step | #17 | #17 | 1 min (only if you go back to that room) |

## A. Room names (#23)

| Scan | Folder | What the records say | Room name / number |
|---|---|---|---|
| #1 | `scan_001_056fe94d3399` | 46 s, your first Linux test, "Umair's room" (1 wall found) | |
| #2 | `scan_002_646070948603` | computer lab: desks, red chairs, glass partition | |
| #3 | `scan_003_6de634cbb8b2` | classroom: wooden desks with red seats, projector screen, blue curtains | |
| #4 | `newRoomAttemptSadness` | room of the best model (who recorded it is not written down) | |
| #5 | `scan_005_4aadb16181d9` | 352.5 s, not processed yet | |
| #6 | `scan_006_1e457a214ce1` | 259.8 s, L-shaped room (7 walls), 3.05 m high, door + fan | |
| #7 | `scan_007_e6d4f090f88e` | building under construction, no roof | |
| #8 | `scan_008_7b486c855ed6` | 366.5 s, 6.0 × 4.4 m, 3.16 m high | |

## B. Fixture sheets (#21)

Open the room in the viewer (`scripts/buildscan view`) and the sheet next to it; mark every row real / wrong class /
false, add what was missed. The bottom of each sheet lists the candidates the rules **rejected**: mark any that are
real (those are misses caused by the rules).

| Room (run, tag) | Sheet | Fixtures / rejected | Look at especially |
|---|---|---|---|
| scan #6 (R-059, `r1119b6`) | `dataset/scan_006_1e457a214ce1/checks_r085/fixture_check.md` | 11 / 84 | `light_switch_2` and `_5`: same spot on wall 0 = the 4.01 m wall (1.00 m along, 0.76 / 0.75 m up), one plate or two? `power_socket_1` at 1.88 m, `light_switch_4` at 0.49 m: real? `doorway_1` (0.90 m gap in the 4.39 m wall, blue in `plan.png`): a real doorway? Wall numbers in the sheet: 0 = 4.01 m, 1 = 5.26, 2 = 4.39, 3 = 1.71, 4 = 2.32, 5 = 0.74, 6 = 0.98. |
| scan #7 (R-057, `r1119c`) | `dataset/scan_007_e6d4f090f88e/work_r1118_sfm/gs_r1119c/semantic_v10/fixture_check.md` | 3 / 29 | 2 doorways (0.8, 1.0 m) + window opening 2.1 m: real openings? Any of the 29 rejected a real fitting? (probably none: building site) |
| scan #8 (R-057, `r1119c`) | `dataset/scan_008_7b486c855ed6/work_r1116w9_sfm/gs_r1119c/semantic_v10/fixture_check.md` | 10 / 58 | doorway 1.0 m (wall 1 = 6.03 m), window opening 2.0 m (wall 3 = 6.04 m) |
| newRoom (R-057, `r1119c`) | `dataset/newRoomAttemptSadness/work_r1112nr_sfm/gs_r1119c/semantic_v10/fixture_check.md` | 19 / 49 | 7 doors (cupboard doors?), doorway 0.8 m (wall 0 = 6.63 m), window opening 0.4 m at 0.5–0.9 m (wall 2 = 5.78 m) |
| scan #3 (R-057, `r1119c`) | `dataset/scan_003_6de634cbb8b2/work_r1112lev_sfm/gs_r1119c/semantic_v10/fixture_check.md` | 20 / 28 | 4 fans and 7 ceiling lights: right count? |

## C. newRoom: three new detections (#22)

In newRoom `r1119c` (sheet above), are these real?

| Fixture | Where (pipeline) | Real / wrong class / false | What it is |
|---|---|---|---|
| `door_1` | wall 4 (0.78 m), centre 1.00 m up, 0.82 × 1.80 m | | |
| `door_6` | wall 2 (5.78 m), centre 1.12 m up, 1.11 × 1.86 m | | |
| `tube_light_1` | wall 0 (6.63 m), 2.43 m up, 1.10 m long | | |

## D. Tape (#20)

Three readings each, in metres. "Across" = between two opposite walls at about waist height. `layout/plan.png` (next
to each sheet) labels walls by their **length**, not number, so walls are named here as "the 4.01 m wall". Switch / socket: height of the plate's centre above the floor.

| Room | Measure | Tape (3 readings) | Pipeline |
|---|---|---|---|
| scan #6 | floor to ceiling | | 3.05 (layout), 3.08 (semantics) |
| scan #6 | across: 4.01 m wall to 1.71 m wall / 4.01 m to 2.32 m / 5.26 m to 4.39 m | | 4.40 / 5.29 / 4.03 |
| scan #6 | door `door_1`: width × height | | 1.21 × 2.66 (looks too tall: check) |
| scan #6 | one switch (`light_switch_1`), one socket (`power_socket_1`) | | 0.74 / 1.88 |
| scan #7 | top of walls (no roof) | | 3.11 |
| scan #7 | across: 4.27 m wall to 4.42 m wall / 4.17 m to 4.12 m | | 4.14 / 4.35 |
| scan #7 | doorway in the 4.42 m wall, in the 4.17 m wall: width | | 0.80 / 1.00 |
| scan #8 | floor to ceiling | | 3.16 (layout), 3.19 (semantics) |
| scan #8 | across: 4.48 m wall to 4.28 m wall / 6.03 m to 6.04 m | | 6.03 / 4.40 |
| scan #8 | door `door_1`; one switch, one socket | | 0.47 × 1.82; `light_switch_3` 0.75, `power_socket_2` 0.78 |
| newRoom | floor to ceiling | | 2.81 (layout), 2.82 (semantics) |
| newRoom | across: 6.63 m wall to 5.78 m wall / 4.37 m to 4.57 m | | 4.37 / 6.57 |
| newRoom | one switch, one socket | | `light_switch_1` 1.40, `power_socket_2` 0.81 |
| scan #3 | floor to ceiling (lower floor level) | | 2.53 (layout), 2.58 (semantics) |
| scan #3 | across: 8.97 m wall to 7.68 m wall / 7.19 m to 3.69 m | | 7.23 / 9.05 |

## E. Browser check (#24)

`scripts/buildscan web` (or the deployed site), open Projects, open one card per room (at least scan #6 `r1119b6` and
scan #8 `r1119c`):

- [ ] splats render (not blank, not a grey blob)
- [ ] the start view is inside the room and the right way up
- [ ] clicking a fixture row or marker opens its size card (width, height, height above floor)
- [ ] the card's numbers match section D (if taped)
- Browser + device used: ______

## F. scan #3 floor step (#17)

The far end of scan #3's floor fits 8–14 cm higher over ~2 m (R-055 / #17). Is there a raised platform (teacher's
platform)? yes / no, height ____ cm. (Only if you are in that room again: scan #3 is not used for new work.)

---

## G. End-to-end test on 2026-12-02 (exit gate a)

Written 2026-11-30 by an agent (branch `docs/e2e-checklist`), from the code and records as they stood that evening.
Re-check the three "decide first" items (G0) on the morning of the test: they can change.

**What passes:** one real phone recording (about 60 s) uploads → the server runs the v9 pipeline (or `--auto`, D-105)
→ the run ends with `=== all done` → its web bundle is published to R2 within the 9.5 GB cap (D-077) → the scan opens
on the deployed site and on the phone.

**Who does what:** Umair does the phone steps and the PC steps; an agent (or Umair) opens the TRAINING entry and writes
the results. Run every PC command from the checkout where the server runs (G1.1): the server, the dataset, the web
bundle and `publish_scan.py` all use that checkout's folders.

**Known traps, read first:**
- The server starts in **dry_run** (it saves uploads and processes nothing) unless `.env` says `PROCESSING_MODE=local`.
- `.env` is per checkout and gitignored. The `.env` in the main checkout has the R2 keys but **no** `PROCESSING_MODE`
  or `BUILDSCAN_*` lines (key names checked 2026-11-30; values not read).
- The v9 server code is on `feature/server-auto` (PR #46, not merged), not on `master`. Run the server from the
  `feature/server-auto` checkout (`/home/i230662/Desktop/BuildScan3D-final` at the time of writing) unless PRs #45
  and #46 are merged by then.
- D-105 and D-109 say **R-149** for the `--auto` run, but R-149 is Zaid's run. Umair's run is **R-158** (TRAINING.md).

### G0. Decide before the day (2 min, read only)

| # | Question | How to decide | Result (write it in the TRAINING entry) |
|---|---|---|---|
| G0.1 | Recipe: v9 or `--auto`? | Read D-105 in DECISIONS.md and the R-158 entry in TRAINING.md. If D-105 records the `--auto` outcome (R-158 passed by 2026-12-02 12:00), use `BUILDSCAN_RECIPE=auto`. Otherwise use `BUILDSCAN_RECIPE=v9`, which is also the code's default. | ____ |
| G0.2 | Upload token: case A or case B? | **Case A (the default today):** the phone app has no token field (checked 2026-11-30: `master` v0.3.10 and `feature/app-pathfinding` have none) and the server branch has no token code. Leave `BUILDSCAN_UPLOAD_TOKEN` empty. **Case B:** only if the token code (PR #48, `feature/server-token`) is merged into the server branch **and** the installed app has the token field. Then set the token on the PC and type the same value in the app's Server tab. | A / B |
| G0.3 | Which app? | `master` is v0.3.10 (versionCode 13). The pathfinding build (D-107, D-113) is not released yet, but WEEK_PLAN expects "the new APK" on Wednesday. Use the build you installed and write its version down. A CI build of the pathfinding branch has not been tested on a device. | version: ____ |

Token behaviour (PROCESSING_GUIDE on `origin/feature/server-token`): if the server has a token and the app does not send
it, every upload is refused with **401 "Missing or wrong upload token"**. If the token is unset, the server prints a
warning at start-up and accepts everything: acceptable for this test only.

### G1. PC preflight (10 min)

1. **Checkout and branch.** In the server's checkout:
   `cd /home/i230662/Desktop/BuildScan3D-final && git branch --show-current && git status --short`
   Expect `feature/server-auto` (or `master` after the merges) and no changed files (`.env` is ignored, so it does not show).
2. **Nothing else on the GPU.** `screen -ls` must not show a run or viewer session that is working (R-158 runs in screen
   `r149`), and `pgrep -af "run_full.sh|colmap"` must print nothing. If something runs, wait for it; do not kill another
   person's run.
3. **GPU idle.** `nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv`. Expect a few MiB used and 0 % use
   (R-158 started with 14 MiB used).
4. **Disk.** `df -h /home/i230662/Desktop`. On 2026-11-30 at 19:37 there were **131 GB free** (71 % used). The size of one
   full run's output is **not measured**; after R-158 ends, measure it with
   `du -sh dataset/scan_006_1e457a214ce1/work_auto2_sfm` and write the value down.
5. **Records.** TRAINING.md has no open run: every entry has an end time and a verdict, and no index row says "running".
6. **`.env` in the server's checkout.** Key names only, never values, in chat or in any record:
   `sed -E 's/=.*//' .env | grep -v '^#' | grep -v '^$'`
   Expect the seven R2 / PUBLISH names: R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_BUCKET, R2_PUBLIC_URL,
   PUBLISH_OWNER, PUBLISH_OWNER_NAME. If the file is missing in this checkout, copy the main checkout's `.env` with `cp`
   (do not open or paste it), then add the lines in G1.7.
7. **Add the processing lines** to that `.env` (keep the existing lines):
   ```
   PROCESSING_MODE=local
   BUILDSCAN_PIPELINE=v9
   BUILDSCAN_RECIPE=v9            # or auto, from G0.1
   BUILDSCAN_AUTOPUBLISH=0        # off: you publish by hand in G9
   BUILDSCAN_COLMAP=/home/i230662/micromamba/envs/bs-colmap2/bin/colmap   # the GPU build, as R-158 used
   # BUILDSCAN_UPLOAD_TOKEN=      # empty in case A; set only in case B (G0.2)
   ```
   Do **not** add `R2_MAX_BYTES` (it can only lower the cap, and nobody changes the cap; CLAUDE.md §6).
   `BUILDSCAN_COLMAP` is optional (the code picks `bs-colmap2` when it is installed, D-082); setting it makes the choice
   visible. The job log prints `[v9] recipe ..., COLMAP ...`, so you can check it.

### G2. Start the server (5 min)

1. Stop an old one if it runs: `scripts/buildscan server stop`.
2. Start: `scripts/buildscan server start`. It opens screen `bs-server`.
3. Read the banner: `scripts/buildscan server log` (leave with Ctrl+A then D; Ctrl+C would stop the server).
   Expect `Mode:  local`, `Local: http://localhost:8000`, one `Phone: http://<address>:8000 (network)` line per address,
   and `Phone: http://127.0.0.1:8000 (USB cable, automatic when plugged in)`. **If it says `Mode:  dry_run`**, `.env`
   was not read: stop, fix G1.7, start again.
4. Check the config (read only): `curl -s http://localhost:8000/config`.
   Expect `"mode":"local"`, `"pipeline":"v9"`, `"recipe":"v9"` (or `"auto"`) and `"autopublish":false`.
   A `recipe` value that is an error text means `BUILDSCAN_RECIPE` has a typo.
5. Health: `curl -s http://localhost:8000/health` shows the mode (`local`).
6. Token (case B only): the log should say `Upload token set`. In case A there is no token line on this branch. If the
   log says `BUILDSCAN_UPLOAD_TOKEN is not set: the server is OPEN`, that is expected in case A.
7. After any `.env` change: `scripts/buildscan server stop`, then `start`. The server reads `.env` only at start-up.

### G3. Phone preflight (5 min)

1. Confirm the app version from G0.3 (the app's update check shows it, D-068).
2. **Choose the route.**
   - **USB (preferred):** phone on the cable, USB debugging on, tap *Allow* on the phone's prompt (tick *Always allow*).
     The server window prints `USB  phone <serial> connected: the app uploads over the cable`, and the bar at the top of
     the Scans screen is green: **Connected · USB cable**.
   - **Wi-Fi:** phone on the same Wi-Fi as the PC. Get the address with `scripts/buildscan ip`. In the app's Server tab,
     enter `http://<that address>:8000` if the app does not find the server by itself. The bar is blue:
     **Connected · Wi-Fi <address>**.
   - Red **Not connected** means nothing reaches the server. The line under the bar says why. Fix that before recording.
3. Phone charged, screen kept on while the app is open, all room lights on.

### G4. Record the room (about 2 min)

Follow the capture protocol (STATUS §7.8) for a 60 s room. Pick a room whose height and wall lengths you can measure
with a tape afterwards (section D), so the result can be checked.

1. Start Record, then walk; do not stand and turn:
   - Loop 1: walk the perimeter at chest height, phone facing the centre of the room.
   - Loop 2: walk the perimeter again at knee height, phone tilted up toward the ceiling.
   - Stop in the middle and turn 360° from 2–3 spots (these are the only turns on the spot).
   - Keep an edge, corner, light or piece of furniture in view. After a tracking loss, go back to a tracked area and pause
     about 3 s. Move slowly; make closer passes (30–50 cm) where there is detail.
2. Stop at about 60 s. Expect the recording to appear as a new scan. Do **not** tap anything else.
3. Tap **Upload & Process** (PROCESSING_GUIDE, step 3). The app shows the route, MB sent, MB/s and time left.
   Expect the new scan number to be **9** (the register `dataset/.scan_numbers.tsv` ended at 8 on 2026-11-30). Write
   down the number the app and the server show.

Why walk and not turn: standing in one place and turning gives views without parallax (STATUS §7.8, D-107). The live
walk guidance is only in the pathfinding build (D-113) and has not been tested on a device.

### G5. Upload (1–10 min; check that it arrived)

1. **Watch the phone:** the bar stays green or blue, MB/s is shown, and the scan moves from uploading to processing.
   Reference speeds (not for the new app): USB 815 MB in 22 s, about 37 MB/s (STATUS §7.7); Wi-Fi about 1.4 MB/s on the
   lab network (D-062: 772.5 MB in about 9 min). A 60 s recording is much smaller than those files.
2. **WAITING:** the link dropped. The upload restarts by itself, up to 3 times, from the beginning. If it does not,
   unplug and replug the cable, or check the Wi-Fi address, then upload again.
3. **Check on the PC** (read only):
   - `scripts/buildscan datasets`: the top row is `#9`, folder `scan_009_<id>`, with its arrival time and `runs: none`.
   - Server window (`scripts/buildscan server log`): `Saving as scan #9`, then `Upload complete: dataset/scan_009_...`,
     then `Job <job_id> started locally`.
   - `ls dataset/scan_009_*/` must contain `dataset.mp4`, `poses.csv`, `tracking.csv`, `points.csv`, `quality.csv` and
     `meta.json` (the six the server requires). The optional files (`depth.zip`, `camera.csv`, `anchors.csv`,
     `lens_metadata.json`, `camera_characteristics.json`) should also arrive; the STATUS §7.7 item for v0.3.6 asks to check
     them. Write down which are missing.
4. **Errors:**
   - `401 Missing or wrong upload token`: token mismatch (G0.2). Case A: empty `BUILDSCAN_UPLOAD_TOKEN`, restart.
   - `413 Upload too large`: only with the PR #48 code; the default limit is 4096 MB.
   - Any other refusal or cut upload: write it into the TRAINING entry and tell Umair before you change anything.
   - Status `Upload saved — processing disabled (dry_run mode)`: the server is in dry_run. Fix G1.7 and G2.3, then
     upload again.

### G6. Processing (watch it; about 150 min at the reference speeds)

1. **Get the job id and tag:** `python3 scripts/jobs.py list`, or `curl -s http://localhost:8000/jobs`. Then
   `python3 scripts/jobs.py status <job_id>` shows the step, the percentage and the last log lines. The tag is the `tag`
   field of `curl -s http://localhost:8000/status/<job_id>`; it has the form `srv` + `v` (v9) or `a` (`--auto`) + `MMDDHHMM`.
2. **Watch:** `scripts/buildscan watch 9 <tag>` (Ctrl+C stops watching only), or `python3 scripts/jobs.py watch <job_id>`.
   The status shows `step_index/total_steps`. The stage counts differ between documents (STATUS says 15, `buildscan watch`
   says 16, the server's list has 19 names): use the server's numbers and do not compare with the docs.
3. **Quiet PC during SfM.** From the start until COLMAP is finished, start no build, test, `scripts/buildscan web`,
   `scripts/buildscan view`, `scripts/buildscan run` or other job (memory "quiet-pc-during-sfm": R-058 ran out of memory).
4. **"Waiting: another pipeline run is using the GPU"** means another run is on the GPU. Find it (`screen -ls`,
   `pgrep -af run_full.sh`). Do not kill it without asking Umair.
5. **Done** when all of these are true:
   - `tail -n 3 dataset/scan_009_*/work_<tag>_sfm/gs_<tag>/run_full.log` ends with `=== all done <date> <time>: model ..., web bundle ...`;
   - `curl -s http://localhost:8000/status/<job_id>` shows `"status":"completed"`, a `web_bundle` folder name, and
     `"publish": null` (autopublish is off);
   - `scripts/buildscan results 9 <tag>` lists the outputs and the stage times (`stages.tsv`).
   The server marks a job completed only when the log has the `=== all done` line; any other end is `failed`.
6. **Failed:** the status is `failed` with an error such as `v9 pipeline ended without '=== all done' ... (last stage ...)`.
   Write the last stage and the error lines into TRAINING now, and tell Umair before you retry. A retry
   (`python3 scripts/jobs.py retry <job_id>`, or `POST /retry/<job_id>`) runs the same dataset again; it is not verified
   for the v9 path. Typical causes (PROCESSING_GUIDE): not enough overlap at COLMAP (re-record with slower movement),
   GPU memory (`scripts/buildscan gpu`).

**Expected times (cited, not extrapolated):**

| Run (TRAINING / runs.tsv) | Scan, recipe | Wall (min) | Stage times (min) |
|---|---|---|---|
| R-101 | #6 (259.8 s), v9, GPU COLMAP (`bs-colmap2`) | 148.2 | select 0.53, SfM 50.37, prior 5.21, init 19.42 (later stages are not in runs.tsv) |
| R-059 | #6, v9, earlier COLMAP | 183.8 | select 0.53, SfM 86.07, prior 5.23, init 19.41, train 50.53, layout 1.4, semantics 2D 17.6, mesh 0.3, meshlabels 1.5, web 0.1 |
| R-158 | #6, `--auto`, GPU COLMAP | running when written | not measured yet |

The 60 s test room is much shorter than scan #6, so the run should be shorter, but **a time for a 60 s recording is not
measured**. Write the real stage times from `stages.tsv`.

### G7. TRAINING.md entry (before the job starts; close it at the end)

1. **Run number:** the highest `R-` number in `docs/progress/runs.tsv` and the TRAINING index, plus one. When this was
   written the highest was R-158 (running), so the next is **R-159**. Re-check: other branches use numbers too (D-091, D-096).
2. **Header** (template at the top of TRAINING.md): who (Umair, with the agent), machine (this PC, Ubuntu, RTX 4000 Ada),
   branch and commit (`git rev-parse --short HEAD` in the server's checkout), dataset (`scan_009_<id>`, its length from
   `meta.json`), command (`scripts/buildscan server start`, the phone upload, the job id), goal (exit gate a). Also write
   the recipe (G0.1), the token case (G0.2), the app version (G0.3), the route (USB or Wi-Fi) and the phone model.
3. **Errors:** add each one the moment it happens (time, stage, exact message, cause, fix, resolved yes/no), including
   the failed steps of this checklist.
4. **At the end:** the output folder, stage times, the publish result (G9), the site and phone result (G10), the verdict
   (kept / rejected / inconclusive), the index row and the `runs.tsv` row. Close it even if the test failed.

### G8. Web bundle check, locally (5 min, after SfM has finished)

1. **The bundle folder:** `ls prototype/web-ui/public/scans/ | grep scan_009`. Inside it there must be `scan.json`, the
   `*.spz` files and `mesh.glb`. The set should match scan #8's folder (`scan_008_7b486c855ed6_r1119c`: `ceiling.spz`,
   `electrical.spz`, `floor.spz`, `mesh.glb`, `openings.spz`, `other.spz`, `scan.json`, `walls.spz`). `plan.png` is not
   in the folder: the publish step adds it from the run's `layout/` folder.
2. **Start the local site:** `scripts/buildscan web` (screen `web`). Open `http://localhost:3000`, then the Projects tab.
   Expect a card for scan #9 (D-074: every bundle on disk is listed).
3. **Open the card** and write down the same checks as section E: splats render (not blank or a grey blob; headless Chrome
   cannot show splats, LOG 2026-11-30, so use a real browser); the start view is inside the room and the right way up;
   the plan (`layout/plan.png`) looks like the room.
4. **Stop the dev server when done:** `scripts/buildscan stop web`.

### G9. Publish to R2 within the cap (5 min)

The bucket must never pass 10 GB (CLAUDE.md, D-077). `publish_scan.py` measures the whole bucket and refuses above a
**9.50 GB** cap. Nothing in this step changes the cap.

1. **Look (read only):** `scripts/buildscan published`. Expect `bucket: <size> stored (<size> of it in archive/), cap 9.50 GB`
   and the list of published bundles (scan #8 is published, D-104). The bucket size is **not measured** in these records;
   this read is the first.
2. **Dry run (uploads nothing):** `scripts/buildscan publish 9 <tag> --room "<room name>" --dry-run`.
   Expect `would upload ...` lines and `bucket: <size> stored now, <size> after this publish, cap 9.50 GB`.
   If the "after" figure is above the cap, **stop** and go to step 4.
3. **Publish:** `scripts/buildscan publish 9 <tag> --room "<room name>"`.
   Expect one `<file> ok` line per file, then `published: N bundle(s) in scans/<owner>/index.json; bucket now ... of the 9.50 GB cap`.
   If you see `(no TRAINING.md run for this tag)`, the TRAINING entry (G7) is missing: write it, then publish again.
   Before publishing, check the video: if a person is visible, ask Umair first. The privacy rules (PR1 / PR2, STATUS §7.1)
   are not settled; D-104 kept scan #8 public with a person visible.
4. **Refused.** The script prints `NOT published: ... would bring the bucket to ..., above the 9.50 GB cap (D-077)`.
   Do **not** raise or remove the cap (`R2_MAX_BYTES`), do not edit the script, do not unpublish or delete other scans
   to make room, and do not try another upload path. Write both numbers (stored now, after) into the TRAINING entry and
   tell Umair. He chooses what to free (D-077). Unpublishing only moves files to `archive/`, which still counts.
   In the server's job status a refusal appears as `"publish": {"status": "refused"}`, but only when autopublish is on.
5. **Other messages:** `missing in .env: R2_...` means G1.6; `boto3 is missing` means install boto3 in the `bs-server`
   environment (the script says `pip install boto3`); `copy to ... not confirmed` or `upload of ... not confirmed` means
   stop, write it down and tell Umair (the index is not changed then).
6. **Check:** `scripts/buildscan published` lists scan #9 with its tag and room. Write the result into the TRAINING entry.

### G10. Open it on the deployed site and on the phone (5 min)

1. **Deployed site:** `https://build-scan-3d.vercel.app/` (D-076), then the Projects tab. The card names the owner and
   the scan ("Umair · scan #9", D-076 addendum). The site reads the bucket index on each request, so no redeploy is
   needed, but a new bundle can take a few minutes to appear: reload after about 5 min. If it is still missing after
   10 min, check `scripts/buildscan published` (is it listed?) and tell Umair.
2. **Open the card, then the viewer.** Check the same things as G8 step 3. Write down the viewer address. LOG 2026-11-30
   shows the form `/viewer/run-umair-scan_008_...` for another scan; write down what the address for scan #9 really is.
3. **On the phone:** open the same address in the phone's browser (Wi-Fi or mobile data). Write down: loads yes or no,
   time to first picture, splats render yes or no. The phone viewer has not been tested on a device before.
4. The deployed site is built from `master`, and its card and header changes (D-102, D-103, PR #45) are not merged. If
   the card looks like the old version, that is expected; the bundle itself is still what the test checks.

### G11. What to write down (TRAINING entry, then the LOG block for the day)

| Item | Value |
|---|---|
| Recipe (G0.1), token case (G0.2), app version (G0.3) | |
| Server commit (`git rev-parse --short HEAD`) and the `/config` output | |
| Recording: start and end time, length in s, room, people in view | |
| Upload: route (USB or Wi-Fi), size in MB, time, WAITING yes or no, errors | |
| Job id, tag, COLMAP line from the log, job start and end time | |
| Stage times (`stages.tsv`), wall time, GPU use if seen | |
| Result: `=== all done` yes or no, web bundle folder, stage errors | |
| Local check (G8): splats, start view, plan | |
| Publish: bucket before, after, cap; refused yes or no | |
| Site and phone (G10): addresses, loads yes or no, splats yes or no | |
| Verdict: pass, fail or inconclusive, with one line why | |

### G12. If something goes wrong

| Symptom | Check | Action |
|---|---|---|
| Phone bar red, *Not connected* | `curl -s http://localhost:8000/health` on the PC; is the phone on the same Wi-Fi? | Start the server (G2). Check the address (`scripts/buildscan ip`). Check that port 8000 is not blocked. |
| Phone gets 401 | token in `.env` against the app (G0.2) | Case A: empty `BUILDSCAN_UPLOAD_TOKEN`, restart. Case B: the same value on both sides. |
| Upload arrives, job says dry_run | `curl -s localhost:8000/config` | `PROCESSING_MODE=local` in `.env`, restart (G1.7, G2). |
| Job waits: another run uses the GPU | `screen -ls`, `pgrep -af run_full.sh` | Wait. If it is a stuck run, tell Umair. |
| Job failed | `curl -s localhost:8000/status/<job_id>` and the log tail | Write it into TRAINING; tell Umair before a retry. |
| Publish refused (cap) | `scripts/buildscan published` | Stop; tell Umair (G9 step 4). |
| Card missing on the site | `scripts/buildscan published`, wait 5–10 min | If it is listed but not shown, tell Umair. |

### Differences found in the docs (2026-11-30): check these on the day

1. D-105 and D-109 say R-149 for the `--auto` run; the run is R-158 (R-149 to R-157 are Zaid's runs).
2. PROCESSING_GUIDE on `feature/server-auto` tells you to use `scripts\start_server.bat` and `scripts\jobs.bat` (Windows).
   On this PC use `scripts/buildscan server start` and `python3 scripts/jobs.py`. The `scripts/buildscan` help text says
   "(port 8000, dry_run)", and `start_server.sh` defaults to dry_run when `PROCESSING_MODE` is not set.
3. The environment list in PROCESSING_GUIDE does not say that `PROCESSING_MODE=local` is needed for this test.
4. The token variables and the 401 / 413 rules are only in PROCESSING_GUIDE on `origin/feature/server-token` (PR #48,
   base `feature/server-auto`, not merged yet).
5. D-111 says the token field ships with the D-107 app release, but the pathfinding branch has no token field yet
   (STATUS §7.7 lists it as step 4 of Track D, not done).
6. Stage counts: STATUS says 15 stages, `buildscan watch` says 16, `server/pipeline.py` lists 19 names.
7. The deployed site is built from `master`, but the site changes (PR #45) and the dashboard changes (PR #47) are not merged.
8. R-158 is still "running" in TRAINING.md and runs.tsv when this was written (2026-11-30, 19:37); close it when it ends (CLAUDE.md §6).
