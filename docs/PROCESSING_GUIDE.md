# BuildScan 3D — Processing Guide

End-to-end guide for scanning on the phone, processing on a GPU, and viewing the 3D result.

> **Two pipelines.** This guide covers the phone-upload server (`server/`). It runs the older, simpler
> pipeline: COLMAP SfM and plain splatfacto. The best results come from the v9/v10 command-line pipeline
> (`src/arcore3dgs/run_v8.py`, then layout, semantic labelling, mesh and web export). It isn't wired into the
> server yet. For its commands, timings and current results, see [progress/STATUS.md](progress/STATUS.md).

---

## Prerequisites

| Component | What you need |
|-----------|--------------|
| **Phone** | Android device with ARCore support |
| **App** | BuildScan 3D APK installed (download from [GitHub Releases](../../releases)) |
| **Server PC** | Python 3.10+, on the same WiFi as the phone |
| **GPU** | One of: RunPod account, local NVIDIA GPU, or a friend's GPU machine |

### Install server dependencies

```bash
cd FYP
pip install fastapi uvicorn python-multipart requests
```

For **local GPU** processing (your partner's machine), also set up the Python environments from the
README "Quick Start Guide" (`requirements.txt`, `requirements-system.txt`, `requirements-semantic.txt`) and the
COLMAP 4.2 CUDA build in `tools\colmap_dl\`.

---

## Quick Start

### 1. Start the server

Set the processing mode first. The default is `dry_run` (uploads are saved, nothing is processed), so for real
processing on this PC put `PROCESSING_MODE=local` in `.env` (see [Environment Variables](#environment-variables)).

```bash
scripts\start_server.bat          # Windows
```

```bash
scripts/start_server.sh           # Linux, foreground (Ctrl+C stops it)
scripts/buildscan server start    # Linux, detached in the screen session bs-server
scripts/buildscan server log      # Linux: attach to that session (leave with Ctrl+A then D)
scripts/buildscan server stop     # Linux: stop it
```

`start_server.sh` is the Linux twin of `start_server.bat`. It loads `.env`, defaults to `dry_run`, and runs the
server in the micromamba env `bs-server` (created once; the steps are in the header of `scripts/start_server.sh`).
`scripts/buildscan server` only wraps it in a `screen` session (`scripts/buildscan` help: `server start|stop|log`).

This will show:
- The processing mode (Dry Run / RunPod / Local)
- The IP address to enter in the phone app

### 2. Choose processing mode

Open the **Job Manager** in another terminal:

```bash
scripts\jobs.bat                  # Windows
```

```bash
python3 scripts/jobs.py           # Linux (same menu; needs no other setup, it talks to localhost:8000)
python3 scripts/jobs.py mode      # Linux: show the current mode and settings only
```

Pick option **7) Processing mode**, then choose:

| Mode | When to use |
|------|-------------|
| **local** | Your machine has an NVIDIA GPU with COLMAP + Nerfstudio installed |
| **runpod** | Use RunPod cloud GPUs (costs credits, needs `RUNPOD_API_KEY` in `.env`) |
| **remote** | SSH into a friend's GPU machine (prompts for IP, port, user) |
| **dry_run** | Just save uploads, don't process (for testing the app) |

Option 7 changes the mode only while the server runs. For the mode to survive a restart, set `PROCESSING_MODE` in
`.env` as well (see below). Without it, a restart goes back to `dry_run`.

### 3. Record a scan

1. Open BuildScan 3D on your phone
2. The app will auto-discover the server on your network, or enter the IP manually
3. Point the camera at the area you want to scan
4. Tap **Record** — slowly walk around the subject (30-60 seconds is usually enough)
5. Tap **Stop** — choose **Upload & Process** to send it to the server

### Upload over a USB cable (fastest, no Wi-Fi needed)

With the phone on a USB cable, the app uploads through the cable: no Wi-Fi, no IP address, no firewall rule.
`scripts/start_server.sh` starts `scripts/usb_link.sh`, which runs `adb reverse tcp:8000 tcp:8000` whenever a phone
is plugged in, so the phone's own `http://127.0.0.1:8000` reaches this PC's server. The app always tries the cable
first and falls back to Wi-Fi.

**Once, on the Linux PC** (no sudo; `adb` from Google's platform-tools in your home folder):

```bash
cd ~/Downloads && curl -LO https://dl.google.com/android/repository/platform-tools-latest-linux.zip
mkdir -p ~/.local/share/android && unzip -o platform-tools-latest-linux.zip -d ~/.local/share/android
mkdir -p ~/.local/bin && ln -sf ~/.local/share/android/platform-tools/adb ~/.local/bin/adb
adb version
```

If `adb devices` later says `no permissions`, Linux needs the Android USB rules once (needs sudo):
`sudo apt install android-sdk-platform-tools-common`, then unplug and plug the phone in again.

**Once, on the phone:** Settings → About phone → tap *Build number* 7 times; then Settings → System →
Developer options → **USB debugging** on. When you plug the cable in, tap **Allow** on the "Allow USB debugging?"
prompt (tick *Always allow from this computer*).

**Every time:** start the server, plug the phone in. The server window prints
`USB  phone <serial> connected: the app uploads over the cable`, and the bar at the top of the app's **Scans**
screen turns green: **Connected · USB cable**.

| Bar in the app | Meaning |
|---|---|
| green, *Connected · USB cable* | uploads go over the cable |
| blue, *Connected · Wi-Fi &lt;address&gt;* | uploads go over the network to that server |
| red, *Not connected* | no server answers; the line under it says why (no network, mobile data, server not answering) |

During an upload the scan shows the route, MB sent, MB/s and the time left, and the screen stays on. If the
connection drops, the upload fails within 30 s, the scan shows **WAITING**, and the upload restarts by itself as soon
as the server is reachable again (over the cable or Wi-Fi), up to 3 times. An upload always starts from the
beginning: the server does not keep partial uploads.

### 4. Monitor processing

In the Job Manager (`scripts\jobs.bat`, or `python3 scripts/jobs.py` on Linux):

- **1) List jobs** — see all jobs and their status
- **3) Watch job** — live-tail the logs as processing happens
- **5) Full logs** — dump everything if something went wrong

