"""Metric scale of a finished model from objects of known size: a check that does not use ARCore.

scale_check_metric.py measures the scale five ways, but four of them are ARCore seen differently and the fifth (imu) is
weak; a phone whose ARCore drifts (realme since ~2026-11-15, Infinix scan #8: -71.8 %) leaves no outside check. Here the
objects that the semantics stage already found are measured in model units and compared with their usual real size:

  door_top      height of a door's head above the floor: P97 of the door's Gaussians (semantic.json "top"); only where
                the floor was found (layout floor_source not "not seen")
  door_extent   the door's own height (top - bottom), when the floor is not trusted: weaker (its bottom strip is often
                not labelled door)
  door_width    width of the door along its wall (leaf plus whatever of the frame the 2D mask took: broad prior)
  brick_course  period of the brick courses (brick + bed joint) on unplastered walls: peak of the spectrum of the wall
                Gaussians' brightness against height (needs splat.ply)
Reported but not combined (unless asked): plate (smallest side of a socket / switch plate: the detector's box bleeds and
Pakistani plates come in several sizes), room_height (ceiling height: a plausibility check, not a known size).

Candidates are taken from semantic.json's accepted AND rejected fixtures, and gated by scale-free rules (aspect ratio,
reaching the floor relative to its own height, sitting in a wall relative to its own height), because semantic3d.py's
rules are metric (a door must be 0.45 - 2 m wide): on a model at the wrong scale every door is "rejected".

Factor convention = scale_check_metric.py: f = true size / model size ("1.01: the model is 1 % too small"), sigma is
relative (of log f). Per class: instance factors prior / measured, outliers out (more than max(3 MAD, 10 %) from the
median), mean of the logs; sigma = sqrt(prior^2 + scatter^2 / n): the prior's error is shared by every door of one
building (doors of one house are one size), so it does not average out over instances. Classes are combined like
scale_check_metric.combine (inverse variance of the logs, sigma raised by the Birge ratio).

  python src/arcore3dgs/object_scale.py --model <gs folder> --json <out.json> [--use_plates] [--no_bricks]
numpy only (scipy not needed), CPU; reads splat.ply only for the brick courses.
"""
import argparse
import json
import os
import sys

import numpy as np

# ---------------------------------------------------------------- priors (real sizes, metres, 1 sigma)
# Measured quantity -> prior. "basis" says where the number comes from; "rel" = sigma / value is what limits the class.
PRIORS = {
    "door_top": dict(
        value=2.06, sigma=0.055,
        basis="head of an interior door above the finished floor: UK 1981 mm (6'6\") and 2040 mm metric leaves, US 2032 mm "
              "(6'8\"), common Pakistani 7 ft (2134 mm) frames; centre of 1.98 - 2.13 m, sigma = range / sqrt(12) plus "
              "~2 cm for leaf top vs frame head in the 2D mask. Not checked against a Pakistani building code (none found "
              "in the repo). The detector's P97 top sits ~1.5 cm below the door's top (TOP_BIAS)."),
    "door_extent": dict(
        value=1.90, sigma=0.10,
        basis="door_top minus the strip at the bottom that is not labelled door (bottom 0.05 - 0.27 m in the four rooms "
              "with accepted doors: newRoom, roomAttemptSadness2, scan_009, scan_014): 2.06 - 0.16; broad. Used only "
              "where the floor was not found."),
    "door_width": dict(
        value=0.90, sigma=0.12,
        basis="interior door leaves 0.76 - 0.91 m (UK 762 / 838 mm, US 30 - 36 in, Pakistani 2'6\" - 3'), plus 0 - 0.15 m "
              "of frame in the mask; main / double doors wider (rejected as outliers). Broad: 13 %."),
    "brick_course": dict(
        value=0.084, sigma=0.005,
        basis="Pakistani common burnt clay brick, nominal 9 x 4.5 x 3 in (229 x 114 x 76 mm); kiln bricks are often "
              "smaller (~70 - 73 mm high); bed joints 8 - 13 mm: course 0.078 - 0.089 m. Not checked against a "
              "standard document; English bricks (65 mm + 10 mm = 75 mm) would be 11 % off."),
    "plate": dict(
        value=0.095, sigma=0.020,
        basis="smallest side of a socket / switch plate: BS 1363 single plate 86 mm, Pakistani boards 3 - 4 in "
              "(76 - 102 mm) on the short side; the 2D mask and 4 cm voxel components add ~1 cm. Reported only."),
    "room_height": dict(
        value=3.0, sigma=0.40,
        basis="floor to ceiling in Pakistani houses ~2.6 - 3.7 m (9 - 12 ft); not a known size: plausibility only."),
}
TOP_BIAS = 0.0075        # P97 / P99 of door Gaussians' heights, median over 7 doors of newRoom gs_v9final (2026-12-04)
OUTLIER = 0.10           # an instance more than max(3 MAD, 10 %) from its class median is rejected
MEAS = dict(door_top=0.02, door_extent=0.04, door_width=0.06, brick_course=0.02, plate=0.15, room_height=0.0)
COMBINE_DEFAULT = ("door_top", "door_extent", "door_width", "brick_course")
MIN_N = dict(brick_course=2)     # one striped wall is not a brick room: two walls must agree (within the outlier rule)


