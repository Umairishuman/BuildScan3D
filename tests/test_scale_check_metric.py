"""scale_check_metric.py on a synthetic recording with a known scale error: re-anchors, NaN rows, missing IMU / depth."""
import json
import os
import sys

import numpy as np
import pytest
from scipy.spatial.transform import Rotation as R

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "arcore3dgs"))
import scale_check_metric as scm  # noqa: E402

T0 = 1_000_000_000_000
DUR = 120.0
RCI = R.from_euler("xyz", [1.0, -0.7, 89.0], degrees=True).as_matrix()      # IMU -> camera (OpenGL)
LEVER = np.array([0.03, 0.05, 0.0])


def position(t):
    """hand-held walk in a room: slow laps plus body sway"""
    w = 2 * np.pi
    return np.stack([1.5 * np.sin(w * t / 31) + 0.04 * np.sin(w * 0.9 * t) + 0.02 * np.sin(w * 1.7 * t + 1),
                     0.1 * np.sin(w * t / 13) + 0.03 * np.sin(w * 1.3 * t),
                     1.2 * np.cos(w * t / 23) + 0.04 * np.sin(w * 0.7 * t + 2) + 0.02 * np.sin(w * 1.5 * t)], -1)


def rotation(t):
    w = 2 * np.pi
    return R.from_euler("YXZ", np.stack([w * t / 40 + 0.15 * np.sin(w * 0.4 * t), 0.2 * np.sin(w * t / 17) + 0.03 * np.sin(w * 0.8 * t),
                                         0.05 * np.sin(w * t / 9)], -1))


