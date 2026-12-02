"""wall_refine.py on synthetic rooms: the model's plain walls bulge into the room, pictures show where the wall really is."""
import copy
import json
import os
import struct
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "arcore3dgs"))
import wall_refine as wr  # noqa: E402

TOP = 2.7
NORM = [(0, 1), (-1, 0), (0, -1), (1, 0)]                     # inward normals (x, z) of the walls of the box [0, 6] x [0, 4]


def outline(pts, bias):
    """walls of a closed polygon (counter-clockwise in x, z), each `bias[k]` too far inside, as layout.py would write them"""
    n = len(pts); lines = []
    for k in range(n):
        a, b = np.array(pts[k], float), np.array(pts[(k + 1) % n], float); d = (b - a) / np.linalg.norm(b - a); nn = np.array([-d[1], d[0]])
        lines.append((a + bias[k] * nn, d, nn))
    X = []
    for k in range(n):
        (p, d, _), (q, e, _) = lines[k - 1], lines[k]; t = wr._cross(p, d, q, e); X.append(p + t * d)
    walls = [dict(id=k, p0=X[k].tolist(), p1=X[(k + 1) % n].tolist(), length=float(np.linalg.norm(X[(k + 1) % n] - X[k])), normal=lines[k][2].tolist(), corners=2, openings=[])
             for k in range(n)]
    corners = [dict(xz=X[k].tolist(), walls=[(k - 1) % n, k], angle=90.0) for k in range(n)]
    dims = []
    for i in range(n):
        for j in range(i + 1, n):
            if lines[i][2] @ lines[j][2] < -0.99:
                dims.append(dict(walls=[i, j], distance=float(abs((lines[j][0] - lines[i][0]) @ lines[i][2]))))
    return dict(floor_y=0.0, floor_source="x", ceiling_y=TOP, height=TOP, ceiling_source="y", open_top=False, room_closed=True, ceiling_evidence={},
                ceiling_first_y=TOP, wall_top_y=2.6, warnings=["keep me"], dimensions=dims, walls=walls, corners=corners)


class Room:
    """box 6 x 4 m; pictures: (wall, along from the true corner, width, offset behind (-) / in front (+) of the true wall, bottom, top)"""
    PTS = [(0, 0), (6, 0), (6, 4), (0, 4)]

    def __init__(self, pts=None, bulge=0.06, seed=0):
        self.rng = np.random.default_rng(seed); self.pts = pts or self.PTS; self.G, self.X = [], []; n = len(self.pts)
        for k in range(n):
            L, f = self.side(k)
            m = int(L * TOP * 900); u, v = self.rng.uniform(0, L, m), self.rng.uniform(0, TOP, m); self.G.append(f(u, v, np.full(m, bulge) + self.rng.normal(0, 0.003, m)))

    def side(self, k):
        a, b = np.array(self.pts[k], float), np.array(self.pts[(k + 1) % len(self.pts)], float); L = np.linalg.norm(b - a); d = (b - a) / L; n = np.array([-d[1], d[0]])
        return L, lambda u, v, o: np.stack([a[0] + d[0] * u + n[0] * o, v, a[1] + d[1] * u + n[1] * o], 1)

    def patch(self, k, u0, w, off, v0=1.4, v1=2.1, points=400, surface=None, noise=0.004):
        """textured surface: SfM points at `off`, the model's surface there at `surface` (default: 1 cm in front)"""
        L, f = self.side(k); s = off + 0.01 if surface is None else surface
        u, v = self.rng.uniform(u0, u0 + w, points), self.rng.uniform(v0, v1, points); self.X.append(f(u, v, off + self.rng.normal(0, noise, points)))
        for i, g in enumerate(self.G):                        # the model bends down to the picture: no bulge in front of it
            q = g - f(np.zeros(1), np.zeros(1), np.zeros(1)); e = f(np.ones(1), np.zeros(1), np.zeros(1)) - f(np.zeros(1), np.zeros(1), np.zeros(1))
            nn = f(np.zeros(1), np.zeros(1), np.ones(1)) - f(np.zeros(1), np.zeros(1), np.zeros(1)); t, h, o = q @ e[0], g[:, 1], q @ nn[0]
            self.G[i] = g[~((t > u0 - 0.05) & (t < u0 + w + 0.05) & (h > v0 - 0.05) & (h < v1 + 0.05) & (np.abs(o) < 0.16))]
        m = int((w + 0.1) * (v1 - v0 + 0.1) * 2500); uu, vv = self.rng.uniform(u0 - 0.05, u0 + w + 0.05, m), self.rng.uniform(v0 - 0.05, v1 + 0.05, m)
        self.G.append(f(uu, vv, np.full(m, s) + self.rng.normal(0, 0.002, m))); return self

    def pictures(self, off=0.0):
        for k in range(len(self.pts)):
            self.patch(k, 1.0, 0.9, off)
        return self

    def splat(self):
        P = np.concatenate(self.G); n = len(P)
        return dict(P=P, o=np.full(n, 0.9), S=np.full((n, 3), 0.03), q=np.tile([0, 0, 0, 1.0], (n, 1)))

    def sfm(self):
        X = np.concatenate(self.X) if self.X else np.zeros((0, 3)); t = np.linspace(0, 2 * np.pi, 60); c = np.mean(self.pts, 0)
        return X, np.full(len(X), 6), np.full(len(X), 12.0), np.stack([c[0] + 0.8 * np.cos(t), np.full(60, 1.4), c[1] + 0.8 * np.sin(t)], 1)

    def run(self, bias, **kw):
        lay = outline(self.pts, bias); new, res = wr.refine(lay, self.splat(), self.sfm(), **kw); return lay, new, res


