"""Compare COLMAP SfM results of the same database (CPU vs CPU vs GPU solver, R-061): model statistics, lens, the
ARCore Sim3, and camera poses of every pair of runs.

Per run (<work_sfm> folder with sparse/0 in TXT, report.json, frames.json, global_mapper.log):
  registered images, 3D points, observations, mean track length, mean reprojection error (px; mean of the
  points3D.txt ERROR column, as model_analyzer reports it), camera model + parameters, ARCore Sim3 scale /
  inliers / median, global_mapper phase times.
Per pair (every A, B with A named before B), over the images both registered:
  sim3     B's camera centres aligned to A's by a similarity (Umeyama, refit on inliers: cameras > 3x the median
           residual are left out and counted): rotation difference (deg) and centre difference (cm, through A's metric
           scale), median / p95 / max over the inliers (and over all cameras)
  metric   the exported metric poses (frames.json c2w, ARCore world, what training uses), no extra alignment:
           centre difference (cm) and rotation difference (deg), median / p95 / max, and B's metric size relative to
           A's (similarity scale fitted on the metric centres)

  python src/arcore3dgs/compare_sfm.py --runs cpu1=<work_sfm> cpu2=<work_sfm> gpu=<work_sfm> --out <file.json>
Needs only numpy. Reads files, writes only --out (and prints a table).
"""
import argparse, itertools, json, os, re
import numpy as np


