"""Move the walls of a finished layout.json onto the true wall surface (CPU, numpy / scipy; runs after layout.py).

Why (R-194, R-195): layout.py fits the walls to the RENDERED surface of the splat model. A plain painted wall has no texture,
so there the model's surface floats up to 8 cm inside the room; it touches the real wall only where something textured hangs
on it (a picture, a switch). On newRoom every long wall lies 2 - 11 cm too far inside, which is the whole 1.2 - 2.2 % error of
the room length (the camera scale is right). The image points that SfM triangulated from many directions do not have this
error: they are measured, not filled in. So, per wall:

  evidence A  the SfM points near the wall (track >= 4, rays spread >= --min_angle deg) above 1.2 m, over the furniture:
              the peak of their offsets; of several strong peaks behind the layout's plane the NEAREST one (a door leaf in
              its frame lies behind the wall, and moving too little is the safe error)
  evidence B  the model's own surface at exactly those cells, seen straight on (the Gaussians composited along the wall
              normal, depth where half of the light is stopped)
  recorded    the mode of all Gaussian centres near the wall (it also counts Gaussians hidden behind the surface, and
              recessed doors, so it decides nothing)

A wall moves by A only if A is strong and sharp, B agrees within --agree, and the shift is plausible; otherwise it stays where
it was, with the reason. Only the offset changes, never the angle: the textured spots are mostly one or two pictures, which
fix a position but not a direction. Corners, wall ends, lengths, dimensions and the openings' positions follow; every other key
is kept. Floor and ceiling are measured the same way and only moved with --heights 1.
The labels (semantic3d.py, mesh_labels.py) belong to the rendered surface: they keep using the layout as layout.py wrote it. With
--semantic the NUMBERS of a semantic.json (wall lengths and areas, floor area, fixture positions along their wall) are carried
over to the moved walls.

  python src/arcore3dgs/wall_refine.py --layout <gs>/layout/layout.json --ply <gs>/splat.ply --work <work_sfm> --out <new layout.json>
      [--semantic <gs>/semantic_v10/semantic.json --semantic_out <new semantic.json>]
"""
import argparse
import copy
import json
import os
import sys

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R

HALF = 0.20          # m: how far from the layout's plane a surface is looked for
CELL = 0.10          # m: cells on the wall that count points only once (texture must not decide by its density)
BAND = 0.03          # m: points this close to the mode belong to it
DEFAULT = dict(min_angle=6.0, min_len=1.0, min_cells=10, min_points=40, min_share=0.25, max_sigma=0.010, agree=0.03,
               max_shift=0.15, max_inward=0.01, outer=0.5, above=1.2, weight="points", near=True)


# ---------------------------------------------------------------- reading
PLY_T = dict(char="i1", uchar="u1", short="<i2", ushort="<u2", int="<i4", uint="<u4", float="<f4", double="<f8", int8="i1", uint8="u1",
             int16="<i2", uint16="<u2", int32="<i4", uint32="<u4", float32="<f4", float64="<f8")


def read_ply(path, names):
    """{name: float64 array} of the vertex properties `names` (those that exist). Binary little-endian files are read
    directly, without loading the columns that are not needed; anything else through plyfile (imported only then)."""
    with open(path, "rb") as f:
        if f.readline().strip() != b"ply":
            raise ValueError(f"{path}: not a PLY file")
        fmt, n, dt, first, inside = "", 0, [], None, False
        for _ in range(1000):
            ln = f.readline().decode("ascii", "replace").split()
            if not ln:
                raise ValueError(f"{path}: broken PLY header")
            if ln[0] == "format":
                fmt = ln[1]
            elif ln[0] == "element":
                inside = ln[1] == "vertex"; first = first or ln[1]
                n = int(ln[2]) if inside else n
            elif ln[0] == "property" and inside:
                dt.append((ln[-1], PLY_T.get(ln[1])))
            elif ln[0] == "end_header":
                break
        start = f.tell()
    if fmt == "binary_little_endian" and first == "vertex" and all(t for _, t in dt):
        a = np.memmap(path, np.dtype(dt), "r", start, (n,)) if n else np.zeros(0, np.dtype(dt))
        return {k: np.asarray(a[k], dtype=np.float64) for k in names if k in a.dtype.names}
    from plyfile import PlyData                               # not in CI
    v = PlyData.read(path)["vertex"]; have = {p.name for p in v.properties}
    return {k: np.asarray(v[k], dtype=np.float64) for k in names if k in have}


