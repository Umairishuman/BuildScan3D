"""camera_check.py on a synthetic walk: gravity and the long gyro check find what a 1 s check cannot."""
import numpy as np
import pytest
from scipy.spatial.transform import Rotation as R

import camera_check as cc
from gyro_check import F

RCI = R.from_euler("xyz", [3, -5, 88], degrees=True).as_matrix()       # IMU -> camera (OpenGL axes)


def walk(t):
    """camera-to-world (OpenGL axes), world +Y up: turning, nodding and rolling like a phone in a hand"""
    return R.from_euler("YXZ", np.c_[40 * np.sin(0.21 * t) + 4 * t, 12 * np.sin(0.5 * t), 6 * np.sin(0.33 * t)], degrees=True)


class FakeImu:
    def gyro(self, t):
        t = np.atleast_1d(t)
        h = 1e-3
        w = (walk(t - h).inv() * walk(t + h)).as_rotvec() / (2 * h)     # camera GL frame
        return w @ RCI


@pytest.fixture
def scene(tmp_path, monkeypatch):
    t = np.arange(0.5, 60, 0.2)
    Rw = np.array([r.as_matrix() @ F for r in walk(t)])
    at = np.arange(0, 61, 0.005)
    acc = walk(at).inv().apply([0, 9.81, 0]) @ RCI                      # at rest the accelerometer shows 'up'
    np.savez(tmp_path / "imu.npz", at=(at * 1e9).astype(np.int64), a=acc, gt=(at * 1e9).astype(np.int64), g=FakeImu().gyro(at))
    monkeypatch.setattr(cc, "check", lambda *a, **k: dict(imu=FakeImu(), Rci=RCI, off=0.0, bg=np.zeros(3)))
    frames = [dict(name=f"f{k}", pts=float(x)) for k, x in enumerate(t)]
    return tmp_path, frames, Rw, t


def run(scene, Rw):
    d, frames, _, _ = scene
    return cc.camera_check(str(d), frames, {f["name"]: r for f, r in zip(frames, Rw)}, 0)


def test_right_cameras_are_confirmed(scene):
    r = run(scene, scene[2])
    assert r["confirmed"] == r["frames"] == len(scene[1]) and r["tilt_p90"] < 1.5 and r["long_p90"] < 0.5


def test_the_models_own_world_does_not_matter(scene):
    W = R.from_euler("xyz", [130, 20, -70], degrees=True).as_matrix()   # a COLMAP world is turned arbitrarily
    assert run(scene, W @ scene[2])["confirmed"] == len(scene[1])


def test_an_upside_down_part_is_found(scene):
    Rw = scene[2].copy()
    half = scene[3] > 35
    Rw[half] = R.from_euler("x", 180, degrees=True).as_matrix() @ Rw[half]
    r = run(scene, Rw)
    assert set(r["unconfirmed"]) >= {f"f{k}" for k in np.where(half)[0]}
    assert r["confirmed"] > 0.8 * (~half).sum()


def test_a_wrong_heading_is_found_by_the_gyro_not_by_gravity(scene):
    Rw = scene[2].copy()
    part = (scene[3] > 20) & (scene[3] < 23)
    Rw[part] = R.from_euler("y", 40, degrees=True).as_matrix() @ Rw[part]
    r = run(scene, Rw)
    bad = {f"f{k}" for k in np.where(part)[0]}
    # a right frame whose only partners are the wrong ones can be caught with them, but only a few
    assert set(r["unconfirmed"]) >= bad and len(set(r["unconfirmed"]) - bad) <= 5 and r["tilt_p90"] < 1.5


def test_shaken_frames_are_not_held_against_the_model(scene):
    d, frames, Rw, t = scene
    z = dict(np.load(d / "imu.npz"))
    z["a"][2000:4000] *= 1.4
    np.savez(d / "imu.npz", **z)
    r = run(scene, Rw)
    assert r["confirmed"] == r["frames"]


def test_common_down_of_a_half_flipped_set_is_the_majority():
    v = np.r_[np.tile([0, -1.0, 0], (60, 1)), np.tile([0, 1.0, 0], (40, 1)), [[np.nan] * 3]]
    assert cc.common_down(v) @ [0, -1, 0] > 0.999
    assert np.isnan(cc.common_down(np.full((3, 3), np.nan))).all()


def test_one_lonely_frame_without_gravity_is_not_confirmed(scene):
    d, frames, Rw, t = scene
    z = dict(np.load(d / "imu.npz"))
    z["a"] = z["a"] * 2
    np.savez(d / "imu.npz", **z)
    r = cc.camera_check(str(d), frames[:1], {frames[0]["name"]: Rw[0]}, 0)
    assert r["confirmed"] == 0 and r["tilt_median"] is None
