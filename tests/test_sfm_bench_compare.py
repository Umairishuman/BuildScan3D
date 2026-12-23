import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src", "arcore3dgs"))
import sfm_bench_compare as sbc  # noqa: E402


def rot(axis, deg):
    from scipy.spatial.transform import Rotation as R
    return R.from_rotvec(np.radians(deg) * np.array(axis, float)).as_matrix()


def poses(n=60, seed=0):
    rng = np.random.default_rng(seed)
    out = {}
    for i in range(n):
        Rcw = rot(rng.normal(size=3), rng.uniform(0, 180))
        out[f"frame_{i:05d}"] = (Rcw, rng.uniform(-3, 3, size=3))
    return out


def transform(P, s, R, t):
    """Same cameras in another world: X' = s R X + t (rotations: R_cw' = R_cw R^T)."""
    return {k: (Rcw @ R.T, s * R @ C + t) for k, (Rcw, C) in P.items()}


def test_same_cameras_in_another_world_agree_exactly():
    ref = poses()
    cand = transform(ref, 2.5, rot([0, 1, 0], 40), np.array([1.0, -2.0, 0.5]))
    res = sbc.compare(ref, cand, scale=1.0)
    assert res["common"] == 60 and res["inliers"] == 60
    assert res["centre_m"]["max"] < 1e-6 and res["rot_deg"]["max"] < 1e-4
    assert sbc.passes(res)[0]


def test_moved_cameras_are_measured_in_metres_and_degrees():
    ref = poses()
    cand = dict(ref)
    k = "frame_00007"
    cand[k] = (ref[k][0] @ rot([1, 0, 0], 2.0).T, ref[k][1] + np.array([0.5, 0, 0]))
    res = sbc.compare(ref, cand, scale=0.1)                       # 0.1 m per reference unit
    assert abs(res["centre_m"]["max"] - 0.05) < 1e-3              # 0.5 units = 5 cm
    assert abs(res["rot_deg"]["max"] - 2.0) < 1e-3
    assert res["centre_m"]["median"] < 1e-6                       # the robust fit ignores the moved camera


def test_the_rule_rejects_missing_frames_and_drift():
    ref = poses()
    few = {k: v for i, (k, v) in enumerate(ref.items()) if i < 50}
    ok, why = sbc.passes(sbc.compare(ref, few, 1.0))
    assert not ok and "placed" in why
    rng = np.random.default_rng(1)
    noisy = {k: (Rcw, C + rng.normal(scale=0.5, size=3)) for k, (Rcw, C) in ref.items()}
    ok, why = sbc.passes(sbc.compare(ref, noisy, 0.1))
    assert not ok and "centre" in why


def test_metric_scale_from_arcore_centres():
    ref = poses()
    frames = []
    for k, (Rcw, C) in ref.items():
        m = np.eye(4); m[:3, 3] = 0.25 * C + 1.0                  # ARCore world: 0.25 m per reference unit
        frames.append(dict(name=k, c2w_arcore=m.tolist()))
    s, n = sbc.metric_scale(ref, frames)
    assert s == pytest.approx(0.25, rel=1e-6) and n == 60


def test_read_poses_text(tmp_path):
    R = rot([0, 0, 1], 30); C = np.array([1.0, 2.0, 3.0]); t = -R @ C
    from scipy.spatial.transform import Rotation as Rot
    x, y, z, w = Rot.from_matrix(R).as_quat()
    (tmp_path / "images.txt").write_text(f"# header\n1 {w} {x} {y} {z} {t[0]} {t[1]} {t[2]} 1 frame_00001.jpg\n10 20 -1\n")
    P = sbc.read_poses(str(tmp_path))
    assert np.allclose(P["frame_00001"][0], R) and np.allclose(P["frame_00001"][1], C)
