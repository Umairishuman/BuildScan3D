"""Contrast-enhanced copies of the keyframes, for feature extraction only.

Plain walls and dim frames have little local contrast, so SIFT finds few keypoints (FEATURELESS_TRACKING_PLAN 1.1). The
copies have the same names, size and geometry as the originals: keypoints found in them are valid in the originals.
Matching, mapping colours, undistortion, depth priors and training keep using the original images.

  python src/arcore3dgs/enhance.py <images dir> <out dir> --mode clahe [--clip 3 --grid 8]
modes: clahe       local histogram equalisation of the L channel (Lab)
       level_clahe brightness first levelled to mean L 128 by a gamma (0.4 - 2.5), then clahe: for dark / bright frames
"""
import argparse
import os
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np

MODES = ("clahe", "level_clahe")


def enhance(bgr, mode="clahe", clip=3.0, grid=8):
    """Enhanced copy of one image (uint8 BGR, same size)."""
    if mode not in MODES:
        raise ValueError(f"unknown mode {mode!r}: use one of {', '.join(MODES)}")
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    L = lab[:, :, 0]
    if mode == "level_clahe":
        m = np.clip(float(L.mean()) / 255.0, 1e-3, 0.999)
        g = np.clip(np.log(128 / 255.0) / np.log(m), 0.4, 2.5)
        L = np.round(255.0 * (np.arange(256) / 255.0) ** g).astype(np.uint8)[L]
    lab[:, :, 0] = cv2.createCLAHE(clipLimit=clip, tileGridSize=(grid, grid)).apply(L)
    return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)


def enhance_folder(src, dst, names, mode="clahe", clip=3.0, grid=8, threads=6):
    os.makedirs(dst, exist_ok=True)

    def one(n):
        im = cv2.imread(os.path.join(src, n))
        if im is None:
            raise FileNotFoundError(os.path.join(src, n))
        if not cv2.imwrite(os.path.join(dst, n), enhance(im, mode, clip, grid), [cv2.IMWRITE_JPEG_QUALITY, 97]):
            raise OSError("cannot write " + os.path.join(dst, n))

    with ThreadPoolExecutor(threads) as ex:
        list(ex.map(one, names))
    return len(names)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--mode", default="clahe", choices=MODES)
    ap.add_argument("--clip", type=float, default=3.0); ap.add_argument("--grid", type=int, default=8)
    a = ap.parse_args()
    n_ = enhance_folder(a.src, a.dst, sorted(f for f in os.listdir(a.src) if f.endswith(".jpg")), a.mode, a.clip, a.grid)
    print(f"{n_} images -> {a.dst}")