def qvec2rot(q):
    w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                     [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                     [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


def read_sparse(d):
    cams = {}
    for l in open(os.path.join(d, "cameras.txt")):
        if l[0] == "#" or not l.strip():
            continue
        p = l.split()
        cams[int(p[0])] = dict(model=p[1], w=int(p[2]), h=int(p[3]), params=[float(x) for x in p[4:]])
    imgs = {}
    L = [l for l in open(os.path.join(d, "images.txt")) if l[0] != "#"]
    for l in L[0::2]:
        p = l.split()
        if len(p) < 10:
            continue
        R = qvec2rot([float(x) for x in p[1:5]]); t = np.array([float(x) for x in p[5:8]])
        imgs[os.path.splitext(p[9])[0]] = dict(R=R, C=-R.T @ t, cam=int(p[8]))
    n_pts, n_obs, err = 0, 0, 0.0
    for l in open(os.path.join(d, "points3D.txt")):
        if l[0] == "#":
            continue
        p = l.split()
        if len(p) < 8:
            continue
        n_pts += 1; err += float(p[7]); n_obs += (len(p) - 8) // 2
    return cams, imgs, dict(points=n_pts, observations=n_obs, mean_track_length=n_obs / max(n_pts, 1),
                            mean_reproj_error_px=err / max(n_pts, 1))


def mapper_times(path):
    out = {}
    if not os.path.exists(path):
        return out
    for l in open(path, errors="replace"):
        m = re.search(r"\] (.+?) done in ([0-9.]+) seconds", l)
        if m:
            out[m.group(1)] = float(m.group(2))
        if "compiled without cuDSS" in l:
            out["cudss_fallback_warning"] = True
    return out


def umeyama(src, dst):
    """s, R, t with dst ~ s R src + t (least squares)."""
    ms, md = src.mean(0), dst.mean(0); a, b = src - ms, dst - md
    U, S, Vt = np.linalg.svd(b.T @ a / len(src))
    D = np.eye(3); D[2, 2] = np.sign(np.linalg.det(U @ Vt))
    R = U @ D @ Vt; s = np.trace(np.diag(S) @ D) / (a ** 2).sum(1).mean()
    return s, R, md - s * R @ ms


def robust_umeyama(src, dst, rounds=5):
    """Umeyama on the inliers: refit without points whose residual is > 3x the median (and > 1 % of the scene size).
    Plain least squares is pulled by a few far-off cameras (e.g. sfm_colmap.py's dropped jumps, tens of metres away)."""
    keep = np.ones(len(src), bool)
    for _ in range(rounds):
        s, R, t = umeyama(src[keep], dst[keep])
        r = np.linalg.norm(dst - (s * (R @ src.T)).T - t, axis=1)
        lim = max(3 * np.median(r[keep]), 0.01 * np.ptp(dst, 0).max())
        new = r < lim
        if (new == keep).all():
            break
        keep = new
    return s, R, t, keep


def rot_deg(Ra, Rb):
    c = (np.trace(Ra @ Rb.T) - 1) / 2
    return float(np.degrees(np.arccos(np.clip(c, -1, 1))))


def stats(v):
    v = np.asarray(v, dtype=float)
    return dict(median=float(np.median(v)), p95=float(np.percentile(v, 95)), max=float(v.max())) if len(v) else {}


ap = argparse.ArgumentParser()
ap.add_argument("--runs", nargs="+", required=True, help="name=<work_sfm> ...; the first one is the reference A")
ap.add_argument("--out", required=True)
args = ap.parse_args()
runs = [r.split("=", 1) for r in args.runs]

res = dict(runs={}, pairs={})
data = {}
for name, d in runs:
    cams, imgs, st = read_sparse(os.path.join(d, "sparse", "0"))
    rep = json.load(open(os.path.join(d, "report.json"))) if os.path.exists(os.path.join(d, "report.json")) else {}
    fr = json.load(open(os.path.join(d, "frames.json")))["frames"] if os.path.exists(os.path.join(d, "frames.json")) else []
    data[name] = dict(imgs=imgs, frames={f["name"]: np.array(f["c2w"]) for f in fr}, scale=rep.get("sim3_scale"))
    res["runs"][name] = dict(dir=d, registered=len(imgs), **st,
                             cameras={k: v for k, v in cams.items()},
                             sim3_scale=rep.get("sim3_scale"), align_inliers=rep.get("align_inliers"),
                             align_median_cm=rep.get("align_median_cm"), exported_frames=len(fr),
                             mapper_seconds=mapper_times(os.path.join(d, "global_mapper.log")))

for A, name in itertools.combinations([n for n, _ in runs], 2):
    a, b = data[A], data[name]
    common = sorted(set(a["imgs"]) & set(b["imgs"]))
    pr = dict(common_registered=len(common), only_in_A=len(set(a["imgs"]) - set(b["imgs"])),
              only_in_B=len(set(b["imgs"]) - set(a["imgs"])))
    if len(common) >= 3:
        CA = np.array([a["imgs"][n]["C"] for n in common]); CB = np.array([b["imgs"][n]["C"] for n in common])
        s, Rs, t, keep = robust_umeyama(CB, CA)
        dC = np.linalg.norm(CA - (s * (Rs @ CB.T).T + t), axis=1) * (a["scale"] or 1.0) * 100
        # world-to-camera rotations: B's world rotated by Rs -> R_B' = R_B Rs^T
        dR = np.array([rot_deg(a["imgs"][n]["R"], b["imgs"][n]["R"] @ Rs.T) for n in common])
        pr["sim3"] = dict(scale_B_to_A=float(s), inliers=int(keep.sum()), outliers=int((~keep).sum()),
                          centre_cm=stats(dC[keep]), rotation_deg=stats(dR[keep]),
                          centre_cm_all=stats(dC), rotation_deg_all=stats(dR),
                          units="cm through A's sim3_scale" if a["scale"] else "SfM units x 100 (no report.json)")
    cf = sorted(set(a["frames"]) & set(b["frames"]))
    if cf:
        dCm = [np.linalg.norm(a["frames"][n][:3, 3] - b["frames"][n][:3, 3]) * 100 for n in cf]
        dRm = [rot_deg(a["frames"][n][:3, :3], b["frames"][n][:3, :3]) for n in cf]
        PA = np.array([a["frames"][n][:3, 3] for n in cf]); PB = np.array([b["frames"][n][:3, 3] for n in cf])
        sm, _, _, km = robust_umeyama(PB, PA)          # metric size of B relative to A (1 = same size)
        pr["metric"] = dict(frames=len(cf), centre_cm=stats(dCm), rotation_deg=stats(dRm),
                            size_B_over_A=float(sm), size_fit_inliers=int(km.sum()))
    # (sim3_scale itself is not compared: each SfM run has its own arbitrary scale; metric size_B_over_A is the check)
    res["pairs"][f"{A}_vs_{name}"] = pr

os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
json.dump(res, open(args.out, "w"), indent=1)

f = lambda x, n=3: "-" if x is None else (f"{x:.{n}f}" if isinstance(x, float) else str(x))
print("run | registered | points | observations | track len | reproj px | sim3 scale | f / cx / cy / dist")
for name, r in res["runs"].items():
    cam = next(iter(r["cameras"].values()))
    print(f"{name} | {r['registered']} | {r['points']} | {r['observations']} | {r['mean_track_length']:.4f} | "
          f"{r['mean_reproj_error_px']:.4f} | {f(r['sim3_scale'], 5)} | {cam['model']} {[round(p, 6) for p in cam['params']]}")
    print("    mapper s:", r["mapper_seconds"])
for k, p in res["pairs"].items():
    print(k, json.dumps(p))
