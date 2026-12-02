"""How good is the metric scale of an SfM model? Independent estimates from one recording, with an uncertainty.

sfm_colmap.py takes the metric scale from ONE Sim3 RANSAC of camera centres to ARCore's. This script measures, on the
exported model (frames.json, sparse.npz), by which factor the model would have to be multiplied according to

  sim3      the export's own fit again (yaw Sim3, RANSAC 10 cm), with ARCore's poses read at the moment of the image
  segments  one Sim3 per consistent ARCore stretch (cut at re-anchors, tracking losses and breaks of the SfM path)
  windows   a Sim3 with its own scale per --window seconds inside a stretch, weighted median
  points    ARCore's own feature points (points.csv) against the SfM points next to them in the same view
  depth     ARCore's raw depth maps against the SfM points of the same view (where the maps have confidence)
  imu       accelerometer, gyroscope and the SfM path (ARCore only as an instrument: no ARCore scale in it)

A factor of 1.01 means "the model is 1 % too small". Every factor comes with a block-bootstrap sigma (blocks of
--block seconds: errors of neighbouring frames are not independent). All but imu are ARCore's scale seen in different
ways, so their common error (SYS_ARCORE) does not average out; imu is the only outside check, and a weak one: between
the two halves of newRoom it differs by 3 %.

Measured in R-194 (12 SfM runs of newRoom, 3 of roomAttemptSadness2): on sound models the export's scale repeats to 0.1 -
0.3 % (std, depending on how two models are compared) and the combined factor to 0.2 %, so this is a CHECK, not a better
ruler: it finds a wrong scale and says how well the scale is known. Nothing is changed in the model.

  python src/arcore3dgs/scale_check_metric.py --dataset <ds> --work <work_sfm> [--json out.json]
numpy / scipy only, CPU.
"""
import argparse
import json
import os
import sys

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R, Slerp

GL = np.diag([1.0, -1.0, -1.0])          # OpenGL camera axes <-> OpenCV camera axes

# 1 sigma of what a bootstrap over one recording cannot see. Own floor per source: half of its difference between the two
# halves of a recording and its spread over SfM runs of one room (R-194, no tape used). SYS_ARCORE: common to all
# ARCore sources; they disagree among each other by 0.5 - 1 %, the RANSAC threshold alone (5 or 10 cm) moves 0.5 %.
FLOOR = dict(sim3=0.003, segments=0.004, windows=0.005, points=0.005, depth=0.006, imu=0.02)
SYS_ARCORE = 0.005
NO_SIGMA = 0.05                          # a source seen in fewer than three blocks has no bootstrap: a cautious 5 %


# ---------------------------------------------------------------- reading
def read_rows(path, ncol):
    """Numeric rows of a CSV; cut-off, non-numeric and NaN lines are left out (older app builds wrote NaN points)."""
    out = []
    if not os.path.exists(path):
        return np.zeros((0, ncol))
    with open(path, errors="replace") as f:
        for ln in f:
            p = ln.split(",")
            if len(p) < ncol:
                continue
            try:
                v = [float(x) for x in p[:ncol]]
            except ValueError:
                continue
            if np.isfinite(v).all():
                out.append(v)
    return np.array(out, dtype=np.float64).reshape(-1, ncol)


def finite_pose(m):
    """4x4 pose as an array, NaN where it is missing or holds nulls"""
    try:
        a = np.array(m, dtype=np.float64)
    except (TypeError, ValueError):
        return np.full((4, 4), np.nan)
    return a if a.shape == (4, 4) else np.full((4, 4), np.nan)


def load_model(work):
    """Frames of an exported model in time order: t (s), M (c2w model, OpenGL), A (c2w ARCore, NaN when it did not
    track or the pose is an IMU bridge), row (index in frames.json = `cam` of sparse.npz), K, distortion."""
    meta = json.load(open(os.path.join(work, "frames.json")))
    fr = meta["frames"]
    order = sorted(range(len(fr)), key=lambda i: fr[i].get("pts", 0.0))
    M = np.array([finite_pose(fr[i].get("c2w")) for i in order]).reshape(-1, 4, 4)
    A = np.array([np.full((4, 4), np.nan) if fr[i].get("fallback") else finite_pose(fr[i].get("c2w_arcore"))
                  for i in order]).reshape(-1, 4, 4)
    t = np.array([float(fr[i].get("pts", np.nan)) for i in order]) + float(meta.get("pose_offset") or 0.0)
    ok = np.isfinite(M).all((1, 2)) & np.isfinite(t)
    sfm = meta.get("sfm") or {}
    return dict(meta=meta, t=t[ok], M=M[ok], A=A[ok], row=np.array(order, int)[ok],
                K=np.array([meta[k] for k in ("fx", "fy", "cx", "cy")], float) if "fx" in meta else None,
                size=(meta.get("W"), meta.get("H")), dist=(sfm.get("distorted_camera") or {}).get("params"),
                sim3_scale=sfm.get("sim3_scale"))


# ---------------------------------------------------------------- small maths
def fit_yaw(S, D):
    """Sim3 S -> D with rotation about +Y only (both worlds have +Y up). The scale is the ratio of the spreads
    (reduced major axis): unlike least squares it is not pulled down by noise in S, and swapping S and D inverts it."""
    ms, md = S.mean(0), D.mean(0); a, b = S - ms, D - md
    th = np.arctan2((b[:, 0] * a[:, 2] - b[:, 2] * a[:, 0]).sum(), (b[:, 0] * a[:, 0] + b[:, 2] * a[:, 2]).sum())
    c, s = np.cos(th), np.sin(th); Ry = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    k = np.sqrt((b ** 2).sum() / max((a ** 2).sum(), 1e-18))
    return k, Ry, md - k * Ry @ ms