# ---------------------------------------------------------------- reading
def find_inputs(model):
    """semantic.json (semantic_refined > semantic_v10 > semantic) and layout.json (layout_refined > layout) of a gs folder"""
    sem = next((os.path.join(model, d, "semantic.json") for d in ("semantic_refined", "semantic_v10", "semantic")
                if os.path.exists(os.path.join(model, d, "semantic.json"))), None)
    lay = next((os.path.join(model, d, "layout.json") for d in ("layout_refined", "layout")
                if os.path.exists(os.path.join(model, d, "layout.json"))), None)
    return sem, lay


def floor_trusted(layout):
    src = (layout or {}).get("floor_source") or ""
    return not src.startswith("not seen")


def read_ply(path, names=("x", "y", "z", "f_dc_0", "f_dc_1", "f_dc_2", "opacity")):
    """the columns `names` of a binary little-endian float PLY (3DGS splat), without plyfile"""
    with open(path, "rb") as f:
        hdr = b""
        while not hdr.endswith(b"end_header\n"):
            line = f.readline()
            if not line:
                raise ValueError(f"{path}: no end_header")
            hdr += line
        lines = hdr.split(b"\n")
        if not any(l.startswith(b"format binary_little_endian") for l in lines):
            raise ValueError(f"{path}: not binary little endian")
        props = [l.split() for l in lines if l.startswith(b"property")]
        if any(p[1] != b"float" for p in props):
            raise ValueError(f"{path}: only float properties are read")
        props = [p[-1].decode() for p in props]
        n = int([l for l in lines if l.startswith(b"element vertex")][0].split()[-1])
        a = np.fromfile(f, dtype="<f4", count=n * len(props)).reshape(n, len(props))
    return {k: a[:, props.index(k)].astype(np.float64) for k in names}


