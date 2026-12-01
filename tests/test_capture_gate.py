"""capture_gate.py and the tolerant CSV reader: recordings that are empty, cut off, black, frozen, too short, untracked."""
import json
import os
import subprocess
import sys

import cv2
import numpy as np
import pytest

import capture_gate
import common
from conftest import ROOT

T0 = 1_000_000_000


def make_video(path, seconds=8.0, fps=10, size=(320, 180), frame=None):
    """A short mp4 of moving noise; frame(k, rng) can return the picture of frame k."""
    vw = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, size)
    if not vw.isOpened():
        pytest.skip("this OpenCV build cannot write mp4")
    rng = np.random.default_rng(0)
    base = rng.integers(60, 190, (size[1], size[0] * 3, 3), np.uint8)
    for k in range(int(seconds * fps)):
        x = (5 * k) % (2 * size[0])
        vw.write(frame(k, rng) if frame else cv2.GaussianBlur(base, (9, 9), 0)[:, x:x + size[0]].copy())
    vw.release()


def make_poses(path, n=200, step=0.02, tail=""):
    with open(path, "w") as f:
        for k in range(n):
            f.write(f"{T0 + k * 33_000_000},{k * step},0,0,0,0,0,1,500,500,160,90\n")
        f.write(tail)


@pytest.fixture
def scan(tmp_path):
    make_video(tmp_path / "dataset.mp4", seconds=40.0, fps=5)
    make_poses(tmp_path / "poses.csv")
    (tmp_path / "imu.npz").write_bytes(b"x")
    return tmp_path


def gate(d):
    return capture_gate.check(str(d), disk_gb=100)


def said(items, word):
    return any(word in x for x in items)


def test_a_good_recording_passes(scan):
    r = gate(scan)
    assert r["ok"] and r["stop"] == []
    assert r["facts"]["samples_decoded"] == r["facts"]["samples"]
    assert all("320 x 180" in w for w in r["warn"])          # only the size of the test video is unusual


def test_missing_video_stops(scan):
    os.remove(scan / "dataset.mp4")
    assert said(gate(scan)["stop"], "no video")


def test_empty_video_stops(scan):
    (scan / "dataset.mp4").write_bytes(b"")
    assert said(gate(scan)["stop"], "no video")


def test_a_file_that_is_no_video_stops(scan):
    (scan / "dataset.mp4").write_bytes(b"this is not a video" * 500)
    assert said(gate(scan)["stop"], "cannot be read")


