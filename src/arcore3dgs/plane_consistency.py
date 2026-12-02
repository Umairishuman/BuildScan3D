"""Depth / normal priors corrected where the recording itself says the surface is a plane (CPU, numpy / scipy / OpenCV; R-198).

Why: mono_prior.py ties each frame's predicted depth to the SfM points with one scale and one shift. A plain painted wall has no
points, so there the prior is free to bend or float by several cm, differently but not independently in every frame, and the
trained surface follows it (R-195, R-198). Run between mono_prior.py / plane_seg.py and training; the originals are only read.

  planes    walls (vertical), one floor, one ceiling, from the well triangulated SfM points alone (RANSAC, points must lie in
            plane_seg regions whose normal agrees). Every plane carries its uncertainty: where the points do not fix it to
            --max_sigma nothing is changed, so one picture moves the wall around it but not the far end of the room.
  cells     each plane is a map of 5 cm cells. A cell may be changed only if frames that see the plane's own SfM points saw it
            lying in the plane's surface (relief: the prior's offset minus that frame's smooth trend, tied to those points; the
            bulge is smooth, a wardrobe or a recessed door is a step), no SfM point stands closely in front of or behind
            it, no SfM point was seen THROUGH it (doorway, window, mirror), and it is connected to the points' own cells. A wall whose cells together are smaller
            than a door leaf (--min_area) is left alone.
  pixels    a pixel takes the ray-plane depth and the plane's normal if its cell may be changed, its own depth is near
            the plane, its smoothed normal agrees, it lies in the plane's smooth trend in this frame, and its connected piece is
            large, covered by plane_seg regions, and not contradicted by the SfM points seen in it. Everything else keeps its
            values. `valid` becomes true on changed pixels only in pieces that are mostly valid already.

Writes the whole set (same format) to <work>/<--out> or an absolute --out, with stats.json of mono_prior and plane_consistency.json
(planes, shares, why regions were left alone).

  python src/arcore3dgs/plane_consistency.py --work <work_sfm> [--out mono_prior_planes] [--holdout ids.npy]
"""
import argparse
import json
import os
import shutil
import sys
import time

import cv2
import numpy as np
from scipy import ndimage as ndi

G = np.diag([1.0, -1.0, -1.0, 1.0])
CELL = 0.05
DEFAULT = dict(min_track=4, min_angle=6.0, inlier=0.02, min_cells=25, min_points=60, min_extent=0.8, max_mad=0.012, max_planes=14,
               max_sigma=0.02, depth_gate=0.25, normal_gate=30.0, relief=0.03, frame_relief=0.03, frame_relief_rel=0.005,
               grazing=0.2, min_votes=4, min_extent_square=0.4, square=8.0, square_sigma=0.7, step_near=0.03, min_piece=400, min_area=2.2)


# ---------------------------------------------------------------- SfM
def load(work, holdout=None, p=DEFAULT):
    """Cameras and the SfM points (well: usable for planes). holdout: boolean mask of points nothing may look at."""
    meta = json.load(open(os.path.join(work, "frames.json"))); z = np.load(os.path.join(work, "sparse.npz"))
    X, cam, pt, uv = z["X"].astype(float), z["cam"], z["pt"], z["uv"]; fr = meta["frames"]
    M = np.array([np.array(f["c2w"], float) @ G for f in fr]); C = M[:, :3, 3]
    r = C[cam] - X[pt]; r /= np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-12); n = np.bincount(pt, minlength=len(X))
    m = np.stack([np.bincount(pt, r[:, i], len(X)) for i in range(3)], 1) / np.maximum(n, 1)[:, None]
    ang = np.degrees(np.sqrt(np.maximum(0, 1 - (m ** 2).sum(1)))); well = (n >= p["min_track"]) & (ang >= p["min_angle"])
    if holdout is not None:
        well &= ~holdout
    o = np.argsort(cam, kind="stable"); cut = np.searchsorted(cam[o], np.arange(len(fr) + 1))
    obs = [o[a:b] for a, b in zip(cut[:-1], cut[1:])]
    return dict(meta=meta, fr=fr, M=M, C=C, X=X, pt=pt, uv=uv, cam=cam, well=well, obs=obs)


def grid(meta, shape):
    h, w = shape; d = round(meta["W"] / w); v, u = np.mgrid[0:h, 0:w]
    return np.dstack([(u + 0.5 - meta["cx"] / d) / (meta["fx"] / d), (v + 0.5 - meta["cy"] / d) / (meta["fy"] / d), np.ones((h, w))]), d


