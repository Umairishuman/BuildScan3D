"""layout_clean.py on synthetic layouts: short wall remnants that take a corner are dropped, real short walls stay."""
import copy
import json
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "arcore3dgs"))
import layout_clean as lc  # noqa: E402


def polygon(pts, openings=None, inferred=()):
    """walls of a closed polygon (counter-clockwise in x, z) as layout.py writes them: wall k from pts[k] to pts[k + 1], the
    corner between wall k - 1 and wall k at pts[k], normals into the room; dimensions between anti-parallel walls"""
    n = len(pts); P = [np.array(p, float) for p in pts]; walls, corners = [], []
    for k in range(n):
        a, b = P[k], P[(k + 1) % n]; d = (b - a) / np.linalg.norm(b - a)
        walls.append(dict(id=k, p0=a.tolist(), p1=b.tolist(), length=float(np.linalg.norm(b - a)), normal=[-d[1], d[0]], corners=2,
                          openings=copy.deepcopy((openings or {}).get(k, []))))
    for k in range(n):
        da = np.array(walls[k - 1]["p1"]) - walls[k - 1]["p0"]; db = np.array(walls[k]["p1"]) - walls[k]["p0"]
        ang = float(np.degrees(np.arccos(min(1.0, abs(da @ db) / np.linalg.norm(da) / np.linalg.norm(db)))))
        c = dict(xz=P[k].tolist(), walls=[(k - 1) % n, k], angle=ang)
        if k in inferred:
            c.update(inferred=True, gap=0.5)
        corners.append(c)
    dims = []
    for i in range(n):
        for j in range(i + 1, n):
            ni, nj = np.array(walls[i]["normal"]), np.array(walls[j]["normal"])
            if ni @ nj < -np.cos(np.radians(8)):
                dims.append(dict(walls=[i, j], distance=float(abs((P[j] - P[i]) @ ni))))
    return dict(floor_y=-1.4, height=2.8, room_closed=True, warnings=[], dimensions=dims, walls=walls, corners=corners)


BOX = [(0, 0), (6, 0), (6, 4), (0, 4)]


def chamfered(cut_a, cut_b, at=0):
    """the 6 x 4 box with its corner `at` cut by a short slanted wall from cut_a m back along the previous wall to cut_b m
    along the next one (layout.py's remnant: a surface standing in the corner that took it)"""
    pts = [np.array(p, float) for p in BOX]; n = len(pts); c = pts[at]
    prev_d = (c - pts[at - 1]) / np.linalg.norm(c - pts[at - 1]); next_d = (pts[(at + 1) % n] - c) / np.linalg.norm(pts[(at + 1) % n] - c)
    new = pts[:at] + [c - cut_a * prev_d, c + cut_b * next_d] + pts[at + 1:]
    return polygon([p.tolist() for p in new])


def test_clean_box_unchanged():
    lay = polygon(BOX); new, rep = lc.clean(lay)
    assert rep["changes"] == [] and rep["walls_after"] == 4
    new.pop("layout_clean"); assert new == lay


def test_r188_like_remnant_dropped_and_corner_restored():
    lay = chamfered(0.03, 0.03, at=2)                      # a 4.2 cm wall at the corner (6, 4), corners at 45 deg
    assert len(lay["walls"]) == 5 and min(w["length"] for w in lay["walls"]) < 0.05
    new, rep = lc.clean(lay)
    assert len(new["walls"]) == 4 and len(new["corners"]) == 4 and len(rep["changes"]) == 1
    ch = rep["changes"][0]
    assert ch["kind"] == "corner" and ch["dropped_wall"] == 2 and ch["new_corner"] == pytest.approx([6, 4], abs=1e-9)
    assert sorted(round(w["length"], 9) for w in new["walls"]) == [4, 4, 6, 6]
    assert all(c["angle"] == pytest.approx(90) for c in new["corners"])
    assert [w["id"] for w in new["walls"]] == [0, 1, 2, 3]
    assert rep["id_map"] == {"0": 0, "1": 1, "2": None, "3": 2, "4": 3}
    # every corner is where its two walls end
    for c in new["corners"]:
        for k in c["walls"]:
            w = new["walls"][k]; X = np.array(c["xz"])
            assert min(np.linalg.norm(np.array(w["p0"]) - X), np.linalg.norm(np.array(w["p1"]) - X)) < 1e-9
    # the dimensions keep their values, with the new wall numbers
    assert sorted(round(d["distance"], 9) for d in new["dimensions"]) == [4, 6]
    for d in new["dimensions"]:
        a, b = (np.array(new["walls"][k]["normal"]) for k in d["walls"])
        assert a @ b < -0.99


def test_asymmetric_remnant_like_r188():
    """a remnant 32 / 58 deg to the walls (R-188's angles), the true corner a few cm away"""
    c = np.array([6.0, 4.0]); a = c - np.array([0.0, 0.035]); b = c - np.array([0.022, 0.0])
    lay = polygon([(0, 0), (6, 0), a.tolist(), b.tolist(), (0, 4)])
    angs = sorted(round(x["angle"]) for x in lay["corners"] if 2 in x["walls"])
    assert angs == [32, 58]
    new, rep = lc.clean(lay)
    assert len(new["walls"]) == 4 and rep["changes"][0]["new_corner"] == pytest.approx([6, 4], abs=1e-9)
    assert rep["changes"][0]["corner_move"] == pytest.approx(0.035, abs=1e-6)


