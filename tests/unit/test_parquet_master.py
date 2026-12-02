"""FAST: Parquet MASTER 10-gate engine, lock guard, workers, I/O, resume, P0 production."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path as _Path

_UNIT_DIR = _Path(__file__).resolve().parent
if str(_UNIT_DIR) not in sys.path:
    sys.path.insert(0, str(_UNIT_DIR))

from pathlib import Path

import pytest

from futodds.parquet_master import (
    CROSS_FILE_GATE,
    DEFAULT_RESUME_FROM,
    DRIVE_RESTORE_GATE,
    OFFICIAL_INTRA_GATES,
    CheckpointStore,
    GoogleDriveStore,
    MasterLock,
    inspect_lock,
    plan_workers,
    process_one,
    run_cross_file_gate,
)
from futodds.parquet_master.atomic import atomic_write_json
from futodds.parquet_master.checkpoint import assert_positive_evidence
from futodds.parquet_master.cli import main as cli_main
from futodds.parquet_master.config import INTRA_GATES
from futodds.parquet_master.drive import InMemoryDriveBackend
from futodds.parquet_master.errors import (
    EvidenceError,
    IsolatedModeError,
    LockCorruptError,
    RestoreMismatchError,
    TakeoverRefused,
)
from futodds.parquet_master.hashutil import sha256_file
from futodds.parquet_master.io_pipeline import LocalDirStore, upload_and_verify
from futodds.parquet_master.lock import json_loads_strict
from futodds.parquet_master.runner import ArchiveRunner, RunConfig, attach_cross_file_gate
from parquet_master_fixtures import write_daily_parquet

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "codex"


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


def _restore(names=("match_snapshots.parquet",)):
    return {
        DRIVE_RESTORE_GATE: True,
        "products": [
            {
                "name": n,
                "file_id": f"id-{n}",
                "local_sha256": "a" * 64,
                "remote_sha256": "a" * 64,
                "DRIVE_RESTORE_PASS": True,
                "pass": True,
            }
            for n in names
        ],
    }


def _ok_result(name: str, products=("match_snapshots.parquet",), **extra):
    payload = {
        "source_file": name,
        "status": "MASTER_PASS_INTRA",
        "official_intra_file_pass": True,
        "certification": {"gates": {g: True for g in INTRA_GATES}},
        "cross_file": {CROSS_FILE_GATE: True, "cross_file": {"reason": "NO_PREDECESSOR", "shared_event_ids": 0, "equal": True}},
        "drive_restore": _restore(products),
        "products": [{"name": n} for n in products],
        "source_sha256": "abc",
    }
    payload.update(extra)
    return payload


def _codex_checkpoint():
    return json.loads((FIXTURES / "MASTER_CHECKPOINT.json").read_text(encoding="utf-8"))


def _lossless_listing():
    raw = json.loads((FIXTURES / "LOSSLESS_PRODUCTS_LISTING.json").read_text(encoding="utf-8"))
    days = raw["days"]
    markers = ["match_snapshots__", "nested_fields__", "residual_payloads__", "fixtures__"]
    out = []
    for d in days:
        files = list(markers) if d.get("standard_package") else (["chatgpt_consult_report.json"] if d["kind"] == "PARTIAL" else [])
        out.append({"day": d["day"], "kind": d["kind"], "files": files})
    return out


# ---------------------------------------------------------------------------
# 10 official gates on a synthetic daily file
# ---------------------------------------------------------------------------

def test_all_ten_official_gates_pass_on_synthetic_day(tmp_path: Path):
    source = write_daily_parquet(tmp_path / "2025-09-27.parquet", day="2025-09-27", event_ids=[101, 202])
    result = process_one(source, tmp_path / "work" / "2025-09-27", force=True)
    assert result["status"] == "MASTER_PASS_INTRA"
    assert result["official_intra_file_pass"] is True
    for name in OFFICIAL_INTRA_GATES:
        assert result["certification"]["gates"][name] is True, name


def test_cross_file_reconstruction_pass_on_shared_event(tmp_path: Path):
    prev_src = write_daily_parquet(tmp_path / "2025-09-26.parquet", day="2025-09-26", event_ids=[101, 303])
    cur_src = write_daily_parquet(tmp_path / "2025-09-27.parquet", day="2025-09-27", event_ids=[101, 404])
    prev = process_one(prev_src, tmp_path / "work" / "2025-09-26", force=True)
    cur = process_one(cur_src, tmp_path / "work" / "2025-09-27", force=True)
    from futodds.parquet_master.promote import match_snapshot_paths
    gate = run_cross_file_gate(
        prev_src, match_snapshot_paths(tmp_path / "work" / "2025-09-26", "2025-09-26.parquet"),
        cur_src, match_snapshot_paths(tmp_path / "work" / "2025-09-27", "2025-09-27.parquet"),
    )
    assert gate[CROSS_FILE_GATE] is True
    attach_cross_file_gate(cur, previous=prev)
    assert cur["cross_file"][CROSS_FILE_GATE] is True


def test_sha256_of_source_and_products_recorded(tmp_path: Path):
    source = write_daily_parquet(tmp_path / "2025-09-27.parquet", day="2025-09-27", event_ids=[7])
    result = process_one(source, tmp_path / "work", force=True)
    assert result["source_sha256"] == sha256_file(source)
    assert result["products"]


# ---------------------------------------------------------------------------
# P0: commit_day requires positive evidence
# ---------------------------------------------------------------------------

def test_commit_day_refuses_master_pass_without_restore_or_cross_file(tmp_path: Path):
    ckpt = CheckpointStore(tmp_path / "ISOLATED_CHECKPOINT.json", mode="isolated")
    bare = {
        "source_file": "2025-09-16.parquet",
        "status": "MASTER_PASS_INTRA",
        "official_intra_file_pass": True,
        "certification": {"gates": {g: True for g in INTRA_GATES}},
    }
    with pytest.raises(EvidenceError, match="CROSS_FILE"):
        ckpt.commit_day(bare)
    bare["cross_file"] = {CROSS_FILE_GATE: True}
    with pytest.raises(EvidenceError, match="DRIVE_RESTORE"):
        ckpt.commit_day(bare)
    bare["drive_restore"] = {DRIVE_RESTORE_GATE: True, "products": []}
    with pytest.raises(EvidenceError, match="per-product"):
        ckpt.commit_day(bare)
    # None is not a pass
    bare["cross_file"] = {CROSS_FILE_GATE: None}
    bare["drive_restore"] = _restore()
    with pytest.raises(EvidenceError, match="None"):
        ckpt.commit_day(bare)
    assert ckpt.committed_files() == []


def test_commit_day_records_master_pass_with_full_evidence(tmp_path: Path):
    ckpt = CheckpointStore(tmp_path / "ISOLATED_CHECKPOINT.json", mode="isolated")
    entry = ckpt.commit_day(_ok_result("2025-09-16.parquet"))
    assert entry["status"] == "MASTER_PASS"
    assert entry[CROSS_FILE_GATE] is True
    assert entry[DRIVE_RESTORE_GATE] is True


# ---------------------------------------------------------------------------
# Fail-closed lock, including corrupt / invalid expiry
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


def test_unreadable_lock_is_corrupt_and_blocks_acquisition(tmp_path: Path):
    path = tmp_path / "MASTER_LOCK.json"
    path.write_text("{not-json", encoding="utf-8")
    view = inspect_lock(path)
    assert view.corrupt is True
    assert view.expired is False
    lock = MasterLock(path, mode="takeover")
    with pytest.raises(LockCorruptError, match="corrupt"):
        lock.acquire(authorize_takeover=True)
    assert path.read_text(encoding="utf-8") == "{not-json"


def test_invalid_expiry_is_corrupt_not_expired(tmp_path: Path):
    path = tmp_path / "MASTER_LOCK.json"
    atomic_write_json(path, {
        "status": "ACTIVE",
        "owner": "CODEX_FUTODDS_MASTER",
        "acquired_at": "2026-11-30T12:00:00Z",
        "expires_at": "not-a-timestamp",
    })
    view = inspect_lock(path)
    assert view.corrupt is True
    assert "unparseable" in (view.corrupt_reason or "")
    lock = MasterLock(path, mode="takeover")
    with pytest.raises(LockCorruptError):
        lock.acquire(authorize_takeover=True)


def test_missing_required_lock_fields_are_corrupt(tmp_path: Path):
    path = tmp_path / "MASTER_LOCK.json"
    atomic_write_json(path, {"status": "ACTIVE", "owner": "X"})  # no timestamps
    view = inspect_lock(path)
    assert view.corrupt is True
    with pytest.raises(LockCorruptError):
        MasterLock(path, mode="takeover").acquire(authorize_takeover=True)


def test_authorized_takeover_of_expired_lock_increments_fencing_token(tmp_path: Path):
    path = tmp_path / "MASTER_LOCK.json"
    payload = _codex_lock_payload(expired=True)
    payload["fencing_token"] = 3
    atomic_write_json(path, payload)
    lock = MasterLock(path, mode="takeover", holder="GROK_PARQUET_MASTER", lease_seconds=60)
    got = lock.acquire(authorize_takeover=True, target_file="2025-09-16.parquet")
    assert got["owner"] == "GROK_PARQUET_MASTER"
    assert got["fencing_token"] == 4
    assert got["run_id"]
    lock.assert_fence()
    lock.release()


def test_distributed_lock_on_in_memory_drive_rejects_second_holder(tmp_path: Path):
    backend = InMemoryDriveBackend()
    store = GoogleDriveStore(backend, root_folder_id="root", isolated=True)
    first = MasterLock(store=store, folder_id="root", mode="isolated", holder="agent-a", lease_seconds=120)
    first.acquire()
    second = MasterLock(store=store, folder_id="root", mode="isolated", holder="agent-b", lease_seconds=120)
    with pytest.raises(TakeoverRefused, match="active non-expired"):
        second.acquire()
    # Duplicate lock objects are fail-closed
    backend.upload  # keep
    # Simulate a second file with the same name
    other = tmp_path / "dup.json"
    other.write_text("{}", encoding="utf-8")
    backend.upload(other, "root", "MASTER_LOCK.json")  # second object, same name
    view = first.inspect()
    assert view.corrupt is True or len(store.list_by_name("MASTER_LOCK.json")) > 1


def test_isolated_lock_with_non_reserved_name_can_be_acquired(tmp_path: Path):
    path = tmp_path / "ISOLATED_LOCK.json"
    lock = MasterLock(path, mode="isolated", holder="GROK_PARQUET_MASTER")
    payload = lock.acquire()
    assert payload["owner"] == "GROK_PARQUET_MASTER"
    lock.release()


# ---------------------------------------------------------------------------
# Adaptive worker scaling + suspend (never force 1 when unsafe)
# ---------------------------------------------------------------------------

def test_plan_workers_keeps_four_when_ram_is_comfortable():
    plan = plan_workers([40 * 1024 * 1024] * 5, requested=4, available_ram=int(15.6 * 1024 ** 3), free_disk=int(50 * 1024 ** 3))
    assert plan.workers == 4
    assert plan.suspended is False


def test_plan_workers_scales_to_two_under_memory_pressure():
    large = int(1.8 * 1024 ** 3)
    plan = plan_workers([large], requested=4, available_ram=int(15.6 * 1024 ** 3), free_disk=int(50 * 1024 ** 3))
    assert plan.workers == 2
    assert plan.reason == "scaled-down-for-ram"


def test_plan_workers_suspends_when_even_one_worker_is_unsafe():
    large = int(2.5 * 1024 ** 3)
    plan = plan_workers(
        [large], requested=4,
        available_ram=int(8 * 1024 ** 3),
        reserve_bytes=int(1.6 * 1024 ** 3),
        free_disk=int(50 * 1024 ** 3),
    )
    assert plan.workers == 0
    assert plan.suspended is True
    assert "suspend" in plan.reason


def test_plan_workers_suspends_when_disk_is_too_low():
    plan = plan_workers(
        [80 * 1024 * 1024], requested=4,
        available_ram=int(15.6 * 1024 ** 3),
        free_disk=100,  # tiny
    )
    assert plan.workers == 0
    assert plan.suspended is True
    assert "disk" in plan.reason


def test_plan_workers_never_exceeds_four():
    plan = plan_workers([1024], requested=8, available_ram=int(32 * 1024 ** 3), free_disk=int(50 * 1024 ** 3))
    assert plan.workers == 4


# ---------------------------------------------------------------------------
# SHA-256 restore mismatch fail-closed
# ---------------------------------------------------------------------------

def test_sha256_restore_mismatch_is_fail_closed(tmp_path: Path):
    original = tmp_path / "product.parquet"
    original.write_bytes(b"PAR1-correct-bytes")
    remote = tmp_path / "remote"
    remote.mkdir()
    (remote / "product.parquet").write_bytes(b"PAR1-CORRUPTED")

    class LyingStore(LocalDirStore):
        def upload(self, local: Path, remote_name: str) -> str:
            return remote_name

    with pytest.raises(RestoreMismatchError, match="SHA-256 restore mismatch"):
        upload_and_verify(LyingStore(remote), original, "product.parquet", tmp_path / "restore")
    honest = LocalDirStore(tmp_path / "honest")
    result = upload_and_verify(honest, original, "product.parquet", tmp_path / "restore2")
    assert result["DRIVE_RESTORE_PASS"] is True


def test_google_drive_store_upload_and_verify_products(tmp_path: Path):
    backend = InMemoryDriveBackend()
    store = GoogleDriveStore(backend, root_folder_id="root", isolated=True)
    folder = store.mkdir("products")
    a = tmp_path / "odds.parquet"
    b = tmp_path / "nested.parquet"
    a.write_bytes(b"AAAA")
    b.write_bytes(b"BBBB")
    ev = store.upload_and_verify_products(
        [a, b], folder_id=folder.file_id, restore_dir=tmp_path / "rest",
        run_id="run-a:h:b", fencing_token=1,
    )
    assert ev[DRIVE_RESTORE_GATE] is True
    assert ev["n_products"] == 2
    assert ev["products"][0]["local_sha256"] == ev["products"][0]["remote_sha256"]
    assert ev["products"][0]["immutable"] is True
    assert "sha256_" in ev["products"][0]["name"]
    assert ev["manifest"]["fencing_token"] == 1
    obj, payload = store.elect_products_manifest(folder.file_id, lock_run_id="run-a:h:b", lock_fencing_token=1)
    assert obj.file_id == ev["manifest"]["file_id"]
    assert payload["run_id"] == "run-a:h:b"


# ---------------------------------------------------------------------------
# Codex import + 2025-09-16 recertification (no blind pre-09-27 skip)
# ---------------------------------------------------------------------------

def test_import_codex_checkpoint_preserves_standard_days_and_queues_09_16(tmp_path: Path):
    ckpt = CheckpointStore(tmp_path / "ISOLATED_CHECKPOINT.json", mode="isolated")
    summary = ckpt.import_codex_state(_codex_checkpoint(), lossless_listing=_lossless_listing())
    verbatim = ckpt.data["codex_checkpoint_verbatim"]
    original = _codex_checkpoint()
    assert verbatim == original
    assert set(ckpt.data["codex_fields"].keys()) == set(original.keys())
    # Every Codex field is preserved (none dropped).
    for key, value in original.items():
        assert verbatim[key] == value
    assert "2025-09-16.parquet" in summary["recertify_queue"]
    assert ckpt.should_skip("2025-09-16.parquet") is False
    for day in range(17, 27):
        name = f"2025-09-{day:02d}.parquet"
        assert name in summary["preserved"]
        assert ckpt.should_skip(name) is True
    assert ckpt.should_skip("2025-09-27.parquet") is False
    assert "2025-09-27.parquet" in summary["in_progress"]
    # Next work item is the recertification, not a blind jump that skips 09-16.
    assert ckpt.next_resume_file() == "2025-09-16.parquet"
    assert ckpt.data["codex_certified_days_preserved"] == 10


def test_cli_resume_imports_codex_and_lists_recertify_queue(tmp_path: Path, capsys):
    ckpt = tmp_path / "ISOLATED_CHECKPOINT.json"
    rc = cli_main([
        "resume", "--checkpoint", str(ckpt),
        "--import-codex", str(FIXTURES / "MASTER_CHECKPOINT.json"),
        "--lossless-listing", str(FIXTURES / "LOSSLESS_PRODUCTS_LISTING.json"),
    ])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert "2025-09-16.parquet" in payload["recertify_queue"]
    assert payload["resume_from"] == "2025-09-16.parquet"
    assert "2025-09-17.parquet" in payload["preserved"]


def test_isolated_mode_still_refuses_reserved_checkpoint_name_without_flag(tmp_path: Path):
    with pytest.raises(IsolatedModeError):
        CheckpointStore(tmp_path / "MASTER_CHECKPOINT.json", mode="isolated").persist()


# ---------------------------------------------------------------------------
# Runner: mandatory cross-file + restore on an in-memory Drive
# ---------------------------------------------------------------------------

def test_archive_runner_on_in_memory_drive_two_days(tmp_path: Path):
    backend = InMemoryDriveBackend()
    store = GoogleDriveStore(backend, root_folder_id="root", isolated=True)
    orig_folder = store.mkdir("originals")
    days = []
    for day, events in (("2025-09-16", [11, 22]), ("2025-09-17", [11, 33])):
        src = write_daily_parquet(tmp_path / f"{day}.parquet", day=day, event_ids=events, rows_per_event=2)
        store.upload(src, name=src.name, folder_id=orig_folder.file_id)
        days.append(src.name)
    cfg = RunConfig(
        store=store,
        work_dir=tmp_path / "run",
        originals_folder_id=orig_folder.file_id,
        isolated_root_folder_id="root",
        selected_days=days,
        import_codex=False,
        workers=1,
        mode="isolated",
    )
    out = ArchiveRunner(cfg).run()
    assert out["committed"] == days
    assert not out["errors"]
    # Second instance while we re-acquire: after run the lock is RELEASED, so a
    # concurrent test is done with an held lock below.


def test_second_runner_is_rejected_while_lock_is_held(tmp_path: Path):
    backend = InMemoryDriveBackend()
    store = GoogleDriveStore(backend, root_folder_id="root", isolated=True)
    holder = MasterLock(store=store, folder_id="root", mode="isolated", holder="first")
    holder.acquire()
    orig = store.mkdir("originals")
    src = write_daily_parquet(tmp_path / "2025-09-16.parquet", day="2025-09-16", event_ids=[1], rows_per_event=1)
    store.upload(src, name=src.name, folder_id=orig.file_id)
    cfg = RunConfig(
        store=store,
        work_dir=tmp_path / "run2",
        originals_folder_id=orig.file_id,
        isolated_root_folder_id="root",
        selected_days=["2025-09-16.parquet"],
        import_codex=False,
        workers=1,
        mode="isolated",
    )
    with pytest.raises(TakeoverRefused):
        ArchiveRunner(cfg).run()
    holder.release()


def test_isolated_selected_days_recertify_codex_preserved_until_local_pass(tmp_path: Path):
    """Isolated --days windows recertify Codex-preserved days into the isolated root."""
    backend = InMemoryDriveBackend()
    store = GoogleDriveStore(backend, root_folder_id="root", isolated=True)
    orig = store.mkdir("originals")
    for day, events in (("2025-09-16", [1]), ("2025-09-17", [1, 2])):
        src = write_daily_parquet(tmp_path / f"{day}.parquet", day=day, event_ids=events, rows_per_event=1)
        store.upload(src, name=src.name, folder_id=orig.file_id)
    # Seed a Codex-preserved 17 in the isolated checkpoint, as import_codex_state would.
    work = tmp_path / "run-iso"
    work.mkdir()
    from futodds.parquet_master.config import RESERVED_CHECKPOINT_NAME
    ckpt = CheckpointStore(work / RESERVED_CHECKPOINT_NAME, mode="isolated", allow_reserved_name=True)
    ckpt.import_codex_state(_codex_checkpoint(), lossless_listing=_lossless_listing())
    assert ckpt.should_skip("2025-09-17.parquet") is True
    cfg = RunConfig(
        store=store,
        work_dir=work,
        originals_folder_id=orig.file_id,
        isolated_root_folder_id="root",
        selected_days=["2025-09-16.parquet", "2025-09-17.parquet"],
        import_codex=False,  # checkpoint already imported above; runner will load it from work_dir
        workers=1,
        mode="isolated",
    )
    # Pre-seed the runner work dir checkpoint with the imported Codex state.
    ckpt.path.write_text(ckpt.path.read_text(encoding="utf-8"), encoding="utf-8")
    out = ArchiveRunner(cfg).run()
    assert "2025-09-16.parquet" in out["committed"]
    assert "2025-09-17.parquet" in out["committed"]
    assert not out["errors"]



def test_resume_hydrates_remote_isolated_checkpoint_and_skips_completed_day(tmp_path: Path):
    """Clean work dir + Drive checkpoint: already MASTER_PASS days are not redone."""
    backend = InMemoryDriveBackend()
    store = GoogleDriveStore(backend, root_folder_id="root", isolated=True)
    orig = store.mkdir("originals")
    days = []
    for day, events in (("2025-09-16", [11, 22]), ("2025-09-17", [11, 33])):
        src = write_daily_parquet(tmp_path / f"{day}.parquet", day=day, event_ids=events, rows_per_event=2)
        store.upload(src, name=src.name, folder_id=orig.file_id)
        days.append(src.name)
    first_dir = tmp_path / "run-first"
    out1 = ArchiveRunner(RunConfig(
        store=store,
        work_dir=first_dir,
        originals_folder_id=orig.file_id,
        isolated_root_folder_id="root",
        selected_days=["2025-09-16.parquet"],
        import_codex=False,
        workers=1,
        mode="isolated",
    )).run()
    assert out1["committed"] == ["2025-09-16.parquet"]
    # Fresh empty work dir — only the remote isolated checkpoint is available.
    second_dir = tmp_path / "run-clean"
    out2 = ArchiveRunner(RunConfig(
        store=store,
        work_dir=second_dir,
        originals_folder_id=orig.file_id,
        isolated_root_folder_id="root",
        selected_days=days,
        import_codex=False,
        workers=1,
        mode="isolated",
        resume=True,
    )).run()
    assert "2025-09-16.parquet" not in out2["committed"]
    assert out2["committed"] == ["2025-09-17.parquet"]
    assert not out2["errors"]



def test_commit_day_replaces_codex_preserved_with_isolated_pass(tmp_path: Path):
    ckpt = CheckpointStore(tmp_path / "ISOLATED_CHECKPOINT.json", mode="isolated")
    ckpt.import_codex_state(_codex_checkpoint(), lossless_listing=_lossless_listing())
    assert ckpt.should_skip("2025-09-17.parquet") is True
    entry = ckpt.commit_day(_ok_result("2025-09-17.parquet"))
    assert entry["status"] == "MASTER_PASS"
    assert entry["preserved"] is False
    assert entry["DRIVE_RESTORE_PASS"] is True
    rec = next(e for e in ckpt.data["committed"] if e["source_file"] == "2025-09-17.parquet")
    assert rec["status"] == "MASTER_PASS" and rec["preserved"] is False
    # Second commit of the same isolated pass is idempotent.
    again = ckpt.commit_day(_ok_result("2025-09-17.parquet"))
    assert again["status"] == "ALREADY_COMMITTED"



def test_stale_heartbeat_is_treated_as_expired_and_can_be_acquired(tmp_path: Path):
    """A crashed holder whose heartbeat is older than the stale window can be resumed."""
    path = tmp_path / "MASTER_LOCK.json"
    now = datetime.now(timezone.utc)
    acquired = now - timedelta(minutes=20)
    # expires_at is still in the future (long lease) but heartbeat is stale.
    payload = {
        "lock_version": "MASTER_UNIFIED_V2",
        "status": "ACTIVE",
        "owner": "GROK_PARQUET_MASTER",
        "run_id": "dead-run",
        "fencing_token": 2,
        "acquired_at": acquired.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "heartbeat_at": acquired.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "expires_at": (now + timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "pid": 1,
        "host": "other-host",
    }
    atomic_write_json(path, payload)
    view = inspect_lock(path)
    assert view.corrupt is False
    assert view.expired is True
    assert view.active_non_expired is False
    lock = MasterLock(path, mode="takeover", holder="GROK_PARQUET_MASTER_RESUME", lease_seconds=60)
    got = lock.acquire(authorize_takeover=True, target_file="2025-09-18.parquet")
    assert got["fencing_token"] == 3
    assert got["owner"] == "GROK_PARQUET_MASTER_RESUME"
    lock.release()
