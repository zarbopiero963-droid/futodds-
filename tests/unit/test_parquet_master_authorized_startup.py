"""Authorized production-path startup: successor_run_id, nonce-before-write, scheduler stop."""

from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from futodds.parquet_master.drive import GoogleDriveStore, InMemoryDriveBackend, LocalDirBackend
from futodds.parquet_master.errors import HandoverError
from futodds.parquet_master.isolated_demo import seed_isolated_authorized_environment
from futodds.parquet_master.lock import MasterLock, inspect_payload
from futodds.parquet_master.runner import ArchiveRunner, RunConfig
from futodds.parquet_master.startup import authorized_startup_required, enforce_authorized_startup
from parquet_master_fixtures import write_daily_parquet

ROOT = Path(__file__).resolve().parents[2]
PYTHON = Path(os.environ.get("FUTODDS_PYTHON") or ROOT / ".venv" / "bin" / "python")
if not PYTHON.exists():
    PYTHON = Path("/workspace/.venv-futodds/bin/python")


def _days(tmp: Path, n: int = 3, rows: int = 2) -> list[Path]:
    out = []
    shared = [11]
    for i in range(n):
        day = f"2025-09-{16+i:02d}"
        events = shared + [20 + i]
        p = write_daily_parquet(tmp / f"{day}.parquet", day=day, event_ids=events, rows_per_event=rows)
        out.append(p)
    return out


def _seed(tmp: Path, *, armed: bool = False, n: int = 3, rows: int = 2):
    backend = InMemoryDriveBackend("iso")
    store = GoogleDriveStore(backend, root_folder_id="iso", isolated=True)
    seeded = seed_isolated_authorized_environment(
        store, "iso", work_dir=tmp / "seed", originals=_days(tmp, n, rows), armed_scheduler=armed
    )
    return store, seeded


def _cfg(store, seeded, work: Path, **extra) -> RunConfig:
    kw = dict(
        store=store,
        work_dir=work,
        originals_folder_id=seeded["originals_folder_id"],
        isolated_root_folder_id=seeded["folder_id"],
        selected_days=seeded["days"],
        import_codex=False,
        workers=4,
        mode="isolated",
        successor_run_id=seeded["successor_run_id"],
        handover_path=seeded["handover_path"],
        resume=True,
    )
    kw.update(extra)
    return RunConfig(**kw)


def test_authorized_startup_required_for_production_and_handover(tmp_path: Path):
    store, seeded = _seed(tmp_path)
    cfg = _cfg(store, seeded, tmp_path / "w")
    assert authorized_startup_required(cfg) is True
    bare = RunConfig(store=store, work_dir=tmp_path / "b", mode="isolated", import_codex=False)
    assert authorized_startup_required(bare) is False
    prod = RunConfig(store=store, work_dir=tmp_path / "p", mode="takeover", authorize_takeover=True, import_codex=False)
    assert authorized_startup_required(prod) is True


def test_refuses_to_invent_run_id_when_handover_required(tmp_path: Path):
    store, seeded = _seed(tmp_path)
    with pytest.raises(HandoverError, match="successor_run_id"):
        ArchiveRunner(_cfg(store, seeded, tmp_path / "w", successor_run_id=None, handover_path=seeded["handover_path"]))


def test_wrong_successor_run_id_refuses_and_does_not_write(tmp_path: Path):
    store, seeded = _seed(tmp_path)
    with pytest.raises(HandoverError, match="not the successor_run_id"):
        ArchiveRunner(_cfg(store, seeded, tmp_path / "w", successor_run_id="not-the-authorized-run-id")).run()
    names = [c.name for c in store.list_folder("iso")]
    assert not any("HANDOVER_CONSUMED__" in n for n in names)
    lock = store.require_unique("MASTER_LOCK.json", "iso")
    assert str(store.read_json(lock.file_id).get("status")).upper() == "RELEASED"


def test_armed_scheduler_refuses_before_nonce_or_lock_write(tmp_path: Path):
    store, seeded = _seed(tmp_path, armed=True)
    with pytest.raises(HandoverError, match="scheduler"):
        ArchiveRunner(_cfg(store, seeded, tmp_path / "w")).run()
    names = [c.name for c in store.list_folder("iso")]
    assert not any("HANDOVER_CONSUMED__" in n for n in names)
    lock = store.require_unique("MASTER_LOCK.json", "iso")
    assert str(store.read_json(lock.file_id).get("status")).upper() == "RELEASED"