def fit_yaw_robust(S, D, thr, iters=8):
    """fit_yaw with the frames further than max(thr, 2.5 medians) left out; (k, R, t, inliers, residuals)"""
    keep = np.ones(len(S), bool)
    for _ in range(iters):
        k, Ry, t = fit_yaw(S[keep], D[keep])
        e = np.linalg.norm(k * S @ Ry.T + t - D, axis=1)
        new = e <= max(thr, 2.5 * np.median(e))
        if new.sum() < 4 or (new == keep).all():
            break
        keep = new
    return k, Ry, t, keep, e


def weighted_median(x, w):
    o = np.argsort(x); x, w = np.asarray(x)[o], np.asarray(w)[o]; c = np.cumsum(w) - 0.5 * w
    return float(np.interp(0.5 * w.sum(), c, x))


def block_bootstrap(t, block, stat, n=300, seed=0):
    """Standard deviation of stat(rows) when whole blocks of `block` seconds are drawn again. NaN below 3 blocks."""
    b = np.floor((t - t.min()) / block).astype(int); ids = np.unique(b)
    if len(ids) < 3:
        return float("nan")
    rows = [np.where(b == i)[0] for i in ids]; rng = np.random.default_rng(seed); out = []
    for _ in range(n):
        v = stat(np.concatenate([rows[k] for k in rng.integers(0, len(rows), len(rows))]))
        if np.isfinite(v):
            out.append(v)
    return float(np.std(out)) if len(out) > n // 2 else float("nan")


def result(factor, sigma, **kw):
    return dict(factor=float(factor), sigma=float(sigma), **kw)


# ---------------------------------------------------------------- ARCore segments
def raw_poses(dataset):
    """ARCore's own poses (poses.csv, not the bridged poses_fused.csv): (t s since the first one, 4x4 c2w, t0 ns)"""
    P = read_rows(os.path.join(dataset, "poses.csv"), 8)
    P = P[np.linalg.norm(P[:, 4:8], axis=1) > 0.5] if len(P) else P
    if len(P) < 2:
        return np.zeros(0), np.zeros((0, 4, 4)), None
    P = P[np.argsort(P[:, 0], kind="stable")]; P = P[np.unique(P[:, 0], return_index=True)[1]]
    T = np.tile(np.eye(4), (len(P), 1, 1)); T[:, :3, :3] = R.from_quat(P[:, 4:8]).as_matrix(); T[:, :3, 3] = P[:, 1:4]
    return (P[:, 0] - P[0, 0]) / 1e9, T, float(P[0, 0])


def clock_offset(t, M, tp, Tp, span=0.12, max_dt=0.5):
    """Seconds to add to a frame's time (video PTS) to get its time on ARCore's clock: the shift at which the model's
    and ARCore's rotations between neighbouring frames agree best. The PTS of these recordings are not the pose
    timestamps (newRoom: the image of PTS t shows the pose of t + ~60 ms), which costs up to 2 cm per frame."""
    k = np.where((np.diff(t) <= max_dt) & (np.diff(t) > 0.02))[0]
    rel = (R.from_matrix(M[k, :3, :3]).inv() * R.from_matrix(M[k + 1, :3, :3])) if len(k) else None
    turn = rel.magnitude() if len(k) else np.zeros(0)
    if len(k) < 30 or (turn > np.radians(1.0)).sum() < 20 or len(tp) < 2:
        return 0.0, float("nan")

    def cost(o):
        a, b = pose_at(tp, Tp, t[k] + o, 0.12), pose_at(tp, Tp, t[k + 1] + o, 0.12)
        ok = np.isfinite(a).all((1, 2)) & np.isfinite(b).all((1, 2)) & (turn > np.radians(1.0))
        if ok.sum() < 20:
            return np.inf
        ra = R.from_matrix(a[ok, :3, :3]).inv() * R.from_matrix(b[ok, :3, :3])
        return float(np.median((rel[np.where(ok)[0]].inv() * ra).magnitude()))
    g = np.arange(-span, span + 1e-9, 0.010); o = min(g, key=cost)
    g = np.arange(o - 0.010, o + 0.0101, 0.002); o = float(min(g, key=cost)); c = cost(o)
    return (o, float(np.degrees(c))) if np.isfinite(c) else (0.0, float("nan"))


def arcore_cuts(dataset, jump_m=0.05, jump_v=1.5, max_gap=0.5):
    """Times (s, same clock as frames.json pts) where ARCore's world may have moved: single-frame steps no walking
    phone can make (re-anchor), gaps in poses.csv, tracking losses in tracking.csv. ([times], t0_ns)."""
    P = read_rows(os.path.join(dataset, "poses.csv"), 4)
    if len(P) < 2:
        return np.zeros(0), None
    P = P[np.argsort(P[:, 0], kind="stable")]; P = P[np.unique(P[:, 0], return_index=True)[1]]
    t = (P[:, 0] - P[0, 0]) / 1e9; dt = np.diff(t); d = np.linalg.norm(np.diff(P[:, 1:4], axis=0), axis=1)
    cut = (dt > max_gap) | ((d > jump_m) & (d / np.maximum(dt, 1e-6) > jump_v))
    cuts = list(0.5 * (t[:-1] + t[1:])[cut])
    path = os.path.join(dataset, "tracking.csv")
    if os.path.exists(path):
        for ln in open(path, errors="replace"):
            p = ln.strip().split(",")
            if len(p) >= 2 and p[0].isdigit() and p[1] != "TRACKING":
                cuts.append((int(p[0]) - P[0, 0]) / 1e9)
    return np.array(sorted(cuts)), float(P[0, 0])


