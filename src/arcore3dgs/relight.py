"""Lighting test without a new recording: a copy of a keyframe folder with the light changed (TRAINING R-187).

The same room, walk and cameras under another light, so every difference in the result comes from the light. The change is
made in linear light with sensor-like noise, then re-encoded. A simulation: it has no longer exposure (so no extra motion
blur), no moving shadows and no lamp glare, which a really dim room has.

  python src/arcore3dgs/relight.py <work dir (frames.json, images/)> <out work dir> --mode dim|jumps|cast|blown
modes: dim    every frame 2.5 stops darker, with the noise of a high ISO
       jumps  exposure swings of +-1.25 stops every 8 s, and the light goes off (2 stops) for the second half
       cast   colour temperature drifts from warm to cold and back every 20 s
       blown  every other 6 s is overexposed by 1.75 stops (bright surfaces lose all detail)
"""
import argparse
import json
import os
import zlib
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np

MODES = ("dim", "jumps", "cast", "blown")
FULL_WELL = 4000.0         # electrons at white and base ISO (small phone pixel): shot noise
READ = 4.0                 # electrons


def settings(mode, t, duration):
    """(stops, [b, g, r] gains) of the frame at t seconds"""
    if mode == "dim":
        return -2.5, (1.0, 1.0, 1.0)
    if mode == "jumps":
        return 1.25 * np.sin(2 * np.pi * t / 8.0) - (2.0 if t > duration / 2 else 0.0), (1.0, 1.0, 1.0)
    if mode == "cast":
        k = np.sin(2 * np.pi * t / 20.0)
        return 0.0, (2.0 ** (-0.5 * k), 1.0, 2.0 ** (0.5 * k))
    if mode == "blown":
        return (1.75 if int(t // 6) % 2 else 0.0), (1.0, 1.0, 1.0)
    raise ValueError(f"unknown mode {mode!r}")


def relight(bgr, stops, gains, rng):
    lin = (bgr.astype(np.float32) / 255.0) ** 2.2
    lin *= np.float32(2.0 ** stops) * np.array(gains, np.float32)
    if stops < 0:            # less light: the sensor collects fewer electrons, so the noise is larger relative to the signal
        e = np.maximum(lin, 0) * FULL_WELL
        lin = (e + rng.standard_normal(lin.shape, np.float32) * np.sqrt(e + READ ** 2)) / FULL_WELL
    return np.round(255.0 * np.clip(lin, 0, 1) ** (1 / 2.2)).astype(np.uint8)


def make(work, out, mode, threads=6):
    with open(os.path.join(work, "frames.json")) as f:
        meta = json.load(f)
    fr = meta["frames"]
    t0 = min(x["pts"] for x in fr)
    dur = max(x["pts"] for x in fr) - t0
    os.makedirs(os.path.join(out, "images"), exist_ok=True)

    def one(x):
        im = cv2.imread(os.path.join(work, "images", x["name"] + ".jpg"))
        if im is None:
            raise FileNotFoundError(x["name"])
        s, g = settings(mode, x["pts"] - t0, dur)
        rng = np.random.default_rng(zlib.crc32(x["name"].encode()))           # the same noise in every run
        if not cv2.imwrite(os.path.join(out, "images", x["name"] + ".jpg"), relight(im, s, g, rng), [cv2.IMWRITE_JPEG_QUALITY, 92]):
            raise OSError("cannot write to " + out)

    with ThreadPoolExecutor(threads) as ex:
        list(ex.map(one, fr))
    with open(os.path.join(out, "frames.json"), "w") as f:
        json.dump(dict(meta, relight=mode), f, indent=1)
    return len(fr)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("work")
    ap.add_argument("out")
    ap.add_argument("--mode", required=True, choices=MODES)
    a = ap.parse_args()
    print(f"{make(a.work, a.out, a.mode)} frames, {a.mode} -> {a.out}")
