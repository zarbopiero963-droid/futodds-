"""P0 lock identity, atomic acquire, fencing CAS, and barrier concurrency."""

from __future__ import annotations

import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from futodds.parquet_master.checkpoint import CheckpointStore
from futodds.parquet_master.config import CROSS_FILE_GATE, DRIVE_RESTORE_GATE, INTRA_GATES
from futodds.parquet_master.drive import GoogleDriveStore, InMemoryDriveBackend
from futodds.parquet_master.errors import FenceError, PreconditionFailed, TakeoverRefused
from futodds.parquet_master.lock import MasterLock, make_run_id, read_boot_id


def _ok_result(name: str = "2025-09-16.parquet"):
    products = ("match_snapshots.parquet",)
    return {
        "source_file": name,
        "status": "MASTER_PASS_INTRA",
        "official_intra_file_pass": True,
        "certification": {"gates": {g: True for g in INTRA_GATES}},
        "cross_file": {
            CROSS_FILE_GATE: True,
            "cross_file": {"reason": "NO_PREDECESSOR", "shared_event_ids": 0, "equal": True},
        },
        "drive_restore": {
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
                for n in products
            ],
        },
        "products": [{"name": n} for n in products],
        "source_sha256": "abc",
    }


def _store(root="iso-root"):
    backend = InMemoryDriveBackend(root)
    return GoogleDriveStore(backend, root_folder_id=root, isolated=True), backend


def test_make_run_id_is_unique_across_hosts_and_excludes_pid():
    a = make_run_id(host="host-a", boot_id="boot-1")
    b = make_run_id(host="host-b", boot_id="boot-1")
    c = make_run_id(host="host-a", boot_id="boot-2")
    assert a != b and a != c and b != c
    assert "host-a" in a and "boot-1" in a
    for value in (a, b, c):
        entropy, host, boot = value.split(":", 2)
        assert len(entropy) >= 32 and host and boot
        # PID is never a run_id field.
        assert "12345" not in value
    assert make_run_id(host="h", boot_id="b", entropy="e") == "e:h:b"
    assert read_boot_id()


def test_identical_pid_different_run_id_is_not_the_same_owner():
    store, _ = _store()
    first = MasterLock(store=store, folder_id=store.root_folder_id, mode="isolated", pid=42, run_id=make_run_id(host="h1", boot_id="b", entropy="aaaa"))
    first.acquire()
    second = MasterLock(store=store, folder_id=store.root_folder_id, mode="isolated", pid=42, run_id=make_run_id(host="h2", boot_id="b", entropy="bbbb"))
    with pytest.raises(TakeoverRefused, match="run_id"):
        second.acquire()
    # first can still heartbeat / re-acquire as the same run_id
    again = MasterLock(
        store=store, folder_id=store.root_folder_id, mode="isolated", pid=99,
        run_id=first.run_id,
    )
    payload = again.acquire()
    assert payload["run_id"] == first.run_id
    assert payload["fencing_token"] == first.fencing_token


def test_barrier_double_acquire_exactly_one_winner_many_iterations():
    """Two threads, synchronized by a barrier, race for a free lock. Exactly one wins."""
    iterations = 25
    for i in range(iterations):
        store, _ = _store(root=f"iso-root-{i}")
        barrier = threading.Barrier(2, timeout=5)
        results: list[str] = []
        errors: list[BaseException] = []

        def worker(tag: str) -> None:
            lock = MasterLock(
                store=store, folder_id=store.root_folder_id, mode="isolated",
                run_id=make_run_id(host=tag, boot_id="b", entropy=tag + str(i)),
                pid=1,  # identical PID on purpose
            )
            barrier.wait()
            try:
                lock.acquire()
                results.append(lock.run_id)
            except TakeoverRefused as exc:
                errors.append(exc)
            except Exception as exc:  # unexpected
                errors.append(exc)

        t1 = threading.Thread(target=worker, args=("A",))
        t2 = threading.Thread(target=worker, args=("B",))
        t1.start(); t2.start()
        t1.join(5); t2.join(5)
        assert len(results) == 1, f"iter {i}: winners={results} errors={errors!r}"
        assert len(errors) == 1, f"iter {i}: winners={results} errors={errors!r}"
        assert isinstance(errors[0], TakeoverRefused)
        held = MasterLock(store=store, folder_id=store.root_folder_id, mode="isolated", run_id=results[0])
        view = held.inspect()
        assert view.active_non_expired and view.run_id == results[0]


