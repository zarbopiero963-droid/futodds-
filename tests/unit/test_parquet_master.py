"""FAST: Parquet MASTER 10-gate engine, lock guard, workers, I/O, resume."""

from __future__ import annotations

import sys
from pathlib import Path as _Path

_UNIT_DIR = _Path(__file__).resolve().parent
if str(_UNIT_DIR) not in sys.path:
    sys.path.insert(0, str(_UNIT_DIR))

import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from futodds.parquet_master import (
    CROSS_FILE_GATE,
    DEFAULT_RESUME_FROM,
    OFFICIAL_INTRA_GATES,
    CheckpointStore,
    MasterLock,
    inspect_lock,
    plan_workers,
    process_one,
    run_cross_file_gate,
    run_intra_file_gates,
    specialized_coverage,
)
from futodds.parquet_master.atomic import atomic_write_json
from futodds.parquet_master.cli import main as cli_main
from futodds.parquet_master.errors import (
    IsolatedModeError,
    RestoreMismatchError,
    TakeoverRefused,
)
from futodds.parquet_master.hashutil import sha256_file
from futodds.parquet_master.io_pipeline import (
    LocalDirStore,
    OverlappedIO,
    upload_and_verify,
    verify_restore,
)
from parquet_master_fixtures import write_daily_parquet


def _codex_lock_payload(*, expired: bool, owner: str = "CODEX_FUTODDS_MASTER") -> dict:
    now = datetime.now(timezone.utc)
    acquired = now - timedelta(hours=3)
    expires = now - timedelta(hours=1) if expired else now + timedelta(hours=2)
    fmt = lambda dt: dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    return {
        "lock_version": "MASTER_UNIFIED_V2",
        "status": "ACTIVE",
        "owner": owner,
        "execution_id": "FUTODDS_MASTER_20250927_TEST",
        "acquired_at": fmt(acquired),
        "expires_at": fmt(expires),
        "target_file": "2025-09-27.parquet",
        "master_pass_files_before": 11,
        "pid": 999999999,
    }


# ---------------------------------------------------------------------------
# 10 official gates + specialized coverage on a synthetic daily file
# ---------------------------------------------------------------------------

def test_all_ten_official_gates_pass_on_synthetic_day(tmp_path: Path):
    source = write_daily_parquet(
        tmp_path / "2025-09-27.parquet",
        day="2025-09-27",
        event_ids=[101, 202],
    )
    work = tmp_path / "work" / "2025-09-27"
    result = process_one(source, work, force=True)
    assert result["status"] == "MASTER_PASS_INTRA"
    assert result["official_intra_file_pass"] is True
    assert result["codex_master_written"] is False
    assert result["originals_modified"] is False
    gates = result["certification"]["gates"]
    for name in OFFICIAL_INTRA_GATES:
        assert gates[name] is True, (name, result["certification"])
    coverage = result["specialized_coverage"]
    for name in (
        "BACK_LAY_ODDS_PASS",
        "OPTA_ITEMS_PASS",
        "PRESSURE_PASS",
        "TIME_WINDOWS_PASS",
        "DYNAMIC_FIELDS_PASS",
    ):
        assert coverage[name] is True, (name, coverage)


def test_cross_file_reconstruction_pass_on_shared_event(tmp_path: Path):
    prev_src = write_daily_parquet(
        tmp_path / "2025-09-26.parquet", day="2025-09-26", event_ids=[101, 303]
    )
    cur_src = write_daily_parquet(
        tmp_path / "2025-09-27.parquet", day="2025-09-27", event_ids=[101, 404]
    )
    prev = process_one(prev_src, tmp_path / "work" / "2025-09-26", force=True)
    cur = process_one(cur_src, tmp_path / "work" / "2025-09-27", force=True)
    assert prev["official_intra_file_pass"] and cur["official_intra_file_pass"]
    from futodds.parquet_master.promote import match_snapshot_paths

    gate = run_cross_file_gate(
        prev_src,
        match_snapshot_paths(tmp_path / "work" / "2025-09-26", "2025-09-26.parquet"),
        cur_src,
        match_snapshot_paths(tmp_path / "work" / "2025-09-27", "2025-09-27.parquet"),
    )
    assert gate[CROSS_FILE_GATE] is True
    assert gate["cross_file"]["shared_event_ids"] > 0


def test_sha256_of_source_and_products_recorded(tmp_path: Path):
    source = write_daily_parquet(
        tmp_path / "2025-09-27.parquet", day="2025-09-27", event_ids=[7]
    )
    result = process_one(source, tmp_path / "work", force=True)
    assert result["source_sha256"] == sha256_file(source)
    assert result["products"]
    for item in result["products"]:
        assert len(item["sha256"]) == 64
        assert item["bytes"] > 0


# ---------------------------------------------------------------------------
# Fail-closed lock guard
# ---------------------------------------------------------------------------