def test_real_chamfer_stays():
    lay = chamfered(0.45, 0.45, at=1)                      # a 0.64 m cut corner: real geometry
    new, rep = lc.clean(lay)
    assert rep["changes"] == [] and len(new["walls"]) == 5


def test_short_wall_between_short_walls_stays():
    """0.2 m wall, but its neighbours are only 1 m long: not much shorter than its neighbours"""
    pts = [(0, 0), (1, 0), (1.1414, 0.1414), (1.1414, 1.1414), (0, 1.1414)]
    lay = polygon(pts); assert 0.19 < lay["walls"][1]["length"] < 0.21
    new, rep = lc.clean(lay)
    assert rep["changes"] == []


def test_tiny_parallel_step_dropped_real_step_kept():
    """a jog between two parallel walls: 2 cm (one wall seen as two) is dropped, 20 cm (a real pilaster) stays"""
    for jog, dropped in ((0.02, True), (0.20, False)):
        lay = polygon([(0, 0), (3, 0), (3, jog), (6, jog), (6, 4), (0, 4)])
        new, rep = lc.clean(lay)
        assert bool(rep["changes"]) == dropped
        if dropped:
            ch = rep["changes"][0]
            assert ch["kind"] == "step" and ch["dropped_wall"] == 1 and len(new["walls"]) == 5 and len(new["corners"]) == 4
            # the neighbours keep their ends; each has one corner less
            for old, k in ((0, 0), (2, 1)):
                assert new["walls"][k]["p0"] == lay["walls"][old]["p0"] and new["walls"][k]["p1"] == lay["walls"][old]["p1"]
                assert new["walls"][k]["corners"] == 1
            gone = [d for d in lay["dimensions"] if 1 in d["walls"]]
            assert gone and len(new["dimensions"]) == len(lay["dimensions"]) - len(gone)
        else:
            assert len(new["walls"]) == 6


def test_remnant_with_opening_or_inferred_corner_stays():
    lay = chamfered(0.03, 0.03, at=2)
    lay["walls"][2]["openings"] = [dict(kind="doorway", along=0.02, width=0.03, bottom=0, top=2)]
    assert lc.clean(lay)[1]["changes"] == []
    lay = chamfered(0.03, 0.03, at=2); lay["corners"][2].update(inferred=True, gap=0.5)
    assert lc.clean(lay)[1]["changes"] == []


def test_openings_stay_in_place_when_a_wall_end_moves():
    lay = chamfered(0.03, 0.03, at=0)                      # wall 1 now starts 3 cm after (0, 0)
    w = lay["walls"][1]; assert w["p0"] == pytest.approx([0.03, 0.0])
    w["openings"] = [dict(kind="doorway", along=1.0, width=0.9, bottom=0.0, top=2.0)]   # centre at x = 1.03
    new, rep = lc.clean(lay)
    assert len(new["walls"]) == 4
    k = rep["id_map"]["1"]; w2 = new["walls"][k]
    assert w2["p0"] == pytest.approx([0, 0], abs=1e-9) and w2["openings"][0]["along"] == pytest.approx(1.03, abs=1e-3)


def test_dimension_with_the_remnant_is_removed():
    lay = chamfered(0.03, 0.03, at=2)
    lay["dimensions"].append(dict(walls=[2, 4], distance=1.0))     # a made-up dimension of the remnant
    new, rep = lc.clean(lay)
    assert len(new["dimensions"]) == 2 and all(max(d["walls"]) < 4 for d in new["dimensions"])


def test_two_remnants_input_untouched_and_idempotent():
    pts = [(0, 0), (6, 0), (6, 3.97), (5.97, 4), (0.04, 4), (0, 3.96)]   # two corners cut
    lay = polygon(pts); keep = json.dumps(lay, sort_keys=True)
    new, rep = lc.clean(lay)
    assert json.dumps(lay, sort_keys=True) == keep
    assert len(new["walls"]) == 4 and len(rep["changes"]) == 2 and rep["walls_before"] == 6
    assert sorted(v for v in rep["id_map"].values() if v is not None) == [0, 1, 2, 3]
    again, rep2 = lc.clean(new)
    assert rep2["changes"] == [] and {k: v for k, v in again.items() if k != "layout_clean"} == {k: v for k, v in new.items() if k != "layout_clean"}
    assert sorted(round(w["length"], 9) for w in new["walls"]) == [4, 4, 6, 6]


def test_corner_move_limit():
    lay = chamfered(0.03, 0.03, at=2)
    assert lc.clean(lay, dict(max_move=0.01))[1]["changes"] == []


def test_wall_refine_accepts_the_cleaned_layout():
    wr = pytest.importorskip("wall_refine")
    new, _ = lc.clean(chamfered(0.03, 0.03, at=2))
    z, flipped = wr.move_walls(new, [0.0] * len(new["walls"]))
    assert not flipped and z == new
    z, flipped = wr.move_walls(new, [-0.05] * len(new["walls"]))     # every wall 5 cm out: nothing turns inside out
    assert not flipped and sorted(round(d["distance"], 6) for d in z["dimensions"]) == [4.1, 6.1]


def test_cli(tmp_path):
    src, out = tmp_path / "layout.json", tmp_path / "clean.json"
    src.write_text(json.dumps(chamfered(0.03, 0.03, at=2)))
    assert lc.main(["--layout", str(src), "--out", str(out)]) == 0
    assert len(json.loads(out.read_text())["walls"]) == 4
    with pytest.raises(SystemExit):
        lc.main(["--layout", str(src), "--out", str(src)])