def point_normals(S, frames, read):
    """Mean world normal of the plane_seg regions each point is seen in (0 where never). read(name) -> depth, normal, valid, labels."""
    acc = np.zeros((len(S["X"]), 3)); tot = np.zeros(len(S["X"]))
    for i in frames:
        D, N, V, L = read(S["fr"][i]["name"])
        if L.max() == 0:
            continue
        ids = np.unique(L[L > 0]); lut = np.zeros(256, int); lut[ids] = np.arange(len(ids)); m = np.stack([ndi.mean(N[..., k], L, ids) for k in range(3)], 1)
        m = np.nan_to_num(m); m = m / np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9) @ S["M"][i][:3, :3].T
        o = S["obs"][i]; d = round(S["meta"]["W"] / L.shape[1])
        l = L[np.clip((S["uv"][o, 1] / d).astype(int), 0, L.shape[0] - 1), np.clip((S["uv"][o, 0] / d).astype(int), 0, L.shape[1] - 1)]
        k = l > 0; np.add.at(acc, S["pt"][o[k]], m[lut[l[k]]]); np.add.at(tot, S["pt"][o[k]], 1)
    ln = np.linalg.norm(acc, axis=1); ok = (tot > 0) & (ln > 0.5 * tot)                 # its regions agree
    return np.where(ok[:, None], acc / np.maximum(ln, 1e-9)[:, None], 0)


# ---------------------------------------------------------------- planes
class Plane:
    """normal n (into the room), origin o, axes a / b in the plane; cov: covariance of (offset, slope a, slope b) about o"""

    def __init__(self, n, o, kind):
        n = np.asarray(n, float); n = n / np.linalg.norm(n); self.kind = kind
        a = np.array([1.0, 0, 0]) if kind != "wall" else np.cross([0.0, 1.0, 0.0], n); a = a - (a @ n) * n; a /= np.linalg.norm(a)
        self.n, self.o, self.a, self.b = n, np.asarray(o, float), a, np.cross(n, a); self.cov = np.zeros((3, 3))

    def local(self, P):
        return (P - self.o) @ np.array([self.a, self.b, self.n]).T

    def hit(self, C, dw):
        """ray length (in units of the ray: z depth for rays with z = 1) where the plane is hit from its front, else inf"""
        den = dw @ self.n; num = float((self.o - C) @ self.n)
        with np.errstate(divide="ignore", invalid="ignore"):
            t = np.where(den < -0.05, num / den, np.inf)
        return np.where(t > 0.05, t, np.inf)

    def sigma(self, u, v):
        A = np.stack([np.ones_like(u), u, v], -1); return np.sqrt(np.maximum(np.einsum("...i,ij,...j", A, self.cov, A), 0))

    def describe(self):
        return dict(kind=self.kind, n=self.n.round(5).tolist(), o=self.o.round(4).tolist(), cells=int(self.cells), points=int(self.points),
                    mad=round(float(self.mad), 4), extent=[round(float(x), 2) for x in self.extent], squared_deg=getattr(self, "square", None))


def fit(P, n0, kind, tilt=0.5, turn=3.0):
    """Plane through P (inliers of a hypothesis n0): least squares over 30 cm blocks (a densely textured patch must not outvote
    the rest), with a weak prior on the direction: gravity (walls upright, floor level, `tilt` deg) and n0 (`turn` deg, walls)."""
    pl = Plane(n0, np.median(P, 0), kind)
    for _ in range(3):
        x = pl.local(P); key = np.floor(x[:, :2] / 0.3).astype(int); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel()
        B = np.array([np.median(x[inv == k], 0) for k in range(inv.max() + 1)]); s = max(0.008, 1.4826 * np.median(abs(B[:, 2] - np.median(B[:, 2]))))
        A = np.c_[np.ones(len(B)), B[:, :2]]; ua = np.degrees(1) ** 2
        pr = np.diag([0.0, ua / (tilt if kind != "wall" else turn) ** 2, ua / tilt ** 2])
        m = np.array([n0[0], 0, n0[2]], float) if kind == "wall" else np.array([0, np.sign(n0[1]), 0.0])      # the direction the prior wants
        t = np.array([0.0, -(m @ pl.a) / (m @ pl.n), -(m @ pl.b) / (m @ pl.n)])                              # as slopes about the current plane
        w = 1 / s ** 2; H = w * A.T @ A + pr; c = np.linalg.solve(H, w * A.T @ B[:, 2] + pr @ t); q = np.linalg.inv(H)
        pl = Plane(pl.n - c[1] * pl.a - c[2] * pl.b, pl.o + c[0] * pl.n, kind); pl.cov = q
    x = pl.local(P); pl.extent = np.percentile(x[:, :2], 97, axis=0) - np.percentile(x[:, :2], 3, axis=0); pl.points = len(P)
    pl.mad = 1.4826 * np.median(abs(x[:, 2])); pl.cells = len(np.unique(np.floor(x[:, :2] / 0.1).astype(int), axis=0))
    return pl