def test_moves_every_wall_to_the_pictures():
    lay, new, res = Room().pictures().run([0.06, 0.04, 0.08, 0.02])
    assert res["moved"] == 4 and [d["distance"] for d in lay["dimensions"]] == pytest.approx([3.86, 5.94])
    assert [d["distance"] for d in new["dimensions"]] == pytest.approx([4.0, 6.0], abs=0.006)
    assert [w["length"] for w in new["walls"]] == pytest.approx([6, 4, 6, 4], abs=0.006)
    assert np.array([c["xz"] for c in new["corners"]]) == pytest.approx(np.array(Room.PTS, float), abs=0.004)
    for r, b in zip(res["walls"], (0.06, 0.04, 0.08, 0.02)):
        assert r["shift"] == pytest.approx(-b, abs=0.004) and r["sfm_sigma"] < 0.005 and abs(r["surface"] - r["sfm_mode"]) < 0.02


def test_geometry_stays_consistent_and_other_keys_stay():
    lay, new, res = Room().pictures().run([0.06, 0.04, 0.08, 0.02])
    for w in new["walls"]:
        assert w["length"] == pytest.approx(np.linalg.norm(np.array(w["p1"]) - w["p0"]))
        assert (np.array(w["p1"]) - w["p0"]) @ np.array(w["normal"]) == pytest.approx(0, abs=1e-9)
    for c in new["corners"]:
        for k in c["walls"]:
            w = new["walls"][k]; assert min(np.linalg.norm(np.array(w[e]) - c["xz"]) for e in ("p0", "p1")) < 1e-9
    assert [c["angle"] for c in new["corners"]] == [c["angle"] for c in lay["corners"]]
    assert [c["walls"] for c in new["corners"]] == [c["walls"] for c in lay["corners"]]
    assert set(new) == set(lay) | {"wall_refine"}
    for k in set(lay) - {"walls", "corners", "dimensions"}:
        assert new[k] == lay[k]
    assert all(set(a) == set(b) for a, b in zip(lay["walls"], new["walls"])) and [w["normal"] for w in new["walls"]] == [w["normal"] for w in lay["walls"]]
    json.dumps(new)


