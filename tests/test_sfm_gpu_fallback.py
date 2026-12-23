"""sfm_colmap.py --stage map: rerun on the CPU when global_mapper runs out of GPU memory (R-109).

R-109: with only ~8 GB of VRAM free, COLMAP's global positioning stops with CUDSS_STATUS_ALLOC_FAILED and writes no
model. sfm_colmap.py then reruns the map step with --GlobalMapper.gp_use_gpu 0 --GlobalMapper.ba_ceres_use_gpu 0.
These tests run the real script against a fake `colmap` that records its calls."""
import json
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SFM = os.path.join(ROOT, "src", "arcore3dgs", "sfm_colmap.py")

FAKE = r'''#!{py}
import json, os, sys
a = sys.argv[1:]
open(os.environ["FAKE_CALLS"], "a").write(json.dumps(a) + "\n")
def val(k):
    return a[a.index(k) + 1] if k in a else None
if a[0] == "global_mapper":
    names = [x.split("=")[0] for x in a if x.startswith("--")]
    if len(names) != len(set(names)):
        print("option specified more than once"); sys.exit(1)
    if os.environ.get("FAKE_FAIL") == "other":
        print("Check failed: something unrelated"); sys.exit(1)
    if val("--GlobalMapper.gp_use_gpu") != "0":
        print("Linear solver fatal error: cudssExecute with CUDSS_PHASE_FACTORIZATION failed "
              "Got error: CUDSS_STATUS_ALLOC_FAILED"); sys.exit(1)
    os.makedirs(os.path.join(val("--output_path"), "0"))
elif a[0] == "model_converter":
    os.makedirs(val("--output_path"), exist_ok=True)
    with open(os.path.join(val("--output_path"), "images.txt"), "w") as f:
        for i in range(3):
            f.write(f"{{i + 1}} 1 0 0 0 0 0 0 1 f{{i}}.jpg\n\n")
'''


@pytest.fixture
def setup(tmp_path):
    work, out = tmp_path / "work", tmp_path / "work_sfm"
    (work / "images").mkdir(parents=True)
    (work / "frames.json").write_text(json.dumps({"frames": [{"name": f"f{i}"} for i in range(3)]}))
    fake = tmp_path / "colmap"
    fake.write_text(FAKE.format(py=sys.executable))
    fake.chmod(0o755)
    if os.name == "nt":                         # Windows starts no script by its first line: a .cmd in front of it
        cmd = tmp_path / "colmap.cmd"
        cmd.write_text(f'@"{sys.executable}" "{fake}" %*\n')
        fake = cmd
    calls = tmp_path / "calls.jsonl"

    def run(*extra, fail=None):
        env = dict(os.environ, FAKE_CALLS=str(calls))
        if fail:
            env["FAKE_FAIL"] = fail
        p = subprocess.run([sys.executable, SFM, "--work", str(work), "--out", str(out), "--colmap", str(fake),
                            "--stage", "map", "--bridge", "0", *extra], env=env, capture_output=True, text=True)
        mapper = [json.loads(line) for line in calls.read_text().splitlines()] if calls.exists() else []
        return p, [c for c in mapper if c[0] == "global_mapper"]
    return run, out


def test_gpu_oom_reruns_on_cpu(setup):
    run, out = setup
    p, maps = run("--mapper_args", "--GlobalMapper.ba_ceres_use_gpu 1 --GlobalMapper.ba_num_iterations 3")
    assert p.returncode == 0, p.stdout + p.stderr
    assert len(maps) == 2
    second = maps[1]
    assert second[second.index("--GlobalMapper.gp_use_gpu") + 1] == "0"
    assert second[second.index("--GlobalMapper.ba_ceres_use_gpu") + 1] == "0"
    assert second.count("--GlobalMapper.ba_ceres_use_gpu") == 1           # the user's value was replaced, not doubled
    assert "--GlobalMapper.ba_num_iterations" in second                     # other extra options are kept
    assert (out / "sparse" / "0").is_dir()
    note = json.loads((out / "gpu_fallback.json").read_text())
    assert "CUDSS_STATUS_ALLOC_FAILED" in note["reason"]
    assert (out / "global_mapper_gpu_failed.log").exists()
    assert "rerunning on the CPU" in p.stdout


def test_other_errors_still_fail(setup):
    run, out = setup
    p, maps = run(fail="other")
    assert p.returncode != 0
    assert len(maps) == 1
    assert not (out / "gpu_fallback.json").exists()


def test_fallback_can_be_switched_off(setup):
    run, out = setup
    p, maps = run("--gpu_fallback", "0")
    assert p.returncode != 0
    assert len(maps) == 1
    assert not (out / "gpu_fallback.json").exists()
