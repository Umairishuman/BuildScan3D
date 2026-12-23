"""A failed stage must not throw away a finished model: run_full.sh, run_v8.py --auto and sfm_colmap.py with stages that
fail on purpose, plus scan_quality.py, semantic_fallback.py and enhance.py. The real scripts run; their stages are fakes."""
import json
import os
import shutil
import subprocess
import sys

import cv2
import numpy as np
import pytest

import enhance
import scan_quality
import semantic_fallback
from conftest import ROOT

SRC = os.path.join(ROOT, "src", "arcore3dgs")
BASH = shutil.which("bash")

# ---------------------------------------------------------------- run_full.sh
# stands in for micromamba: "run -n <env> python -u [-W ignore] script args"; FAIL names the scripts that fail ("a,b"),
# RC their exit code. Writes the files the next stages and the script itself look for.
FAKE_STAGE = r'''
import json, os, sys
a = sys.argv[1:]
if "-c" in a:
    print(100); sys.exit(0)
script = next(x for x in a if x.endswith(".py"))
args = a[a.index(script) + 1:]
name = os.path.basename(script)[:-3]
open(os.environ["CALLS"], "a").write(json.dumps([name] + args) + "\n")
if name + ("2" if "--verdicts" in args else "") in os.environ.get("FAIL", "").split(","):
    sys.exit(int(os.environ.get("RC", "1")))
def val(k): return args[args.index(k) + 1]
def put(p, text="{}"):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(text)
if name in ("scan_quality", "semantic_fallback"):
    sys.argv = [script] + args
    import runpy; sys.path.insert(0, os.environ["REAL_SRC"])
    runpy.run_path(os.path.join(os.environ["REAL_SRC"], name + ".py"), run_name="__main__")
elif name == "run_v8":
    m = os.path.join(val("--dataset"), f"work_{val('--tag')}_sfm", f"gs_{val('--tag')}")
    put(os.path.join(m, "splat.ply"), "ply\nformat ascii 1.0\nelement vertex 7\nend_header\n")
elif name == "layout": put(os.path.join(val("--out"), "layout.json"))
elif name == "wall_refine":
    put(val("--out"), '{"refined": 1}'); put(val("--semantic_out"), '{"refined": 1}')
elif name == "plan_export":
    open(os.environ["CALLS"] + ".plan", "w").write(val("--layout") + "|" + val("--semantic"))
elif name == "semantic3d": put(os.path.join(val("--out"), "semantic.json"))
elif name == "mesh_labels": put(os.path.join(os.path.dirname(val("--mesh")), "mesh_web.glb"))
elif name == "export_web":
    q = json.load(open(val("--quality"))) if "--quality" in args else None
    put(os.path.join(val("--out"), "scan.json"), json.dumps(dict(semantic=val("--semantic"), glb=val("--glb"), quality=q)))
'''


