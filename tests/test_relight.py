"""relight.py: the simulated light of the lighting test (R-187)."""
import json

import cv2
import numpy as np
import pytest

import relight

IM = np.full((40, 60, 3), 120, np.uint8)


def lit(mode, t, duration=100.0):
    return relight.relight(IM, *relight.settings(mode, t, duration), np.random.default_rng(0)).astype(float)


def test_dim_is_darker_and_noisier():
    out = lit("dim", 0)
    assert out.mean() < 70 and out.std() > 1


def test_jumps_goes_dark_in_the_second_half_and_swings():
    assert lit("jumps", 2).mean() > 130 > lit("jumps", 6).mean()
    assert lit("jumps", 80).mean() < 80


def test_cast_changes_the_colour_not_the_green():
    warm, cold = lit("cast", 5), lit("cast", 15)
    assert warm[..., 2].mean() > 120 > warm[..., 0].mean() and cold[..., 0].mean() > 120 > cold[..., 2].mean()
    assert warm[..., 1].mean() == cold[..., 1].mean() == 120


def test_blown_overexposes_every_other_stretch():
    assert lit("blown", 1).mean() == 120 and lit("blown", 7).mean() > 200
    assert relight.relight(np.full((4, 4, 3), 200, np.uint8), 1.75, (1, 1, 1), np.random.default_rng(0)).min() == 255


def test_unknown_mode():
    with pytest.raises(ValueError):
        relight.settings("night", 0, 1)


def test_make_keeps_names_and_frames_and_is_repeatable(tmp_path):
    w = tmp_path / "w"
    (w / "images").mkdir(parents=True)
    fr = [dict(name=f"f{k}", pts=float(k)) for k in range(3)]
    (w / "frames.json").write_text(json.dumps(dict(fx=1.0, frames=fr)))
    for x in fr:
        cv2.imwrite(str(w / "images" / (x["name"] + ".jpg")), IM)
    for o in ("a", "b"):
        assert relight.make(str(w), str(tmp_path / o), "dim") == 3
    m = json.loads((tmp_path / "a" / "frames.json").read_text())
    assert m["frames"] == fr and m["fx"] == 1.0 and m["relight"] == "dim"
    for x in fr:
        a, b = (tmp_path / o / "images" / (x["name"] + ".jpg") for o in ("a", "b"))
        assert a.read_bytes() == b.read_bytes()