def segment_ids(t, M, A, cuts, max_gap=1.5, tol=0.08):
    """Segment number per frame, -1 without an ARCore pose. A new segment starts at a cut, after a gap, and where the
    step between two frames differs between ARCore and the model by more than tol + 25 % of its length (an ARCore
    re-anchor the poses hide, or an SfM frame in the wrong place)."""
    seg = np.full(len(t), -1); cur, last = 0, None
    for i in range(len(t)):
        if not (np.isfinite(A[i]).all() and np.isfinite(M[i]).all()):
            continue
        if last is not None:
            brk = t[i] - t[last] > max_gap or (len(cuts) and ((cuts > t[last] - 1e-6) & (cuts <= t[i] + 1e-6)).any())
            dm = M[last, :3, :3].T @ (M[i, :3, 3] - M[last, :3, 3])          # the step in the camera's own axes: the
            da = A[last, :3, :3].T @ (A[i, :3, 3] - A[last, :3, 3])          # two worlds need not be aligned for it
            brk = brk or np.linalg.norm(dm - da) > tol + 0.25 * max(np.linalg.norm(da), np.linalg.norm(dm))
            cur += bool(brk)
        seg[i] = cur; last = i
    return seg


def source_sim3(t, M, A, thr=0.10, n=1000, block=20.0, min_frames=20):
    """The export's fit (sfm_colmap.py): yaw Sim3 of all centres to ARCore's, RANSAC, least squares on the inliers"""
    ok = np.isfinite(A).all((1, 2)) & np.isfinite(M).all((1, 2))
    if ok.sum() < min_frames:
        return None
    C, B, tt = M[ok][:, :3, 3], A[ok][:, :3, 3], t[ok]; rng = np.random.default_rng(0); best = None
    for _ in range(n):
        i = rng.choice(len(C), 4, replace=False); k, Ry, tr = fit_yaw(C[i], B[i])
        m = np.linalg.norm(k * C @ Ry.T + tr - B, axis=1) < thr
        if best is None or m.sum() > best.sum():
            best = m

    def scale(r):
        a, b = C[best][r], B[best][r]; a, b = a - a.mean(0), b - b.mean(0)
        re, im = a[:, 0] + 1j * a[:, 2], b[:, 0] + 1j * b[:, 2]
        return (abs(np.vdot(re, im)) + (a[:, 1] * b[:, 1]).sum()) / (a ** 2).sum()
    # a scale near 0 puts every camera on one spot and "fits" a place where the phone stood still: not a measurement
    if best.sum() < min_frames or best.mean() < 0.3 or np.sqrt(((B[best] - B[best].mean(0)) ** 2).sum(1).mean()) < 0.3:
        return None
    x = scale(np.arange(best.sum()))
    return result(x, block_bootstrap(tt[best], block, scale), n=int(best.sum()), n_frames=int(ok.sum()),
                  inliers=float(best.mean()))


def source_windows(t, M, A, seg, window=10.0, step=2.0, min_frames=10, min_spread=0.15, max_res=0.10, block=20.0):
    """Scale per short window (yaw Sim3 of the centres inside one segment), combined by a weighted median of the logs;
    weight = the window's spread (a window in which nobody walked says nothing). Windows whose residual is above
    max_res of their spread are left out: there either ARCore or the SfM path is bent."""
    rows, n_all = [], 0
    C, B = M[:, :3, 3], A[:, :3, 3]
    if not (seg >= 0).any():
        return None
    for s in np.unique(seg[seg >= 0]):
        idx = np.where(seg == s)[0]
        a = t[idx[0]]
        while True:
            k = idx[(t[idx] >= a) & (t[idx] < a + window)]
            if len(k) >= min_frames:
                n_all += 1
                f, _, _, keep, e = fit_yaw_robust(C[k], B[k], 0.02)
                spread = np.sqrt(((B[k][keep] - B[k][keep].mean(0)) ** 2).sum(1).mean())
                if spread >= min_spread and keep.mean() >= 0.7 and np.sqrt((e[keep] ** 2).mean()) <= max_res * spread:
                    rows.append((t[k].mean(), np.log(f), spread))
            if a + window >= t[idx[-1]]:
                break
            a += step
    if len(rows) < 3:
        return None
    w = np.array(rows); st = lambda r: weighted_median(w[r, 1], w[r, 2])      # noqa: E731
    x = st(np.arange(len(w)))
    return result(np.exp(x), block_bootstrap(w[:, 0], block, st), n=len(w), n_rejected=n_all - len(w),
                  spread_pct=float(100 * 1.4826 * np.median(np.abs(w[:, 1] - x))),
                  per_window=[[round(float(a), 1), round(float(np.exp(b)), 4)] for a, b, _ in w])