@pytest.fixture
def full(tmp_path):
    if BASH is None:
        pytest.skip("no bash")
    root = tmp_path / "repo"
    (root / "scripts").mkdir(parents=True)
    data = open(os.path.join(ROOT, "scripts", "run_full.sh"), "rb").read().replace(b"\r\n", b"\n")
    (root / "scripts" / "run_full.sh").write_bytes(data)
    (tmp_path / "fake_stage.py").write_text(FAKE_STAGE)
    mm = tmp_path / "mm"
    mm.write_bytes(f'#!/usr/bin/env bash\nexec "{sys.executable}" "{tmp_path / "fake_stage.py"}" "$@"\n'.replace("\\", "/").encode())
    mm.chmod(0o755)
    ds = tmp_path / "scan_x"
    ds.mkdir()
    calls = tmp_path / "calls.jsonl"

    def run(*extra, fail="", rc=1, **env):
        calls.write_text("")
        e = dict(os.environ, BUILDSCAN_MAMBA=str(mm).replace("\\", "/"), CALLS=str(calls), FAIL=fail, RC=str(rc), REAL_SRC=SRC,
                 GPU_EVERY="0", WEBC="0", **env)
        p = subprocess.run([BASH, "scripts/run_full.sh", str(ds).replace("\\", "/"), "t1", *extra], cwd=root, env=e,
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        names = [json.loads(x)[0] for x in calls.read_text().splitlines()]
        web = root / "prototype" / "web-ui" / "public" / "scans" / "scan_x_t1" / "scan.json"
        return p, names, (json.loads(web.read_text()) if web.exists() else None)

    run.model = ds / "work_t1_sfm" / "gs_t1"
    return run


def test_run_without_problems(full):
    p, names, web = full()
    assert p.returncode == 0, p.stdout + p.stderr
    assert "=== all done" in p.stdout and "problem(s) in this run" not in p.stdout
    assert names == ["capture_gate", "run_v8", "layout", "semantic2d", "semantic3d", "verify_fixtures", "semantic3d", "mesh",
                     "mesh_labels", "scan_quality", "export_web", "plan_export"]
    assert web["semantic"].endswith("semantic_v10") and web["glb"].endswith("mesh_web.glb")


@pytest.mark.parametrize("stage, word, labels, mesh", [
    ("layout", "room layout", False, False),
    ("semantic2d", "fixture detection", True, True),
    ("semantic3d", "labelling failed", False, False),
    ("verify_fixtures", "unchecked", True, True),
    ("semantic3d2", "unchecked", True, True),
    ("mesh", "surface mesh", True, False),
    ("mesh_labels", "surface mesh", True, False),
    ("plan_export", "floor plan", True, True),
])
def test_a_failed_stage_still_gives_a_bundle(full, stage, word, labels, mesh):
    p, names, web = full(fail=stage)
    assert p.returncode == 0, p.stdout + p.stderr
    assert "=== all done" in p.stdout and "1 problem(s) in this run" in p.stdout
    assert word in (full.model / "run_warnings.txt").read_text()
    assert web["semantic"].endswith("semantic_v10" if labels else "semantic_fallback")
    assert bool(web["glb"]) is mesh
    if stage != "plan_export":                                  # it runs after the bundle
        assert any(word in w for w in web["quality"]["warnings"])


def test_every_optional_stage_fails_at_once(full):
    p, _, web = full(fail="layout,semantic2d,semantic3d,verify_fixtures,mesh,mesh_labels,plan_export")
    assert p.returncode == 0 and "=== all done" in p.stdout and web is not None


def test_labels_of_an_earlier_run_are_not_overwritten_by_the_fallback(full):
    full()
    before = full.model / "semantic_v10" / "semantic.json"
    before.write_text('{"keep": 1}')
    _, _, web = full("--from", "layout", fail="layout")
    assert before.read_text() == '{"keep": 1}' and web["semantic"].endswith("semantic_fallback")


def test_resume_after_a_fallback_keeps_the_fallback(full):
    full(fail="layout")
    p, names, web = full("--from", "web")
    assert p.returncode == 0 and web["semantic"].endswith("semantic_fallback")
    assert "plan_export" not in names


def test_wall_refine_is_off_by_default(full):
    _, names, web = full()
    assert "wall_refine" not in names and web["semantic"].endswith("semantic_v10")


def test_wall_refine_gives_the_numbers_to_the_plan_and_the_bundle(full, tmp_path):
    p, names, web = full(WALL_REFINE="1")
    assert p.returncode == 0, p.stdout + p.stderr
    assert names.index("wall_refine") < names.index("scan_quality") < names.index("export_web")
    assert web["semantic"].endswith("semantic_refined")
    lay, sem = open(str(tmp_path / "calls.jsonl") + ".plan").read().split("|")
    assert lay.endswith("layout_refined/layout.json") and sem.endswith("semantic_refined/semantic.json")
    assert (full.model / "layout" / "layout.json").read_text() == "{}"          # the original is kept


def test_a_failed_wall_refine_keeps_the_original_numbers(full, tmp_path):
    p, names, web = full(WALL_REFINE="1", fail="wall_refine")
    assert p.returncode == 0 and "=== all done" in p.stdout
    assert web["semantic"].endswith("semantic_v10") and "wall positions" in (full.model / "run_warnings.txt").read_text()
    lay, _ = open(str(tmp_path / "calls.jsonl") + ".plan").read().split("|")
    assert lay.endswith("layout/layout.json")


def test_wall_refine_is_skipped_without_a_layout(full):
    p, names, web = full(WALL_REFINE="1", fail="layout")
    assert p.returncode == 0 and "wall_refine" not in names


@pytest.mark.parametrize("stage", ["run_v8", "export_web"])
def test_stages_without_a_fallback_fail_the_run(full, stage):
    p, _, _ = full(fail=stage)
    assert p.returncode != 0 and "=== all done" not in p.stdout


@pytest.mark.parametrize("rc", [130, 143])
def test_a_stopped_stage_ends_the_run(full, rc):
    p, names, web = full(fail="layout", rc=rc)
    assert p.returncode == rc and web is None and "export_web" not in names


def test_an_unusable_recording_stops_before_anything_runs(full):
    p, names, _ = full(fail="capture_gate", rc=3)
    assert p.returncode == 3 and names == ["capture_gate"] and "cannot be processed" in p.stdout


def test_a_broken_check_does_not_block_the_run(full):
    p, names, _ = full(fail="capture_gate", rc=1)
    assert p.returncode == 0 and "export_web" in names


def test_the_check_can_be_switched_off_and_is_not_repeated_on_resume(full):
    assert "capture_gate" not in full(CAPTURE_CHECK="0")[1]
    assert "capture_gate" not in full("--from", "layout")[1]


# ---------------------------------------------------------------- run_v8.py --auto
FAKE_V8 = r'''
import json, os, sys
name = os.path.basename(sys.argv[0])[:-3]
a = sys.argv[1:]
open(os.environ["CALLS"], "a").write(json.dumps([name] + a) + "\n")
if name in os.environ.get("FAIL", "").split(","):
    sys.exit(int(os.environ.get("RC", "1")))
def val(k): return a[a.index(k) + 1]
def put(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(obj, open(p, "w"))
N = int(os.environ.get("PLACED", "900"))
low = "--peak_threshold" in a
if name == "sfm_colmap" and "--stage" not in a:
    if ("low" if low else "first") in os.environ.get("NO_MODEL", "").split(","):
        sys.exit(1)
    put(os.path.join(val("--out"), "sparse", "0", "who.json"), "low" if low else "sfm")
elif name == "camera_check":
    g = json.loads(os.environ.get("GYRO", "{}")).get(json.load(open(os.path.join(a[2], "who.json"))))
    if g is not None:
        put(val("--out"), dict(frames=1000, confirmed=g))
elif name == "analyze_recording":
    who = os.path.join(val("--model"), "sparse", "0", "who.json")
    low_model = json.load(open(who)) == "low"
    if low_model:
        N = int(os.environ.get("PLACED_LOW", N))
    put(val("--out"), dict(route=os.environ.get("ROUTE_LOW" if low_model else "ROUTE", os.environ.get("ROUTE", "normal SfM")), placed=N, selected=1000, placed_share=N / 1000,
        hole_time_s=0, duration_s=100, labels=dict(textured=10, weak=int(os.environ.get("WEAK", "0"))), obs_median=100,
        arcore_tracked=1.0, windows=[dict(label="textured")] * 10))
elif name == "vi_path":
    put(os.path.join(a[3], "model", "who.json"), "vi"); put(os.path.join(a[3], "vi_path.json"), dict(scale=1.0))
elif name == "sensor_path":
    put(os.path.join(a[3], "model", "who.json"), "sensor"); put(os.path.join(a[3], "sensor_path.json"), dict(steps={}))
elif name == "plane_consistency":
    put(os.path.join(val("--work"), val("--out"), "plane_consistency.json"), {})
elif name == "densify_frames":
    put(os.path.join(a[4], "densify.json"), dict(added=["x"]))
'''


@pytest.fixture
def v8(tmp_path):
    root = tmp_path / "repo"
    src = root / "src" / "arcore3dgs"
    src.mkdir(parents=True)
    for f in ("run_v8.py", "common.py"):
        shutil.copy(os.path.join(SRC, f), src / f)
    for f in ("select_sharp", "sfm_colmap", "analyze_recording", "sensor_path", "densify_frames", "export_nerfstudio", "mono_prior",
              "camera_check", "plane_consistency", "vi_path", "sfm_scale_check", "plane_seg", "blur_motion", "fast_mvs", "mono_init", "geo_splatfacto", "ns_export"):
        (src / (f + ".py")).write_text(FAKE_V8)
    (src / "toolpaths.py").write_text("import os, sys\n\n\ndef ns_cmd(n):\n"
                                      "    h = os.path.dirname(os.path.abspath(__file__))\n"
                                      "    return [sys.executable] + ([] if n == 'python' else [os.path.join(h, 'ns_export.py')])\n")
    ds = tmp_path / "scan_x"
    (ds / "work_t1").mkdir(parents=True)
    (ds / "work_t1" / "frames.json").write_text('{"frames": []}')
    (ds / "dataset.mp4").write_bytes(b"")
    calls = tmp_path / "calls.jsonl"

    def run(*extra, **env):
        calls.write_text("")
        p = subprocess.run([sys.executable, str(src / "run_v8.py"), "--dataset", str(ds), "--tag", "t1", "--auto", "--da3", "none",
                            *extra], env=dict(os.environ, CALLS=str(calls), PYTHONUTF8="1", **env), capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        return p, [json.loads(x) for x in calls.read_text().splitlines()]

    run.ds, run.sfm, run.model = ds, ds / "work_t1_sfm", ds / "work_t1_sfm" / "gs_t1"
    return run


def arg(calls, name, key):
    c = next(c for c in calls if c[0] == name)
    return c[c.index(key) + 1]


def test_auto_without_problems(v8):
    p, calls = v8()
    assert p.returncode == 0, p.stdout + p.stderr
    assert not (v8.model / "run_warnings.txt").exists()
    assert arg(calls, "geo_splatfacto", "--planar_lambda") == "0.2" and arg(calls, "geo_splatfacto", "--blur_exposure") == "0.0222"


def test_a_failed_sensor_path_keeps_the_sfm_cameras(v8):
    p, calls = v8(ROUTE="sensor path", FAIL="sensor_path", PLACED="400")
    assert p.returncode == 0, p.stdout + p.stderr
    assert json.loads((v8.sfm / "sparse" / "0" / "who.json").read_text()) == "sfm"
    assert "40% of" in (v8.model / "run_warnings.txt").read_text()
    assert any("sensor path failed" in d for d in json.loads((v8.model / "auto.json").read_text())["decisions"])
    assert any(c[0] == "geo_splatfacto" for c in calls)
    # a resumed run remembers it and does not expect the sensor path's model
    p, calls = v8("--from_stage", "train", ROUTE="sensor path", PLACED="400")
    assert p.returncode == 0 and not any(c[0] in ("sensor_path", "fast_mvs") for c in calls)


def test_a_working_sensor_path_is_used(v8):
    p, _ = v8(ROUTE="sensor path", PLACED="400")
    assert p.returncode == 0, p.stdout + p.stderr
    assert json.loads((v8.sfm / "sparse" / "0" / "who.json").read_text()) == "sensor"
    assert not (v8.model / "sensor_path_failed.txt").exists()


def test_too_few_cameras_stop_with_a_reason(v8):
    p, calls = v8(ROUTE="sensor path", FAIL="sensor_path", PLACED="12")
    assert p.returncode != 0 and "only 12 of 1000 keyframes" in p.stderr
    assert not any(c[0] == "geo_splatfacto" for c in calls)


def test_a_failed_densify_restores_the_frames(v8):
    p, calls = v8(WEAK="3", FAIL="densify_frames")
    assert p.returncode == 0, p.stdout + p.stderr
    assert json.loads((v8.ds / "work_t1" / "frames.json").read_text()) == {"frames": []}
    assert "no extra frames" in (v8.model / "run_warnings.txt").read_text()


def test_a_failed_dense_init_falls_back_to_the_depth_priors(v8):
    p, calls = v8(FAIL="fast_mvs")
    assert p.returncode == 0, p.stdout + p.stderr
    assert arg(calls, "geo_splatfacto", "--data").endswith("transforms_mono.json")
    _, calls = v8("--from_stage", "train")                      # resumed: same start cloud
    assert arg(calls, "geo_splatfacto", "--data").endswith("transforms_mono.json")


@pytest.mark.parametrize("helper, key", [("plane_seg", "--planar_lambda"), ("blur_motion", "--blur_exposure")])
def test_a_failed_prior_is_left_out(v8, helper, key):
    p, calls = v8(FAIL=helper)
    assert p.returncode == 0, p.stdout + p.stderr
    assert float(arg(calls, "geo_splatfacto", key)) == 0.0


@pytest.mark.parametrize("stage", ["select_sharp", "sfm_colmap", "export_nerfstudio", "mono_prior", "geo_splatfacto", "ns_export"])
def test_stages_without_a_fallback_fail(v8, stage):
    p, _ = v8(FAIL=stage)
    assert p.returncode != 0 and "failed" in p.stderr


def test_a_stopped_stage_is_no_failure_to_work_around(v8):
    p, calls = v8(ROUTE="sensor path", FAIL="sensor_path", RC="143", PLACED="400")
    assert p.returncode != 0 and not any(c[0] == "geo_splatfacto" for c in calls)


def who(v8):
    return json.loads((v8.sfm / "sparse" / "0" / "who.json").read_text())


WEAK = dict(ROUTE="sensor path", PLACED="400", FAIL="sensor_path")   # the sensor path fails, so SfM's own model stays visible


def test_weak_sift_keeps_the_retry_the_gyro_confirms(v8):
    p, _ = v8("--weak_sift", PLACED_LOW="600", GYRO='{"sfm": 300, "low": 420}', **WEAK)
    assert p.returncode == 0, p.stdout + p.stderr
    assert who(v8) == "low" and (v8.model / "sfm_lowpeak_retry.txt").exists()
    auto = json.loads((v8.model / "auto.json").read_text())
    assert auto["gyro_confirmed"] == dict(first=300, retry=420) and auto["analysis"]["placed"] == 600
    _, calls = v8("--weak_sift", "--from_stage", "export", **WEAK)        # resumed: goes on with the retry's options
    assert who(v8) == "low" and not any(c[0] == "sfm_colmap" for c in calls)


def test_weak_sift_puts_the_first_solution_back_when_the_gyro_disagrees(v8):
    # more frames placed, but fewer of them right
    p, _ = v8("--weak_sift", PLACED_LOW="900", GYRO='{"sfm": 300, "low": 250}', **WEAK)
    assert p.returncode == 0, p.stdout + p.stderr
    assert who(v8) == "sfm" and not (v8.model / "sfm_lowpeak_retry.txt").exists()
    auto = json.loads((v8.model / "auto.json").read_text())
    assert any("first solution kept" in d for d in auto["decisions"]) and auto["analysis"]["placed"] == 400


@pytest.mark.parametrize("placed_low, expected", [("600", "low"), ("200", "sfm")])
def test_weak_sift_without_a_gyro_compares_the_placed_frames(v8, placed_low, expected):
    p, _ = v8("--weak_sift", PLACED_LOW=placed_low, **WEAK)
    assert p.returncode == 0 and who(v8) == expected


def test_weak_sift_keeps_the_first_solution_when_the_retry_fails(v8):
    p, _ = v8("--weak_sift", NO_MODEL="low", **WEAK)
    assert p.returncode == 0, p.stdout + p.stderr
    assert who(v8) == "sfm"


def test_weak_sift_is_tried_when_the_first_sfm_gives_no_model(v8):
    p, _ = v8("--weak_sift", NO_MODEL="first", PLACED_LOW="600", **WEAK)
    assert p.returncode == 0, p.stdout + p.stderr
    assert who(v8) == "low"


def test_weak_sift_fails_when_both_give_no_model(v8):
    p, calls = v8("--weak_sift", NO_MODEL="first,low", **WEAK)
    assert p.returncode != 0 and not any(c[0] == "geo_splatfacto" for c in calls)


def test_weak_sift_is_not_used_on_a_textured_room(v8):
    p, calls = v8("--weak_sift")
    assert p.returncode == 0 and sum(c[0] == "sfm_colmap" and "--stage" not in c for c in calls) == 1


def test_sfm_without_a_model_still_fails_without_the_retry(v8):
    p, _ = v8(NO_MODEL="first")
    assert p.returncode != 0 and "stage sfm failed" in p.stderr


def test_a_fully_placed_but_wrong_sfm_goes_to_the_sensor_path(v8):
    p, calls = v8(PLACED="1000", GYRO='{"sfm": 50, "sensor": 990}')      # every keyframe placed, parts upside down
    assert p.returncode == 0, p.stdout + p.stderr
    assert who(v8) == "sensor"
    auto = json.loads((v8.model / "auto.json").read_text())
    assert any("confirm only 50" in d for d in auto["decisions"]) and auto["cameras_confirmed"] == 990


def test_a_wrong_retry_goes_to_the_sensor_path(v8):
    # the repeated SfM places every frame, but most of its cameras are wrong: more confirmed than before is not enough
    p, _ = v8("--weak_sift", ROUTE="sensor path", ROUTE_LOW="normal SfM", PLACED="400", PLACED_LOW="1000",
              GYRO='{"sfm": 30, "low": 50, "sensor": 990}')
    assert p.returncode == 0, p.stdout + p.stderr
    assert who(v8) == "sensor"
    auto = json.loads((v8.model / "auto.json").read_text())
    assert any("the repeated SfM placed 1000 keyframes" in d and "only 50" in d for d in auto["decisions"])


def test_a_wrong_retry_after_no_model_goes_to_the_sensor_path(v8):
    p, _ = v8("--weak_sift", NO_MODEL="first", PLACED_LOW="1000", GYRO='{"low": 50, "sensor": 990}')
    assert p.returncode == 0, p.stdout + p.stderr
    assert who(v8) == "sensor"


def test_a_right_retry_takes_the_normal_route(v8):
    p, calls = v8("--weak_sift", ROUTE="sensor path", ROUTE_LOW="normal SfM", PLACED="400", PLACED_LOW="1000",
                  GYRO='{"sfm": 300, "low": 985}')
    assert p.returncode == 0, p.stdout + p.stderr
    assert who(v8) == "low" and not any(c[0] == "sensor_path" for c in calls)


def test_a_right_sfm_stays_on_the_normal_route(v8):
    p, calls = v8(PLACED="1000", GYRO='{"sfm": 985}')
    assert p.returncode == 0 and who(v8) == "sfm" and not any(c[0] == "sensor_path" for c in calls)


def test_without_an_imu_the_normal_route_is_kept(v8):
    p, calls = v8(PLACED="1000")
    assert p.returncode == 0 and who(v8) == "sfm"


def test_camera_refinement_only_on_the_sensor_route(v8):
    p, calls = v8()                                                         # normal SfM route: off (D-130)
    assert p.returncode == 0 and "--pose_opt" not in next(c for c in calls if c[0] == "geo_splatfacto")
    p, calls = v8(ROUTE="sensor path", PLACED="400")                         # sensor route: on (R-120)
    assert p.returncode == 0 and "--pose_opt" in next(c for c in calls if c[0] == "geo_splatfacto")
    p, calls = v8("--pose_opt")                                             # forced
    assert "--pose_opt" in next(c for c in calls if c[0] == "geo_splatfacto")
    p, calls = v8("--no_pose_opt", ROUTE="sensor path", PLACED="400")       # switched off everywhere
    assert "--pose_opt" not in next(c for c in calls if c[0] == "geo_splatfacto")
    _, calls = v8("--from_stage", "train", ROUTE="sensor path", PLACED="400")  # resumed: the route of the stored analysis
    assert "--pose_opt" in next(c for c in calls if c[0] == "geo_splatfacto")


def test_plane_priors_are_off_by_default(v8):
    p, calls = v8()
    assert not any(c[0] == "plane_consistency" for c in calls)
    assert arg(calls, "geo_splatfacto", "--prior_dir") == "mono_prior"


def test_plane_priors_are_used_when_asked_for(v8):
    p, calls = v8("--plane_priors")
    assert p.returncode == 0, p.stdout + p.stderr
    g = next(c for c in calls if c[0] == "geo_splatfacto")
    assert g[g.index("--prior_dir") + 1] == "mono_prior_planes" and "mono_prior_planes" in g[g.index("--prior") + 1]
    _, calls = v8("--plane_priors", "--from_stage", "train")                 # resumed: the corrected priors exist, not made again
    assert not any(c[0] == "plane_consistency" for c in calls) and arg(calls, "geo_splatfacto", "--prior_dir") == "mono_prior_planes"


def test_failed_plane_priors_fall_back_to_the_original_ones(v8):
    p, calls = v8("--plane_priors", FAIL="plane_consistency")
    assert p.returncode == 0, p.stdout + p.stderr
    assert arg(calls, "geo_splatfacto", "--prior_dir") == "mono_prior"
    assert "planes" in (v8.model / "run_warnings.txt").read_text()


def test_no_pgsr_switches_pgsr_off(v8):
    _, calls = v8()
    assert "--pgsr" in next(c for c in calls if c[0] == "geo_splatfacto")
    p, calls = v8("--no_pgsr")
    assert p.returncode == 0 and "--pgsr" not in next(c for c in calls if c[0] == "geo_splatfacto")


def test_vi_path_makes_the_cameras_on_the_sensor_route(v8):
    p, calls = v8("--vi_path", ROUTE="sensor path", PLACED="400")
    assert p.returncode == 0, p.stdout + p.stderr
    assert who(v8) == "vi" and not any(c[0] == "sensor_path" for c in calls)
    assert any("vi_path" in d for d in json.loads((v8.model / "auto.json").read_text())["decisions"])


def test_a_failed_vi_path_falls_back_to_the_sensor_chain(v8):
    p, calls = v8("--vi_path", ROUTE="sensor path", PLACED="400", FAIL="vi_path")
    assert p.returncode == 0, p.stdout + p.stderr
    assert who(v8) == "sensor" and "visual-inertial" in (v8.model / "run_warnings.txt").read_text()


def test_vi_path_is_off_by_default_and_not_used_on_the_normal_route(v8):
    _, calls = v8(ROUTE="sensor path", PLACED="400")
    assert not any(c[0] == "vi_path" for c in calls)
    _, calls = v8("--vi_path")
    assert not any(c[0] == "vi_path" for c in calls)


def test_vi_path_keeps_the_retrys_matches(v8):
    p, _ = v8("--weak_sift", "--vi_path", PLACED_LOW="900", GYRO='{"sfm": 300, "low": 250}', ROUTE="sensor path", PLACED="400")
    assert p.returncode == 0, p.stdout + p.stderr
    assert (v8.model / "sfm_lowpeak_retry.txt").exists()


def test_stream_images_is_off_by_default_and_passed_to_training(v8):
    _, calls = v8()
    assert "--stream_images" not in next(c for c in calls if c[0] == "geo_splatfacto")
    p, calls = v8("--stream_images")
    assert p.returncode == 0 and "--stream_images" in next(c for c in calls if c[0] == "geo_splatfacto")


def test_a_frame_budget_below_one_is_refused(v8):
    p, calls = v8("--frame_budget", "0")
    assert p.returncode != 0 and "--frame_budget" in p.stderr and calls == []


def test_a_larger_frame_budget_gives_densify_more_room(v8):
    _, calls = v8(WEAK="3")                                     # 1000 keyframes, budget 1100: 100 more
    assert arg(calls, "densify_frames", "--max_new") == "100"
    p, calls = v8("--stream_images", "--frame_budget", "3000", WEAK="3")    # still at most 300 (densify's own cap)
    assert p.returncode == 0 and arg(calls, "densify_frames", "--max_new") == "300"


def write_video(path, n):
    vw = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), 30, (32, 32))
    for _ in range(n):
        vw.write(np.zeros((32, 32, 3), np.uint8))
    vw.release()
    cap = cv2.VideoCapture(str(path)); m = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); cap.release()
    if m != n:
        pytest.skip(f"this OpenCV cannot write / count an mp4 ({m} of {n} frames)")


