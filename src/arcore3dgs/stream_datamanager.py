"""Low-RAM image loading for 3DGS training (geo_splatfacto.py --stream_images; run_v8.py --stream_images).

nerfstudio's FullImageDatamanager with cache_images="cpu" decodes every training image once and keeps it in RAM
(uint8, ~5.8 MB at 1839 x 1048): ~1,100 frames fill a 16 GB PC (run_v8.py --frame_budget). This subclass keeps the
image FILES' bytes in RAM instead (the JPEGs as SfM's undistorter wrote them, ~0.3 - 0.6 MB each) and decodes the
image a training step asks for, while a background thread already decodes the next ones in the training order.

Identical batches: an image is decoded by the dataset's own get_data() (same PIL decode, scale factor, alpha, masks,
metadata), only the file is read from the bytes in RAM instead of from disk; next_train / next_eval come from
FullImageDatamanager unchanged, so keys, dtype ("uint8" / "float32" as cache_images_type), device and value range
are the cached path's. Undistortion: _load_images undistorts only cameras with non-zero distortion parameters
(COLMAP's undistorted PINHOLE / zero-OPENCV images need none); if any camera has some, this falls back to the
cached path (same result, no RAM saving) and says so.
"""
import io
import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Literal, Type

import numpy as np
import torch
from PIL import Image

from nerfstudio.data.datamanagers.full_images_datamanager import FullImageDatamanager, FullImageDatamanagerConfig
from nerfstudio.utils.rich_utils import CONSOLE

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lazy_prior import ram_report  # noqa: E402


@dataclass
class StreamImageDatamanagerConfig(FullImageDatamanagerConfig):
    _target: Type = field(default_factory=lambda: StreamImageDatamanager)
    prefetch: int = 3
    """images decoded ahead of the training order"""
    stream_workers: int = 2
    """decoder threads"""


def _numpy_image_from_bytes(dataset, buf):
    """InputDataset.get_numpy_image with the file read from `buf` (same steps, same values)"""
    pil_image = Image.open(io.BytesIO(buf))
    if dataset.scale_factor != 1.0:
        width, height = pil_image.size
        newsize = (int(width * dataset.scale_factor), int(height * dataset.scale_factor))
        pil_image = pil_image.resize(newsize, resample=Image.Resampling.BILINEAR)
    image = np.array(pil_image, dtype="uint8")  # shape is (h, w) or (h, w, 3 or 4)
    if len(image.shape) == 2:
        image = image[:, :, None].repeat(3, axis=2)
    assert len(image.shape) == 3
    assert image.dtype == np.uint8
    assert image.shape[2] in [3, 4], f"Image shape of {image.shape} is in correct."
    return image


class StreamedImages:
    """Stands in for the cached list of FullImageDatamanager._load_images: [i] decodes image i (or takes it from the
    prefetch), len() and iteration as a list."""

    def __init__(self, dataset, encoded, image_type, device=None, workers=2):
        self.dataset, self.encoded, self.image_type, self.device = dataset, encoded, image_type, device
        self._pending = {}
        self._lock = threading.Lock()
        self._pool = ThreadPoolExecutor(max_workers=max(1, workers), thread_name_prefix="stream_images")
        # the dataset's own get_data(), reading the file from RAM
        dataset.get_numpy_image = lambda idx: _numpy_image_from_bytes(dataset, encoded[idx])

    def __len__(self):
        return len(self.encoded)

    def __iter__(self):
        return (self[i] for i in range(len(self)))

    def _decode(self, i):
        data = self.dataset.get_data(i, image_type=self.image_type)
        if self.device is not None:                          # cache_images="gpu": the cached path keeps them on the GPU
            for k in ("image", "mask", "depth"):
                if k in data:
                    data[k] = data[k].to(self.device)
        return data

    def __getitem__(self, i):
        i = int(i)
        if i < 0:
            i += len(self)
        if not 0 <= i < len(self):
            raise IndexError(i)
        with self._lock:
            fut = self._pending.pop(i, None)
        return fut.result() if fut is not None else self._decode(i)

    def prefetch(self, idxs):
        """decode these next (and forget prefetched images that are no longer next)"""
        want = [int(i) for i in idxs]
        with self._lock:
            for k in [k for k in self._pending if k not in want]:
                self._pending.pop(k).cancel()
            for i in want:
                if i not in self._pending:
                    self._pending[i] = self._pool.submit(self._decode, i)


class StreamImageDatamanager(FullImageDatamanager):
    config: StreamImageDatamanagerConfig

    def _load_images(self, split: Literal["train", "eval"], cache_images_device: Literal["cpu", "gpu"]):
        dataset = self.train_dataset if split == "train" else self.eval_dataset
        cams = dataset.cameras
        if cams.distortion_params is not None and len(dataset) and bool(torch.any(cams.distortion_params != 0)):
            CONSOLE.print(f"stream_images: {split} cameras have distortion parameters -> cached path (undistorted once)",
                          style="bold yellow")
            return super()._load_images(split, cache_images_device)
        files = dataset.image_filenames

        def read(idx):
            with open(files[idx], "rb") as f:
                buf = f.read()
            w, h = Image.open(io.BytesIO(buf)).size              # header only, no decode
            if dataset.scale_factor != 1.0:
                w, h = int(w * dataset.scale_factor), int(h * dataset.scale_factor)
            cam = cams[idx]
            assert w == cam.width.item() and h == cam.height.item(), (
                f"The size of image ({w}, {h}) loaded does not match the camera parameters "
                f"({cam.width.item(), cam.height.item()})")
            return buf

        CONSOLE.log(f"Reading {split} image files into RAM (decoded per step: --stream_images)")
        with ThreadPoolExecutor(max_workers=2) as ex:
            encoded = list(ex.map(read, range(len(dataset))))
        n_enc = sum(len(b) for b in encoded)
        n_dec = int((cams.height.long() * cams.width.long()).sum()) * 3 * (4 if self.config.cache_images_type == "float32" else 1)
        print(f"stream_images: {len(encoded)} {split} images, {n_enc / 2 ** 20:.0f} MB encoded in RAM (cached: "
              f"{n_dec / 2 ** 20:.0f} MB); {ram_report()}", flush=True)
        if len(dataset):                                     # as the cached path sets them
            self.train_cameras = (self.train_dataset.cameras.to(self.device) if cache_images_device == "gpu"
                                  else self.train_dataset.cameras)
        imgs = StreamedImages(dataset, encoded, self.config.cache_images_type,
                              device=self.device if cache_images_device == "gpu" else None,
                              workers=self.config.stream_workers)
        if split == "train":
            imgs.prefetch(self.train_unseen_cameras[: self.config.prefetch])
        return imgs

    def get_train_rays_per_batch(self):
        # the trainer asks every step; the cached path reads image 0's size: decode it once, not every step
        if not hasattr(self, "_rays_per_batch"):
            self._rays_per_batch = super().get_train_rays_per_batch()
        return self._rays_per_batch

    def next_train(self, step):
        camera, data = super().next_train(step)
        if isinstance(self.cached_train, StreamedImages):     # not on the cached fallback (distorted cameras)
            self.cached_train.prefetch(self.train_unseen_cameras[: self.config.prefetch])
        return camera, data
