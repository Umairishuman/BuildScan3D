"""Start values for vi_path.py: camera / gyro calibration from image pairs, rotations from the gyro, global positions without the
accelerometer, and the scale and position of every visually connected component from the accelerometer."""
import numpy as np
import scipy.sparse as sp
from scipy.optimize import least_squares
from scipy.sparse.linalg import splu
from scipy.spatial.transform import Rotation as Rot

from vi_ba import Exp, F, G, undistort


class Gyro:
    """orientation integrated once; a bias enters to first order, so any pair of times is a lookup"""

    def __init__(self, imu, t0, t1, rate=200.0):
        self.tt = np.arange(t0, t1 + 1.5 / rate, 1 / rate)
        self.rate = rate
        w = imu.gyro(self.tt[:-1] + 0.5 / rate) / rate
        q = Rot.from_rotvec(w).as_quat()
        Q = np.zeros((len(self.tt), 4))
        x, y, z, s = 0.0, 0.0, 0.0, 1.0
        Q[0] = x, y, z, s
        for k in range(len(q)):
            a, b, c, d = q[k]
            x, y, z, s = s * a + x * d + y * c - z * b, s * b - x * c + y * d + z * a, s * c + x * b - y * a + z * d, s * d - x * a - y * b - z * c
            Q[k + 1] = x, y, z, s
        self.Q = Rot.from_quat(Q)
        self.S = np.cumsum(np.concatenate([np.zeros((1, 3, 3)), self.Q[:-1].as_matrix() / rate]), 0)

    def idx(self, t):
        return np.clip(np.round((np.asarray(t) - self.tt[0]) * self.rate).astype(int), 0, len(self.tt) - 1)

    def rel(self, a, b, bg):
        """Q_a^T Q_b (IMU axes) with the gyro bias bg removed"""
        i, j = self.idx(a), self.idx(b)
        corr = Rot.from_rotvec(-np.einsum("nij,j->ni", self.S[j] - self.S[i], bg))
        return (self.Q[i].inv() * corr * self.Q[j]).as_matrix()

    def at(self, t, bg):
        i = self.idx(t)
        return (Rot.from_rotvec(-np.einsum("nij,j->ni", self.S[i], bg)) * self.Q[i]).as_matrix()


def eigen_residual(n, pair, np_, f, iters=4, c=2.0):
    """n: [M,3] cross products, pair: their pair number; the best common direction per pair (robust) and the residuals in px"""
    w = np.ones(len(n))
    for _ in range(iters):
        A = np.zeros((np_, 3, 3))
        np.add.at(A, pair, n[:, :, None] * n[:, None, :] * w[:, None, None])
        t = np.linalg.eigh(A)[1][:, :, 0]
        r = np.einsum("ij,ij->i", n, t[pair]) * f
        w = 1 / (1 + (r / c) ** 2) ** 2
    return r