@pytest.mark.parametrize("budget, window", [("1100", "6"), ("15", "8"), ("7", "18"), ("100000", "6")])
def test_keyframe_window_from_the_frame_budget(v8, budget, window):
    write_video(v8.ds / "dataset.mp4", 120)                     # window = max(6, ceil(120 / budget))
    p, calls = v8("--stream_images", "--frame_budget", budget)
    assert p.returncode == 0, p.stdout + p.stderr
    assert arg(calls, "select_sharp", "--window") == window


def write_exposure(ds, ms):
    (ds / "camera.csv").write_text("timestamp_ns,exposure_ns,x\n" + "".join(f"{k},{int(ms * 1e6)},0\n" for k in range(40)))


def test_recorded_exposure_is_used_when_asked_for(v8):
    write_exposure(v8.ds, 10)
    p, calls = v8("--recorded_exposure")
    assert p.returncode == 0, p.stdout + p.stderr
    assert float(arg(calls, "geo_splatfacto", "--blur_exposure")) == pytest.approx(0.01)
    blur = next(c for c in calls if c[0] == "blur_motion")
    assert "--per_frame_exposure" in blur and float(blur[blur.index("--exposure") + 1]) == pytest.approx(0.01)


def test_recorded_exposure_is_off_by_default_and_needs_the_file(v8):
    p, calls = v8("--recorded_exposure")                         # an older app: no camera.csv
    assert p.returncode == 0 and arg(calls, "geo_splatfacto", "--blur_exposure") == "0.0222"
    write_exposure(v8.ds, 10)
    p, calls = v8()
    assert arg(calls, "geo_splatfacto", "--blur_exposure") == "0.0222"
    assert "--per_frame_exposure" not in next(c for c in calls if c[0] == "blur_motion")


