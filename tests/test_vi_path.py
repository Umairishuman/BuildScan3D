"""vi_path.py's parts on a synthetic walk in a box: IMU arithmetic, filter, positions, scale from the accelerometer, BA, clean failure."""
import json
import os
import sqlite3

import numpy as np
import pytest
from scipy.spatial.transform import Rotation as R

import vi_init as vi
import vi_path
import vi_tracks as vt
from vi_ba import BA, F, G, ImuData, project

RCI = R.from_euler("z", 90, degrees=True).as_matrix()
CAM = np.array([1500.0, 1500, 960, 540, 0.05, -0.1, 0, 0])


def pos(t):
    return np.stack([1.2 * np.sin(0.5 * t) + 0.15 * np.sin(2.1 * t), 0.1 * np.sin(1.7 * t), 0.9 * np.cos(0.6 * t) + 0.15 * np.cos(2.4 * t)], -1)


def rot(t):                                                            # camera (OpenCV) -> world, +Y up
    gl = R.from_euler("YXZ", np.c_[60 * np.sin(0.3 * t) + 4 * t, 10 * np.sin(0.7 * t), 5 * np.sin(0.9 * t)], degrees=True).as_matrix()
    return gl @ F


@pytest.fixture(scope="module")
def scene():
    h = 1e-3
    ti = np.arange(-1.5, 23.5, 0.005)
    w = R.from_matrix(np.swapaxes(rot(ti - h), 1, 2) @ rot(ti + h)).as_rotvec() / (2 * h)
    a = (pos(ti + h) - 2 * pos(ti) + pos(ti - h)) / h ** 2 - G
    M = F @ RCI                                                        # IMU axes -> camera axes
    f = np.einsum("nji,nj->ni", rot(ti), a)
    rng = np.random.default_rng(0)
    imu = ImuData(ti, w @ M + rng.normal(0, 0.002, w.shape), ti, f @ M + rng.normal(0, 0.01, f.shape))
    t = np.arange(0, 22, 0.2)
    X = rng.uniform([-3, -1.5, -3], [3, 1.5, 3], (900, 3))
    k = np.argmax(np.abs(X / [3, 1.5, 3]), 1)                          # onto the walls of the box
    X[np.arange(900), k] = np.sign(X[np.arange(900), k]) * np.array([3, 1.5, 3])[k]
    tid, kf, uv = [], [], []
    for i, (Ri, p) in enumerate(zip(rot(t), pos(t))):
        x = (X - p) @ Ri
        ok = x[:, 2] > 0.3
        q = np.full((900, 2), -1.0)
        q[ok] = project(x[ok], CAM)[0]
        ok &= (np.abs(x[:, 0]) < 0.62 * x[:, 2]) & (np.abs(x[:, 1]) < 0.36 * x[:, 2])
        tid.append(np.where(ok)[0]); kf.append(np.full(ok.sum(), i)); uv.append(q[ok])
    tid, kf, uv = np.concatenate(tid), np.concatenate(kf), np.concatenate(uv) + rng.normal(0, 0.5, (sum(map(len, uv)), 2))
    n = np.bincount(tid, minlength=900)[tid] >= 3
    obs = np.unique(tid[n], return_inverse=True)[1], kf[n], uv[n], np.ones(n.sum())
    return imu, t, obs


def make(scene):
    imu, t, obs = scene
    b = BA(imu, t, CAM, RCI)
    b.ts[:] = 0
    b.R = rot(t)
    b.P = pos(t) - pos(t)[0]
    b.V = np.gradient(b.P, t, axis=0)
    b.set_tracks(*obs)
    b.triangulate()
    return b


def test_preintegration_matches_the_motion(scene):
    b = make(scene)
    b.V = (pos(b.t + 1e-3) - pos(b.t - 1e-3)) / 2e-3
    rR, rV, rP, *_ = b.imu_resid()
    assert np.degrees(np.abs(rR)).max() < 0.1 and np.abs(rV).max() < 0.02 and np.abs(rP).max() < 0.004


def test_gyro_lookup_and_bias(scene):
    imu, t, _ = scene
    M = F @ RCI
    bg = np.array([0.01, -0.02, 0.015])
    g = vi.Gyro(ImuData(imu.gt, imu.g + bg, imu.at, imu.a), -1, 23)
    for wrong, limit in ((bg, 0.4), (np.zeros(3), None)):
        rel = M @ g.rel(t[:40], t[10:50], wrong) @ M.T
        e = np.degrees(R.from_matrix(np.swapaxes(rot(t[:40]), 1, 2) @ rot(t[10:50])).inv() * R.from_matrix(rel)).__abs__() if False else \
            np.degrees((R.from_matrix(np.swapaxes(rot(t[:40]), 1, 2) @ rot(t[10:50])).inv() * R.from_matrix(rel)).magnitude())
        assert (e.max() < limit) if limit else (np.median(e) > 1.5)


