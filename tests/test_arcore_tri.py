import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src", "arcore3dgs"))
import arcore_tri  # noqa: E402
import sfm_bench_compare as sbc  # noqa: E402


def c2w_gl(yaw_deg, pos):
    from scipy.spatial.transform import Rotation as R
    m = np.eye(4); m[:3, :3] = R.from_euler("y", yaw_deg, degrees=True).as_matrix(); m[:3, 3] = pos
    return m


def test_arcore_pose_becomes_an_opencv_world_to_camera():
    m = c2w_gl(30, [1.0, 1.5, -2.0])
    w2c = arcore_tri.arcore_w2c(dict(c2w_arcore=m.tolist()))
    C = -w2c[:3, :3].T @ w2c[:3, 3]
    assert np.allclose(C, [1.0, 1.5, -2.0])
    fwd_cv = w2c[:3, :3].T @ np.array([0, 0, 1.0])            # OpenCV +z forward
    assert np.allclose(fwd_cv, -m[:3, 2])                       # ARCore (OpenGL) -z forward
    assert arcore_tri.arcore_w2c(dict(c2w_arcore=np.full((4, 4), np.nan).tolist())) is None
    assert arcore_tri.arcore_w2c(dict(name="x")) is None


def test_written_model_reads_back_with_the_arcore_centres(tmp_path):
    cams = {1: ("OPENCV", 1920, 1080, np.array([1400.0, 1400, 960, 540, 0, 0, 0, 0]))}
    imgs = {f"frame_{i:05d}.jpg": (i + 1, 1) for i in range(5)}
    poses = {n: arcore_tri.arcore_w2c(dict(c2w_arcore=c2w_gl(10 * i, [i, 0.5, -i]).tolist())) for i, n in enumerate(imgs)}
    del poses["frame_00003.jpg"]                                 # no ARCore pose: not in the model
    n = arcore_tri.write_model(str(tmp_path), cams, imgs, {k: k for k in range(1, 6)}, poses)
    assert n == 4
    P = sbc.read_poses(str(tmp_path))
    assert sorted(P) == ["frame_00000", "frame_00001", "frame_00002", "frame_00004"]
    assert np.allclose(P["frame_00004"][1], [4, 0.5, -4])
    frames_txt = [l for l in open(tmp_path / "frames.txt")]
    assert len(frames_txt) == 4 and frames_txt[0].split()[-3:] == ["CAMERA", "1", "1"]
    assert open(tmp_path / "rigs.txt").read().strip() == "1 1 CAMERA 1"