def source_segments(t, M, A, seg, min_frames=20, min_spread=0.3, max_res=0.15, block=20.0):
    """One robust Sim3 per ARCore segment; weight = sum of squared deviations of its inlier cameras."""
    rows = []
    C, B = M[:, :3, 3], A[:, :3, 3]
    for s in np.unique(seg[seg >= 0]):
        k = np.where(seg == s)[0]
        if len(k) < min_frames:
            continue
        f, _, _, keep, e = fit_yaw_robust(C[k], B[k], 0.10)
        sp = B[k][keep] - B[k][keep].mean(0); spread = np.sqrt((sp ** 2).sum(1).mean())
        if spread < min_spread or np.sqrt((e[keep] ** 2).mean()) > max_res * spread:
            continue
        rows.append((t[k[0]], t[k[-1]], np.log(f), (sp ** 2).sum(), k[keep]))
    if not rows:
        return None
    lw = np.array([r[3] for r in rows]); lf = np.array([r[2] for r in rows]); x = (lw * lf).sum() / lw.sum()
    tk = np.concatenate([t[r[4]] for r in rows]); ik = np.concatenate([r[4] for r in rows])
    sk = np.concatenate([np.full(len(r[4]), q) for q, r in enumerate(rows)])

    def st(sel):
        num = den = 0.0
        for q in np.unique(sk[sel]):
            k = ik[sel[sk[sel] == q]]
            if len(k) < 10:
                continue
            f = fit_yaw(C[k], B[k])[0]; w = ((B[k] - B[k].mean(0)) ** 2).sum()
            num += w * np.log(f); den += w
        return num / den if den > 0 else float("nan")
    return result(np.exp(x), block_bootstrap(tk, block, st, n=200), n=len(rows),
                  per_segment=[[round(float(r[0]), 1), round(float(r[1]), 1), round(float(np.exp(r[2])), 4), len(r[4])]
                               for r in rows])


# ---------------------------------------------------------------- ARCore depth and points against the SfM points
def pose_at(t, P, tq, max_gap=0.5):
    """Interpolated poses at tq; NaN outside or where the neighbouring frames are further apart than max_gap"""
    out = np.full((len(tq), 4, 4), np.nan)
    u = np.unique(t, return_index=True)[1]; t, P = t[u], P[u]
    good = np.isfinite(P).all((1, 2)); t, P = t[good], P[good]; tq = np.asarray(tq, float)
    if len(t) < 2:
        return out
    j = np.clip(np.searchsorted(t, tq), 1, len(t) - 1)
    ok = (tq >= t[0]) & (tq <= t[-1]) & (t[j] - t[j - 1] <= max_gap)
    if not ok.any():
        return out
    a = ((tq - t[j - 1]) / (t[j] - t[j - 1]))[ok, None]
    out[ok] = np.eye(4)
    out[ok, :3, :3] = Slerp(t, R.from_matrix(P[:, :3, :3]))(tq[ok]).as_matrix()
    out[ok, :3, 3] = (1 - a) * P[j[ok] - 1, :3, 3] + a * P[j[ok], :3, 3]
    return out


def project(X, c2w_gl, K):
    """Pinhole pixels (undistorted image) and depth of world points in an OpenGL camera"""
    q = (X - c2w_gl[:3, 3]) @ c2w_gl[:3, :3] @ GL
    z = np.where(q[:, 2] > 1e-6, q[:, 2], np.nan)
    return np.c_[K[0] * q[:, 0] / z + K[2], K[1] * q[:, 1] / z + K[3]], z


def distort(uv, K, params):
    """Undistorted pixels -> pixels of the raw 1920x1080 image (COLMAP OPENCV camera), or unchanged without one"""
    if not params or len(params) < 8:
        return uv
    fx, fy, cx, cy, k1, k2, p1, p2 = params[:8]
    x, y = (uv[:, 0] - K[2]) / K[0], (uv[:, 1] - K[3]) / K[1]; r2 = x * x + y * y; d = 1 + k1 * r2 + k2 * r2 * r2
    return np.c_[fx * (x * d + 2 * p1 * x * y + p2 * (r2 + 2 * x * x)) + cx,
                 fy * (y * d + p1 * (r2 + 2 * y * y) + 2 * p2 * x * y) + cy]


def load_sparse(work):
    p = os.path.join(work, "sparse.npz")
    if not os.path.exists(p):
        return None
    z = np.load(p)
    X, cam, pt = z["X"], z["cam"], z["pt"]
    n = np.bincount(pt, minlength=len(X)); ok = n[pt] >= 3                # points seen by two cameras are too uncertain
    o = np.argsort(cam[ok], kind="stable"); cam, pt = cam[ok][o], pt[ok][o]
    return dict(X=X, cam=cam, pt=pt)


def points_of(sp, row):
    a, b = np.searchsorted(sp["cam"], [row, row + 1])
    return sp["X"][sp["pt"][a:b]]


def combine_frames(rows, block):
    w = np.array(rows); wt = np.sqrt(w[:, 2]); st = lambda r: weighted_median(w[r, 1], wt[r])      # noqa: E731
    x = st(np.arange(len(w)))
    return result(np.exp(x), block_bootstrap(w[:, 0], block, st), n=len(w), n_matches=int(w[:, 2].sum()),
                  spread_pct=float(100 * 1.4826 * np.median(np.abs(w[:, 1] - x))))


