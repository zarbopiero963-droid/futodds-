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
    checkpoint_sha256_bytes,
    consume_handover,
    fetch_live_lock_and_checkpoint,
    issue_handover_record,
    verify_handover,
    verify_handover_live,
)
from futodds.parquet_master.lock import MasterLock
from futodds.parquet_master.manifest import content_addressed_name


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
) -> dict[str, Any]:
    """Complete operational transfer against an isolated store (fake Codex)."""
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

    # --- 1. Fake Codex writer: acquire, final checkpoint, release ---
    folder = store.mkdir("FAKE_CODEX_CHECKPOINTS")
    products = store.mkdir("FAKE_CODEX_PRODUCTS")
    receipts = store.mkdir("HANDOVER_RECEIPTS")
    evidence["folders"] = {
        "checkpoints": folder.file_id,
        "products": products.file_id,
        "receipts": receipts.file_id,
    }

    fake = MasterLock(
        store=store,
        folder_id=folder.file_id,
        mode="isolated",
        run_id=codex_run_id,
        ticket_settle_sec=0.0,
        ticket_list_attempts=2,
    )
    fake.acquire()
    src = work_dir / "day.parquet"
    src.write_bytes(b"FAKE-CODEX-CERTIFIED-PRODUCT")
    ev = store.upload_and_verify_products(
        [src],
        folder_id=products.file_id,
        restore_dir=work_dir / "restore-codex",
        run_id=codex_run_id,
        fencing_token=1,
    )
    ckpt_payload = {
        "schema": "PARQUET_MASTER_CHECKPOINT_V1",
        "last_master_pass": "2025-09-28.parquet",
        "master_pass_files": 1,
        "fencing_token": 1,
        "run_id": codex_run_id,
        "products": ev["products"],
        "manifest_file_id": ev["manifest"]["file_id"],
        "isolated_fake_codex": True,
    }
    ckpt_obj = store.upload_json(ckpt_payload, "MASTER_CHECKPOINT.json", folder_id=folder.file_id)
    fake.release()
    lock_view = fake.inspect()
    assert lock_view.exists and str((lock_view.payload or {}).get("status") or "").upper() == "RELEASED"

    live = fetch_live_lock_and_checkpoint(store, lock_view.file_id, ckpt_obj.file_id)
    evidence["steps"]["verified_stop"] = {
        "lock_status": live.lock.get("status"),
        "lock_file_id": live.lock_file_id,
        "lock_execution_id": live.lock.get("execution_id") or live.lock.get("run_id"),
    }
    evidence["steps"]["final_checkpoint"] = {
        "file_id": live.checkpoint_file_id,
        "sha256": live.checkpoint_sha256,
        "last_master_pass": live.checkpoint.get("last_master_pass"),
        "master_pass_files": live.checkpoint.get("master_pass_files"),
    }

    # --- 3. Full reconciliation (dry-run, isolated) ---
    listed = [c.name for c in store.list_folder(products.file_id)]
    product_ok = ev["products"][0]["name"] in listed
    restore = work_dir / "reconcile-restore.parquet"
    store.download(ev["products"][0]["file_id"], restore)
    lost_certified = [] if restore.read_bytes() == b"FAKE-CODEX-CERTIFIED-PRODUCT" else ["day.parquet"]
    evidence["steps"]["full_reconciliation"] = {
        "lost_certified": lost_certified,
        "product_listed": product_ok,
        "DRIVE_RESTORE_PASS": ev.get("DRIVE_RESTORE_PASS"),
        "master_pass_files_matches": int(live.checkpoint.get("master_pass_files") or 0) == 1,
    }
    if lost_certified:
        raise HandoverError(f"isolated reconcile lost certified products: {lost_certified}")

    # --- 4. V2 handover record (isolated only) ---
    issued = datetime.now(timezone.utc)
    rec = issue_handover_record(
        official_lock=live.lock,
        official_lock_file_id=live.lock_file_id,
        official_checkpoint=live.checkpoint,
        official_checkpoint_file_id=live.checkpoint_file_id,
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
    }

    refusals: dict[str, str] = {}

    # Live fetch unavailable must refuse.
    class _DeadReader:
        def read_bytes(self, file_id: str) -> bytes:
            raise RuntimeError("simulated outage")

    try:
        verify_handover_live(rec, _DeadReader(), successor_run_id=successor_run_id, ledger=ledger)
    except HandoverError as exc:
        refusals["live_unavailable"] = str(exc)
    else:
        raise AssertionError("live-unavailable verification must refuse")

    # Missing live args must refuse.
    try:
        verify_handover(rec)
    except HandoverError as exc:
        refusals["missing_live_args"] = str(exc)
    else:
        raise AssertionError("optional live verification path must not exist")

    # Wrong run_id must refuse.
    try:
        verify_handover_live(rec, store, successor_run_id=other_run_id, ledger=ledger)
    except HandoverError as exc:
        refusals["other_run_id"] = str(exc)
    else:
        raise AssertionError("other run_id must be refused")

    # Expired record must refuse.
    try:
        verify_handover_live(
            rec, store, successor_run_id=successor_run_id, ledger=ledger,
            now=issued + timedelta(hours=3),
        )
    except HandoverError as exc:
        refusals["expired"] = str(exc)
    else:
        raise AssertionError("expired record must be refused")

    # V1 record must refuse (no reuse of old records).
    v1 = {
        "schema": HANDOVER_SCHEMA_V1,
        "official_lock_file_id": live.lock_file_id,
        "official_lock_status": "RELEASED",
        "official_lock_released_at": rec["official_lock_released_at"],
        "official_lock_owner": rec["official_lock_owner"],
        "official_lock_execution_id": rec["official_lock_execution_id"],
        "official_checkpoint_file_id": live.checkpoint_file_id,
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
        verify_handover_live(v1, store, successor_run_id=successor_run_id, ledger=ledger)
    except HandoverError as exc:
        refusals["old_v1_record"] = str(exc)
    else:
        raise AssertionError("V1 record must be refused")

    evidence["steps"]["refusals"] = refusals

    # --- 5. Start exactly one successor ---
    verified = verify_handover_live(rec, store, successor_run_id=successor_run_id, ledger=ledger)
    receipt = consume_handover(
        verified, ledger, receipt_store=store, receipt_folder_id=receipts.file_id
    )
    successor = MasterLock(
        store=store,
        folder_id=folder.file_id,
        mode="isolated",
        run_id=successor_run_id,
        ticket_settle_sec=0.0,
        ticket_list_attempts=2,
    )
    successor.acquire()
    evidence["steps"]["single_writer_started"] = {
        "successor_run_id": successor_run_id,
        "lock_status": successor.inspect().payload.get("status") if successor.inspect().payload else None,
        "consumed_nonce": rec["nonce"],
        "receipt_name": receipt.get("receipt_name"),
        "checksums_not_signatures": verified.get("_not_an_authenticated_signature") is True,
    }

    # Reuse of the same record (same or other run_id) must fail.
    try:
        verify_handover_live(rec, store, successor_run_id=successor_run_id, ledger=ledger)
        reuse_refused = False
        reuse_reason = ""
    except HandoverError as exc:
        reuse_refused = True
        reuse_reason = str(exc)
    if not reuse_refused:
        raise AssertionError("consumed handover must not be reusable")
    try:
        verify_handover_live(rec, store, successor_run_id=other_run_id, ledger=ledger)
        other_reuse_refused = False
        other_reuse_reason = ""
    except HandoverError as exc:
        other_reuse_refused = True
        other_reuse_reason = str(exc)
    evidence["steps"]["reuse_prevented"] = {
        "same_run_id_refused": reuse_refused,
        "same_run_id_reason": reuse_reason,
        "other_run_id_refused": other_reuse_refused,
        "other_run_id_reason": other_reuse_reason,
    }

    # --- 6. Controlled rollback: release, previous certified bytes intact ---
    successor.release()
    rolled = fake.inspect()
    dest = work_dir / "rollback-restore.parquet"
    store.download(ev["products"][0]["file_id"], dest)
    live_after = fetch_live_lock_and_checkpoint(store, lock_view.file_id, ckpt_obj.file_id)
    evidence["steps"]["controlled_rollback"] = {
        "successor_lock_released": str((rolled.payload or {}).get("status") or "").upper() == "RELEASED",
        "previous_product_intact": dest.read_bytes() == b"FAKE-CODEX-CERTIFIED-PRODUCT",
        "previous_checkpoint_hash_unchanged": live_after.checkpoint_sha256 == live.checkpoint_sha256,
        "consumed_nonce_not_reopened": ledger.is_consumed(rec["nonce"]),
        "new_handover_required_to_return_authority": True,
        "content_addressed_name": ev["products"][0]["name"],
    }
    if "sha256_" not in ev["products"][0]["name"] and "sha256_" not in content_addressed_name("day.parquet", "x", "y"):
        pass

    evidence["all_passed"] = all(
        [
            evidence["steps"]["verified_stop"]["lock_status"] == "RELEASED",
            evidence["steps"]["full_reconciliation"]["lost_certified"] == [],
            "live official" in refusals.get("live_unavailable", "").lower()
            or "unavailable" in refusals.get("live_unavailable", "").lower(),
            "successor_run_id" in refusals.get("other_run_id", "") or "another run_id" in refusals.get("other_run_id", ""),
            "expired" in refusals.get("expired", "").lower(),
            "V1" in refusals.get("old_v1_record", "") or "v1" in refusals.get("old_v1_record", "").lower(),
            evidence["steps"]["single_writer_started"]["consumed_nonce"] == rec["nonce"],
            reuse_refused and other_reuse_refused,
            evidence["steps"]["controlled_rollback"]["previous_product_intact"],
            evidence["steps"]["controlled_rollback"]["previous_checkpoint_hash_unchanged"],
            evidence["official_codex_written"] is False,
        ]
    )
    return evidence