def test_a_video_cut_off_in_the_upload_stops(scan):
    data = (scan / "dataset.mp4").read_bytes()
    (scan / "dataset.mp4").write_bytes(data[:len(data) // 2])   # an mp4's index is at its end
    assert not gate(scan)["ok"]


def test_too_short_stops_and_short_warns(scan):
    make_video(scan / "dataset.mp4", seconds=3.0)
    assert said(gate(scan)["stop"], "too short")
    make_video(scan / "dataset.mp4", seconds=12.0)
    r = gate(scan)
    assert r["ok"] and said(r["warn"], "short recording")


def test_black_picture_stops(scan):
    make_video(scan / "dataset.mp4", 40.0, 5, frame=lambda k, rng: rng.integers(0, 5, (180, 320, 3), np.uint8))
    assert said(gate(scan)["stop"], "black")


def test_dark_recording_goes_on_with_a_warning(scan):
    make_video(scan / "dataset.mp4", 40.0, 5, frame=lambda k, rng: cv2.resize(rng.integers(5, 45, (18, 32, 3), np.uint8), (320, 180)))
    r = gate(scan)
    assert r["ok"] and said(r["warn"], "dark recording")


def test_overexposed_recording_goes_on_with_a_warning(scan):
    def f(k, rng):
        im = cv2.resize(rng.integers(60, 190, (18, 32, 3), np.uint8), (320, 180))
        im[:, :160] = 255
        return im
    make_video(scan / "dataset.mp4", 40.0, 5, frame=f)
    r = gate(scan)
    assert r["ok"] and said(r["warn"], "overexposed")


def test_light_switched_off_half_way_warns(scan):
    def f(k, rng):
        im = cv2.resize(rng.integers(120, 220, (18, 32, 3), np.uint8), (320, 180))
        return im if k < 100 else (im * 0.25).astype(np.uint8)
    make_video(scan / "dataset.mp4", 40.0, 5, frame=f)
    r = gate(scan)
    assert r["ok"] and said(r["warn"], "light changes")


def test_frozen_picture_stops(scan):
    still = np.random.default_rng(1).integers(60, 190, (180, 320, 3), np.uint8)
    still = cv2.GaussianBlur(still, (9, 9), 0)
    make_video(scan / "dataset.mp4", 40.0, 5, frame=lambda k, rng: still.copy())
    assert said(gate(scan)["stop"], "never changes")


def test_no_poses_stops(scan):
    os.remove(scan / "poses.csv")
    assert said(gate(scan)["stop"], "poses.csv missing")


def test_arcore_never_tracked_stops(scan):
    (scan / "poses.csv").write_text("")
    assert said(gate(scan)["stop"], "never tracked")


def test_a_cut_off_last_pose_line_is_only_a_warning(scan):
    make_poses(scan / "poses.csv", tail="7600000000,4.0,0,0,0.1")
    r = gate(scan)
    assert r["ok"] and r["facts"]["poses_unreadable"] == 1 and said(r["warn"], "damaged line")


def test_standing_on_one_spot_warns(scan):
    make_poses(scan / "poses.csv", step=0.0005)
    assert said(gate(scan)["warn"], "one spot")


def test_lost_tracking_warns_but_does_not_stop(scan):
    (scan / "tracking.csv").write_text("".join(f"{T0 + k},{'TRACKING' if k < 36 else 'PAUSED'},NONE\n" for k in range(100)))
    r = gate(scan)
    assert r["ok"] and said(r["warn"], "lost tracking for 64%")


def test_full_disk_stops_and_little_space_warns(scan):
    assert said(capture_gate.check(str(scan), disk_gb=1.0)["stop"], "disk is full")
    r = capture_gate.check(str(scan), disk_gb=8.0)
    assert r["ok"] and said(r["warn"], "disk space")


def test_command_line_exit_codes_and_json(scan):
    cmd = [sys.executable, os.path.join(ROOT, "src", "arcore3dgs", "capture_gate.py"), str(scan), "--json", str(scan / "m" / "c.json")]
    good = subprocess.run(cmd, capture_output=True, text=True)
    if "disk is full" not in good.stdout:                # the machine's real disk
        assert good.returncode == 0, good.stdout + good.stderr
    os.remove(scan / "dataset.mp4")
    bad = subprocess.run(cmd, capture_output=True, text=True)
    assert bad.returncode == 3 and "STOP: there is no video" in bad.stdout
    assert json.loads((scan / "m" / "c.json").read_text())["ok"] is False


def test_read_csv_rows_skips_damaged_lines(tmp_path):
    p = tmp_path / "x.csv"
    p.write_text("1,2,3\n\n4,5\n6,seven,8\nnan,1,2\n9,10,11,12\n1,2,inf\n")
    rows, bad = common.read_csv_rows(str(p), 3)
    assert rows.tolist() == [[1, 2, 3], [9, 10, 11]] and bad == 4
    rows, bad = common.read_csv_rows(str(p), 1, usecols=(2,))
    assert rows[:, 0].tolist() == [3, 8, 2, 11] and bad == 2


def test_read_csv_rows_of_an_empty_file(tmp_path):
    (tmp_path / "e.csv").write_text("")
    rows, bad = common.read_csv_rows(str(tmp_path / "e.csv"), 12)
    assert rows.shape == (0, 12) and bad == 0


def test_capture_loads_with_a_damaged_pose_line(make_capture, tmp_path):
    from conftest import LINE
    make_capture(LINE)
    with open(tmp_path / "poses.csv", "a") as f:
        f.write("1300000000,1,2")
    cap = common.Capture(str(tmp_path))
    assert len(cap.t) == 3 and cap.bad_pose_rows == 1


def test_capture_without_poses_says_so(make_capture, tmp_path):
    from conftest import LINE
    make_capture(LINE)
    (tmp_path / "poses.csv").write_text("")
    with pytest.raises(ValueError, match="ARCore never tracked"):
        common.Capture(str(tmp_path))
