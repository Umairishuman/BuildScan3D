"""How far the cameras of a candidate SfM model are from a reference model of the same keyframes, in metres and degrees.

For the SfM speed benchmark (R-235, 2026-12-03): a faster map step (fewer tracks, fewer features, the GPU build, ARCore poses
instead of global positioning) is only acceptable if it gives the same cameras as the full solution. sfm_compare.py reports
centre differences in model units; here the reference is first put in metres with ARCore (robust Sim3 of its camera centres
to the raw ARCore centres; only the scale is used), then the candidate is fitted to the reference with a robust Sim3 and
every common camera is compared: centre distance (m) and rotation angle (deg) after the fit. A disagreement, not an error
against ground truth.

  python src/arcore3dgs/sfm_bench_compare.py <frames.json> <reference model dir> <candidate model dir> [--out x.json]

Model dirs hold images.txt (COLMAP text) or images.bin.
"""
import argparse
import json
import os
import struct

import numpy as np


def quat_to_R(q):
    """COLMAP quaternion (w, x, y, z) -> rotation matrix (world-to-camera)."""
    w, x, y, z = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def read_poses(d):
    """{image name without .jpg: (R_cw, centre)} from images.txt or images.bin."""
    out = {}
    t = os.path.join(d, "images.txt")
    if os.path.exists(t):
        lines = [x for x in open(t) if not x.startswith("#")]
        for i in range(0, len(lines), 2):
            p = lines[i].split()
            if len(p) < 10:
                continue
            Rcw = quat_to_R(np.array(list(map(float, p[1:5])))); tv = np.array(list(map(float, p[5:8])))
            out[p[9][:-4] if p[9].endswith(".jpg") else p[9]] = (Rcw, -Rcw.T @ tv)
        return out
    with open(os.path.join(d, "images.bin"), "rb") as f:
        n = struct.unpack("<Q", f.read(8))[0]
        for _ in range(n):
            f.read(4); q = np.array(struct.unpack("<4d", f.read(32))); tv = np.array(struct.unpack("<3d", f.read(24)))
            f.read(4)
            name = b""
            while True:
                ch = f.read(1)
                if ch == b"\x00":
                    break
                name += ch
            n2d = struct.unpack("<Q", f.read(8))[0]; f.read(24 * n2d)
            nm = name.decode()
            Rcw = quat_to_R(q)
            out[nm[:-4] if nm.endswith(".jpg") else nm] = (Rcw, -Rcw.T @ tv)
    return out


def umeyama(X, Y):
    """s, R, t with Y ~ s R X + t (least squares)."""
    mx, my = X.mean(0), Y.mean(0); Xc, Yc = X - mx, Y - my
    U, S, Vt = np.linalg.svd(Yc.T @ Xc / len(X))
    D = np.eye(3); D[2, 2] = np.sign(np.linalg.det(U @ Vt))
    R = U @ D @ Vt; s = np.trace(np.diag(S) @ D) / ((Xc ** 2).sum() / len(X))
    return s, R, my - s * R @ mx


def robust_sim3(X, Y, thr_rel=0.02, iters=1000, seed=0):
    """Sim3 from RANSAC on 4 points, inlier threshold thr_rel x the extent of Y, refit on the inliers."""
    rng = np.random.default_rng(seed); ext = np.linalg.norm(Y.max(0) - Y.min(0)) or 1.0; best = None
    for _ in range(iters):
        k = rng.choice(len(X), 4, replace=False); s, R, t = umeyama(X[k], Y[k])
        inl = np.linalg.norm((s * (R @ X.T)).T + t - Y, axis=1) < thr_rel * ext
        if best is None or inl.sum() > best.sum():
            best = inl
    return umeyama(X[best], Y[best]), best