def source_depth(dataset, mod, sp, t0_ns, min_conf=200, zr=(0.5, 4.0), min_pts=15, block=20.0, max_gap=0.5):
    """Per raw depth map: median log(ARCore depth / model depth) over the SfM points of the nearest keyframe, at the
    depth map's own time. Cells on a depth edge (3x3 range > 10 %) and below min_conf are left out."""
    d = os.path.join(dataset, "depth")
    if sp is None or t0_ns is None or mod["K"] is None or not os.path.isdir(d):
        return None
    size = (160, 90)
    p = os.path.join(d, "size.txt")
    if os.path.exists(p):
        size = tuple(int(v) for v in open(p).read().split()[:2])
    W, H = size
    names = sorted(f[:-6] for f in os.listdir(d) if f.endswith(".depth") and f[:-6].isdigit())
    if not names:
        return None
    tq = (np.array([int(n) for n in names]) - t0_ns) / 1e9 - mod["off"]
    Mq = pose_at(mod["t"], mod["M"], tq, max_gap); rows = []
    raw = (1920.0, 1080.0)
    for n, tt, M in zip(names, tq, Mq):
        if not np.isfinite(M).all():
            continue
        i = int(np.argmin(np.abs(mod["t"] - tt))); X = points_of(sp, mod["row"][i])
        if len(X) < min_pts:
            continue
        D = np.fromfile(os.path.join(d, n + ".depth"), "<u2")
        if D.size != W * H:
            continue
        D = D.reshape(H, W) / 1000.0
        cp = os.path.join(d, n + ".conf")
        Cf = np.fromfile(cp, "u1") if os.path.exists(cp) else np.full(W * H, 255, "u1")
        Cf = Cf.reshape(H, W) if Cf.size == W * H else np.zeros((H, W), "u1")
        uv, z = project(X, M, mod["K"]); uv = distort(uv, mod["K"], mod["dist"])
        u, v = uv[:, 0] * W / raw[0], uv[:, 1] * H / raw[1]
        ok = np.isfinite(z) & (z > 0) & (u >= 1) & (u < W - 1) & (v >= 1) & (v < H - 1)
        u, v, z = u[ok].astype(int), v[ok].astype(int), z[ok]
        if len(z) < min_pts:
            continue
        nb = np.stack([D[v + a, u + b] for a in (-1, 0, 1) for b in (-1, 0, 1)])
        c = D[v, u]; ok = (Cf[v, u] >= min_conf) & (c > zr[0]) & (c < zr[1]) & (np.ptp(nb, axis=0) < 0.1 * c)
        if ok.sum() >= min_pts:
            rows.append((tt, np.median(np.log(c[ok] / z[ok])), ok.sum()))
    return combine_frames(rows, block) if len(rows) >= 10 else None


def source_points(dataset, mod, sp, t0_ns, radius=6.0, zr=(0.4, 5.0), min_conf=0.2, min_pts=5, block=20.0, max_dt=0.06):
    """Per keyframe: ARCore's feature points (world) put into ARCore's camera of that moment -> pixel and metric depth;
    compared with the median model depth of the SfM points within `radius` px."""
    if sp is None or t0_ns is None or mod["K"] is None:
        return None
    Q = read_rows(os.path.join(dataset, "points.csv"), 6)
    tr, Tr, _ = raw_poses(dataset)
    if len(Q) < 50 or len(tr) < 2:
        return None
    Q = Q[Q[:, 5] >= min_conf]; Q = Q[np.argsort(Q[:, 0], kind="stable")]
    ut, st_ = np.unique(Q[:, 0], return_index=True); en = np.append(st_[1:], len(Q))
    rows = []
    tp = (ut - t0_ns) / 1e9; Pq = pose_at(tr, Tr, tp, 0.12); tp = tp - mod["off"]     # point time on the PTS clock
    Mq = pose_at(mod["t"], mod["M"], tp, 0.5)
    for k, (a, b) in enumerate(zip(st_, en)):
        if b - a < min_pts or not (np.isfinite(Mq[k]).all() and np.isfinite(Pq[k]).all()):
            continue
        i = int(np.argmin(np.abs(mod["t"] - tp[k])))
        if abs(mod["t"][i] - tp[k]) > max_dt:
            continue
        X = points_of(sp, mod["row"][i])
        if len(X) < 20:
            continue
        uva, za = project(Q[a:b, 1:4], Pq[k], mod["K"]); uvm, zm = project(X, Mq[k], mod["K"])
        g = np.isfinite(zm); ga = np.isfinite(za) & (za > zr[0]) & (za < zr[1])
        if g.sum() < 20 or ga.sum() < min_pts:
            continue
        tree = cKDTree(uvm[g]); lz = np.log(zm[g]); r = []
        for q, z in zip(uva[ga], za[ga]):
            nb = tree.query_ball_point(q, radius)
            if nb and np.ptp(lz[nb]) < 0.1:
                r.append(np.log(z) - np.median(lz[nb]))
        if len(r) >= min_pts:
            rows.append((tp[k], np.median(r), len(r)))
    return combine_frames(rows, block) if len(rows) >= 10 else None


# ---------------------------------------------------------------- IMU
def load_imu(dataset, t0_ns):
    p = os.path.join(dataset, "imu.npz")
    if not os.path.exists(p) or t0_ns is None:
        return None
    z = np.load(p); g = np.isfinite(z["g"]).all(1); a = np.isfinite(z["a"]).all(1)
    if g.sum() < 100 or a.sum() < 100:
        return None
    return dict(gt=(z["gt"][g] - t0_ns) / 1e9, g=z["g"][g], at=(z["at"][a] - t0_ns) / 1e9, a=z["a"][a])


