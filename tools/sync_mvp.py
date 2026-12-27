#!/usr/bin/env python3
"""sync_mvp.py — Phase 1 Datei-Sync (Hub-and-Spoke) mit rclone. stdlib only.

Topologie (Peer-Review 2026-11-23, Urteil MODIFY):
  Hub  = lokaler, NICHT synchronisierter Ordner  (NEXUS_SSOT_ROOT, z. B. D:\\SSOT)
  Spoke "bisync": genau EIN Paar Hub <-> Cloud (rclone bisync)
  Spoke "sync"  : Hub -> Cloud einseitig (Backup, mit --backup-dir und --max-delete)

Unterbefehle:
  preflight   Umgebung/Config/Remotes pruefen, nichts veraendern
  init        RCLONE_TEST anlegen + bisync --resync (einmalig je bisync-Job)
  run         alle aktivierten Jobs nacheinander (Task Scheduler), Heartbeat-Ping
Optionen: --dry-run, --job NAME, --config PFAD

Exit-Codes: 0 ok | 1 Job-Fehler | 2 Config/Preflight | 3 Lauf bereits aktiv

Env: NEXUS_SSOT_ROOT, NEXUS_WORK_DIR, RCLONE_CONFIG, NEXUS_SYNC_JOBS,
     NEXUS_HEARTBEAT_URL (optional, healthchecks.io-kompatibel), NEXUS_INDEX_DB, RCLONE_BIN
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

LOCK_STALE_S = 4 * 3600
CHECK_FILE = "RCLONE_TEST"
MODES = ("bisync", "sync")
# Pfadfragmente, in denen die SQLite-DB / der Hub NICHT liegen duerfen (Sync-Schichten)
FORBIDDEN_FRAGMENTS = ("meine ablage", "my drive", "onedrive", "dropbox", "sharepoint")


@dataclass
class Job:
    name: str
    mode: str
    local: str            # relativ zu NEXUS_SSOT_ROOT
    remote: str           # rclone-Pfad, z. B. gdrive:NEXUS/WORK
    enabled: bool = True
    max_delete: int | None = None
    extra: list[str] = field(default_factory=list)


@dataclass
class Env:
    hub: Path
    work: Path
    rclone: str
    jobs_file: Path
    heartbeat: str | None


def load_env() -> Env:
    """Liest Umgebungsvariablen; bricht mit Exit 2 bei fehlenden Pflichtwerten ab."""
    need = ("NEXUS_SSOT_ROOT", "NEXUS_WORK_DIR", "NEXUS_SYNC_JOBS")
    missing = [k for k in need if not os.environ.get(k)]
    if missing:
        print(f"[config] fehlende Env-Variablen: {', '.join(missing)}", file=sys.stderr)
        raise SystemExit(2)
    return Env(
        hub=Path(os.environ["NEXUS_SSOT_ROOT"]),
        work=Path(os.environ["NEXUS_WORK_DIR"]),
        rclone=os.environ.get("RCLONE_BIN", "rclone"),
        jobs_file=Path(os.environ["NEXUS_SYNC_JOBS"]),
        heartbeat=os.environ.get("NEXUS_HEARTBEAT_URL") or None,
    )


def load_jobs(path: Path) -> list[Job]:
    """Parst und validiert die Job-Liste (Modus, Namen eindeutig, max. 1 bisync)."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    jobs = [Job(**j) for j in raw["jobs"]]
    names = [j.name for j in jobs]
    if len(set(names)) != len(names):
        raise ValueError("Job-Namen nicht eindeutig")
    for j in jobs:
        if j.mode not in MODES:
            raise ValueError(f"{j.name}: mode muss {MODES} sein")
        if ":" not in j.remote:
            raise ValueError(f"{j.name}: remote braucht 'name:pfad'")
    if sum(1 for j in jobs if j.mode == "bisync" and j.enabled) > 1:
        raise ValueError("MVP-Regel: hoechstens EIN aktiver bisync-Job")
    return jobs


def remote_root(remote: str) -> str:
    """'gdrive:a/b' -> 'gdrive:' (Backup-Dir muss auf demselben Remote liegen)."""
    return remote.split(":", 1)[0] + ":"