def make(tmp, scale=0.98, arcore_scale=1.0, jumps=(), nan_rows=False, imu=True, depth=False, points=False, clock=0.0, noise=0.002,
         losses=(), seed=0):
    """a recording and an exported model that is `scale` times the true size (so the right factor is 1 / scale)"""
    rng = np.random.default_rng(seed); ds, wk = os.path.join(str(tmp), "ds"), os.path.join(str(tmp), "work"); os.makedirs(ds); os.makedirs(wk)
    tp = np.arange(0, DUR, 1 / 30); P = arcore_scale * position(tp) + rng.normal(0, 0.001, (len(tp), 3)); q = rotation(tp).as_matrix()
    for tj, yaw, d in jumps:                                  # ARCore moves its world: yaw about the room's origin and a shift
        k = tp >= tj; Y = R.from_euler("Y", yaw, degrees=True).as_matrix(); P[k] = P[k] @ Y.T + np.array(d); q[k] = Y @ q[k]
    with open(os.path.join(ds, "poses.csv"), "w") as f:
        for i, t in enumerate(tp):
            if any(a <= t < b for a, b in losses):
                continue
            v = list(P[i]) + list(R.from_matrix(q[i]).as_quat())
            if nan_rows and i % 50 == 7:
                v[1] = float("nan")
            f.write(",".join([str(T0 + int(round(t * 1e9)))] + [repr(float(x)) for x in v] + ["1500.0", "1500.0", "960.0", "540.0"]) + "\n")
        if nan_rows:
            f.write("1000001,broken\n" + str(T0 + 5) + ",1.0,2.")
    with open(os.path.join(ds, "tracking.csv"), "w") as f:
        for t in tp:
            f.write(f"{T0 + int(round(t * 1e9))},{'PAUSED' if any(a <= t < b for a, b in losses) else 'TRACKING'},NONE\n")
    t = np.arange(0.5, DUR - 0.5, 0.2); C = position(t + clock); Rc = rotation(t + clock).as_matrix()
    yaw = R.from_euler("Y", 33, degrees=True).as_matrix(); M = np.tile(np.eye(4), (len(t), 1, 1)); M[:, :3, :3] = yaw @ Rc
    M[:, :3, 3] = scale * (C @ yaw.T) + np.array([0.3, 0.1, -2]) + rng.normal(0, noise, C.shape)
    K = [1500.0, 1500.0, 960.0, 540.0]
    fr = [dict(name=f"frame_{i:05d}", video_index=i, pts=float(x), c2w=m.tolist(), c2w_arcore=None) for i, (x, m) in enumerate(zip(t, M))]
    for i in range(0, len(fr), 3):
        fr[i]["c2w_arcore"] = np.full((4, 4), np.nan).tolist()
    json.dump(dict(W=1920, H=1080, fx=K[0], fy=K[1], cx=K[2], cy=K[3], pose_offset=0.0, frames=fr, sfm=dict(sim3_scale=1.0)),
              open(os.path.join(wk, "frames.json"), "w"))
    if imu:
        h = 1 / 200; ti = np.arange(-0.5, DUR + 0.5, h); Rw = rotation(ti); Rib = Rw.as_matrix() @ RCI
        pi = position(ti) + np.einsum("nij,j->ni", Rib, LEVER); e = 1e-3
        pos = lambda x: position(x) + np.einsum("nij,j->ni", rotation(x).as_matrix() @ RCI, LEVER)      # noqa: E731
        acc = (pos(ti + e) - 2 * pi + pos(ti - e)) / e ** 2 + np.array([0, 9.81, 0])
        f_b = np.einsum("nji,nj->ni", Rib, acc) + np.array([0.05, -0.03, 0.08]) + rng.normal(0, 0.03, (len(ti), 3))
        w_c = (rotation(ti - e).inv() * rotation(ti + e)).as_rotvec() / (2 * e)
        np.savez(os.path.join(ds, "imu.npz"), gt=(T0 + np.round(ti * 1e9)).astype(np.int64), at=(T0 + np.round(ti * 1e9)).astype(np.int64),
                 g=w_c @ RCI + np.array([0.002, -0.001, 0.001]) + rng.normal(0, 0.002, (len(ti), 3)), a=f_b)
    if depth or points:
        X = rng.uniform(-1, 1, (4000, 3)); X /= np.abs(X).max(1, keepdims=True); X = X * [4, 2, 4]            # a box around the walk
        Xm = scale * (X @ yaw.T) + np.array([0.3, 0.1, -2]); cam, pt, uv = [], [], []
        for i in range(len(t)):
            p, z = scm.project(Xm, M[i], K); k = np.where(np.isfinite(z) & (p[:, 0] > 0) & (p[:, 0] < 1920) & (p[:, 1] > 0) & (p[:, 1] < 1080))[0]
            cam += [i] * len(k); pt += list(k); uv.append(p[k])
        np.savez(os.path.join(wk, "sparse.npz"), X=Xm, cam=np.array(cam), pt=np.array(pt), uv=np.concatenate(uv))
    if depth:
        os.makedirs(os.path.join(ds, "depth")); open(os.path.join(ds, "depth", "size.txt"), "w").write("160 90\n")
        u, v = np.meshgrid((np.arange(160) + .5) * 12, (np.arange(90) + .5) * 12); ray = np.stack([(u - 960) / 1500, -(v - 540) / 1500, -np.ones_like(u)], -1)
        for tt in np.arange(1.0, 100, 1.0):
            i = int(round(tt * 30)); d = ray @ rotation(tp[i:i + 1]).as_matrix()[0].T; c = position(tp[i:i + 1])[0]
            with np.errstate(divide="ignore"):
                s = np.where(d > 0, (np.array([4, 2, 4]) - c) / d, (-np.array([4, 2, 4]) - c) / d).min(-1)
            n = str(T0 + int(round(tp[i] * 1e9))); (s * 1000).astype("<u2").tofile(os.path.join(ds, "depth", n + ".depth"))
            np.full(160 * 90, 255, "u1").tofile(os.path.join(ds, "depth", n + ".conf"))
    if points:
        with open(os.path.join(ds, "points.csv"), "w") as f:
            for tt in np.arange(1.0, 100, 0.5):
                i = int(round(tt * 30)); c2w = np.eye(4); c2w[:3, :3] = rotation(tp[i:i + 1]).as_matrix()[0]; c2w[:3, 3] = position(tp[i:i + 1])[0]
                p, z = scm.project(X, c2w, K); k = np.where(np.isfinite(z) & (p[:, 0] > 0) & (p[:, 0] < 1920) & (p[:, 1] > 0) & (p[:, 1] < 1080))[0][:60]
                for j in k:
                    f.write(f"{T0 + int(round(tp[i] * 1e9))},{X[j, 0]},{X[j, 1]},{X[j, 2]},{j},0.6\n")
                f.write(f"{T0 + int(round(tp[i] * 1e9))},NaN,NaN,NaN,7017,NaN\n")
    return ds, wk


@pytest.mark.parametrize("scale", [1.0, 0.97, 1.04])
def test_known_scale_every_source(tmp_path, scale):
    ds, wk = make(tmp_path, scale=scale, depth=True, points=True)
    r = scm.check(ds, wk)
    for n, tol in (("sim3", 0.003), ("windows", 0.003), ("segments", 0.003), ("depth", 0.02), ("points", 0.01), ("imu", 0.015)):
        assert r["sources"][n] is not None, n
        assert r["sources"][n]["factor"] * scale == pytest.approx(1.0, abs=tol), n
    assert r["combined"]["factor"] * scale == pytest.approx(1.0, abs=0.006)
    assert r["verdict"].startswith("ok") == (scale == 1.0)
    assert r["combined"]["sigma"] >= scm.SYS_ARCORE