def test_zero_shift_changes_nothing_and_input_is_untouched():
    lay = outline(Room.PTS, [0.05] * 4); keep = copy.deepcopy(lay); new, flipped = wr.move_walls(lay, [0.0] * 4)
    assert new == lay and not flipped
    wr.move_walls(lay, [-0.05] * 4)
    assert lay == keep


def test_openings_stay_where_they_are():
    lay = outline(Room.PTS, [0.05] * 4); lay["walls"][0]["openings"] = [dict(kind="doorway", along=2.0, width=0.8, bottom=0.0, top=2.0, cells=1, fill=1.0, through=9)]
    new, _ = wr.move_walls(lay, [-0.05, 0, 0, -0.03]); at = lambda L: np.array(L["walls"][0]["p0"]) + np.array([1.0, 0]) * L["walls"][0]["openings"][0]["along"]      # noqa: E731
    assert at(new)[0] == pytest.approx(at(lay)[0], abs=1e-3) and new["walls"][0]["openings"][0]["along"] == pytest.approx(2.03)
    assert new["walls"][0]["openings"][0]["width"] == 0.8


def test_furniture_in_front_does_not_pull():
    """a sideboard full of things, 5 - 15 cm in front of the wall and up to 1 m high, with ten times the picture's points"""
    r = Room().pictures()
    for o in (0.05, 0.09, 0.13):
        r.patch(0, 2.6, 2.5, o, 0.3, 1.0, points=2000)
    _, new, res = r.run([0.06] * 4)
    assert res["walls"][0]["shift"] == pytest.approx(-0.06, abs=0.004)


def test_door_leaf_behind_the_wall_does_not_pull():
    r = Room().pictures(); r.patch(0, 3.5, 0.9, -0.08, 0.0, 2.0, points=600)
    _, new, res = r.run([0.04] * 4)
    assert res["walls"][0]["shift"] == pytest.approx(-0.04, abs=0.005) and len(res["walls"][0]["sfm_peaks"]) == 2


def test_curtain_in_front_moves_nothing_inwards():
    """the only texture is a curtain 5 cm inside the layout's wall"""
    r = Room().pictures(); r.X.pop(0); r.patch(0, 1.0, 3.0, 0.11)
    lay, new, res = r.run([0.06] * 4)
    assert not res["walls"][0]["moved"] and "in front of the wall" in res["walls"][0]["reason"] and res["moved"] == 3
    assert new["dimensions"][0]["distance"] == pytest.approx(lay["dimensions"][0]["distance"] + 0.06, abs=0.005)


def test_openings_and_glass_are_left_out():
    """points seen through a window opening, 10 cm behind the wall, do not count"""
    r = Room().pictures(); r.X.pop(0); r.patch(0, 3.0, 1.0, -0.06, 1.3, 2.0, points=900); lay = outline(r.pts, [0.06] * 4)
    lay["walls"][0]["openings"] = [dict(kind="window opening", along=3.5 - 0.06, width=1.0, bottom=1.3, top=2.0, cells=1, fill=1.0, through=9)]
    _, res = wr.refine(lay, r.splat(), r.sfm())
    assert not res["walls"][0]["moved"] and res["walls"][0]["reason"].startswith("weak evidence")


def test_without_texture_nothing_moves():
    lay, new, res = Room().run([0.06] * 4)
    assert res["moved"] == 0 and all(r["reason"].startswith("weak evidence") for r in res["walls"])
    assert {k: v for k, v in new.items() if k != "wall_refine"} == lay


def test_points_seen_from_one_direction_do_not_count():
    r = Room().pictures(); lay = outline(r.pts, [0.06] * 4); X, n, a, C = r.sfm()
    assert wr.refine(lay, r.splat(), (X, n, np.full(len(X), 2.0), C))[1]["moved"] == 0
    assert wr.refine(lay, r.splat(), (X, np.full(len(X), 3), a, C))[1]["moved"] == 0


