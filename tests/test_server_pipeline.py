"""server/pipeline.py (local processing) and the RunPod command list in server/runpod_client.py.

These are consistency tests: the two copies of the pipeline must stay in sync with each other and with the
scripts they call. If someone renames or deletes a script, or changes one list but not the other, a test fails
here instead of a RunPod job failing an hour into a run."""
import os
import re

import pytest

import server.pipeline as pl
import server.runpod_client as rc

REPO = pl.PROJECT_ROOT


# ------------------------------------------------------------------ local pipeline
def test_local_pipeline_has_six_steps_in_order():
    cmds = pl._build_commands("/data/scan_1")
    assert [step.name for step, _ in cmds] == [s.name for s in pl.STEPS]
    assert len(cmds) == len(pl.STEPS) == 6
    assert [s.name.value for s in pl.STEPS] == ["fallback", "prepare", "sfm_colmap",
                                                "export_nerfstudio", "train", "export_splat"]


def test_every_step_has_a_label_and_a_positive_timeout():
    for step in pl.STEPS:
        assert step.label and step.timeout_sec > 0


def test_iterations_reach_the_training_command():
    cmds = pl._build_commands("/data/scan_1", iterations=1234)
    train = next(cmd for step, cmd in cmds if step.name == pl.StepName.TRAIN)
    assert train[train.index("--max-num-iterations") + 1] == "1234"


def test_default_iterations_is_30000():
    train = next(cmd for step, cmd in pl._build_commands("/d") if step.name == pl.StepName.TRAIN)
    assert train[train.index("--max-num-iterations") + 1] == "30000"


def test_commands_point_at_the_dataset_folder():
    for step, cmd in pl._build_commands("/data/scan_9")[:4]:
        assert any("/data/scan_9" in str(part) or "scan_9" in str(part) for part in cmd), step.name


def test_every_script_the_local_pipeline_runs_exists_in_the_repo():
    for step, cmd in pl._build_commands("/d"):
        for part in cmd:
            if str(part).endswith(".py") and os.path.normpath(REPO) in os.path.normpath(str(part)) \
                    and "nerfstudio-env" not in str(part):
                assert os.path.exists(part), f"{step.name}: {part} is missing"


# ------------------------------------------------------------------ job object
def test_job_to_dict_has_the_fields_the_app_reads():
    job = pl.Job(job_id="j1", dataset_dir="/d")
    d = job.to_dict()
    assert d["job_id"] == "j1" and d["status"] == "queued"
    assert d["total_steps"] == len(pl.STEPS) and d["progress_pct"] == 0 and d["elapsed_sec"] == 0
    assert d["recent_logs"] == []


def test_job_log_keeps_only_the_last_200_lines_and_strips_newlines():
    job = pl.Job(job_id="j", dataset_dir="/d")
    for i in range(250):
        job._append_log(f"line {i}\n")
    assert len(job.log_lines) == 200
    assert job.log_lines[0] == "line 50" and job.log_lines[-1] == "line 249"
    assert len(job.to_dict()["recent_logs"]) == 20


# ------------------------------------------------------------------ RunPod pipeline copy
def test_runpod_pipeline_matches_the_local_pipeline_step_for_step():
    assert len(rc.PIPELINE_COMMANDS) == len(pl.STEPS)
    for (name, _label, timeout, _cmd), step in zip(rc.PIPELINE_COMMANDS, pl.STEPS):
        assert timeout == step.timeout_sec, f"timeout differs for {name}"


def test_runpod_commands_format_with_dataset_and_iterations():
    for _name, _label, _timeout, template in rc.PIPELINE_COMMANDS:
        text = template.format(dataset="/workspace/scan_x", iters=777)        # an unknown placeholder would raise KeyError
        assert "{dataset}" not in text and "{iters}" not in text
        assert "/workspace/scan_x" in text or "{dataset}" not in template      # the dataset path was substituted
    train = next(t for n, _, _, t in rc.PIPELINE_COMMANDS if n == "train")
    assert "--max-num-iterations 777" in train.format(dataset="/d", iters=777)


@pytest.mark.parametrize("template", [t for *_, t in rc.PIPELINE_COMMANDS])
def test_scripts_called_on_the_pod_exist_in_the_repo(template):
    for script in re.findall(r"src/arcore3dgs/(\w+\.py)", template):
        assert os.path.exists(os.path.join(REPO, "src", "arcore3dgs", script)), script


