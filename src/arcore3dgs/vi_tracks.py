"""Image measurements for vi_path.py: the database's verified matches, and KLT point tracks through every video frame predicted with
the gyro. Both are filtered against the gyroscope's rotation (2-point RANSAC per image pair with the rotation fixed) and against
points that stay on the same pixel while the phone turns."""
import os
import sqlite3

import cv2
import numpy as np
import scipy.sparse as sp

PAIR = 2147483647


def ro(db):
    p = os.path.abspath(db).replace(os.sep, "/")
    return sqlite3.connect(f"file:{p}?mode=ro&immutable=1", uri=True)


def load_matches(db, index, min_rows=12, max_rows=300, seed=0):
    """[(i, j, matches [M,2])], {i: keypoints} for the images in index (name without extension -> keyframe number)"""
    c = ro(db)
    nm = {i: os.path.splitext(n)[0] for i, n in c.execute("select image_id, name from images")}
    rng = np.random.default_rng(seed)
    pairs, need = [], set()
    for pid, r, d in c.execute("select pair_id, rows, data from two_view_geometries where rows >= ? order by pair_id", (min_rows,)):
        j = pid % PAIR
        i = (pid - j) // PAIR
        if nm.get(i) not in index or nm.get(j) not in index:
            continue
        m = np.frombuffer(d, np.uint32).reshape(r, 2).astype(np.int32)
        if r > max_rows:                                            # enough for a pair; keeps memory and time bounded
            m = m[np.sort(rng.choice(r, max_rows, replace=False))]
        pairs.append((index[nm[i]], index[nm[j]], m))
        need |= {i, j}
    kp = {}
    for i, r, k, d in c.execute("select image_id, rows, cols, data from keypoints"):
        if i in need and r:
            kp[index[nm[i]]] = np.frombuffer(d, np.float32).reshape(r, k)[:, :2].copy()
    c.close()
    return pairs, kp


def build_tracks(pairs, kp):
    """union of matches into tracks; a track with two keypoints in one image loses both. -> track id, keyframe, uv"""
    if not pairs:
        return np.zeros(0, int), np.zeros(0, int), np.zeros((0, 2))
    ks = np.array(sorted(kp))
    st = np.r_[0, np.cumsum([len(kp[k]) for k in ks])]
    off = dict(zip(ks.tolist(), st[:-1].tolist()))
    e1 = np.concatenate([off[a] + m[:, 0] for a, b, m in pairs])
    e2 = np.concatenate([off[b] + m[:, 1] for a, b, m in pairs])
    ids, inv = np.unique(np.r_[e1, e2], return_inverse=True)
    n = len(ids)
    g = sp.coo_matrix((np.ones(len(e1)), (inv[:len(e1)], inv[len(e1):])), shape=(n, n))
    _, lab = sp.csgraph.connected_components(g, directed=False)
    pos = np.searchsorted(st, ids, side="right") - 1
    kf = ks[pos]
    uv = np.empty((n, 2))
    for q in np.unique(pos):
        s = pos == q
        uv[s] = kp[int(ks[q])][ids[s] - st[q]]
    _, iv, cnt = np.unique(lab.astype(np.int64) * 1000003 + kf, return_inverse=True, return_counts=True)
    ok = cnt[iv] == 1
    lab, kf, uv = lab[ok], kf[ok], uv[ok]
    ok = np.bincount(lab)[lab] >= 2
    lab, kf, uv = lab[ok], kf[ok], uv[ok]
    return np.unique(lab, return_inverse=True)[1], kf, uv


def ransac_direction(n, thr, rng, iters=120):
    """n: [M,3] cross products of matched world rays; the translation direction most of them are orthogonal to -> inlier mask"""
    M = len(n)
    i = rng.integers(0, M, iters)
    j = (i + 1 + rng.integers(0, M - 1, iters)) % M
    t = np.cross(n[i], n[j])
    le = np.linalg.norm(t, axis=1)
    t = t[le > 1e-12] / le[le > 1e-12, None]
    if not len(t):
        return np.linalg.norm(n, axis=1) < thr
    s = n if M <= 150 else n[rng.choice(M, 150, replace=False)]
    best = t[np.argmax((np.abs(s @ t.T) < thr).sum(0))]
    return np.abs(n @ best) < thr


