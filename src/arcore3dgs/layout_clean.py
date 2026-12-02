"""Drop wall remnants from a finished layout.json (CPU, numpy only; post-processing of layout.py's output).

Why (R-188, R-205): layout.py joins the walls in angular order around the room and then trims every wall to its corners. A
short surface standing in a corner (R-146's: a 0.57 m piece 1.88 m high, 1 % of the area of a real wall, 21 deg off the wall
next to it) passes the wall tests, sits between the two real walls in that order and takes the corner: the two real walls each
meet IT instead of each other, and the trimming cuts it down to the few centimetres between the two corners (1.6 cm on
R-146, 4.3 cm on R-188, 24.6 cm on v9planar). The room then has a 5th wall and two corners of 32 - 58 deg instead of one of
90 deg, and wall_refine.py cannot move either real wall without turning the remnant inside out.

Rule (general, not for one room): a wall is a REMNANT when
  * both its ends are measured corners (not inferred), with two different walls A and B,
  * it is shorter than --max_len AND shorter than --ratio x the shorter of A and B,
  * it has no openings.
Then, by how A and B meet (layout.py's own 30 deg test for "parallel neighbours"):
  corner  A and B not parallel: the remnant is dropped and A, B are joined in their own intersection (A's end and B's end move
          there; the move is at most |remnant| / sin(angle A-B), and refused beyond --max_move);
  step    A and B parallel: the remnant is a jog between them. Dropped only if shorter than --step_max (layout.py's plane
          clustering tolerance, --off 0.08 m: a jog that small cannot be told from one wall); A and B keep their ends (they are
          then joined the way layout.py joins parallel neighbours: ends < 0.5 m apart). Longer steps are real and stay.
Repeated until nothing changes. Walls are renumbered (ids 0..n-1 again); corners and dimensions follow; dimensions that
involved a dropped wall are removed. Every other key is kept as it is (warnings included). What changed, and the map from
old to new wall ids, is written under the new key "layout_clean".

  python src/arcore3dgs/layout_clean.py --layout <gs>/layout/layout.json --out <new layout.json>
"""
import argparse
import copy
import json
import os
import sys

import numpy as np

DEFAULT = dict(max_len=0.30, ratio=0.10, step_max=0.08, max_move=0.30, parallel_deg=30.0, tol=1e-3)


def _geom(w):
    p0, p1 = np.array(w["p0"], float), np.array(w["p1"], float); L = float(np.linalg.norm(p1 - p0))
    n = np.array(w["normal"], float); n = n / max(np.linalg.norm(n), 1e-12)
    d = (p1 - p0) / L if L > 1e-9 else np.array([-n[1], n[0]])
    return p0, p1, d


def _cross(p, d, q, e):
    """the point where p + t d meets q + s e, or None (parallel)"""
    den = d[0] * e[1] - d[1] * e[0]
    if abs(den) < 1e-9:
        return None
    t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den
    return p + t * d


def _end_at(w, X, tol):
    """0 / 1: which end of wall w lies at X (within tol), None if neither"""
    p0, p1, _ = _geom(w); a, b = np.linalg.norm(p0 - X), np.linalg.norm(p1 - X)
    if min(a, b) > tol:
        return None
    return 0 if a <= b else 1


def find_remnant(lay, p):
    """(wall index, kind, info) of the first remnant, or None. kind: 'corner' or 'step'"""
    W, Cn = lay["walls"], lay.get("corners", [])
    for k, w in enumerate(W):
        cs = [c for c in Cn if k in c["walls"] and len(set(c["walls"])) == 2]
        if len(cs) != 2 or any(c.get("inferred") for c in cs) or w.get("openings"):
            continue
        nb = [c["walls"][0] if c["walls"][1] == k else c["walls"][1] for c in cs]
        if nb[0] == nb[1]:
            continue
        La, Lb = W[nb[0]]["length"], W[nb[1]]["length"]
        if not (w["length"] < p["max_len"] and w["length"] < p["ratio"] * min(La, Lb)):
            continue
        ends = [_end_at(W[a], np.array(c["xz"], float), p["tol"]) for a, c in zip(nb, cs)]
        da, db = _geom(W[nb[0]])[2], _geom(W[nb[1]])[2]
        parallel = abs(float(da @ db)) > np.cos(np.radians(p["parallel_deg"]))
        info = dict(wall=k, length=float(w["length"]), neighbours=nb, neighbour_lengths=[float(La), float(Lb)],
                    corners=[[float(x) for x in c["xz"]] for c in cs], corner_angles=[float(c.get("angle", np.nan)) for c in cs],
                    angle_between_neighbours=float(np.degrees(np.arccos(min(1.0, abs(float(da @ db)))))))
        if parallel:
            if w["length"] < p["step_max"]:
                return k, "step", dict(info, ends=ends)
            continue
        if None in ends:
            continue                                         # a neighbour does not end at the corner: not a plain bridge
        Y = _cross(_geom(W[nb[0]])[0], da, _geom(W[nb[1]])[0], db)
        if Y is None:
            continue
        move = max(float(np.linalg.norm(Y - np.array(c["xz"], float))) for c in cs)
        if move > p["max_move"]:
            continue
        # the neighbours must not turn inside out (their kept end and the new corner on the same side as before)
        ok = True
        for a, e in zip(nb, ends):
            p0, p1, d = _geom(W[a]); keep, old = (p1, p0) if e == 0 else (p0, p1)
            if float((old - keep) @ (Y - keep)) <= 0:
                ok = False
        if ok:
            return k, "corner", dict(info, ends=ends, new_corner=[float(Y[0]), float(Y[1])], corner_move=move)
    return None


