"""SfM map step from ARCore's camera poses instead of global positioning (R-235 speed benchmark, 2026-12-03).

On textured recordings that ARCore tracked well, COLMAP's global mapper spends most of its time (scan #7: 54 of 109 min
in global positioning, the rest in bundle adjustment and retriangulation) finding camera positions that ARCore already
measured. Here the cameras start at ARCore's poses (frames.json c2w_arcore, metric, gravity-aligned), COLMAP only
triangulates the matched features with those poses fixed (point_triangulator), then bundle adjustment refines poses,
points and the lens together; triangulation + adjustment repeat `--rounds` times so points lost to the starting lens are
found again. The model stays in ARCore's metric world.

Limits: ARCore re-anchors silently (up to ~1 m, R-071); frames after a jump start far from the truth and bundle adjustment
may not pull them back. Only for recordings ARCore tracked well (analysis.json arcore_tracked); frames without an ARCore
pose are not placed.

  python src/arcore3dgs/arcore_tri.py --work <keyframe dir> --out <sfm dir with database.db> [--rounds 2]
      [--camera_from <model dir>]   start from this model's lens (default: the database camera = ARCore intrinsics)
      [--ba_args "..."]             extra bundle_adjuster options

Writes <out>/sparse/0 (binary + TXT) and <out>/arcore_tri.json (times, counts).
"""
import argparse
import json
import os
import shlex
import shutil
import sqlite3
import subprocess
import sys
import time

import numpy as np
from scipy.spatial.transform import Rotation as Rot

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

G = np.diag([1.0, -1.0, -1.0, 1.0])       # OpenGL camera axes (ARCore) <-> OpenCV (COLMAP)
MODEL_NAMES = {0: "SIMPLE_PINHOLE", 1: "PINHOLE", 2: "SIMPLE_RADIAL", 3: "RADIAL", 4: "OPENCV"}


def arcore_w2c(entry):
    """World-to-camera (OpenCV axes) 4x4 from a frames.json entry, None without a finite ARCore pose."""
    m = entry.get("c2w_arcore", entry.get("c2w"))
    if m is None:
        return None
    c2w = np.array(m, float)
    if not np.isfinite(c2w).all():
        return None
    return np.linalg.inv(c2w @ G)


def pose_line(w2c):
    q = Rot.from_matrix(w2c[:3, :3]).as_quat()                 # x y z w
    t = w2c[:3, 3]
    return f"{float(q[3])!r} {float(q[0])!r} {float(q[1])!r} {float(q[2])!r} {float(t[0])!r} {float(t[1])!r} {float(t[2])!r}"


def db_cameras_images(db):
    c = sqlite3.connect(db)
    cams = {}
    for cid, model, w, h, params in c.execute("select camera_id, model, width, height, params from cameras"):
        cams[cid] = (MODEL_NAMES.get(model, str(model)), w, h, np.frombuffer(params, np.float64))
    imgs = {name: (iid, cid) for iid, name, cid in c.execute("select image_id, name, camera_id from images")}
    try:
        fdata = {did: fid for fid, did, stype in c.execute("select frame_id, data_id, sensor_type from frame_data")}
    except sqlite3.OperationalError:                           # COLMAP < 3.12: no rigs / frames
        fdata = {}
    c.close()
    return cams, imgs, fdata


def write_model(d, cams, imgs, fdata, poses):
    """COLMAP text model (cameras, rigs, frames, images, no points) with the given world-to-camera poses."""
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "cameras.txt"), "w") as f:
        for cid, (model, w, h, p) in cams.items():
            f.write(f"{cid} {model} {w} {h} " + " ".join(repr(float(x)) for x in p) + "\n")
    placed = {n: imgs[n] for n in sorted(poses) if n in imgs}
    with open(os.path.join(d, "images.txt"), "w") as f:
        for n, (iid, cid) in placed.items():
            f.write(f"{iid} {pose_line(poses[n])} {cid} {n}\n\n")
    if fdata:                                                  # COLMAP 4: one single-camera rig, one frame per image
        with open(os.path.join(d, "rigs.txt"), "w") as f:
            for cid in cams:
                f.write(f"{cid} 1 CAMERA {cid}\n")
        with open(os.path.join(d, "frames.txt"), "w") as f:
            for n, (iid, cid) in placed.items():
                f.write(f"{fdata.get(iid, iid)} {cid} {pose_line(poses[n])} 1 CAMERA {cid} {iid}\n")
    open(os.path.join(d, "points3D.txt"), "w").close()
    return len(placed)


def main():
    import toolpaths
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--colmap", default=toolpaths.colmap())
    ap.add_argument("--rounds", type=int, default=2)
    ap.add_argument("--camera_from", default="")
    ap.add_argument("--ba_args", default="")
    a = ap.parse_args()
    db = os.path.join(a.out, "database.db")
    fr = json.load(open(os.path.join(a.work, "frames.json")))["frames"]
    cams, imgs, fdata = db_cameras_images(db)
    if a.camera_from:
        line = [l for l in open(os.path.join(a.camera_from, "cameras.txt")) if l[0] != "#" and l.strip()][0].split()
        cid = int(line[0]); cams[cid] = (line[1], int(line[2]), int(line[3]), np.array(list(map(float, line[4:]))))
    poses = {}
    for x in fr:
        w2c = arcore_w2c(x)
        if w2c is not None:
            poses[x["name"] + ".jpg"] = w2c
    rep = dict(keyframes=len(fr), with_arcore_pose=len(poses), rounds=a.rounds, times_s={})
    t_all = time.time()

    def colmap(name, *args_):
        t0 = time.time()
        with open(os.path.join(a.out, f"arcore_tri_{name}.log"), "w") as f:
            r = subprocess.run([a.colmap, *map(str, args_)], stdout=f, stderr=subprocess.STDOUT)
        rep["times_s"][name] = round(time.time() - t0, 1)
        if r.returncode:
            sys.exit(f"colmap {args_[0]} failed ({r.returncode}), see arcore_tri_{name}.log")

    init = os.path.join(a.out, "arcore_init")
    rep["in_model"] = write_model(init, cams, imgs, fdata, poses)
    sp = os.path.join(a.out, "sparse", "0")
    cur = init
    for rd in range(a.rounds):
        tri = os.path.join(a.out, f"arcore_tri{rd}")
        shutil.rmtree(tri, ignore_errors=True); os.makedirs(tri)
        colmap(f"tri{rd}", "point_triangulator", "--database_path", db, "--image_path", os.path.join(a.work, "images"),
               "--input_path", cur, "--output_path", tri, "--clear_points", 1)
        shutil.rmtree(sp, ignore_errors=True); os.makedirs(sp)
        colmap(f"ba{rd}", "bundle_adjuster", "--input_path", tri, "--output_path", sp,
               "--BundleAdjustment.refine_focal_length", 1, "--BundleAdjustment.refine_extra_params", 1,
               "--BundleAdjustment.refine_principal_point", 0, *shlex.split(a.ba_args))
        cur = sp
    colmap("txt", "model_converter", "--input_path", sp, "--output_path", sp, "--output_type", "TXT")
    n_img = sum(1 for l in open(os.path.join(sp, "images.txt")) if l[0] != "#") // 2
    n_pts = sum(1 for l in open(os.path.join(sp, "points3D.txt")) if l[0] != "#")
    rep.update(placed=n_img, points=n_pts, total_s=round(time.time() - t_all, 1))
    json.dump(rep, open(os.path.join(a.out, "arcore_tri.json"), "w"), indent=1)
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