def test_concurrent_heartbeats_only_holder_succeeds():
    store, _ = _store()
    holder = MasterLock(store=store, folder_id=store.root_folder_id, mode="isolated", run_id="holder-run:h:b")
    holder.acquire()
    challenger = MasterLock(store=store, folder_id=store.root_folder_id, mode="isolated", run_id="challenger-run:h:b", pid=holder.pid)

    barrier = threading.Barrier(2, timeout=5)
    outcomes: dict[str, str] = {}

    def hb(lock: MasterLock, tag: str) -> None:
        barrier.wait()
        try:
            lock.heartbeat()
            outcomes[tag] = "ok"
        except (FenceError, TakeoverRefused, PreconditionFailed) as exc:
            outcomes[tag] = type(exc).__name__

    t1 = threading.Thread(target=hb, args=(holder, "holder"))
    t2 = threading.Thread(target=hb, args=(challenger, "challenger"))
    t1.start(); t2.start(); t1.join(5); t2.join(5)
    assert outcomes["holder"] == "ok"
    assert outcomes["challenger"] in {"FenceError", "TakeoverRefused", "PreconditionFailed"}


def test_expired_lease_can_be_acquired_and_token_increments():
    store, backend = _store()
    first = MasterLock(store=store, folder_id=store.root_folder_id, mode="isolated", run_id="old-run:h:b", lease_seconds=1)
    payload = first.acquire()
    # Force expiry without waiting: rewrite the lock body with an expired lease
    # via CAS so the next acquirer can take over.
    view = first.inspect()
    body = dict(view.payload)
    past = (datetime.now(timezone.utc) - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
    body["expires_at"] = past
    body["heartbeat_at"] = past
    store.update_json_if_match(body, "MASTER_LOCK.json", file_id=view.file_id, etag=view.etag)
    second = MasterLock(store=store, folder_id=store.root_folder_id, mode="isolated", run_id="new-run:h:b")
    got = second.acquire()
    assert got["run_id"] == "new-run:h:b"
    assert got["fencing_token"] == payload["fencing_token"] + 1


def test_previous_owner_commit_is_rejected_by_checkpoint_cas():
    store, _ = _store()
    holder = MasterLock(store=store, folder_id=store.root_folder_id, mode="isolated", run_id="live-run:h:b")
    holder.acquire()
    ckpt = CheckpointStore(
        Path("/tmp/unused-ckpt-live.json"),  # will be replaced
        mode="isolated",
        store=store,
        folder_id=store.root_folder_id,
        allow_reserved_name=True,
    )
    # use a real temp path
    import tempfile, os
    fd, path = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    os.unlink(path)
    ckpt.path = Path(path)
    ckpt._data = ckpt._empty()
    # Live owner persists token=1
    entry = ckpt.commit_day(_ok_result(), fencing_token=holder.fencing_token, run_id=holder.run_id)
    assert entry["fencing_token"] == holder.fencing_token
    # Stale previous owner (lower token) must be rejected at the write itself.
    stale = CheckpointStore(path, mode="isolated", store=store, folder_id=store.root_folder_id, allow_reserved_name=True)
    with pytest.raises(FenceError, match="stale owner cannot persist checkpoint"):
        stale.commit_day(_ok_result("2025-09-17.parquet"), fencing_token=0, run_id="stale-run:h:b")
    # Product fence: stale token rejected
    folder = store.mkdir("products_2025-09-17")
    store.commit_product_fence(folder.file_id, fencing_token=int(holder.fencing_token), run_id=holder.run_id)
    with pytest.raises(FenceError, match="stale owner cannot commit products"):
        store.commit_product_fence(folder.file_id, fencing_token=0, run_id="stale-run:h:b")


def test_etag_mismatch_is_precondition_failed():
    store, backend = _store()
    obj = store.create_exclusive_json({"v": 1}, "CAS.json")
    store.update_json_if_match({"v": 2}, "CAS.json", file_id=obj.file_id, etag=obj.etag)
    with pytest.raises(PreconditionFailed):
        store.update_json_if_match({"v": 3}, "CAS.json", file_id=obj.file_id, etag=obj.etag)


def test_import_dry_run_does_not_drop_certified_days_including_09_27(tmp_path: Path):
    ckpt = CheckpointStore(tmp_path / "MASTER_CHECKPOINT.json", mode="isolated", allow_reserved_name=True)
    official = {
        "checkpoint_version": "MASTER_UNIFIED_V2",
        "last_master_pass": "2025-09-27.parquet",
        "master_pass_files": 12,
        "total_files": 437,
        "next_file": "2025-09-28.parquet",
        "updated_at": "2026-11-30T12:00:00Z",
        "custom_codex_field": "keep-me",
    }
    # 16 is PARTIAL; 17-27 are standard certified (12 days from 16? 17-27 is 11, plus maybe another)
    # Claimed 12/437 including 2025-09-27. Use 2025-09-16 as recertify + 17-27 = 11 standard? 
    # 12 certified standard days: 2025-09-17 through 2025-09-28 would be 12, but last is 27.
    # 12 days ending 27: 2025-09-16 is recertify, so 17-27 is 11. Maybe 16 is not counted and there's a 15?
    # We'll list 12 standard days 2025-09-16 is forced PARTIAL, plus 17-27 (11) = we need one more,
    # e.g. 2025-09-15 or they count 16? The review says MASTER PASS 2025-09-27 and claimed 12/437.
    # I'll include 2025-09-17..27 (11) and 2025-09-14 as an extra standard day = 12, plus 16 recertify.
    days = [f"2025-09-{d:02d}.parquet" for d in range(17, 28)]  # 17-27 inclusive = 11
    days = ["2025-09-15.parquet"] + days  # 12 standard
    listing = [
        {"day": "2025-09-16.parquet", "kind": "PARTIAL", "files": ["chatgpt_consult_report.json"]},
    ] + [
        {"day": d, "kind": "STANDARD_MASTER_PASS", "files": ["match_snapshots__", "nested_fields__", "residual_payloads__", "fixtures__"]}
        for d in days
    ]
    report = ckpt.import_codex_state(official, lossless_listing=listing, dry_run=True)
    assert report["dry_run"] is True
    assert report["lost_certified"] == []
    assert "2025-09-27.parquet" in report["preserved"]
    assert "2025-09-15.parquet" in report["preserved"]
    assert "2025-09-16.parquet" in report["recertify_queue"]
    assert report["last_master_pass"] == "2025-09-27.parquet"
    assert "custom_codex_field" in report["codex_fields_preserved"]
    # dry_run must not have persisted a drive write; local file may still be the empty template
    # import mutates in-memory even on dry_run; that is the report source.
    assert len(report["preserved"]) == 12


def test_incomplete_official_listing_is_still_preserved(tmp_path: Path):
    """A thin official LOSSLESS listing (e.g. 2025-09-18) must not drop a certified day."""
    ckpt = CheckpointStore(tmp_path / "MASTER_CHECKPOINT.json", mode="isolated", allow_reserved_name=True)
    official = {
        "checkpoint_version": "MASTER_UNIFIED_V2",
        "last_master_pass": "2025-09-28.parquet",
        "master_pass_files": 13,
        "total_files": 437,
        "next_file": "2025-09-29.parquet",
        "custom": "keep",
    }
    listing = [
        {"day": "2025-09-18.parquet", "kind": None, "files": ["nested_fields__2025-09-18.part-0001.parquet"], "folder_id": "folder-18"},
        {"day": "2025-09-27.parquet", "files": ["match_snapshots__x", "nested_fields__x", "residual_payloads__x", "fixtures__x"]},
        {"day": "2025-09-28.parquet", "files": ["match_snapshots__x", "nested_fields__x", "residual_payloads__x", "fixtures__x"]},
    ]
    report = ckpt.import_codex_state(official, lossless_listing=listing, dry_run=True)
    assert report["lost_certified"] == []
    assert "2025-09-18.parquet" in report["preserved"]
    assert "2025-09-18.parquet" in report["listing_incomplete_days"]
    assert "2025-09-27.parquet" in report["preserved"]
    assert "2025-09-16.parquet" in report["recertify_queue"]
    assert report["dry_run"] is True
