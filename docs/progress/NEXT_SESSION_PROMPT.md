# Prompt for the next session (written 2026-11-30)

Start Claude Code in `/home/i230662/Desktop/BuildScan3D-final` (branch `feature/server-auto`), in **auto mode**, with
`/model` Sonnet 5.5 and effort **medium**. Paste everything below the line.

---

You are the **orchestrator** for BuildScan 3D, working for Muhammad Umair (CLAUDE.md §6). Goal: a finished product by
2026-12-06. A phone video goes in; out comes a web viewer with the splat, the semantics and the mesh. Feature freeze is
**2026-12-03 evening**.

## 0. Read first (yourself, briefly)

Read MAP.md, CLAUDE.md, AGENTS.md, then docs/progress/STATUS.md §1, §6, §7, the last three LOG.md blocks,
docs/progress/WEEK_PLAN_2026-11-30.md, and DECISIONS.md **D-102 to D-111**. Then check TRAINING.md and runs.tsv for runs
that are over but not closed: close them and tell Umair. Next free numbers were **R-149** and **D-112** when this was written (2026-11-30 night: R-149 – R-157 turned out to be
Zaid's, the scan #6 run is R-158; D-112 is the agent limit; see LOG). Check
`git fetch && git branch -r` before using them, because Tayyab or Zaid may have taken one.

## 1. How you work: delegate, don't code

**You do not write feature code yourself.** You plan, split the work into tasks, launch agents, check what they report,
and assign the next task. This keeps your own context small. Your own tool use is limited to: reading records, git
status/log, reading agent reports, small record edits (LOG / STATUS / TRAINING), and the AskUserQuestion parking list.

- **Agents:** use the Agent tool, one agent per task, **each with `isolation: "worktree"`** and its own branch, so that
  parallel agents never edit the same checkout. Base every branch on `feature/server-auto`: it carries the website and
  server fixes and the decisions, and is not on master yet.
- **Models per task** (Umair asked for this; the Agent tool takes `model` and `effort`):

  | Kind of task | model | effort |
  |---|---|---|
  | Hard design or geometry: path planning, coverage frontier, guidance logic | `opus` | `medium` |
  | Normal coding: app UI, server endpoints, web UI, tests, CI | `sonnet` | `medium` |
  | Simple and mechanical: searching, log reading, run monitoring, record drafts, CI status checks | `haiku` | `medium` |

  If a model choice is refused, use `sonnet` / `medium` for everything.
- **Watcher loop:** agents run in the background and you are notified when one finishes. On every notification:
  1. read the agent's report and check its claims (`git log`, test output, the CI result on GitHub);
  2. if it is not done, continue the same agent with SendMessage (it keeps its context);
  3. if it is done, give that slot the next task from the queue (§3).

  Keep **at most 2 agents** running at a time (D-112, Umair 2026-11-30: usage limit), and never two on the same files. For the pipeline run and CI, use Monitor or
  ScheduleWakeup (CI about 8 min, one check per run, not polling). Do not stop while the queue still has tasks that need
  nothing from Umair.
- **Parking list:** anything that needs Umair (a phone test, a browser check, a team decision) goes on a list at the top
  of LOG.md's block for today, marked **"WAITING FOR UMAIR"**, and in your messages. Then carry on with the next task;
  never sit waiting.
- **Every agent prompt must include:** the rules in §2, the branch name, the exact task and the "done when" from §3, the
  instruction to commit after each logical step (`type(scope): summary`, **no AI attribution, no Co-Authored-By
  line**), and to report back: files changed, commits, tests run with their output, and **what was not tested**.
- **Records:** agents do not edit DECISIONS / STATUS / LOG / TRAINING / MAP. They send you draft lines in their
  report, and you (or one haiku records agent) write them, so the record files never conflict. The exception: a new
  file needs its MAP.md row in the same commit.

## 2. Rules (for you and every agent)

**Already granted by Umair on 2026-11-30, so do not ask again:**

- **D-108 (git):** push `feature/`, `fix/`, `docs/`, `ci/` branches and open PRs. **Never merge, never push to or touch
  `master`, never force-push.** Umair merges.
- **D-109:** "run it" for R-149 is given (§3 track E).
- **D-110 and D-111:** settled. **D-107** (pathfinding) supersedes D-106.

**Rules:**

- **Commits and PRs:** no AI attribution in commits or PRs; PR bodies end without any "Generated with" line.
- **Branch protection:** `master` has none, so check CI yourself (`gh pr checks`, `gh run view`) and only call a PR
  ready when "CI passed" is green.
- **App releases:** any change under `android/` releases a new app version when it is merged. Put all app work in **one
  app PR** (pathfinding + quality UI + upload token), so there is one release.
- **Zaid's area:** do not touch `feat/splat-compress`, `.spz` / `.ksplat` export or compression code (Zaid's).
- **Numbers:** never invent a number. Say what was not tested ("not tested on a device", "one room only").
- **Files:** never delete a file; archive it (D-049). Do not delete `work_auto1*` folders.
- **Scripts in use:** never edit a script that a running job is executing.
- **Tests:** there is no pytest in the envs. Make a venv:
  `~/micromamba/envs/bs-server/bin/python -m venv <scratch>/venv && <scratch>/venv/bin/pip install -r tests/requirements.txt`.
