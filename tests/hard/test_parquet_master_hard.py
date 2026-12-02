"""HARD: extended Parquet MASTER certification, memory pressure, and restore."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

_UNIT_DIR = Path(__file__).resolve().parents[1] / "unit"
if str(_UNIT_DIR) not in sys.path:
    sys.path.insert(0, str(_UNIT_DIR))

from parquet_master_fixtures import write_daily_parquet

from futodds.parquet_master import (
    CROSS_FILE_GATE,
    DRIVE_RESTORE_GATE,
    OFFICIAL_GATES,
    OFFICIAL_INTRA_GATES,
    CheckpointStore,
    process_one,
    run_cross_file_gate,
)
from futodds.parquet_master.errors import RestoreMismatchError, TakeoverRefused
from futodds.parquet_master.hashutil import sha256_file
from futodds.parquet_master.io_pipeline import LocalDirStore, OverlappedIO, upload_and_verify, verify_restore
from futodds.parquet_master.lock import MasterLock
from futodds.parquet_master.atomic import atomic_write_json
from futodds.parquet_master.promote import chronological_commit, match_snapshot_paths
from futodds.parquet_master.runner import no_predecessor_cross_file
from futodds.parquet_master.workers import plan_workers


pytestmark = pytest.mark.hard

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "codex"


def _codex_docs():
    checkpoint = json.loads((FIXTURES / "MASTER_CHECKPOINT.json").read_text(encoding="utf-8"))
    raw = json.loads((FIXTURES / "LOSSLESS_PRODUCTS_LISTING.json").read_text(encoding="utf-8"))
    days = raw["days"]
    markers = ["match_snapshots__", "nested_fields__", "residual_payloads__", "fixtures__"]
    listing = []
    for d in days:
        files = list(markers) if d.get("standard_package") else (["chatgpt_consult_report.json"] if d["kind"] == "PARTIAL" else [])
        listing.append({"day": d["day"], "kind": d["kind"], "files": files})
    return checkpoint, listing


def test_hard_all_official_gates_named_and_pass(tmp_path: Path):
    """End-to-end: two days, all 10 official gates, specialized checks, SHA products."""
    assert OFFICIAL_GATES == OFFICIAL_INTRA_GATES + (CROSS_FILE_GATE,)
    days = []
    for day, events in (("2025-09-27", [11, 22]), ("2025-09-28", [11, 33])):
        src = write_daily_parquet(tmp_path / f"{day}.parquet", day=day, event_ids=events, rows_per_event=5)
        res = process_one(src, tmp_path / "work" / day, force=True)
        assert res["status"] == "MASTER_PASS_INTRA"
        for g in OFFICIAL_INTRA_GATES:
            assert res["certification"]["gates"][g] is True
        days.append((src, res, day))

    gate = run_cross_file_gate(
        days[0][0],
        match_snapshot_paths(tmp_path / "work" / days[0][2], days[0][0].name),
        days[1][0],
        match_snapshot_paths(tmp_path / "work" / days[1][2], days[1][0].name),
    )
    assert gate[CROSS_FILE_GATE] is True

    # Chronological promotion of both intra-PASS days.
    state = tmp_path / "ISOLATED_STATE.json"
    promo = chronological_commit([days[0][1], days[1][1]], state)
    assert promo["blocked"] == []
    assert [c["source_file"] for c in promo["committed"]] == [
        "2025-09-27.parquet",
        "2025-09-28.parquet",
    ]


def test_hard_fail_closed_lock_guard_refuses_live_codex_lock(tmp_path: Path):
    path = tmp_path / "MASTER_LOCK.json"
    now = datetime.now(timezone.utc)
    atomic_write_json(
        path,
        {
            "lock_version": "MASTER_UNIFIED_V2",
            "status": "ACTIVE",
            "owner": "CODEX_FUTODDS_MASTER",
            "acquired_at": (now - timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "expires_at": (now + timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "target_file": "2025-09-27.parquet",
        },
    )
    digest = sha256_file(path)
    lock = MasterLock(path, mode="takeover")
    with pytest.raises(TakeoverRefused):
        lock.acquire(authorize_takeover=True)
    assert sha256_file(path) == digest


def test_hard_adaptive_scaling_ladder_under_simulated_pressure():
    host = int(15.6 * 1024 ** 3)
    disk = int(50 * 1024 ** 3)
    comfortable = plan_workers([20 * 1024 * 1024] * 8, requested=4, available_ram=host, free_disk=disk)
    mid = plan_workers([int(1.8 * 1024 ** 3)], requested=4, available_ram=host, free_disk=disk)
    tight = plan_workers(
        [int(3.0 * 1024 ** 3)],
        requested=4,
        available_ram=int(10 * 1024 ** 3),
        reserve_bytes=int(1.6 * 1024 ** 3),
        free_disk=disk,
    )
    # Tight RAM no longer forces a single unsafe worker — it suspends (0).
    assert (comfortable.workers, mid.workers, tight.workers) == (4, 2, 0)
    assert tight.suspended is True


def test_hard_overlapped_io_and_resume_from_checkpoint(tmp_path: Path):
    ckpt = CheckpointStore(tmp_path / "ISOLATED_CHECKPOINT.json", mode="isolated")
    checkpoint, listing = _codex_docs()
    summary = ckpt.import_codex_state(checkpoint, lossless_listing=listing)
    # 2025-09-16 is queued for recertification; certified 17-26 are preserved;
    # 2025-09-27 is IN_PROGRESS and must not be skipped as MASTER_PASS.
    assert "2025-09-16.parquet" in summary["recertify_queue"]
    assert ckpt.should_skip("2025-09-16.parquet") is False
    assert ckpt.next_resume_file() == "2025-09-16.parquet"
    assert "2025-09-27.parquet" in (summary.get("in_progress") or [])
    assert ckpt.should_skip("2025-09-27.parquet") is False
    for day in range(17, 27):
        assert ckpt.should_skip(f"2025-09-{day:02d}.parquet") is True

    store = LocalDirStore(tmp_path / "remote")
    src = write_daily_parquet(
        tmp_path / "2025-09-27.parquet", day="2025-09-27", event_ids=[101], rows_per_event=4
    )
    result = process_one(src, tmp_path / "work" / "2025-09-27", force=True)
    assert result["official_intra_file_pass"]
    items = []
    for pmeta in result["products"]:
        product = Path(result["work_dir"]) / "warehouse" / "normalized" / pmeta["name"]
        ev = upload_and_verify(store, product, product.name, tmp_path / "restore")
        items.append(ev["products"][0])
    result["drive_restore"] = {DRIVE_RESTORE_GATE: True, "products": items}
    result["cross_file"] = no_predecessor_cross_file()
    assert result["drive_restore"][DRIVE_RESTORE_GATE] is True

    with OverlappedIO(store, ckpt, tmp_path / "restore2") as io:
        io.record_ready(result)
        out = io.commit_ready_in_order(["2025-09-27.parquet", "2025-09-28.parquet"])
    assert out["committed"][0]["source_file"] == "2025-09-27.parquet"
    assert out["halt"]["source_file"] == "2025-09-28.parquet"
    # 2025-09-16 remains on the recertify queue, so resume does not jump over it
    # even after a later day has been newly certified.
    assert "2025-09-16.parquet" in ckpt.recertify_queue()
    assert ckpt.next_resume_file() == "2025-09-16.parquet"

    # Mutating the already-uploaded remote object must fail closed on restore.
    first_name = result["products"][0]["name"]
    product = Path(result["work_dir"]) / "warehouse" / "normalized" / first_name
    corrupted = tmp_path / "remote" / first_name
    corrupted.write_bytes(corrupted.read_bytes() + b"x")
    restored = tmp_path / "restore-bad" / first_name
    store.download(first_name, restored)
    with pytest.raises(RestoreMismatchError):
        verify_restore(product, restored)
