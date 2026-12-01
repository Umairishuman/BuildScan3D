"""Room layout from a metric splat model: walls (any number, any angle), floor, ceiling, corners.

structure.py assumes a box room (the outermost wall on each side of two Manhattan directions). Here:
  1. every --every-th training frame: render the model's depth (1/4 res) and lift the planar regions found by
     plane_seg.py (walls, floor, ceiling, doors, furniture faces) to world points; fit a plane per region
     (kept if the fit is tight: the rendered surface really is flat there).
  2. gravity is +Y (ARCore world): vertical planes become 2D lines in the floor plane, horizontal ones heights.
     Floor / ceiling = lowest / highest strong horizontal cluster.
  3. vertical planes are clustered (angle < --ang deg, offset < --off m) across frames, weighted by area;
     each cluster is refit (robust PCA line on all its points) with its extent along the line and its height.
     A cluster is a WALL if it is tall (>= half the room height) and nothing parallel lies behind it
     (furniture fronts, doors in their frames and pictures sit in front of a wall).
     The ceiling may not lie below the top of the walls (D-072): lower candidates are ignored. A sky-coloured
     "ceiling" over a small part of the room means no roof (open_top; height = top of the walls).
  4. corners = intersections of non-parallel walls whose segments end near each other.
Needs a levelled model (+Y = gravity): sfm_colmap.py does it since D-071; older models: level_model.py.
Works for any number of walls and non-Manhattan angles.

  nerfstudio-env\\Scripts\\python.exe src/arcore3dgs/layout.py --ply <splat.ply> --work <work_sfm> --out <dir>
Outputs: layout.json (floor/ceiling heights, walls with lengths, corners), plan.png (top view), corners.jpg
(corner edges projected into frames).
"""
import os, sys, json, argparse
import numpy as np, cv2, torch, torch.nn.functional as F
from plyfile import PlyData
from gsplat import rasterization
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from openings import find_openings                            # noqa: E402  (#9: doorways / window openings)

