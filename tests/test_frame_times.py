"""frame_times.py: the protobuf parser, the validity check and the fallback, without ffmpeg."""
import numpy as np
import pytest

import frame_times as ft


def varint(v):
    out = b""
    while True:
        b, v = v & 0x7F, v >> 7
        if not v:
            return out + bytes([b])
        out += bytes([b | 0x80])


def message(start, exp, ro):
    inner = b"".join(varint(k << 3) + varint(v) for k, v in ((1, 1), (3, start), (6, exp), (8, ro)))
    inner += varint((9 << 3) | 5) + b"\x00\x00\x80\x3f"                  # a float in between
    return varint((1 << 3) | 2) + varint(0) + varint((2 << 3) | 2) + varint(len(inner)) + inner


def series(n=60, t0=2434673246154000, step=33_320_000):
    return [(t0 + k * step, 30_000_000 if k > n // 2 else 20_000_000, 19_516_000) for k in range(n)]


def fake_mp4(monkeypatch, msgs, pts, streams=({"index": 0, "codec_type": "video"}, {"index": 1, "codec_type": "data"})):
    pk = [(float(p), len(m)) for p, m in zip(pts, msgs)]
    monkeypatch.setattr(ft, "_probe", lambda f: list(streams))
    monkeypatch.setattr(ft, "_packets", lambda f, sel: [(float(p), 1000) for p in pts] if sel == "v:0" else pk)
    monkeypatch.setattr(ft.subprocess, "check_output", lambda *a, **k: b"".join(msgs))


def test_parse_message():
    m = ft.parse_message(message(2434673246154000, 19992000, 19516000))
    assert (m[(2, 3)], m[(2, 6)], m[(2, 8)]) == (2434673246154000, 19992000, 19516000)
    assert ft.parse_message(b"\xff\xff\xff") == {}


def test_middle_of_exposure_and_readout(monkeypatch, tmp_path):
    s = series()
    pts = np.arange(len(s)) * 0.03332 + 0.1
    fake_mp4(monkeypatch, [message(*x) for x in s], pts)
    r = ft.frame_times(str(tmp_path))
    assert r["ok"] and r["source"] == "mett"
    assert r["t_ns"][0] == s[0][0] + 10_000_000 + 9_758_000
    assert r["t_ns"][-1] == s[-1][0] + 15_000_000 + 9_758_000           # the longer exposure moves the middle


def test_fallback_without_track(monkeypatch, tmp_path):
    fake_mp4(monkeypatch, [], np.arange(50) / 30, streams=({"index": 0, "codec_type": "video"},))
    (tmp_path / "camera.csv").write_text("a,b,c\n1,20000000,19516000\n2,20000000,19516000\n")
    r = ft.frame_times(str(tmp_path))
    assert not r["ok"] and r["source"] == "pts" and r["reason"]
    assert r["exposure_ns"][0] == 20_000_000 and r["readout_ns"][0] == 19_516_000


@pytest.mark.parametrize("change,word", [
    (lambda a: a.__setitem__((30, 0), a[10, 0]), "increase"),
    (lambda a: a.__setitem__((slice(None), 1), 0), "exposure"),
    (lambda a: a.__setitem__((slice(None), 2), 200_000_000), "read-out"),
    (lambda a: a.__setitem__((slice(None), 0), a[0, 0] + np.cumsum(np.tile(np.array([5_000_000, 200_000_000], np.int64), len(a) // 2))), "irregular"),     # dropped / doubled frames
])
def test_bad_times_are_refused(change, word):
    a = np.array(series(), dtype=np.int64)
    change(a)
    assert word in ft.check_times(a[:, 0] + a[:, 1] // 2, a[:, 0], a[:, 1], a[:, 2])


def test_drift_against_pts_is_refused():
    a = np.array(series(), dtype=np.int64)
    t = a[:, 0] + a[:, 1] // 2
    good = (t - t[0]) / 1e9 + 0.07
    assert ft.check_times(t, *a.T, good) == ""
    assert "drift" in ft.check_times(t, *a.T, np.r_[good[:30], good[30:] + 2.0])
    assert "only" in ft.check_times(t[:5], *a[:5].T)