def load_splat(path):
    a = read_ply(path, ["x", "y", "z", "opacity"] + [f"scale_{i}" for i in range(3)] + [f"rot_{i}" for i in range(4)])
    q = np.stack([a[f"rot_{i}"] for i in (1, 2, 3, 0)], 1); bad = np.linalg.norm(q, axis=1) < 1e-9; q[bad] = [0, 0, 0, 1]
    g = dict(P=np.stack([a[k] for k in "xyz"], 1), o=1 / (1 + np.exp(-np.clip(a["opacity"], -50, 50))),
             S=np.exp(np.clip(np.stack([a[f"scale_{i}"] for i in range(3)], 1), -30, 5)), q=q)
    ok = np.isfinite(g["P"]).all(1) & np.isfinite(g["o"]) & np.isfinite(g["S"]).all(1) & np.isfinite(q).all(1)
    return {k: v[ok] for k, v in g.items()}


def load_sfm(work):
    """(X, track length, spread of the viewing rays in deg, camera centres) of an exported model. The spread tells how
    well the depth of a point is fixed: seen from one direction only, it can lie anywhere along it."""
    meta = json.load(open(os.path.join(work, "frames.json")))
    C = np.array([np.array(f["c2w"], float)[:3, 3] for f in meta["frames"]]).reshape(-1, 3)
    p = os.path.join(work, "sparse.npz")
    if not os.path.exists(p):
        return np.zeros((0, 3)), np.zeros(0, int), np.zeros(0), C
    z = np.load(p); X, cam, pt = z["X"], z["cam"], z["pt"]
    r = C[cam] - X[pt]; r /= np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-12); n = np.bincount(pt, minlength=len(X))
    m = np.stack([np.bincount(pt, r[:, i], len(X)) for i in range(3)], 1) / np.maximum(n, 1)[:, None]
    return X, n, np.degrees(np.sqrt(np.maximum(0, 1 - (m ** 2).sum(1)))), C


# ---------------------------------------------------------------- one plane
class Plane:
    """A rectangle with axes u, v in the plane and n into the room; coordinates (u, v, offset along n)"""

    def __init__(self, origin, u, v, n, Lu, Lv):
        self.o, self.E, self.Lu, self.Lv = np.asarray(origin, float), np.array([u, v, n], float), float(Lu), float(Lv)

    def local(self, P):
        return (P - self.o) @ self.E.T


def wall_plane(w, floor_y, top_y):
    p0, p1 = np.array(w["p0"], float), np.array(w["p1"], float); L = float(np.linalg.norm(p1 - p0)); n = np.array(w["normal"], float)
    n = n / np.linalg.norm(n); d = (p1 - p0) / L if L > 1e-6 else np.array([-n[1], n[0]])
    return Plane([p0[0], floor_y, p0[1]], [d[0], 0, d[1]], [0, 1, 0], [n[0], 0, n[1]], L, top_y - floor_y)


def peaks(off, cell, weight="cells", half=HALF, bw=0.01, least=0.3):
    """[(offset, height relative to the highest)] of the peaks of the offsets, outermost (most negative) first. weight "cells":
    every cell counts once per bin, so a densely textured patch does not outvote the rest; "points": every point counts."""
    b = np.floor((off + half) / bw).astype(int); nb = int(round(2 * half / bw)); ok = (b >= 0) & (b < nb)
    if not ok.any():
        return []
    k = np.unique(cell[ok].astype(np.int64) * nb + b[ok]) % nb if weight == "cells" else b[ok]
    h = np.convolve(np.convolve(np.bincount(k, minlength=nb), np.ones(3), "same"), np.ones(3), "same")
    return [(-half + (i + 0.5) * bw, float(h[i] / h.max())) for i in range(nb)
            if h[i] >= least * h.max() and h[i] == h[max(0, i - 2):i + 3].max() and (i == 0 or h[i] > h[i - 1])]