def common_flags(env: Env, job: Job, stamp: str, dry: bool) -> list[str]:
    """Flags, die fuer alle Modi gelten (Log, Retries, Dry-Run, Job-Extras)."""
    log = env.work / "logs" / f"{stamp}_{job.name}.log"
    flags = ["--log-file", str(log), "--log-level", "INFO",
             "--retries", "3", "--low-level-retries", "10", *job.extra]
    return flags + (["--dry-run"] if dry else [])


def build_cmd(env: Env, job: Job, stamp: str, dry: bool = False,
              resync: bool = False) -> list[str]:
    """Baut die rclone-Kommandozeile fuer einen Job (reine Funktion, testbar)."""
    local = str(env.hub / job.local)
    rbk = f"{remote_root(job.remote)}_SYNC_BACKUP/{job.name}/{stamp}"
    flags = common_flags(env, job, stamp, dry)
    if job.mode == "sync":
        md = job.max_delete if job.max_delete is not None else 50   # Anzahl Dateien
        return [env.rclone, "sync", local, job.remote, "--backup-dir", rbk,
                "--max-delete", str(md), *flags]
    md = job.max_delete if job.max_delete is not None else 5        # Prozent
    lbk = str(env.work / "backup" / job.name / stamp)
    cmd = [env.rclone, "bisync", local, job.remote, "--check-access",
           "--conflict-resolve", "newer", "--conflict-loser", "num",
           "--resilient", "--recover", "--max-lock", "2h", "--max-delete", str(md),
           "--backup-dir1", lbk, "--backup-dir2", rbk, *flags]
    if dry and resync:
        cmd.remove("--check-access")    # RCLONE_TEST existiert beim init-Dry-Run noch nicht
    return cmd + (["--resync"] if resync else [])


def acquire_lock(work: Path) -> Path | None:
    """Single-Instance-Lock (O_EXCL). Alte Locks (> LOCK_STALE_S) werden uebernommen."""
    lock = work / "sync.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    for _ in range(2):
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, f"{os.getpid()} {dt.datetime.now().isoformat()}".encode())
            os.close(fd)
            return lock
        except FileExistsError:
            age = dt.datetime.now().timestamp() - lock.stat().st_mtime
            if age < LOCK_STALE_S:
                return None
            lock.unlink(missing_ok=True)
    return None


def run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    """Fuehrt rclone aus (kein Shell-Aufruf), faengt stdout/stderr ab."""
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")


def source_nonempty(env: Env, path: str) -> bool:
    """Guard gegen ungemounteten/leeren Hub: leere Quelle (RCLONE_TEST zaehlt nicht) -> kein sync."""
    r = run([env.rclone, "lsf", path, "--max-depth", "1", "--exclude", CHECK_FILE])
    return r.returncode == 0 and bool(r.stdout.strip())


def ping(env: Env, suffix: str = "") -> None:
    """Heartbeat (healthchecks.io-Stil); Fehler beim Ping brechen nichts ab."""
    if not env.heartbeat:
        return
    try:
        urllib.request.urlopen(env.heartbeat.rstrip("/") + suffix, timeout=10).close()
    except OSError as exc:
        print(f"[heartbeat] {exc}", file=sys.stderr)


def stamp_now() -> str:
    return dt.datetime.now().strftime("%Y%m%d-%H%M%S")


def run_job(env: Env, job: Job, stamp: str, dry: bool, resync: bool = False) -> bool:
    """Ein Job; Guard -> rclone -> Ergebnis. True = Erfolg."""
    local = str(env.hub / job.local)
    if not source_nonempty(env, local):
        print(f"[{job.name}] ABBRUCH: Hub-Pfad leer/fehlt: {local}", file=sys.stderr)
        return False
    cmd = build_cmd(env, job, stamp, dry, resync)
    r = run(cmd)
    print(f"[{job.name}] {job.mode} exit={r.returncode}")
    if r.returncode:
        print(r.stderr.strip()[-1500:], file=sys.stderr)
    return r.returncode == 0