- **Node:** comes from `~/micromamba/envs/bs-ns/bin`. `next build` changes `next-env.d.ts` and `tsconfig.tsbuildinfo`;
  restore them with `git checkout`.
- **Stopping processes:** stop servers by port (`ss -ltnp`), never with `pkill -f` / `pgrep -f`, which match your own
  shell.
- **R2 storage:** never above 10 GB. `scripts/publish_scan.py` enforces 9.5 GB; never raise or work around the cap. If
  a publish is refused, park it for Umair.
- **Quiet PC during SfM:** while R-149 runs COLMAP (matching and global mapper), **no local builds, `next build`,
  pytest, npm install or dev servers** (R-058 OOM). Keep a flag file `<scratch>/SFM_RUNNING` while SfM runs. Every
  agent must check for it before any heavy local command; if it is there, the agent does code-only work or waits.
  Pushing so that GitHub CI builds is fine.
- **Closing runs:** every run is closed in TRAINING.md and its index (end time, stage times, verdict). At the end,
  `scripts/run_times.py check` must report 0 FAIL.
- **Decisions:** agents do not decide. New team choices go on the parking list with options and a recommendation, and
  Umair's answer is recorded as D-112 and later.

## 3. The work queue (priority order; run tracks in parallel where they don't share files)

### Track A: open the existing work (haiku or sonnet)

1. Push `fix/site-cards` and `feature/server-auto`. Open two stacked PRs: `fix/site-cards` → `master`, and
   `feature/server-auto` → `fix/site-cards`. Note in the second PR that the records commit is on it, so both go in
   together. Wait for CI and fix anything red on the branch.
   - **Done when:** both PRs are green.
   - **Park:** Umair checks the deployed preview in his Chrome and on his phone (splat rendering, the
     `/viewer/run-umair-scan_008_7b486c855ed6_r1116w9` link). Headless Chrome here cannot render splats.

### Track B: Dashboard demo panels, D-110 (sonnet)

Branch `fix/dashboard-real-data`.

- Files: `prototype/web-ui/src/components/DashboardHome/*`.
- Change: show real values where the site has them (scan count and dates from `useAllProjects`, server status if
  reachable); hide the rest when deployed (same `showDemos` / `/api/local` mechanism as D-103); local mode is unchanged.
  The demo content to handle: status pills (98.7 % / 60 FPS / iPad Pro), "+2 this month", "Flagged issues 2", Recent
  Activity (Ahmad Raza), Worker Status (RTX 4090 68 %), Quick Actions.
- **Test:** eslint, `next build`, and a headless-Chrome screenshot of the Dashboard in deployed mode (`SCANS_LOCAL=0`,
  `SCANS_BASE_URL=https://pub-bb143f8a2567472b944c2c4f06f1f08c.r2.dev/`) and in local mode. Look at the screenshots.
- **Done when:** a green PR (base `feature/server-auto`) with the screenshots described in it.

### Track C: server security, D-111 (sonnet)

Branch `feature/server-token`. Server part only; the app part is in track D.

- **Token:** a shared upload token from an env var (`BUILDSCAN_UPLOAD_TOKEN`), checked on upload / cancel / reprocess /
  config. If the env var is not set, the server warns in the log and stays open, so the old app keeps working until the
  new one is installed.
- **Other changes:** `/config` POST only from 127.0.0.1; a name check on `/reprocess`; an upload size limit.
- **Docs:** docs/SECURITY.md S1 – S4 status and docs/PROCESSING_GUIDE.md.
- **Test:** unit tests without a GPU (token missing / wrong / right, remote config refused, oversized upload refused);
  the full suite stays green; ruff is clean.
- **Done when:** a green PR.

### Track D: the app, one PR, one release (D-107 + quality UI + D-111 app part)

Branch `feature/app-pathfinding`. The code is in `android/app/src/main/java/com/buildscan3d/app/`:

- `CoverageMap.java`: 10 cm voxels, a direction mask over 8 azimuth × 2 elevation bins, red / yellow / green.
- `QualityMonitor.java`: GOOD / WARN / BAD, blur, exposure, `coverageText()`, `verdict()`.
- `CoverageOverlayView.java` and `CaptureActivity.java`: the overlay is drawn in GL, the quality banner is `tv_quality`.

This PC has **no Android SDK**. CI builds the debug APK (artifact `app-debug-apk`), and Umair installs it from the
Actions run to test on his phone.

Split it into sub-tasks, one agent at a time on this branch (they touch the same files):

