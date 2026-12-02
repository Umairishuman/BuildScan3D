"""Can this recording be processed at all? Runs in seconds, before the 70 - 110 min pipeline (run_full.sh).

Two levels. STOP: no model can come out of it (no video, nothing decodes, black picture, no camera poses, disk full).
WARN: the result will be worse; the run goes on and the reasons are shown with the scan. check_capture.py is the detailed
report for a person; its FAIL lines are no reason to stop (scan_009 fails it with 64 % tracking lost and still gives a
model, R-145), so this is a separate, smaller check.

  python src/arcore3dgs/capture_gate.py <dataset> [--json out.json]     exit 0 = go (maybe with warnings), 3 = stop
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import read_csv_rows  # noqa: E402

MIN_SECONDS = 5.0          # shorter: fewer than ~25 keyframes at the default 0.2 s window
SHORT_SECONDS = 30.0
LONG_SECONDS = 600.0
MIN_POSES = 10
BLACK = 8.0                # mean luma 0 - 255
DARK = 35.0                # the app's own "too dark" limit (QualityMonitor.DARK_BAD)
DIM = 60.0                 # QualityMonitor.DARK_WARN
OVER_SHARE = 0.25          # share of pixels >= 245: QualityMonitor.OVER_BAD
LIGHT_JUMP = 60.0          # change of mean luma between neighbouring samples (about a quarter of the range)
STOP_DISK_GB, WARN_DISK_GB = 3.0, 12.0
SAMPLES = 24


def sample_video(path, n=SAMPLES):
    """(frames, fps, size, [(mean luma, overexposed share, 64 x 36 grey) or None per sample])"""
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        return 0, 0.0, (0, 0), []
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = float(cap.get(cv2.CAP_PROP_FPS))
    size = (int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)))
    out = []
    for k in np.unique(np.linspace(0, max(total - 1, 0) * 0.98, n).astype(int)):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(k))
        ok, f = cap.read()
        if not ok or f is None:
            out.append(None)
            continue
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        small = cv2.resize(g, (64, 36), interpolation=cv2.INTER_AREA).astype(np.float32)
        out.append((float(small.mean()), float((g[::4, ::4] >= 245).mean()), small))
    cap.release()
    return total, fps, size, out


def has_data_stream(mp4):
    """True when the MP4 has ARCore's sensor tracks; also True when that cannot be found out (no ffprobe)."""
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", mp4],
                           capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return True
    return r.returncode != 0 or "data" in r.stdout


def check_video(path, stop, warn, facts):
    n, fps, wh, smp = sample_video(path)
    good = [s for s in smp if s is not None]
    dur = n / fps if fps > 0 else 0.0
    facts.update(video_frames=n, fps=round(fps, 2), seconds=round(dur, 1), width=wh[0], height=wh[1],
                 samples=len(smp), samples_decoded=len(good))
    if not good:
        stop.append("the video cannot be read (cut off or damaged)")
        return
    if len(good) < 0.5 * len(smp):
        stop.append(f"only {len(good)} of {len(smp)} places in the video can be read (damaged)")
    elif len(good) < len(smp):
        warn.append(f"parts of the video cannot be read ({len(smp) - len(good)} of {len(smp)} samples)")
    if dur < MIN_SECONDS:
        stop.append(f"the recording is too short ({dur:.1f} s, at least {MIN_SECONDS:.0f} s are needed)")
    elif dur < SHORT_SECONDS:
        warn.append(f"short recording ({dur:.0f} s): only a part of a room can be reconstructed")
    elif dur > LONG_SECONDS:
        warn.append(f"long recording ({dur / 60:.0f} min): keyframes are thinned out to fit the memory")
    if wh != (1920, 1080):
        warn.append(f"video is {wh[0]} x {wh[1]}; the pipeline was only tested with 1920 x 1080")
    lum = np.array([s[0] for s in good])
    over = np.array([s[1] for s in good])
    dark = float((lum < DARK).mean())
    facts.update(luma_median=round(float(np.median(lum)), 1), luma_min=round(float(lum.min()), 1),
                 luma_max=round(float(lum.max()), 1), dark_share=round(dark, 3),
                 overexposed_share=round(float((over >= OVER_SHARE).mean()), 3))
    if np.median(lum) < BLACK:
        stop.append(f"the picture is black (mean brightness {np.median(lum):.0f} of 255): lens covered or no light")
    elif dark > 0.3:
        warn.append(f"dark recording: {100 * dark:.0f}% of it is below the app's brightness limit; more noise and motion "
                    "blur, switch the lights on")
    elif (lum < DIM).mean() > 0.3:
        warn.append("dim recording: long exposure, move slowly or add light")
    if (over >= OVER_SHARE).mean() > 0.2:
        warn.append("large parts are overexposed (window or lamp): no detail can be reconstructed there")
    if len(lum) > 2 and np.abs(np.diff(lum)).max() > LIGHT_JUMP:
        warn.append("the light changes strongly during the recording (lights switched, or a window came into view)")
    if len(good) >= 3 and max(float(np.abs(a[2] - b[2]).mean()) for a, b in zip(good[:-1], good[1:])) < 0.5:
        stop.append("the picture never changes: the camera did not move or the video is frozen")