# ---------------------------------------------------------------- sfm_colmap.py: COLMAP's check failure while matching
FAKE_COLMAP = r'''
import json, os, sys
a = sys.argv[1:]
open(os.environ["CALLS"], "a").write(json.dumps(a) + "\n")
n = sum(1 for x in open(os.environ["CALLS"]) if json.loads(x)[0] == a[0])
if a[0] == "exhaustive_matcher" and n <= int(os.environ["CRASHES"]):
    print(os.environ["MESSAGE"]); sys.exit(1)
'''


@pytest.fixture
def match(tmp_path):
    work = tmp_path / "work"
    (work / "images").mkdir(parents=True)
    (work / "frames.json").write_text(json.dumps({"frames": [{"name": "f0"}]}))
    (tmp_path / "fake.py").write_text(FAKE_COLMAP)
    if os.name == "nt":
        exe = tmp_path / "colmap.bat"
        exe.write_text(f'@"{sys.executable}" "{tmp_path / "fake.py"}" %*\n')
    else:
        exe = tmp_path / "colmap"
        exe.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{tmp_path / "fake.py"}" "$@"\n')
        exe.chmod(0o755)
    calls = tmp_path / "calls.jsonl"

    def run(crashes, message="essential_matrix.cc:252] Check failed: cam_rays1_with_jac.size() >= kMinNumSamples (4 vs. 5)"):
        calls.write_text("")
        p = subprocess.run([sys.executable, os.path.join(SRC, "sfm_colmap.py"), "--work", str(work), "--out", str(tmp_path / "out"),
                            "--colmap", str(exe), "--stage", "match"], capture_output=True, text=True,
                           env=dict(os.environ, CALLS=str(calls), CRASHES=str(crashes), MESSAGE=message))
        return p, [json.loads(x) for x in calls.read_text().splitlines()]
    return run