def find_planes(X, N, C, p=DEFAULT, seed=0):
    """Well supported planes of the room from points X with rough normals N. C: camera centres."""
    rng = np.random.default_rng(seed); out, why = [], []; camy = float(np.median(C[:, 1]))
    # horizontal: the OUTERMOST well filled level below / above the cameras (a bed or a table can hold more points than the floor)
    for kind, s in (("floor", 1.0), ("ceiling", -1.0)):
        k = np.where((s * N[:, 1] > np.cos(np.radians(25))) & (s * (camy - X[:, 1]) > 0.6) & (s * (camy - X[:, 1]) < 2.2))[0]
        if len(k) < p["min_points"]:
            why.append(f"no {kind}: {len(k)} points"); continue
        key = np.unique(np.floor(X[k] / [0.1, 0.01, 0.1]).astype(int), axis=0)[:, 1]; h = np.bincount(key - key.min()); h = np.convolve(h, np.ones(3), "same")
        loc = [j for j in range(len(h)) if h[j] >= max(p["min_cells"], 0.2 * h.max()) and h[j] == h[max(0, j - 3):j + 4].max()]
        if not loc:
            why.append(f"no {kind}: no well filled level"); continue
        y = (key.min() + (loc[0] if s > 0 else loc[-1]) + 0.5) * 0.01; q = abs(X[k, 1] - y) < p["inlier"]
        if q.sum() < p["min_points"]:
            why.append(f"no {kind}: {int(q.sum())} points on one level"); continue
        pl = fit(X[k][q], [0, s, 0], kind)
        for _ in range(4):
            q = abs((X[k] - pl.o) @ pl.n) < p["inlier"]
            if q.sum() < p["min_points"]:
                break
            pl = fit(X[k][q], pl.n, kind)
        if pl.cells < p["min_cells"] or pl.mad > p["max_mad"] or pl.extent.max() < p["min_extent"]:
            why.append(f"no {kind}: {pl.cells} cells, spread {100 * pl.mad:.1f} cm, extent {pl.extent.max():.2f} m"); continue
        out.append(pl)
    small = []

    def reject(pl, ext=p["min_extent"]):
        return (f"{pl.cells} cells" if pl.cells < p["min_cells"] else f"{pl.points} points" if pl.points < p["min_points"] else
                f"rough {100 * pl.mad:.1f} cm" if pl.mad > p["max_mad"] else "cameras behind it" if (pl.local(C)[:, 2] > 0.1).sum() < 5 else
                f"extent {pl.extent[0]:.2f} m" if pl.extent[0] < ext else "")
    def grow(free, least, note):
        """walls by 2-point RANSAC seen from above; those narrower than `least` are not kept. -> points not used by the kept ones"""
        rest = free.copy()
        for _ in range(3 * p["max_planes"]):
            idx = np.where(free)[0]
            if len(idx) < p["min_points"] or sum(q.kind == "wall" for q in out) >= p["max_planes"]:
                break
            sub = idx if len(idx) < 4000 else rng.choice(idx, 4000, replace=False); Q, NQ = X[sub][:, [0, 2]], N[sub][:, [0, 2]]
            cell = np.floor(X[sub] / 0.1).astype(int); cell = np.unique(cell, axis=0, return_inverse=True)[1].ravel(); best = (0, None)
            i, j = rng.integers(0, len(sub), (2, 2500)); d = Q[j] - Q[i]; ln = np.linalg.norm(d, axis=1); ok = (ln > 0.4) & (ln < 5)
            i, d = i[ok], d[ok] / ln[ok][:, None]; n = np.c_[-d[:, 1], d[:, 0]]; n *= np.sign((n * NQ[i]).sum(1))[:, None]
            ok = (n * NQ[i]).sum(1) > np.cos(np.radians(25)); i, n = i[ok], n[ok]
            cn = np.cos(np.radians(30))
            for a, b in zip(i, n):
                q = (abs((Q - Q[a]) @ b) < p["inlier"])
                if q.sum() <= best[0]:
                    continue
                q &= NQ @ b > cn; s = len(np.unique(cell[q])) if q.sum() > best[0] else 0
                if s > best[0]:
                    best = (s, (np.array([b[0], 0, b[1]]), np.array([Q[a][0], 0, Q[a][1]])))
            if best[0] < 0.7 * p["min_cells"]:
                break
            n, o = best[1]; pl = None
            for _k in range(5):
                q = free & (abs((X - o) @ n) < p["inlier"]) & (N @ n > np.cos(np.radians(25)))
                if q.sum() < 12:
                    break
                pl = fit(X[q], n, "wall"); n, o = pl.n, pl.o
            take = abs((X - o) @ n) < 1.5 * p["inlier"]; take &= N @ n > 0.7
            if not (take & free).any():
                break
            free &= ~take
            if pl is None:
                continue
            bad = reject(pl, least)
            if bad:
                note.append(f"wall candidate dropped: {bad}"); continue
            out.append(pl); rest &= ~take
        return rest

    # 1. walls whose own points fix their direction over 2 m
    free = np.linalg.norm(N, axis=1) > 0.5; free &= abs(N[:, 1]) < np.sin(np.radians(25)); free = grow(free, 2.0, [])
    # 2. Walls with one textured spot (a picture): the spot fixes the offset, not the direction. They are looked for in the directions parallel /
    #    perpendicular to the walls of 1 and take that direction (+- --square_sigma; the uncertainty grows from the spot and max_sigma ends it),
    #    unless the spot's own points or the regions' normals say otherwise by more than --square deg.
    dirs = []
    for w in sorted((w for w in out if w.kind == "wall"), key=lambda w: w.cov[1, 1]):
        for m in (w.n, -w.n, np.cross([0, 1.0, 0], w.n), -np.cross([0, 1.0, 0], w.n)):
            m = np.array([m[0], 0, m[2]]) / np.hypot(m[0], m[2])
            if all(m @ q < np.cos(np.radians(p["square"])) for q in dirs):
                dirs.append(m)
    for m in dirs:
        left = free.copy()                                                                     # peaks not looked at yet (clutter in front makes peaks too)
        for _ in range(8):
            k = np.where(left & free & (N @ m > np.cos(np.radians(25))))[0]
            if len(k) < p["min_points"]:
                break
            side = np.array([-m[2], 0, m[0]]); z = np.floor(np.c_[X[k] @ m / 0.01, X[k] @ side / 0.1, X[k, 1] / 0.1]).astype(int); z = np.unique(z, axis=0)[:, 0]; h = np.bincount(z - z.min()); h = np.convolve(h, np.ones(4), "same")
            c = (z.min() + int(h.argmax()) + 0.0) * 0.01; q = abs(X[k] @ m - c) < p["inlier"]
            if len(np.unique(np.floor(np.c_[X[k][q] @ side, X[k][q, 1]] / 0.1), axis=0)) < p["min_cells"] or q.sum() < p["min_points"]:
                break
            pl = fit(X[k][q], m, "wall", turn=p["square_sigma"]); q = abs((X[k] - pl.o) @ pl.n) < 0.6 * p["inlier"]
            if q.sum() >= p["min_points"]:                                                     # only the sharp surface
                pl = fit(X[k][q], m, "wall", turn=p["square_sigma"])
            own = fit(X[k][q], m, "wall", turn=30.0) if q.sum() >= 12 else pl; mean = N[k][q].mean(0); ang = lambda v: np.degrees(np.arccos(np.clip(v @ m / max(np.linalg.norm(v), 1e-9), -1, 1)))      # noqa: E731
            bad = reject(pl, p["min_extent_square"]) or ("its own points disagree with the direction" if ang(own.n) > 2 + 2 * np.degrees(np.sqrt(own.cov[1, 1])) or ang(own.n) > p["square"] or ang(mean) > 2 * p["square"] else "")
            left[k[abs((X[k] - pl.o) @ pl.n) < p["inlier"]]] = False; left[k[abs(X[k] @ m - c) < 0.02]] = False
            if bad:
                why.append(f"wall candidate dropped (one spot): {bad}"); continue
            free[k[abs((X[k] - pl.o) @ pl.n) < 1.5 * p["inlier"]]] = False
            pl.square = round(float(ang(own.n)), 1); out.append(pl)
    # 3. what is left, with its own direction
    grow(free, p["min_extent"], why)
    return out, why