def filter_pairs(pairs, kp, rays, t, f_px, thr_px=4.0, thr_px_s=1.0, static_px=1.5, turn_px=8.0, min_inl=10, min_ratio=0.5, seed=0):
    """rays(k, uv) -> world rays. Pairs whose matches do not fit one translation under the gyro's rotation are dropped."""
    rng = np.random.default_rng(seed)
    out, st = [], dict(pairs=len(pairs), static=0)
    for i, j, m in pairs:
        a, b = kp[i][m[:, 0]].astype(float), kp[j][m[:, 1]].astype(float)
        da, db = rays(i, a), rays(j, b)
        dt = abs(t[i] - t[j])
        if dt < 15:
            s = (np.linalg.norm(a - b, axis=1) < static_px) & (f_px * np.linalg.norm(da - db, axis=1) > turn_px)
            st["static"] += int(s.sum())
            m, da, db = m[~s], da[~s], db[~s]
        if len(m) < min_inl:
            continue
        g = ransac_direction(np.cross(da, db), (thr_px + thr_px_s * min(dt, 30)) / f_px, rng)
        if g.sum() >= min_inl and g.mean() >= min_ratio:
            out.append((i, j, m[g]))
    st["kept"] = len(out)
    return out, st


def klt_tracks(video, vidx, rel_rot, K, cache=None, scale=0.5, per_frame=350, max_life=120):
    """KLT through every video frame. vidx: video index of each keyframe; rel_rot(v0, v1): rotation X_v0 = R X_v1 (OpenCV
    camera axes) from the gyro. -> track id, keyframe, uv (COLMAP pixels)"""
    if cache and os.path.exists(cache):
        z = np.load(cache)
        return z["tid"], z["kf"], z["uv"].astype(np.float64)
    kf = {int(v): k for k, v in enumerate(vidx)}
    Ks = np.diag([scale, scale, 1.0]) @ K
    Ki = np.linalg.inv(Ks)
    clahe = cv2.createCLAHE(3.0, (8, 8))
    lk = dict(winSize=(21, 21), maxLevel=3, criteria=(3, 30, 0.01), flags=cv2.OPTFLOW_USE_INITIAL_FLOW)
    cur, tid, born = np.zeros((0, 1, 2), np.float32), np.zeros(0, int), np.zeros(0, int)
    obs, nt, prev = [], 0, None
    cap = cv2.VideoCapture(video)

    def warp(p, M):
        q = np.c_[p[:, 0], np.ones(len(p))] @ M.T
        return np.array(q[:, :2] / q[:, 2:], np.float32, order="C").reshape(-1, 1, 2).copy(order="C")

    for v in range(max(kf) + 1):
        if v < min(kf):
            if not cap.grab():
                break
            continue
        ok, im = cap.read()
        if not ok:
            break
        g = clahe.apply(cv2.resize(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA))
        if prev is not None and len(cur):
            M = Ks @ rel_rot(v - 1, v).T @ Ki
            nx, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, cur, warp(cur, M), **lk)
            bk, st2, _ = cv2.calcOpticalFlowPyrLK(g, prev, nx, warp(nx, np.linalg.inv(M)), **lk)
            x, y = nx[:, 0, 0], nx[:, 0, 1]
            keep = ((st.ravel() == 1) & (st2.ravel() == 1) & (np.linalg.norm(bk - cur, axis=2).ravel() < 0.7) & (x >= 2) & (y >= 2)
                    & (x < g.shape[1] - 3) & (y < g.shape[0] - 3) & (v - born <= max_life))
            cur, tid, born = nx[keep], tid[keep], born[keep]
        if v in kf:
            if len(tid):
                obs.append(np.c_[tid, np.full(len(tid), kf[v]), cur[:, 0] / scale + 0.5 / scale])
            room = per_frame - len(cur)
            if room > 20:
                mask = np.full(g.shape, 255, np.uint8)
                for x, y in cur[:, 0]:
                    cv2.circle(mask, (int(x), int(y)), 12, 0, -1)
                p = cv2.goodFeaturesToTrack(g, room, 0.001, 12, mask=mask)
                if p is not None:
                    p = p.astype(np.float32)
                    cv2.cornerSubPix(g, p, (5, 5), (-1, -1), (3, 20, 0.03))
                    ids = np.arange(nt, nt + len(p))
                    nt += len(p)
                    obs.append(np.c_[ids, np.full(len(p), kf[v]), p[:, 0] / scale + 0.5 / scale])
                    cur, tid, born = np.concatenate([cur, p]), np.r_[tid, ids], np.r_[born, np.full(len(p), v)]
        prev = g
    cap.release()
    A = np.concatenate(obs) if obs else np.zeros((0, 4))
    if len(A):
        A = A[np.bincount(A[:, 0].astype(int))[A[:, 0].astype(int)] >= 2]
    out = A[:, 0].astype(np.int32), A[:, 1].astype(np.int32), A[:, 2:].astype(np.float64)
    if cache:
        np.savez_compressed(cache, tid=out[0], kf=out[1], uv=out[2].astype(np.float32))
    return out