def gyro_orientation(gt, g, bias):
    """Orientation (body -> start) at every gyro sample"""
    dt = np.clip(np.diff(gt), 0, 0.05); w = 0.5 * (g[:-1] + g[1:]) - bias
    dq = R.from_rotvec(w * dt[:, None]).as_quat(); q = np.empty((len(gt), 4)); q[0] = (0, 0, 0, 1)
    x, y, z, s = 0.0, 0.0, 0.0, 1.0
    for i, (a, b, c, d) in enumerate(dq.tolist()):
        x, y, z, s = (s * a + x * d + y * c - z * b, s * b - x * c + y * d + z * a,
                      s * c + x * b - y * a + z * d, s * d - x * a - y * b - z * c)
        q[i + 1] = (x, y, z, s)
    return R.from_quat(q)


def calibrate_gyro(t, Mrot, imu, max_dt=0.5, span=0.12):
    """IMU -> camera rotation, gyro bias and time offset (camera time + offset = IMU time) from the model's rotations:
    relative rotation vectors of neighbouring frames, w_cam = Rci (w_imu - bias dt)."""
    k = np.where((np.diff(t) <= max_dt) & (np.diff(t) > 0.02))[0]
    k = k[(t[k] + span > imu["gt"][0]) & (t[k] - span > imu["gt"][0]) & (t[k + 1] + span < imu["gt"][-1])]
    if len(k) < 30:
        return None
    Rm = R.from_matrix(Mrot); wc = (Rm[k].inv() * Rm[k + 1]).as_rotvec(); dt = t[k + 1] - t[k]
    bias, off = np.zeros(3), 0.0
    for _ in range(3):
        sl = Slerp(imu["gt"], gyro_orientation(imu["gt"], imu["g"], bias))

        def fit(o):
            wi = (sl(t[k] + o).inv() * sl(t[k + 1] + o)).as_rotvec(); keep = np.ones(len(k), bool)
            for _ in range(4):
                U, _, Vt = np.linalg.svd(wi[keep].T @ wc[keep])
                Rci = Vt.T @ np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]) @ U.T
                e = np.linalg.norm(wc - wi @ Rci.T, axis=1); keep = e <= np.percentile(e, 80)
            return np.median(e), Rci, wi, keep
        off = min(np.arange(-span, span + 1e-9, 0.004), key=lambda o: fit(o)[0])
        fine = np.arange(off - 0.004, off + 0.0041, 0.001); off = float(min(fine, key=lambda o: fit(o)[0]))
        e, Rci, wi, keep = fit(off)
        bias = bias + np.median((wi - wc @ Rci)[keep] / dt[keep, None], axis=0)
    return dict(Rci=Rci, bias=bias, offset=off, residual_deg=float(np.degrees(e)))


def detrend(Y, t, deg=2):
    """Y (n x ...) without its least-squares polynomial of degree `deg` in t"""
    V = np.vander((t - t.mean()) / max(np.ptp(t), 1e-9), deg + 1)
    Q = np.linalg.qr(V)[0]; F = Y.reshape(len(t), -1)
    return (F - Q @ (Q.T @ F)).reshape(Y.shape)


