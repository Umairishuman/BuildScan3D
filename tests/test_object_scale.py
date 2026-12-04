"""object_scale.py on synthetic rooms of a known scale error: doors from semantic.json, brick courses from a tiny splat."""
import json
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "arcore3dgs"))
import object_scale as osc  # noqa: E402

TOP = osc.PRIORS["door_top"]["value"]


def door(top, width, bottom=None, into=0.02, views=30, gaussians=5000, pos=(0, 1, 0), wall=0, rejected=None):
    bottom = 0.06 * top if bottom is None else bottom
    d = dict(cls="door", position=list(pos), top=top, bottom=bottom, width=width, height=top - bottom, wall=wall,
             into_room=into, dist_to_wall=abs(into), views=views, gaussians=gaussians)
    if rejected:
        d["rejected"] = rejected
    return d


def room(f, n=4, floor=True, extra=()):
    """semantic.json + layout.json of a room whose model is 1/f of the true size (true = f x model)"""
    doors = [door(TOP / (1 + osc.TOP_BIAS) / f * (1 + 0.01 * (i - n / 2)), 0.9 / f, pos=(3 * i, 1, 0)) for i in range(n)]
    sem = dict(fixtures=doors[: n // 2], rejected=[dict(d, rejected="door: tall, from the floor, 0.45-2 m wide, in a wall")
                                                   for d in doors[n // 2:]] + list(extra))
    lay = dict(floor_source="strongest horizontal plane below every camera" if floor else "not seen: assumed 1.4 m below",
               height=2.9 / f, walls=[])
    return sem, lay


# ---------------------------------------------------------------- doors
@pytest.mark.parametrize("f", [1.0, 0.282, 1.25])
def test_doors_recover_the_scale(f):
    sem, lay = room(f, n=6)
    r = osc.measure(sem, lay)
    c = r["classes"]["door_top"]
    assert c["n"] == 6 and c["factor"] == pytest.approx(f, rel=0.01)
    assert r["combined"]["factor"] == pytest.approx(f, rel=0.01)
    # metric rules reject every door of a model at the wrong scale: the scale-free gate keeps them
    assert sum(i["used"] for i in r["instances"] if i["cls"] == "door_top") == 6


def test_prior_error_does_not_average_out():
    s6 = osc.measure(*room(1.0, n=6))["classes"]["door_top"]["sigma"]
    s20 = osc.measure(*room(1.0, n=20))["classes"]["door_top"]["sigma"]
    rel = osc.PRIORS["door_top"]["sigma"] / TOP
    assert s20 >= rel and s6 >= rel and s20 == pytest.approx(s6, abs=0.005)


def test_gates_drop_wardrobe_fragment_and_things_in_front_of_the_wall():
    extra = [door(2.0, 1.1, bottom=0.40, pos=(50, 1, 0), rejected="x"),             # wardrobe: starts 0.4 m up
             door(1.9, 0.11, pos=(60, 1, 0), rejected="x"),                          # strip of a frame
             door(2.3, 0.72, into=0.41, pos=(70, 1, 0), rejected="x"),               # planks leaning on a wall
             door(2.0, 0.9, views=3, pos=(80, 1, 0), rejected="x"),                  # barely seen
             door(2.05, 0.9, pos=(0.1, 1, 0), rejected="x"),                         # the accepted door again
             door(1.3, 0.7, gaussians=200, pos=(90, 1, 0), rejected="x")]            # too few Gaussians
    sem, lay = room(1.0, n=4, extra=extra)
    ds = osc.door_candidates(sem, True)
    why = {d["id"]: d["why"] for d in ds if not d["keep"]}
    assert len(why) == 6 and sum(d["keep"] for d in ds) == 4
    txt = " ".join(why.values())
    for key in ("floor", "height / width", "wall plane", "frames", "duplicate", "Gaussians"):
        assert key in txt


def test_outlier_door_is_rejected():
    sem, lay = room(1.0, n=5)
    sem["fixtures"].append(door(TOP * 1.35, 1.2, pos=(40, 1, 0)))                   # a 2.8 m main gate
    c = osc.measure(sem, lay)["classes"]["door_top"]
    assert c["n"] == 5 and c["n_rejected"] == 1 and c["factor"] == pytest.approx(1.0, rel=0.01)


def test_floor_not_seen_uses_the_doors_own_height():
    sem, lay = room(0.5, n=4, floor=False)
    r = osc.measure(sem, lay)
    assert "door_top" not in r["classes"] and r["classes"]["door_extent"]["n"] == 4
    assert r["classes"]["room_height"] is None                    # no floor: no height check
    # extent = top - bottom = 0.94 top in this room: against the extent prior
    exp = osc.PRIORS["door_extent"]["value"] / (0.94 * TOP / (1 + osc.TOP_BIAS) / 0.5)
    assert r["classes"]["door_extent"]["factor"] == pytest.approx(exp, rel=0.02)


def test_no_doors_unknown():
    r = osc.measure(dict(fixtures=[], rejected=[]), dict(floor_source="x", height=float("nan"), walls=[]))
    assert r["combined"] is None and r["verdict"].startswith("unknown")


def test_plates_reported_not_combined_unless_asked():
    sem, lay = room(1.0, n=2)
    sem["fixtures"] += [dict(cls="power socket", width=0.095, height=0.1, views=20),
                        dict(cls="light switch", width=0.09, height=0.3, views=20)]          # a board: not square
    r = osc.measure(sem, lay)
    assert r["classes"]["plate"]["n"] == 1 and "plate" not in r["combined"]["classes"]
    r2 = osc.measure(sem, lay, use=osc.COMBINE_DEFAULT + ("plate",))
    assert "plate" in r2["combined"]["classes"]


# ---------------------------------------------------------------- combination, verdict
def test_combine_birge_and_verdict():
    cl = dict(a=dict(factor=1.0, sigma=0.03, n=3), b=dict(factor=1.3, sigma=0.03, n=2), c=None)
    c = osc.combine(cl, ("a", "b", "c"))
    assert c["classes"] == ["a", "b"] and c["birge"] > 3 and c["sigma"] > 0.03 / np.sqrt(2) * 3
    assert osc.verdict(dict(factor=1.002, sigma=0.01)).startswith("ok")
    assert osc.verdict(dict(factor=0.28, sigma=0.06)).endswith("probably wrong")
    assert osc.verdict(dict(factor=1.5, sigma=0.01)).startswith("WRONG SCALE")
    assert osc.as_source(dict(combined=None)) is None
    assert set(osc.as_source(dict(combined=c))) == {"factor", "sigma", "n", "classes"}


# ---------------------------------------------------------------- brick courses
def wall_points(rng, f, length=4.0, height=2.9, period=0.084, n=60000, stripes=True):
    """Gaussians of one brick wall along x (z = 0), true size / f: bright bed joints every `period`"""
    t = rng.uniform(0, length, n); h = rng.uniform(0, height, n)
    joint = (np.mod(h + 0.003 * t, period) < 0.012) if stripes else np.zeros(n, bool)   # a slightly tilted wall
    lum = np.where(joint, 0.75, 0.45) + rng.normal(0, 0.08, n)
    return t / f, h / f, lum


@pytest.mark.parametrize("f", [1.0, 0.282])
def test_course_period_recovers_the_brick_period(f):
    rng = np.random.default_rng(1)
    t, h, lum = wall_points(rng, f)
    r = osc.course_period(h, lum, 2.9 / f, t=t)
    assert r is not None and r["period"] == pytest.approx(0.084 / f, rel=0.01) and r["prominence"] > 8


def test_course_period_plain_wall_has_no_brick_peak():
    rng = np.random.default_rng(2)
    t, h, lum = wall_points(rng, 1.0, stripes=False)
    r = osc.course_period(h, lum, 2.9, t=t)
    assert r is None or r["prominence"] < 8


def write_splat(path, P, lum):
    """minimal binary 3DGS PLY: x y z f_dc_0..2 opacity (float)"""
    n = len(P); dc = (lum - 0.5) / 0.28209
    a = np.c_[P, dc, dc, dc, np.full(n, 4.0)].astype("<f4")
    hdr = "ply\nformat binary_little_endian 1.0\nelement vertex %d\n" % n + "".join(
        f"property float {k}\n" for k in ("x", "y", "z", "f_dc_0", "f_dc_1", "f_dc_2", "opacity")) + "end_header\n"
    with open(path, "wb") as fh:
        fh.write(hdr.encode()); fh.write(a.tobytes())


def make_model(tmp_path, f, bricks=True):
    rng = np.random.default_rng(3); pts, lums, walls = [], [], []
    for k, (p0, p1) in enumerate([((0, 0), (4, 0)), ((4, 0), (4, 3.5))]):
        t, h, lum = wall_points(rng, f, stripes=bricks, n=40000)
        p0, p1 = np.array(p0) / f, np.array(p1) / f; d = (p1 - p0) / np.linalg.norm(p1 - p0)
        t = t * np.linalg.norm(p1 - p0) / (4.0 / f)
        xz = p0 + t[:, None] * d
        pts.append(np.c_[xz[:, 0], h, xz[:, 1]]); lums.append(lum)
        walls.append(dict(p0=list(p0), p1=list(p1), length=float(np.linalg.norm(p1 - p0))))
    write_splat(tmp_path / "splat.ply", np.concatenate(pts), np.concatenate(lums))
    os.makedirs(tmp_path / "semantic_v10"); os.makedirs(tmp_path / "layout")
    json.dump(dict(fixtures=[], rejected=[]), open(tmp_path / "semantic_v10" / "semantic.json", "w"))
    json.dump(dict(floor_source="not seen: assumed 1.4 m below the median camera", height=2.9 / f, walls=walls),
              open(tmp_path / "layout" / "layout.json", "w"))
    return str(tmp_path)


@pytest.mark.parametrize("f", [1.0, 0.282])
def test_brick_room_end_to_end(tmp_path, f):
    r = osc.check(make_model(tmp_path, f))
    c = r["classes"]["brick_course"]
    assert c["n"] == 2 and c["factor"] == pytest.approx(f, rel=0.02)
    assert r["combined"]["classes"] == ["brick_course"]
    if f < 0.5:
        assert "probably wrong" in r["verdict"] or r["verdict"].startswith("WRONG")


def test_plastered_room_gives_no_brick_class_and_cli_writes_json(tmp_path):
    model = make_model(tmp_path, 1.0, bricks=False)
    out = tmp_path / "o.json"
    assert osc.main(["--model", model, "--json", str(out)]) == 0
    r = json.load(open(out))
    assert r["classes"]["brick_course"] is None and r["combined"] is None
    assert r["convention"].startswith("factor f = true size / model size")


def test_read_ply_rejects_non_float(tmp_path):
    p = tmp_path / "x.ply"
    p.write_bytes(b"ply\nformat binary_little_endian 1.0\nelement vertex 1\nproperty uchar x\nend_header\n\x00")
    with pytest.raises(ValueError):
        osc.read_ply(str(p), names=("x",))
