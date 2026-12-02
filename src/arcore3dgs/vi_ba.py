"""Visual-inertial bundle adjustment on the CPU (numpy / scipy), all keyframes in one problem (vi_path.py; R-193).

World +Y up, gravity fixed. Body axes = camera axes (OpenCV) through the IMU -> camera rotation Rci. Per keyframe: rotation R
(body -> world), IMU position P, velocity V. Biases: knots. Shared: intrinsics (fx fy cx cy k1 k2 p1 p2), correction of Rci, lever
arm, time offset and rolling shutter along u and v. Pixels in COLMAP's convention (centre of the first pixel = 0.5).
"""
import time

import cv2
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import splu
from scipy.spatial.transform import Rotation as Rot

F = np.diag([1.0, -1.0, -1.0])
G = np.array([0.0, -9.80, 0.0])


class ImuData:
    """gyro (rad/s) and accelerometer (m/s^2) samples against seconds"""

    def __init__(self, gt, g, at, a):
        self.gt, self.g, self.at, self.a = np.asarray(gt), np.asarray(g), np.asarray(at), np.asarray(a)

    def gyro(self, t):
        return np.stack([np.interp(t, self.gt, self.g[:, k]) for k in range(3)], -1)

    def accel(self, t):
        return np.stack([np.interp(t, self.at, self.a[:, k]) for k in range(3)], -1)


def skew(v):
    v = np.asarray(v)
    z = np.zeros(v.shape[:-1] + (3, 3))
    z[..., 0, 1], z[..., 0, 2] = -v[..., 2], v[..., 1]
    z[..., 1, 0], z[..., 1, 2] = v[..., 2], -v[..., 0]
    z[..., 2, 0], z[..., 2, 1] = -v[..., 1], v[..., 0]
    return z


def Exp(v):
    v = np.asarray(v, float)
    return Rot.from_rotvec(v.reshape(-1, 3)).as_matrix().reshape(v.shape[:-1] + (3, 3))


def Log(M):
    return Rot.from_matrix(M.reshape(-1, 3, 3)).as_rotvec().reshape(M.shape[:-2] + (3,))


def Jr(v):
    """right Jacobian of SO(3), (..., 3) -> (..., 3, 3)"""
    th = np.linalg.norm(v, axis=-1)[..., None, None]
    S = skew(v)
    small = th < 1e-5
    t = np.where(small, 1.0, th)
    a = np.where(small, 0.5, (1 - np.cos(t)) / t ** 2)
    b = np.where(small, 1 / 6, (t - np.sin(t)) / t ** 3)
    return np.eye(3) - a * S + b * (S @ S)


def Jri(v):
    return np.linalg.inv(Jr(v))


class Preint:
    """pre-integrated IMU between consecutive keyframes, body axes = camera axes"""

    def __init__(self, imu, t, Rci, bg, ba, nsub=100):
        M = F @ Rci                                                    # IMU axes -> camera (OpenCV) axes
        self.M = M
        a, b = t[:-1], t[1:]
        self.T = b - a
        n = len(a)
        dt = (self.T / nsub)[:, None]
        dR = np.tile(np.eye(3), (n, 1, 1))
        dv, dp = np.zeros((n, 3)), np.zeros((n, 3))
        JRg, JVg, JVa, JPg, JPa = (np.zeros((n, 3, 3)) for _ in range(5))
        d = dt[:, :, None]
        for k in range(nsub):
            tm = a + (k + 0.5) / nsub * self.T
            w = imu.gyro(tm) @ M.T - bg
            f = imu.accel(tm) @ M.T - ba
            Rm = dR @ Exp(w * dt / 2)                                   # mid-step rotation
            af = np.einsum('nij,nj->ni', Rm, f)
            Sf = Rm @ skew(f)
            JPg += JVg * d - 0.5 * Sf @ JRg * d * d
            JPa += JVa * d - 0.5 * Rm * d * d
            JVg += -Sf @ JRg * d
            JVa += -Rm * d
            dp += dv * dt + 0.5 * af * dt * dt
            dv += af * dt
            E = Exp(w * dt)
            JRg = np.swapaxes(E, 1, 2) @ JRg - Jr(w * dt) * d
            dR = dR @ E
        self.dR, self.dv, self.dp = dR, dv, dp
        self.JRg, self.JVg, self.JVa, self.JPg, self.JPa = JRg, JVg, JVa, JPg, JPa
        self.bg, self.ba = bg.copy(), ba.copy()


