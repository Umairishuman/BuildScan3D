"""True time of every video frame, from the metadata track ARCore's Recording API stores in dataset.mp4.

The mp4's presentation times (pts) are when the encoder got the picture: up to 0.1 s away from the sensor time and not a
constant (R-193). The 'mett' track next to the video has one protobuf message per video frame; its field 2 holds
  2.3 start of exposure (ns, the clock of the IMU and of poses.csv)   2.6 exposure (ns)   2.8 read-out of the picture (ns)
The time of a frame here is the middle of the exposure of the middle row: start + exposure / 2 + read-out / 2.

  ft = frame_times(dataset_dir)   ->  dict(source, t_ns, start_ns, exposure_ns, readout_ns, pts_s, ok, reason)
index = video frame (0-based, frames.json video_index). source 'mett', or 'pts' when there is no usable track (t_ns is then pts
in ns on its own clock, exposure and read-out from camera.csv or 0, ok = False). Nothing is written to the dataset.
  python src/arcore3dgs/frame_times.py <dataset>
"""
import json
import os
import subprocess
import sys

import numpy as np

KEYS = {(2, 3): "start_ns", (2, 6): "exposure_ns", (2, 8): "readout_ns"}


def _varint(b, i):
    r = s = 0
    while True:
        c = b[i]
        i += 1
        r |= (c & 0x7F) << s
        if c < 0x80:
            return r, i
        s += 7


def parse_message(b, path=(), out=None):
    """{field path: integer} of a protobuf message (varints only, nested messages followed); {} when it is not one."""
    out = {} if out is None else out
    i = 0
    try:
        while i < len(b):
            k, i = _varint(b, i)
            p, w = path + (k >> 3,), k & 7
            if w == 0:
                v, i = _varint(b, i)
                out.setdefault(p, v)
            elif w == 5:
                i += 4
            elif w == 1:
                i += 8
            elif w == 2:
                n, i = _varint(b, i)
                sub, i = b[i:i + n], i + n
                if i > len(b):
                    return {}
                if len(path) < 3:
                    inner = parse_message(sub, p, {})
                    for q, v in inner.items():
                        out.setdefault(q, v)
            else:
                return {}
    except IndexError:
        return {}
    return out


def check_times(t_ns, start_ns, exposure_ns, readout_ns, pts_s=None):
    """'' when the times can be trusted, else the reason why not."""
    t = np.asarray(t_ns, float) / 1e9
    if len(t) < 10:
        return f"only {len(t)} frames"
    d = np.diff(np.asarray(start_ns, float)) / 1e9
    if (d <= 0).any():
        return "start-of-exposure times do not increase"
    med = float(np.median(d))
    if not 0.004 < med < 0.2 or np.mean(np.abs(d - med) > 0.5 * med) > 0.1:
        return f"irregular frame spacing (median {med * 1e3:.1f} ms)"
    e, r = np.asarray(exposure_ns, float) / 1e9, np.asarray(readout_ns, float) / 1e9
    if (e <= 0).any() or np.median(e) > 0.3:
        return "implausible exposure times"
    if (r < 0).any() or np.median(r) > 0.1:
        return "implausible read-out times"
    if pts_s is not None:
        o = np.asarray(pts_s, float) - t
        if np.percentile(np.abs(o - np.median(o)), 95) > 0.25:
            return "the metadata times and the video's presentation times drift apart"
    return ""


def _probe(mp4):
    info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "stream=index,codec_type,codec_tag_string",
                                               "-of", "json", mp4]))
    return info["streams"]


def _packets(mp4, sel):
    p = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", sel, "-show_entries",
                                            "packet=pts_time,size", "-of", "json", mp4]))["packets"]
    return [(float(x.get("pts_time", "nan")), int(x["size"])) for x in p]


def frame_times(dataset):
    mp4 = os.path.join(dataset, "dataset.mp4")
    pts = np.sort(np.array([p for p, _ in _packets(mp4, "v:0")]))
    reason = "no metadata track with one message per video frame"
    for st in _probe(mp4):
        if st.get("codec_type") != "data":
            continue
        pk = _packets(mp4, str(st["index"]))
        if abs(len(pk) - len(pts)) > 2 or not pk:
            continue
        raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", mp4, "-map", f"0:{st['index']}", "-c", "copy", "-f", "data", "-"])
        rec, o = [], 0
        for _, s in pk[:len(pts)]:
            m = parse_message(raw[o:o + s])
            o += s
            rec.append([m.get(k, 0) for k in KEYS])
        rec = np.array(rec, np.int64).reshape(-1, 3)
        if len(rec) != len(pts) or (rec[:, 0] == 0).mean() > 0.01:
            continue
        t = rec[:, 0] + rec[:, 1] // 2 + rec[:, 2] // 2
        reason = check_times(t, rec[:, 0], rec[:, 1], rec[:, 2], pts)
        if not reason:
            return dict(source="mett", t_ns=t, start_ns=rec[:, 0], exposure_ns=rec[:, 1], readout_ns=rec[:, 2], pts_s=pts, ok=True, reason="")
    exp = np.zeros(len(pts))
    ro = np.zeros(len(pts))
    f = os.path.join(dataset, "camera.csv")
    if os.path.exists(f):
        c = np.genfromtxt(f, delimiter=",", skip_header=1)
        if c.ndim == 2 and len(c) and c.shape[1] > 2:
            exp[:], ro[:] = np.nanmedian(c[:, 1]), np.nanmedian(c[:, 2])
    ns = (pts * 1e9).astype(np.int64)
    return dict(source="pts", t_ns=ns, start_ns=ns, exposure_ns=exp.astype(np.int64), readout_ns=ro.astype(np.int64), pts_s=pts, ok=False, reason=reason)


if __name__ == "__main__":
    ft = frame_times(sys.argv[1])
    print(f"source {ft['source']} {ft['reason']}: {len(ft['t_ns'])} frames, exposure median {np.median(ft['exposure_ns']) / 1e6:.2f} ms, "
          f"read-out {np.median(ft['readout_ns']) / 1e6:.2f} ms, frame spacing median {np.median(np.diff(ft['start_ns'])) / 1e6:.2f} ms")