def test_isolated_mode_refuses_to_write_master_lock(tmp_path: Path):
    path = tmp_path / "MASTER_LOCK.json"
    lock = MasterLock(path, mode="isolated")
    with pytest.raises(IsolatedModeError):
        lock.acquire(authorize_takeover=True)
    assert not path.exists()


def test_active_non_expired_codex_lock_is_not_touched_even_with_authorization(tmp_path: Path):
    path = tmp_path / "MASTER_LOCK.json"
    payload = _codex_lock_payload(expired=False)
    atomic_write_json(path, payload)
    before = path.read_bytes()
    lock = MasterLock(path, mode="takeover", holder="GROK_PARQUET_MASTER")
    with pytest.raises(TakeoverRefused, match="active non-expired"):
        lock.acquire(authorize_takeover=True, target_file="2025-09-27.parquet")
    assert path.read_bytes() == before
    view = inspect_lock(path)
    assert view.active_non_expired is True
    assert view.owner == "CODEX_FUTODDS_MASTER"


def test_takeover_without_authorization_is_refused(tmp_path: Path):
    path = tmp_path / "MASTER_LOCK.json"
    # Expired / stale Codex lock still requires an explicit authorize flag.
    atomic_write_json(path, _codex_lock_payload(expired=True))
    before = path.read_bytes()
    lock = MasterLock(path, mode="takeover")
    with pytest.raises(TakeoverRefused, match="authorize-takeover"):
        lock.acquire(authorize_takeover=False)
    assert path.read_bytes() == before


def test_authorized_takeover_of_expired_lock_succeeds(tmp_path: Path):
    path = tmp_path / "MASTER_LOCK.json"
    atomic_write_json(path, _codex_lock_payload(expired=True))
    lock = MasterLock(path, mode="takeover", holder="GROK_PARQUET_MASTER", lease_seconds=60)
    payload = lock.acquire(authorize_takeover=True, target_file="2025-09-27.parquet")
    assert payload["owner"] == "GROK_PARQUET_MASTER"
    assert payload["status"] == "ACTIVE"
    assert payload["target_file"] == "2025-09-27.parquet"
    heart = lock.heartbeat()
    assert heart["expires_at"] >= payload["expires_at"]
    lock.release()
    view = inspect_lock(path)
    assert view.status == "RELEASED"


def test_isolated_lock_with_non_reserved_name_can_be_acquired(tmp_path: Path):
    path = tmp_path / "ISOLATED_LOCK.json"
    lock = MasterLock(path, mode="isolated", holder="GROK_PARQUET_MASTER")
    payload = lock.acquire()
    assert payload["owner"] == "GROK_PARQUET_MASTER"
    lock.release()


# ---------------------------------------------------------------------------
# Adaptive worker scaling under simulated memory pressure
# ---------------------------------------------------------------------------

def test_plan_workers_keeps_four_when_ram_is_comfortable():
    # ~40 MiB sources on a 15.6 GiB-like budget.
    plan = plan_workers(
        [40 * 1024 * 1024] * 5,
        requested=4,
        available_ram=int(15.6 * 1024 ** 3),
    )
    assert plan.workers == 4
    assert plan.reason == "target-fits"


def test_plan_workers_scales_to_two_under_memory_pressure():
    # One large weekend file: 3.5 * 1.8 GiB + overhead ≈ 6.7 GiB per worker.
    # Budget after 1.6 GiB reserve from 15.6 GiB ≈ 14 GiB → 2 workers fit, 4 do not.
    large = int(1.8 * 1024 ** 3)
    plan = plan_workers(
        [large],
        requested=4,
        available_ram=int(15.6 * 1024 ** 3),
    )
    assert plan.workers == 2
    assert plan.reason == "scaled-down-for-ram"


def test_plan_workers_scales_to_one_when_budget_is_tight():
    large = int(2.5 * 1024 ** 3)
    plan = plan_workers(
        [large],
        requested=4,
        available_ram=int(8 * 1024 ** 3),
        reserve_bytes=int(1.6 * 1024 ** 3),
    )
    assert plan.workers == 1
    assert plan.reason == "scaled-down-for-ram"


def test_plan_workers_never_exceeds_four():
    plan = plan_workers([1024], requested=8, available_ram=int(32 * 1024 ** 3))
    assert plan.workers == 4


# ---------------------------------------------------------------------------
# Overlapped I/O + strict chronological commit + SHA-256 restore
# ---------------------------------------------------------------------------