def test_setup_script_installs_what_the_pipeline_needs():
    assert "colmap" in rc.SETUP_SCRIPT and "nerfstudio" in rc.SETUP_SCRIPT


# ---------------------------------------------------------------- BUILDSCAN_PIPELINE=v9 (scripts/run_full.sh)
@pytest.fixture(autouse=True)
def _clean_recipe_env(monkeypatch):
    for k in ("BUILDSCAN_PIPELINE", "BUILDSCAN_RECIPE", "BUILDSCAN_V9_ARGS", "BUILDSCAN_AUTOPUBLISH"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setattr(pl, "other_gpu_run", lambda: False)     # tests never wait for a real run on the PC


def test_default_pipeline_is_v9_and_v3_stays_selectable(monkeypatch):      # D-105
    assert pl.pipeline_recipe() == "v9"
    monkeypatch.setenv("BUILDSCAN_PIPELINE", "v3")
    assert pl.pipeline_recipe() == "v3"


def test_recipe_v9_by_default_auto_on_request_and_bad_names_refused(monkeypatch):
    assert pl.v9_recipe() == "v9" and "--pgsr" in pl.v9_args()
    monkeypatch.setenv("BUILDSCAN_RECIPE", "auto")
    assert pl.v9_recipe() == "auto" and pl.v9_args() == ["--auto"]
    monkeypatch.setenv("BUILDSCAN_RECIPE", "fast")
    with pytest.raises(ValueError):
        pl.v9_recipe()
    monkeypatch.setenv("BUILDSCAN_V9_ARGS", "--init fmvs")      # explicit arguments win over the name
    assert pl.v9_recipe() == "custom" and pl.v9_args() == ["--init", "fmvs"]


def test_each_job_gets_its_own_tag():
    t = pl.new_v9_tag("auto", now=0)
    assert t.startswith("srva") and len(t) == len("srva") + 8
    assert pl.new_v9_tag("v9", now=0)[:4] == "srvv"
    assert pl.new_v9_tag("v9", now=0) != pl.new_v9_tag("v9", now=3600)


def test_v9_command_runs_run_full_with_the_default_recipe(monkeypatch):
    cmd = pl.build_v9_command("/data/scan_7")
    assert cmd[1].endswith(os.path.join("scripts", "run_full.sh")) and os.path.exists(cmd[1])
    assert cmd[2:5] == ["/data/scan_7", pl.V9_TAG, "--"]
    assert cmd[5:7] == ["--sfm_args", "--retrieval 20"]          # one argument with a space, as run_v8 expects
    assert "--pgsr" in cmd


def test_v9_args_can_be_overridden(monkeypatch):
    monkeypatch.setenv("BUILDSCAN_V9_ARGS", "--init fmvs --init_args=--photometric")
    assert pl.build_v9_command("/d")[5:] == ["--init", "fmvs", "--init_args=--photometric"]


@pytest.mark.parametrize("line,stage", [
    ("=== [01:30:42] layout", "layout"),
    ("=== [01:31:00] layout done in 0 min 6 s", "layout"),
    ("== train: C:/x/python.exe geo_splatfacto.py", "train"),
    ("== select: python select_sharp.py", "select"),
    ("=== [01:30:42] run_v8.py: select -> ply", None),
    ("  [gpu 01:32:43] 11% | 1943 / 8192 MiB", None),
    ("=== run_full.sh 2026-11-14 01:30:42  dataset=x", None),
])
def test_v9_stage_lines_are_recognised(line, stage):
    assert pl.v9_stage_of(line) == stage


def test_v9_stages_match_run_full_sh():
    src = open(os.path.join(pl.PROJECT_ROOT, "scripts", "run_full.sh"), encoding="utf-8").read()
    assert "ALL=(" + " ".join(pl.V9_STAGES) + ")" in src
    assert set(pl.V9_LABELS) == set(pl.V9_STAGES)


class _FakeProc:
    def __init__(self, lines, rc):
        self.stdout = iter(lines); self.returncode = rc
    def wait(self):
        return self.returncode
    def kill(self):
        pass


def _run_v9(monkeypatch, tmp_path, lines, rc, all_done=None, web=True, captured=None):
    """Fake run_full.sh: like the real one it writes run_full.log (+ splat, web bundle) under the job's tag."""
    monkeypatch.setattr(pl, "PROJECT_ROOT", str(tmp_path / "repo"))
    def popen(cmd, **k):
        tag = cmd[3]
        out = pl.v9_outputs(cmd[2], tag)
        os.makedirs(out["model_dir"], exist_ok=True)
        done = (rc == 0) if all_done is None else all_done
        with open(out["log"], "w") as f:
            f.writelines(lines + (["=== all done 2026-11-30 12:00:00: model x\n"] if done else []))
        if done:
            open(out["splat"], "wb").write(b"ply")
            if web:
                os.makedirs(out["web_dir"])
        if captured is not None:
            captured.append((cmd, k.get("env", {})))
        return _FakeProc(lines, rc)
    monkeypatch.setattr(pl.subprocess, "Popen", popen)
    ds = tmp_path / "scan_006_abc"; ds.mkdir(parents=True, exist_ok=True)
    job = pl.Job(job_id="j1", dataset_dir=str(ds))
    pl.run_pipeline(job)
    return job


def test_v9_job_follows_the_stages_and_completes(monkeypatch, tmp_path):
    job = _run_v9(monkeypatch, tmp_path, ["== select: x\n", "== train: y\n", "=== [03:00:00] web\n"], 0)
    assert job.status == pl.JobStatus.COMPLETED and job.progress_pct == 100
    assert job.total_steps == len(pl.V9_STAGES) and job.current_step == "web"
    assert job.output_path.endswith("splat.ply") and f"gs_{job.tag}" in job.output_path
    assert job.recipe == "v9" and job.web_bundle == f"scan_006_abc_{job.tag}"
    d = job.to_dict()
    assert d["web_bundle"] == job.web_bundle and d["tag"] == job.tag and d["publish"] is None


def test_v9_job_passes_the_colmap_choice_and_the_auto_recipe(monkeypatch, tmp_path):
    monkeypatch.setenv("BUILDSCAN_RECIPE", "auto")
    monkeypatch.setenv("BUILDSCAN_COLMAP", "/opt/colmap-gpu/colmap")
    seen = []
    job = _run_v9(monkeypatch, tmp_path, ["== select: x\n"], 0, captured=seen)
    cmd, env = seen[0]
    assert cmd[5:] == ["--auto"] and cmd[3] == job.tag and job.tag.startswith("srva")
    assert env["BUILDSCAN_COLMAP"] == "/opt/colmap-gpu/colmap"


def test_v9_job_uses_toolpaths_colmap_when_none_is_set(monkeypatch, tmp_path):
    monkeypatch.delenv("BUILDSCAN_COLMAP", raising=False)
    monkeypatch.setattr(pl.toolpaths, "colmap", lambda: "/from/toolpaths/colmap")
    seen = []
    _run_v9(monkeypatch, tmp_path, ["== select: x\n"], 0, captured=seen)
    assert seen[0][1]["BUILDSCAN_COLMAP"] == "/from/toolpaths/colmap"


def test_v9_job_without_all_done_is_a_failure(monkeypatch, tmp_path):
    job = _run_v9(monkeypatch, tmp_path, ["== select: x\n", "=== [02:00:00] mesh\n"], 0, all_done=False)
    assert job.status == pl.JobStatus.FAILED and "all done" in job.error and "mesh" in job.error


def test_v9_job_with_a_bad_recipe_name_fails_before_starting(monkeypatch, tmp_path):
    monkeypatch.setenv("BUILDSCAN_RECIPE", "turbo")
    def popen(*a, **k):
        raise AssertionError("must not start run_full.sh")
    monkeypatch.setattr(pl.subprocess, "Popen", popen)
    job = pl.Job(job_id="j3", dataset_dir=str(tmp_path)); pl.run_pipeline(job)
    assert job.status == pl.JobStatus.FAILED and "BUILDSCAN_RECIPE" in job.error


def test_a_job_waits_while_another_run_uses_the_gpu(monkeypatch, tmp_path):
    busy = iter([True, True, False])
    monkeypatch.setattr(pl, "other_gpu_run", lambda: next(busy))
    monkeypatch.setattr(pl, "GPU_WAIT_POLL_SEC", 0)
    labels = []
    real_sleep = pl.time.sleep
    def sleep(sec):
        labels.append(job.current_step_label)
        real_sleep(0)
    monkeypatch.setattr(pl.time, "sleep", sleep)
    job = pl.Job(job_id="j4", dataset_dir=str(tmp_path / "scan_006_abc"))
    monkeypatch.setattr(pl, "PROJECT_ROOT", str(tmp_path / "repo"))
    seen = []
    def popen(cmd, **k):
        seen.append(cmd); return _FakeProc([], 1)
    monkeypatch.setattr(pl.subprocess, "Popen", popen)
    pl.run_pipeline(job)
    assert len(labels) == 2 and all("Waiting" in x for x in labels) and len(seen) == 1


class _Done:
    def __init__(self, rc, out):
        self.returncode, self.stdout, self.stderr = rc, out, ""


@pytest.mark.parametrize("rc,out,status", [
    (0, "published scans/umair/scan_006_abc_srvv11301200/\n", "published"),
    (1, "publish_scan: NOT published: x would bring the bucket to 9.61 GB, above the 9.50 GB cap (D-077). ...", "refused"),
    (1, "publish_scan: R2 keys missing in .env", "failed"),
])
def test_autopublish_reports_published_refused_or_failed(monkeypatch, tmp_path, rc, out, status):
    monkeypatch.setenv("BUILDSCAN_AUTOPUBLISH", "1")
    calls = []
    monkeypatch.setattr(pl.subprocess, "run", lambda cmd, **k: calls.append(cmd) or _Done(rc, out))
    job = _run_v9(monkeypatch, tmp_path, ["== select: x\n"], 0)
    assert job.status == pl.JobStatus.COMPLETED            # a refused publish does not fail the processed job
    assert job.publish["status"] == status and len(calls) == 1      # never retried
    assert calls[0][-3:] == ["publish", "scan_006_abc", job.tag]


def test_no_publish_without_the_switch_or_without_a_bundle(monkeypatch, tmp_path):
    calls = []
    monkeypatch.setattr(pl.subprocess, "run", lambda cmd, **k: calls.append(cmd) or _Done(0, ""))
    job = _run_v9(monkeypatch, tmp_path, ["== select: x\n"], 0)
    assert job.publish is None and calls == []
    monkeypatch.setenv("BUILDSCAN_AUTOPUBLISH", "1")
    job = _run_v9(monkeypatch, tmp_path / "b", ["== select: x\n"], 0, web=False)
    assert job.publish["status"] == "failed" and calls == []


def test_v9_job_failure_names_the_stage(monkeypatch, tmp_path):
    job = _run_v9(monkeypatch, tmp_path, ["== select: x\n", "=== [01:00:00] sem2d\n", "Traceback\n"], 1)
    assert job.status == pl.JobStatus.FAILED and "sem2d" in job.error
    assert job.step_index == pl.V9_STAGES.index("sem2d")


def test_windows_uses_git_bash_before_the_one_on_path(monkeypatch):
    monkeypatch.delenv("BUILDSCAN_BASH", raising=False)
    assert all(p.isprintable() and p.endswith("\\Git\\bin\\bash.exe") for p in pl.GIT_BASH)
    monkeypatch.setattr(pl.os, "name", "nt")
    monkeypatch.setattr(pl.os.path, "exists", lambda p: p == pl.GIT_BASH[0])
    monkeypatch.setattr(pl.shutil, "which", lambda n: r"C:\Windows\System32\bash.exe")      # WSL
    assert pl._bash() == pl.GIT_BASH[0]


def test_v9_job_reports_a_missing_bash(monkeypatch, tmp_path):
    def boom(*a, **k):
        raise FileNotFoundError("bash")
    monkeypatch.setattr(pl.subprocess, "Popen", boom)
    job = pl.Job(job_id="j2", dataset_dir=str(tmp_path)); pl.run_pipeline(job)
    assert job.status == pl.JobStatus.FAILED and "not found" in job.error


# ---------------------------------------------------------------- COLMAP choice (D-082)
def test_colmap_prefers_the_gpu_build_where_it_is_installed(monkeypatch, tmp_path):
    tp = pl.toolpaths
    monkeypatch.delenv("BUILDSCAN_COLMAP", raising=False)
    monkeypatch.setattr(tp, "WINDOWS", False)
    monkeypatch.setattr(tp, "MAMBA", str(tmp_path))
    cpu = tmp_path / "envs" / "bs-colmap" / "bin" / "colmap"
    gpu = tmp_path / "envs" / "bs-colmap2" / "bin" / "colmap"
    cpu.parent.mkdir(parents=True); cpu.write_text("")
    assert tp.colmap() == str(cpu)                    # other machines: no bs-colmap2, unchanged
    gpu.parent.mkdir(parents=True); gpu.write_text("")
    assert tp.colmap() == str(gpu)                    # this PC
    monkeypatch.setenv("BUILDSCAN_COLMAP", "/x/colmap")
    assert tp.colmap() == "/x/colmap"                 # an explicit choice always wins