ap = argparse.ArgumentParser()
ap.add_argument("--ply", required=True); ap.add_argument("--work", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--every", type=int, default=6); ap.add_argument("--down", type=int, default=4)
ap.add_argument("--ang", type=float, default=6.0); ap.add_argument("--off", type=float, default=0.08)
ap.add_argument("--min_len", type=float, default=0.5)
ap.add_argument("--above_frac", type=float, default=0.03,
                help="a ceiling candidate is rejected if more than this fraction of the opaque splats lies > 15 cm above it")
ap.add_argument("--max_rms", type=float, default=0.05, help="m: a region is used if the rendered surface fits a plane this well")
ap.add_argument("--infer_gap", type=float, default=0.0, help="m, > 0: a missing corner between neighbouring walls is "
                "inferred (marked) when both walls stop at most this far short of it and it lies over the floor (#10); 0 = off")
ap.add_argument("--raised_max", type=float, default=0.0, help="m, > 0: a wall shorter than this whose visible bottom is "
                "more than 0.5 m above the floor is dropped (boards / material leaning on a wall, #11); 0 = off")
ap.add_argument("--cam_band", type=float, nargs=2, default=[0.5, 2.2],
                help="m: a floor this far below the median camera is plausible (handheld phone); outside it, see 2.")
ap.add_argument("--cam_h", type=float, default=1.4, help="m: assumed camera height when no plausible floor is seen")
ap.add_argument("--room_h", type=float, nargs=2, default=[2.0, 5.0], help="m: plausible floor-to-ceiling heights")
ap.add_argument("--debug", action="store_true", help="print every wall candidate and the step that dropped it")
ap.add_argument("--openings", type=int, default=1, help="1: find doorways / window openings from wall gaps (#9); 0: off")
ap.add_argument("--open_cover", type=float, default=0.35, help="open to the sky if the ceiling plane covers less of the floor than this ...")
ap.add_argument("--open_blue", type=float, default=0.15, help="... and its colour is this much bluer than red (sky); see 3c")
args = ap.parse_args()
os.makedirs(args.out, exist_ok=True)
dev = "cuda"; G = np.diag([1, -1, -1, 1.0]); UP = np.array([0.0, 1.0, 0.0])

v = PlyData.read(args.ply)["vertex"]; c = lambda n: torch.tensor(np.asarray(v[n]), dtype=torch.float32, device=dev)
means = torch.stack([c("x"), c("y"), c("z")], 1)
quats = F.normalize(torch.stack([c(f"rot_{i}") for i in range(4)], 1), dim=-1)
scales = torch.exp(torch.stack([c(f"scale_{i}") for i in range(3)], 1)); opac = torch.sigmoid(c("opacity"))
cols = torch.sigmoid(torch.stack([c(f"f_dc_{i}") for i in range(3)], 1) * 0.28209479177387814)  # only geometry matters
meta = json.load(open(os.path.join(args.work, "frames.json"))); d = args.down
W, H = meta["W"] // d, meta["H"] // d
K = np.array([[meta["fx"] / d, 0, meta["cx"] / d], [0, meta["fy"] / d, meta["cy"] / d], [0, 0, 1]])
Kt = torch.tensor(K[None], dtype=torch.float32, device=dev)
vv, uu = np.mgrid[0:H, 0:W]
rays = np.dstack([(uu + 0.5 - K[0, 2]) / K[0, 0], (vv + 0.5 - K[1, 2]) / K[1, 1], np.ones((H, W))])

# ---------------- 1. planar regions -> world planes ----------------
regs = []                                                    # (normal, d, points[<=400], area)
stats_rms = []
frames = meta["frames"][:: args.every]
for f in frames:
    pp = os.path.join(args.work, "planes", f["name"] + ".png")
    pl = cv2.imread(pp, cv2.IMREAD_UNCHANGED) if os.path.exists(pp) else None
    if pl is None or pl.max() == 0:
        continue
    pl = cv2.resize(pl, (W, H), interpolation=cv2.INTER_NEAREST)
    c2w = np.array(f["c2w"]) @ G                             # OpenCV camera -> world
    w2c = torch.tensor(np.linalg.inv(c2w)[None], dtype=torch.float32, device=dev)
    with torch.no_grad():
        out, alpha, _ = rasterization(means, quats, scales, opac, cols, w2c, Kt, W, H, render_mode="RGB+ED")
    D = out[0, ..., 3].cpu().numpy(); A = alpha[0, ..., 0].cpu().numpy()
    Pw = (rays * D[..., None]) @ c2w[:3, :3].T + c2w[:3, 3]
    for k in range(1, int(pl.max()) + 1):
        m = (pl == k) & (A > 0.8)
        if m.sum() < 150:
            continue
        Q = Pw[m]; cen = Q.mean(0); _, sv, Vt = np.linalg.svd(Q - cen, full_matrices=False)
        n = Vt[2]; rms = sv[2] / np.sqrt(len(Q))
        ceiling_like = abs(n @ UP) > 0.95 and cen[1] > c2w[1, 3] + 0.3
        stats_rms.append((rms, ceiling_like))
        if rms > args.max_rms * (2 if ceiling_like else 1):   # the rendered surface is not flat here
            continue
        sel = Q[np.random.default_rng(len(regs)).choice(len(Q), min(400, len(Q)), replace=False)]
        regs.append((n, float(n @ cen), sel, int(m.sum())))
sr = np.array(stats_rms)
print(f"{len(regs)} flat regions of {len(sr)} planar regions from {len(frames)} frames; rendered-plane rms median "
      f"{100 * np.median(sr[:, 0]):.1f} cm (ceiling regions {100 * np.median(sr[sr[:, 1] > 0, 0]) if (sr[:, 1] > 0).any() else float('nan'):.1f} cm)")

# ---------------- 2. floor / ceiling ----------------
hor = [r for r in regs if abs(r[0] @ UP) > 0.95]
ys = np.concatenate([r[2][:, 1] for r in hor]); wts = np.concatenate([np.full(len(r[2]), r[3] / len(r[2])) for r in hor])
hist, edges = np.histogram(ys, bins=np.arange(ys.min() - 0.05, ys.max() + 0.05, 0.02), weights=wts)
peaks = [i for i in range(1, len(hist) - 1) if hist[i] >= hist[i - 1] and hist[i] >= hist[i + 1] and hist[i] > 0.05 * hist.max()]
# the floor is well below every camera, the ceiling above every camera (table tops / counters are in between)
cy_ = np.array([np.array(f["c2w"])[1, 3] for f in meta["frames"]])
# (the ceiling is seen less and at grazing angles: its peak is searched on its own, not relative to the floor's)
def mode_y(sel):
    if sel.sum() < 50:
        return float("nan")
    h_, e_ = np.histogram(ys[sel], bins=np.arange(ys[sel].min() - 0.03, ys[sel].max() + 0.05, 0.02), weights=wts[sel])
    y0 = e_[h_.argmax()] + 0.01
    return float(np.median(ys[sel & (np.abs(ys - y0) < 0.03)]))
floor_y = mode_y(ys < cy_.min() - 0.5)
# A handheld phone is 0.5 - 2.2 m above the floor (median camera 1.37 - 1.41 m above it in R-069, R-134, v9_e2e). A
# floor outside that band is a floater layer: scan_009 (R-135) has no reconstructed floor at all and took one 3.4 m
# below the cameras (room height 7.28 m). Then: the strongest horizontal plane inside the band, or, if there is none,
# an assumed floor --cam_h below the median camera, with a warning. Rooms with a plausible floor are not changed.
cmed, early_warn = float(np.median(cy_)), []
floor_source = "strongest horizontal plane below every camera"
if not (np.isfinite(floor_y) and args.cam_band[0] <= cmed - floor_y <= args.cam_band[1]):
    first_floor = floor_y
    alt = mode_y((ys < cmed - args.cam_band[0]) & (ys > cmed - args.cam_band[1]))
    if np.isfinite(alt):
        floor_y, floor_source = alt, f"strongest horizontal plane {args.cam_band[0]}-{args.cam_band[1]} m below the median camera"
    else:
        floor_y, floor_source = cmed - args.cam_h, f"not seen: assumed {args.cam_h} m below the median camera"
    early_warn.append(f"floor {cmed - first_floor:.2f} m below the median camera is not plausible for a handheld phone "
                      f"-> {floor_source}; heights are less certain")
    print(f"floor y {first_floor:.3f} ({cmed - first_floor:.2f} m below the median camera) -> {floor_y:.3f} ({floor_source})")


def ceiling_y():
    """The ceiling is the horizontal surface above the cameras with (almost) nothing of the model above it.
    The strongest horizontal cluster above the cameras is not always the ceiling: the undersides of AC units, wall
    cabinets, shelves or a partition top are seen more often (the ceiling only at grazing angles). R-030 (lab room)
    took such a surface 1.50 m above the floor in a ~3.1 m tall model. Candidates are the histogram peaks above the
    cameras, strongest first; the first one with < --above_frac of the opaque splats above it wins; if none, the
    highest candidate."""
    sel = ys > cy_.max() + 0.1
    if sel.sum() < 50:
        return float("nan")
    h_, e_ = np.histogram(ys[sel], bins=np.arange(ys[sel].min() - 0.03, ys[sel].max() + 0.05, 0.02), weights=wts[sel])
    h_ = np.convolve(h_, [0.25, 0.5, 0.25], mode="same")
    pk = [i for i in range(len(h_)) if h_[i] > 0.05 * h_.max() and h_[i] >= h_[max(i - 1, 0)] and h_[i] >= h_[min(i + 1, len(h_) - 1)]]
    Py = means[:, 1][opac > 0.5].cpu().numpy()
    cands = []
    for i in sorted(pk, key=lambda i: -h_[i]):
        y0 = e_[i] + 0.01; near = sel & (np.abs(ys - y0) < 0.03)
        if near.sum() < 20:
            continue
        y = float(np.median(ys[near]))
        if any(abs(y - c[0]) < 0.06 for c in cands):
            continue
        cands.append((y, float(h_[i] / h_.max()), float((Py > y + 0.15).mean())))
    for y, w, a in cands:
        print(f"  ceiling candidate y {y:.3f} (height {y - floor_y:.2f} m): weight {w:.2f}, splats above {100 * a:.1f}%")
    if not cands:
        return float("nan")
    # only heights a room can have (R-135: floaters above a featureless room left every real candidate with > 3 % of
    # the splats above it, and the highest one, 7.28 m, was taken)
    top_cam = float(np.percentile(cy_, 98))
    plaus = [c for c in cands if args.room_h[0] <= c[0] - floor_y <= args.room_h[1] and c[0] >= top_cam + 0.4]
    ok = [c for c in (plaus or cands) if c[2] < args.above_frac]
    if ok:
        return ok[0][0]
    if plaus:
        early_warn.append(f"no ceiling candidate between {args.room_h[0]} and {args.room_h[1]} m has (almost) nothing "
                          f"above it (floaters?): the strongest one is taken, {plaus[0][0] - floor_y:.2f} m")
        return plaus[0][0]
    return max(cands)[0]


ceil_y = ceiling_y()
if not np.isfinite(ceil_y):
    print("no ceiling found above the cameras")
height = ceil_y - floor_y
print(f"floor y {floor_y:.3f}, ceiling y {ceil_y:.3f} -> room height {height:.3f} m")

# ---------------- 3. walls ----------------
lines = []                                                   # canonical (theta in [0, pi), rho), points xz, area, y-range
for n, dd, pts, area in regs:
    if abs(n @ UP) > 0.15:
        continue
    n2 = np.array([n[0], n[2]]); n2 /= np.linalg.norm(n2)
    rho = float(n2 @ pts[:, [0, 2]].mean(0)); th = np.arctan2(n2[1], n2[0])
    if th < 0:
        th += np.pi; rho = -rho
    if th >= np.pi:
        th -= np.pi; rho = -rho
    lines.append([th, rho, pts, area])
lines.sort(key=lambda l: -l[3])
clusters = []
for th, rho, pts, area in lines:
    for cl in clusters:
        dth = abs(th - cl["th"]); flip = dth > np.pi / 2
        dth = min(dth, np.pi - dth); r2 = -rho if flip else rho
        if np.degrees(dth) < args.ang and abs(r2 - cl["rho"]) < args.off:
            cl["pts"].append(pts); cl["area"] += area; break
    else:
        clusters.append(dict(th=th, rho=rho, pts=[pts], area=area))
C = np.array([np.array(f["c2w"])[:3, 3] for f in meta["frames"]])
walls = []
for cl in clusters:
    Q = np.concatenate(cl["pts"]); xz = Q[:, [0, 2]]
    for _ in range(3):                                       # robust 2D line fit
        cen = xz.mean(0); _, _, Vt = np.linalg.svd(xz - cen); dirv, nrm = Vt[0], Vt[1]
        r = (xz - cen) @ nrm; keep = np.abs(r) < max(0.03, 2.5 * np.median(np.abs(r)))
        xz_in = xz[keep]
        if len(xz_in) < 50:
            break
        xz = xz_in
    tt = (xz - cen) @ dirv; t0, t1 = np.percentile(tt, [2, 98])
    yr = np.percentile(Q[:, 1], [2, 98])
    side = np.sign((C[:, [0, 2]] - cen) @ nrm)
    if side.mean() < 0:                                      # normal points into the room (towards the cameras)
        nrm = -nrm
    walls.append(dict(cen=cen, dir=dirv, nrm=nrm, t0=t0, t1=t1, y0=yr[0], y1=yr[1], area=cl["area"],
                      cam_side=float(abs(side.mean()))))
def refit(Q):
    xz = Q[:, [0, 2]]
    for _ in range(3):                                       # robust 2D line fit
        cen = xz.mean(0); _, _, Vt = np.linalg.svd(xz - cen); dirv, nrm = Vt[0], Vt[1]
        r = (xz - cen) @ nrm; keep = np.abs(r) < max(0.03, 2.5 * np.median(np.abs(r)))
        if keep.sum() < 50:
            break
        xz = xz[keep]
    tt = (xz - cen) @ dirv; t0, t1 = np.percentile(tt, [2, 98])
    side = np.sign((C[:, [0, 2]] - cen) @ nrm)
    if side.mean() < 0:
        nrm = -nrm
    return cen, dirv, nrm, t0, t1


for w, cl in zip(walls, clusters):
    w["Q"] = np.concatenate(cl["pts"])
# a wall is tall and long
hmin = 0.5 * height if np.isfinite(height) else 1.0
cand = [w for w in walls if w["t1"] - w["t0"] >= args.min_len and (w["y1"] - w["y0"]) >= hmin]
# phantom walls: clusters join planes by angle and offset only, so a few small patches that happen to lie on one line
# metres apart become one long "wall" (R-159, scan #6 R-158: 8.16 m from 5 small regions, area 0.4 % of the strongest
# wall, largest gap 4.14 m) that crosses the room and drops the real walls behind it as "outside" (the L-shaped room
# became a rectangle). Every real wall there is continuous (largest gap <= 0.14 m). A candidate with a gap of more
# than 1.5 m along its points AND a weak area (< 5 % of the strongest candidate) is dropped; a real wall broken by a
# wardrobe or an opening keeps its large area and stays. Found after the merge below (R-101's model: three weak pieces,
# 1.67 - 8.45 m, merge into a 9.65 m phantom only there). A phantom takes part in the merge and may be dropped as a
# furniture front like any surface: it can absorb short furniture pieces, which without it became walls (R-146, R-183).
# But it hides nothing (no real wall is "front" or "outside" because of it) and never becomes a wall itself.
def max_gap(w):
    xz = w["Q"][:, [0, 2]]; t = (xz - w["cen"]) @ w["dir"]
    t = np.sort(t[(np.abs((xz - w["cen"]) @ w["nrm"]) < 0.1) & (t >= w["t0"]) & (t <= w["t1"])])
    return float(np.diff(np.concatenate([[w["t0"]], t, [w["t1"]]])).max())
def find_phantoms(cand):
    amax = max((w["area"] for w in cand), default=0)
    return [w for w in cand if max_gap(w) > 1.5 and w["area"] < 0.05 * amax]
# free-standing furniture (a cupboard side or shelf back standing in the room): the cameras walking alongside it are on
# both sides of it, and it stops well below the ceiling. It is no room boundary: dropped here, so it can neither become
# a wall nor hide the real walls behind it as "outside" (R-146: a 2.25 m face, 1.83 m high, in the middle of the room
# hid the far wall; cameras alongside it on both sides, every real wall 100 % one-sided). A partition wall reaching the
# ceiling stays, wherever the cameras are.
# "Both sides" = 20 - 80 % of those cameras on either side. Under 20 % is NOT both sides: the normal is chosen from all
# cameras, so an inner wall of an L-shaped room can have nearly all the cameras alongside it on its other side (R-180).
def cams_inside(w):
    t = (C[:, [0, 2]] - w["cen"]) @ w["dir"]
    sel = (t > w["t0"]) & (t < w["t1"])
    if sel.sum() < 10:
        return 1.0
    return float(np.mean((C[sel][:, [0, 2]] - w["cen"]) @ w["nrm"] > 0))
top_max = 0.75 * height if np.isfinite(height) else 1.9
standing = [w for w in cand if 0.2 < cams_inside(w) < 0.8 and w["y1"] - floor_y < top_max]
if standing:
    cand = [w for w in cand if not any(w is x for x in standing)]
    print(f"{len(standing)} free-standing surface(s) dropped (cameras on both sides, top below {top_max:.2f} m): "
          + ", ".join(f"{w['t1'] - w['t0']:.2f} m long, {w['y1'] - floor_y:.2f} m high, {cams_inside(w):.0%} of the "
                      f"cameras alongside on one side" for w in standing))
# merge near-duplicates (same wall split by a slight bend in the model): parallel within 8 deg and 0.2 m
merged = True
while merged:
    merged = False
    for i in range(len(cand)):
        for j in range(i + 1, len(cand)):
            a_, b_ = cand[i], cand[j]
            if abs(a_["dir"] @ b_["dir"]) < np.cos(np.radians(8)):
                continue
            if abs((b_["cen"] - a_["cen"]) @ a_["nrm"]) > 0.2:
                continue
            Q = np.concatenate([a_["Q"], b_["Q"]]); cen, dirv, nrm, t0, t1 = refit(Q)
            a_.update(Q=Q, cen=cen, dir=dirv, nrm=nrm, t0=t0, t1=t1, area=a_["area"] + b_["area"],
                      y0=min(a_["y0"], b_["y0"]), y1=max(a_["y1"], b_["y1"]))
            cand.pop(j); merged = True; break
        if merged:
            break
phantom = find_phantoms(cand)
is_phantom = lambda w: any(w is x for x in phantom)
# drop surfaces in front of a wall (furniture fronts, doors, pictures): something parallel lies behind them
inner = []
for w in cand:
    behind = False
    for o in cand:
        if o is w or is_phantom(o) or o["nrm"] @ w["nrm"] < np.cos(np.radians(10)):
            continue
        depth_ = (o["cen"] - w["cen"]) @ (-w["nrm"])             # > 0: o is behind w (further from the room)
        p = [o["cen"] + o["dir"] * o["t0"], o["cen"] + o["dir"] * o["t1"]]
        a_, b_ = sorted([(x - w["cen"]) @ w["dir"] for x in p])
        overlap = max(0.0, min(b_, w["t1"]) - max(a_, w["t0"])) / (w["t1"] - w["t0"])
        if depth_ > 0.05 and overlap > 0.5:
            behind = True; break
    if not behind:
        inner.append(w)
broken = [w for w in inner if is_phantom(w)]
if broken:
    inner = [w for w in inner if not is_phantom(w)]
    print(f"{len(broken)} broken weak surface(s) dropped (gap > 1.5 m, area < 5 % of the strongest): "
          + ", ".join(f"{w['t1'] - w['t0']:.2f} m long, gap {max_gap(w):.2f} m, area {w['area']}" for w in broken))
# drop surfaces outside the room (seen through a doorway): beyond a long wall, within its extent
final = []
for w in inner:
    outside = False
    for o in inner:
        if o is w or o["t1"] - o["t0"] < 2.0:
            continue
        mid = w["cen"] + w["dir"] * (w["t0"] + w["t1"]) / 2
        if (mid - o["cen"]) @ o["nrm"] < -0.15 and o["t0"] - 0.3 < (mid - o["cen"]) @ o["dir"] < o["t1"] + 0.3:
            outside = True; break
    if not outside:
        final.append(w)
# #11 (optional): short surfaces that do not come down to the floor are boards or stacked material in front of a
# wall (scan #7: plank faces 1.06 / 0.57 m long starting 1.21 / 0.60 m up; real walls start at 0.07-0.30 m)
raised = [w for w in final if args.raised_max > 0 and w["t1"] - w["t0"] < args.raised_max and w["y0"] - floor_y > 0.5]
if raised:
    final = [w for w in final if not any(w is x for x in raised)]
    print(f"{len(raised)} short raised surface(s) dropped (not down to the floor): "
          + ", ".join(f"{w['t1'] - w['t0']:.2f} m from {w['y0'] - floor_y:.2f} m up" for w in raised))
if args.debug:
    _mid = lambda w: w["cen"] + w["dir"] * (w["t0"] + w["t1"]) / 2
    for w in sorted(walls, key=lambda w: -(w["t1"] - w["t0"])):
        st_ = ("WALL" if any(w is x for x in final) else "raised" if any(w is x for x in raised) else
               "outside" if any(w is x for x in inner) else
               "free-standing" if any(w is x for x in standing) else
               "broken + weak" if any(w is x for x in broken) else
               "front" if any(w is x for x in cand) else "short, low or merged")
        print(f"  cand mid=({_mid(w)[0]:.2f},{_mid(w)[1]:.2f}) len {w['t1'] - w['t0']:.2f} h {w['y0'] - floor_y:.2f}-{w['y1'] - floor_y:.2f} "
              f"nrm ({w['nrm'][0]:.2f},{w['nrm'][1]:.2f}) area {w['area']} -> {st_}")
print(f"{len(clusters)} vertical plane clusters -> {len(walls) and len(cand)} tall + long after merging -> "
      f"{len(inner)} without furniture fronts -> {len(final)} walls")

# ---------------- 3b. the ceiling may not lie below the top of the walls (D-072) ----------------
# A white, textureless ceiling can be reconstructed too close to the cameras and glass reflects it (scan #2, R-032:
# the strongest plane above the cameras was 1.50 m above the floor, its walls reach 2.3-2.7 m). Walls run up to the
# ceiling, so candidates below the highest wall top (98th percentile of its points) are ignored.
ceil_first, ceil_source, warnings = ceil_y, "horizontal plane above the cameras with almost nothing above it", list(early_warn)
wall_top = max((w["y1"] for w in final), default=float("nan"))
if np.isfinite(wall_top) and not (np.isfinite(ceil_y) and ceil_y >= wall_top):
    c_ = mode_y(ys > wall_top)
    if np.isfinite(c_):
        ceil_y, ceil_source = c_, "strongest horizontal plane above the wall tops"
    else:
        ceil_y, ceil_source = wall_top, "top of the highest wall (no horizontal plane above it)"
    print(f"ceiling {ceil_first - floor_y:.3f} m was below the wall top ({wall_top - floor_y:.3f} m) -> {ceil_y - floor_y:.3f} m ({ceil_source})")
height = ceil_y - floor_y

# ---------------- 3c. open to the sky: no roof (#8, scan #7 R-040: a building under construction) ----------------
# With no roof, the "ceiling" plane is a few sky-coloured splats over a small part of the room. A real ceiling covers
# most of the floor outline (scans #2 / #3 / #8 / newRoom: 47-96 %) in a grey / white / wall colour (blue - red
# <= 0); scan #7's covered 20 % and was sky blue (blue - red 0.25). Both must hold, so a dim or patchy ceiling alone
# never counts as open. Then there is no ceiling and the room height is the top of the walls.
open_top, sky = False, {}
if np.isfinite(ceil_y):
    P_ = means.cpu().numpy(); o_ = opac.cpu().numpy()
    rgb_ = np.stack([np.asarray(v[f"f_dc_{i}"]) for i in range(3)], 1) * 0.28209479177387814 + 0.5
    cell_ = lambda Q: set(map(tuple, np.floor(Q / 0.25).astype(int)))
    on_floor = cell_(P_[(np.abs(P_[:, 1] - floor_y) < 0.06) & (o_ > 0.5)][:, [0, 2]])
    at_ceil = (np.abs(P_[:, 1] - ceil_y) < 0.10) & (o_ > 0.5)
    cover = len(on_floor & cell_(P_[at_ceil][:, [0, 2]])) / max(len(on_floor), 1)
    c_rgb = np.clip(rgb_[at_ceil], 0, 1).mean(0) if at_ceil.any() else np.full(3, np.nan)
    sky = dict(floor_cover=round(float(cover), 3), blue_minus_red=round(float(c_rgb[2] - c_rgb[0]), 3),
               gaussians=int(at_ceil.sum()))
    print(f"ceiling evidence: covers {cover:.0%} of the floor outline, colour blue - red {c_rgb[2] - c_rgb[0]:+.3f}, "
          f"{int(at_ceil.sum())} opaque Gaussians")
    if cover < args.open_cover and c_rgb[2] - c_rgb[0] > args.open_blue and np.isfinite(wall_top):
        open_top = True
        warnings.append(f"open to the sky: the plane at {ceil_y - floor_y:.2f} m is sky-coloured and covers only "
                        f"{cover:.0%} of the floor; no ceiling, height = top of the walls")
        ceil_first_open = ceil_y
        ceil_y, ceil_source = float("nan"), "none: open to the sky (no roof)"
        height = wall_top - floor_y
        print(f"no roof: plane at {ceil_first_open - floor_y:.3f} m is sky -> no ceiling, walls reach {height:.3f} m")
if np.isfinite(height) and height < 2.2:
    warnings.append(f"room height {height:.2f} m is below 2.2 m: check the ceiling")
if np.isfinite(ceil_y) and ceil_y - cy_.max() < 0.3:
    warnings.append(f"ceiling only {ceil_y - cy_.max():.2f} m above the highest camera")
for w_ in warnings:
    print("WARNING:", w_)

# ---------------- 4. corners: walls in angular order around the room centre ----------------
ctr = C[:, [0, 2]].mean(0)
def ang_of(w):
    m_ = w["cen"] + w["dir"] * (w["t0"] + w["t1"]) / 2 - ctr
    return np.arctan2(m_[1], m_[0])
order = sorted(final, key=ang_of)
corners = []
_P = means.cpu().numpy(); _fl = _P[(np.abs(_P[:, 1] - floor_y) < 0.06) & (opac.cpu().numpy() > 0.5)][:, [0, 2]]
floor_box = (np.percentile(_fl, 1, 0), np.percentile(_fl, 99, 0)) if len(_fl) > 100 else None
for k in range(len(order)):
    a, b = order[k], order[(k + 1) % len(order)]
    if abs(a["dir"] @ b["dir"]) > np.cos(np.radians(30)):   # parallel neighbours (a step in the wall): no corner
        continue
    Am = np.stack([a["dir"], -b["dir"]], 1); s_ = np.linalg.solve(Am, b["cen"] - a["cen"])
    X = a["cen"] + s_[0] * a["dir"]
    ga = max(a["t0"] - s_[0], s_[0] - a["t1"], 0); gb = max(b["t0"] - s_[1], s_[1] - b["t1"], 0)
    ia, ib = next(i for i, w in enumerate(final) if w is a), next(i for i, w in enumerate(final) if w is b)
    ang_ = float(np.degrees(np.arccos(abs(a["dir"] @ b["dir"]))))
    if ga > 2.5 or gb > 2.5:                                 # the walls do not meet near here (furniture hides corners)
        # #10: optionally infer it (the outline then closes) if it lies over the floor; the walls keep their extent
        if args.infer_gap > 0 and max(ga, gb) <= args.infer_gap and floor_box is not None and \
                np.all(X >= floor_box[0] - 0.3) and np.all(X <= floor_box[1] + 0.3):
            corners.append(dict(xz=X.tolist(), walls=[ia, ib], angle=ang_, inferred=True, gap=round(float(max(ga, gb)), 2)))
        continue
    corners.append(dict(xz=X.tolist(), walls=[ia, ib], angle=ang_))
    for w, s in ((a, s_[0]), (b, s_[1])):                    # extend / trim the wall to the corner
        w.setdefault("ends", []).append(s)
for w in final:
    e = sorted(w.get("ends", []))
    if len(e) >= 2:
        w["t0"], w["t1"] = e[0], e[-1]
    elif len(e) == 1:
        if abs(e[0] - w["t0"]) < abs(e[0] - w["t1"]):
            w["t0"] = e[0]
        else:
            w["t1"] = e[0]
# #9: doorways and window openings without a leaf: gaps in each wall's surface with the model seen through them
_o = opac.cpu().numpy(); _top = ceil_y if np.isfinite(ceil_y) else wall_top
for w in final:
    w["openings"] = find_openings(_P, _o, w["cen"], w["dir"], w["nrm"], w["t0"], w["t1"], floor_y, _top) \
        if args.openings else []
    for op in w["openings"]:
        print(f"  {op['kind']} on a wall: {op['width']:.2f} m wide, {op['bottom']:.2f}-{op['top']:.2f} m above the floor")
# #10: is this a closed room? Each wall meets its neighbour in a corner (measured or inferred), >= 3 walls.
n_inf = sum(1 for cn in corners if cn.get("inferred"))
# Neighbours in angular order are joined by a corner, or, when nearly parallel (a step: no corner by design, see
# above), by ends within 0.5 m (R-055: newRoom's 0.78 m jog, 16 deg off, ends 0.42 m apart; scan #8's open side,
# 21 deg, 2.31 m apart).
_pairs = {tuple(sorted(cn["walls"])) for cn in corners}
_idx = lambda w: next(i for i, x in enumerate(final) if x is w)
_ends = lambda w: [w["cen"] + w["dir"] * w["t0"], w["cen"] + w["dir"] * w["t1"]]
def _joined(a, b):
    if tuple(sorted((_idx(a), _idx(b)))) in _pairs:
        return True
    return abs(a["dir"] @ b["dir"]) > np.cos(np.radians(30)) and \
        min(np.linalg.norm(p - q) for p in _ends(a) for q in _ends(b)) < 0.5
room_closed = len(final) >= 3 and all(_joined(order[k], order[(k + 1) % len(order)]) for k in range(len(order)))
n_warn = len(warnings)
if len(final) < 3:
    warnings.append(f"only {len(final)} wall(s) found: not a closed room (corridor end, open space or a partial "
                    f"recording); floor area and room size are not known")
elif not room_closed:
    warnings.append(f"outline not closed: {len(corners)} corners for {len(final)} walls and a gap between neighbouring "
                    f"walls; floor area is not computed")
if n_inf:
    warnings.append(f"{n_inf} corner(s) inferred where the walls stop short (not seen)")
for w_ in warnings[n_warn:]:
    print("WARNING:", w_)
# room dimensions wall-to-wall: opposite (anti-parallel) walls, mean separation over their common extent
dims = []
for i in range(len(final)):
    for j in range(i + 1, len(final)):
        a, b = final[i], final[j]
        if a["nrm"] @ b["nrm"] > -np.cos(np.radians(8)):
            continue
        Qb = b["Q"][:, [0, 2]]; sep = float(np.median((Qb - a["cen"]) @ a["nrm"]))
        dims.append(dict(walls=[i, j], distance=abs(sep)))
        print(f"walls {i} <-> {j}: {abs(sep):.3f} m apart")
res = dict(floor_y=floor_y, floor_source=floor_source, ceiling_y=ceil_y, height=height, ceiling_source=ceil_source, open_top=open_top,
           room_closed=room_closed,
           ceiling_evidence=sky,
           ceiling_first_y=ceil_first, wall_top_y=wall_top, warnings=warnings, dimensions=dims,
           walls=[dict(id=k, p0=(w["cen"] + w["dir"] * w["t0"]).tolist(), p1=(w["cen"] + w["dir"] * w["t1"]).tolist(),
                       length=float(w["t1"] - w["t0"]), normal=w["nrm"].tolist(), corners=len(w.get("ends", [])),
                       openings=w.get("openings", []))
                  for k, w in enumerate(final)],
           corners=corners)
json.dump(res, open(os.path.join(args.out, "layout.json"), "w"), indent=1)
for k, w in enumerate(res["walls"]):
    print(f"wall {k}: length {w['length']:.3f} m, {w['corners']} corner(s)")
for cn in corners:
    print(f"corner walls {cn['walls']}: angle {cn['angle']:.1f} deg at x={cn['xz'][0]:.3f} z={cn['xz'][1]:.3f}")

# ---------------- plan.png ----------------
P = means.cpu().numpy(); o = opac.cpu().numpy()
top_ = ceil_y if np.isfinite(ceil_y) else (wall_top if np.isfinite(wall_top) else floor_y + 2.4)
# no floor / ceiling found (partial scans, e.g. TRAINING R-045 / R-046): plan from all opaque splats instead of crashing
y_lo = floor_y + 0.1 if np.isfinite(floor_y) else -np.inf
y_hi = top_ - 0.1 if np.isfinite(top_) else np.inf
m = (o > 0.5) & (P[:, 1] > y_lo) & (P[:, 1] < y_hi)
if not m.any():
    m = o > 0.5
xz = P[m][:, [0, 2]]; lo = np.percentile(xz, 0.5, 0) - 0.5; hi = np.percentile(xz, 99.5, 0) + 0.5
sc = 150; Wp, Hp = ((hi - lo) * sc).astype(int)
img = np.full((Hp, Wp, 3), 255, np.uint8)
q = ((xz - lo) * sc).astype(int); q = q[(q[:, 0] >= 0) & (q[:, 0] < Wp) & (q[:, 1] >= 0) & (q[:, 1] < Hp)]
cnt = np.zeros((Hp, Wp)); np.add.at(cnt, (q[:, 1], q[:, 0]), 1)
img[cnt > 0] = (np.clip(200 - 25 * np.log1p(cnt[cnt > 0])[:, None], 60, 200)).astype(np.uint8)
pt_ = lambda p: tuple(int(x) for x in ((np.array(p) - lo) * sc))
cp = ((C[:, [0, 2]] - lo) * sc).astype(int)
for a_, b_ in zip(cp[:-1], cp[1:]):
    cv2.line(img, tuple(a_), tuple(b_), (230, 180, 120), 1)
for w in res["walls"]:
    cv2.line(img, pt_(w["p0"]), pt_(w["p1"]), (40, 160, 40), 3)
    mid = (np.array(w["p0"]) + np.array(w["p1"])) / 2
    cv2.putText(img, f"{w['length']:.2f} m", pt_(mid), 0, 0.6, (0, 90, 0), 2)
for w in res["walls"]:                                       # openings: blue (doorway) / cyan (window) over the wall
    p0_, p1_ = np.array(w["p0"]), np.array(w["p1"]); dd_ = (p1_ - p0_) / max(np.linalg.norm(p1_ - p0_), 1e-9)
    for op in w["openings"]:
        a_, b_ = p0_ + dd_ * (op["along"] - op["width"] / 2), p0_ + dd_ * (op["along"] + op["width"] / 2)
        cv2.line(img, pt_(a_), pt_(b_), (220, 90, 40) if op["kind"] == "doorway" else (230, 200, 0), 6)
for cn in corners:
    cv2.circle(img, pt_(cn["xz"]), 7, (0, 0, 220), 2 if cn.get("inferred") else -1)   # hollow = inferred
for k_, w_ in enumerate(warnings[:3]):
    cv2.putText(img, "! " + w_[:110], (10, 55 + 25 * k_), 0, 0.55, (0, 0, 200), 2)
cv2.putText(img, f"{'walls ' if open_top else ''}height {height:.2f} m{' (no roof)' if open_top else ''}, {len(final)} walls, "
            f"{len(corners)} corners", (10, 25), 0, 0.7, (0, 0, 0), 2)
cv2.imwrite(os.path.join(args.out, "plan.png"), img)

# ---------------- corners.jpg: vertical corner edges in a few frames ----------------
tiles = []
for f in meta["frames"][:: max(1, len(meta["frames"]) // 60)]:
    c2w = np.array(f["c2w"]) @ G; w2c = np.linalg.inv(c2w)
    vis = []
    for cn in corners:
        seg = []
        for y in np.linspace(floor_y, top_, 20):
            X = w2c @ np.array([cn["xz"][0], y, cn["xz"][1], 1.0])
            if X[2] > 0.2:
                u_, v_ = K[0, 0] * d * X[0] / X[2] + K[0, 2] * d, K[1, 1] * d * X[1] / X[2] + K[1, 2] * d
                if 0 <= u_ < meta["W"] and 0 <= v_ < meta["H"]:
                    seg.append((int(u_), int(v_)))
        if len(seg) > 5:
            vis.append(seg)
    if vis:
        im = cv2.imread(os.path.join(args.work, "images", f["name"] + ".jpg"))
        if im is None:                     # the keyframes of an old run can be gone (R-137, R-180): only a picture is missing
            continue
        for seg in vis:
            for a_, b_ in zip(seg[:-1], seg[1:]):
                cv2.line(im, a_, b_, (0, 0, 255), 4)
        tiles.append(cv2.resize(im, (640, 360)))
    if len(tiles) == 6:
        break
if len(tiles) >= 2:                        # rows of two
    cv2.imwrite(os.path.join(args.out, "corners.jpg"), np.vstack([np.hstack(tiles[i:i + 2]) for i in range(0, len(tiles) - 1, 2)]))
print("->", args.out)