def test_sources_that_disagree_move_nothing():
    r = Room()
    for k in range(4):
        r.patch(k, 1.0, 0.9, 0.0, surface=0.05)
    _, _, res = r.run([0.06] * 4)
    assert res["moved"] == 0 and all(x["reason"].startswith("sources disagree") for x in res["walls"])


def test_no_model_surface_to_check_against():
    r = Room().pictures(); lay = outline(r.pts, [0.06] * 4); g = r.splat(); g["o"][:] = 0.05
    _, res = wr.refine(lay, g, r.sfm())
    assert res["moved"] == 0 and "no closed surface" in res["walls"][0]["reason"]


def test_implausible_shift():
    e = dict(sfm_points=500, sfm_cells=80, sfm_share=0.9, sfm_sigma=0.001, sfm_mode=-0.16, surface=-0.15)
    assert "implausible" in wr.decide(e, wr.DEFAULT, None, 5.0)[1]
    assert wr.decide(dict(e, sfm_mode=-0.1, surface=-0.09), wr.DEFAULT, None, 5.0) == (-0.1, "")
    assert "uncertain" in wr.decide(dict(e, sfm_sigma=0.02), wr.DEFAULT, None, 5.0)[1]
    assert "no clear surface" in wr.decide(dict(e, sfm_share=0.1), wr.DEFAULT, None, 5.0)[1]
    assert "short wall" in wr.decide(e, wr.DEFAULT, None, 0.5)[1]


def test_never_past_a_camera():
    e = dict(sfm_points=500, sfm_cells=80, sfm_share=0.9, sfm_sigma=0.001, sfm_mode=0.008, surface=0.01)
    assert wr.decide(e, wr.DEFAULT, np.array([0.5, 1.0]), 5.0)[0] == 0.008
    assert "camera" in wr.decide(e, wr.DEFAULT, np.array([0.005, 1.0]), 5.0)[1]


def test_cameras_on_both_sides():
    r = Room().pictures(); lay = outline(r.pts, [0.06] * 4); X, n, a, C = r.sfm(); C = np.concatenate([C, C - [0, 0, 4]])
    _, res = wr.refine(lay, r.splat(), (X, n, a, C))
    assert "both sides" in res["walls"][0]["reason"] and res["walls"][2]["moved"]


def test_l_shaped_room():
    pts = [(0, 0), (6, 0), (6, 2.5), (3.5, 2.5), (3.5, 5), (0, 5)]; r = Room(pts=pts).pictures(); b = [0.05, 0.03, 0.06, 0.04, 0.07, 0.02]
    lay = outline(pts, b); X, n, an, _ = r.sfm(); C = np.array([[x, 1.4, 1.2] for x in np.linspace(1, 5.5, 30)] + [[1.5, 1.4, z] for z in np.linspace(1, 4.5, 30)])
    new, res = wr.refine(lay, r.splat(), (X, n, an, C))
    assert [x["shift"] for x in res["walls"]] == pytest.approx([-x for x in b], abs=0.005)
    assert np.array([c["xz"] for c in new["corners"]]) == pytest.approx(np.array(pts, float), abs=0.006)


def test_wall_that_would_turn_inside_out():
    """a 3 cm sliver between two long walls: moving its neighbours must not make its length negative"""
    pts = [(0, 0), (6, 0), (6, 4), (0.03, 4), (0.0, 3.9)]; lay = outline(pts, [0.0] * 5)
    _, flipped = wr.move_walls(lay, [0, 0, -0.15, 0, 0.15])
    assert flipped
    r = Room(pts=pts); r.X = []
    for k in (0, 1, 2, 4):
        r.patch(k, 1.0, 0.9, 0.0)
    new, res = wr.refine(outline(pts, [0.06] * 5), r.splat(), r.sfm())
    for a, b in zip(outline(pts, [0.06] * 5)["walls"], new["walls"]):
        assert (np.array(b["p1"]) - b["p0"]) @ (np.array(a["p1"]) - a["p0"]) >= 0