def source_imu(t, M, A, imu, seg, window=2.5, step=0.5, rate=200.0, max_gap=0.6, min_frames=8, block=20.0, min_sig=0.004):
    """Scale from the accelerometer. In every short window the IMU path = double integral of R_wi(t) f(t); the model's
    path must agree with it up to a constant, a velocity and a constant acceleration (gravity, orientation error,
    bias), so both lose their quadratic trend, per axis, before they are compared:

        IMU path = k x (model path) + R_wc l (camera-IMU lever arm) + J b (accelerometer bias)   (all detrended)

    R_wi comes from the gyro (smooth), attached to the model's rotations per window. k is solved with ARCore's detrended
    path as INSTRUMENT: its noise is independent of the SfM noise, so k is not pulled towards 0 by that noise (plain
    least squares is, by 2 - 8 % here). ARCore's own scale cancels in an instrument. `forward` / `inverse` = least squares
    both ways, the bracket. Without ARCore poses k is their geometric mean."""
    ok = np.isfinite(M).all((1, 2)); t, M, A, seg = t[ok], M[ok], A[ok], seg[ok]
    if imu is None or len(t) < 30:
        return None
    cal = calibrate_gyro(t, M[:, :3, :3], imu)
    if cal is None:
        return None
    sl = Slerp(imu["gt"], gyro_orientation(imu["gt"], imu["g"], cal["bias"])); Rci, off = cal["Rci"], cal["offset"]
    lo = max(imu["gt"][0], imu["at"][0]) - off; hi = min(imu["gt"][-1], imu["at"][-1]) - off
    rows, tm = [], []
    a = t[0]
    while a + window <= t[-1]:
        k = np.where((t >= a) & (t <= a + window))[0]; a += step
        if len(k) < min_frames or t[k[0]] < lo or t[k[-1]] > hi or np.diff(t[k]).max() > max_gap \
                or t[k[-1]] - t[k[0]] < 0.8 * window:
            continue
        g = np.arange(t[k[0]], t[k[-1]] + 1 / rate, 1 / rate); g = g[g + off <= imu["gt"][-1]]; dt = 1 / rate
        Rb = sl(g + off).as_matrix()
        S = sum(M[q, :3, :3] @ Rci @ sl(t[q] + off).as_matrix().T for q in k)                  # gyro world -> model
        U, _, Vt = np.linalg.svd(S); Al = U @ np.diag([1, 1, np.linalg.det(U @ Vt)]) @ Vt
        Rw = Al @ Rb
        f = np.stack([np.interp(g + off, imu["at"], imu["a"][:, c]) for c in range(3)], 1)
        rf = np.einsum("nij,nj->ni", Rw, f); rf = rf - rf.mean(0)
        v = np.cumsum(rf, 0) * dt; p = np.cumsum(v, 0) * dt
        Jp = np.cumsum(np.cumsum(Rw.reshape(len(g), 9), 0) * dt, 0) * dt

        def at(Z):
            return np.stack([np.interp(t[k], g, Z[:, c]) for c in range(Z.shape[1])], 1)
        y = detrend(at(p), t[k]); J = detrend(at(Jp), t[k]).reshape(len(k), 3, 3)
        L = detrend((Al @ sl(t[k] + off).as_matrix()).reshape(len(k), 9), t[k]).reshape(len(k), 3, 3)
        x = detrend(M[k, :3, 3], t[k])
        has_z = (seg[k] >= 0).all() and len(np.unique(seg[k])) == 1
        z = np.full_like(x, np.nan)
        if has_z:                                           # ARCore path turned into the model's axes by its rotations
            S = sum(M[q, :3, :3] @ A[q, :3, :3].T for q in k); U, _, Vt = np.linalg.svd(S)
            z = detrend(A[k, :3, 3], t[k]) @ (U @ np.diag([1, 1, np.linalg.det(U @ Vt)]) @ Vt).T
        if np.sqrt((y ** 2).sum(1).mean()) < min_sig:
            continue
        rows.append(dict(y=y, x=x, z=z, N=np.concatenate([L, J], 2))); tm.append(t[k].mean())
    if len(rows) < 20:
        return None
    tm = np.array(tm); iv = np.array([np.isfinite(r["z"]).all() for r in rows]); use_iv = iv.sum() >= 20
    if use_iv:
        rows = [r for r, o in zip(rows, iv) if o]; tm = tm[iv]

    def blocks(sel):                                        # normal-equation blocks per window, so a bootstrap is cheap
        out = []
        for i in sel:
            r = rows[i]; N = r["N"].reshape(-1, 6); x, y, z = r["x"].ravel(), r["y"].ravel(), r["z"].ravel()
            out.append(dict(xx=x @ x, xy=x @ y, yy=y @ y, zx=z @ x, zy=z @ y, NN=N.T @ N, Nx=N.T @ x, Ny=N.T @ y, Nz=N.T @ z))
        return {k: np.array([o[k] for o in out]) for k in out[0]}
    B = blocks(range(len(rows)))

    def solve(sel):
        """(k by instrument, forward, inverse, theta) with the lever arm and bias (6 common unknowns) eliminated"""
        s = {k: v[sel].sum(0) for k, v in B.items()}
        Ni = np.linalg.pinv(s["NN"])
        q = lambda a, b, ab: s[ab] - s[a] @ Ni @ s[b]                                            # noqa: E731
        xx, xy, yy = q("Nx", "Nx", "xx"), q("Nx", "Ny", "xy"), q("Ny", "Ny", "yy")
        fwd, inv = xy / xx, yy / xy
        k = q("Nz", "Ny", "zy") / q("Nz", "Nx", "zx") if use_iv else np.sqrt(max(fwd * inv, 0))
        return k, fwd, inv, Ni @ (s["Ny"] - k * s["Nx"])
    keep = np.arange(len(rows))
    for _ in range(4):                                      # leave out windows that fit badly (SfM jump, shake)
        k, _, _, th = solve(keep)
        e = np.array([np.sqrt((((r["y"] - k * r["x"] - r["N"] @ th)) ** 2).sum(1).mean()) for r in rows])
        keep = np.where(e <= max(2.5 * np.median(e), 1e-9))[0]
    k, fwd, inv, th = solve(keep)
    if not (np.isfinite(k) and k > 0):
        return None
    sg = block_bootstrap(tm[keep], block, lambda s: solve(keep[s])[0])
    return result(k, sg / k, n=len(keep), n_rejected=len(rows) - len(keep), forward=float(fwd), inverse=float(inv),
                  instrument="arcore" if use_iv else "none (geometric mean)", time_offset_ms=1000 * off,
                  gyro_residual_deg=cal["residual_deg"], lever_arm_m=[float(v) for v in th[:3]],
                  accel_bias=[float(v) for v in th[3:]], window_rms_mm=float(1000 * np.median(e[keep])),
                  signal_rms_mm=float(1000 * np.sqrt(np.mean([(rows[i]["y"] ** 2).sum(1).mean() for i in keep]))),
                  mean_abs_accel=float(np.linalg.norm(imu["a"], axis=1).mean()))


# ---------------------------------------------------------------- combination
def combine(sources):
    """Combined factor: mean of the logs, weights 1 / (bootstrap^2 + floor^2). Sigma: that of the mean, raised by the Birge
    ratio when the sources disagree by more than their errors, plus SYS_ARCORE (common to all ARCore sources)."""
    parts = []
    for n, r in sources.items():
        if r and np.isfinite(r["factor"]) and r["factor"] > 0:
            parts.append((n, np.log(r["factor"]), np.hypot(r["sigma"] if np.isfinite(r["sigma"]) else NO_SIGMA, FLOOR[n])))
    if not parts:
        return None
    x = np.array([p[1] for p in parts]); s = np.array([p[2] for p in parts]); w = 1 / s ** 2
    m = (w * x).sum() / w.sum(); birge = np.sqrt((w * (x - m) ** 2).sum() / (len(x) - 1)) if len(x) > 1 else 1.0
    sg = max(1.0, birge) / np.sqrt(w.sum()); names = [p[0] for p in parts]
    if names != ["imu"]:
        sg = np.hypot(sg, SYS_ARCORE)
    return result(np.exp(m), sg, sources=names, weights=[round(float(v), 3) for v in w / w.sum()], birge=float(birge))