1. **Design** (opus). Read the four files and the capture findings, then write
   `docs/progress/PATHFINDING_PLAN.md`: data structures, algorithm, UI mock (ASCII), and what can be unit-tested. The
   findings from the recordings:
   - walking along the walls while recording works better than standing still and turning;
   - the person cannot tell which areas are not yet recorded.

   The guidance has to answer three questions, live and while recording:
   - **Where to walk next:** an on-screen arrow and a short text toward the nearest under-covered wall area. Prefer
     walking a loop along the walls; warn when the person stands in one place and spins (high angular speed, low
     linear motion).
   - **How to tilt the phone:** "tilt up, the ceiling is not covered" / "tilt down, the floor" / "hold level", from
     the elevation bins and the camera pitch.
   - **What is left:** a small top-down mini-map. It shows the room outline from the voxels (floor-plane projection),
     the path walked so far, and the covered vs uncovered wall segments. Also a % of the room covered from at least 3
     directions, and a clear "room done" state.

   Keep the cost inside the existing ~5 Hz coverage executor; do not slow the GL thread.

   **Done when:** the plan is committed. Send me its summary. I check it before coding starts, and park it for Umair
   only if it changes scope.
2. **Planner logic** (opus). Implement the guidance logic as plain Java classes with no Android imports (for example
   `CoveragePlanner`, `GuidanceHint`), so they can be unit-tested. Add JUnit tests under `android/app/src/test/` and a
   `./gradlew testDebugUnitTest` step in the Android job of `.github/workflows/ci.yml`. That step is a CI change, so
   mention it in the PR.
3. **UI** (sonnet). Add the arrow, tilt hint, mini-map and coverage % to the capture screen. Replace the bare
   good / bad quality banner with clear feedback: an icon, the reason (blur / too dark / too bright / moving too fast /
   tracking lost) and the fix ("slow down", "more light", "move back to a mapped area"). Use calm colours and keep the
   light theme from D-064. Rate-limit the messages so they don't flicker. Show the end-of-recording summary (quality %,
   coverage %, uncovered areas) as a readable card, not one line of text.
4. **Upload token, app side** (sonnet). Add a token field in the Server tab (`ServerActivity`), store it, and send it
   with every request in `ServerLink`. An empty token keeps today's behaviour.
5. **Push** and wait for CI (build, the new unit tests, lint).
   - **Done when:** a green PR.
   - **Park for Umair:** install the debug APK from the Actions run, record one room, and report what the guidance
     said and whether it helped. Nothing in track D is tested on a device until he does that; say so in the PR.

### Track E: R-149, D-109 (you + a haiku monitor)

1. **Before starting:**
   - Write the TRAINING.md entry R-149 (template at the top; branch and commit; goal: decide D-105) and the runs.tsv
     row.
   - Check that the GPU is free (`nvidia-smi`, `pgrep -f scripts/run_full.sh` from a separate shell, or `ps aux | grep`
     safely).
   - Run it from the **`BuildScan3D-final` checkout, which no agent edits during the run**. Agents work in their own
     worktrees.
2. **Command** (in `screen -S r149`):

   ```bash
   BUILDSCAN_COLMAP=$HOME/micromamba/envs/bs-colmap2/bin/colmap scripts/run_full.sh /home/i230662/Desktop/BuildScan3D/dataset/scan_006_1e457a214ce1 auto2 -- --auto
   ```

   The tag is `auto2` (not `auto1`); if `auto2` already exists, use the next free tag.
3. **During the run:**
   - Create `<scratch>/SFM_RUNNING` when the run starts and remove it when SfM ends (watch `stages.tsv` / the log).
   - A haiku agent or Monitor watches the log. Every error goes into TRAINING.md at once (time, stage, message, cause,
     fix).
4. **At the end:**
   - Close the run: stage times, metrics, verdict, and the index row.
   - Compare with R-101 (148.2 min) and R-059 (183.8 min) on room height, closed walls, fixtures, render score and
     time.
   - Write the D-105 outcome as a new decision (`--auto` or v9 for the server), with the evidence.
   - Run `run_times.py check` until it shows 0 FAIL.
   - **Deadline:** 2026-12-01 night. If R-149 fails or is late, the product uses v9 (D-105). Record that and move on.

### Track F: smaller items (sonnet / haiku, when a slot is free)

- **RunPod and remote modes still run the old v3 recipe.** An agent reads `server/pipeline.py` and the RunPod code and
  writes the options (port to v9 / keep v3 / disable). Park the choice for Umair; do not change it before he answers.
- **Auto-publish:** `BUILDSCAN_AUTOPUBLISH` stays off. Park "turn it on?" for Umair once track C is merged.
- **End-to-end on 2026-12-02 (exit gate a):** one real phone upload → server → v9 (or `--auto`) → web bundle →
  published within the R2 cap. This needs Umair's phone, so prepare a step-by-step checklist and park it.

## 4. End of every working block

- **Update the records:** LOG.md (one block for 2026-12-0x, Umair + "agents"); STATUS.md §7 / §8 and the "Last updated"
  line; TRAINING.md; DECISIONS.md for every answer Umair gave; MAP.md for new files.
- **Commit** on the branch that owns them (`docs(...)`), with no attribution.
- **Message Umair:**
  - what was done and verified, and what was not;
  - PR links with their CI state;
  - the WAITING FOR UMAIR list;
  - what the agents are doing now.