def test_matching_is_started_again_after_a_check_failure(match):
    p, calls = match(1)
    assert p.returncode == 0, p.stdout + p.stderr
    assert len(calls) == 2 and "retry 1 of 3" in p.stdout


def test_the_last_retry_leaves_the_refinement_out(match):
    p, calls = match(3)
    assert p.returncode == 0 and len(calls) == 4
    assert calls[3][calls[3].index("--TwoViewGeometry.use_sampson_refinement") + 1] == "0"


def test_matching_gives_up_after_three_retries(match):
    p, calls = match(9)
    assert p.returncode != 0 and len(calls) == 4


def test_other_matching_errors_are_not_retried(match):
    p, calls = match(9, message="Could not open the database")
    assert p.returncode != 0 and len(calls) == 1


# ---------------------------------------------------------------- scan_quality.py / semantic_fallback.py / enhance.py
GOOD = dict(align_inliers=776, align_trusted=1005)


def test_a_good_model_is_ok():
    assert scan_quality.judge(GOOD, dict(verdict="ok"), dict(height=2.8, floor_source="strongest horizontal plane"), False) == ("ok", [])


@pytest.mark.parametrize("report, check, layout, sensor, word", [
    (dict(align_inliers=26, align_trusted=181), None, None, False, "14% of the cameras"),
    (dict(align_inliers=20, align_trusted=20), None, None, False, "only 20 cameras"),
    (GOOD, None, None, True, "motion sensors"),
    (GOOD, dict(verdict="PART OF THE MODEL SHRUNKEN"), None, False, "different scale"),
    (GOOD, None, dict(height=5.25), False, "5.25 m"),
    (GOOD, None, dict(height=2.5, floor_source="not seen: assumed 1.4 m below the median camera"), False, "floor was not seen"),
])
def test_warning_signs_make_the_scale_doubtful(report, check, layout, sensor, word):
    verdict, reasons = scan_quality.judge(report, check, layout, sensor)
    assert verdict == "doubtful" and len(reasons) == 1 and word in reasons[0]


