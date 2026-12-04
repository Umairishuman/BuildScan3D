import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src", "arcore3dgs"))
import imu  # noqa: E402


def _vint(v):
    out = b""
    while True:
        c = v & 0x7F; v >>= 7
        if v:
            out += bytes([c | 0x80])
        else:
            return out + bytes([c])


def _f(fn, x):
    return _vint(fn << 3 | 5) + struct.pack("<f", x)


def _v(fn, x):
    return _vint(fn << 3) + _vint(x)


def _m(fn, body):
    return _vint(fn << 3 | 2) + _vint(len(body)) + body


def _event(typ, xyz, t, bias=None):
    smp = _v(2, typ) + _f(3, xyz[0]) + _f(4, xyz[1]) + _f(5, xyz[2]) + _v(6, t)
    body = _m(1, smp)
    if bias is not None:
        body += _m(2, _f(3, bias[0]) + _f(4, bias[1]) + _f(5, bias[2]))
    return body


def test_stored_bias_is_found_next_to_the_sample():
    blob = _m(1, _event(16, (0.1, 0.2, 0.3), 1000, bias=(0.0415, 0.0163, -0.0057))) + _m(1, _event(1, (0.0, 9.8, 0.1), 1001))
    samples, biases = [], []
    imu._walk(blob, samples)
    imu._walk_bias(blob, biases)
    assert len(samples) == 2                       # the old sample reader is unchanged
    assert len(biases) == 1 and biases[0][0] == 16
    assert np.allclose(biases[0][1:], (0.0415, 0.0163, -0.0057), atol=1e-6)


def test_result_subtracts_the_bias_and_old_caches_without_it_keep_the_raw_gyro():
    g = np.array([[0.05, 0.02, -0.01], [0.04, 0.01, 0.0]])
    z = dict(gt=np.array([1, 2]), g=g, at=np.array([1]), a=np.array([[0, 9.8, 0]]), gb=np.array([0.04, 0.01, -0.01]))
    r = imu._result(z)
    assert np.allclose(r["gyro"][1], g - [0.04, 0.01, -0.01]) and np.allclose(r["gyro_bias"], [0.04, 0.01, -0.01])
    z.pop("gb")
    assert np.allclose(imu._result(z)["gyro"][1], g)