def _drop(lay, k, kind, info):
    """a copy of lay without wall k (and what follows from it); returns (layout, old -> new index map)"""
    new = copy.deepcopy(lay); W = new["walls"]; nb, ends = info["neighbours"], info["ends"]
    if kind == "corner":
        Y = np.array(info["new_corner"], float)
        for a, e in zip(nb, ends):
            w = W[a]; p0, p1, d = _geom(lay["walls"][a])
            q0, q1 = (Y, p1) if e == 0 else (p0, Y)
            w["p0"], w["p1"] = [float(x) for x in q0], [float(x) for x in q1]; w["length"] = float(np.linalg.norm(q1 - q0))
            for op in w.get("openings", []):                  # an opening stays where it is in the room
                if "along" in op:
                    op["along"] = round(float(op["along"] + (p0 - q0) @ d), 3)
    else:
        for a in nb:
            W[a]["corners"] = max(0, int(W[a].get("corners", 1)) - 1)
    ids = [i for i in range(len(W)) if i != k]; m = {old: i for i, old in enumerate(ids)}
    new["walls"] = []
    for old in ids:
        w = W[old]; w["id"] = m[old]; new["walls"].append(w)
    cs = []
    for c in new.get("corners", []):
        if k in c["walls"]:
            continue
        c["walls"] = [m[x] for x in c["walls"]]; cs.append(c)
    if kind == "corner":
        a, b = nb; da, db = _geom(lay["walls"][a])[2], _geom(lay["walls"][b])[2]
        # in the place of the first of the two corners (the order of the outline is kept)
        pos = next(i for i, c in enumerate(lay["corners"]) if k in c["walls"])
        before = sum(1 for c in lay["corners"][:pos] if k not in c["walls"])
        cs.insert(before, dict(xz=[float(x) for x in info["new_corner"]], walls=[m[a], m[b]],
                               angle=float(np.degrees(np.arccos(min(1.0, abs(float(da @ db))))))))
    new["corners"] = cs
    if "dimensions" in new:
        new["dimensions"] = [dict(dm, walls=[m[x] for x in dm["walls"]]) for dm in new["dimensions"] if k not in dm["walls"]]
    return new, m


def clean(lay, params=None):
    """(new layout, report). The input is not changed. A layout without remnants comes back equal to the input, with the
    "layout_clean" key added."""
    p = dict(DEFAULT, **(params or {})); cur = copy.deepcopy(lay); cur.pop("layout_clean", None)
    n0 = len(cur.get("walls", [])); idmap = {i: i for i in range(n0)}; changes = []
    while cur.get("walls"):
        r = find_remnant(cur, p)
        if r is None:
            break
        k, kind, info = r
        inv = {v: o for o, v in idmap.items() if v is not None}
        cur, m = _drop(cur, k, kind, info)
        ch = dict(kind=kind, dropped_wall=inv[k], length=round(info["length"], 4), neighbours=[inv[x] for x in info["neighbours"]],
                  neighbour_lengths=[round(x, 3) for x in info["neighbour_lengths"]], old_corners=[[round(x, 4) for x in c] for c in info["corners"]],
                  old_corner_angles=[round(x, 1) for x in info["corner_angles"]], angle_between_neighbours=round(info["angle_between_neighbours"], 1))
        if kind == "corner":
            ch.update(new_corner=[round(x, 4) for x in info["new_corner"]], corner_move=round(info["corner_move"], 4),
                      neighbour_lengths_after=[round(cur["walls"][m[x]]["length"], 3) for x in info["neighbours"]])
        changes.append(ch)
        idmap = {o: (m.get(v) if v is not None else None) for o, v in idmap.items()}
    rep = dict(parameters=p, changes=changes, walls_before=n0, walls_after=len(cur.get("walls", [])),
               id_map={str(o): v for o, v in idmap.items()})
    cur["layout_clean"] = rep
    return cur, rep


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--layout", required=True); ap.add_argument("--out", required=True)
    for k, v in DEFAULT.items():
        ap.add_argument("--" + k, type=float, default=v)
    a = ap.parse_args(argv)
    if os.path.abspath(a.out) == os.path.abspath(a.layout):
        ap.error("--out must be another file than --layout")
    lay = json.load(open(a.layout))
    new, rep = clean(lay, {k: getattr(a, k) for k in DEFAULT})
    for c in rep["changes"]:
        print(f"wall {c['dropped_wall']} ({100 * c['length']:.1f} cm, {c['kind']}) dropped between walls {c['neighbours']} "
              f"(corner angles {c['old_corner_angles']}; neighbours {c['angle_between_neighbours']} deg apart)"
              + (f" -> one corner at {c['new_corner']}, moved {100 * c['corner_move']:.1f} cm" if c["kind"] == "corner" else ""))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w") as f:
        json.dump(new, f, indent=1)
    print(f"{rep['walls_before']} -> {rep['walls_after']} walls -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