def cmd_init(env: Env, jobs: list[Job], dry: bool) -> int:
    """RCLONE_TEST auf beiden Seiten + bisync --resync fuer bisync-Jobs."""
    stamp, ok = stamp_now(), True
    (env.work / "logs").mkdir(parents=True, exist_ok=True)
    sim = ["--dry-run"] if dry else []
    for j in (x for x in jobs if x.mode == "bisync" and x.enabled):
        loc, rem = str(env.hub / j.local / CHECK_FILE), f"{j.remote.rstrip('/')}/{CHECK_FILE}"
        # lokal anlegen, dann kopieren: gleiche modtime auf beiden Seiten (sonst Resync-Fehler)
        if run([env.rclone, "touch", loc, *sim]).returncode or \
                (not dry and run([env.rclone, "copyto", loc, rem]).returncode):
            print(f"[{j.name}] RCLONE_TEST konnte nicht angelegt werden", file=sys.stderr)
            ok = False
            continue
        ok &= run_job(env, j, stamp, dry, resync=True)
    return 0 if ok else 1


def cmd_run(env: Env, jobs: list[Job], dry: bool) -> int:
    """Alle aktivierten Jobs; ein Fehler stoppt die anderen nicht."""
    if not jobs:
        print("[config] kein passender Job", file=sys.stderr)
        return 2
    if shutil.which(env.rclone) is None:
        print(f"[config] rclone nicht gefunden: {env.rclone}", file=sys.stderr)
        ping(env, "/fail")
        return 2
    lock = acquire_lock(env.work)
    if lock is None:
        print("[lock] anderer Lauf aktiv", file=sys.stderr)
        return 3
    try:
        (env.work / "logs").mkdir(parents=True, exist_ok=True)
        ping(env, "/start")
        stamp = stamp_now()
        results = [run_job(env, j, stamp, dry) for j in jobs if j.enabled]
        ping(env, "" if all(results) else "/fail")
        return 0 if all(results) else 1
    finally:
        lock.unlink(missing_ok=True)


def preflight_path_checks(env: Env) -> list[str]:
    """Hub/SQLite duerfen nicht in Cloud-Sync-Schichten liegen (G:\\, OneDrive, ...)."""
    errs = []
    for label, p in (("NEXUS_SSOT_ROOT", str(env.hub)),
                     ("NEXUS_INDEX_DB", os.environ.get("NEXUS_INDEX_DB", ""))):
        low = p.lower().replace("/", "\\")
        if p and (low.startswith("g:\\") or any(f in low for f in FORBIDDEN_FRAGMENTS)):
            errs.append(f"{label} liegt in einer Sync-Schicht: {p}")
    if not env.hub.is_dir():
        errs.append(f"Hub existiert nicht: {env.hub}")
    return errs


def cmd_preflight(env: Env, jobs: list[Job]) -> int:
    """Nur lesende Pruefungen; Ausgabe als Checkliste."""
    errs = preflight_path_checks(env)
    if shutil.which(env.rclone) is None:
        errs.append(f"rclone nicht gefunden: {env.rclone}")
    else:
        v = run([env.rclone, "version"]).stdout.splitlines()[:1]
        print("rclone:", v[0] if v else "?")
        for j in (x for x in jobs if x.enabled):
            r = run([env.rclone, "lsd", remote_root(j.remote)])
            print(f"[{j.name}] remote {remote_root(j.remote)} exit={r.returncode}")
            if r.returncode:
                errs.append(f"{j.name}: Remote nicht erreichbar")
    for e in errs:
        print("FEHLER:", e, file=sys.stderr)
    print("PREFLIGHT", "FEHLGESCHLAGEN" if errs else "OK")
    return 2 if errs else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("action", choices=("preflight", "init", "run"))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--job", help="nur diesen Job")
    ap.add_argument("--config", help="Job-Datei (ueberschreibt NEXUS_SYNC_JOBS)")
    args = ap.parse_args(argv)
    env = load_env()
    if args.config:
        env.jobs_file = Path(args.config)
    try:
        jobs = load_jobs(env.jobs_file)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"[config] {exc}", file=sys.stderr)
        return 2
    if args.job:
        jobs = [j for j in jobs if j.name == args.job]
        if not jobs:
            print(f"[config] Job unbekannt: {args.job}", file=sys.stderr)
            return 2
    if args.dry_run:
        env.heartbeat = None            # Dry-Run ist kein Lebenszeichen
    if args.action == "preflight":
        return cmd_preflight(env, jobs)
    if args.action == "init":
        return cmd_init(env, jobs, args.dry_run)
    return cmd_run(env, jobs, args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