def test_imu_is_independent_of_arcore_scale(tmp_path):
    """ARCore 3 % too large: its sources follow it, the accelerometer does not; being weak it hardly moves the mean"""
    ds, wk = make(tmp_path, scale=1.0, arcore_scale=1.03)
    r = scm.check(ds, wk)
    assert r["sources"]["windows"]["factor"] == pytest.approx(1.03, abs=0.004)
    assert r["sources"]["sim3"]["factor"] == pytest.approx(1.03, abs=0.004)
    assert r["sources"]["imu"]["factor"] == pytest.approx(1.0, abs=0.015)
    assert r["combined"]["weights"][-1] < 0.1 and r["combined"]["sigma"] >= scm.SYS_ARCORE


def test_imu_not_pulled_down_by_sfm_noise(tmp_path):
    """8 mm noise in the SfM path: plain least squares reads too small, the instrument does not"""
    ds, wk = make(tmp_path, scale=1.0, noise=0.008)
    s = scm.check(ds, wk)["sources"]["imu"]
    assert s["instrument"] == "arcore"
    assert s["forward"] < 0.97
    assert s["factor"] == pytest.approx(1.0, abs=0.025)
    assert s["time_offset_ms"] == pytest.approx(0, abs=4)


def test_reanchors(tmp_path):
    ds, wk = make(tmp_path, scale=0.98, jumps=[(40.0, 25, (1.0, 0.1, -0.5)), (80.0, -10, (-0.3, 0.0, 0.6))])
    r = scm.check(ds, wk)
    assert r["segments"] == 3 and len(r["arcore_cuts"]) == 2
    assert r["sources"]["windows"]["factor"] == pytest.approx(1 / 0.98, abs=0.003)
    assert r["sources"]["segments"]["factor"] == pytest.approx(1 / 0.98, abs=0.003)
    assert len(r["sources"]["segments"]["per_segment"]) == 3


def test_reanchor_hidden_in_a_tracking_loss(tmp_path):
    ds, wk = make(tmp_path, scale=1.02, jumps=[(60.0, 20, (0.8, 0, 0.4))], losses=[(58.0, 61.0)])
    r = scm.check(ds, wk)
    assert r["segments"] >= 2
    assert r["sources"]["windows"]["factor"] == pytest.approx(1 / 1.02, abs=0.003)


def test_small_drift_between_frames_becomes_a_cut(tmp_path):
    """a re-anchor smaller than the speed limit of one frame is seen against the model"""
    t = np.arange(0, 20, 0.2); M = np.tile(np.eye(4), (len(t), 1, 1)); M[:, :3, 3] = position(t); A = M.copy(); A[50:, 0, 3] += 0.4
    seg = scm.segment_ids(t, M, A, np.zeros(0))
    assert seg[0] == 0 and seg[-1] == 1 and (np.diff(seg) == 1).sum() == 1


def test_nan_rows_and_nan_poses(tmp_path):
    ds, wk = make(tmp_path, scale=0.98, nan_rows=True)
    r = scm.check(ds, wk)
    assert r["sources"]["windows"]["factor"] == pytest.approx(1 / 0.98, abs=0.003)
    t = np.arange(0, 60, 0.2); M = np.tile(np.eye(4), (len(t), 1, 1)); M[:, :3, 3] = position(t); A = M.copy(); A[::4] = np.nan
    seg = scm.segment_ids(t, M, A, np.zeros(0))
    assert (seg[::4] == -1).all() and (seg[1::4] == 0).all()
    assert scm.source_windows(t, M, A, seg)["factor"] == pytest.approx(1.0, abs=1e-6)


def test_missing_imu_depth_points(tmp_path):
    ds, wk = make(tmp_path, imu=False)
    r = scm.check(ds, wk)
    assert r["sources"]["imu"] is None and r["sources"]["depth"] is None and r["sources"]["points"] is None
    assert set(r["combined"]["sources"]) == {"sim3", "windows", "segments"}
    assert r["combined"]["sigma"] >= scm.SYS_ARCORE


def test_nothing_usable(tmp_path):
    ds, wk = make(tmp_path, imu=False); os.remove(os.path.join(ds, "poses.csv"))
    r = scm.check(ds, wk)                                     # no poses.csv: the (missing / NaN) frames.json poses are left
    assert r["combined"] is None and r["verdict"].startswith("unknown")
    json.dump(dict(frames=[]), open(os.path.join(wk, "frames.json"), "w"))
    assert scm.check(ds, wk)["combined"] is None


def test_imu_without_arcore(tmp_path):
    """no ARCore at all: scale from the accelerometer alone, with its wider error"""
    ds, wk = make(tmp_path, scale=0.95)
    with open(os.path.join(ds, "poses.csv")) as f:            # only the first two poses survive (they define the clock)
        L = f.readlines()[:2]
    with open(os.path.join(ds, "poses.csv"), "w") as f:
        f.writelines(L)
    r = scm.check(ds, wk)
    assert r["sources"]["windows"] is None and r["sources"]["sim3"] is None and r["sources"]["imu"]["instrument"].startswith("none")
    assert r["sources"]["imu"]["factor"] == pytest.approx(1 / 0.95, abs=0.03)
    assert r["combined"]["sources"] == ["imu"] and r["combined"]["sigma"] >= scm.FLOOR["imu"]