def metric_scale(ref, frames):
    """Metres per reference unit: robust Sim3 of the reference centres to the raw ARCore centres (frames.json c2w_arcore)."""
    arc = {}
    for x in frames:
        m = x.get("c2w_arcore", x.get("c2w"))
        if m is not None and np.isfinite(np.array(m, float)).all():
            arc[x["name"]] = np.array(m, float)[:3, 3]
    com = sorted(set(ref) & set(arc))
    if len(com) < 10:
        return None, 0
    (s, _, _), inl = robust_sim3(np.array([ref[k][1] for k in com]), np.array([arc[k] for k in com]), thr_rel=0.03)
    return float(s), int(inl.sum())


def compare(ref, cand, scale):
    """Candidate fitted to the reference (robust Sim3 on centres); centre distance in metres, rotation angle in degrees."""
    com = sorted(set(ref) & set(cand))
    res = dict(ref_placed=len(ref), cand_placed=len(cand), common=len(com))
    if len(com) < 10:
        return res
    X = np.array([cand[k][1] for k in com]); Y = np.array([ref[k][1] for k in com])
    (s, R, t), inl = robust_sim3(X, Y)
    dc = np.linalg.norm((s * (R @ X.T)).T + t - Y, axis=1) * scale
    # rotation: candidate camera-to-world mapped into the reference world vs the reference camera-to-world
    da = []
    for k in com:
        Rc = R @ cand[k][0].T; Rr = ref[k][0].T
        c = (np.trace(Rr.T @ Rc) - 1) / 2
        da.append(np.degrees(np.arccos(np.clip(c, -1, 1))))
    da = np.array(da)
    res.update(inliers=int(inl.sum()), scale_cand_to_ref=round(float(s), 5), metres_per_ref_unit=round(scale, 5),
               centre_m=dict(median=round(float(np.median(dc)), 4), p90=round(float(np.percentile(dc, 90)), 4), max=round(float(dc.max()), 4)),
               rot_deg=dict(median=round(float(np.median(da)), 3), p90=round(float(np.percentile(da, 90)), 3), max=round(float(da.max()), 3)))
    return res


# The rule written down before the benchmark ran (R-235): a candidate is "same quality" when it places at least 98 % of the
# frames the reference placed and its cameras agree to these limits.
LIMITS = dict(placed_share=0.98, centre_median_m=0.01, centre_p90_m=0.03, rot_median_deg=0.1, rot_p90_deg=0.3)


def passes(res, limits=LIMITS):
    if "centre_m" not in res:
        return False, "fewer than 10 common cameras"
    why = []
    if res["cand_placed"] < limits["placed_share"] * res["ref_placed"]:
        why.append(f"placed {res['cand_placed']} < {limits['placed_share']:.0%} of {res['ref_placed']}")
    if res["centre_m"]["median"] > limits["centre_median_m"]:
        why.append(f"centre median {res['centre_m']['median']} m")
    if res["centre_m"]["p90"] > limits["centre_p90_m"]:
        why.append(f"centre p90 {res['centre_m']['p90']} m")
    if res["rot_deg"]["median"] > limits["rot_median_deg"]:
        why.append(f"rotation median {res['rot_deg']['median']} deg")
    if res["rot_deg"]["p90"] > limits["rot_p90_deg"]:
        why.append(f"rotation p90 {res['rot_deg']['p90']} deg")
    return not why, "; ".join(why) or "ok"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("frames"); ap.add_argument("ref"); ap.add_argument("cand"); ap.add_argument("--out", default="")
    a = ap.parse_args()
    frames = json.load(open(a.frames))["frames"]
    ref, cand = read_poses(a.ref), read_poses(a.cand)
    scale, n_arc = metric_scale(ref, frames)
    res = compare(ref, cand, scale if scale else 1.0)
    res["metric_from_arcore_inliers"] = n_arc
    if not scale:
        res["note"] = "no metric scale (too few ARCore poses): distances in reference units"
    ok, why = passes(res)
    res.update(passes=ok, verdict=why, limits=LIMITS)
    print(json.dumps(res, indent=1))
    if a.out:
        json.dump(res, open(a.out, "w"), indent=1)