def test_undoes_the_shift_that_turns_a_wall_inside_out(monkeypatch):
    pts = [(0, 0), (6, 0), (6, 4), (0.03, 4), (0.0, 3.9)]; lay = outline(pts, [0.0] * 5); want = iter([0, 0, -0.15, 0, 0.12])
    monkeypatch.setattr(wr, "measure", lambda *a, **k: {}); monkeypatch.setattr(wr, "decide", lambda *a, **k: (next(want, 0.0), ""))
    new, res = wr.refine(lay, Room().splat(), (np.zeros((0, 3)), np.zeros(0, int), np.zeros(0), np.zeros((0, 3))))
    assert any("inside out" in r["reason"] for r in res["walls"]) and not wr.move_walls(lay, [r["shift"] for r in res["walls"]])[1]


def test_free_ends_and_inferred_corners():
    """two walls that do not meet (inferred corner): their ends keep their place along the wall, the corner follows, the gap too"""
    lay = outline(Room.PTS, [0.0] * 4); lay["corners"] = [dict(xz=[0.0, 0.0], walls=[3, 0], angle=90.0, inferred=True, gap=1.0)]
    lay["walls"] = [dict(id=0, p0=[1.0, 0.0], p1=[6.0, 0.0], length=5.0, normal=[0, 1], corners=0, openings=[]), lay["walls"][1], lay["walls"][2],
                    dict(id=3, p0=[0.0, 4.0], p1=[0.0, 0.5], length=3.5, normal=[1, 0], corners=0, openings=[])]
    new, _ = wr.move_walls(lay, [-0.1, 0, 0, -0.05]); c = new["corners"][0]
    assert c["xz"] == pytest.approx([-0.05, -0.1]) and c["inferred"] and c["gap"] == pytest.approx(1.05)
    assert new["walls"][0]["p0"] == pytest.approx([1.0, -0.1]) and new["walls"][3]["p1"] == pytest.approx([-0.05, 0.5]) and new["walls"][0]["length"] == pytest.approx(5.0)


def test_skewed_corner_and_dimension():
    pts = [(0, 0), (6, 0.2), (6, 4), (0, 4)]; b = [0.06, 0.05, 0.04, 0.03]; _, new, res = Room(pts=pts).pictures().run(b)
    assert res["moved"] == 4 and np.array([c["xz"] for c in new["corners"]]) == pytest.approx(np.array(pts, float), abs=0.006)


def test_unknown_heights_and_no_walls():
    r = Room().pictures(); lay = outline(r.pts, [0.06] * 4); lay.update(ceiling_y=float("nan"), height=float("nan"))
    new, res = wr.refine(lay, r.splat(), r.sfm())
    assert res["moved"] == 4 and np.isnan(new["ceiling_y"])
    lay = dict(lay, walls=[], corners=[], dimensions=[])
    assert wr.refine(lay, r.splat(), r.sfm())[1]["moved"] == 0
    lay.update(floor_y=float("nan")); wr.refine(lay, r.splat(), (np.zeros((0, 3)), np.zeros(0, int), np.zeros(0), np.zeros((0, 3))))


def test_floor_only_on_request():
    r = Room().pictures(); rng = np.random.default_rng(1); m = 60000
    r.G.append(np.stack([rng.uniform(0, 6, m), rng.normal(0.01, 0.002, m), rng.uniform(0, 4, m)], 1)); r.X.append(np.stack([rng.uniform(1, 5, 3000), rng.normal(0.0, 0.004, 3000), rng.uniform(1, 3, 3000)], 1))
    lay = outline(r.pts, [0.06] * 4); lay.update(floor_y=0.025, height=TOP - 0.025)
    a, ra = wr.refine(lay, r.splat(), r.sfm()); b, rb = wr.refine(lay, r.splat(), r.sfm(), heights=True)
    assert a["floor_y"] == 0.025 and a["height"] == lay["height"] and ra["heights"][0]["sfm_mode"] == pytest.approx(-0.025, abs=0.003)
    assert b["floor_y"] == pytest.approx(0.0, abs=0.003) and b["height"] == pytest.approx(TOP, abs=0.003) and b["ceiling_y"] == TOP and not rb["heights"][1]["moved"]


