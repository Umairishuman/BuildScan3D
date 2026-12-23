"""Per-frame reads from a packed prior file (geo_splatfacto.build_prior, np.savez) instead of holding it in RAM.

geo_splatfacto.py --stream_images: the packed prior (depth float16, normal int8, valid bool, planes uint8; ~0.85 MB per
training frame at 1/4 resolution) is read one frame at a time, at the training step that needs it. np.savez stores
its members uncompressed (ZIP_STORED), so frame i of a member is a plain byte range of the file: read with
np.fromfile at the right offset, the values are the ones np.load would give. A member that is compressed, Fortran
ordered or of an unknown .npy version is loaded whole (same values, no saving).

Also ram_report(): resident and peak RAM of this process (psutil), for the loading logs.
"""
import struct
import zipfile

import numpy as np

_LOCAL_HEADER = struct.Struct("<IHHHHHIIIHH")      # zip local file header (30 bytes), signature 0x04034b50


class NpzFrames:
    """frames[i] -> np.ndarray of frame i of member `key` ([N, ...]) of an .npz, read from disk on each access."""

    def __init__(self, path, key):
        self.path, self.key = str(path), key
        self._whole = None
        with zipfile.ZipFile(self.path) as zf:
            info = zf.getinfo(key + ".npy")
        shape = dtype = None
        if info.compress_type == zipfile.ZIP_STORED:
            with open(self.path, "rb") as f:
                f.seek(info.header_offset)
                h = _LOCAL_HEADER.unpack(f.read(_LOCAL_HEADER.size))
                if h[0] == 0x04034B50:
                    f.seek(info.header_offset + _LOCAL_HEADER.size + h[9] + h[10])
                    version = np.lib.format.read_magic(f)
                    read = {(1, 0): np.lib.format.read_array_header_1_0,
                            (2, 0): np.lib.format.read_array_header_2_0}.get(version)
                    if read is not None:
                        shape, fortran, dtype = read(f)
                        if fortran or dtype.hasobject or len(shape) < 1:
                            shape = None
                        self._offset = f.tell()
        if shape is None:                                    # not a plain byte range: the whole member, as np.load gives it
            with np.load(self.path) as z:
                self._whole = z[key]
            shape, dtype = self._whole.shape, self._whole.dtype
        self.shape, self.dtype = tuple(shape), np.dtype(dtype)
        self._count = int(np.prod(self.shape[1:], dtype=np.int64))

    def __len__(self):
        return self.shape[0]

    def __getitem__(self, i):
        i = int(i)
        if i < 0:
            i += self.shape[0]
        if not 0 <= i < self.shape[0]:
            raise IndexError(f"frame {i} of {self.shape[0]} ({self.key} in {self.path})")
        if self._whole is not None:
            return self._whole[i]
        a = np.fromfile(self.path, dtype=self.dtype, count=self._count,
                        offset=self._offset + i * self._count * self.dtype.itemsize)
        return a.reshape(self.shape[1:])


class TorchFrames(NpzFrames):
    """NpzFrames with torch tensors, standing in for torch.from_numpy(np.load(path)[key]): [i] and .shape."""

    def __init__(self, path, key):
        super().__init__(path, key)
        import torch
        self.shape = torch.Size(self.shape)

    def __getitem__(self, i):
        import torch
        return torch.from_numpy(super().__getitem__(i))


def ram_report():
    """'RAM 3.21 GB, peak 4.02 GB' for this process (peak: Windows peak working set / Linux ru_maxrss)"""
    try:
        import psutil
        mi = psutil.Process().memory_info()
    except Exception:                                          # psutil missing: no report, never a failure
        return "RAM not measured (no psutil)"
    peak = getattr(mi, "peak_wset", None)
    if peak is None:
        try:
            import resource
            peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024     # KB on Linux
        except Exception:
            peak = None
    return f"RAM {mi.rss / 2 ** 30:.2f} GB" + (f", peak {peak / 2 ** 30:.2f} GB" if peak else "")