def check(dataset, disk_gb=None):
    """{"ok": bool, "stop": [reasons], "warn": [reasons], "facts": {...}}"""
    stop, warn, facts = [], [], {}

    def p(n):
        return os.path.join(dataset, n)

    if not os.path.exists(p("dataset.mp4")) or os.path.getsize(p("dataset.mp4")) == 0:
        stop.append("there is no video (dataset.mp4 missing or empty)")
    else:
        check_video(p("dataset.mp4"), stop, warn, facts)
    if not os.path.exists(p("poses.csv")):
        stop.append("there are no camera poses (poses.csv missing)")
    else:
        P, bad = read_csv_rows(p("poses.csv"), 12)
        facts.update(poses=len(P), poses_unreadable=bad)
        if len(P) < MIN_POSES:
            stop.append(f"ARCore never tracked the camera ({len(P)} usable poses): no scale and no camera data")
        else:
            if bad:
                warn.append(f"{bad} damaged line(s) in poses.csv are ignored")
            span = float(np.ptp(P[:, 1:4], axis=0).max())
            facts["camera_travel_m"] = round(span, 2)
            if span < 0.3:
                warn.append(f"the camera stayed on one spot ({span:.2f} m): walk around, turning alone gives no depth")
    if os.path.exists(p("tracking.csv")):
        with open(p("tracking.csv"), errors="replace") as f:
            st = [ln.split(",")[1].strip() for ln in f if ln[:1].isdigit() and "," in ln]
        if st:
            lost = float(np.mean([s != "TRACKING" for s in st]))
            facts["tracking_lost"] = round(lost, 3)
            if lost > 0.15:
                warn.append(f"ARCore lost tracking for {100 * lost:.0f}% of the recording (plain walls, fast turns or poor "
                            "light): sizes may be wrong")
    if not os.path.exists(p("imu.npz")) and os.path.exists(p("dataset.mp4")) and not has_data_stream(p("dataset.mp4")):
        warn.append("no motion-sensor data in the recording: keyframes are chosen by sharpness only and gaps in the camera "
                    "path cannot be filled")
    free = shutil.disk_usage(dataset).free / 1e9 if disk_gb is None else disk_gb
    facts["disk_free_gb"] = round(free, 1)
    if free < STOP_DISK_GB:
        stop.append(f"the disk is full ({free:.1f} GB free): a run would fail part way")
    elif free < WARN_DISK_GB:
        warn.append(f"little disk space ({free:.1f} GB free)")
    return dict(ok=not stop, stop=stop, warn=warn, facts=facts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dataset")
    ap.add_argument("--json", default="")
    a = ap.parse_args()
    res = check(a.dataset)
    if a.json:
        os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
        with open(a.json, "w") as f:
            json.dump(res, f, indent=1)
    print("capture check:", json.dumps(res["facts"]))
    for w_ in res["warn"]:
        print("capture check WARNING:", w_)
    for s_ in res["stop"]:
        print("capture check STOP:", s_)
    return 0 if res["ok"] else 3


if __name__ == "__main__":
    sys.exit(main())