def test_overlapped_io_commits_only_in_calendar_order(tmp_path: Path):
    store = LocalDirStore(tmp_path / "remote")
    ckpt = CheckpointStore(tmp_path / "ISOLATED_CHECKPOINT.json", mode="isolated")
    order = ["2025-09-27.parquet", "2025-09-28.parquet", "2025-09-29.parquet"]

    def ok(name: str) -> dict:
        return {
            "source_file": name,
            "status": "MASTER_PASS_INTRA",
            "official_intra_file_pass": True,
            "source_sha256": "abc",
            "drive_restore": {"DRIVE_RESTORE_PASS": True},
        }

    with OverlappedIO(store, ckpt, tmp_path / "restore") as io:
        # Later days finish first — they must wait.
        io.record_ready(ok("2025-09-29.parquet"))
        io.record_ready(ok("2025-09-28.parquet"))
        first = io.commit_ready_in_order(order)
        assert first["committed"] == []
        assert first["halt"]["source_file"] == "2025-09-27.parquet"
        io.record_ready(ok("2025-09-27.parquet"))
        second = io.commit_ready_in_order(order)
        assert [e["source_file"] for e in second["committed"]] == order
        assert second["halt"] is None
    assert ckpt.committed_files() == order
    assert ckpt.next_resume_file() == "2025-09-30.parquet"


def test_sha256_restore_mismatch_is_fail_closed(tmp_path: Path):
    original = tmp_path / "product.parquet"
    original.write_bytes(b"PAR1-correct-bytes")
    remote = tmp_path / "remote"
    remote.mkdir()
    # Plant a corrupted remote object under the same name the uploader would use.
    (remote / "product.parquet").write_bytes(b"PAR1-CORRUPTED")

    class LyingStore(LocalDirStore):
        def upload(self, local: Path, remote_name: str) -> str:
            # Pretend the upload succeeded but leave the corrupted bytes in place.
            return remote_name

    lying = LyingStore(remote)
    with pytest.raises(RestoreMismatchError, match="SHA-256 restore mismatch"):
        upload_and_verify(lying, original, "product.parquet", tmp_path / "restore")
    # Honest store must pass.
    honest = LocalDirStore(tmp_path / "honest")
    result = upload_and_verify(honest, original, "product.parquet", tmp_path / "restore2")
    assert result["DRIVE_RESTORE_PASS"] is True
    assert result["expected_sha256"] == sha256_file(original)


def test_failed_restore_blocks_later_chronological_commits(tmp_path: Path):
    ckpt = CheckpointStore(tmp_path / "ISOLATED_CHECKPOINT.json", mode="isolated")
    store = LocalDirStore(tmp_path / "remote")
    order = ["2025-09-27.parquet", "2025-09-28.parquet"]
    with OverlappedIO(store, ckpt, tmp_path / "restore") as io:
        io.record_ready({
            "source_file": "2025-09-27.parquet",
            "status": "MASTER_PASS_INTRA",
            "official_intra_file_pass": True,
            "drive_restore": {"DRIVE_RESTORE_PASS": False},
        })
        io.record_ready({
            "source_file": "2025-09-28.parquet",
            "status": "MASTER_PASS_INTRA",
            "official_intra_file_pass": True,
            "drive_restore": {"DRIVE_RESTORE_PASS": True},
        })
        out = io.commit_ready_in_order(order)
    assert out["committed"] == []
    assert out["halt"]["reason"] == "DRIVE_RESTORE_FAIL"
    assert ckpt.committed_files() == []


# ---------------------------------------------------------------------------
# Resume from checkpoint (preserve 11 Codex days, start at 2025-09-27)
# ---------------------------------------------------------------------------

def test_resume_from_checkpoint_starts_at_2025_09_27(tmp_path: Path):
    ckpt = CheckpointStore(tmp_path / "ISOLATED_CHECKPOINT.json", mode="isolated")
    ckpt.seed_codex_history()
    assert ckpt.next_resume_file() == DEFAULT_RESUME_FROM
    assert DEFAULT_RESUME_FROM == "2025-09-27.parquet"
    assert ckpt.data["codex_certified_days_preserved"] == 11
    assert ckpt.should_skip("2025-09-26.parquet") is True
    assert ckpt.should_skip("2025-09-27.parquet") is False
    # Isolated mode cannot write the reserved production name.
    with pytest.raises(IsolatedModeError):
        CheckpointStore(tmp_path / "MASTER_CHECKPOINT.json", mode="isolated").persist()


def test_cli_resume_and_inspect_lock(tmp_path: Path, capsys):
    ckpt = tmp_path / "ISOLATED_CHECKPOINT.json"
    assert cli_main(["resume", "--checkpoint", str(ckpt), "--seed-codex-history"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["resume_from"] == "2025-09-27.parquet"
    assert payload["codex_certified_days_preserved"] == 11

    lock_path = tmp_path / "MASTER_LOCK.json"
    atomic_write_json(lock_path, _codex_lock_payload(expired=True))
    assert cli_main(["inspect-lock", "--lock", str(lock_path)]) == 0
    view = json.loads(capsys.readouterr().out)
    assert view["exists"] is True
    assert view["owner"] == "CODEX_FUTODDS_MASTER"
    assert view["read_only"] is True
