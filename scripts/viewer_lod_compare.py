"""Image difference of viewer screenshots against a reference setting (R-166).

  python scripts/viewer_lod_compare.py <dir> <bundle> <reference-label> <label> [<label> ...]

Reads <dir>/<bundle>_<label>_<n>.png written by scripts/viewer_lod_quality.mjs (a label of the form other_bundle:label reads
<dir>/other_bundle_label_<n>.png, e.g. a pruned bundle shown with LoD off) and prints, for every label and pose, the PSNR
and SSIM of the scene area (rows 70:700, columns 0:1400 of the 1600 x 900 window: no top bar, bottom toolbar or readout)
against the reference, plus the mean over the poses. Needs numpy and Pillow only. SSIM: grey image, 7 x 7 box window, the
usual constants (not the Gaussian-window version of scikit-image, so the values are for comparing settings with each other).
"""
import sys

import numpy as np
from PIL import Image

ROWS, COLS = slice(70, 700), slice(0, 1400)


def load(path):
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.float64)[ROWS, COLS]


def psnr(a, b):
    mse = float(np.mean((a - b) ** 2))
    return float("inf") if mse == 0 else 10 * np.log10(255.0 ** 2 / mse)


def box(x, k=7):
    c = np.cumsum(np.cumsum(np.pad(x, ((1, 0), (1, 0))), axis=0), axis=1)
    s = c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]
    return s / (k * k)


def ssim(a, b):
    g = lambda x: 0.299 * x[..., 0] + 0.587 * x[..., 1] + 0.114 * x[..., 2]
    x, y = g(a), g(b)
    c1, c2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    mx, my = box(x), box(y)
    vx, vy, cxy = box(x * x) - mx * mx, box(y * y) - my * my, box(x * y) - mx * my
    return float(np.mean(((2 * mx * my + c1) * (2 * cxy + c2)) / ((mx * mx + my * my + c1) * (vx + vy + c2))))


def main():
    d, bundle, ref, *labels = sys.argv[1:]
    print(f"{'setting':10s} " + " ".join(f"pose{n:<8d}" for n in range(6)) + "   mean PSNR  mean SSIM  min PSNR")
    for lab in labels:
        ps, ss = [], []
        row = []
        for n in range(6):
            other, _, short = lab.rpartition(":")
            a, b = load(f"{d}/{bundle}_{ref}_{n}.png"), load(f"{d}/{other or bundle}_{short}_{n}.png")
            p, s = psnr(a, b), ssim(a, b)
            ps.append(p)
            ss.append(s)
            row.append(f"{p:5.1f}/{s:.3f}")
        print(f"{lab:10s} " + " ".join(f"{r:12s}" for r in row) + f"   {np.mean(ps):9.2f}  {np.mean(ss):9.4f}  {min(ps):8.2f}")


main()