def body_rate(imu, t, Rci):
    tm = [imu.gyro(t + o) for o in (-0.008, -0.004, 0.0, 0.004, 0.008)]
    return np.mean(tm, 0) @ (F @ Rci).T


def project(x, c):
    """camera-frame points -> pixels, d uv / d x (2x3), d uv / d c (2x8); c = fx fy cx cy k1 k2 p1 p2"""
    fx, fy, cx, cy, k1, k2, p1, p2 = c
    iz = 1 / x[:, 2]
    a, b = x[:, 0] * iz, x[:, 1] * iz
    r2 = a * a + b * b
    rad = 1 + k1 * r2 + k2 * r2 * r2
    drad = k1 + 2 * k2 * r2
    ud = a * rad + 2 * p1 * a * b + p2 * (r2 + 2 * a * a)
    vd = b * rad + p1 * (r2 + 2 * b * b) + 2 * p2 * a * b
    uv = np.stack([fx * ud + cx, fy * vd + cy], 1)
    du_da = rad + 2 * a * a * drad + 2 * p1 * b + 6 * p2 * a
    du_db = 2 * a * b * drad + 2 * p1 * a + 2 * p2 * b
    dv_da = 2 * a * b * drad + 2 * p1 * a + 2 * p2 * b
    dv_db = rad + 2 * b * b * drad + 6 * p1 * b + 2 * p2 * a
    J = np.zeros((len(x), 2, 3))
    J[:, 0, 0], J[:, 0, 1], J[:, 0, 2] = fx * du_da * iz, fx * du_db * iz, -fx * (du_da * a + du_db * b) * iz
    J[:, 1, 0], J[:, 1, 1], J[:, 1, 2] = fy * dv_da * iz, fy * dv_db * iz, -fy * (dv_da * a + dv_db * b) * iz
    Jc = np.zeros((len(x), 2, 8))
    Jc[:, 0, 0], Jc[:, 1, 1], Jc[:, 0, 2], Jc[:, 1, 3] = ud, vd, 1, 1
    Jc[:, 0, 4], Jc[:, 1, 4] = fx * a * r2, fy * b * r2
    Jc[:, 0, 5], Jc[:, 1, 5] = fx * a * r2 * r2, fy * b * r2 * r2
    Jc[:, 0, 6], Jc[:, 1, 6] = fx * 2 * a * b, fy * (r2 + 2 * b * b)
    Jc[:, 0, 7], Jc[:, 1, 7] = fx * (r2 + 2 * a * a), fy * 2 * a * b
    return uv, J, Jc


def undistort(uv, c):
    K = np.array([[c[0], 0, c[2]], [0, c[1], c[3]], [0, 0, 1]])
    return cv2.undistortPoints(uv.reshape(-1, 1, 2).astype(np.float64), K, np.array(c[4:8])).reshape(-1, 2)