# ---------------------------------------------------------------- cells
class Cells:
    def __init__(self, pl, X, pad=4.0):
        x = pl.local(X); x = x[abs(x[:, 2]) < 0.03]; self.pl = pl
        self.lo = np.percentile(x[:, :2], 1, axis=0) - pad; self.shape = tuple(int(v) for v in np.ceil((np.percentile(x[:, :2], 99, axis=0) + pad - self.lo) / CELL) + 1)
        self.h = np.zeros(self.shape + (33,), np.uint16); self.seen = np.zeros(self.shape, np.int32)          # relief -16 .. 16 cm

    def idx(self, u, v):
        with np.errstate(invalid="ignore"):
            i, j = np.floor((u - self.lo[0]) / CELL), np.floor((v - self.lo[1]) / CELL); ok = (i >= 0) & (i < self.shape[0]) & (j >= 0) & (j < self.shape[1])
        return np.where(ok, i, 0).astype(int), np.where(ok, j, 0).astype(int), ok

    def count(self, u, v):
        i, j, ok = self.idx(u, v); m = np.zeros(self.shape, np.int32); np.add.at(m, (i[ok], j[ok]), 1); return m


def trend(u, v, p, it=14, scale=0.015):
    """Robust smooth surface of the offsets p over (u, v): constant -> plane -> quadratic with redescending (Geman-McClure) weights
    that tighten on the way, so that a step (wardrobe, recess) stays outside instead of bending the surface. -> function"""
    c, s = np.array([u.mean(), v.mean()]), max(u.std(), v.std(), 0.05)
    def A(u, v):
        x, y = (u - c[0]) / s, (v - c[1]) / s; return np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], -1)
    B = A(u, v); w = 1 / (1 + ((p - np.median(p)) / 0.05) ** 2) ** 2
    for i in range(it):
        K = 1 if i < 1 else 3 if i < 4 else 6; b = B[:, :K]; R = np.diag([1e-9, 1e-3, 1e-3, 1e-2, 1e-2, 1e-2][:K]) * len(p); q = np.zeros(6)
        q[:K] = np.linalg.solve(b.T @ (b * w[:, None]) + R, b.T @ (w * p)); w = 1 / (1 + ((p - B @ q) / max(scale, 0.05 * 0.7 ** i)) ** 2) ** 2
    return lambda u, v: A(u, v) @ q


