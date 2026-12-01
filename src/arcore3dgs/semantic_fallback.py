"""Stand-in for semantic3d.py when the layout or the labelling failed: every Gaussian is "other", no walls, no fixtures.

The trained model is fine in that case (layout / labels run after it), so the web bundle is still made: the scan can be
looked at and measured, it only has no labels. Writes semantic.json and labels.npy with the keys export_web.py reads.

  python src/arcore3dgs/semantic_fallback.py --ply <splat.ply> --out <dir> [--reason "..."]
"""
import argparse
import json
import os

import numpy as np


def ply_vertex_count(path):
    """Number of vertices from the PLY header (no plyfile needed)."""
    with open(path, "rb") as f:
        for _ in range(500):
            ln = f.readline()
            if ln.startswith(b"element vertex"):
                return int(ln.split()[2])
            if not ln or ln.strip() == b"end_header":
                break
    raise ValueError(f"{path}: no 'element vertex' line in the PLY header")


def write(ply, out, reason=""):
    n = ply_vertex_count(ply)
    os.makedirs(out, exist_ok=True)
    np.save(os.path.join(out, "labels.npy"), np.zeros(n, np.int32))
    sem = dict(classes=["other"], floor_area=None, ceiling_height=None, walls=[], fixtures=[], open_top=False,
               room_closed=None, layout_warnings=[reason] if reason else [])
    with open(os.path.join(out, "semantic.json"), "w") as f:
        json.dump(sem, f, indent=1)
    return n


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ply", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--reason", default="room layout and labels are not available for this scan")
    a = ap.parse_args()
    print(f"{write(a.ply, a.out, a.reason)} Gaussians, no labels -> {a.out}")
