"""Are a model's camera rotations right over the whole walk? Gravity and the gyroscope say so without any image.

gyro_check.py compares rotations over 1 s: a model can pass that with whole parts upside down (R-186 / R-191: 72.7 % of the
frames "confirmed", gravity tilt up to 164 deg). Here, per frame:
  gravity   the accelerometer's 'down' in that frame, turned into the world, against the walk's common 'down' (no drift)
  gyro      the rotation to the frames 5 s and 15 s before and after, against the integrated gyroscope
A frame is confirmed when its tilt is <= --tilt deg and the median of its 5 s and 15 s errors is <= --long deg. Positions and
scale are not checked. The camera-IMU calibration is taken from the model itself (gyro_check.check, trimmed).

  python src/arcore3dgs/camera_check.py <dataset> <dir with frames.json> <COLMAP text model dir> [--out camera_check.json]
"""
import argparse
import json
import os
import sys

import numpy as np
from scipy.spatial.transform import Rotation as R

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gyro_check import F, check, read_images_txt  # noqa: E402

G0 = 9.81


def gravity_down(at, acc, t, Rci, width=0.4, max_dev=0.35):
    """'Down' (unit, OpenCV camera) at the times t, NaN where the phone accelerates too much for gravity to be read."""
    k = max(1, int(round(width / max(np.median(np.diff(at)), 1e-4))) | 1)
    low = np.stack([np.convolve(acc[:, c], np.ones(k) / k, mode="same") for c in range(3)], 1)
    a = np.stack([np.interp(t, at, low[:, c]) for c in range(3)], 1)
    n = np.linalg.norm(a, axis=1)
    d = -(a @ Rci.T @ F) / np.maximum(n, 1e-9)[:, None]
    d[np.abs(n - G0) > max_dev] = np.nan
    return d


def common_down(v):
    """The direction most frames agree on. Not a mean: a model with a part upside down has no sensible mean. The candidate
    (one of the frames) with the most others within 10 deg, refined on them."""
    v = v[np.isfinite(v).all(1)]
    if len(v) == 0:
        return np.full(3, np.nan)
    cand = v[np.linspace(0, len(v) - 1, min(len(v), 400)).astype(int)]
    best = cand[np.argmax((cand @ v.T > np.cos(np.deg2rad(10))).sum(1))]
    for _ in range(5):
        m = v[v @ best > np.cos(np.deg2rad(10))].mean(0)
        best = m / np.linalg.norm(m)
    return best


def orientation(imu, t0, t1, off, bg, rate=200.0):
    """IMU orientation integrated once from t0 to t1: (times, Rotation array)."""
    tt = np.arange(t0, t1 + 1.5 / rate, 1 / rate)
    w = imu.gyro(tt[:-1] + 0.5 / rate + off) - bg
    q = [R.identity()]
    for s in R.from_rotvec(w / rate):
        q.append(q[-1] * s)
    return tt, R.from_quat(np.array([x.as_quat() for x in q]))


def long_errors(t, Rw, tt, Q, Rci, spans=(5.0, 15.0), tol=0.5):
    """[N] median rotation error (deg) of each frame against the gyro over the spans, NaN without a partner."""
    idx = np.clip(np.round((t - tt[0]) / (tt[1] - tt[0])).astype(int), 0, len(tt) - 1)
    out = [[] for _ in t]
    per_span = {s: [] for s in spans}
    for i in range(len(t)):
        for s in spans:
            j = int(np.argmin(np.abs(t - t[i] - s)))
            if abs(t[j] - t[i] - s) > tol:
                continue
            g = R.from_matrix(F @ Rci @ (Q[idx[i]].inv() * Q[idx[j]]).as_matrix() @ Rci.T @ F)
            e = float(np.degrees((R.from_matrix(Rw[i].T @ Rw[j]).inv() * g).magnitude()))
            out[i].append(e)
            out[j].append(e)
            per_span[s].append(e)
    return np.array([np.median(x) if x else np.nan for x in out]), per_span


def camera_check(dataset, frames, rot, t0_ns, pose_offset=0.0, tilt_max=5.0, long_max=5.0):
    """frames: [{name, pts}]; rot: name -> camera-to-world rotation (OpenCV camera)."""
    rep = check(dataset, frames, rot, t0_ns, pose_offset, verbose=False)
    z = np.load(os.path.join(dataset, "imu.npz"))
    reg = sorted([f for f in frames if f["name"] in rot], key=lambda f: f["pts"])
    names = [f["name"] for f in reg]
    t = np.array([f["pts"] + pose_offset for f in reg])
    Rw = np.array([rot[n] for n in names])
    d = gravity_down((z["at"] - t0_ns) / 1e9, z["a"], t + rep["off"], rep["Rci"])
    v = np.einsum("nij,nj->ni", Rw, d)
    u = common_down(v)
    tilt = np.degrees(np.arccos(np.clip(v @ u, -1, 1)))
    tt, Q = orientation(rep["imu"], t[0] - 0.5, t[-1] + 0.5, rep["off"], rep["bg"])
    lng, per = long_errors(t, Rw, tt, Q, rep["Rci"])
    # unknown (phone shaken, no partner) is not held against a frame, but at least one of the two must have been measured
    ok = ~(tilt > tilt_max) & ~(lng > long_max) & (np.isfinite(tilt) | np.isfinite(lng))
    med = lambda x: float(np.nanmedian(x)) if np.isfinite(x).any() else None
    p90 = lambda x: float(np.nanpercentile(x, 90)) if np.isfinite(x).any() else None
    return dict(frames=len(names), keyframes=len(frames), confirmed=int(ok.sum()), tilt_median=med(tilt), tilt_p90=p90(tilt),
                long_median=med(lng), long_p90=p90(lng),
                gyro_median={f"{s:g}s": med(np.array(e)) for s, e in per.items()},
                unconfirmed=[n for n, o in zip(names, ok) if not o], tilt_max=tilt_max, long_max=long_max)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("dataset")
    ap.add_argument("work", help="folder with frames.json")
    ap.add_argument("model", help="COLMAP text model (images.txt)")
    ap.add_argument("--tilt", type=float, default=5.0)
    ap.add_argument("--long", type=float, default=5.0)
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    from common import Capture
    with open(os.path.join(a.work, "frames.json")) as fh:
        meta = json.load(fh)
    r_ = camera_check(a.dataset, meta["frames"], read_images_txt(a.model), Capture(a.dataset).t0_ns, meta.get("pose_offset", 0.0),
                      a.tilt, a.long)
    if a.out:
        with open(a.out, "w") as fh:
            json.dump(r_, fh, indent=1)
    print(json.dumps({k: v for k, v in r_.items() if k != "unconfirmed"}))