On Linux, `scripts/buildscan watch <scan>` shows the stage a run in `dataset/<scan>/` is on (server jobs use tags
that start with `srv`; see the stage count under Processing Pipeline).

### 5. View the result

Once complete, the output `splat.ply` is saved in `dataset/scan_<id>/splat.ply`. Load it in the web viewer or any 3D Gaussian Splatting viewer.

---

## Reprocessing Existing Scans

Don't want to re-record every time? You don't have to.

In the Job Manager (`scripts\jobs.bat`), pick option **6) Reprocess existing scan**. It lists all scan datasets already on disk and lets you queue one for processing without re-uploading from the phone.

You can also hit the API directly:

```bash
curl -X POST http://localhost:8000/reprocess -d "dataset_name=scan_1750266764fa&iterations=30000"
```

With an upload token set, add `-H "X-BuildScan-Token: $BUILDSCAN_UPLOAD_TOKEN"` (see "Server security" below).

---

## Processing Pipeline

**Local mode runs the v9 pipeline** (`scripts/run_full.sh`, D-105): keyframes → COLMAP → (with `--auto`: analyze,
sensor path, densify) → priors → 3DGS training → layout → semantics → mesh → web bundle → floor plan. The app shows
each stage's name as it starts. Each job gets its own tag (`srv` + `v`/`a` + `MMDDHHMM`, e.g. `srva11301422`), so a
reprocess never overwrites an earlier result: model in `dataset/<scan>/work_<tag>_sfm/gs_<tag>/`, web bundle in
`prototype/web-ui/public/scans/<scan>_<tag>/` (`/status/<id>` → `web_bundle`). A job counts as done only when
`run_full.log` ends with `=== all done`. One run uses the GPU at a time: a second job waits (also for a run started
with `scripts/buildscan run`). No end-to-end time is given here: it depends on the recording (R-101: 148.2 min for
scan #6 with the GPU COLMAP).

**Stage count.** The job's progress (`progress_pct`, `total_steps` in `/status`) is counted over the 19 names in
`V9_STAGES` (`server/pipeline.py`, lines 42-43; `total_steps` set at line 280). Those are the stages of
`scripts/run_full.sh` (its `ALL` list, line 47). A default local job (recipe v9, no `--auto`) runs 16 of them:
`analyze`, `sensor` and `densify` run only with `--auto` (`run_full.sh` header; `src/arcore3dgs/run_v8.py`). So
the progress bar counts out of 19 while a default job emits 16 stage markers. The 16-stage list is the one
`scripts/buildscan watch` uses (`scripts/watch_run.py`, `STAGES`, lines 19-36).

RunPod and remote modes still run the old **v3** steps below (not ported yet); so does `BUILDSCAN_PIPELINE=v3`:

| Step | What it does | Typical time |
|------|-------------|-------------|
| **1. Fallback** | Bridges IMU gaps in pose data | ~5s |
| **2. Prepare** | Extracts video keyframes + camera intrinsics | ~30s |
| **3. COLMAP SfM** | Feature matching & sparse reconstruction | 2-10 min |
| **4. Export** | Converts to Nerfstudio format | ~10s |
| **5. Train** | 3D Gaussian Splatting (splatfacto) | 3-5 min on RTX 4090 |
| **6. Export Splat** | Saves final `splat.ply` | ~15s |

---

## Job Manager Reference

Run `scripts\jobs.bat` for the interactive menu, or use direct commands. Linux: the same commands with
`python3 scripts/jobs.py` in place of `scripts\jobs.bat` (`scripts/jobs.py` is the one program; the `.bat` only calls it).

```
scripts\jobs.bat                    Interactive menu
scripts\jobs.bat list               List all jobs
scripts\jobs.bat status <job_id>    Show status + recent logs
scripts\jobs.bat logs <job_id>      Full log dump
scripts\jobs.bat watch <job_id>     Live-tail a job
scripts\jobs.bat retry <job_id>     Retry a failed job
scripts\jobs.bat mode               Show current processing mode
```

```bash
python3 scripts/jobs.py                    # Interactive menu
python3 scripts/jobs.py list               # List all jobs
python3 scripts/jobs.py status <job_id>    # Show status + recent logs
python3 scripts/jobs.py logs <job_id>      # Full log dump
python3 scripts/jobs.py watch <job_id>     # Live-tail a job
python3 scripts/jobs.py retry <job_id>     # Retry a failed job
python3 scripts/jobs.py mode               # Show current processing mode and settings
```

`scripts/jobs.py mode` only shows the settings. Changing the mode is done in the menu (option 7); the command
form with an argument also opens that menu.

---

## Server API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Server status + current mode |
| `GET` | `/config` | Full configuration |
| `POST` | `/config` | Update mode, API keys, remote GPU settings (only from the PC itself; token) |
| `POST` | `/upload` | Upload a new scan (multipart form; token; at most `BUILDSCAN_MAX_UPLOAD_MB`) |
| `GET` | `/jobs` | List all jobs |
| `GET` | `/status/<id>` | Job status + recent logs |
| `GET` | `/logs/<id>` | Full log output |
| `POST` | `/retry/<id>` | Retry a failed job (token) |
| `POST` | `/jobs/<id>/cancel` | Cancel a job (token) |
| `GET` | `/datasets` | List scan datasets on disk |
| `POST` | `/reprocess` | Queue an existing dataset for processing (token; folder name from `/datasets`) |
| `GET` | `/download/<id>` | Download the finished `splat.ply` |

"token" = needs the header `X-BuildScan-Token` when `BUILDSCAN_UPLOAD_TOKEN` is set (D-111).

Interactive API docs: http://localhost:8000/docs

---

## Environment Variables

Set these in `.env` (loaded automatically by `start_server.bat` and `scripts/start_server.sh`):

```env
PROCESSING_MODE=local            # REQUIRED for real processing. dry_run (the default if unset: uploads are only
                                 # saved), local, runpod, or remote. The server reads it at start-up (server/main.py)
RUNPOD_API_KEY=rpa_xxxxx         # Required for runpod mode
RUNPOD_GPU_TYPE=NVIDIA RTX 3090  # GPU to request from RunPod
REMOTE_GPU_HOST=192.168.1.50     # Friend's GPU machine IP (for remote mode)
REMOTE_GPU_PORT=22               # SSH port
REMOTE_GPU_USER=root             # SSH user
REMOTE_SKIP_SETUP=false          # Skip installing deps on remote (if already done)
MAX_POD_LIFETIME=7200            # Safety: kill RunPod pod after this many seconds (default 2 h)

# local mode (server/pipeline.py); shown read-only by GET /config, not changeable over the network (OD-20)
BUILDSCAN_PIPELINE=v9            # v9 (default, run_full.sh) or v3 (old recipe)
BUILDSCAN_RECIPE=v9              # v9 (default: hand-set R-023 recipe) or auto (run_v8.py --auto, D-099 / D-105)
# BUILDSCAN_V9_ARGS="..."        # full run_v8.py arguments instead of a named recipe
# BUILDSCAN_COLMAP=/path/colmap  # default: bs-colmap2 (GPU) if installed, else bs-colmap (D-082)
BUILDSCAN_AUTOPUBLISH=0          # 1 = publish each finished job to the online site (R2) with publish_scan.py;
                                 # refused, not retried, above the 9.5 GB cap (D-077); needs the R2_* / PUBLISH_OWNER keys

# security (D-111, section "Server security" above)
BUILDSCAN_UPLOAD_TOKEN=          # shared token, header X-BuildScan-Token; empty = server open (warning at start-up)
BUILDSCAN_MAX_UPLOAD_MB=4096     # largest upload accepted (413 above it)
```

**Web bundle compression (`run_full.sh`, stage `webc`, D-115):** after `web`, the bundle's splat groups are rewritten as
`.sog` (SOG v2, preset `src/splat_compress/v3_gpu/config.web.json`) on the GPU, about 22 – 30 % smaller than the `.spz`
files (measured on four scans, TRAINING R-157). It needs `tools/splat-transform` (`scripts/setup_linux.sh`, step 9);
without it, or with `WEBC=0` in the environment of `run_full.sh`, the bundle keeps the `.spz` files. A failed `webc`
only warns. The replaced `.spz` files are moved to `gs_<tag>/web_spz/`.

---

## Server security: upload token, config, size limit (D-111)

Without protection anyone on the same network can upload, cancel, reprocess and change the processing target
(D-100). The server has four controls (docs/SECURITY.md S1 – S4):

| Control | What it does |
|---|---|
| **Upload token** (S1) | When `BUILDSCAN_UPLOAD_TOKEN` is set, every `POST` that changes something (`/upload`, `/config`, `/reprocess`, `/retry/<id>`, `/jobs/<id>/cancel`, `/run-on-pod`) must carry the same value in the HTTP header **`X-BuildScan-Token`**, or it gets `401`. Compared in constant time. Reads (`/health`, `/status`, `/jobs`, `/logs`, `/datasets`, `/download`, `GET /config`) stay open. |
| **Open when unset** | Without the variable the server accepts everything as before and prints a warning at start-up (`BUILDSCAN_UPLOAD_TOKEN is not set: the server is OPEN ...`), so an app without the token field keeps working. |
| **`/config` from the PC only** (S2) | `POST /config` (mode, RunPod key, SSH host) is accepted only from `127.0.0.1` / `::1`, otherwise `403`. `GET /config` never shows the RunPod key (only `runpod_api_key_set`). |
| **Dataset-name check** (S3) | `/reprocess` and `/run-on-pod` accept only a folder name directly under `dataset/` (letters, digits, `_`, `-`, `.`; no `/`, `\`, `..`, no leading `.`, no symlink out of `dataset/`), otherwise `400`. |
| **Upload size limit** (S4) | `BUILDSCAN_MAX_UPLOAD_MB` (default **4096**). A larger upload gets `413` before the body is saved (by its `Content-Length`, or counted while it arrives when there is none). The largest recordings so far were 815 MB (scan #3, TRAINING.md) and 772.5 MB (D-062), so 4 GB leaves room for recordings about five times larger. |

**Set the token on the server** (once): make a random value and put it in `.env` (never committed):

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(24))"
# .env
BUILDSCAN_UPLOAD_TOKEN=<the value printed above>
```

Restart the server (`scripts/buildscan server stop`, then `start`); the log says `Upload token set`. `scripts/jobs.py`
reads the same value from the environment or `.env` and sends it; for `server/test_upload.py` or `curl`, export it /
pass the header:

```bash
curl -X POST http://localhost:8000/reprocess -H "X-BuildScan-Token: $BUILDSCAN_UPLOAD_TOKEN" \
     -d "dataset_name=scan_006_1e457a214ce1&iterations=30000"
```

**Set the token in the app:** the app must send the header `X-BuildScan-Token: <token>` on its `POST /upload` (and
on any other `POST` it makes). The field for it in the app's **Server** tab ships with the app release of D-107
(D-111); until that release, leave `BUILDSCAN_UPLOAD_TOKEN` empty or the phone's uploads are refused with `401`
("Missing or wrong upload token").

**Changing the mode or keys** now happens on the PC: `.env`, or `scripts/jobs.py` option 7 (it talks to
`localhost`). A phone on the USB cable also arrives on `127.0.0.1` (adb reverse), but the app never posts to `/config`.

---

## Safety Features

- **Pod watchdog**: RunPod pods are automatically terminated after `MAX_POD_LIFETIME` seconds (default 2 h), even if a step hangs
- **Per-step timeouts**: Each pipeline step has its own timeout (e.g., training: 60 min, COLMAP: 40 min)
- **Always-terminate**: RunPod pods are killed in a `finally` block — errors, crashes, timeouts all trigger cleanup
- **Dry run mode**: Default mode saves uploads without spending GPU credits

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Phone can't find server | Make sure phone and PC are on the same WiFi. Check the IP shown by `start_server.bat` |
| Upload refused with 401 "Missing or wrong upload token" | The app's token differs from `BUILDSCAN_UPLOAD_TOKEN` in `.env` (or the app has no token field yet: leave the variable empty) |
| Upload refused with 413 "Upload too large" | Raise `BUILDSCAN_MAX_UPLOAD_MB` in `.env` and restart the server |
| `POST /config` refused with 403 | Change the config on the PC itself (`.env` or `scripts/jobs.py`), not from another device |
| Upload stuck / slow | Check firewall isn't blocking port 8000. Try `curl http://localhost:8000/health` |
| Job failed at COLMAP | Usually means not enough visual overlap in the scan. Re-record with slower movement |
| Job failed at training | Check GPU memory. Reduce iterations (`iterations=10000`) for testing |
| RunPod pod still running | Check RunPod dashboard. The watchdog should have killed it, but verify manually |
| "SSH connection failed" (remote mode) | Set up SSH key auth: `ssh-copy-id user@remote-ip` |

---

## For Your Partner (Local GPU Setup)

If your partner has their own NVIDIA GPU:

1. Clone the repo on their machine
2. Install dependencies: the three Python environments from the README "Quick Start Guide", plus COLMAP 4.2 in `tools\colmap_dl\`
3. Run `scripts\start_server.bat`
4. In another terminal: `scripts\jobs.bat` → option **7** → pick **local**
5. Upload from the phone to their server IP
6. Processing runs on their GPU — no cloud costs