def sample_pairs(pairs, kp, t, lo, hi, n_pairs, n_m, rng, min_m=20):
    c = [k for k, (i, j, m) in enumerate(pairs) if lo <= abs(t[i] - t[j]) < hi and len(m) >= min_m]
    if len(c) > n_pairs:                                             # spread over the recording, not where matches are many
        b = np.array([int((t[pairs[k][0]] - t[0]) // 10) * 1000 + int((t[pairs[k][1]] - t[0]) // 10) for k in c])
        p = 1.0 / np.unique(b, return_inverse=True, return_counts=True)[2][np.unique(b, return_inverse=True)[1]]
        c = list(rng.choice(c, n_pairs, replace=False, p=p / p.sum()))
    I, J, UA, UB, P = [], [], [], [], []
    for q, k in enumerate(c):
        i, j, m = pairs[k]
        m = m[rng.choice(len(m), min(n_m, len(m)), replace=False)]
        I.append(np.full(len(m), i)); J.append(np.full(len(m), j)); P.append(np.full(len(m), q))
        UA.append(kp[i][m[:, 0]]); UB.append(kp[j][m[:, 1]])
    if not c:
        return None
    return (np.concatenate(I), np.concatenate(J), np.concatenate(UA).astype(float), np.concatenate(UB).astype(float), np.concatenate(P), len(c))


def calibrate(gyro, pairs, kp, t, f0, size, readout, imu, seed=0):
    """Intrinsics, IMU -> camera rotation, gyro bias, time offset and rolling shutter from epipolar residuals of close keyframe
    pairs (the gyro gives the rotation, each pair its own direction of motion). -> dict"""
    rng = np.random.default_rng(seed)
    S = sample_pairs(pairs, kp, t, 0.12, 1.5, 300, 50, rng)
    if S is None or S[5] < 30:
        return None
    I, J, UA, UB, P, nP = S
    W, H = size

    def resid(x, base, scale=True):
        cam = [x[0], x[1], x[2], x[3], x[4], x[5], 0, 0]
        M = F @ Rot.from_rotvec(x[6:9]).as_matrix() @ base
        bg = x[9:12]
        da = x[12] + x[13] * (UA[:, 0] / W - 0.5) + x[14] * (UA[:, 1] / H - 0.5)
        db = x[12] + x[13] * (UB[:, 0] / W - 0.5) + x[14] * (UB[:, 1] / H - 0.5)
        a, b = undistort(UA, cam), undistort(UB, cam)
        a, b = np.c_[a, np.ones(len(a))], np.c_[b, np.ones(len(b))]
        a /= np.linalg.norm(a, axis=1)[:, None]
        b /= np.linalg.norm(b, axis=1)[:, None]
        Rab = gyro.rel(t[I], t[J], bg)
        a = np.einsum("nij,nj->ni", Exp(WA * da[:, None]), a @ M)       # IMU axes at the frame's own time
        b = np.einsum("nij,nj->ni", Exp(WB * db[:, None]), b @ M)
        b = np.einsum("nij,nj->ni", Rab, b)
        return eigen_residual(np.cross(a, b), P, nP, f0)  # fixed px scale: with x[0] the fit shrinks the focal length (R-200)

    WA, WB = imu.gyro(t[I]), imu.gyro(t[J])
    x0 = np.array([f0, f0, W / 2, H / 2, 0.05, -0.1, 0, 0, 0, 0, 0, 0, 0, 0, readout])
    sg = np.array([0.1 * f0, 0.1 * f0, 40, 40, 0.1, 0.2, 0.1, 0.1, 0.1, 0.01, 0.01, 0.01, 0.02, 0.01, 0.01])
    cand = []
    for q in (0, 90, 180, 270):
        base = Rot.from_euler("z", q, degrees=True).as_matrix()
        cand.append((float(np.median(np.abs(resid(x0, base)))), q, base))
    cand.sort(key=lambda c: c[0])
    # the axes are chosen by the starting cost only: a fit can make any residual small by sending the focal length away (R-200),
    # so the fit is also bounded (focal length +-20 %, principal point +-10 % of the image, times +-40 ms, bias +-1 deg/s)
    c = cand[0]
    lo = x0 - np.array([0.2 * f0, 0.2 * f0, 0.1 * W, 0.1 * H, 0.4, 0.8, 0.2, 0.2, 0.2, 0.0175, 0.0175, 0.0175, 0.04, 0.04, 0.04])
    hi = x0 + (x0 - lo)
    x = x0.copy()
    for cs in (6.0, 2.0):
        o = least_squares(lambda z: np.r_[np.sqrt(np.log1p((resid(z, c[2]) / cs) ** 2)) * cs, (z - x0) / sg], x, x_scale=sg, max_nfev=12,
                          bounds=(lo, hi))
        x = o.x
    med, base, q = float(np.median(np.abs(resid(x, c[2])))), c[2], c[1]
    return dict(cam=np.r_[x[:6], 0, 0], Rci=Rot.from_rotvec(x[6:9]).as_matrix() @ base, bg=x[9:12], ts=x[12:15], median_px=med, pairs=nP, quarter=q,
                candidates_px=[(c[1], round(c[0], 2)) for c in cand])


def start_rotations(gyro, imu, t, Rci, bg, sigma=4.0):
    """keyframe rotations (body = camera axes -> world, +Y up): gyro, tilt pulled to the accelerometer over a few seconds"""
    M = F @ Rci
    R = M @ gyro.at(t, bg) @ M.T
    acc = np.mean([imu.accel(t + o) for o in np.linspace(-0.2, 0.2, 41)], 0) @ M.T
    n = np.linalg.norm(acc, axis=1)
    u = np.einsum("nij,nj->ni", R, acc / n[:, None])
    ok = np.abs(n - 9.8) < 0.5
    out = np.zeros_like(R)
    for k in range(len(t)):
        w = np.exp(-0.5 * ((t - t[k]) / sigma) ** 2) * ok + 1e-12
        m = (u * w[:, None]).sum(0)
        m /= np.linalg.norm(m)
        ax = np.cross(m, [0, 1.0, 0])
        s = np.linalg.norm(ax)
        out[k] = Exp(ax / max(s, 1e-12) * np.arctan2(s, m[1])) @ R[k]
    return out


def correct_heading(b, pairs, kp, knot=10.0, sig_deg=0.4, seed=0):
    """slow heading drift of the gyro from pairs seen at different times (loops): one angle per knot, robust to wrong pairs"""
    rng = np.random.default_rng(seed)
    S = sample_pairs(pairs, kp, b.t, 10.0, 1e9, 500, 30, rng)
    if S is None or S[5] < 10:
        return np.zeros(len(b.t))
    I, J, UA, UB, P, nP = S
    ra, rb = world_rays(b, I, UA), world_rays(b, J, UB)
    kt = np.arange(0, b.t[-1] - b.t[0] + knot, knot)

    def rot(y, d):
        c, s = np.cos(y), np.sin(y)
        return np.stack([c * d[:, 0] + s * d[:, 2], d[:, 1], -s * d[:, 0] + c * d[:, 2]], 1)

    def res(x):
        p = np.r_[0, x]
        n = np.cross(rot(np.interp(b.t[I] - b.t[0], kt, p), ra), rot(np.interp(b.t[J] - b.t[0], kt, p), rb))
        return eigen_residual(n, P, nP, b.cam[0], c=8.0)

    f = lambda x: np.r_[np.sqrt(np.log1p((res(x) / 6.0) ** 2)) * 6.0 / 5.0, np.diff(np.r_[0, x]) / np.radians(sig_deg)]
    o = least_squares(f, np.zeros(len(kt) - 1), x_scale=0.01, max_nfev=15)
    psi = np.interp(b.t - b.t[0], kt, np.r_[0, o.x])
    b.R = Exp(np.c_[np.zeros(len(psi)), psi, np.zeros(len(psi))]) @ b.R
    return psi


def world_rays(b, kf, uv):
    kf = np.broadcast_to(kf, (len(uv),))
    u = undistort(uv, b.cam)
    d = np.c_[u, np.ones(len(u))]
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    dl = b.ts[0] + b.ts[1] * (uv[:, 0] / b.size[0] - 0.5) + b.ts[2] * (uv[:, 1] / b.size[1] - 0.5)
    return np.einsum("nij,nj->ni", b.R[kf] @ Exp(b.th)[None] @ Exp(b.rate[kf] * dl[:, None]), d)


def global_positions(d, kf, tid, N, M, iters=20, seed=0, init=None, huber=0.1, wl=1e-3, lam=1e-3, tol=1e-4):
    """GLOMAP's global positioning with known rotations: r = d - s (X - C), one scale s > 0 per observation. -> C, X, e, cost"""
    rng = np.random.default_rng(seed)
    m = len(d)
    if init is None:
        C, X, s = rng.uniform(-1, 1, (N, 3)), rng.uniform(-1, 1, (M, 3)), np.ones(m)
    else:
        C, X = init[0].copy(), init[1].copy()
        q = X[tid] - C[kf]
        s = np.clip((q * d).sum(1) / np.maximum((q ** 2).sum(1), 1e-9), 1e-4, 1e4)
    L = sp.coo_matrix((np.r_[np.full(N - 1, -1.0), np.ones(N - 1)], (np.r_[np.arange(N - 1), np.arange(N - 1)], np.r_[np.arange(N - 1), np.arange(1, N)])), shape=(N - 1, N))
    LL = sp.kron(L.T @ L, sp.identity(3)).tocsr()
    so = np.argsort(kf, kind="stable")
    ptr = np.r_[0, np.cumsum(np.bincount(kf, minlength=N))]

    def cost(C, X, s):
        r = d - s[:, None] * (X[tid] - C[kf])
        e = np.linalg.norm(r, axis=1)
        return np.where(e < huber, e * e, 2 * huber * e - huber ** 2).sum(), r, e

    c0, r, e = cost(C, X, s)
    for it in range(iters):
        q = X[tid] - C[kf]
        w = np.where(e < huber, 1.0, huber / np.maximum(e, 1e-9))
        qq = (q ** 2).sum(1)
        qr = (q * r).sum(1)
        ds_d = lam * np.maximum(qq, 1e-6) + 1e-9
        act = (s <= 1e-4) & (qr < 0)
        Pi = np.eye(3)[None] - (~act)[:, None, None] * q[:, :, None] * q[:, None, :] / (qq + ds_d)[:, None, None]
        A_ = (s ** 2 * w)[:, None, None] * Pi
        g_ = (s * w)[:, None] * np.einsum("nij,nj->ni", Pi, r)
        Hxx, gx = np.zeros((M, 3, 3)), np.zeros((M, 3))
        np.add.at(Hxx, tid, A_)
        np.add.at(gx, tid, -g_)
        Hc, gc = np.zeros((N, 3, 3)), np.zeros((N, 3))
        np.add.at(Hc, kf, A_)
        np.add.at(gc, kf, g_)
        Wm = sp.bsr_matrix((-A_[so], tid[so], ptr), shape=(3 * N, 3 * M)).tocsr()
        wl_ = wl * np.median(np.trace(Hc, axis1=1, axis2=2)) / 3 + 1e-9
        for _ in range(8):
            Hi = np.linalg.inv(Hxx + (lam * np.trace(Hxx, axis1=1, axis2=2) / 3 + 1e-9)[:, None, None] * np.eye(3))
            Hinv = sp.bsr_matrix((Hi, np.arange(M), np.arange(M + 1)), shape=(3 * M, 3 * M)).tocsr()
            HC = sp.bsr_matrix((Hc + (lam * np.trace(Hc, axis1=1, axis2=2) / 3 + 1e-6)[:, None, None] * np.eye(3), np.arange(N), np.arange(N + 1)), shape=(3 * N, 3 * N)).tocsr()
            Y = Wm @ Hinv
            S = (HC + wl_ * LL - Y @ Wm.T).tocsc()
            dc = -splu(S, permc_spec="MMD_AT_PLUS_A", diag_pivot_thresh=0.0, options=dict(SymmetricMode=True)).solve(gc.ravel() + wl_ * (LL @ C.ravel()) - Y @ gx.ravel())
            dX = -np.einsum("nij,nj->ni", Hi, gx + (Wm.T @ dc).reshape(-1, 3))
            dC = dc.reshape(N, 3)
            dq = dX[tid] - dC[kf]
            ds = np.where(act, 0, (qr - s * (q * dq).sum(1)) / (qq + ds_d))
            C2, X2, s2 = C + dC, X + dX, np.clip(s + np.maximum(ds, -0.9 * s), 1e-5, 1e5)
            c1, r1, e1 = cost(C2, X2, s2)
            if c1 < c0:
                break
            lam *= 4
        else:
            break
        done = it > 8 and c0 - c1 < tol * c0
        C, X, s, r, e, c0 = C2, X2, s2, r1, e1, c1
        lam = max(lam / 3, 1e-8)
        if done:
            break
    return C, X, e, c0


def components(kf, tid, N, M, m_seq=12, m_loop=20):
    """frames joined by shared points: neighbours in time with >= m_seq, any two stretches with >= m_loop. -> label per frame"""
    A = sp.csr_matrix((np.ones(len(kf)), (kf, tid)), shape=(N, M))
    S = (A @ A.T).tocsr()
    link = np.asarray(S.diagonal(1) if hasattr(S, "diagonal") else 0).ravel() >= m_seq
    seg = np.r_[0, np.cumsum(~link)]
    S = S.tocoo()
    k = (S.data >= m_loop) & (seg[S.row] != seg[S.col])
    ns = seg.max() + 1
    _, lab = sp.csgraph.connected_components(sp.coo_matrix((np.ones(k.sum()), (seg[S.row[k]], seg[S.col[k]])), shape=(ns, ns)), directed=False)
    return lab[seg]


def imu_steps(b):
    p = b.pre
    T = p.T[:, None]
    dba = b.ba[b.bk[:-1]] - p.ba
    dbg = b.bg[b.bk[:-1]] - p.bg
    al = np.einsum("nij,nj->ni", b.R[:-1], p.dp + np.einsum("nij,nj->ni", p.JPa, dba) + np.einsum("nij,nj->ni", p.JPg, dbg)) + 0.5 * G * T * T
    be = np.einsum("nij,nj->ni", b.R[:-1], p.dv + np.einsum("nij,nj->ni", p.JVa, dba) + np.einsum("nij,nj->ni", p.JVg, dbg)) + G * T
    return al, be


def accel_scale(b, C, lab, good, spans=(2.0, 3.0), seed=0):
    """Scale of positions C against the accelerometer, independent of the BA's weights: in windows inside one component the
    positions without their straight line and parabola (gravity / bias error) against the double-integrated accelerometer.
    slope(imu on C) is biased low by the noise of C, 1 / slope(C on imu) high by the accelerometer's: an interval.
    -> dict(n, corr, low, high, rma) (factor C must be multiplied with)"""
    al, be = imu_steps(b)
    t, rows = b.t, []
    for w in spans:
        for a in np.arange(t[0], t[-1] - w + 1e-6, w / 2):
            i = np.where((t >= a) & (t < a + w))[0]
            if len(i) < 8 or not good[i].all() or len(set(lab[i])) > 1 or t[i[-1]] - t[i[0]] < 0.75 * w or np.diff(t[i]).max() > 0.5:
                continue
            v, z = np.zeros(3), [np.zeros(3)]
            for j in i[:-1]:
                z.append(z[-1] + v * b.pre.T[j] + al[j])
                v = v + be[j]
            u = t[i] - t[i].mean()
            A = np.stack([np.ones_like(u), u, u * u], 1)
            Qm = np.eye(len(i)) - A @ np.linalg.pinv(A)
            x, y = Qm @ C[i], Qm @ np.array(z)
            rows.append(((x * x).sum(), (x * y).sum(), (y * y).sum(), lab[i[0]]))
    if len(rows) < 3:
        return dict(n=len(rows), corr=0.0, low=np.nan, high=np.nan, rma=np.nan)
    R_ = np.array([r[:3] for r in rows])
    xx, xy, yy = R_.sum(0)
    out = dict(n=len(rows), corr=float(xy / np.sqrt(xx * yy)), low=float(xy / xx), high=float(yy / xy) if xy > 0 else np.nan, rma=float(np.sqrt(yy / xx)))
    rng = np.random.default_rng(seed)
    B = [np.sqrt(s[2] / s[0]) for s in (R_[rng.integers(0, len(R_), len(R_))].sum(0) for _ in range(200))]
    out["rma_p5"], out["rma_p95"] = (float(v) for v in np.percentile(B, [5, 95]))
    return out


def align(b, lab, C, s0, sprior, sig_p=0.004, sa=0.008, iters=15):
    """Every component gets a scale s_c and a position from the IMU: P = s_c C + t_c (linear, robust); frames alone in their
    component follow the accelerometer. s0, sprior: prior of the scales. -> P, V, s, residual per step (sigma)"""
    N, nc = len(b.t), lab.max() + 1
    b.ba[:] = np.median(b.ba, 0)
    b.reint()
    p, i, T = b.pre, np.arange(N - 1), b.pre.T
    al, be = imu_steps(b)
    JP, JV = b.R[:-1] @ p.JPa, b.R[:-1] @ p.JVa
    n = 4 * nc + 3 * N + 3
    cen = np.stack([np.bincount(lab, C[:, a], nc) / np.bincount(lab, minlength=nc) for a in range(3)], 1)
    D = C - cen[lab]
    sp_, sv, w, r = sa * T ** 1.5 / 1.7 + sig_p, sa * np.sqrt(T) + 0.003, np.ones(N - 1), np.arange(N - 1) * 6
    s0, sprior = np.broadcast_to(s0, (nc,)), np.broadcast_to(sprior, (nc,))
    for _ in range(iters):
        I, J, V, rhs = [], [], [], np.zeros(6 * (N - 1) + nc + 6)

        def put(r_, c_, v_):
            I.append(r_); J.append(c_); V.append(v_)
        for a in range(3):
            wp, wv = np.sqrt(w) / sp_, np.sqrt(w) / sv
            put(r + a, 4 * lab[1:], D[1:, a] * wp); put(r + a, 4 * lab[:-1], -D[:-1, a] * wp)
            put(r + a, 4 * lab[1:] + 1 + a, wp); put(r + a, 4 * lab[:-1] + 1 + a, -wp); put(r + a, 4 * nc + 3 * i + a, -T * wp)
            put(r + 3 + a, 4 * nc + 3 * (i + 1) + a, wv); put(r + 3 + a, 4 * nc + 3 * i + a, -wv)
            for c in range(3):
                put(r + a, np.full(N - 1, 4 * nc + 3 * N + c), -JP[:, a, c] * wp); put(r + 3 + a, np.full(N - 1, 4 * nc + 3 * N + c), -JV[:, a, c] * wv)
            rhs[r + a], rhs[r + 3 + a] = al[:, a] * wp, be[:, a] * wv
        q = 6 * (N - 1)
        put(q + np.arange(nc), 4 * np.arange(nc), 1 / sprior)
        rhs[q:q + nc] = s0 / sprior
        q += nc
        put(q + np.arange(3), 4 * nc + 3 * N + np.arange(3), np.full(3, 1 / 0.05))
        q += 3
        put(q + np.arange(3), 1 + np.arange(3), np.full(3, 1e2))
        A = sp.csr_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), shape=(q + 3, n))
        x = splu((A.T @ A + sp.identity(n) * 1e-8).tocsc()).solve(A.T @ rhs)
        res = (A @ x - rhs)[:6 * (N - 1)].reshape(-1, 6) / np.sqrt(w)[:, None]
        e = np.linalg.norm(res, axis=1) / np.sqrt(6)
        w = 1 / (1 + (e / 3) ** 2)
    s, t_ = x[0:4 * nc:4], np.stack([x[1 + a:4 * nc:4] for a in range(3)], 1)
    b.ba = b.ba + np.clip(x[4 * nc + 3 * N:], -0.3, 0.3)
    return s[lab][:, None] * D + t_[lab], x[4 * nc:4 * nc + 3 * N].reshape(N, 3), s, e


def resect(b, obs, good, thr=12, rounds=4, mn=12, seed=0):
    """known-rotation resection of weak frames (2-point RANSAC) on points triangulated from the good ones; moves b.P -> placed"""
    rng = np.random.default_rng(seed)
    placed = good.copy()
    for _ in range(rounds):
        b.set_tracks(*obs)
        w0 = placed[b.kf].astype(float)
        b.triangulate(w0 + 1e-9)
        for _ in range(3):
            b.triangulate(w0 / (1 + (b.errors() / 8) ** 2) ** 2 + 1e-9)
        inl = (b.errors() < 6) & placed[b.kf]
        d, _ = b.rays()
        ii = np.where(inl)[0]
        first = np.zeros((b.M, 3))
        first[b.tid[ii][::-1]] = d[ii][::-1]
        pa = np.zeros(b.M)
        np.maximum.at(pa, b.tid[ii], np.degrees(np.arccos(np.clip((d[ii] * first[b.tid[ii]]).sum(1), -1, 1))))
        ok = (np.bincount(b.tid[inl], minlength=b.M) >= 2) & (pa > 2.0)
        new = []
        use = np.where(ok[b.tid] & ~placed[b.kf])[0]
        for k in np.unique(b.kf[use]):
            m = use[b.kf[use] == k]
            if len(m) < mn:
                continue
            X, dd = b.X[b.tid[m]], d[m]
            Pm = np.eye(3)[None] - dd[:, :, None] * dd[:, None, :]
            best = None
            for _ in range(120):
                s = rng.choice(len(m), 2, replace=False)
                H = Pm[s].sum(0)
                if np.linalg.det(H) < 1e-6:
                    continue
                rel = X - np.linalg.solve(H, np.einsum("nij,nj->i", Pm[s], X[s]))
                g = (np.linalg.norm(np.einsum("nij,nj->ni", Pm, rel), axis=1) < thr / b.cam[0] * np.linalg.norm(rel, axis=1)) & ((rel * dd).sum(1) > 0)
                if best is None or g.sum() > best.sum():
                    best = g
            if best is not None and best.sum() >= mn and best.mean() >= 0.4:
                new.append((k, np.linalg.solve(Pm[best].sum(0), np.einsum("nij,nj->i", Pm[best], X[best]))))
        for k, c in new:
            b.P[k] = c + b.R[k] @ b.l
            placed[k] = True
        if len(new) < 3:
            break
    return placed
