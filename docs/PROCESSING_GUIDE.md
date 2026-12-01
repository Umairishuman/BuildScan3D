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

```bash
scripts\start_server.bat
```

This will show:
- The processing mode (Dry Run / RunPod / Local)
- The IP address to enter in the phone app

### 2. Choose processing mode

Open the **Job Manager** in another terminal:

```bash
scripts\jobs.bat
```

Pick option **7) Processing mode**, then choose:

| Mode | When to use |
|------|-------------|
| **local** | Your machine has an NVIDIA GPU with COLMAP + Nerfstudio installed |
| **runpod** | Use RunPod cloud GPUs (costs credits, needs `RUNPOD_API_KEY` in `.env`) |
| **remote** | SSH into a friend's GPU machine (prompts for IP, port, user) |
| **dry_run** | Just save uploads, don't process (for testing the app) |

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

In the Job Manager (`scripts\jobs.bat`):

- **1) List jobs** — see all jobs and their status
- **3) Watch job** — live-tail the logs as processing happens
- **5) Full logs** — dump everything if something went wrong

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

Run `scripts\jobs.bat` for the interactive menu, or use direct commands:

```
scripts\jobs.bat                    Interactive menu
scripts\jobs.bat list               List all jobs
scripts\jobs.bat status <job_id>    Show status + recent logs
scripts\jobs.bat logs <job_id>      Full log dump
scripts\jobs.bat watch <job_id>     Live-tail a job
scripts\jobs.bat retry <job_id>     Retry a failed job
scripts\jobs.bat mode               Show current processing mode
```

---

## Server API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Server status + current mode |
| `GET` | `/config` | Full configuration |
| `POST` | `/config` | Update mode, API keys, remote GPU settings |
| `POST` | `/upload` | Upload a new scan (multipart form) |
| `GET` | `/jobs` | List all jobs |
| `GET` | `/status/<id>` | Job status + recent logs |
| `GET` | `/logs/<id>` | Full log output |
| `POST` | `/retry/<id>` | Retry a failed job |
| `GET` | `/datasets` | List scan datasets on disk |
| `POST` | `/reprocess` | Queue an existing dataset for processing |
| `GET` | `/download/<id>` | Download the finished `splat.ply` |

Interactive API docs: http://localhost:8000/docs

---

## Environment Variables

Set these in `.env` (loaded automatically by `start_server.bat`):

```env
PROCESSING_MODE=dry_run          # dry_run, local, runpod, or remote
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
```

**Web bundle compression (`run_full.sh`, stage `webc`, D-115):** after `web`, the bundle's splat groups are rewritten as
`.sog` (SOG v2, preset `src/splat_compress/v3_gpu/config.web.json`) on the GPU, about 22 – 30 % smaller than the `.spz`
files (measured on four scans, TRAINING R-157). It needs `tools/splat-transform` (`scripts/setup_linux.sh`, step 9);
without it, or with `WEBC=0` in the environment of `run_full.sh`, the bundle keeps the `.spz` files. A failed `webc`
only warns. The replaced `.spz` files are moved to `gs_<tag>/web_spz/`.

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