def test_skip_scheduler_stop_flag_is_refused_on_authorized_path(tmp_path: Path):
    store, seeded = _seed(tmp_path)
    with pytest.raises(HandoverError, match="no bypass flag"):
        ArchiveRunner(_cfg(store, seeded, tmp_path / "w", skip_scheduler_stop=True)).run()


def test_nonce_receipt_is_written_before_any_lock_write(tmp_path: Path):
    store, seeded = _seed(tmp_path)
    writes: list[str] = []
    orig_upload = store.upload_json
    orig_excl = store.create_exclusive_json
    orig_cas = getattr(store, "update_json_if_match", None)

    def _track(kind, name):
        writes.append(f"{kind}:{name}")

    def upload_json(payload, name, folder_id=None):
        _track("upload_json", name)
        return orig_upload(payload, name, folder_id=folder_id)

    def create_exclusive_json(payload, name, folder_id=None):
        _track("create_exclusive_json", name)
        return orig_excl(payload, name, folder_id=folder_id)

    store.upload_json = upload_json  # type: ignore[method-assign]
    store.create_exclusive_json = create_exclusive_json  # type: ignore[method-assign]
    if orig_cas is not None:
        def update_json_if_match(*a, **k):
            name = k.get("name") or (a[1] if len(a) > 1 else "?")
            _track("update_json_if_match", name)
            return orig_cas(*a, **k)
        store.update_json_if_match = update_json_if_match  # type: ignore[method-assign]

    out = ArchiveRunner(_cfg(store, seeded, tmp_path / "w")).run()
    assert not out["errors"]
    assert out["committed"] == seeded["days"]
    assert out["lock_run_id"] == seeded["successor_run_id"]
    assert out["authorized_startup"]["resumed"] is False
    receipt_idx = next(i for i, w in enumerate(writes) if "HANDOVER_CONSUMED__" in w)
    lock_idx = next(i for i, w in enumerate(writes) if "MASTER_LOCK" in w)
    assert receipt_idx < lock_idx, writes


def test_same_successor_resumes_without_reusing_nonce(tmp_path: Path):
    store, seeded = _seed(tmp_path)
    first = ArchiveRunner(_cfg(store, seeded, tmp_path / "w1", max_files=1, selected_days=seeded["days"])).run()
    assert first["committed"] == [seeded["days"][0]]
    assert first["lock_run_id"] == seeded["successor_run_id"]
    receipts = [c.name for c in store.list_folder("iso") if "HANDOVER_CONSUMED__" in c.name]
    assert len(receipts) == 1
    # Fresh work dir: checkpoint comes from the shared store (Drive hydrate).
    second = ArchiveRunner(_cfg(store, seeded, tmp_path / "w2", selected_days=seeded["days"])).run()
    assert second["authorized_startup"]["resumed"] is True
    assert seeded["days"][0] not in second["committed"]
    assert second["committed"] == seeded["days"][1:]
    assert second["lock_run_id"] == seeded["successor_run_id"]
    receipts2 = [c.name for c in store.list_folder("iso") if "HANDOVER_CONSUMED__" in c.name]
    assert receipts2 == receipts