def verdict(comb, limit=0.05):
    """limit: the project's accuracy target (NFR6, 5 %)"""
    if comb is None:
        return "unknown: no usable source"
    d, s = comb["factor"] - 1, comb["sigma"]; txt = f"{100 * d:+.2f} %, 2 sigma {200 * s:.2f} %"
    if 2 * s > limit:
        return f"unsure: the scale is not known to {100 * limit:.0f} % ({txt})" + ("; probably wrong" if abs(d) > max(3 * s, limit) else "")
    if abs(d) <= 2 * s:
        return f"ok: no correction is justified ({txt})"
    return (f"offset: significant, within {100 * limit:.0f} % ({txt})" if abs(d) + 2 * s <= limit else
            f"WRONG SCALE: outside {100 * limit:.0f} % or not excluded ({txt})")


def check(dataset, work, window=10.0, block=20.0, imu_window=2.5, skip=(), span=None):
    """All sources of one model. span=(a, b): only this part of the recording (s), for split-half tests."""
    mod = load_model(work)
    mod["off"] = 0.0
    if span is not None:
        k = (mod["t"] >= span[0]) & (mod["t"] < span[1])
        for n in ("t", "M", "A", "row"):
            mod[n] = mod[n][k]
    cuts, t0 = arcore_cuts(dataset)
    out = dict(dataset=os.path.basename(os.path.normpath(dataset)), work=os.path.basename(os.path.normpath(work)),
               frames=len(mod["t"]), arcore_frames=int(np.isfinite(mod["A"]).all((1, 2)).sum()),
               sim3_scale=mod["sim3_scale"], arcore_cuts=[round(float(c), 2) for c in cuts[:200]])
    t, M = mod["t"], mod["M"]
    if len(t) == 0:
        return dict(out, sources={}, combined=None, verdict=verdict(None))
    tp, Tp, _ = raw_poses(dataset)
    mod["off"], out["rotation_residual_deg"] = clock_offset(t, M, tp, Tp); out["clock_offset_ms"] = 1000 * mod["off"]
    if len(tp):                                              # ARCore's pose at the moment the image was taken
        A = pose_at(tp, Tp, t + mod["off"], 0.12)
    else:
        A = mod["A"]
    out["arcore_frames"] = int(np.isfinite(A).all((1, 2)).sum())
    cuts = cuts - mod["off"]                                 # on the frames' clock
    seg = segment_ids(t, M, A, cuts); out["segments"] = int(len(np.unique(seg[seg >= 0])))
    sp = load_sparse(work) if not {"depth", "points"} <= set(skip) else None
    run = dict(sim3=lambda: source_sim3(t, M, A, block=block),
               windows=lambda: source_windows(t, M, A, seg, window=window, block=block),
               segments=lambda: source_segments(t, M, A, seg, block=block),
               depth=lambda: source_depth(dataset, mod, sp, t0, block=block),
               points=lambda: source_points(dataset, mod, sp, t0, block=block),
               imu=lambda: source_imu(t, M, A, load_imu(dataset, t0), seg, window=imu_window, block=block))
    out["sources"] = {n: (None if n in skip else f()) for n, f in run.items()}
    out["combined"] = combine(out["sources"]); out["verdict"] = verdict(out["combined"])
    return out


def show(r):
    print(f"{r['dataset']} / {r['work']}: {r['frames']} frames, {r['arcore_frames']} with an ARCore pose, "
          f"{r.get('segments', 0)} consistent segments")
    print(f"{'source':10s} {'factor':>8s} {'sigma %':>8s} {'n':>6s}")
    for n, s in r["sources"].items():
        if s is None:
            print(f"{n:10s} {'-':>8s}   not available"); continue
        x = ""
        if n == "imu":
            x = f"  forward {s['forward']:.4f}, inverse {s['inverse']:.4f}, instrument {s['instrument']}"
        elif "spread_pct" in s:
            x = f"  spread {s['spread_pct']:.1f} %"
        print(f"{n:10s} {s['factor']:8.4f} {100 * s['sigma']:8.2f} {s['n']:6d}{x}")
    c = r["combined"]
    if c:
        print(f"{'COMBINED':10s} {c['factor']:8.4f} {100 * c['sigma']:8.2f}  from {', '.join(c['sources'])} "
              f"(weights {c['weights']}, Birge {c['birge']:.2f})")
    print("verdict:", r["verdict"])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dataset", required=True); ap.add_argument("--work", required=True)
    ap.add_argument("--json", default=""); ap.add_argument("--window", type=float, default=10.0)
    ap.add_argument("--imu_window", type=float, default=2.5); ap.add_argument("--block", type=float, default=20.0)
    ap.add_argument("--skip", nargs="*", default=[]); a = ap.parse_args(argv)
    r = check(a.dataset, a.work, a.window, a.block, a.imu_window, a.skip)
    show(r)
    if a.json:
        with open(a.json, "w") as f:
            json.dump(r, f, indent=1, allow_nan=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