# ---------------------------------------------------------------- doors and plates from semantic.json
def door_candidates(sem, floor_ok, min_views=6, min_gaussians=1000):
    """Door candidates from accepted fixtures and rejected ones, gated without a metric threshold. Returns a list of
    dicts: id, source (fixture / rejected), top, bottom, width, extent, keep (bool), why."""
    acc = [(f"fixture_{i}", "fixture", f) for i, f in enumerate(sem.get("fixtures", [])) if f.get("cls") == "door"]
    rej = [(f"rejected_{i}", "rejected", f) for i, f in enumerate(sem.get("rejected", [])) if f.get("cls") == "door"]
    out = []
    for cid, src, f in acc + rej:
        top, bot, wid = float(f["top"]), float(f["bottom"]), float(f["width"])
        ext = top - bot
        d = dict(id=cid, source=src, top=top, bottom=bot, width=wid, extent=ext, views=int(f.get("views", 0)),
                 gaussians=int(f.get("gaussians", 0)), into_room=f.get("into_room"), keep=False, why="")
        size = top if floor_ok else ext                        # the door's own height: the scale-free yardstick
        if src == "rejected" and "merged into a door" in f.get("rejected", ""):
            d["why"] = "fragment merged into a door"
        elif d["views"] < min_views:
            d["why"] = f"seen in {d['views']} < {min_views} frames"
        elif d["gaussians"] < min_gaussians:
            d["why"] = f"{d['gaussians']} < {min_gaussians} Gaussians (fragment)"
        elif size <= 0 or wid <= 0:
            d["why"] = "no size"
        elif not 1.6 <= size / wid <= 3.6:
            d["why"] = f"height / width {size / wid:.2f} outside 1.6 - 3.6"
        elif floor_ok and not -0.05 * top <= bot <= 0.15 * top:
            d["why"] = f"does not reach the floor (bottom {bot / top:.2f} of its top)"
        elif f.get("wall") is None or f.get("into_room") is None:
            d["why"] = "not on a wall"
        elif not -0.17 <= float(f["into_room"]) / size <= 0.075:
            d["why"] = f"not in the wall plane (into the room {float(f['into_room']) / size:.2f} of its height)"
        else:
            d["keep"] = True
        out.append(d)
    # a rejected candidate on top of an accepted door is the same door seen again
    kept_acc = [(np.array(sem["fixtures"][int(c["id"].split("_")[1])]["position"]), c) for c in out
                if c["keep"] and c["source"] == "fixture"]
    for c in out:
        if c["keep"] and c["source"] == "rejected":
            p = np.array(sem["rejected"][int(c["id"].split("_")[1])]["position"])
            if any(np.linalg.norm(p - q) < 0.3 * max(c["top"] if floor_ok else c["extent"], 1e-9) for q, _ in kept_acc):
                c["keep"], c["why"] = False, "duplicate of an accepted door"
    return out


def plate_candidates(sem, min_views=10):
    """socket / switch plates: smallest side of accepted fixtures; square-ish only (a board of several plates is not one
    size)"""
    out = []
    for i, f in enumerate(sem.get("fixtures", [])):
        if f.get("cls") not in ("power socket", "light switch"):
            continue
        a, b = float(f["width"]), float(f["height"])
        d = dict(id=f"fixture_{i}", cls=f["cls"], width=a, height=b, side=min(a, b), views=int(f.get("views", 0)),
                 keep=False, why="")
        if d["views"] < min_views:
            d["why"] = f"seen in {d['views']} < {min_views} frames"
        elif min(a, b) <= 0 or max(a, b) / min(a, b) > 1.6:
            d["why"] = "not square-ish (aspect > 1.6)"
        else:
            d["keep"] = True
        out.append(d)
    return out