def pick(pk, outer, near, max_inward):
    """which of the peaks is the wall: the outermost strong one, or (near) the innermost strong one that is not in front of
    the layout's plane"""
    strong = [x for x, h in pk if h >= outer]
    behind = [x for x in strong if x <= max_inward]
    return (behind[-1] if behind else strong[0]) if near else strong[0]


def ortho_depth(g, pl, uv, half=0.25):
    """Depth (offset along the normal) of the model's surface at plane positions uv (M, 2), looked at straight from the room:
    the Gaussians within +-half of the plane, composited front to back; NaN where they stop less than 80 % of the light.
    Where half of the light is stopped, not the mean: a haze in front of a wall does not pull it."""
    out = np.full(len(uv), np.nan)
    if not len(uv):
        return out
    X = pl.local(g["P"]); lo, hi = uv.min(0) - 0.3, uv.max(0) + 0.3
    k = np.where((np.abs(X[:, 2]) < half) & (g["o"] > 0.02) & (X[:, 0] > lo[0]) & (X[:, 0] < hi[0]) & (X[:, 1] > lo[1]) & (X[:, 1] < hi[1]))[0]
    if not len(k):
        return out
    X = X[k]; A = np.einsum("ij,njk->nik", pl.E, R.from_quat(g["q"][k]).as_matrix()) * np.minimum(g["S"][k], 0.1)[:, None, :]
    C = A @ A.transpose(0, 2, 1); a, b, c = C[:, 0, 0] + 1e-8, C[:, 0, 1], C[:, 1, 1] + 1e-8; det = np.maximum(a * c - b * b, 1e-14)
    near = cKDTree(uv).query_ball_point(X[:, :2], 3 * np.sqrt(np.maximum(a, c)), return_sorted=False)
    m = np.array([len(x) for x in near]); i = np.repeat(np.arange(len(k)), m)
    if not len(i):
        return out
    ray = np.concatenate([np.asarray(x, int) for x in near if len(x)]); D = uv[ray] - X[i, :2]
    s, t = (c[i] * D[:, 0] - b[i] * D[:, 1]) / det[i], (a[i] * D[:, 1] - b[i] * D[:, 0]) / det[i]; q = D[:, 0] * s + D[:, 1] * t; f = q < 9
    i, ray, s, t, al = i[f], ray[f], s[f], t[f], (g["o"][k][i[f]] * np.exp(-0.5 * q[f]))
    z = X[i, 2] + np.clip(C[i, 2, 0] * s + C[i, 2, 1] * t, -0.1, 0.1); o = np.lexsort((-z, ray)); al, z, ray = al[o], z[o], ray[o]
    cut = np.flatnonzero(np.r_[True, np.diff(ray) > 0, True]) if len(ray) else np.zeros(1, int)
    for x, y in zip(cut[:-1], cut[1:]):
        T = np.cumprod(1 - np.minimum(al[x:y], 0.9999))
        if T[-1] < 0.2:
            out[ray[x]] = z[x + int(np.argmax(T <= 0.5))]
    return out


