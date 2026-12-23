"""Security checks of the processing server (D-111, docs/SECURITY.md S1 - S4): the shared upload token, POST /config
only from the PC itself, the dataset-name check on /reprocess and /run-on-pod, and the upload size limit.

No GPU, RunPod account or network is needed: the job starters are recorders and uploads go to a temporary folder."""
import logging

import pytest
from fastapi.testclient import TestClient

import server.main as m
from server.pipeline import Job, JobStatus
from tests.test_server_api import FILES, api, upload  # noqa: F401  (api is a fixture)

TOKEN = "s3cret-token-for-tests"


def with_token(monkeypatch):
    monkeypatch.setenv(m.TOKEN_ENV, TOKEN)


def make_dataset(api, name="scan_001_abcdef123456"):
    d = api.root / "dataset" / name
    d.mkdir(parents=True)
    (d / "dataset.mp4").write_bytes(b"video")
    return d


# ------------------------------------------------------------------ token (S1)
def test_server_stays_open_when_no_token_is_set(api):
    r = upload(api)
    assert r.status_code == 200 and api.started.local


def test_startup_warns_when_the_server_is_open(api, caplog):
    with caplog.at_level(logging.WARNING, logger=m.log.name):
        m._security_notice()
    assert any(m.TOKEN_ENV in rec.message and "OPEN" in rec.message for rec in caplog.records)


def test_startup_does_not_warn_when_a_token_is_set(api, monkeypatch, caplog):
    with_token(monkeypatch)
    with caplog.at_level(logging.WARNING, logger=m.log.name):
        m._security_notice()
    assert not [rec for rec in caplog.records if rec.levelno >= logging.WARNING]


def test_upload_without_the_token_is_refused_and_saves_nothing(api, monkeypatch):
    with_token(monkeypatch)
    r = upload(api)
    assert r.status_code == 401 and m.TOKEN_HEADER in r.json()["detail"]
    assert api.started.local == [] and not (api.root / "dataset").exists()


def test_upload_with_a_wrong_token_is_refused(api, monkeypatch):
    with_token(monkeypatch)
    r = api.client.post("/upload", files=FILES, headers={m.TOKEN_HEADER: TOKEN + "x"})
    assert r.status_code == 401 and api.started.local == []


def test_upload_with_the_right_token_is_accepted(api, monkeypatch):
    with_token(monkeypatch)
    r = api.client.post("/upload", files=FILES, headers={m.TOKEN_HEADER: TOKEN})
    assert r.status_code == 200 and api.started.local[0][0] == r.json()["job_id"]


def test_cancel_reprocess_retry_and_config_need_the_token(api, monkeypatch, tmp_path):
    with_token(monkeypatch)
    make_dataset(api)
    m.jobs["j1"] = Job(job_id="j1", dataset_dir=str(tmp_path), status=JobStatus.FAILED)
    calls = [("/jobs/j1/cancel", {}), ("/retry/j1", {}), ("/reprocess", {"data": {"dataset_name": "scan_001_abcdef123456"}}),
             ("/run-on-pod", {"data": {"dataset_name": "scan_001_abcdef123456", "pod_id": "p"}}),
             ("/config", {"json": {"mode": "dry_run"}})]
    for path, kw in calls:
        assert api.client.post(path, **kw).status_code == 401, path
    assert m.jobs["j1"].status == JobStatus.FAILED and m.jobs["j1"].error is None     # nothing changed
    assert m.processing_config["mode"] == "local" and api.started.local == []

    ok = {m.TOKEN_HEADER: TOKEN}
    assert api.client.post("/jobs/j1/cancel", headers=ok).status_code == 200
    assert api.client.post("/reprocess", data={"dataset_name": "scan_001_abcdef123456"}, headers=ok).status_code == 200
    assert api.client.post("/config", json={"mode": "dry_run"}, headers=ok).status_code == 200


def test_reads_stay_open_with_a_token(api, monkeypatch):
    with_token(monkeypatch)
    for path in ("/health", "/jobs", "/config", "/datasets"):
        assert api.client.get(path).status_code == 200, path