def gates(pl, C, R, ray, D, Nb, p, yx=None):
    """Per pixel: ray-plane depth, plane coordinates, offset of the prior from the plane, and the two pixel gates. yx: pixels of the
    plane's own SfM points in this frame: with >= 5 the depth gate is centred on the frame's own error there (at most 0.5 m)."""
    dw = ray @ R.T; t = pl.hit(C, dw); f = np.isfinite(t) & (dw @ pl.n < -p["grazing"] * np.linalg.norm(dw, axis=-1)); t0 = np.where(f, t, 0.0)
    q = pl.local(C + dw * t0[..., None]); off = (D - t0) * (dw @ pl.n); m0 = float(np.median(off[yx])) if yx is not None and len(yx[0]) >= 5 else 0.0
    m0 = m0 if abs(m0) < 0.5 else 0.0; nd = f & (abs(off - m0) < p["depth_gate"]) & (t0 < 12)
    nn = (Nb @ (R.T @ pl.n)) > np.cos(np.radians(p["normal_gate"])) * np.maximum(np.linalg.norm(Nb, axis=-1), 1e-6)
    return t0, q[..., 0], q[..., 1], off, nd, nn


def smooth_normal(D, ray, k=11):
    """Normal of the prior over a k x k window (camera frame, facing the camera): the per-pixel normals are too noisy to judge by"""
    P = ray * D[..., None]; P = cv2.blur(P, (5, 5)); dx, dy = np.zeros_like(P), np.zeros_like(P); s = k // 2
    dx[:, s:-s] = P[:, 2 * s:] - P[:, :-2 * s]; dy[s:-s] = P[2 * s:] - P[:-2 * s]; n = np.cross(dx, dy)
    n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-12; return np.where((n * P).sum(2, keepdims=True) > 0, -n, n)


def own_points(S, i, on, shape, d):
    """(rows, columns) of the pixels where frame i sees points of the plane"""
    o = S["obs"][i]; o = o[on[S["pt"][o]]]
    return np.clip((S["uv"][o, 1] / d).astype(int), 0, shape[0] - 1), np.clip((S["uv"][o, 0] / d).astype(int), 0, shape[1] - 1)


