"""--stream_images (geo_splatfacto.py / run_v8.py): the low-RAM paths must give exactly what the cached paths give.

lazy_prior.py needs numpy only; the datamanager / build_prior tests need nerfstudio + torch (nerfstudio-env) and are
skipped in CI. CPU only: CUDA is never touched (pin_memory is made a no-op where there is no GPU).
"""
import json
import os
import random

import numpy as np
import pytest

from lazy_prior import NpzFrames, ram_report


def packed(path, n=5, h=6, w=7, compressed=False, planes=True):
    rng = np.random.default_rng(0)
    arrs = dict(depth=rng.random((n, h, w)).astype(np.float16), normal=rng.integers(-127, 128, (n, h, w, 3), dtype=np.int8),
                valid=rng.random((n, h, w)) > 0.5, K=np.array([1.0, 2.0, 3.0, 4.0]), names=np.array([f"f{i}" for i in range(n)]))
    if planes:
        arrs["planes"] = rng.integers(0, 5, (n, h, w), dtype=np.uint8)
    (np.savez_compressed if compressed else np.savez)(path, **arrs)
    return arrs


@pytest.mark.parametrize("compressed", [False, True])
def test_lazy_prior_frames_equal_np_load(tmp_path, compressed):
    p = tmp_path / "train_x.npz"
    arrs = packed(p, compressed=compressed)
    for key in ("depth", "normal", "valid", "planes"):
        fr = NpzFrames(p, key)
        assert fr.shape == arrs[key].shape and len(fr) == len(arrs[key])
        for i in range(-len(fr), len(fr)):
            a = fr[i]
            assert a.dtype == arrs[key].dtype and np.array_equal(a, arrs[key][i])
        with pytest.raises(IndexError):
            fr[len(fr)]


def test_lazy_prior_large_frames_and_offsets(tmp_path):
    p = tmp_path / "big.npz"
    rng = np.random.default_rng(1)
    d = rng.random((3, 262, 460)).astype(np.float16)              # a real prior frame size
    np.savez(p, a=np.zeros(17, np.uint8), depth=d)                 # an odd-sized member before it
    assert all(np.array_equal(NpzFrames(p, "depth")[i], d[i]) for i in range(3))


def test_ram_report_is_text():
    assert "RAM" in ram_report()


def test_torch_frames_equal_the_stacked_tensors(tmp_path):
    torch = pytest.importorskip("torch")
    from lazy_prior import TorchFrames
    p = tmp_path / "t.npz"
    packed(p)
    z = np.load(p)
    for key in ("depth", "normal", "valid", "planes"):
        full, fr = torch.from_numpy(z[key]), TorchFrames(p, key)
        assert fr.shape == full.shape and fr.shape[1:] == full.shape[1:]
        for i in range(len(full)):
            assert fr[i].dtype == full[i].dtype and torch.equal(fr[i], full[i])


# ---------------------------------------------------------------- the datamanager (nerfstudio)
def write_dataset(root, n=7, w=40, h=30, fmt="jpg", k1=0.0, rgba=False):
    from PIL import Image
    (root / "images").mkdir(parents=True)
    rng = np.random.default_rng(2)
    frames = []
    for i in range(n):
        im = rng.integers(0, 256, (h, w, 4 if rgba else 3), dtype=np.uint8)
        name = f"images/frame_{i:05d}.{fmt}"
        Image.fromarray(im).save(root / name, **({"quality": 90} if fmt == "jpg" else {}))
        T = np.eye(4); T[0, 3] = 0.1 * i
        frames.append(dict(file_path=name, transform_matrix=T.tolist()))
    tj = dict(camera_model="OPENCV", fl_x=35.0, fl_y=35.0, cx=w / 2, cy=h / 2, w=w, h=h, k1=k1, k2=0.0, p1=0.0, p2=0.0,
              frames=frames)
    (root / "transforms.json").write_text(json.dumps(tj))
    return root / "transforms.json"


@pytest.fixture
def ns(monkeypatch):
    torch = pytest.importorskip("torch")
    pytest.importorskip("nerfstudio")
    if not torch.cuda.is_available():                              # the cached path pins its images (needs CUDA)
        monkeypatch.setattr(torch.Tensor, "pin_memory", lambda self, *a, **k: self)
    from nerfstudio.data.datamanagers.full_images_datamanager import FullImageDatamanagerConfig
    from nerfstudio.data.dataparsers.nerfstudio_dataparser import NerfstudioDataParserConfig
    from stream_datamanager import StreamImageDatamanagerConfig, StreamedImages

    def make(data, stream, image_type="uint8"):
        dp = NerfstudioDataParserConfig(auto_scale_poses=False, center_method="none", orientation_method="none",
                                        downscale_factor=1, load_3D_points=False, eval_mode="all")
        cls = StreamImageDatamanagerConfig if stream else FullImageDatamanagerConfig
        cfg = cls(dataparser=dp, cache_images="cpu", cache_images_type=image_type)
        cfg.data = data
        return cfg.setup(device="cpu", test_mode="val")
    make.torch, make.Streamed = torch, StreamedImages
    return make