class BA:
    def __init__(self, imu, t, cam, Rci, size=(1920, 1080), rs_v=0.0, knots=5.0):
        self.imu, self.N, self.size = imu, len(t), size
        self.cam = np.array(cam, float)
        self.cam0 = self.cam.copy()
        self.Rci = Rci
        self.t = np.asarray(t, float)
        self.bk = np.minimum((self.t - self.t[0]) // knots, 1e9).astype(int)
        self.nb = self.bk.max() + 1
        self.knots = knots
        self.R = np.tile(np.eye(3), (self.N, 1, 1))
        self.P, self.V = np.zeros((self.N, 3)), np.zeros((self.N, 3))
        self.bg, self.ba = np.zeros((self.nb, 3)), np.zeros((self.nb, 3))
        self.th, self.l = np.zeros(3), np.zeros(3)
        self.ts = np.array([0.0, 0.0, rs_v])                                          # time offset, readout along u, along v (s)
        self.rate = body_rate(imu, self.t, Rci)
        self.sig_g, self.sig_a = 0.0004, 0.008
        self.fg, self.fv, self.fp = 1.5e-4, 1e-3, 5e-4
        self.s1, self.s2, self.ci = 0.0002, 0.005, 100.0
        self.opt_cam = True
        self.opt_calib = True
        self.reint()

    def reint(self):
        self.pre = Preint(self.imu, self.t, self.Rci, self.bg[self.bk[:-1]], self.ba[self.bk[:-1]])

    def set_tracks(self, tid, kf, uv, sig):
        _, self.tid = np.unique(tid, return_inverse=True)
        self.kf, self.uv, self.sig = kf.astype(int), uv.astype(float), np.broadcast_to(sig, (len(tid),)).astype(float)
        self.M = self.tid.max() + 1

    # ---- geometry
    def rays(self):
        """world rays and origins of every observation (rolling shutter and lever arm included)"""
        b = undistort(self.uv, self.cam)
        b = np.c_[b, np.ones(len(b))]
        b /= np.linalg.norm(b, axis=1, keepdims=True)
        dl = self.delta()
        R_ = self.R[self.kf] @ Exp(self.th)[None] @ Exp((self.rate[self.kf]) * dl[:, None])
        o = self.P[self.kf] - np.einsum('nij,j->ni', self.R[self.kf], self.l) + self.V[self.kf] * dl[:, None]
        return np.einsum('nij,nj->ni', R_, b), o

    def delta(self):
        return self.ts[0] + self.ts[1] * (self.uv[:, 0] / self.size[0] - 0.5) + self.ts[2] * (self.uv[:, 1] / self.size[1] - 0.5)

    def triangulate(self, w=None):
        d, o = self.rays()
        Pm = np.eye(3)[None] - d[:, :, None] * d[:, None, :]
        if w is not None:
            Pm = Pm * w[:, None, None]
        A = np.zeros((self.M, 3, 3))
        y = np.zeros((self.M, 3))
        np.add.at(A, self.tid, Pm)
        np.add.at(y, self.tid, np.einsum('nij,nj->ni', Pm, o))
        self.X = np.linalg.solve(A + 1e-9 * np.eye(3), y[..., None])[..., 0]

    def residuals(self):
        dl = self.delta()
        y = np.einsum('nji,nj->ni', self.R[self.kf], self.X[self.tid] - self.P[self.kf] - self.V[self.kf] * dl[:, None])
        Et, Ew = Exp(-self.th), Exp(-self.rate[self.kf] * dl[:, None])
        yl = y + self.l
        z = yl @ Et.T
        x = np.einsum('nij,nj->ni', Ew, z)
        self._g = (y, z, x, Ew @ Et, Ew, dl)
        bad = x[:, 2] < 0.05
        xs = x.copy()
        xs[bad, 2] = 0.05
        uv, J, Jc = project(xs, self.cam)
        r = uv - self.uv
        return r, J, Jc, bad

    def errors(self):
        r, _, _, bad = self.residuals()
        e = np.linalg.norm(r, axis=1)
        e[bad] = 1e4
        return e

    def parallax(self):
        """largest angle between a track's rays and its first ray (deg)"""
        d, _ = self.rays()
        o = np.argsort(self.tid, kind='stable')
        first = np.zeros((self.M, 3))
        first[self.tid[o][::-1]] = d[o][::-1]
        c = np.degrees(np.arccos(np.clip(np.sum(d * first[self.tid], 1), -1, 1)))
        m = np.zeros(self.M)
        np.maximum.at(m, self.tid, c)
        return m

    def keep(self, mask):
        """keep observations in mask, drop tracks with < 2 left"""
        n = np.bincount(self.tid[mask], minlength=self.M)
        mask = mask & (n[self.tid] >= 2)
        tid = self.tid[mask]
        u, inv = np.unique(tid, return_inverse=True)
        self.tid, self.kf, self.uv, self.sig = inv, self.kf[mask], self.uv[mask], self.sig[mask]
        self.X = self.X[u]
        self.M = len(u)
        return mask

    def imu_resid(self):
        p, i = self.pre, np.arange(self.N - 1)
        b = self.bk[:-1]
        dbg, dba = self.bg[b] - p.bg, self.ba[b] - p.ba
        T = p.T[:, None]
        Ri, Rj = self.R[:-1], self.R[1:]
        dR = p.dR @ Exp(np.einsum('nij,nj->ni', p.JRg, dbg))
        rR = Log(np.swapaxes(dR, 1, 2) @ np.swapaxes(Ri, 1, 2) @ Rj)
        yv = np.einsum('nji,nj->ni', Ri, self.V[1:] - self.V[:-1] - G * T)
        yp = np.einsum('nji,nj->ni', Ri, self.P[1:] - self.P[:-1] - self.V[:-1] * T - 0.5 * G * T * T)
        rV = yv - (p.dv + np.einsum('nij,nj->ni', p.JVg, dbg) + np.einsum('nij,nj->ni', p.JVa, dba))
        rP = yp - (p.dp + np.einsum('nij,nj->ni', p.JPg, dbg) + np.einsum('nij,nj->ni', p.JPa, dba))
        sT = np.sqrt(p.T)
        return rR, rV, rP, yv, yp, (self.sig_g * sT + self.fg, self.sig_a * sT + self.fv, self.sig_a * p.T * sT / 1.7 + self.fp)

    def solve(self, iters=10, c=2.0, lam=1e-4, verbose=True, w_imu=1.0, tag='', extra=None, tol=1e-4):
        """LM; Cauchy scale c (in sigmas)"""
        NP = 9 * self.N
        nB = 6 * self.nb
        nG = 17
        n = NP + nB + nG
        gb = NP + nB
        cost_old = None
        for it in range(iters):
            t_ = time.time()
            r, J, Jc, bad = self.residuals()
            y, z, x, E, Ew, dl = self._g
            s = self.sig[:, None]
            e = np.linalg.norm(r, axis=1) / self.sig
            w = 1 / (1 + (e / c) ** 2)
            w[bad] = 0
            cost_v = (c * c * np.log1p((e[~bad] / c) ** 2)).sum() + bad.sum() * c * c * np.log1p((500 / c) ** 2)
            sw = np.sqrt(w)[:, None] / s
            rw = r * sw
            m = len(r)
            Jx = np.einsum('nij,njk->nik', J, np.einsum('nij,nkj->nik', E, self.R[self.kf]))     # R'^T = E R_i^T
            Jphi = np.einsum('nij,njk->nik', J, E @ skew(y))
            Jp = -Jx
            k = sw[:, :, None]
            # camera jacobian: phi(3), P(3); V treated as fixed inside the tiny rolling-shutter term
            Jcam = np.concatenate([Jphi, Jp], 2) * k
            Jg = np.zeros((m, 2, nG))
            if self.opt_cam:
                Jg[:, :, :8] = Jc * k
            if self.opt_calib:
                Jg[:, :, 8:11] = np.einsum('nij,njk->nik', J, Ew @ skew(z)) * k
                Jg[:, :, 11:14] = np.einsum('nij,njk->nik', J, E) * k
                dx = -np.cross(self.rate[self.kf], x) - np.einsum('nij,nkj,nk->ni', E, self.R[self.kf], self.V[self.kf])
                dd = np.einsum('nij,nj->ni', J, dx) * sw
                f3 = np.stack([np.ones(m), self.uv[:, 0] / self.size[0] - 0.5, self.uv[:, 1] / self.size[1] - 0.5], 1)
                Jg[:, :, 14:17] = dd[:, :, None] * f3[:, None, :]
            JX = Jx * k
            # sparse camera jacobian
            co = np.concatenate([9 * self.kf[:, None] + np.arange(6)[None], gb + np.tile(np.arange(nG), (m, 1))], 1)
            val = np.concatenate([Jcam, Jg], 2)
            A = sp.csr_matrix((val.ravel(), np.repeat(co[:, None, :], 2, 1).ravel(), np.arange(0, 2 * m * (6 + nG) + 1, 6 + nG)), shape=(2 * m, n))
            Bp = sp.csr_matrix((JX.ravel(), np.repeat((3 * self.tid[:, None] + np.arange(3)[None])[:, None, :], 2, 1).ravel(),
                                np.arange(0, 6 * m + 1, 3)), shape=(2 * m, 3 * self.M))
            rv = rw.ravel()
            del val
            Hcc = (A.T @ A).tocsr()
            gc = A.T @ rv
            Hcp = (A.T @ Bp).tocsr()
            gp = Bp.T @ rv
            Hpp = np.zeros((self.M, 3, 3))
            np.add.at(Hpp, self.tid, np.einsum('nki,nkj->nij', JX, JX))
            # IMU + priors
            rR, rV, rP, yv, yp, (sR, sV, sP) = self.imu_resid()
            p = self.pre
            wi = np.sqrt(w_imu)
            # robust on IMU too (shocks, wrong time stamps): Huber at 3 sigma through a Cauchy-like weight at 6
            en = np.sqrt((rR ** 2).sum(1) / sR ** 2 + (rV ** 2).sum(1) / sV ** 2 + (rP ** 2).sum(1) / sP ** 2) / 3
            wr = 1 / np.sqrt(1 + (en / self.ci) ** 2)
            cost_i = w_imu * (9 * self.ci ** 2 * np.log1p((en / self.ci) ** 2)).sum()
            I, Jn, Va, rhs = [], [], [], []
            base = 9 * np.arange(self.N - 1)
            nr = 0

            def blk(r0, cols, M_):
                """M_ (n,3,k), rows r0 + 9*i.., cols (n,) start"""
                k_ = M_.shape[2]
                ri = (r0[:, None, None] + np.arange(3)[None, :, None] + np.zeros((1, 1, k_), int))
                ci = (cols[:, None, None] + np.arange(k_)[None, None, :] + np.zeros((1, 3, 1), int))
                I.append(ri.ravel()); Jn.append(ci.ravel()); Va.append(M_.ravel())

            RiT = np.swapaxes(self.R[:-1], 1, 2)
            i9, j9 = 9 * np.arange(self.N - 1), 9 * np.arange(1, self.N)
            b6 = NP + 6 * self.bk[:-1]
            aR, aV, aP = (wi * wr / sR)[:, None, None], (wi * wr / sV)[:, None, None], (wi * wr / sP)[:, None, None]
            Ji = Jri(rR)
            blk(base, i9, -Ji @ np.swapaxes(self.R[1:], 1, 2) @ self.R[:-1] * aR)
            blk(base, j9, Ji * aR)
            blk(base, b6, -Ji @ Exp(-rR) @ p.JRg * aR)
            T = p.T[:, None, None]
            blk(base + 3, i9, skew(yv) * aV)
            blk(base + 3, i9 + 6, -RiT * aV)
            blk(base + 3, j9 + 6, RiT * aV)
            blk(base + 3, b6, np.concatenate([-p.JVg, -p.JVa], 2) * aV)
            blk(base + 6, i9, skew(yp) * aP)
            blk(base + 6, i9 + 3, -RiT * aP)
            blk(base + 6, j9 + 3, RiT * aP)
            blk(base + 6, i9 + 6, -RiT * T * aP)
            blk(base + 6, b6, np.concatenate([-p.JPg, -p.JPa], 2) * aP)
            rhs = np.concatenate([rR * aR[:, :, 0], rV * aV[:, :, 0], rP * aP[:, :, 0]], 1).ravel()
            nr = 9 * (self.N - 1)
            # bias walk and priors, globals' priors
            ex_r, ex_i, ex_j, ex_v = [], [], [], []

            def one(cols, vals, res):
                r_ = nr + len(ex_r)
                for c_, v_ in zip(cols, vals):
                    ex_i.append(r_); ex_j.append(c_); ex_v.append(v_)
                ex_r.append(res)

            for q in range(self.nb):
                for a in range(3):
                    one([NP + 6 * q + a], [1 / 0.01], self.bg[q, a] / 0.01)
                    one([NP + 6 * q + 3 + a], [1 / 0.15], self.ba[q, a] / 0.15)
                    if q + 1 < self.nb:
                        s1, s2 = self.s1, self.s2
                        one([NP + 6 * q + a, NP + 6 * q + 6 + a], [-1 / s1, 1 / s1], (self.bg[q + 1, a] - self.bg[q, a]) / s1)
                        one([NP + 6 * q + 3 + a, NP + 6 * q + 9 + a], [-1 / s2, 1 / s2], (self.ba[q + 1, a] - self.ba[q, a]) / s2)
            sc = [20, 20, 20, 20, 0.02, 0.03, 0.002, 0.002]
            for a in range(8):
                one([gb + a], [1 / sc[a]], (self.cam[a] - self.cam0[a]) / sc[a])
            for a in range(3):
                one([gb + 8 + a], [1 / 0.02], self.th[a] / 0.02)
                sl = (0.04, 0.04, 0.005)[a]
                one([gb + 11 + a], [1 / sl], self.l[a] / sl)
                one([gb + 14 + a], [1 / 0.02], self.ts[a] / 0.02)
            for a in range(3):                                         # gauge: position of frame 0, heading of frame 0
                one([3 + a], [1e3], 0.0)
            up = self.R[0].T @ np.array([0, 1.0, 0])
            one([0, 1, 2], list(up * 1e3), 0.0)
            cost_p = float(np.sum(np.array(ex_r) ** 2))
            K_ = sp.csr_matrix((np.r_[np.concatenate(Va), ex_v], (np.r_[np.concatenate(I), ex_i].astype(int), np.r_[np.concatenate(Jn), ex_j].astype(int))),
                               shape=(nr + len(ex_r), n))
            rk = np.r_[rhs, ex_r]
            Hk = (K_.T @ K_).tocsr()
            gk = K_.T @ rk
            cost = cost_v + cost_i + cost_p
            if verbose:
                print(f'   {tag} it {it}: cost {cost:.0f} (vis {cost_v:.0f} imu {cost_i:.0f} pri {cost_p:.0f}) reproj median '
                      f'{np.median(e * self.sig):.2f} px, p90 {np.percentile(e * self.sig, 90):.1f}; imu z-rms R {np.sqrt(np.mean((rR / sR[:, None]) ** 2)):.1f} V '
                      f'{np.sqrt(np.mean((rV / sV[:, None]) ** 2)):.1f} P {np.sqrt(np.mean((rP / sP[:, None]) ** 2)):.1f}; lam {lam:.0e}', flush=True)
            state = (self.R.copy(), self.P.copy(), self.V.copy(), self.bg.copy(), self.ba.copy(), self.cam.copy(), self.th.copy(), self.l.copy(), self.ts.copy(), self.X.copy())
            ok = False
            for tries in range(6):
                Hl = Hpp + (lam * np.einsum('nii->n', Hpp)[:, None, None] / 3 + 1e-6) * np.eye(3)
                Hi = np.linalg.inv(Hl)
                Hinv = sp.bsr_matrix((Hi, np.arange(self.M), np.arange(self.M + 1)), shape=(3 * self.M, 3 * self.M)).tocsr()
                Yw = Hcp @ Hinv
                S = Hcc + Hk - Yw @ Hcp.T
                dgn = (Hcc + Hk).diagonal()
                S = (S + sp.diags(lam * dgn + 1e-9)).tocsc()
                g = gc + gk - Yw @ gp
                lu = splu(S, permc_spec='MMD_AT_PLUS_A', diag_pivot_thresh=0.0, options=dict(SymmetricMode=True))
                dx_ = -lu.solve(g)
                dX = -np.einsum('nij,nj->ni', Hi, (gp + Hcp.T @ dx_).reshape(-1, 3))
                q = dx_[:NP].reshape(self.N, 9)
                self.R = state[0] @ Exp(q[:, :3])
                self.P = state[1] + q[:, 3:6]
                self.V = state[2] + q[:, 6:]
                qb = dx_[NP:NP + nB].reshape(self.nb, 6)
                self.bg, self.ba = state[3] + qb[:, :3], state[4] + qb[:, 3:]
                qg = dx_[gb:]
                if self.opt_cam:
                    self.cam = state[5] + qg[:8]
                if self.opt_calib:
                    self.th, self.l, self.ts = state[6] + qg[8:11], state[7] + qg[11:14], state[8] + qg[14:17]
                self.X = state[9] + dX
                r2, _, _, bad2 = self.residuals()
                e2 = np.linalg.norm(r2, axis=1) / self.sig
                cv = (c * c * np.log1p((e2[~bad2] / c) ** 2)).sum() + bad2.sum() * c * c * np.log1p((500 / c) ** 2)
                a1, a2, a3, _, _, (s1, s2, s3) = self.imu_resid()
                en2 = np.sqrt((a1 ** 2).sum(1) / s1 ** 2 + (a2 ** 2).sum(1) / s2 ** 2 + (a3 ** 2).sum(1) / s3 ** 2) / 3
                ci = w_imu * (9 * self.ci ** 2 * np.log1p((en2 / self.ci) ** 2)).sum()
                new = cv + ci + cost_p
                if np.isfinite(new) and new < cost:
                    lam = max(lam / 5, 1e-9)
                    ok = True
                    break
                (self.R, self.P, self.V, self.bg, self.ba, self.cam, self.th, self.l, self.ts, self.X) = [a.copy() for a in state]
                lam = lam * 10
            if not ok:
                print('   no descent', flush=True)
                break
            if verbose and it == 0:
                print(f'   ({time.time() - t_:.0f} s per iteration, {m} obs, {self.M} points, S nnz {S.nnz})', flush=True)
            if cost - new < tol * cost:
                break
        self.lam = lam
        return new if ok else cost

    def out_poses(self):
        """camera centre and rotation (OpenCV c2w) at the middle row / column"""
        dl = self.ts[0]
        Rc = self.R @ Exp(self.th)[None] @ Exp(self.rate * dl)
        C = self.P - np.einsum('nij,j->ni', self.R, self.l) + self.V * dl
        return Rc, C

    def imu_chi2(self):
        rR, rV, rP, _, _, (a, c, d) = self.imu_resid()
        return np.array([((r / s_[:, None]) ** 2).sum() for r, s_ in ((rR, a), (rV, c), (rP, d))])

    def state(self):
        return {k: np.copy(getattr(self, k)) for k in ('R', 'P', 'V', 'bg', 'ba', 'cam', 'th', 'l', 'ts', 'X', 'tid', 'kf', 'uv', 'sig')}

    def restore(self, s):
        for k, v in s.items():
            setattr(self, k, np.copy(v))
        self.M = len(self.X)
        self.reint()