def frame_trend(u, v, off, use, yx):
    """(trend function, number of the plane's own points it is tied to). None if the frame shows too little of the plane."""
    if use.sum() < 300:
        return None, 0
    uu, vv, pp = u[use], v[use], off[use]; st = max(1, len(uu) // 4000); f = trend(uu[::st], vv[::st], pp[::st]); y, x = yx
    k = abs(off[y, x] - np.median(pp)) < 0.25; y, x = y[k], x[k]
    m = float(np.median(off[y, x] - f(u[y, x], v[y, x]))) if len(y) >= 5 else 0.0
    return (lambda a, b: f(a, b) + m), len(y)


def carve(S, pl, cells, p):
    """Cells through which well triangulated points were seen: the ray of an observation crosses the plane before its point.
    The number of DIFFERENT points per cell."""
    w = S["well"]; s = np.where(w, (S["X"] - pl.o) @ pl.n, 0.0); k = w[S["pt"]] & (s[S["pt"]] < -p["step_near"] - 0.01)
    C, X = S["C"][S["cam"][k]], S["X"][S["pt"][k]]; a = (C - pl.o) @ pl.n; f = a > 0.1; C, X, a, b, pt = C[f], X[f], a[f], s[S["pt"][k]][f], S["pt"][k][f]
    P = C + (X - C) * (a / (a - b))[:, None]; x = pl.local(P); i, j, ok = cells.idx(x[:, 0], x[:, 1])
    z = np.unique(np.c_[pt[ok], i[ok], j[ok]], axis=0) if ok.any() else np.zeros((0, 3), int); m = np.zeros(cells.shape, np.int32); np.add.at(m, (z[:, 1], z[:, 2]), 1)
    return m


CELL_WHY = ["ok", "not seen in the plane", "plane uncertain there", "seen through", "points in front or behind", "relief", "not connected to the points", "smaller than a door leaf"]


def classify(S, c, on, near, p):
    """State of every cell (index into CELL_WHY). on: points of the plane. near: points closely in front / behind"""
    pl = c.pl; x = pl.local(S["X"]); one = np.ones((3, 3)); box = lambda m, k=3: ndi.uniform_filter(m.astype(float), k, mode="constant") * k * k      # noqa: E731
    on_ = c.count(x[on, 0], x[on, 1]); nr = c.count(x[near, 0], x[near, 1]); n = c.h.sum(2); cs = c.h.cumsum(2)
    med = np.where(n > 0, (cs >= (n[..., None] + 1) // 2).argmax(2) - 16.0, 0) / 100
    U, V = np.meshgrid(c.lo[0] + (np.arange(c.shape[0]) + .5) * CELL, c.lo[1] + (np.arange(c.shape[1]) + .5) * CELL, indexing="ij")
    st = np.zeros(c.shape, np.uint8); sg = pl.sigma(U, V); st[sg > p["max_sigma"]] = 2
    thr = carve(S, pl, c, p) if pl.kind == "wall" else np.zeros(c.shape)                  # what lies below a floor is its reflection
    a, b, o3 = box(thr), box(nr), box(on_)
    st[(st == 0) & (a >= 4) & (a > 2 * o3)] = 3
    st[(st == 0) & (b >= 3) & (b > o3)] = 4
    st[(st == 0) & (n >= p["min_votes"]) & (abs(med) > p["relief"])] = 5
    st[(st == 0) & (n < p["min_votes"])] = 1
    bad = ndi.binary_dilation(np.isin(st, [3, 4, 5]), one); st[(st == 0) & bad] = 5        # a margin around everything that is not the surface
    ok = ndi.binary_opening(st == 0, one); lab, k = ndi.label(ok)
    if k:
        keep = np.zeros(k + 1, bool); s = ndi.sum(on_ * (st == 0), lab, np.arange(1, k + 1)); sz = ndi.sum(ok, lab, np.arange(1, k + 1)); keep[1:] = (s >= 10) & (sz >= 60)
        ok &= keep[lab]
    st[(st == 0) & ~ok] = 6
    c.state, c.relief_map, c.on_map = st, med, on_
    return st


# ---------------------------------------------------------------- frames
def correct(S, i, data, planes, cells, ons, ray, d, p):
    """(depth, normal, valid, plane index + 1 per changed pixel, region report) for frame i"""
    D0, N, V, L = data; D = D0.astype(np.float32); R, C = S["M"][i][:3, :3], S["M"][i][:3, 3]; h, w = D.shape; Nb = smooth_normal(D, ray)
    who = np.zeros((h, w), np.uint8); T = np.zeros((h, w), np.float32); near = np.zeros((h, w), np.uint8); reason = np.zeros((h, w), np.uint8)
    R_ = ["no plane near"] + CELL_WHY[1:7] + ["normal differs", "not in the frame's surface", "two planes possible", "piece too small or not planar", "points contradict", "changed", "smaller than a door leaf"]
    o = S["obs"][i]; o = o[S["well"][S["pt"][o]]]; oy, ox = np.clip((S["uv"][o, 1] / d).astype(int), 0, h - 1), np.clip((S["uv"][o, 0] / d).astype(int), 0, w - 1)
    border = np.zeros((h, w), bool); border[6:-6, 6:-6] = True
    for k, (pl, c) in enumerate(zip(planes, cells)):
        yx = own_points(S, i, ons[k], (h, w), d); t, u, v, off, nd, nn = gates(pl, C, R, ray, D, Nb, p, yx)
        g = nd & nn
        if (g & (L > 0)).sum() < 300:
            continue
        near[nd & nn] += 1; a, b, ins = c.idx(u, v); st = np.where(ins, c.state[a, b], 1); use = g & (L > 0) & border & (st == 0)
        reason = np.where(g & (st > 0) & (reason == 0), np.where(st == 7, 13, st), reason); reason = np.where(nd & ~nn & (reason == 0), 7, reason)
        f, m = frame_trend(u, v, off, use, yx)
        if f is None or (m < 5 and use.sum() < 0.6 * (g & (L > 0) & border).sum()):
            continue
        g = nn & (t > 0) & (t < 12) & (abs(off) < 0.6)                                          # from here on the trend decides, not the distance
        res = np.full((h, w), 9.0); res[g] = off[g] - f(u[g], v[g]); tol = p["frame_relief"] + p["frame_relief_rel"] * t
        fine = g & (abs(res) < tol) & border
        # the surface's own ripples: judge relief over 5 x 5 px, not by single noisy pixels
        fine = cv2.morphologyEx(fine.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) > 0
        take = fine & (st == 0); reason = np.where(g & (st == 0) & ~fine, 8, reason)
        take = cv2.morphologyEx(take.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(bool) & g & (st == 0)
        s = (S["X"][S["pt"][o]] - pl.o) @ pl.n; offp = abs(s) > 0.04
        if offp.any():                                                                          # spots where a point says: something else
            z = np.zeros((h, w), np.uint8); z[oy[offp & (abs(s) < 1.0)], ox[offp & (abs(s) < 1.0)]] = 1
            z = cv2.dilate(z, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) > 0; y_ = np.zeros((h, w), np.uint8); y_[oy[abs(s) < 0.02], ox[abs(s) < 0.02]] = 1
            y_ = cv2.dilate(y_, np.ones((5, 5), np.uint8)) > 0; z &= ~y_; reason[take & z] = 11; take &= ~z
        n_, lab, stt, _ = cv2.connectedComponentsWithStats(take.astype(np.uint8), connectivity=4); lp = lab[oy, ox]
        for j in range(1, n_):
            x0, y0, bw, bh = stt[j, :4]; sl = (slice(y0, y0 + bh), slice(x0, x0 + bw)); q = lab[sl] == j
            if stt[j, 4] < p["min_piece"] or (L[sl][q] > 0).mean() < 0.4:
                reason[sl][q] = 10; take[sl][q] = False; continue
            on_, of_ = (abs(s[lp == j]) < 0.03).sum(), (abs(s[lp == j]) > 0.04).sum()
            if of_ >= 3 and of_ > on_:
                reason[sl][q] = 11; take[sl][q] = False
        dup = take & (who > 0)                                                                  # two planes claim it: corner or parallel surfaces
        new = take & (who == 0); same = np.abs(T - t) < 0.02; amb = dup & ~same
        T[new] = t[new]; who[new] = k + 1; who[amb] = 255
    reason[who == 255] = 9; who[who == 255] = 0; ch = who > 0; reason[ch] = 12
    Dn, Nn, Vn = D0.copy(), N.copy(), V.copy()
    Dn[ch] = T[ch].astype(D0.dtype)
    for k, pl in enumerate(planes):
        Nn[who == k + 1] = np.clip(np.round(R.T @ pl.n * 127), -127, 127).astype(N.dtype) if N.dtype == np.int8 else (R.T @ pl.n)
    n_, lab = cv2.connectedComponents(ch.astype(np.uint8), connectivity=4)
    if n_ > 1:
        fr_ = ndi.mean(V, lab, np.arange(n_)); Vn |= ch & (fr_[lab] >= 0.5)
    rep = []
    for l in range(1, int(L.max()) + 1):
        q = L == l; m = q.sum()
        if m:
            h_ = np.bincount(reason[q], minlength=14); rep.append(R_[12] if h_[12] > 0.5 * m else R_[int(np.where(np.arange(14) == 12, -1, h_).argmax())] if h_[12] < 0.1 * m else "partly changed")
    return Dn, Nn, Vn, who, rep


def prepare(S, read, p=DEFAULT, every=1, log=print):
    """Planes and their cell maps of a recording"""
    nf = len(S["fr"]); shp = read(S["fr"][0]["name"])[0].shape; ray, d = grid(S["meta"], shp); fr = range(0, nf, every)
    Np = point_normals(S, range(0, nf, max(3, every)), read); k = S["well"] & (np.linalg.norm(Np, axis=1) > 0.5)
    planes, why = find_planes(S["X"][k], Np[k], S["C"], p)
    if not planes:
        return planes, [], [], ray, d, why
    ons = [S["well"] & (abs((S["X"] - pl.o) @ pl.n) < p["inlier"]) & (np.linalg.norm(Np, axis=1) > 0.5) & (Np @ pl.n > 0.8) for pl in planes]
    cells = [Cells(pl, S["X"][o]) for pl, o in zip(planes, ons)]
    for i in fr:
        D, N, V, L = read(S["fr"][i]["name"]); D = D.astype(np.float32); Nb = smooth_normal(D, ray); R, C = S["M"][i][:3, :3], S["M"][i][:3, 3]
        o = S["obs"][i]
        for pl, c, on in zip(planes, cells, ons):
            if on[S["pt"][o]].sum() < 5:
                continue
            yx = own_points(S, i, on, D.shape, d); t, u, v, off, nd, nn = gates(pl, C, R, ray, D, Nb, p, yx); use = nd & nn & (L > 0) & V
            use[:6] = use[-6:] = False; use[:, :6] = use[:, -6:] = False; f, m = frame_trend(u, v, off, use, yx)
            if f is None or m < 5:
                continue
            g = np.zeros_like(use); g[::2, ::2] = True; g &= nd & nn & V; a, b, ok = c.idx(u[g], v[g]); r = off[g] - f(u[g], v[g])
            # one vote per frame and cell: the cell's median relief in this frame (mean of the clipped values, cheap)
            key = a * c.shape[1] + b; key, r = key[ok], np.clip(r[ok], -0.16, 0.16); uq, inv, cnt = np.unique(key, return_inverse=True, return_counts=True)
            m_ = np.bincount(inv, r) / cnt; z = cnt >= 3; c.h[uq[z] // c.shape[1], uq[z] % c.shape[1], np.round(m_[z] * 100).astype(int) + 16] += 1
        if i % 200 == 0:
            log(f"  cells: frame {i} of {nf}")
    for pl, c, on in zip(planes, cells, ons):
        s = (S["X"] - pl.o) @ pl.n; near = S["well"] & (abs(s) > p["step_near"]) & (s < 0.25) & (s > -0.25); st = classify(S, c, on, near, p)
        if pl.kind == "wall" and (st == 0).sum() * CELL ** 2 < p["min_area"]:                  # a door leaf has its own relief and must keep it
            st[st == 0] = 7
        pl.state_counts = {CELL_WHY[k]: int((st == k).sum()) for k in range(len(CELL_WHY))}
    return planes, cells, ons, ray, d, why


def reader(work, prior="mono_prior"):
    def read(name):
        z = np.load(os.path.join(work, prior, name + ".npz")); D = z["depth"]; L = cv2.imread(os.path.join(work, "planes", name + ".png"), cv2.IMREAD_UNCHANGED)
        return D, z["normal"], z["valid"], L if L is not None and L.shape == D.shape else np.zeros(D.shape, np.uint8)
    return read


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--work", required=True); ap.add_argument("--out", default="mono_prior_planes", help="folder inside --work, or an absolute path")
    ap.add_argument("--prior", default="mono_prior", help="the priors to correct (only read)")
    ap.add_argument("--holdout", default="", help=".npy, boolean per SfM point: points that must not be used (evaluation)")
    ap.add_argument("--every", type=int, default=1, help="frame step while the planes' cell maps are filled")
    ap.add_argument("--who", default="", help="also write the changed pixels' plane numbers as PNGs here")
    for k, v in DEFAULT.items():
        ap.add_argument("--" + k, type=type(v), default=v)
    a = ap.parse_args(argv); p = {k: getattr(a, k) for k in DEFAULT}; out = os.path.join(a.work, a.out); src = os.path.join(a.work, a.prior)
    if os.path.exists(out) and os.path.samefile(out, src):
        ap.error("--out must be another folder than --prior")
    cv2.setNumThreads(2); t0 = time.time(); S = load(a.work, np.load(a.holdout) if a.holdout else None, p); read = reader(a.work, a.prior)
    planes, cells, ons, ray, d, why = prepare(S, read, p, a.every, lambda s: print(s, flush=True))
    for k, pl in enumerate(planes):
        print(f"plane {k} {pl.kind}: {pl.points} points in {pl.cells} cells, extent {pl.extent[0]:.2f} x {pl.extent[1]:.2f} m, spread {100 * pl.mad:.1f} cm, "
              f"n {pl.n.round(3)}; cells {pl.state_counts}", flush=True)
    for x in sorted(set(why)):
        print(f"{x} (x{why.count(x)})")
    os.makedirs(out, exist_ok=True); tot = {}; share, valid_new = [], []
    if a.who:
        os.makedirs(a.who, exist_ok=True)
    for i, f in enumerate(S["fr"]):
        data = read(f["name"]); Dn, Nn, Vn, who, rep = correct(S, i, data, planes, cells, ons, ray, d, p)
        np.savez_compressed(os.path.join(out, f["name"] + ".npz"), depth=Dn, normal=Nn, valid=Vn)
        if a.who:
            cv2.imwrite(os.path.join(a.who, f["name"] + ".png"), who)
        share.append(float((who > 0).mean())); valid_new.append(float((Vn & ~data[2]).mean()))
        for r in rep:
            tot[r] = tot.get(r, 0) + 1
        if i % 200 == 0:
            print(f"{i}/{len(S['fr'])} {f['name']}: {100 * share[-1]:.0f} % of pixels changed", flush=True)
    if os.path.exists(os.path.join(src, "stats.json")):
        shutil.copy(os.path.join(src, "stats.json"), out)
    json.dump(dict(parameters=p, planes=[dict(pl.describe(), cell_states=pl.state_counts) for pl in planes], dropped=sorted(set(why)), regions=tot,
                   changed=dict(zip([f["name"] for f in S["fr"]], np.round(share, 4).tolist())), changed_mean=float(np.mean(share)), made_valid_mean=float(np.mean(valid_new))),
              open(os.path.join(out, "plane_consistency.json"), "w"), indent=1)
    print(f"done: {len(planes)} planes, {100 * np.mean(share):.1f} % of pixels changed, {100 * np.mean(valid_new):.2f} % made valid, {time.time() - t0:.0f} s")
    print("plane_seg regions: " + ", ".join(f"{k} {v}" for k, v in sorted(tot.items(), key=lambda x: -x[1])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