def same_batches(a, b, torch, steps):
    for step in range(steps):
        (ca, da), (cb, db) = a.next_train(step), b.next_train(step)
        assert ca.metadata["cam_idx"] == cb.metadata["cam_idx"]
        assert torch.equal(ca.camera_to_worlds, cb.camera_to_worlds) and torch.equal(ca.fx, cb.fx) and torch.equal(ca.cx, cb.cx)
        assert set(da) == set(db) and da["image_idx"] == db["image_idx"]
        assert da["image"].dtype == db["image"].dtype and da["image"].device == db["image"].device
        assert torch.equal(da["image"], db["image"])


@pytest.mark.parametrize("fmt, image_type, rgba", [("jpg", "uint8", False), ("png", "uint8", True), ("jpg", "float32", False)])
def test_stream_gives_the_cached_batches(tmp_path, ns, fmt, image_type, rgba):
    data = write_dataset(tmp_path / "d", fmt=fmt, rgba=rgba)
    cached, stream = ns(data, False, image_type), ns(data, True, image_type)
    assert isinstance(stream.cached_train, ns.Streamed) and isinstance(cached.cached_train, list)
    same_batches(cached, stream, ns.torch, 3 * 7 + 2)               # three epochs: the resampled order too
    assert stream.get_train_rays_per_batch() == cached.get_train_rays_per_batch() == 30 * 40
    for step in range(5):                                          # eval picks at random: same seed for both
        random.seed(step); ca, da = cached.next_eval(step)
        random.seed(step); cb, db = stream.next_eval(step)
        assert set(da) == set(db) and ns.torch.equal(da["image"], db["image"]) and ns.torch.equal(ca.camera_to_worlds, cb.camera_to_worlds)
    ev_a, ev_b = cached.fixed_indices_eval_dataloader, stream.fixed_indices_eval_dataloader
    assert len(ev_a) == len(ev_b) and all(ns.torch.equal(x[1]["image"], y[1]["image"]) for x, y in zip(ev_a, ev_b))


def test_stream_prefetches_the_next_images(tmp_path, ns):
    data = write_dataset(tmp_path / "d")
    dm = ns(data, True)
    dm.next_train(0)
    imgs = dm.cached_train
    assert sorted(imgs._pending) == sorted(dm.train_unseen_cameras[: dm.config.prefetch])
    nxt = dm.train_unseen_cameras[0]
    assert dm.next_train(1)[1]["image_idx"] == nxt and nxt not in imgs._pending


def test_distorted_cameras_fall_back_to_the_cached_path(tmp_path, ns):
    data = write_dataset(tmp_path / "d", k1=0.05)
    cached, stream = ns(data, False), ns(data, True)
    assert isinstance(stream.cached_train, list)                   # undistorted once, as the cached path does
    same_batches(cached, stream, ns.torch, 9)


# ---------------------------------------------------------------- geo_splatfacto.build_prior(low_ram=True)
def test_build_prior_low_ram_writes_the_same_file(tmp_path):
    pytest.importorskip("nerfstudio")
    cv2 = pytest.importorskip("cv2")
    import geo_splatfacto as gs
    work = tmp_path / "w"
    (work / "mono_prior").mkdir(parents=True); (work / "planes").mkdir()
    rng = np.random.default_rng(3)
    names = [f"frame_{i:05d}" for i in range(4)]
    for k, n in enumerate(names):
        np.savez(work / "mono_prior" / f"{n}.npz", depth=rng.random((5, 8)).astype(np.float16),
                 normal=rng.integers(-127, 128, (5, 8, 3), dtype=np.int8), valid=rng.random((5, 8)) > 0.3)
        if k != 2:                                                  # a frame without planes: zeros
            cv2.imwrite(str(work / "planes" / f"{n}.png"), rng.integers(0, 4, (5, 8), dtype=np.uint8))
    (work / "blur_motion.json").write_text(json.dumps({"motion": {names[1]: [1, 2, 3, 4, 5, 6]}}))
    data = work / "transforms.json"
    data.write_text(json.dumps(dict(fl_x=8.0, fl_y=8.0, cx=4.0, cy=2.0)))
    gs.build_prior(str(data), str(tmp_path / "a.npz"), names)
    gs.build_prior(str(data), str(tmp_path / "b.npz"), names, low_ram=True)
    a, b = np.load(tmp_path / "a.npz"), np.load(tmp_path / "b.npz")
    assert a.files == b.files and "planes" in a.files and "motion" in a.files
    for k in a.files:
        assert a[k].dtype == b[k].dtype and np.array_equal(a[k], b[k])
    for k in ("depth", "normal", "valid", "planes"):               # and the per-frame reader gives the same frames
        assert all(np.array_equal(NpzFrames(tmp_path / "b.npz", k)[i], a[k][i]) for i in range(len(names)))
    assert gs.GeoSplatfactoModelConfig().prior_lazy is False        # off unless --stream_images