def test_production_cli_processes_consecutive_days_with_four_workers(tmp_path: Path):
    """End-to-end: the same `python -m futodds.parquet_master run` command used in production."""
    local = tmp_path / "local-store"
    backend = LocalDirBackend(local, root_id="iso-cli")
    store = GoogleDriveStore(backend, root_folder_id="iso-cli", isolated=True)
    seeded = seed_isolated_authorized_environment(
        store, "iso-cli", work_dir=tmp_path / "seed", originals=_days(tmp_path, 3, rows=2)
    )
    work = tmp_path / "cli-work"
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src") + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    env["FUTODDS_ISOLATED_LOCAL_STORE"] = str(local)
    env["FUTODDS_CODEX_HANDOVER_PATH"] = seeded["handover_path"]
    env["FUTODDS_SUCCESSOR_RUN_ID"] = seeded["successor_run_id"]
    started = time.perf_counter()
    proc = subprocess.run(
        [
            str(PYTHON), "-m", "futodds.parquet_master", "run",
            "--work-dir", str(work),
            "--isolated-root-folder-id", "iso-cli",
            "--originals-folder-id", seeded["originals_folder_id"],
            "--handover", seeded["handover_path"],
            "--successor-run-id", seeded["successor_run_id"],
            "--workers", "4",
            "--days", ",".join(seeded["days"]),
            "--resume",
        ],
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    elapsed = time.perf_counter() - started
    assert proc.returncode == 0, proc.stdout + proc.stderr
    # process_one also prints a JSON object per day; the run summary is last.
    blobs = []
    dec = json.JSONDecoder()
    s = proc.stdout
    i = 0
    while i < len(s):
        j = s.find("{", i)
        if j < 0:
            break
        try:
            obj, end = dec.raw_decode(s[j:])
        except json.JSONDecodeError:
            i = j + 1
            continue
        if isinstance(obj, dict):
            blobs.append(obj)
        i = j + end
    payload = next(b for b in reversed(blobs) if "committed" in b)
    assert payload["committed"] == seeded["days"]
    assert payload["lock_run_id"] == seeded["successor_run_id"]
    assert payload["plan"]["workers"] == 4
    assert not payload["errors"]
    # SHA-256 restore evidence is in the hydrated checkpoint commits.
    ckpt = json.loads((work / "MASTER_CHECKPOINT.json").read_text())
    assert len(ckpt.get("committed") or []) == 3
    report = {
        "cli": "python -m futodds.parquet_master run",
        "days": seeded["days"],
        "elapsed_sec": elapsed,
        "files_per_hour": (3 / elapsed * 3600) if elapsed else None,
        "workers": 4,
        "lock_run_id": payload["lock_run_id"],
        "official_codex_written": False,
    }
    (tmp_path / "cli_metrics.json").write_text(json.dumps(report, indent=2))
    assert elapsed > 0


def test_watchdog_restarts_killed_production_cli_and_recovers_checkpoint(tmp_path: Path):
    local = tmp_path / "local-store"
    backend = LocalDirBackend(local, root_id="iso-wd")
    store = GoogleDriveStore(backend, root_folder_id="iso-wd", isolated=True)
    # Slightly larger days so there is a window to SIGKILL the first attempt.
    seeded = seed_isolated_authorized_environment(
        store, "iso-wd", work_dir=tmp_path / "seed", originals=_days(tmp_path, 3, rows=8)
    )
    work = tmp_path / "wd-work"
    work.mkdir()
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src") + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    env["FUTODDS_ISOLATED_LOCAL_STORE"] = str(local)
    env["FUTODDS_WORK_DIR"] = str(work)
    env["FUTODDS_ISOLATED_ROOT_FOLDER_ID"] = "iso-wd"
    env["FUTODDS_WATCHDOG_POLL_SEC"] = "0.2"
    env["FUTODDS_WATCHDOG_MAX_RESTARTS"] = "8"
    cmd = [
        str(ROOT / "scripts" / "parquet_master_autonomous_watchdog.sh"),
        "--work-dir", str(work),
        "--isolated-root-folder-id", "iso-wd",
        "--originals-folder-id", seeded["originals_folder_id"],
        "--handover", seeded["handover_path"],
        "--successor-run-id", seeded["successor_run_id"],
        "--workers", "4",
        "--days", ",".join(seeded["days"]),
        "--resume",
    ]
    wd = subprocess.Popen(cmd, cwd=str(ROOT), env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    runner_pid_file = work / "RUNNER.pid"
    killed = False
    deadline = time.time() + 120
    while time.time() < deadline:
        if runner_pid_file.exists():
            try:
                pid = int(runner_pid_file.read_text().strip())
            except ValueError:
                pid = 0
            if pid and not killed:
                # Let the first file start, then force-kill the production CLI process.
                time.sleep(0.4)
                try:
                    os.kill(pid, signal.SIGKILL)
                    killed = True
                except ProcessLookupError:
                    pass
        if wd.poll() is not None:
            break
        time.sleep(0.1)
    if wd.poll() is None:
        (work / "WATCHDOG.STOP").write_text("stop\n")
        try:
            wd.wait(timeout=30)
        except subprocess.TimeoutExpired:
            wd.kill()
    log = (work / "WATCHDOG.log").read_text() if (work / "WATCHDOG.log").exists() else ""
    assert killed or "starting python" in log
    # After restart the isolated Drive checkpoint must contain every day (hydrate + resume).
    # Re-open the local store ids from disk.
    store2 = GoogleDriveStore(LocalDirBackend(local, root_id="iso-wd"), root_folder_id="iso-wd", isolated=True)
    ckpt_obj = store2.require_unique("MASTER_CHECKPOINT.json", "iso-wd")
    assert ckpt_obj is not None
    ckpt = store2.read_json(ckpt_obj.file_id)
    committed = [e.get("source_file") for e in ckpt.get("committed") or [] if not e.get("preserved")]
    assert set(committed) >= set(seeded["days"]), (committed, log, wd.returncode)
