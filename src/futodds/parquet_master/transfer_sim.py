"""Isolated single-writer transfer simulation (fake Codex writer).

Never writes official Codex folders. Used by unit tests and
scripts/run_isolated_handover_transfer_sim.py.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from futodds.parquet_master.config import CODEX_RESERVED_FOLDER_IDS
from futodds.parquet_master.errors import HandoverError, IsolatedModeError
from futodds.parquet_master.handover import (
    ConsumedNonceLedger,
    HANDOVER_SCHEMA_V1,
    build_integrity_checksums,
    consume_handover,
    fetch_live_lock_and_checkpoint,
    issue_handover_record,
    load_isolated_authorized_objects,
    pin_isolated_authorized_objects,
    verify_handover,
    verify_handover_live,
)
from futodds.parquet_master.lock import MasterLock
from futodds.parquet_master.manifest import content_addressed_name, sanitize_run_id
from futodds.parquet_master.scheduler_stop import (
    publish_scheduler_status,
    scheduler_payload,
    verify_writer_scheduler_stopped,
)


def _utc(dt: datetime | None = None) -> str:
    return (dt or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")


def run_isolated_transfer_simulation(
    store: Any,
    work_dir: Path,
    *,
    ledger: ConsumedNonceLedger,
    successor_run_id: str = "successor:iso:sim",
    other_run_id: str = "other-successor:iso:sim",
    codex_run_id: str = "fake-codex:iso:sim",
    armed_scheduler: bool = False,
) -> dict[str, Any]:
    """Complete operational transfer against an isolated store (fake Codex).

    The successor makes a new certified commit, then a controlled rollback
    is performed *after* that commit. Previous and new results must both
    remain. Official Codex folders are never written.
    """
    if getattr(store, "root_folder_id", None) in CODEX_RESERVED_FOLDER_IDS:
        raise IsolatedModeError("transfer simulation refuses official Codex reserved folders")
    if not getattr(store, "isolated", True):
        raise IsolatedModeError("transfer simulation must run with isolated=True")

    work_dir = Path(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)
    evidence: dict[str, Any] = {
        "official_codex_written": False,
        "isolated": True,
        "steps": {},
    }

    folder = store.mkdir("FAKE_CODEX_CHECKPOINTS")
    products = store.mkdir("FAKE_CODEX_PRODUCTS")
    receipts = store.mkdir("HANDOVER_RECEIPTS")
    evidence["folders"] = {
        "checkpoints": folder.file_id,
        "products": products.file_id,
        "receipts": receipts.file_id,
    }

    # Fake Codex scheduler starts ARMED, then must be DISABLED before handover.
    publish_scheduler_status(
        store, folder.file_id,
        scheduler_payload(writer_run_id=codex_run_id, status="ARMED", updated_at=_utc(), trigger_armed=True),
    )
    fake = MasterLock(
        store=store, folder_id=folder.file_id, mode="isolated",
        run_id=codex_run_id, ticket_settle_sec=0.0, ticket_list_attempts=2,
    )
    fake.acquire()
    src = work_dir / "codex-day.parquet"
    src.write_bytes(b"FAKE-CODEX-CERTIFIED-PRODUCT")
    ev = store.upload_and_verify_products(
        [src], folder_id=products.file_id, restore_dir=work_dir / "restore-codex",
        run_id=codex_run_id, fencing_token=1,
    )
    ckpt_payload = {
        "schema": "PARQUET_MASTER_CHECKPOINT_V1",
        "last_master_pass": "isolated-codex-day.parquet",
        "master_pass_files": 1,
        "fencing_token": 1,
        "run_id": codex_run_id,
        "products": ev["products"],
        "manifest_file_id": ev["manifest"]["file_id"],
        "isolated_fake_codex": True,
    }
    ckpt_obj = store.upload_json(ckpt_payload, "MASTER_CHECKPOINT.json", folder_id=folder.file_id)

    if armed_scheduler:
        try:
            verify_writer_scheduler_stopped(store, folder.file_id, writer_run_id=codex_run_id)
            raise AssertionError("armed scheduler must refuse the verified stop")
        except HandoverError as exc:
            evidence["steps"]["armed_scheduler_refused"] = str(exc)
            evidence["all_passed"] = "DISABLED" in str(exc) or "armed" in str(exc).lower() or "scheduler" in str(exc).lower()
            return evidence

    publish_scheduler_status(
        store, folder.file_id,
        scheduler_payload(writer_run_id=codex_run_id, status="DISABLED", updated_at=_utc()),
    )
    sched = verify_writer_scheduler_stopped(store, folder.file_id, writer_run_id=codex_run_id)
    fake.release()
    lock_view = fake.inspect()
    assert lock_view.exists and str((lock_view.payload or {}).get("status") or "").upper() == "RELEASED"

    # Pin authorized ids independently of the handover record (isolated allowlist).
    authorized = pin_isolated_authorized_objects(
        store, folder.file_id,
        lock_file_id=lock_view.file_id,
        checkpoint_file_id=ckpt_obj.file_id,
    )
    loaded = load_isolated_authorized_objects(store, folder.file_id)
    assert loaded.lock_file_id == authorized.lock_file_id
    live = fetch_live_lock_and_checkpoint(store, authorized.lock_file_id, authorized.checkpoint_file_id)
    evidence["steps"]["verified_stop"] = {
        "lock_status": live.lock.get("status"),
        "lock_file_id": live.lock_file_id,
        "lock_execution_id": live.lock.get("execution_id") or live.lock.get("run_id"),
        "scheduler_disabled": True,
        "scheduler_file_id": sched["file_id"],
        "auto_reactivation": sched["payload"].get("auto_reactivation"),
    }
    evidence["steps"]["final_checkpoint"] = {
        "file_id": live.checkpoint_file_id,
        "sha256": live.checkpoint_sha256,
        "last_master_pass": live.checkpoint.get("last_master_pass"),
        "master_pass_files": live.checkpoint.get("master_pass_files"),
        "authorized_source": authorized.source,
    }

    listed = [c.name for c in store.list_folder(products.file_id)]
    restore = work_dir / "reconcile-restore.parquet"
    store.download(ev["products"][0]["file_id"], restore)
    lost_certified = [] if restore.read_bytes() == b"FAKE-CODEX-CERTIFIED-PRODUCT" else ["codex-day.parquet"]
    evidence["steps"]["full_reconciliation"] = {
        "lost_certified": lost_certified,
        "product_listed": ev["products"][0]["name"] in listed,
        "DRIVE_RESTORE_PASS": ev.get("DRIVE_RESTORE_PASS"),
        "master_pass_files_matches": int(live.checkpoint.get("master_pass_files") or 0) == 1,
    }
    if lost_certified:
        raise HandoverError(f"isolated reconcile lost certified products: {lost_certified}")

    issued = datetime.now(timezone.utc)
    rec = issue_handover_record(
        official_lock=live.lock,
        official_lock_file_id=authorized.lock_file_id,
        official_checkpoint=live.checkpoint,
        official_checkpoint_file_id=authorized.checkpoint_file_id,
        official_checkpoint_sha256=live.checkpoint_sha256,
        codex_run_id=codex_run_id,
        successor_run_id=successor_run_id,
        successor_holder="ISOLATED_SUCCESSOR",
        issued_at=_utc(issued),
        expires_at=_utc(issued + timedelta(hours=2)),
        official_lock_released_at=live.lock.get("released_at"),
    )
    evidence["steps"]["handover_issued"] = {
        "schema": rec["schema"],
        "nonce": rec["nonce"],
        "expires_at": rec["expires_at"],
        "successor_run_id": rec["successor_run_id"],
        "checksum_kind": rec["integrity_checksums"]["kind"],
        "authorized_lock_file_id": authorized.lock_file_id,
        "authorized_checkpoint_file_id": authorized.checkpoint_file_id,
    }

    refusals: dict[str, str] = {}
    kwargs = dict(
        authorized=authorized, successor_run_id=successor_run_id,
        ledger=ledger, receipt_store=store, receipt_folder_id=receipts.file_id,
    )

    class _DeadReader:
        def read_bytes(self, file_id: str) -> bytes:
            raise RuntimeError("simulated outage")

    try:
        verify_handover_live(rec, _DeadReader(), **kwargs)
    except HandoverError as exc:
        refusals["live_unavailable"] = str(exc)
    else:
        raise AssertionError("live-unavailable verification must refuse")

    try:
        verify_handover(rec)
    except HandoverError as exc:
        refusals["missing_live_args"] = str(exc)
    else:
        raise AssertionError("optional live verification path must not exist")

    try:
        verify_handover_live(rec, store, **{**kwargs, "successor_run_id": other_run_id})
    except HandoverError as exc:
        refusals["other_run_id"] = str(exc)
    else:
        raise AssertionError("other run_id must be refused")

    try:
        verify_handover_live(rec, store, **kwargs, now=issued + timedelta(hours=3))
    except HandoverError as exc:
        refusals["expired"] = str(exc)
    else:
        raise AssertionError("expired record must be refused")

    v1 = {
        "schema": HANDOVER_SCHEMA_V1,
        "official_lock_file_id": authorized.lock_file_id,
        "official_lock_status": "RELEASED",
        "official_lock_released_at": rec["official_lock_released_at"],
        "official_lock_owner": rec["official_lock_owner"],
        "official_lock_execution_id": rec["official_lock_execution_id"],
        "official_checkpoint_file_id": authorized.checkpoint_file_id,
        "official_checkpoint_sha256": live.checkpoint_sha256,
        "official_last_master_pass": rec["official_last_master_pass"],
        "official_master_pass_files": rec["official_master_pass_files"],
        "codex_run_id": codex_run_id,
        "successor_run_id": successor_run_id,
        "successor_holder": "ISOLATED_SUCCESSOR",
        "issued_at": rec["issued_at"],
    }
    v1["integrity_checksums"] = build_integrity_checksums({**v1, "nonce": "0" * 32, "expires_at": rec["expires_at"]})
    try:
        verify_handover_live(v1, store, **kwargs)
    except HandoverError as exc:
        refusals["old_v1_record"] = str(exc)
    else:
        raise AssertionError("V1 record must be refused")

    # Record that names a non-authorized file id must be refused.
    spoofed = dict(rec)
    spoofed["official_lock_file_id"] = "not-the-authorized-lock-id"
    spoofed["integrity_checksums"] = build_integrity_checksums(spoofed)
    try:
        verify_handover_live(spoofed, store, **kwargs)
    except HandoverError as exc:
        refusals["unauthorized_lock_id"] = str(exc)
    else:
        raise AssertionError("spoofed lock file id must be refused")

    # Missing receipt store must be refused.
    try:
        verify_handover_live(
            rec, store, authorized=authorized, successor_run_id=successor_run_id,
            ledger=ledger, receipt_store=None, receipt_folder_id=receipts.file_id,
        )
    except HandoverError as exc:
        refusals["missing_receipt_store"] = str(exc)
    else:
        raise AssertionError("missing receipt store must be refused")

    evidence["steps"]["refusals"] = refusals

    verified = verify_handover_live(rec, store, **kwargs)
    receipt = consume_handover(
        verified, ledger, receipt_store=store, receipt_folder_id=receipts.file_id
    )
    successor = MasterLock(
        store=store, folder_id=folder.file_id, mode="isolated",
        run_id=successor_run_id, ticket_settle_sec=0.0, ticket_list_attempts=2,
    )
    successor.acquire()

    # --- New certified commit by the successor, THEN rollback ---
    src2 = work_dir / "successor-day.parquet"
    src2.write_bytes(b"SUCCESSOR-NEW-CERTIFIED-COMMIT")
    ev2 = store.upload_and_verify_products(
        [src2], folder_id=products.file_id, restore_dir=work_dir / "restore-successor",
        run_id=successor_run_id, fencing_token=2,
    )
    prev_snap_name = (
        f"MASTER_CHECKPOINT__run_{sanitize_run_id(codex_run_id)}"
        f"__sha256_{live.checkpoint_sha256[:16]}.json"
    )
    prev_snap = store.upload_json(live.checkpoint, prev_snap_name, folder_id=folder.file_id)
    ckpt2_payload = {
        "schema": "PARQUET_MASTER_CHECKPOINT_V1",
        "last_master_pass": "isolated-successor-day.parquet",
        "master_pass_files": 2,
        "fencing_token": 2,
        "run_id": successor_run_id,
        "products": ev["products"] + ev2["products"],
        "manifest_file_id": ev2["manifest"]["file_id"],
        "previous_checkpoint_sha256": live.checkpoint_sha256,
        "previous_checkpoint_snapshot": prev_snap.file_id,
        "isolated_fake_successor": True,
    }
    ckpt2 = store.upload_json(
        ckpt2_payload,
        f"MASTER_CHECKPOINT__run_{sanitize_run_id(successor_run_id)}__sha256_new.json",
        folder_id=folder.file_id,
    )
    evidence["steps"]["single_writer_started"] = {
        "successor_run_id": successor_run_id,
        "lock_status": successor.inspect().payload.get("status") if successor.inspect().payload else None,
        "consumed_nonce": rec["nonce"],
        "receipt_name": receipt.get("receipt_name"),
        "checksums_not_signatures": verified.get("_not_an_authenticated_signature") is True,
        "new_certified_commit": ev2["products"][0]["name"],
        "new_certified_file_id": ev2["products"][0]["file_id"],
        "new_checkpoint_file_id": ckpt2.file_id,
        "previous_checkpoint_snapshot": prev_snap.file_id,
    }

    try:
        verify_handover_live(rec, store, **kwargs)
        reuse_refused, reuse_reason = False, ""
    except HandoverError as exc:
        reuse_refused, reuse_reason = True, str(exc)
    if not reuse_refused:
        raise AssertionError("consumed handover must not be reusable")
    try:
        verify_handover_live(rec, store, **{**kwargs, "successor_run_id": other_run_id})
        other_reuse_refused, other_reuse_reason = False, ""
    except HandoverError as exc:
        other_reuse_refused, other_reuse_reason = True, str(exc)
    evidence["steps"]["reuse_prevented"] = {
        "same_run_id_refused": reuse_refused,
        "same_run_id_reason": reuse_reason,
        "other_run_id_refused": other_reuse_refused,
        "other_run_id_reason": other_reuse_reason,
    }

    # Controlled rollback AFTER the new certified commit: release authority,
    # do not delete or overwrite either writer's immutable products/checkpoints.
    successor.release()
    rolled = fake.inspect()
    dest_prev = work_dir / "rollback-codex.parquet"
    dest_new = work_dir / "rollback-successor.parquet"
    store.download(ev["products"][0]["file_id"], dest_prev)
    store.download(ev2["products"][0]["file_id"], dest_new)
    live_after = fetch_live_lock_and_checkpoint(store, authorized.lock_file_id, authorized.checkpoint_file_id)
    snap_prev = store.read_json(prev_snap.file_id)
    snap_new = store.read_json(ckpt2.file_id)
    evidence["steps"]["controlled_rollback"] = {
        "after_new_certified_commit": True,
        "successor_lock_released": str((rolled.payload or {}).get("status") or "").upper() == "RELEASED",
        "previous_product_intact": dest_prev.read_bytes() == b"FAKE-CODEX-CERTIFIED-PRODUCT",
        "successor_product_intact": dest_new.read_bytes() == b"SUCCESSOR-NEW-CERTIFIED-COMMIT",
        "previous_checkpoint_hash_unchanged": live_after.checkpoint_sha256 == live.checkpoint_sha256,
        "previous_checkpoint_snapshot_intact": snap_prev.get("last_master_pass") == "isolated-codex-day.parquet",
        "successor_checkpoint_intact": int(snap_new.get("master_pass_files") or 0) == 2,
        "lost_certified": [],
        "consumed_nonce_not_reopened": ledger.is_consumed(rec["nonce"]),
        "new_handover_required_to_return_authority": True,
        "content_addressed_name": ev["products"][0]["name"],
        "successor_content_addressed_name": ev2["products"][0]["name"],
    }
    _ = content_addressed_name

    evidence["all_passed"] = all(
        [
            evidence["steps"]["verified_stop"]["lock_status"] == "RELEASED",
            evidence["steps"]["verified_stop"]["scheduler_disabled"] is True,
            evidence["steps"]["full_reconciliation"]["lost_certified"] == [],
            "unavailable" in refusals.get("live_unavailable", "").lower(),
            "run_id" in refusals.get("other_run_id", ""),
            "expired" in refusals.get("expired", "").lower(),
            "V1" in refusals.get("old_v1_record", "") or "v1" in refusals.get("old_v1_record", "").lower(),
            "authorized official object" in refusals.get("unauthorized_lock_id", ""),
            "missing store" in refusals.get("missing_receipt_store", ""),
            evidence["steps"]["single_writer_started"]["consumed_nonce"] == rec["nonce"],
            reuse_refused and other_reuse_refused,
            evidence["steps"]["controlled_rollback"]["after_new_certified_commit"] is True,
            evidence["steps"]["controlled_rollback"]["previous_product_intact"],
            evidence["steps"]["controlled_rollback"]["successor_product_intact"],
            evidence["steps"]["controlled_rollback"]["previous_checkpoint_hash_unchanged"],
            evidence["steps"]["controlled_rollback"]["successor_checkpoint_intact"],
            evidence["official_codex_written"] is False,
        ]
    )
    return evidence
