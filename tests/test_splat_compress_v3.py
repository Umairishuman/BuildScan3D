"""v3 GPU compression engine (src/splat_compress/v3_gpu), run on CPU torch with synthetic splats.
Skipped where torch / plyfile are missing. GPU behaviour is not covered here (see PLAN.md test plan)."""
import importlib.util
import json
import os

import numpy as np
import pytest

torch = pytest.importorskip("torch")
pytest.importorskip("plyfile")
from plyfile import PlyData, PlyElement  # noqa: E402

from splat_compress.v3_gpu import config as cfgmod  # noqa: E402
from splat_compress.v3_gpu import compress_gpu, pipeline, stages  # noqa: E402
from splat_compress.v3_gpu.splat_io import raw_bytes, read_ply, resolve_device, sh_degree_of, write_ply  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _v1():
    p = os.path.join(ROOT, "src", "splat_compress", "v1_ply_prune_sh_ksplat", "compress.py")
    spec = importlib.util.spec_from_file_location("v1_compress", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def make_ply(path, n=500, per_ch=15, seed=0, normals=True):
    rng = np.random.default_rng(seed)
    cols = [(c, rng.normal(size=n)) for c in "xyz"]
    if normals:
        cols += [(c, np.zeros(n)) for c in ("nx", "ny", "nz")]
    cols += [(f"f_dc_{i}", rng.normal(size=n)) for i in range(3)]
    cols += [(f"f_rest_{i}", rng.normal(size=n) * 0.1) for i in range(3 * per_ch)]
    cols += [("opacity", rng.normal(scale=3, size=n))]
    cols += [(f"scale_{i}", rng.normal(loc=-4, scale=1, size=n)) for i in range(3)]
    cols += [(f"rot_{i}", rng.normal(size=n)) for i in range(4)]
    arr = np.empty(n, dtype=[(c, "f4") for c, _ in cols])
    for c, v in cols:
        arr[c] = v
    PlyData([PlyElement.describe(arr, "vertex")]).write(str(path))
    return str(path)


@pytest.fixture
def cfg():
    return cfgmod.load_config(overrides=["device=cpu"])


def test_config_defaults_and_overrides():
    c = cfgmod.load_config(overrides=["prune.min_opacity=0.5", 'write.formats=["ply","spz"]'])
    assert c["prune"]["min_opacity"] == 0.5
    assert c["write"]["formats"] == ["ply", "spz"]
    assert c["sh_reduce"]["sh_degree"] == 1                      # untouched default
    with pytest.raises(KeyError):
        cfgmod.load_config(overrides=["prune.min_opacty=0.5"])   # typo is an error, not a silent no-op


def test_config_file_merges_over_defaults(tmp_path):
    f = tmp_path / "c.json"
    f.write_text(json.dumps({"prune": {"min_opacity": 0.2}}))
    c = cfgmod.load_config(str(f))
    assert c["prune"]["min_opacity"] == 0.2 and c["prune"]["max_scale_mult"] == 0.0


def test_ply_roundtrip(tmp_path):
    src = make_ply(tmp_path / "a.ply")
    s = read_ply(src)
    assert sh_degree_of(s) == 3 and s["rest"].shape == (500, 3, 15)
    out = tmp_path / "b.ply"
    write_ply(s, str(out))
    a, b = PlyData.read(src)["vertex"].data, PlyData.read(str(out))["vertex"].data
    assert a.dtype.names == b.dtype.names
    for n in a.dtype.names:
        np.testing.assert_array_equal(a[n], b[n])


def test_bad_sh_column_count_rejected(tmp_path):
    src = make_ply(tmp_path / "a.ply", per_ch=4)
    with pytest.raises(ValueError):
        read_ply(src)


def test_defaults_match_v1_compress(tmp_path, cfg):
    """v3 with default settings must keep the same splats and values as the v1 numpy script."""
    src = make_ply(tmp_path / "in.ply")
    rep, _ = pipeline.run(cfg, src, str(tmp_path / "out"))
    el, stats = _v1().compress(PlyData.read(src)["vertex"], min_opacity=0.05, sh_degree=1, max_scale_mult=0.0)
    v3 = PlyData.read(rep["outputs"]["ply"]["path"])["vertex"].data
    assert rep["output_splats"] == stats["kept"]
    assert v3.dtype.names == el.data.dtype.names
    for n in v3.dtype.names:
        np.testing.assert_allclose(v3[n], el.data[n], rtol=1e-6)
    assert os.path.exists(tmp_path / "out" / "report.json")


def test_prune_importance_quantile(cfg):
    s = {"xyz": torch.zeros(100, 3), "opacity": torch.full((100,), 5.0), "scale": torch.zeros(100, 3),
         "dc": torch.zeros(100, 3), "rest": torch.zeros(100, 3, 0), "rot": torch.zeros(100, 4), "normals": None}
    s["scale"][:, 0] = torch.linspace(-5, 0, 100)                 # volumes strictly increasing
    out, st = stages.prune(s, dict(min_opacity=0.0, max_scale_mult=0.0, importance_quantile=0.3), {})
    assert st["splats_out"] == 70
    assert out["scale"][:, 0].min() > s["scale"][29, 0]            # the 30 smallest are gone


def test_sh_reduce_degrees_and_normals(tmp_path):
    s = read_ply(make_ply(tmp_path / "a.ply"))
    for deg, per in ((0, 0), (1, 3), (2, 8), (3, 15)):
        out, _ = stages.sh_reduce(s, dict(sh_degree=deg, drop_normals=True), {})
        assert out["rest"].shape[2] == per and out["normals"] is None
    with pytest.raises(ValueError):
        stages.sh_reduce(s, dict(sh_degree=4, drop_normals=True), {})
    keep, _ = stages.sh_reduce(s, dict(sh_degree=1, drop_normals=False), {})
    assert keep["normals"] is not None


def test_kmeans_recovers_clusters():
    g = torch.Generator().manual_seed(0)
    centres = torch.tensor([[0.0, 0], [10, 0], [0, 10], [10, 10]])
    x = torch.cat([c + 0.05 * torch.randn(200, 2, generator=g) for c in centres])
    cent, idx = stages.kmeans(x, 4, 20, 128, g)
    assert float(((cent[idx] - x) ** 2).mean()) < 0.01             # each point sits on its own cluster


def test_vq_sh_reports_and_dequantises(tmp_path, cfg):
    s = read_ply(make_ply(tmp_path / "a.ply", n=2000))
    out, st = stages.vq_sh(s, dict(codebook_size=16, iters=5, chunk=300), dict(seed=0))
    assert out["rest"].shape == s["rest"].shape
    assert len(torch.unique(out["rest"].reshape(2000, -1), dim=0)) <= 16
    assert st["rest_bytes_packed"] < st["rest_bytes_before"]
    assert out["vq"]["indices"].shape == (2000,)


def test_vq_must_be_last(tmp_path, cfg):
    cfg["pipeline"] = ["vq_sh", "prune"]
    with pytest.raises(ValueError):
        pipeline.run(cfg, make_ply(tmp_path / "a.ply"), str(tmp_path / "o"))


def test_unknown_stage_and_format_rejected(tmp_path, cfg):
    src = make_ply(tmp_path / "a.ply")
    cfg["pipeline"] = ["nope"]
    with pytest.raises(ValueError):
        pipeline.run(cfg, src, str(tmp_path / "o"))
    cfg["pipeline"] = ["prune"]
    cfg["write"]["formats"] = ["gif"]
    with pytest.raises(ValueError):
        pipeline.run(cfg, src, str(tmp_path / "o"))


def test_ksplat_without_converter_fails_clearly(tmp_path, cfg):
    cfg["write"]["formats"] = ["ksplat"]
    with pytest.raises(ValueError, match="converter"):
        pipeline.run(cfg, make_ply(tmp_path / "a.ply"), str(tmp_path / "o"))


def test_cli_end_to_end(tmp_path, capsys):
    src = make_ply(tmp_path / "a.ply")
    assert compress_gpu.main([src, str(tmp_path / "o"), "--device", "cpu", "--set", "sh_reduce.sh_degree=0"]) == 0
    rep = json.load(open(tmp_path / "o" / "report.json"))
    assert rep["device"] == "cpu" and rep["outputs"]["ply"]["smaller_percent"] > 0
    assert "smaller" in capsys.readouterr().out


def test_cuda_requested_without_cuda_is_an_error():
    if torch.cuda.is_available():
        pytest.skip("this machine has CUDA")
    with pytest.raises(RuntimeError):
        resolve_device("cuda")


def test_raw_bytes_counts_float32(tmp_path):
    s = read_ply(make_ply(tmp_path / "a.ply", n=10))
    assert raw_bytes(s) == 10 * (3 + 3 + 3 + 45 + 1 + 3 + 4) * 4


def test_significance_pick_frames_and_select_drop():
    from splat_compress.v3_gpu import significance as sig
    assert sig.pick_frames(100, 5, 0) == list(range(0, 100, 5))
    ids = sig.pick_frames(1000, 1, 10)
    assert len(ids) == 10 and ids[0] == 0 and ids[-1] == 999 and ids == sorted(set(ids))
    with pytest.raises(ValueError):
        sig.pick_frames(10, 0, 5)
    scores = torch.arange(100, dtype=torch.float32)               # 0 .. 99
    assert int(sig.select_drop(scores, 0.0, 0.0).sum()) == 99      # score 0 never counts as visible
    assert int(sig.select_drop(scores, 0.3, -1.0).sum()) == 70     # the 30 lowest go
    assert bool(sig.select_drop(scores, 0.3, -1.0)[30:].all())
    assert int(sig.select_drop(scores, 0.0, 49.5).sum()) == 50     # min_score cut
    with pytest.raises(ValueError):
        sig.select_drop(scores, 1.0, 0.0)


def test_significance_needs_cuda_and_frames(tmp_path, cfg):
    from splat_compress.v3_gpu import significance as sig
    s = read_ply(make_ply(tmp_path / "a.ply", n=10))
    c = dict(cfg["significance"])
    if not torch.cuda.is_available():
        with pytest.raises(RuntimeError, match="cuda"):
            sig.significance(s, c, dict(device=torch.device("cpu")))
    else:
        with pytest.raises(ValueError, match="frames_json"):
            sig.significance(s, c, dict(device=torch.device("cuda")))


def test_significance_offset_avoids_evaluation_views():
    from splat_compress.v3_gpu import significance as sig
    from splat_compress.v3_gpu.evaluate import pick_views
    ev = set(pick_views(200, "every10", 0))
    scored = set(sig.pick_frames(200, 10, 0, offset=5))
    assert scored and not (scored & ev)
    assert set(sig.pick_frames(200, 5, 0)) & ev                     # the old default overlaps them


def test_depth_stats_max_depth_leaves_out_far_pixels():
    from splat_compress.v3_gpu.evaluate import depth_stats
    da = torch.tensor([[1.0, 2.0, 9.0]])
    db = torch.tensor([[1.001, 2.002, 9.5]])
    a = torch.ones(1, 3)
    d_all, _ = depth_stats(da, db, a, a)
    d_cap, rel = depth_stats(da, db, a, a, max_depth=6.0)
    assert len(d_all) == 3 and len(d_cap) == 2 and float(d_cap.max()) < 0.003 and float(rel.max()) < 0.0011
    assert len(depth_stats(da, db, a, a, max_depth=None)[0]) == 3          # off by default


def test_depth_stats_masks_and_units():
    from splat_compress.v3_gpu.evaluate import depth_stats
    da = torch.tensor([[2.0, 2.0], [4.0, 0.0]])
    db = torch.tensor([[2.01, 2.0], [4.04, 1.0]])
    aa = torch.tensor([[1.0, 1.0], [1.0, 1.0]])
    ab = torch.tensor([[1.0, 0.2], [1.0, 1.0]])           # pixel (0,1) not solid in b, pixel (1,1) has no depth in a
    d, rel = depth_stats(da, db, aa, ab)
    assert d.shape == (2,)
    assert torch.allclose(d, torch.tensor([0.01, 0.04]), atol=1e-6)
    assert torch.allclose(rel, torch.tensor([0.005, 0.01]), atol=1e-6)


def test_report_has_peak_gpu_field_none_on_cpu(tmp_path, cfg):
    src = make_ply(tmp_path / "a.ply")
    rep, _ = pipeline.run(cfg, src, str(tmp_path / "o"))
    assert rep["load_peak_gpu_mb"] is None
    assert all(s["peak_gpu_mb"] is None for s in rep["stages"])      # memory is only counted on CUDA


def test_sog_command_builds_only_the_set_options(tmp_path):
    from splat_compress.v3_gpu import writers
    w = cfgmod.load_config(overrides=["device=cpu", f"write.sog.bin={tmp_path / 'st'}", "write.sog.gpu=1",
                                      "write.sog.sh_color_error=3"])["write"]
    cmd = writers.sog_command(w, "in.ply", "out.sog")
    assert cmd[0] == str(tmp_path / "st") and cmd[1] == "-w" and cmd[2:4] == ["-g", "1"]
    assert cmd.index("--sh-color-error") == cmd.index(os.path.abspath("in.ply")) + 1       # option after the input file
    assert cmd[-1] == os.path.abspath("out.sog")
    assert "-H" not in cmd and "--sh-palette-size" not in cmd and "--webp-effort" not in cmd   # null = tool default
    plain = writers.sog_command(cfgmod.load_config(overrides=["device=cpu"])["write"], "a.ply", "a.sog")
    assert "-g" not in plain and "--sh-color-error" not in plain


def test_sog_unknown_setting_is_an_error():
    with pytest.raises(KeyError):
        cfgmod.load_config(overrides=["write.sog.sh_colour_error=3"])


def test_evaluate_module_still_exposes_reference_and_summary():
    from splat_compress.v3_gpu import evaluate as ev
    r = ev.summarize([dict(psnr=30.0, ssim=0.9, depth_mm_median=1.0, depth_mm_p95=4.0, depth_rel_median_pct=0.1),
                      dict(psnr=40.0, ssim=0.99, depth_mm_median=None, depth_mm_p95=None, depth_rel_median_pct=None)])
    assert r["psnr_mean"] == 35.0 and r["psnr_min"] == 30.0 and r["depth_mm_median"] == 1.0
    assert r["depth_mm_worst_p95"] == 4.0 and hasattr(ev, "Reference")


def test_sweep_overlap_and_encoder_overrides():
    from splat_compress.v3_gpu import sweep
    c = cfgmod.load_config(overrides=["device=cpu"])
    assert sweep.overlap(200, dict(stride=5, offset=0, max_views=0, exclude_eval_views=False), dict(split="every10", max_views=0)) == 20   # shares every 10th
    assert sweep.overlap(200, dict(stride=10, offset=5, max_views=0, exclude_eval_views=False), dict(split="every10", max_views=0)) == 0   # disjoint
    w = sweep.encoder_cfg(c["write"], {"name": "x", "format": "sog", "set": {"sog.sh_color_error": 2}})
    assert w["sog"]["sh_color_error"] == 2 and c["write"]["sog"]["sh_color_error"] is None   # base config untouched
    with pytest.raises(KeyError):
        sweep.encoder_cfg(c["write"], {"name": "x", "format": "sog", "set": {"sog.nope": 1}})


def test_sweep_tsv_line_and_needs_cuda(tmp_path):
    from splat_compress.v3_gpu import sweep
    line = sweep.tsv_line(dict(scan="s", drop=0.2, encoder="sog", splats=10, bytes=5, mb=0.000005, psnr_mean=35.123456))
    cells = line.split("\t")
    assert len(cells) == len(sweep.COLUMNS) and cells[0] == "s" and cells[sweep.COLUMNS.index("psnr_mean")] == "35.12"
    assert cells[sweep.COLUMNS.index("ssim")] == ""                                        # missing value = empty cell
    if not torch.cuda.is_available():
        with pytest.raises(RuntimeError):
            sweep.run_sweep(cfgmod.load_config(overrides=["device=cpu"]), "a.ply", "f.json", str(tmp_path))


def test_significance_exclude_and_scoring_views():
    from splat_compress.v3_gpu import significance as sig, sweep
    assert sig.pick_frames(10, 1, 0, exclude=[0, 5]) == [1, 2, 3, 4, 6, 7, 8, 9]
    assert sig.pick_frames(10, 1, 3, exclude=[0, 9]) == [1, 5, 8]           # exclusion first, then thinning over what is left
    sc = dict(stride=1, offset=0, max_views=0, exclude_eval_views=True)
    ev = dict(split="every10", max_views=0)
    s, e = sweep.scoring_views(100, sc, ev)
    assert set(e) == set(range(0, 100, 10)) and not set(s) & set(e) and len(s) == 90
    assert sweep.overlap(100, sc, ev) == 0
    assert sweep.overlap(100, dict(sc, exclude_eval_views=False), ev) == 10  # stride 1 without exclusion shares the held-out views


def test_bundle_group_masks_patterns_and_leftovers():
    from splat_compress.v3_gpu import bundle
    names = ["other", "floor", "wall_0", "wall_1", "door"]
    labels = np.array([0, 1, 2, 3, 4, 2, 0])
    groups = {"floor": ["floor"], "walls": ["wall_*"], "openings": ["door", "window"], "other": ["other"]}
    m = bundle.group_masks(labels, names, groups)               # 'window' is not a class here: ignored, no error
    assert m["walls"].tolist() == [0, 0, 1, 1, 0, 1, 0] and m["openings"].sum() == 1
    assert sum(int(v.sum()) for v in m.values()) == len(labels)
    with pytest.raises(ValueError):                              # a splat in no group must not silently vanish
        bundle.group_masks(labels, names, {"floor": ["floor"]})
    with pytest.raises(ValueError):
        bundle.group_masks(labels, names, {"a": ["floor", "other"], "b": ["wall_*", "door", "floor"]})


def test_bundle_scan_json_follows_the_groups_written(tmp_path):
    from splat_compress.v3_gpu import bundle
    tpl = tmp_path / "tpl"
    tpl.mkdir()
    (tpl / "mesh.glb").write_bytes(b"glb")
    (tpl / "scan.json").write_text(json.dumps(dict(floor_area=12.5, mesh="mesh.glb", groups=[
        dict(key="floor", url="floor.spz", splats=10, color="#fff"), dict(key="walls", url="walls.spz", splats=20, color="#000"),
        dict(key="openings", url="openings.spz", splats=1, color="#00f")])))
    out = tmp_path / "out"
    out.mkdir()
    bundle.write_scan_json(str(tpl), str(out), dict(groups=dict(floor=dict(file="floor.sog", splats=7),
                                                                 walls=dict(file="walls.sog", splats=15))))
    scan = json.loads((out / "scan.json").read_text())
    assert scan["floor_area"] == 12.5 and [g["url"] for g in scan["groups"]] == ["floor.sog", "walls.sog"]
    assert [g["splats"] for g in scan["groups"]] == [7, 15] and scan["groups"][0]["color"] == "#fff"
    assert (out / "mesh.glb").read_bytes() == b"glb"


def test_concat_joins_groups_and_normals_rule(tmp_path):
    from splat_compress.v3_gpu.splat_io import concat
    a = read_ply(make_ply(tmp_path / "a.ply", n=30, seed=1, normals=False))
    b = read_ply(make_ply(tmp_path / "b.ply", n=20, seed=2, normals=False))
    c = concat([a, b])
    assert len(c["xyz"]) == 50 and c["rest"].shape == (50, 3, 15) and c["normals"] is None
    assert torch.equal(c["xyz"][30:], b["xyz"])
    with pytest.raises(ValueError):
        concat([])


def test_matrix_config_is_valid_over_the_defaults():
    from splat_compress.v3_gpu import sweep
    path = os.path.join(ROOT, "src", "splat_compress", "v3_gpu", "config.matrix.json")
    c = cfgmod.load_config(path, ["device=cpu"])
    assert c["significance"]["exclude_eval_views"] is True and c["sweep"]["keep_files"] is False
    names = [e["name"] for e in c["sweep"]["encoders"]]
    assert len(names) == len(set(names)) and "ply" in names                  # the pruning-only control is part of the matrix
    for e in c["sweep"]["encoders"]:                                         # every override must name a real setting
        w = sweep.encoder_cfg(c["write"], e)
        assert e["format"] in ("ply", "spz", "sog") and isinstance(w, dict)


def test_ksplat_config_overrides_name_real_settings():
    from splat_compress.v3_gpu import sweep
    path = os.path.join(ROOT, "src", "splat_compress", "v3_gpu", "config.ksplat.json")
    c = cfgmod.load_config(path, ["device=cpu"])
    ks = [e for e in c["sweep"]["encoders"] if e["format"] == "ksplat"]
    assert len(ks) >= 3
    for e in c["sweep"]["encoders"]:
        w = sweep.encoder_cfg(c["write"], e)
        if e["format"] == "ksplat":
            assert w["ksplat"]["level"] in (0, 1, 2) and w["ksplat"]["sh_degree"] in (0, 1, 2, 3)


def test_web_config_is_the_preset_zaid_chose():
    """D-115: per-group .sog written as SOG v2, palette error 3, no pruning beyond invisible splats, all non-held-out views."""
    from splat_compress.v3_gpu import writers
    path = os.path.join(ROOT, "src", "splat_compress", "v3_gpu", "config.web.json")
    c = cfgmod.load_config(path, ["device=cpu"])
    assert c["bundle"]["format"] == "sog" and c["bundle"]["drop_fraction"] == 0.0
    assert all(v is None for k, v in c["bundle"]["budget"].items() if k != "candidates")   # no depth budget chosen
    assert c["significance"]["stride"] == 1 and c["significance"]["max_views"] == 0 and c["significance"]["exclude_eval_views"]
    cmd = writers.sog_command(c["write"], "in.ply", "out.sog")
    assert cmd[cmd.index("--sog-version") + 1] == "2" and cmd[cmd.index("--sh-color-error") + 1] == "3"


def test_bundle_scan_json_in_place_keeps_the_mesh(tmp_path):
    from splat_compress.v3_gpu import bundle
    (tmp_path / "mesh.glb").write_bytes(b"glb")
    (tmp_path / "scan.json").write_text(json.dumps(dict(mesh="mesh.glb", groups=[dict(key="floor", url="floor.spz", splats=10)])))
    bundle.write_scan_json(str(tmp_path), str(tmp_path), dict(groups=dict(floor=dict(file="floor.sog", splats=9))))
    scan = json.loads((tmp_path / "scan.json").read_text())
    assert scan["groups"][0]["url"] == "floor.sog" and (tmp_path / "mesh.glb").read_bytes() == b"glb"


def test_bundle_scan_json_refuses_a_group_the_template_does_not_know(tmp_path):
    from splat_compress.v3_gpu import bundle
    (tmp_path / "scan.json").write_text(json.dumps(dict(mesh=None, groups=[dict(key="floor", url="floor.spz", splats=10)])))
    rep = dict(groups=dict(floor=dict(file="floor.sog", splats=9), walls=dict(file="walls.sog", splats=5)))
    with pytest.raises(ValueError, match="walls"):
        bundle.write_scan_json(str(tmp_path), str(tmp_path), rep)


def test_tool_finds_the_npm_cmd_shim_on_windows(tmp_path, monkeypatch):
    from splat_compress.v3_gpu import writers
    (tmp_path / "bin").mkdir()
    (tmp_path / "bin" / "splat-transform.cmd").write_text("@echo off")
    monkeypatch.setattr(writers.os, "name", "nt")
    assert writers._tool("bin/splat-transform", str(tmp_path)).endswith("splat-transform.cmd")
    monkeypatch.setattr(writers.os, "name", "posix")
    assert not writers._tool("bin/splat-transform", str(tmp_path)).endswith(".cmd")


def test_choose_drop_fraction_stops_at_the_first_failure():
    from splat_compress.v3_gpu.significance import choose_drop_fraction
    table = {0.0: (0.0, 120.0, 120.0), 0.1: (5.0, 42.0, 31.0), 0.2: (14.0, 35.0, 26.0), 0.3: (25.0, 31.0, 23.0)}
    calls = []

    def score(f):
        calls.append(f)
        d, p, m = table[f]
        return dict(depth_mm_worst_p95=d, psnr_mean=p, psnr_min=m)

    best, rows = choose_drop_fraction(score, [0.3, 0.1, 0.2], depth_mm_worst_p95=15.0)
    assert best == 0.2 and calls == [0.0, 0.1, 0.2, 0.3] and [ok for _, _, ok in rows] == [True, True, True, False]
    calls.clear()
    best, _ = choose_drop_fraction(score, [0.1, 0.2, 0.3], depth_mm_worst_p95=15.0, psnr_mean=40.0)
    assert best == 0.1 and calls == [0.0, 0.1, 0.2]                     # PSNR budget binds first; 0.3 is never evaluated
    best, rows = choose_drop_fraction(score, [0.1], depth_mm_worst_p95=0.0, psnr_min=130.0)
    assert best == 0.0 and len(rows) == 1 and not rows[0][2]            # even no pruning misses the budget: answer 0.0
    assert choose_drop_fraction(score, [0.1, 0.2, 0.3])[0] == 0.3       # no budget = every candidate passes


def test_sog_filter_harmonics_is_an_action_after_the_input(tmp_path):
    from splat_compress.v3_gpu import writers
    w = cfgmod.load_config(overrides=["device=cpu", "write.sog.filter_harmonics=1"])["write"]
    cmd = writers.sog_command(w, "in.ply", "out.sog")
    assert cmd.index("-H") == cmd.index(os.path.abspath("in.ply")) + 1       # before the input it is ignored (R-154)
    assert cmd.index("-H") < cmd.index(os.path.abspath("out.sog"))


def test_sog_version_option(tmp_path):
    from splat_compress.v3_gpu import writers
    base = cfgmod.load_config(overrides=["device=cpu"])["write"]
    cmd = writers.sog_command(base, "a.ply", "a.sog")                       # default 2: what Spark 2.3.1 renders correctly
    assert cmd[cmd.index("--sog-version") + 1] == "2" and cmd[-1] == os.path.abspath("a.sog")
    w = cfgmod.load_config(overrides=["device=cpu", "write.sog.sog_version=null"])["write"]
    assert "--sog-version" not in writers.sog_command(w, "a.ply", "a.sog")  # null = the tool's own default (3)