# ---------------------------------------------------------------- brick courses
def course_period(h, lum, height, dz=None, chunk_t=None, t=None, min_courses=12, max_courses=150):
    """Period of horizontal stripes in brightness `lum` against height `h` (model units) of one wall's Gaussians.
    The spectrum is averaged over chunks along the wall (`t`, `chunk_t` wide) so a slightly tilted wall does not smear
    it. Search band: height / max_courses .. height / min_courses (wide on purpose: the wall's DOMINANT stripe is
    found, and brick_walls() then asks whether it is brick-like). Score of a period p: A(1/p) + A(2/p) + 0.5 A(3/p)
    (bed joints are thin lines: strong harmonics), A = spectrum / its median in the band. Returns dict(period,
    prominence, chunks, n) or None."""
    if len(h) < 500 or not np.isfinite(height) or height <= 0:
        return None
    dz = dz or height / 750.0
    pmin, pmax = height / max_courses, height / min_courses
    t = np.zeros(len(h)) if t is None else t
    chunk_t = chunk_t or max(height / 6.0, 1e-6)
    nfft = 1 << int(np.ceil(np.log2(max(8 * height / dz, 1024))))
    acc, nch = None, 0
    for c0 in np.arange(t.min(), t.max() + 1e-9, chunk_t):
        s = (t >= c0) & (t < c0 + chunk_t)
        if s.sum() < 300:
            continue
        hb = np.floor((h[s] - h[s].min()) / dz).astype(int)
        cnt = np.bincount(hb); sm = np.bincount(hb, lum[s]); ok = cnt >= 2
        if ok.sum() < 3 * pmax / dz or ok.mean() < 0.5:
            continue
        prof = np.interp(np.arange(len(cnt)), np.nonzero(ok)[0], sm[ok] / cnt[ok])
        kw = int(3 * pmax / dz) | 1                            # high-pass: minus a moving average over 3 longest periods
        pad = np.pad(prof, kw // 2, mode="reflect")
        x = (prof - np.convolve(pad, np.ones(kw) / kw, mode="valid")) * np.hanning(len(prof))
        F = np.abs(np.fft.rfft(x, n=nfft)) ** 2
        if F.sum() <= 0:
            continue
        acc = F / F.sum() if acc is None else acc + F / F.sum(); nch += 1
    if acc is None:
        return None
    f = np.fft.rfftfreq(nfft, dz)
    band = (f >= 1 / pmax) & (f <= 1 / pmin)
    if band.sum() < 5:
        return None
    A = acc / np.median(acc[band])
    Amax = np.maximum.reduce([np.roll(A, k) for k in (-2, -1, 0, 1, 2)])   # tolerant to the peak's bin
    at = lambda fr: np.interp(fr, f, Amax, right=0.0)                       # noqa: E731
    fb = f[band]
    score = A[band] + at(2 * fb) + 0.5 * at(3 * fb)
    is_peak = (A[band] >= np.roll(A, 1)[band]) & (A[band] >= np.roll(A, -1)[band]) & (A[band] >= 4.0)
    if not is_peak.any():
        return None
    j = np.argmax(np.where(is_peak, score, -np.inf)); fj = fb[j]
    # parabolic refinement of the peak frequency
    k = np.nonzero(band)[0][j]
    if 0 < k < len(A) - 1:
        a, b, c = A[k - 1], A[k], A[k + 1]; den = a - 2 * b + c
        if den < 0:
            fj = f[k] + 0.5 * (a - c) / den * (f[1] - f[0])
    return dict(period=float(1 / fj), prominence=float(A[band][j]), harmonic=float(at(2 * fj)), chunks=int(nch),
                n=int(len(h)))


def brick_walls(model, layout, band_frac=0.02, min_prominence=8.0, courses=(22, 55)):
    """Course period per layout wall: Gaussians within band_frac x room height of the wall plane (not the wall labels:
    on a badly scaled / bent model they are nearly empty), opaque (> 0.5). A wall counts as brick if its dominant
    stripe stands out (>= min_prominence x the spectrum's median) and repeats `courses` times over the room height:
    22 - 55 courses of 0.084 m are 1.85 - 4.6 m, a bound that does not depend on the model's scale and keeps plaster
    texture, skirting, tiles and furniture out (on the plastered rooms of 2026-12-04 their dominant stripes repeat
    12 - 19 or > 100 times). Returns a list of per-wall dicts."""
    ply = os.path.join(model, "splat.ply")
    if not os.path.exists(ply) or not layout or not layout.get("walls"):
        return []
    v = read_ply(ply)
    P = np.c_[v["x"], v["y"], v["z"]]; op = 1 / (1 + np.exp(-v["opacity"]))
    lum = 0.5 + 0.28209 * (0.299 * v["f_dc_0"] + 0.587 * v["f_dc_1"] + 0.114 * v["f_dc_2"])
    keep = op > 0.5; P, lum = P[keep], lum[keep]
    H = layout.get("height")
    if H is None or not np.isfinite(H) or H <= 0:
        H = float(np.percentile(P[:, 1], 98) - np.percentile(P[:, 1], 2))
    band = band_frac * H
    out = []
    for k, w in enumerate(layout["walls"]):
        p0, p1 = np.array(w["p0"], float), np.array(w["p1"], float); L = float(np.linalg.norm(p1 - p0))
        if L < 0.15 * H:
            continue
        d = (p1 - p0) / L; nrm = np.array([-d[1], d[0]])
        rel = P[:, [0, 2]] - p0; tt = rel @ d; sd = rel @ nrm
        m = (np.abs(sd) < band) & (tt > 0) & (tt < L)
        r = course_period(P[m, 1], lum[m], H, t=tt[m])
        rec = dict(wall=k, length=round(L, 3), gaussians=int(m.sum()))
        if r is None:
            rec.update(keep=False, why="no periodic pattern")
        else:
            rec.update({kk: (round(vv, 5) if isinstance(vv, float) else vv) for kk, vv in r.items()})
            nc = H / r["period"]; rec["courses"] = round(float(nc), 1)
            if r["prominence"] < min_prominence:
                rec.update(keep=False, why=f"peak {r['prominence']:.1f} < {min_prominence} x median")
            elif not courses[0] <= nc <= courses[1]:
                rec.update(keep=False, why=f"{nc:.0f} repeats over the room height, not {courses[0]} - {courses[1]}: not brick")
            else:
                rec.update(keep=True, why="")
        out.append(rec)
    return out


# ---------------------------------------------------------------- combination
def robust_class(measured, prior, meas_sigma, min_n=1):
    """measured: model-unit sizes of one class. Returns (result dict, keep mask). Factor = prior / measured. Fewer than
    min_n kept instances: no result (the keep mask still says which agreed)."""
    m = np.asarray(measured, float)
    if len(m) == 0:
        return None, np.zeros(0, bool)
    x = np.log(prior["value"] / m)
    med = np.median(x); mad = 1.4826 * np.median(np.abs(x - med))
    keep = np.abs(x - med) <= max(3 * mad, OUTLIER)
    xk = x[keep]; n = int(keep.sum())
    scatter = float(np.std(xk, ddof=1)) if n >= 3 else meas_sigma
    scatter = max(scatter, meas_sigma)
    if n < min_n:
        return None, keep
    rel = prior["sigma"] / prior["value"]
    sg = float(np.sqrt(rel ** 2 + scatter ** 2 / n))
    return dict(factor=float(np.exp(xk.mean())), sigma=sg, n=n, n_rejected=int(len(m) - n), prior_rel=round(rel, 4),
                scatter=round(scatter, 4), median_measured=float(np.median(m[keep]))), keep


def combine(classes, use):
    parts = [(n, np.log(r["factor"]), r["sigma"]) for n, r in classes.items() if r and n in use and r["n"] > 0]
    if not parts:
        return None
    x = np.array([p[1] for p in parts]); s = np.array([p[2] for p in parts]); w = 1 / s ** 2
    m = (w * x).sum() / w.sum()
    birge = float(np.sqrt((w * (x - m) ** 2).sum() / (len(x) - 1))) if len(x) > 1 else 1.0
    sg = max(1.0, birge) / np.sqrt(w.sum())
    return dict(factor=float(np.exp(m)), sigma=float(sg), n=int(sum(classes[p[0]]["n"] for p in parts)),
                classes=[p[0] for p in parts], weights=[round(float(v), 3) for v in w / w.sum()], birge=birge)


def verdict(comb, limit=0.05):
    """same wording as scale_check_metric.verdict (NFR6: 5 %)"""
    if comb is None:
        return "unknown: no object of known size"
    d, s = comb["factor"] - 1, comb["sigma"]; txt = f"{100 * d:+.2f} %, 2 sigma {200 * s:.2f} %"
    if 2 * s > limit:
        return f"unsure: the scale is not known to {100 * limit:.0f} % ({txt})" + ("; probably wrong" if abs(d) > max(3 * s, limit) else "")
    if abs(d) <= 2 * s:
        return f"ok: no correction is justified ({txt})"
    return (f"offset: significant, within {100 * limit:.0f} % ({txt})" if abs(d) + 2 * s <= limit else
            f"WRONG SCALE: outside {100 * limit:.0f} % or not excluded ({txt})")


def measure(sem, layout, bricks=None, use=COMBINE_DEFAULT):
    """All classes of one model from its semantic.json / layout.json dicts and (optional) brick_walls() output."""
    fl = floor_trusted(layout)
    doors = door_candidates(sem, fl)
    plates = plate_candidates(sem)
    instances, classes = [], {}

    def add(cname, items, size_key):
        k = [it for it in items if it["keep"]]
        res, keep = robust_class([it[size_key] for it in k], PRIORS[cname], MEAS[cname], MIN_N.get(cname, 1))
        classes[cname] = res
        j = 0
        for it in items:
            rec = dict(cls=cname, id=it.get("id", it.get("wall")), measured=round(float(it.get(size_key, np.nan)), 4)
                       if it.get(size_key) is not None else None, prior=PRIORS[cname]["value"])
            if it["keep"]:
                rec["factor"] = round(PRIORS[cname]["value"] / it[size_key], 4)
                rec["used"] = bool(keep[j]) and res is not None
                if not keep[j]:
                    rec["why"] = "outlier in its class"
                else:
                    rec["why"] = "" if res is not None else f"class needs >= {MIN_N.get(cname, 1)} agreeing instances"
                j += 1
            else:
                rec["used"] = False; rec["why"] = it["why"]
            instances.append(rec)

    if fl:
        add("door_top", [dict(d, top_c=d["top"] * (1 + TOP_BIAS)) for d in doors], "top_c")
    else:
        add("door_extent", doors, "extent")
    add("door_width", doors, "width")
    if bricks is not None:
        add("brick_course", [dict(b, id=f"wall_{b['wall']}") for b in bricks if "period" in b] +
            [dict(b, id=f"wall_{b['wall']}") for b in bricks if "period" not in b], "period")
    add("plate", plates, "side")
    H = (layout or {}).get("height")
    if H is not None and np.isfinite(H) and H > 0 and fl and not (layout or {}).get("open_top"):
        classes["room_height"] = dict(factor=PRIORS["room_height"]["value"] / H,
                                      sigma=PRIORS["room_height"]["sigma"] / PRIORS["room_height"]["value"], n=1,
                                      n_rejected=0, prior_rel=round(PRIORS["room_height"]["sigma"] / PRIORS["room_height"]["value"], 4),
                                      scatter=0.0, median_measured=float(H))
    else:
        classes["room_height"] = None
    comb = combine(classes, use)
    return dict(floor_trusted=fl, instances=instances, classes=classes, combined=comb, verdict=verdict(comb),
                used_classes=list(use))


def check(model, use=COMBINE_DEFAULT, bricks=True):
    sem_p, lay_p = find_inputs(model)
    if sem_p is None:
        return dict(model=model, error="no semantic.json", combined=None, verdict=verdict(None))
    sem = json.load(open(sem_p)); lay = json.load(open(lay_p)) if lay_p else {}
    bw = brick_walls(model, lay) if bricks else None
    out = dict(model=os.path.normpath(model), semantic=sem_p, layout=lay_p,
               convention="factor f = true size / model size (as scale_check_metric.py); sigma relative (of log f)",
               priors=PRIORS, brick_walls=bw)
    out.update(measure(sem, lay, bw, use))
    return out


def as_source(result):
    """this check as a scale_check_metric.py source: dict(factor, sigma, n) or None"""
    c = result.get("combined") if result else None
    return None if c is None else dict(factor=c["factor"], sigma=c["sigma"], n=c["n"], classes=c["classes"])


def show(r):
    print(f"{r['model']}  (floor {'found' if r.get('floor_trusted') else 'NOT found'})")
    for n, c in (r.get("classes") or {}).items():
        mark = "" if n in r.get("used_classes", ()) else "  (not combined)"
        if c is None:
            print(f"  {n:13s}       -   no instance{mark}")
        else:
            print(f"  {n:13s} {c['factor']:7.4f}  sigma {100 * c['sigma']:5.1f} %  n {c['n']:2d} (+{c['n_rejected']} out)  "
                  f"median measured {c['median_measured']:.4f}{mark}")
    c = r.get("combined")
    if c:
        print(f"  {'COMBINED':13s} {c['factor']:7.4f}  sigma {100 * c['sigma']:5.1f} %  from {', '.join(c['classes'])} "
              f"(weights {c['weights']}, Birge {c['birge']:.2f})")
    print("  verdict:", r["verdict"])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--model", required=True, help="gs folder (splat.ply, semantic_*/semantic.json, layout*/layout.json)")
    ap.add_argument("--json", default="")
    ap.add_argument("--use_plates", action="store_true", help="also combine socket / switch plates")
    ap.add_argument("--no_bricks", action="store_true", help="skip the brick courses (do not read splat.ply)")
    a = ap.parse_args(argv)
    use = COMBINE_DEFAULT + (("plate",) if a.use_plates else ())
    r = check(a.model, use, bricks=not a.no_bricks)
    show(r)
    if a.json:
        with open(a.json, "w") as f:
            json.dump(r, f, indent=1, allow_nan=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