# ------------------------------------------------------------------ /config writes from the PC only (S2)
def test_config_write_from_another_device_is_refused(api):
    remote = TestClient(m.app, client=("192.168.1.50", 40000))
    r = remote.post("/config", json={"mode": "remote", "remote_host": "evil.example", "runpod_api_key": "k"})
    assert r.status_code == 403
    assert m.processing_config["mode"] == "local" and m.processing_config["remote_host"] == ""
    assert m.processing_config["runpod_api_key"] == ""
    assert remote.get("/config").status_code == 200                     # reading stays open (no secrets in it)


def test_config_write_from_ipv6_localhost_is_accepted(api):
    local6 = TestClient(m.app, client=("::1", 40000))
    assert local6.post("/config", json={"mode": "dry_run"}).json()["mode"] == "dry_run"


# ------------------------------------------------------------------ dataset name check (S3)
def test_reprocess_refuses_path_traversal_and_odd_names(api):
    make_dataset(api)
    outside = api.root / "outside"
    outside.mkdir()
    (outside / "dataset.mp4").write_bytes(b"v")
    for bad in ("../outside", "..", "scan_001/../../outside", "/etc", ".hidden", "a\\b", "name with space", ""):
        r = api.client.post("/reprocess", data={"dataset_name": bad})
        assert r.status_code in (400, 422), (bad, r.status_code)
    assert api.started.local == []


def test_reprocess_refuses_a_symlink_out_of_dataset(api):
    (api.root / "dataset").mkdir()
    outside = api.root / "outside"
    outside.mkdir()
    (outside / "dataset.mp4").write_bytes(b"v")
    try:
        (api.root / "dataset" / "scan_002_feedfeedfeed").symlink_to(outside, target_is_directory=True)
    except OSError as e:
        if getattr(e, "winerror", None) != 1314:                # Windows: "a required privilege is not held by the client"
            raise
        pytest.skip("this Windows user may not make symlinks")
    r = api.client.post("/reprocess", data={"dataset_name": "scan_002_feedfeedfeed"})
    assert r.status_code == 400 and api.started.local == []


def test_reprocess_accepts_a_numbered_and_a_hand_copied_folder(api):
    make_dataset(api)
    make_dataset(api, "newRoom")
    for name in ("scan_001_abcdef123456", "newRoom"):
        assert api.client.post("/reprocess", data={"dataset_name": name}).status_code == 200, name
    assert len(api.started.local) == 2


def test_run_on_pod_uses_the_same_name_check(api):
    m.processing_config["runpod_api_key"] = "k"
    r = api.client.post("/run-on-pod", data={"dataset_name": "../x", "pod_id": "p"})
    assert r.status_code == 400


# ------------------------------------------------------------------ upload size limit (S4)
def test_oversized_upload_is_refused_before_it_is_saved(api, monkeypatch):
    monkeypatch.setenv(m.MAX_UPLOAD_ENV, "0.01")                        # ~10 kB
    files = dict(FILES, video=("dataset.mp4", b"x" * 20_000))
    r = upload(api, files=files)
    assert r.status_code == 413 and m.MAX_UPLOAD_ENV in r.json()["detail"]
    assert api.started.local == [] and not (api.root / "dataset").exists()


def test_oversized_chunked_upload_without_length_is_refused(api, monkeypatch):
    monkeypatch.setenv(m.MAX_UPLOAD_ENV, "0.01")

    def body():
        for _ in range(40):
            yield b"y" * 1000

    r = api.client.post("/upload", content=body(),
                        headers={"content-type": "multipart/form-data; boundary=xyz"})
    assert r.status_code == 413
    assert api.started.local == [] and not list((api.root / "dataset").glob("scan_*"))


def test_upload_under_the_limit_is_accepted(api, monkeypatch):
    monkeypatch.setenv(m.MAX_UPLOAD_ENV, "1")
    assert upload(api).status_code == 200


def test_default_limit_and_a_bad_value(monkeypatch):
    monkeypatch.delenv(m.MAX_UPLOAD_ENV, raising=False)
    assert m.max_upload_bytes() == 4096 * 1024 * 1024
    monkeypatch.setenv(m.MAX_UPLOAD_ENV, "lots")
    assert m.max_upload_bytes() == 4096 * 1024 * 1024