def test_accelerometer_scale(scene):
    b = make(scene)
    a = vi.accel_scale(b, b.P * 0.5, np.zeros(b.N, int), np.ones(b.N, bool))
    assert a["corr"] > 0.95 and abs(a["rma"] / 2 - 1) < 0.06 and a["low"] <= a["rma"] <= a["high"]
    assert vi.accel_scale(b, b.P, np.arange(b.N), np.ones(b.N, bool))["n"] == 0     # no window inside one component


def test_components_are_joined_by_the_imu(scene):
    """two stretches without common points, each with its own scale and origin, come back into one metric path"""
    b = make(scene)
    C = b.P.copy()
    lab = np.repeat([0, 1, 2], [50, 3, b.N - 53])
    C[:50] = C[:50] * 0.4 + [5, 1, 2]
    C[53:] = C[53:] * 2.5 - [3, 0, 1]
    P, V, s, e = vi.align(b, lab, C, np.array([1.5, 1, 0.6]), np.array([1.5, 1, 0.6]))
    assert abs(s[0] * 0.4 - 1) < 0.08 and abs(s[2] * 2.5 - 1) < 0.08
    assert np.linalg.norm((P - P[0]) - (b.P - b.P[0]), axis=1).max() < 0.25


def test_ba_recovers_scale_and_positions(scene):
    b = make(scene)
    truth = b.P.copy()
    rng = np.random.default_rng(1)
    b.P = truth * 1.35 + rng.normal(0, 0.03, truth.shape)
    b.V = np.gradient(b.P, b.t, axis=0)
    b.opt_cam = b.opt_calib = False
    b.triangulate()
    b.solve(10, c=20, verbose=False)
    b.solve(10, c=3, verbose=False)
    s, e = np.linalg.norm(b.P - b.P.mean(0)) / np.linalg.norm(truth - truth.mean(0)), np.median(b.errors())
    assert abs(s - 1) < 0.05 and e < 1.0


def test_global_positions_from_random_start(scene):
    b = make(scene)
    d, _ = b.rays()
    C, X, e, _ = vi.global_positions(d, b.kf, b.tid, b.N, b.M, 30, seed=3)
    A, B = C - C.mean(0), b.P - b.P.mean(0)
    U, S, Vt = np.linalg.svd(B.T @ A)
    Rr = U @ np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))]) @ Vt
    s = np.trace(Rr.T @ B.T @ A) / (A ** 2).sum()
    assert np.median(np.linalg.norm(B - s * A @ Rr.T, axis=1)) < 0.05


def test_calibration_from_pairs_only(scene):
    imu, t, obs = scene
    tid, kf, uv, _ = obs
    kp, at = {}, {}
    for i in range(len(t)):
        m = kf == i
        kp[i], at[i] = uv[m].astype(np.float32), {p: k for k, p in enumerate(tid[m])}
    pairs = []
    for i in range(len(t)):
        for d in (1, 2, 4):
            if i + d < len(t):
                c = sorted(set(at[i]) & set(at[i + d]))
                if len(c) >= 20:
                    pairs.append((i, i + d, np.array([[at[i][p], at[i + d][p]] for p in c])))
    r = vi.calibrate(vi.Gyro(imu, -1, 23), pairs, kp, t, 1620.0, (1920, 1080), 0.0, imu)    # focal length 8 % off
    assert r["quarter"] == 90 and r["median_px"] < 1.5
    assert abs(r["cam"][0] / 1500 - 1) < 0.02 and np.abs(np.degrees(r["bg"])).max() < 0.3
    good = vt.filter_pairs(pairs, kp, lambda k, p: vi.world_rays(make(scene), k, np.asarray(p, float)), t, 1500.0)[1]
    rng = np.random.default_rng(0)
    wrong = [(i, j, np.c_[m[:, 0], rng.permutation(m[:, 1])]) for i, j, m in pairs]
    bad = vt.filter_pairs(wrong, kp, lambda k, p: vi.world_rays(make(scene), k, np.asarray(p, float)), t, 1500.0)[1]
    assert good["kept"] > 0.95 * len(pairs) and bad["kept"] < 0.1 * len(pairs)


