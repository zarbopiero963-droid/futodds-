"""Isolated-only helpers to seed a fake Codex writer + V2 handover.

Never writes official Codex folders. Used by tests and by the isolated
production-CLI demonstration.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from futodds.parquet_master.checkpoint import CheckpointStore
from futodds.parquet_master.config import CODEX_RESERVED_FOLDER_IDS, RESERVED_CHECKPOINT_NAME, RESERVED_LOCK_NAME
from futodds.parquet_master.errors import IsolatedModeError
from futodds.parquet_master.hashutil import sha256_bytes
from futodds.parquet_master.handover import issue_handover_record, pin_isolated_authorized_objects
from futodds.parquet_master.lock import MasterLock, make_run_id
from futodds.parquet_master.scheduler_stop import publish_scheduler_status, scheduler_payload


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def seed_isolated_authorized_environment(
    store: Any,
    folder_id: str,
    *,
    work_dir: Path,
    originals: list[Path],
    successor_run_id: str | None = None,
    armed_scheduler: bool = False,
) -> dict[str, Any]:
    """Create originals, a released fake-Codex lock+checkpoint, pin ids, disable scheduler, issue V2 handover."""
    if folder_id in CODEX_RESERVED_FOLDER_IDS or getattr(store, "root_folder_id", None) in CODEX_RESERVED_FOLDER_IDS:
        raise IsolatedModeError("refusing to seed an official Codex folder")
    work_dir = Path(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)
    orig = store.mkdir("originals", parent_id=folder_id)
    names = []
    for src in originals:
        src = Path(src)
        store.upload(src, name=src.name, folder_id=orig.file_id)
        names.append(src.name)

    codex_run_id = make_run_id(entropy="codex-fake")
    holder = MasterLock(store=store, folder_id=folder_id, mode="isolated", run_id=codex_run_id, holder="FAKE-CODEX")
    holder.acquire(target_file=names[0] if names else None)
    # Initial isolated checkpoint (reserved name) so the handover can pin it.
    # Persist while the fake Codex writer still holds the fence.
    ckpt = CheckpointStore(
        work_dir / RESERVED_CHECKPOINT_NAME,
        mode="isolated",
        allow_reserved_name=True,
        store=store,
        folder_id=folder_id,
    )
    ckpt.data["last_master_pass"] = "NONE"
    ckpt.data["master_pass_files"] = 0
    ckpt.persist(fencing_token=int(holder.fencing_token), run_id=codex_run_id)
    holder.release()

    lock_obj = store.require_unique(RESERVED_LOCK_NAME, folder_id)
    ckpt_obj = store.require_unique(RESERVED_CHECKPOINT_NAME, folder_id)
    if lock_obj is None or ckpt_obj is None:
        raise IsolatedModeError("failed to locate isolated lock or checkpoint after seed")
    lock_payload = store.read_json(lock_obj.file_id)
    ckpt_bytes = store.read_bytes(ckpt_obj.file_id)
    ckpt_doc = json.loads(ckpt_bytes.decode("utf-8"))
    pin_isolated_authorized_objects(
        store, folder_id, lock_file_id=lock_obj.file_id, checkpoint_file_id=ckpt_obj.file_id
    )
    now = _utcnow()
    publish_scheduler_status(
        store,
        folder_id,
        scheduler_payload(
            writer_run_id=codex_run_id,
            status="ARMED" if armed_scheduler else "DISABLED",
            updated_at=now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            cron_enabled=armed_scheduler,
            trigger_armed=armed_scheduler,
        ),
    )
    successor = successor_run_id or make_run_id(entropy="successor")
    record = issue_handover_record(
        official_lock=lock_payload,
        official_lock_file_id=lock_obj.file_id,
        official_checkpoint=ckpt_doc,
        official_checkpoint_file_id=ckpt_obj.file_id,
        official_checkpoint_sha256=sha256_bytes(ckpt_bytes),
        official_lock_released_at=lock_payload.get("released_at"),
        codex_run_id=codex_run_id,
        successor_run_id=successor,
        successor_holder="GROK-ISOLATED",
        issued_at=now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        expires_at=(now + timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    handover_path = work_dir / "CODEX_HANDOVER_V2.json"
    handover_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return {
        "originals_folder_id": orig.file_id,
        "folder_id": folder_id,
        "codex_run_id": codex_run_id,
        "successor_run_id": successor,
        "handover_path": str(handover_path),
        "lock_file_id": lock_obj.file_id,
        "checkpoint_file_id": ckpt_obj.file_id,
        "days": names,
        "record": record,
    }