def test_ortho_depth_is_the_first_closed_surface():
    pl = wr.Plane([0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1], 1, 1); g = np.stack(np.meshgrid(np.arange(0, 1, 0.02), np.arange(0, 1, 0.02)), -1).reshape(-1, 2); n = len(g)
    P = np.concatenate([np.c_[g, np.full(n, 0.10)], np.c_[g, np.zeros(n)], np.c_[g, np.full(n, -0.1)]]); o = np.r_[np.full(n, 0.02), np.full(n, 0.9), np.full(n, 0.9)]
    d = wr.ortho_depth(dict(P=P, o=o, S=np.full((3 * n, 3), 0.015), q=np.tile([0, 0, 0, 1.0], (3 * n, 1))), pl, np.array([[0.5, 0.5], [0.3, 0.7], [5.0, 5.0]]))
    assert d[:2] == pytest.approx([0, 0], abs=0.02) and np.isnan(d[2])


def test_peaks():
    off = np.r_[np.full(100, -0.083), np.full(60, 0.002), np.full(5, 0.1)]; cell = np.arange(len(off))
    pk = wr.peaks(off, cell, "points"); assert [round(x, 2) for x, _ in pk] == [-0.08, 0.0] or [round(x, 3) for x, _ in pk] == [-0.085, 0.005]
    assert wr.pick(pk, 0.5, True, 0.01) > -0.02 and wr.pick(pk, 0.5, False, 0.01) < -0.06 and wr.pick(pk, 0.7, True, 0.01) < -0.06
    assert wr.peaks(np.array([0.5]), np.array([0])) == []


def test_semantic_numbers_follow():
    lay = outline(Room.PTS, [0.05] * 4); new, _ = wr.move_walls(lay, [-0.05] * 4)
    sem = dict(floor_area=5.9 * 3.9, walls=[dict(id=0, length=5.9, height=2.7, gross_area=15.93, openings_area=1.6, net_area=14.33)],
               fixtures=[dict(id="s", wall=0, along_wall=1.0, into_room=-0.04, dist_to_wall=0.04, position=[1.05, 1, 0.01]),
                         dict(id="d", wall=0, along_wall=2.0, into_room=0.0, dist_to_wall=0.0, source="wall gap (layout)", position=[2.05, 1, 0.05]),
                         dict(id="l", wall=None, along_wall=None, into_room=None, dist_to_wall=None, position=[3, 2, 2])], params={"a": 1})
    keep = copy.deepcopy(sem); out = wr.move_semantic(sem, lay, new, (3, 2))
    assert sem == keep and out["floor_area"] == pytest.approx(24.0, abs=0.01)
    assert out["walls"][0]["length"] == 6.0 and out["walls"][0]["gross_area"] == 16.2 and out["walls"][0]["net_area"] == 14.6
    assert out["fixtures"][0]["along_wall"] == pytest.approx(1.05) and out["fixtures"][0]["into_room"] == pytest.approx(0.01) and out["fixtures"][0]["position"] == [1.05, 1, 0.01]
    assert out["fixtures"][1]["position"] == [2.05, 1, 0.0] and out["fixtures"][1]["into_room"] == 0.0 and out["fixtures"][2] == keep["fixtures"][2] and out["params"] == {"a": 1}


def write_ply(path, g, double=False):
    names = ["x", "y", "z", "nx"] + ["opacity"] + [f"scale_{i}" for i in range(3)] + [f"rot_{i}" for i in range(4)]; n = len(g["P"])
    o = np.log(g["o"] / (1 - g["o"])); a = np.c_[g["P"], np.zeros(n), o, np.log(g["S"]), g["q"][:, 3], g["q"][:, :3]]
    with open(path, "wb") as f:
        f.write(("ply\nformat binary_little_endian 1.0\ncomment test\n" + f"element vertex {n}\n" + "".join(f"property {'double' if double else 'float'} {k}\n" for k in names)
                 + "property uchar red\nend_header\n").encode())
        for r in a:
            f.write(struct.pack("<12" + ("d" if double else "f") + "B", *r, 7))