def test_tracks_and_thinning():
    kp = {0: np.zeros((5, 2), np.float32), 1: np.ones((5, 2), np.float32), 2: np.full((5, 2), 2.0, np.float32)}
    pairs = [(0, 1, np.array([[0, 0], [1, 1], [2, 2]])), (1, 2, np.array([[0, 3], [1, 1]])), (0, 2, np.array([[0, 4]]))]
    tid, kf, uv = vt.build_tracks(pairs, kp)                           # the first track meets image 2 twice: those two are dropped
    assert sorted(np.bincount(tid).tolist()) == [2, 2, 3]
    assert (uv[:, 0] == kf).all()
    t = np.repeat(np.arange(300), 4)
    k = np.tile([0, 1, 2, 3], 300)
    o = vt.thin(t, k, np.zeros((1200, 2)), np.ones(1200), 4, cap=50)
    assert 50 <= np.bincount(o[1]).max() <= 60


def test_static_points_are_cut(scene):
    b = make(scene)
    tid = np.repeat(np.arange(30), 2)
    kf = np.tile([0, 5], 30)
    uv = np.repeat(np.random.default_rng(0).uniform(300, 800, (30, 2)), 2, 0)       # same pixel although the camera turned
    assert len(vt.filter_klt(tid, kf, uv, lambda k, p: vi.world_rays(b, k, p), 1500.0)[0]) == 0


def test_spans_and_missing_imu(tmp_path):
    t = np.arange(0, 10, 0.5)
    good = (t < 3) | (t > 8)
    use = vi_path.well_supported_spans(t, good, 2.0)
    assert use[t < 3].all() and not use[(t > 4.6) & (t < 6.4)].any()
    (tmp_path / "w").mkdir()
    (tmp_path / "w" / "frames.json").write_text(json.dumps(dict(W=1920, H=1080, fx=1500, fy=1500, frames=[])))
    with pytest.raises(vi_path.Fail, match="imu.npz"):
        vi_path.vi_path(str(tmp_path), str(tmp_path / "w"), str(tmp_path), str(tmp_path))


def test_failure_leaves_a_reason_and_exit_code(tmp_path, monkeypatch):
    out = tmp_path / "out"
    (out / "model").mkdir(parents=True)
    monkeypatch.setattr("sys.argv", ["vi_path.py", str(tmp_path), str(tmp_path), str(tmp_path), str(out)])
    assert vi_path.main() == 1
    r = json.loads((out / "vi_path.json").read_text())
    assert r["ok"] is False and "imu" in r["reason"]
    assert not (out / "model").exists()


def test_check_refuses_a_model_the_gyro_contradicts(monkeypatch):
    import camera_check
    import gyro_check
    monkeypatch.setattr(gyro_check, "read_images_txt", lambda m: {})
    monkeypatch.setattr(camera_check, "camera_check", lambda *a, **k: dict(frames=100, confirmed=80))
    with pytest.raises(vi_path.Fail, match="80 of 100"):
        vi_path.check("", [], "", 0, {})


def test_database_is_opened_read_only(tmp_path):
    f = str(tmp_path / "database.db")
    c = sqlite3.connect(f)
    c.executescript("create table images(image_id int, name text); create table two_view_geometries(pair_id int, rows int, data blob);"
                    "create table keypoints(image_id int, rows int, cols int, data blob)")
    c.execute("insert into images values (1, 'a.jpg'), (2, 'b.jpg')")
    c.execute("insert into two_view_geometries values (?, 20, ?)", (vt.PAIR + 2, np.arange(40, dtype=np.uint32).reshape(20, 2).tobytes()))
    for i in (1, 2):
        c.execute("insert into keypoints values (?, 40, 2, ?)", (i, np.zeros((40, 2), np.float32).tobytes()))
    c.commit()
    c.close()
    before = os.path.getmtime(f)
    pairs, kp = vt.load_matches(f, dict(a=0, b=1), max_rows=15)
    assert len(pairs) == 1 and pairs[0][:2] == (0, 1) and len(pairs[0][2]) == 15 and len(kp[0]) == 40
    assert os.path.getmtime(f) == before and os.listdir(tmp_path) == ["database.db"]


@pytest.mark.parametrize("factor, fails", [(1.0015, False), (1.025, False), (0.96, False), (1.21, True), (0.9, True)])
def test_a_model_its_accelerometer_disagrees_with_fails(factor, fails):
    import vi_path
    acc = dict(n=150, rma=factor)
    if fails:
        with pytest.raises(vi_path.Fail, match="accelerometer"):
            vi_path.check_accel_scale(acc)
    else:
        vi_path.check_accel_scale(acc)
    vi_path.check_accel_scale(dict(n=2, rma=2.0))                    # too few windows to judge: no verdict

