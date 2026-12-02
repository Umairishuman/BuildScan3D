"""Visual-inertial camera path as one unattended stage (R-193 / R-200): for recordings normal SfM cannot place.

Gyroscope, accelerometer and image matches in one bundle adjustment over all keyframes; no ARCore pose, no earlier model, no
setting per recording. Steps (vi_tracks.py, vi_init.py, vi_ba.py):
  times       true sensor time, exposure and read-out of every video frame (frame_times.py)
  calibrate   intrinsics, IMU -> camera rotation, gyro bias, time offset, rolling shutter from close keyframe pairs
  tracks      the database's matches + KLT through the video, filtered against the gyro
  positions   global positioning with the gyro's rotations (two random starts, the lower cost is kept)
  join        visual components (frames sharing points) get scale and position from the accelerometer
  rounds      re-triangulate -> BA; components whose scale disagrees are moved, weak frames re-placed; until nothing moves
  scale       the BA is repeated from 0.7 x and 1.4 x its result. The state with the lowest IMU cost is kept; the starts' spread
              and the accelerometer interval (vi_init.accel_scale) give the uncertainty. A disagreement is reported, not hidden.
  check       camera_check.py (gravity, gyro over 5 / 15 s); fewer than 90 % of the kept frames confirmed = failure
Output: <out>/model (COLMAP text model, metric by the accelerometer, +Y up: use sfm_colmap.py --sim3 none) and <out>/vi_path.json.
Frames without image support further than --max_coast s from a supported one are left out; frames that rest on the IMU only are
listed. Exit code 1 with the reason in vi_path.json when the IMU or the times are missing or the result does not pass.

  python src/arcore3dgs/vi_path.py <dataset> <selection dir (frames.json, images/)> <sfm dir (database.db)> <out>
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import argparse
import json
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vi_init as vi  # noqa: E402
import vi_tracks as vt  # noqa: E402
from frame_times import frame_times  # noqa: E402
from vi_ba import BA, F, ImuData, Log  # noqa: E402

ROUND = ((100, 25, 8, 0, 0), (40, 8, 8, 0, 1), (15, 3, 8, 1, 1), (8, 2.5, 10, 1, 1))   # gate px, Cauchy, iterations, camera, calibration


class Fail(Exception):
    pass


def retri(b, obs, thr, pmin=1.5):
    b.set_tracks(*obs)
    b.triangulate()
    for _ in range(4):
        b.triangulate(1 / (1 + (b.errors() / (thr / 3)) ** 2) ** 2 + 1e-6)
    b.X = np.zeros((b.M, 3)) if not len(b.X) else b.X
    b.keep(b.errors() < thr)
    if len(b.tid):
        b.keep((b.parallax() > pmin)[b.tid])
    if len(b.tid) < 100:
        raise Fail("no 3D points survive (too little image support)")


def well_seen(b, mn=20):
    return np.bincount(b.kf[b.errors() < 4], minlength=b.N) >= mn


def relabel(x):
    return np.unique(x, return_inverse=True)[1]


def current_components(b, obs):
    retri(b, obs, 8)
    e = b.errors()
    s = b.state()
    b.keep(e < 5)
    lab = vi.components(b.kf, b.tid, b.N, b.M)
    b.restore(s)
    return lab


def component_scales(b, lab, min_frames=10):
    """scale of each component of >= min_frames against the accelerometer, one linear fit with loose priors"""
    cnt = np.bincount(lab)
    big = cnt[lab] >= min_frames
    if not big.any():
        raise Fail("no visually connected stretch of keyframes")
    l1 = relabel(np.where(big, lab, lab.max() + 1 + np.arange(b.N)))
    keep = b.state()
    _, _, s, _ = vi.align(b, l1, b.P.copy(), 1.0, 0.7)
    b.restore(keep)
    ids = [c for c in np.argsort(-cnt) if cnt[c] >= min_frames]
    return {int(c): float(s[l1[np.where(lab == c)[0][0]]]) for c in ids}, cnt


def ba_round(b, obs, stages, log):
    for thr, c, n, cam, cal in stages:
        b.opt_cam, b.opt_calib = bool(cam), bool(cal)
        retri(b, obs, thr)
        cost = b.solve(n, c=c, tol=5e-4, verbose=False)
        b.reint()
    e = b.errors()
    ch = b.imu_chi2()
    log(f"  BA: {len(b.tid)} obs, {b.M} points, reprojection median {np.median(e):.2f} p90 {np.percentile(e, 90):.2f} px, IMU chi2 per step "
        f"{np.round(ch / (3 * (b.N - 1)), 2)}, extent {np.ptp(b.P, 0).round(2)} m")
    return cost


MAX_ACCEL_OFF = 0.05


def check_accel_scale(acc):
    """R-223: with plain SIFT matches on scan_009 the pieces kept two scales 20 % apart, every check passed and the final accelerometer
    factor said 1.21 (runs that were right: 1.002 - 1.025). A model whose own accelerometer disagrees with its scale is no result."""
    if acc["n"] >= 5 and abs(np.log(max(acc["rma"], 1e-6))) > MAX_ACCEL_OFF:
        raise Fail(f"scale: the accelerometer says the model is {acc['rma']:.3f} x its size (more than {100 * MAX_ACCEL_OFF:.0f} % off): "
                   "parts of the model probably have different scales")


def run_rounds(b, obs, log, rep, max_rounds=4):
    for rd in range(max_rounds):
        lab = current_components(b, obs)
        good = well_seen(b)
        sc, cnt = component_scales(b, lab)
        ids = list(sc)
        w = np.array([cnt[c] for c in ids], float)
        v = np.array([max(sc[c], 1e-3) for c in ids])
        o = np.argsort(v)
        ref = float(v[o][np.searchsorted(np.cumsum(w[o]), w.sum() / 2)])                         # weighted median
        ok = [c for c in ids if abs(np.log(max(sc[c], 1e-3) / ref)) < 0.2]
        acc = vi.accel_scale(b, b.P, lab, good & np.isin(lab, ok))
        g = acc["rma"] if acc["n"] >= 8 and acc["corr"] > 0.7 else ref
        info = dict(components=[(int(cnt[c]), round(sc[c] / ref, 2)) for c in ids[:12]], ref=round(ref, 3), accel=acc, factor=round(float(g), 3), well_seen=int(good.sum()))
        rep["rounds"].append(info)
        log(f"round {rd}: well seen {good.sum()} of {b.N}; components (frames, scale / reference) {info['components'][:8]}; accelerometer factor {g:.3f} "
            f"(corr {acc['corr']:.2f}, {acc['n']} windows)")
        bad = [c for c in ids if c not in ok and cnt[c] >= 20]
        if rd > 0 and not bad and abs(np.log(g)) < 0.03:
            rep["rounds_converged"] = True
            break
        main = np.isin(lab, ok)
        placed = vi.resect(b, obs, good) & ~good
        main = main | placed
        g = float(np.clip(g, 0.2, 5))
        free = ~main & (cnt[lab] < 10)
        for c in ids:                                        # a shape with no sensible scale is dropped: the IMU places its frames
            if c not in ok and not 0.15 < sc[c] / ref < 6:
                free |= (lab == c) & ~main
        l3 = relabel(np.where(main, -1, np.where(free, lab.max() + 1 + np.arange(b.N), lab)))
        nc = l3.max() + 1
        s0, spv = np.full(nc, g), np.full(nc, 0.7 * g)
        km = l3[np.where(main)[0][0]]
        spv[km] = 0.002
        for c in ids:
            f = np.where((lab == c) & ~main & ~free)[0]
            if len(f):
                s0[l3[f[0]]] = sc[c] / ref * g
        b.P, b.V, _, e = vi.align(b, l3, b.P.copy(), s0, spv)
        b.reint()
        ba_round(b, obs, ROUND, log)


def well_supported_spans(t, good, max_gap):
    """unsupported frames that lie no further than max_gap seconds from a supported one on both sides"""
    tg = t[good]
    if not len(tg):
        return np.zeros(len(t), bool)
    i = np.searchsorted(tg, t)
    left = np.where(i > 0, t - tg[np.maximum(i - 1, 0)], np.inf)
    right = np.where(i < len(tg), tg[np.minimum(i, len(tg) - 1)] - t, np.inf)
    return good | (np.maximum(left, right) <= max_gap)


def write_model(b, use, names, ids, obs, out):
    """COLMAP text model of the frames in use, points from all observations (not only the thinned ones)"""
    from scipy.spatial.transform import Rotation as Rot
    os.makedirs(out, exist_ok=True)
    k = use[obs[1]]
    sel = tuple(x[k] for x in obs)
    n = np.bincount(sel[0], minlength=int(sel[0].max()) + 1)[sel[0]] >= 2
    retri(b, tuple(x[n] for x in sel), 8, 2.0)
    b.triangulate(1 / (1 + (b.errors() / 2) ** 2) ** 2 + 1e-9)
    b.keep(b.errors() < 4)
    b.keep((b.parallax() > 1.5)[b.tid])
    e = b.errors()
    Rc, C = b.out_poses()
    with open(os.path.join(out, "cameras.txt"), "w") as f:
        f.write(f"1 OPENCV {b.size[0]} {b.size[1]} " + " ".join(repr(float(x)) for x in b.cam) + "\n")
    o = np.lexsort((b.tid, b.kf))
    slot = np.zeros(len(b.kf), int)
    with open(os.path.join(out, "images.txt"), "w") as f:
        for i in np.where(use)[0]:
            Rcw = Rc[i].T
            tv, q = -Rcw @ C[i], Rot.from_matrix(Rcw).as_quat()
            m = o[b.kf[o] == i]
            slot[m] = np.arange(len(m))
            f.write(f"{ids[i]} {q[3]} {q[0]} {q[1]} {q[2]} {tv[0]} {tv[1]} {tv[2]} 1 {names[i]}.jpg\n")
            f.write(" ".join(f"{u:.3f} {v:.3f} {p + 1}" for (u, v), p in zip(b.uv[m], b.tid[m])) + "\n")
    o = np.argsort(b.tid, kind="stable")
    st = np.r_[0, np.cumsum(np.bincount(b.tid, minlength=b.M))]
    with open(os.path.join(out, "points3D.txt"), "w") as f:
        for p in range(b.M):
            m = o[st[p]:st[p + 1]]
            x = b.X[p]
            f.write(f"{p + 1} {x[0]} {x[1]} {x[2]} 128 128 128 {e[m].mean():.4f} " + " ".join(f"{ids[b.kf[q]]} {slot[q]}" for q in m) + "\n")
    return int(b.M), float(np.median(e))


def arcore_scale(dataset, t_ns, Rc, C):
    """cross-check only: size of ARCore's tracked motion against the path's, 2 s windows without a jump (metres per metre)"""
    f = os.path.join(dataset, "poses.csv")
    if not os.path.exists(f):
        return None
    try:
        P = np.loadtxt(f, delimiter=",", usecols=(0, 1, 2, 3), ndmin=2)
    except ValueError:
        return None
    P = P[np.argsort(P[:, 0])]
    t, tp, out = t_ns / 1e9 - t_ns[0] / 1e9, (P[:, 0] - t_ns[0]) / 1e9, []
    for a in np.arange(t[0], t[-1] - 2, 1.0):
        i = np.where((t >= a) & (t < a + 2))[0]
        j = np.where((tp >= a - 0.1) & (tp < a + 2.1))[0]
        if len(i) < 6 or len(j) < 40 or np.diff(tp[j]).max() > 0.2 or tp[j[0]] > t[i[0]] or tp[j[-1]] < t[i[-1]]:
            continue
        q = np.stack([np.interp(t[i], tp[j], P[j, 1 + k]) for k in range(3)], 1)
        A, B = C[i] - C[i].mean(0), q - q.mean(0)
        U, S, Vt = np.linalg.svd(B.T @ A)
        d = np.sign(np.linalg.det(U @ Vt))
        s = (S * [1, 1, d]).sum() / max((A ** 2).sum(), 1e-12)
        res = np.sqrt(((B - s * A @ (U @ np.diag([1, 1, d]) @ Vt).T) ** 2).sum(1).mean())
        size = np.sqrt((B ** 2).sum(1).mean())
        if size > 0.03 and res < 0.1 * size:
            out.append(s)
    if len(out) < 3:
        return dict(windows=len(out))
    return dict(windows=len(out), median=float(np.median(out)), p25=float(np.percentile(out, 25)), p75=float(np.percentile(out, 75)))


def vi_path(dataset, work, sfm, out, max_coast=2.0, blind=(), cap=120, log=print, rep=None):
    rep = {} if rep is None else rep
    rep.update(steps_s={}, rounds=[], warnings=[])
    t_all = time.time()
    last = [t_all]

    def lap(name):
        rep["steps_s"][name] = round(time.time() - last[0], 1)
        last[0] = time.time()
        log(f"== {name}: {rep['steps_s'][name]:.0f} s")

    npz = os.path.join(dataset, "imu.npz")
    if not os.path.exists(npz):
        raise Fail("no imu.npz (imu.py): the recording has no gyroscope / accelerometer data")
    z = np.load(npz)
    if len(z["gt"]) < 200 or len(z["at"]) < 200:
        raise Fail("too few IMU samples")
    ft = frame_times(dataset)
    if not ft["ok"]:
        raise Fail(f"no true frame times: {ft['reason']}")
    with open(os.path.join(work, "frames.json")) as fh:
        meta = json.load(fh)
    db = os.path.join(sfm, "database.db")
    c = vt.ro(db)
    ids = {os.path.splitext(n)[0]: i for i, n in c.execute("select image_id, name from images")}
    c.close()
    fr = sorted([f for f in meta["frames"] if f["name"] in ids and f["video_index"] < len(ft["t_ns"])], key=lambda f: f["video_index"])
    if len(fr) < 30:
        raise Fail(f"only {len(fr)} keyframes with features")
    names, vidx = [f["name"] for f in fr], np.array([f["video_index"] for f in fr])
    t_ns, base = ft["t_ns"][vidx], int(ft["t_ns"][vidx[0]])
    t = (t_ns - base) / 1e9
    imu = ImuData((z["gt"] - base) / 1e9, z["g"], (z["at"] - base) / 1e9, z["a"])
    if imu.gt[0] > t[0] + 0.5 or imu.gt[-1] < t[-1] - 0.5 or np.diff(imu.gt).max() > 0.5:
        raise Fail("the IMU does not cover the recording")
    readout = float(np.median(ft["readout_ns"][vidx])) / 1e9
    size, f0 = (int(meta["W"]), int(meta["H"])), float(np.sqrt(meta["fx"] * meta["fy"]))
    index = {n: k for k, n in enumerate(names)}
    blk = np.zeros(len(t), bool)
    for a, b_ in blind:
        blk |= (t >= a) & (t < b_)
    pairs, kp = vt.load_matches(db, index)
    pairs = [p for p in pairs if not (blk[p[0]] or blk[p[1]])]
    log(f"{len(names)} keyframes, {len(pairs)} image pairs, read-out {readout * 1e3:.1f} ms")
    if len(pairs) < 50:
        raise Fail(f"only {len(pairs)} image pairs with matches")
    lap("load")

    gyro = vi.Gyro(imu, t[0] - 1.0, t[-1] + 1.0)
    cal = vi.calibrate(gyro, pairs, kp, t, f0, size, readout, imu)
    if cal is None or cal["median_px"] > 4:
        raise Fail(f"gyro / camera calibration failed ({cal and cal['median_px']})")
    rep["calibration"] = dict(median_px=cal["median_px"], pairs=cal["pairs"], cam=cal["cam"].round(4).tolist(), quarter=cal["quarter"], candidates_px=cal["candidates_px"],
                              ts_ms=(cal["ts"] * 1e3).round(2).tolist(), bias_deg_s=np.degrees(cal["bg"]).round(4).tolist(), readout_ms=readout * 1e3)
    log(f"calibration {rep['calibration']}")
    b = BA(imu, t, cal["cam"], cal["Rci"], size)
    b.cam0 = cal["cam"].copy()
    b.ts = cal["ts"].copy()
    M = F @ cal["Rci"]
    b.bg[:] = M @ cal["bg"]
    b.reint()
    b.R = vi.start_rotations(gyro, imu, t, cal["Rci"], cal["bg"])
    lap("calibrate")

    rays = lambda k, uv: vi.world_rays(b, k, np.asarray(uv, float))
    f_px = float(cal["cam"][0])
    tall = (ft["t_ns"] - base) / 1e9

    def rel_rot(v0, v1):
        return M @ gyro.rel(np.array([tall[v0]]), np.array([tall[v1]]), cal["bg"])[0] @ M.T
    K = np.array([[cal["cam"][0], 0, cal["cam"][2]], [0, cal["cam"][1], cal["cam"][3]], [0, 0, 1.0]])
    near = [p for p in pairs if abs(t[p[0]] - t[p[1]]) < 5]
    far = [p for p in pairs if abs(t[p[0]] - t[p[1]]) >= 5]
    near, st1 = vt.filter_pairs(near, kp, rays, t, f_px)
    psi = vi.correct_heading(b, far, kp)
    far, st2 = vt.filter_pairs(far, kp, rays, t, f_px)
    rep["matches"] = dict(near=st1, far=st2, heading_correction_deg=float(np.degrees(np.ptp(psi))))
    log(f"matches {rep['matches']}")
    lap("matches")
    kt, kk, ku = vt.klt_tracks(os.path.join(dataset, "dataset.mp4"), vidx, rel_rot, K, cache=os.path.join(out, "klt.npz"))
    q = ~blk[kk]
    kt, kk, ku = vt.filter_klt(kt[q], kk[q], ku[q], rays, f_px)
    lap("klt")
    tid, kf, uv = vt.build_tracks(near + far, kp)
    del kp, near, far, pairs
    full = (np.r_[tid, kt + (tid.max() + 1 if len(tid) else 0)], np.r_[kf, kk].astype(int), np.r_[uv, ku], np.r_[np.ones(len(tid)), np.full(len(kt), 1.5)])
    obs = vt.thin(*full, b.N, cap)
    log(f"observations {len(full[0])}, used {len(obs[0])}")

    gp = tuple(x[np.bincount(obs[0])[obs[0]] >= 3] for x in obs)
    b.set_tracks(*gp)
    d, _ = b.rays()
    runs = [vi.global_positions(d, b.kf, b.tid, b.N, b.M, 20, seed) for seed in (0, 1)]
    best = min(runs, key=lambda r: r[3])
    rep["positions_cost"] = [round(float(r[3]), 1) for r in runs]
    C, X, e, cost = vi.global_positions(d, b.kf, b.tid, b.N, b.M, 25, init=(best[0], best[1]))
    log(f"global positions: cost {rep['positions_cost']} -> {cost:.1f}, ray error median {np.median(e) * f_px:.1f} px")
    k = e < 20 / f_px
    lap("positions")
    # shape first, scale later: images and gyro only (accelerometer switched off), started at an ordinary room's depth; then every
    # component's scale from the accelerometer on the refined shape
    dep = np.linalg.norm(X[b.tid[k]] - C[b.kf[k]], axis=1)
    C = C * (2.5 / np.median(dep))
    b.P, b.V = C.copy(), np.gradient(C, b.t, axis=0)
    b.sig_a, b.fv, b.fp, keep_sig = 100.0, 10.0, 10.0, (b.sig_a, b.fv, b.fp)
    for thr, c, n, cam in ((80, 15, 8, 0), (30, 5, 8, 0), (12, 2.5, 10, 1)):
        b.opt_cam, b.opt_calib = bool(cam), False
        retri(b, obs, thr)
        b.solve(n, c=c, tol=5e-4, verbose=False)
        b.V = np.gradient(b.P, b.t, axis=0)
        b.reint()
    b.sig_a, b.fv, b.fp = keep_sig
    e = b.errors()
    log(f"  images + gyro: {len(b.tid)} obs, reprojection median {np.median(e):.2f} p90 {np.percentile(e, 90):.2f} px, gyro step {np.degrees(np.median(np.linalg.norm(b.imu_resid()[0], axis=1))):.3f} deg")
    lab = current_components(b, obs)
    good, cnt = well_seen(b), np.bincount(lab)
    ids_big = [c for c in np.argsort(-cnt) if cnt[c] >= 10]
    if not ids_big:
        raise Fail("no visually connected stretch of keyframes")
    s_c = {c: a for c in ids_big for a in [vi.accel_scale(b, b.P, lab, good & (lab == c))] if a["n"] >= 4 and a["corr"] > 0.5}
    allc = vi.accel_scale(b, b.P, lab, good & np.isin(lab, ids_big))
    ref = float(np.median([a["rma"] for a in s_c.values()])) if s_c else allc["rma"]
    if not np.isfinite(ref):
        raise Fail("no stretch where the accelerometer and the images can be compared (scale unknown)")
    rep["first_scale"] = dict(components=[(int(cnt[c]), round(s_c[c]["rma"], 3), round(s_c[c]["corr"], 2)) if c in s_c else (int(cnt[c]),) for c in ids_big[:12]], ref=ref)
    log(f"  accelerometer scale per component (frames, scale, corr): {rep['first_scale']}")
    l1 = relabel(np.where(cnt[lab] >= 10, lab, lab.max() + 1 + np.arange(b.N)))
    s0, spv = np.full(l1.max() + 1, ref), np.full(l1.max() + 1, 0.7 * ref)
    for c in ids_big:
        if c in s_c:
            s0[l1[np.where(lab == c)[0][0]]] = s_c[c]["rma"]
    P, V, s, _ = vi.align(b, l1, b.P.copy(), s0, spv)
    log(f"join: components (frames, scale / reference) {[(int(cnt[c]), round(float(s[l1[np.where(lab == c)[0][0]]] / ref), 2)) for c in ids_big[:8]]}")
    b.P, b.V = P, V
    b.reint()
    ba_round(b, obs, ROUND, log)
    lap("join")
    run_rounds(b, obs, log, rep)
    lap("rounds")

    starts = []
    for k0 in (1.0, 0.7, 1.4):
        if k0 == 1.0:
            s_ref = b.state()
        else:
            b.restore(s_ref)
            b.P, b.V, b.X = b.P * k0, b.V * k0, b.X * k0
        b.opt_cam = b.opt_calib = True
        b.solve(20, c=2.5, tol=1e-5, lam=1e-7, verbose=False)
        b.reint()
        A, B = b.P - b.P.mean(0), s_ref["P"] - s_ref["P"].mean(0)
        g = well_seen(b)
        acc = vi.accel_scale(b, b.P, np.zeros(b.N, int), g)
        starts.append(dict(start=k0, scale=float(np.sqrt((A ** 2).sum() / (B ** 2).sum())), imu_chi2=float(b.imu_chi2().sum()), reproj=float(np.median(b.errors())),
                           accel=acc, state=b.state()))
        log(f"scale start x{k0}: ends at {starts[-1]['scale']:.3f}, IMU chi2 {starts[-1]['imu_chi2']:.0f}, reprojection {starts[-1]['reproj']:.2f} px, "
            f"accelerometer factor {acc['rma']:.3f} [{acc['low']:.2f} - {acc['high']:.2f}], corr {acc['corr']:.2f}")
    w = min(starts, key=lambda s_: s_["imu_chi2"])
    b.restore(w["state"])
    sc = np.array([s_["scale"] for s_ in starts]) / w["scale"]
    acc = w["accel"]
    spread = float(sc.max() / sc.min() - 1)
    unc = max(spread / 2, abs(np.log(acc["high"] / acc["low"])) / 2 if acc["n"] >= 5 and acc["low"] > 0 else 0.5, abs(np.log(acc["rma"])) if acc["n"] >= 5 else 0.5)
    rep["scale"] = dict(kept_start=w["start"], starts=[{k_: v_ for k_, v_ in s_.items() if k_ != "state"} for s_ in starts], starts_agree=spread < 0.05,
                        accel_factor=acc["rma"], accel_interval=[acc["low"], acc["high"]], accel_corr=acc["corr"], uncertainty=round(float(unc), 3))
    if spread >= 0.05:
        rep["warnings"].append(f"scale: the starts end {100 * spread:.0f} % apart, the one with the lowest IMU cost was kept")
    check_accel_scale(acc)
    if not rep.get("rounds_converged"):
        rep["warnings"].append("scale: the components' scales did not converge in the rounds")
    if acc["n"] < 8 or acc["corr"] < 0.8:
        rep["warnings"].append(f"scale: little motion the accelerometer can measure ({acc['n']} windows, correlation {acc['corr']:.2f})")
    lap("scale")

    retri(b, obs, 8)
    good = well_seen(b)
    lab = current_components(b, obs)
    cnt = np.bincount(lab)
    use = well_supported_spans(t, good, max_coast)
    rep["imu_only"] = [n for n, u, g in zip(names, use, good) if u and not g]
    rep["left_out"] = [n for n, u in zip(names, use) if not u]
    gaps = []
    tg = np.where(good)[0]
    for i, j in zip(tg[:-1], tg[1:]):
        if t[j] - t[i] > 1.5 or (lab[i] != lab[j] and t[j] - t[i] > 0.4):
            gaps.append([round(float(t[i]), 1), round(float(t[j]), 1), bool(lab[i] != lab[j])])
    rep["gaps_without_images"] = gaps
    rep["components"] = [dict(frames=int(cnt[c]), t0=round(float(t[lab == c].min()), 1), t1=round(float(t[lab == c].max()), 1)) for c in np.argsort(-cnt) if cnt[c] >= 10]
    rR, _, rP, *_ = b.imu_resid()
    rep["imu_step"] = dict(rot_deg_median=float(np.degrees(np.median(np.linalg.norm(rR, axis=1)))), rot_deg_max=float(np.degrees(np.linalg.norm(rR, axis=1).max())),
                           pos_mm_median=float(1e3 * np.median(np.linalg.norm(rP, axis=1))), pos_mm_max=float(1e3 * np.linalg.norm(rP, axis=1).max()))
    Rc, C = b.out_poses()
    rep["camera"] = dict(params=b.cam.round(5).tolist(), ts_ms=(b.ts * 1e3).round(2).tolist(), lever_m=b.l.round(4).tolist(), readout_ms=readout * 1e3)
    rep["path_rotation_vs_gyro_start_deg"] = float(np.degrees(np.median(np.linalg.norm(Log(np.swapaxes(b.R[:-1], 1, 2) @ b.R[1:]) - Log(b.pre.dR), axis=1))))
    rep["arcore"] = arcore_scale(dataset, t_ns[good], Rc[good], C[good])
    np.savez_compressed(os.path.join(out, "state.npz"), t_ns=t_ns, names=np.array(names), good=good, use=use, lab=lab, C=C, Rc=Rc, imu_P=b.P, imu_V=b.V)
    model = os.path.join(out, "model")
    rep["points"], rep["points_error_px"] = write_model(b, use, names, [ids[n] for n in names], full, model)
    rep.update(keyframes=len(names), placed=int(use.sum()), well_seen=int(good.sum()))
    lap("write")
    check(dataset, [dict(name=n, pts=float(x)) for n, x in zip(names, t)], model, base, rep)
    rep["total_s"] = round(time.time() - t_all, 1)
    log(f"placed {rep['placed']} of {rep['keyframes']} ({rep['well_seen']} well seen), confirmed {rep['camera_check']['confirmed']}; scale uncertainty "
        f"{100 * unc:.0f} %; {rep['total_s']:.0f} s")
    return rep


def check(dataset, frames, model, t0_ns, rep, min_share=0.9, min_frames=30):
    """camera_check.py with the true times; Fail when the result does not pass"""
    from camera_check import camera_check
    from gyro_check import read_images_txt
    r = camera_check(dataset, frames, read_images_txt(model), t0_ns)
    rep["camera_check"] = r
    if r["frames"] < min_frames or r["confirmed"] < min_share * r["frames"]:
        raise Fail(f"camera_check: only {r['confirmed']} of {r['frames']} frames confirmed by gravity and gyro")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dataset"); ap.add_argument("work"); ap.add_argument("sfm"); ap.add_argument("out")
    ap.add_argument("--max_coast", type=float, default=2.0, help="s; frames without image support further from a supported one are left out")
    ap.add_argument("--blind", default="", help="test only: 'a-b,c-d' s; image measurements of these stretches are thrown away")
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    import cv2
    cv2.setNumThreads(3)
    blind = [tuple(map(float, x.split("-"))) for x in a.blind.split(",") if x]
    rep, rc = dict(dataset=os.path.abspath(a.dataset), blind=blind), 0
    try:
        vi_path(a.dataset, a.work, a.sfm, out, a.max_coast, blind, log=lambda s: print(s, flush=True), rep=rep)
        rep["ok"] = True
    except (Fail, ValueError, np.linalg.LinAlgError, RuntimeError, MemoryError, OSError) as e:
        rep["ok"], rep["reason"], rc = False, f"{type(e).__name__}: {e}", 1
        if not isinstance(e, Fail):
            import traceback
            traceback.print_exc()
        m = os.path.join(out, "model")
        if os.path.isdir(m):                                    # never leave a model behind that did not pass
            os.replace(m, os.path.join(out, "model_failed")) if not os.path.exists(os.path.join(out, "model_failed")) else None
    with open(os.path.join(out, "vi_path.json"), "w") as fh:
        json.dump(rep, fh, indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
    if rc:
        print(f"vi_path failed: {rep['reason']}", flush=True)
    return rc


if __name__ == "__main__":
    sys.exit(main())