def measure(pl, X, g, outer=0.5, weight="cells", near=False, max_inward=0.01, margin=0.1, vlo=0.3, vhi=0.15, skip=()):
    """Evidence for one plane. X: well triangulated SfM points. skip: (u0, u1, v0, v1) rectangles (openings) left out."""
    def inside(q, half):
        k = (q[:, 0] > margin) & (q[:, 0] < pl.Lu - margin) & (q[:, 1] > vlo) & (q[:, 1] < pl.Lv - vhi) & (np.abs(q[:, 2]) < half)
        for u0, u1, v0, v1 in skip:
            k &= ~((q[:, 0] > u0) & (q[:, 0] < u1) & (q[:, 1] > v0) & (q[:, 1] < v1))
        return k
    out = dict(sfm_points_near=0, sfm_points=0, sfm_cells=0)
    if len(g["P"]):
        G = pl.local(g["P"][g["o"] > 0.5]); G = G[inside(G, HALF)]
        if len(G) >= 100:
            h, e = np.histogram(G[:, 2], bins=int(2 * HALF / 0.01), range=(-HALF, HALF)); m = e[int(np.argmax(np.convolve(h, np.ones(3), "same")))] + 0.005
            out.update(gauss_mode=float(np.median(G[np.abs(G[:, 2] - m) < BAND, 2])), gauss_points=int(len(G)))
    q = pl.local(X) if len(X) else np.zeros((0, 3)); q = q[inside(q, HALF)]; out["sfm_points_near"] = int(len(q))
    if len(q) < 10:
        return out
    cell = np.floor(q[:, 0] / CELL).astype(np.int64) * 10000 + np.floor(q[:, 1] / CELL).astype(np.int64)
    pk = peaks(q[:, 2], cell, weight); mode = pick(pk, outer, near, max_inward); k = np.abs(q[:, 2] - mode) < BAND
    for _ in range(3):                                        # centre the band on its own median
        c = np.median(q[k, 2]); k = np.abs(q[:, 2] - c) < BAND
        if k.sum() < 5:
            return out
    ids, inv = np.unique(cell[k], return_inverse=True); med = np.array([np.median(q[k][inv == j, 2]) for j in range(len(ids))])
    x = float(np.median(med)); rng = np.random.default_rng(0)
    bl = np.unique((ids // 10000 // 3) * 10000 + (ids % 10000) // 3, return_inverse=True)[1]         # 30 cm blocks: neighbours share errors
    rows = [np.where(bl == j)[0] for j in range(bl.max() + 1)]
    bs = [np.median(med[np.concatenate([rows[j] for j in rng.integers(0, len(rows), len(rows))])]) for _ in range(200)]
    share = len(ids) / max(1, len(np.unique(cell)))
    out.update(sfm_mode=x, sfm_peaks=[[round(float(x), 3), round(h, 2)] for x, h in pk], sfm_points=int(k.sum()), sfm_cells=int(len(ids)), sfm_blocks=int(len(rows)), sfm_share=float(share),
               sfm_sigma=float(max(np.std(bs), 1.2533 * 1.4826 * np.median(np.abs(med - x)) / np.sqrt(len(ids)))),
               sfm_u=[float(q[k, 0].min()), float(q[k, 0].max())], sfm_u_mean=float(q[k, 0].mean()))
    if len(g["P"]):                                           # the model's surface at the very cells the SfM points lie on
        uv = np.array([np.median(q[k][inv == j, :2], axis=0) for j in range(len(ids))]); d = ortho_depth(g, pl, uv); s = np.isfinite(d)
        if s.sum() >= 3:
            out.update(surface=float(np.median(d[s])), surface_cells=int(s.sum()))
    return out


def decide(e, p, cams_d=None, length=None):
    """(shift, reason it stays or ""). cams_d: distances (along the normal) of the cameras in front of this wall."""
    if length is not None and length < p["min_len"]:
        return 0.0, f"short wall ({length:.2f} m)"
    if e.get("sfm_points", 0) < p["min_points"] or e.get("sfm_cells", 0) < p["min_cells"]:
        return 0.0, f"weak evidence: {e.get('sfm_points', 0)} well triangulated points in {e.get('sfm_cells', 0)} cells"
    if e["sfm_share"] < p["min_share"]:
        return 0.0, f"no clear surface: only {100 * e['sfm_share']:.0f} % of the textured cells lie on it"
    if e["sfm_sigma"] > p["max_sigma"]:
        return 0.0, f"uncertain: +-{100 * e['sfm_sigma']:.1f} cm"
    if e.get("surface") is None:
        return 0.0, "the model has no closed surface there to check the points against"
    if abs(e["surface"] - e["sfm_mode"]) > p["agree"]:
        return 0.0, f"sources disagree: points {100 * e['sfm_mode']:+.1f} cm, model surface {100 * e['surface']:+.1f} cm"
    s = e["sfm_mode"]
    if abs(s) > p["max_shift"]:
        return 0.0, f"implausible shift {100 * s:+.1f} cm"
    if s > p["max_inward"]:
        return 0.0, f"the evidence lies {100 * s:.1f} cm inside the room: something in front of the wall"
    if cams_d is not None and len(cams_d) and s > 0 and ((cams_d > 0) & (cams_d < s)).any():
        return 0.0, "the wall would pass a camera"
    return float(s), ""


# ---------------------------------------------------------------- the layout as a whole
def _cross(p, d, q, e):
    """parameter along p + t d where it meets q + s e, or None (parallel)"""
    den = d[0] * e[1] - d[1] * e[0]
    return None if abs(den) < 1e-6 else ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den


def move_walls(lay, shift, tol=2e-3):
    """A copy of the layout with every wall k moved by shift[k] along its normal, and what depends on it: corners, ends,
    lengths, dimensions, openings' positions. Wall ends that met in a corner meet again; free ends move with their wall.
    Returns (layout, list of walls that turned inside out: the shifts are not usable for them)"""
    new = copy.deepcopy(lay); W = lay["walls"]; p0 = [np.array(w["p0"], float) for w in W]; p1 = [np.array(w["p1"], float) for w in W]
    n, d, L = [], [], []
    for a, b, w in zip(p0, p1, W):
        x = np.array(w["normal"], float); x = x / np.linalg.norm(x); ln = float(np.linalg.norm(b - a))
        n.append(x); L.append(ln); d.append((b - a) / ln if ln > 1e-6 else np.array([-x[1], x[0]]))
    q0 = [a + s * x for a, s, x in zip(p0, shift, n)]; e0 = [a.copy() for a in q0]; e1 = [b + s * x for b, s, x in zip(p1, shift, n)]
    for c, cn in zip(lay.get("corners", []), new.get("corners", [])):
        i, j = c["walls"]; X = np.array(c["xz"], float)
        if shift[i] == 0 and shift[j] == 0:
            continue
        t = _cross(q0[i], d[i], q0[j], d[j])
        if t is None:
            continue
        Y = q0[i] + t * d[i]; cn["xz"] = Y.tolist()
        if c.get("inferred"):
            continue
        for k in (i, j):
            if np.linalg.norm(p0[k] - X) < tol and (np.linalg.norm(p0[k] - X) <= np.linalg.norm(p1[k] - X)):
                e0[k] = Y
            elif np.linalg.norm(p1[k] - X) < tol:
                e1[k] = Y
    flipped = [k for k in range(len(W)) if (e1[k] - e0[k]) @ d[k] < min(0.0, (p1[k] - p0[k]) @ d[k]) - 1e-9]
    for k, w in enumerate(new["walls"]):
        if np.array_equal(e0[k], p0[k]) and np.array_equal(e1[k], p1[k]):
            continue
        w["p0"], w["p1"] = e0[k].tolist(), e1[k].tolist(); w["length"] = float(np.linalg.norm(e1[k] - e0[k]))
        for op in w.get("openings", []):                      # the opening stays where it is in the room
            op["along"] = round(float(op["along"] + (q0[k] - e0[k]) @ d[k]), 3)
    for c, cn in zip(lay.get("corners", []), new.get("corners", [])):          # how far the surfaces stop short of an inferred corner
        if c.get("inferred") and "gap" in c:
            def short(X, a, b):
                g = 0.0
                for k in c["walls"]:
                    lk = float((b[k] - a[k]) @ d[k]); t = float((np.array(X, float) - a[k]) @ d[k]); g = max(g, -t, t - lk)
                return g
            cn["gap"] = round(max(0.0, float(c["gap"] + short(cn["xz"], e0, e1) - short(c["xz"], p0, p1))), 2)
    for m, mn in zip(lay.get("dimensions", []), new.get("dimensions", [])):    # both planes keep their direction: the distance changes by the shifts
        i, j = m["walls"]
        if shift[i] or shift[j]:
            mn["distance"] = float(m["distance"] - shift[i] + shift[j] * float(n[i] @ n[j]))
    return new, flipped


def refine(lay, g, sfm, params=None, heights=False):
    """(new layout, report). g: load_splat(); sfm: load_sfm()."""
    p = dict(DEFAULT, **(params or {})); X, nt, ang, C = sfm; X = X[(nt >= 4) & (ang >= p["min_angle"])] if len(X) else X
    fy, ce, H = lay.get("floor_y"), lay.get("ceiling_y"), lay.get("height"); fin = lambda v: v is not None and np.isfinite(v)      # noqa: E731
    fy = float(fy) if fin(fy) else (float(np.median(C[:, 1]) - 1.4) if len(C) else 0.0)
    top = fy + float(H) if fin(H) and H > 1 else fy + 2.4
    rep, shift = [], []
    for k, w in enumerate(lay["walls"]):
        pl = wall_plane(w, fy, top); c = pl.local(C) if len(C) else np.zeros((0, 3)); c = c[(c[:, 0] > 0) & (c[:, 0] < pl.Lu), 2]
        skip = [(o["along"] - o["width"] / 2 - 0.1, o["along"] + o["width"] / 2 + 0.1, o["bottom"] - 0.1, o["top"] + 0.1) for o in w.get("openings", [])]
        e = measure(pl, X, g, outer=p["outer"], weight=p["weight"], near=p["near"], max_inward=p["max_inward"], vlo=min(p["above"], 0.5 * pl.Lv), skip=skip); s, why = decide(e, p, c, w["length"])
        if not why and "sfm_mode" in e and len(c) >= 10 and 0.2 < (c > 0).mean() < 0.8:
            s, why = 0.0, "cameras on both sides of it: no room boundary"
        shift.append(s); rep.append(dict(id=w.get("id", k), shift=round(s, 4), moved=not why, reason=why, **e))
    while True:                                               # a wall that would turn inside out: undo the largest shift around it
        new, flipped = move_walls(lay, shift)
        if not flipped:
            break
        near = {f for f in flipped} | {x for c in lay.get("corners", []) for x in c["walls"] if set(c["walls"]) & set(flipped)}
        k = max(near, key=lambda x: abs(shift[x]))
        if shift[k] == 0:
            new, shift = copy.deepcopy(lay), [0.0] * len(shift); break
        rep[k].update(shift=0.0, moved=False, reason=f"moving it by {100 * shift[k]:+.1f} cm would turn wall {flipped[0]} inside out"); shift[k] = 0.0
    res = dict(method="SfM points, checked against the model's surface at the same places; offset only", parameters=p, walls=rep,
               moved=int(sum(r["moved"] for r in rep)), heights=[])
    if len(C) and fin(lay.get("floor_y")):
        lo, hi = C[:, [0, 2]].min(0) - 1.5, C[:, [0, 2]].max(0) + 1.5
        for nm, y, n_ in (("floor", lay["floor_y"], 1.0), ("ceiling", ce, -1.0)):
            if not fin(y) or (nm == "ceiling" and lay.get("open_top")):
                continue
            pl = Plane([lo[0], y, lo[1]], [1, 0, 0], [0, 0, 1], [0, n_, 0], hi[0] - lo[0], hi[1] - lo[1])
            e = measure(pl, X, g, outer=p["outer"], weight=p["weight"], near=p["near"], max_inward=p["max_inward"], margin=0.0, vlo=0.0, vhi=0.0); s, why = decide(e, p)
            if not heights and not why:
                why = "measured only (--heights 0)"
            res["heights"].append(dict(plane=nm, shift=round(s, 4), moved=bool(heights and not why), reason=why, **e))
            if heights and not why:
                new["floor_y" if nm == "floor" else "ceiling_y"] = float(y + n_ * s)
        if any(h["moved"] for h in res["heights"]) and fin(new.get("ceiling_y")):
            new["height"] = float(new["ceiling_y"] - new["floor_y"])
    new["wall_refine"] = res
    return new, res


def move_semantic(sem, lay, new, centre):
    """A copy of semantic.json with its numbers on the moved walls: wall lengths and areas, floor area, fixtures' distance along
    and to their wall. Positions, labels and verdicts stay. centre: mean camera (x, z), the order of the outline's corners."""
    out = copy.deepcopy(sem); unit = lambda w: (np.array(w["p1"]) - w["p0"]) / max(np.linalg.norm(np.array(w["p1"]) - w["p0"]), 1e-9)      # noqa: E731
    mv = []
    for a, b in zip(lay["walls"], new["walls"]):
        d = unit(a); n = np.array(a["normal"], float); n /= np.linalg.norm(n); s = np.array(b["p0"], float) - a["p0"]; mv.append((float(s @ d), float(s @ n)))
    for f in out.get("fixtures", []):
        k = f.get("wall")
        if k is None or k >= len(mv):
            continue
        da, dn = mv[k]
        if f.get("along_wall") is not None:
            f["along_wall"] = round(f["along_wall"] - da, 3)
        if f.get("source") == "wall gap (layout)":            # a hole in the wall lies in the wall
            n = np.array(lay["walls"][k]["normal"], float); n /= np.linalg.norm(n); f["position"][0] = round(f["position"][0] + dn * n[0], 3); f["position"][2] = round(f["position"][2] + dn * n[1], 3)
        elif f.get("into_room") is not None:
            f["into_room"] = round(f["into_room"] - dn, 3)
            if f.get("dist_to_wall") is not None:
                f["dist_to_wall"] = round(abs(f["into_room"]), 3)
    for w in out.get("walls", []):
        if w.get("id") is not None and w["id"] < len(new["walls"]) and new["walls"][w["id"]] != lay["walls"][w["id"]]:
            w["length"] = round(new["walls"][w["id"]]["length"], 3)
            if w.get("height") is not None and w.get("gross_area") is not None:
                w["gross_area"] = round(new["walls"][w["id"]]["length"] * w["height"], 2)
                w["net_area"] = round(w["gross_area"] - (w.get("openings_area") or 0.0), 2)
    c = sorted([x["xz"] for x in new.get("corners", [])], key=lambda q: np.arctan2(q[1] - centre[1], q[0] - centre[0]))
    if sem.get("floor_area") is not None and len(c) >= 3:
        x, y = np.array(c).T; out["floor_area"] = round(float(0.5 * abs(x @ np.roll(y, 1) - y @ np.roll(x, 1))), 2)
    out["walls_refined"] = True
    return out


def show(lay, new, res):
    for r, w, v in zip(res["walls"], lay["walls"], new["walls"]):
        f = lambda k: f"{100 * r[k]:+.1f}" if r.get(k) is not None else "-"      # noqa: E731
        print(f"wall {r['id']}: {w['length']:.2f} -> {v['length']:.2f} m, {'moved ' + format(100 * r['shift'], '+.1f') + ' cm' if r['moved'] else 'stays'}"
              f" (SfM points {f('sfm_mode')} +- {100 * r.get('sfm_sigma', float('nan')):.1f} cm, {r['sfm_points']} points / {r['sfm_cells']} cells; "
              f"model surface there {f('surface')}; Gaussian centres {f('gauss_mode')}){'; ' + r['reason'] if r['reason'] else ''}")
    for a, b in zip(lay.get("dimensions", []), new.get("dimensions", [])):
        print(f"walls {a['walls'][0]} <-> {a['walls'][1]}: {a['distance']:.3f} -> {b['distance']:.3f} m")
    for h in res["heights"]:
        print(f"{h['plane']}: evidence {100 * h.get('sfm_mode', float('nan')):+.1f} cm, surface {100 * (h.get('surface') or float('nan')):+.1f}; {'moved' if h['moved'] else h['reason']}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--layout", required=True); ap.add_argument("--ply", required=True); ap.add_argument("--work", required=True)
    ap.add_argument("--out", required=True, help="the new layout.json (another path: the original is never overwritten)")
    ap.add_argument("--heights", type=int, default=0)
    ap.add_argument("--semantic", default=""); ap.add_argument("--semantic_out", default="")
    num = [k for k, v in DEFAULT.items() if type(v) in (int, float)]
    for k in num:
        ap.add_argument("--" + k, type=type(DEFAULT[k]), default=DEFAULT[k])
    a = ap.parse_args(argv)
    if os.path.abspath(a.out) == os.path.abspath(a.layout):
        ap.error("--out must be another file than --layout")
    if bool(a.semantic) != bool(a.semantic_out) or (a.semantic and os.path.abspath(a.semantic) == os.path.abspath(a.semantic_out)):
        ap.error("--semantic needs --semantic_out, another file")
    lay = json.load(open(a.layout)); sfm = load_sfm(a.work)
    new, res = refine(lay, load_splat(a.ply), sfm, {k: getattr(a, k) for k in num}, bool(a.heights))
    show(lay, new, res)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w") as f:
        json.dump(new, f, indent=1)
    if a.semantic:
        sem = json.load(open(a.semantic)); ms = move_semantic(sem, lay, new, sfm[3][:, [0, 2]].mean(0))
        os.makedirs(os.path.dirname(os.path.abspath(a.semantic_out)), exist_ok=True)
        with open(a.semantic_out, "w") as f:
            json.dump(ms, f, indent=1)
        print(f"floor area {sem.get('floor_area')} -> {ms.get('floor_area')} m2 -> {a.semantic_out}")
    print(f"{res['moved']} of {len(lay['walls'])} walls moved -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