@pytest.mark.parametrize("confirmed, verdict", [(990, "ok"), (700, "doubtful")])
def test_unconfirmed_cameras_make_the_scale_doubtful(confirmed, verdict):
    assert scan_quality.judge(GOOD, None, None, False, dict(frames=1000, confirmed=confirmed))[0] == verdict


def test_nothing_to_judge_from_is_unknown():
    assert scan_quality.judge(None, None, None, False) == ("unknown", [])
    assert scan_quality.judge(None, None, dict(height=float("nan")), False) == ("unknown", [])


def test_warnings_of_the_run_are_collected_once(tmp_path):
    (tmp_path / "capture_check.json").write_text(json.dumps(dict(warn=["dark", "little disk space (8 GB free)"])))
    (tmp_path / "run_warnings.txt").write_text("no mesh\nno mesh\n\n")
    assert scan_quality.quality(str(tmp_path), str(tmp_path))["warnings"] == ["dark", "no mesh"]


def test_damaged_json_is_treated_as_missing(tmp_path):
    (tmp_path / "report.json").write_text('{"align_inl')
    assert scan_quality.quality(str(tmp_path), str(tmp_path))["scale"] == "unknown"


def test_semantic_fallback_labels_everything_other(tmp_path):
    ply = tmp_path / "s.ply"
    ply.write_bytes(b"ply\nformat binary_little_endian 1.0\nelement vertex 5\nproperty float x\nend_header\n" + b"\0" * 20)
    assert semantic_fallback.write(str(ply), str(tmp_path / "o"), "why") == 5
    sem = json.loads((tmp_path / "o" / "semantic.json").read_text())
    assert sem["classes"] == ["other"] and sem["walls"] == [] and sem["layout_warnings"] == ["why"]
    assert np.load(tmp_path / "o" / "labels.npy").tolist() == [0] * 5


def test_semantic_fallback_refuses_a_broken_ply(tmp_path):
    (tmp_path / "s.ply").write_bytes(b"")
    with pytest.raises(ValueError):
        semantic_fallback.write(str(tmp_path / "s.ply"), str(tmp_path / "o"))


@pytest.mark.parametrize("mode", enhance.MODES)
def test_enhance_raises_the_contrast_and_keeps_the_geometry(mode):
    im = np.full((240, 320, 3), 30, np.uint8)
    im[100:140, 100:200] = 34                                   # a faint edge on a dark wall
    out = enhance.enhance(im, mode)
    assert out.shape == im.shape and out.dtype == np.uint8
    g = cv2.cvtColor(out, cv2.COLOR_BGR2GRAY).astype(int)
    assert abs(g[120, 150] - g[120, 60]) > 4


def test_enhance_black_and_white_frames_do_not_crash():
    for v in (0, 255):
        assert enhance.enhance(np.full((64, 64, 3), v, np.uint8), "level_clahe").shape == (64, 64, 3)


def test_enhance_folder_reports_a_missing_image(tmp_path):
    with pytest.raises(FileNotFoundError):
        enhance.enhance_folder(str(tmp_path), str(tmp_path / "o"), ["no.jpg"])
