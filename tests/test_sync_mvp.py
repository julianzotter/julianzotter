"""Tests fuer tools/sync_mvp.py. Unit-Tests ohne rclone; E2E nur wenn rclone im PATH."""
import importlib.util
import json
import os
import shutil
import sys
import subprocess
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "sync_mvp", Path(__file__).parent.parent / "tools" / "sync_mvp.py")
sm = importlib.util.module_from_spec(spec)
sys.modules["sync_mvp"] = sm
spec.loader.exec_module(sm)


def mk_env(tmp: Path) -> "sm.Env":
    return sm.Env(tmp / "hub", tmp / "work", "rclone", tmp / "jobs.json", None)


def test_remote_root():
    assert sm.remote_root("gdrive:a/b") == "gdrive:"


def test_cmd_bisync_flags(tmp_path):
    job = sm.Job("g", "bisync", "WORK", "gdrive:x")
    cmd = sm.build_cmd(mk_env(tmp_path), job, "S")
    for f in ("--check-access", "--resilient", "--recover", "--backup-dir1", "--backup-dir2"):
        assert f in cmd
    assert cmd[cmd.index("--max-delete") + 1] == "5"
    assert "--resync" not in cmd and "--resync" in sm.build_cmd(mk_env(tmp_path), job, "S", resync=True)


def test_cmd_sync_is_oneway_with_backup(tmp_path):
    job = sm.Job("d", "sync", "WORK", "dropbox:x")
    cmd = sm.build_cmd(mk_env(tmp_path), job, "S", dry=True)
    assert cmd[1] == "sync" and "--backup-dir" in cmd and "--dry-run" in cmd
    assert cmd[cmd.index("--backup-dir") + 1] == "dropbox:_SYNC_BACKUP/d/S"


def test_only_one_bisync(tmp_path):
    p = tmp_path / "j.json"
    j = {"name": "a", "mode": "bisync", "local": "x", "remote": "r:x"}
    p.write_text(json.dumps({"jobs": [j, {**j, "name": "b"}]}))
    with pytest.raises(ValueError):
        sm.load_jobs(p)


def test_lock_single_instance(tmp_path):
    first = sm.acquire_lock(tmp_path)
    assert first is not None and sm.acquire_lock(tmp_path) is None
    first.unlink()
    assert sm.acquire_lock(tmp_path) is not None


def test_preflight_rejects_sync_layers(tmp_path, monkeypatch):
    env = sm.Env(Path("G:/Meine Ablage/x"), tmp_path, "rclone", tmp_path, None)
    monkeypatch.setenv("NEXUS_INDEX_DB", "C:/Users/x/OneDrive/index.db")
    assert len(sm.preflight_path_checks(env)) >= 2


@pytest.mark.skipif(shutil.which("rclone") is None, reason="rclone fehlt")
def test_e2e_local_remote(tmp_path, monkeypatch):
    conf = tmp_path / "rclone.conf"
    conf.write_text("[tl]\ntype = local\n")
    monkeypatch.setenv("RCLONE_CONFIG", str(conf))
    env = mk_env(tmp_path)
    (env.hub / "WORK").mkdir(parents=True)
    (env.hub / "WORK" / "a.txt").write_text("hub")
    cloud = tmp_path / "cloud"
    cloud.mkdir()
    bi = sm.Job("bi", "bisync", "WORK", f"tl:{cloud}/bi")
    ow = sm.Job("ow", "sync", "WORK", f"tl:{cloud}/ow")
    (env.work / "logs").mkdir(parents=True)
    assert sm.run_job(env, bi, "S0", False, resync=True) is False  # ohne RCLONE_TEST: check-access
    assert sm.cmd_init(env, [bi], False) == 0
    (cloud / "bi" / "b.txt").write_text("cloud")
    assert sm.run_job(env, bi, "S1", False)
    assert (env.hub / "WORK" / "b.txt").read_text() == "cloud"
    assert sm.run_job(env, ow, "S2", False)
    assert (cloud / "ow" / "a.txt").exists()
    # Guard: leerer Hub -> kein sync (kein Loeschen am Ziel)
    for f in (env.hub / "WORK").iterdir():
        f.unlink()
    assert sm.run_job(env, ow, "S3", False) is False
    assert (cloud / "ow" / "a.txt").exists()


def write_jobs(tmp: Path, monkeypatch, *jobs) -> None:
    """Job-Datei + Pflicht-Env fuer main() anlegen."""
    (tmp / "jobs.json").write_text(json.dumps({"jobs": list(jobs)}))
    (tmp / "hub").mkdir()
    for k, v in (("NEXUS_SSOT_ROOT", "hub"), ("NEXUS_WORK_DIR", "work"), ("NEXUS_SYNC_JOBS", "jobs.json")):
        monkeypatch.setenv(k, str(tmp / v))


def test_missing_env_is_exit_2(monkeypatch):
    monkeypatch.delenv("NEXUS_SSOT_ROOT", raising=False)
    with pytest.raises(SystemExit) as e:
        sm.main(["run"])
    assert e.value.code == 2


def test_unknown_job_is_error(tmp_path, monkeypatch):
    write_jobs(tmp_path, monkeypatch, {"name": "a", "mode": "sync", "local": "x", "remote": "r:x"})
    assert sm.main(["run", "--job", "tippfehler"]) == 2


def test_preflight_ignores_disabled_jobs(tmp_path, monkeypatch):
    write_jobs(tmp_path, monkeypatch,
               {"name": "a", "mode": "sync", "local": "x", "remote": "ok:x"},
               {"name": "b", "mode": "sync", "local": "x", "remote": "fehlt:x", "enabled": False})
    monkeypatch.setattr(sm, "preflight_path_checks", lambda env: [])
    monkeypatch.setattr(sm.shutil, "which", lambda _: "rclone")
    monkeypatch.setattr(sm, "run", lambda c: subprocess.CompletedProcess(c, int("fehlt:" in c), "v", ""))
    assert sm.main(["preflight"]) == 0


@pytest.mark.skipif(shutil.which("rclone") is None, reason="rclone fehlt")
def test_e2e_init_dry_run_writes_nothing(tmp_path, monkeypatch):
    conf = tmp_path / "rclone.conf"
    conf.write_text("[tl]\ntype = local\n")
    monkeypatch.setenv("RCLONE_CONFIG", str(conf))
    env = mk_env(tmp_path)
    (env.hub / "WORK").mkdir(parents=True)
    (env.hub / "WORK" / "a.txt").write_text("hub")
    (tmp_path / "cloud").mkdir()
    job = sm.Job("bi", "bisync", "WORK", f"tl:{tmp_path}/cloud")
    assert sm.cmd_init(env, [job], True) == 0
    assert [p.name for p in (env.hub / "WORK").iterdir()] == ["a.txt"]
    assert list((tmp_path / "cloud").iterdir()) == []


@pytest.mark.skipif(shutil.which("rclone") is None, reason="rclone fehlt")
def test_guard_ignores_check_file(tmp_path):
    (tmp_path / "RCLONE_TEST").touch()
    assert not sm.source_nonempty(mk_env(tmp_path), str(tmp_path))
    (tmp_path / "a.txt").touch()
    assert sm.source_nonempty(mk_env(tmp_path), str(tmp_path))