def test_clock_offset_is_found(tmp_path):
    ds, wk = make(tmp_path, scale=1.0, clock=0.06)
    r = scm.check(ds, wk)
    assert r["clock_offset_ms"] == pytest.approx(60, abs=5)
    assert r["sources"]["imu"]["time_offset_ms"] == pytest.approx(60, abs=5)
    assert r["combined"]["factor"] == pytest.approx(1.0, abs=0.006)


def test_broken_model_part_is_left_out(tmp_path):
    """10 % of the SfM path shrunk 3x (a wrong sub-model): the windows there do not count"""
    ds, wk = make(tmp_path, scale=1.0); m = json.load(open(os.path.join(wk, "frames.json")))
    a = np.array(m["frames"][200]["c2w"])[:3, 3]
    for x in m["frames"][200:260]:
        c = np.array(x["c2w"]); c[:3, 3] = a + (c[:3, 3] - a) / 3; x["c2w"] = c.tolist()
    json.dump(m, open(os.path.join(wk, "frames.json"), "w"))
    assert scm.check(ds, wk)["sources"]["windows"]["factor"] == pytest.approx(1.0, abs=0.004)


def test_sources_that_disagree_widen_the_sigma():
    ok = {n: dict(factor=1.0, sigma=0.002) for n in ("sim3", "windows", "segments")}; bad = dict(ok, windows=dict(factor=1.06, sigma=0.002))
    a, b = scm.combine(ok), scm.combine(bad)
    assert a["sigma"] < 0.008 and b["sigma"] > 2 * a["sigma"] and b["birge"] > 3
    assert scm.verdict(a).startswith("ok") and not scm.verdict(b).startswith("WRONG")


def test_verdicts():
    v = lambda f, s: scm.verdict(dict(factor=f, sigma=s)).split(":")[0]      # noqa: E731
    assert [v(1.0, .005), v(1.02, .005), v(1.08, .005), v(0.5, .05), v(1.0, .05)] == ["ok", "offset", "WRONG SCALE", "unsure", "unsure"]
    assert "probably wrong" in scm.verdict(dict(factor=0.5, sigma=.05))
    assert scm.combine({n: None for n in scm.FLOOR}) is None and scm.verdict(None).startswith("unknown")


def test_bootstrap_needs_blocks():
    assert np.isnan(scm.block_bootstrap(np.arange(10.0), 20.0, lambda r: 1.0))
    c = scm.combine(dict(sim3=dict(factor=1.0, sigma=float("nan"))))
    assert 0.05 < c["sigma"] < 0.06 and scm.verdict(c).startswith("unsure") and c["sources"] == ["sim3"]


def test_sim3_refuses_a_collapsed_fit():
    """ARCore poses unrelated to the model, with one long stand-still: RANSAC's best scale is ~0, not a measurement"""
    rng = np.random.default_rng(1); t = np.arange(0, 60, 0.2); M = np.tile(np.eye(4), (len(t), 1, 1)); M[:, :3, 3] = 5 * position(t)
    A = M.copy(); A[:, :3, 3] = rng.normal(0, 2, (len(t), 3)); A[:120, :3, 3] = [1, 0, 1]
    assert scm.source_sim3(t, M, A) is None


def test_symmetric_fit():
    rng = np.random.default_rng(0); S = rng.normal(0, 1, (200, 3)); Y = R.from_euler("Y", 40, degrees=True).as_matrix()
    D = 1.3 * S @ Y.T + [1, 2, 3] + rng.normal(0, 0.05, S.shape)
    k, Ry, t = scm.fit_yaw(S, D); k2, _, _ = scm.fit_yaw(D, S)
    assert k == pytest.approx(1.3, abs=0.01) and k * k2 == pytest.approx(1.0, abs=1e-9) and np.allclose(Ry, Y, atol=0.02)


def test_cli_writes_json(tmp_path):
    ds, wk = make(tmp_path); out = os.path.join(str(tmp_path), "o.json")
    assert scm.main(["--dataset", ds, "--work", wk, "--json", out, "--skip", "depth", "points"]) == 0
    r = json.load(open(out))
    assert set(r["sources"]) == {"sim3", "windows", "segments", "depth", "points", "imu"} and "combined" in r and "verdict" in r
    assert json.load(open(os.path.join(wk, "frames.json")))["sfm"]["sim3_scale"] == 1.0      # the model is not changed