def filter_klt(tid, kf, uv, rays, f_px, thr_px=3.2, static_px=1.5, turn_px=8.0, seed=0):
    """tracks are cut at a step that stays on the pixel while the phone turns, or that contradicts its neighbours"""
    if not len(tid):
        return tid, kf, uv
    rng = np.random.default_rng(seed)
    o = np.lexsort((kf, tid))
    tid, kf, uv = tid[o], kf[o], uv[o]
    d = rays(kf, uv)
    bad = np.zeros(len(tid), bool)
    x = np.where(tid[1:] == tid[:-1])[0]
    s = (np.linalg.norm(uv[x + 1] - uv[x], axis=1) < static_px) & (f_px * np.linalg.norm(d[x + 1] - d[x], axis=1) > turn_px)
    bad[x[s] + 1] = True
    key = kf[x].astype(np.int64) * 1000003 + kf[x + 1]
    oo = np.argsort(key, kind="stable")
    cut = np.r_[0, np.flatnonzero(np.diff(key[oo])) + 1, len(oo)]
    for a, b in zip(cut[:-1], cut[1:]):
        m = x[oo[a:b]]
        m = m[~bad[m + 1]]
        if len(m) < 8:
            bad[m + 1] = True
            continue
        g = ransac_direction(np.cross(d[m], d[m + 1]), thr_px / f_px, rng, 60)
        if g.mean() >= 0.4:
            bad[m[~g] + 1] = True
        else:
            bad[m + 1] = True
    seg = np.cumsum(np.r_[True, tid[1:] != tid[:-1]] | bad) - 1
    k = np.bincount(seg)[seg] >= 2
    return np.unique(seg[k], return_inverse=True)[1], kf[k], uv[k]


def thin(tid, kf, uv, sig, N, cap=120):
    """about `cap` observations per keyframe: long tracks first, a track stays when at least half of its frames still need it"""
    n = np.bincount(tid)
    o = np.lexsort((kf, tid))
    tid, kf, uv, sig = tid[o], kf[o], uv[o], sig[o]
    st = np.r_[0, np.cumsum(n)]
    have = np.zeros(N, int)
    keep = np.zeros(len(n), bool)
    score = n + np.random.default_rng(0).random(len(n))
    for t in np.argsort(-score):
        f = kf[st[t]:st[t + 1]]
        if len(f) and (have[f] < cap).sum() * 2 >= len(f):
            keep[t] = True
            have[f] += 1
    k = keep[tid]
    return np.unique(tid[k], return_inverse=True)[1], kf[k], uv[k], sig[k]