@pytest.mark.parametrize("double", [False, True])
def test_ply_reader(tmp_path, double):
    rng = np.random.default_rng(0); q = rng.normal(size=(20, 4)); g = dict(P=rng.normal(size=(20, 3)), o=rng.uniform(0.1, 0.9, 20), S=rng.uniform(0.01, 0.1, (20, 3)), q=q)
    p = os.path.join(str(tmp_path), "a.ply"); write_ply(p, g, double); h = wr.load_splat(p)
    for k in g:
        assert h[k] == pytest.approx(g[k], rel=1e-5, abs=1e-6)
    with open(os.path.join(str(tmp_path), "b.ply"), "wb") as f:
        f.write(b"no ply\n")
    with pytest.raises(ValueError):
        wr.read_ply(os.path.join(str(tmp_path), "b.ply"), ["x"])


def test_ply_bad_rows_are_left_out(tmp_path):
    g = dict(P=np.zeros((4, 3)), o=np.full(4, 0.5), S=np.full((4, 3), 0.1), q=np.tile([0, 0, 0, 1.0], (4, 1))); g["P"][1] = np.nan; g["q"][2] = 0
    p = os.path.join(str(tmp_path), "a.ply"); write_ply(p, g); h = wr.load_splat(p)
    assert len(h["P"]) == 3 and np.linalg.norm(h["q"], axis=1) == pytest.approx(1)


def test_cli(tmp_path):
    r = Room(); r.G = [g[::4] for g in r.G]; r.pictures(); t = str(tmp_path); X, n, a, C = r.sfm(); write_ply(os.path.join(t, "s.ply"), r.splat())
    json.dump(outline(r.pts, [0.06] * 4), open(os.path.join(t, "layout.json"), "w")); os.makedirs(os.path.join(t, "w"))
    eye = [np.array([[1, 0, 0, c[0]], [0, 1, 0, c[1]], [0, 0, 1, c[2]], [0, 0, 0, 1]]).tolist() for c in C]
    json.dump(dict(frames=[dict(name=str(i), c2w=m) for i, m in enumerate(eye)]), open(os.path.join(t, "w", "frames.json"), "w"))
    cam = np.tile(np.arange(0, 60, 10), len(X)); pt = np.repeat(np.arange(len(X)), 6); np.savez(os.path.join(t, "w", "sparse.npz"), X=X, cam=cam, pt=pt, uv=np.zeros((len(pt), 2)))
    L, o = os.path.join(t, "layout.json"), os.path.join(t, "out", "layout.json"); args = ["--layout", L, "--ply", os.path.join(t, "s.ply"), "--work", os.path.join(t, "w")]
    before = open(L).read(); json.dump(dict(floor_area=1.0, walls=[], fixtures=[]), open(os.path.join(t, "sem.json"), "w"))
    assert wr.main(args + ["--out", o, "--semantic", os.path.join(t, "sem.json"), "--semantic_out", os.path.join(t, "out", "sem.json")]) == 0
    new = json.load(open(o)); assert open(L).read() == before and new["wall_refine"]["moved"] == 4 and new["dimensions"][1]["distance"] == pytest.approx(6.0, abs=0.01)
    assert json.load(open(os.path.join(t, "out", "sem.json")))["floor_area"] == pytest.approx(24, abs=0.06)
    for bad in (["--out", L], ["--out", o, "--semantic", "x"]):
        with pytest.raises(SystemExit):
            wr.main(args + bad)
    os.remove(os.path.join(t, "w", "sparse.npz")); assert wr.main(args + ["--out", o]) == 0
    assert json.load(open(o))["wall_refine"]["moved"] == 0
