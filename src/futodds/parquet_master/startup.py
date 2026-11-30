"""Authorized writer startup for the production (and handover-bound) path.

The runner must use exactly the ``successor_run_id`` from a verified V2
handover, consume the shared nonce receipt *before any writer write*,
and require a verified previous-writer scheduler stop. There is no
bypass flag on this path.

A later watchdog/resume of the *same* successor sees an existing
receipt bound to that run_id and does not consume the nonce again and
does not require the lock to still be RELEASED (it may be held by this
run_id after a crash).
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from futodds.parquet_master.errors import HandoverError, IsolatedModeError
from futodds.parquet_master.handover import (
    HANDOVER_ENV,
    LEDGER_ENV,
    RECEIPTS_FOLDER_ENV,
    SUCCESSOR_RUN_ID_ENV,
    ConsumedNonceLedger,
    consume_handover,
    load_isolated_authorized_objects,
    official_authorized_objects,
    receipt_exists_for_nonce,
    list_receipt_names,
    verify_handover_live,
)
from futodds.parquet_master.scheduler_stop import verify_writer_scheduler_stopped


def authorized_startup_required(cfg: Any) -> bool:
    """True for production / takeover and whenever a handover record is supplied."""
    mode = str(getattr(cfg, "mode", "isolated") or "isolated")
    if mode != "isolated":
        return True
    if bool(getattr(cfg, "authorize_takeover", False)) and not getattr(cfg, "isolated_root_folder_id", None):
        return True
    if getattr(cfg, "handover_path", None) or getattr(cfg, "handover_record", None):
        return True
    if os.environ.get(HANDOVER_ENV, "").strip():
        return True
    return False


def resolve_successor_run_id(cfg: Any) -> str | None:
    raw = getattr(cfg, "successor_run_id", None) or os.environ.get(SUCCESSOR_RUN_ID_ENV, "")
    raw = str(raw or "").strip()
    return raw or None


def load_handover_record(cfg: Any) -> dict[str, Any]:
    if isinstance(getattr(cfg, "handover_record", None), dict):
        return dict(cfg.handover_record)
    path = getattr(cfg, "handover_path", None) or os.environ.get(HANDOVER_ENV, "").strip()
    if not path:
        raise HandoverError(
            "authorized startup requires a V2 handover record "
            "(--handover / FUTODDS_CODEX_HANDOVER_PATH); refusing to invent a run_id"
        )
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _ledger(cfg: Any, work_dir: Path | None) -> ConsumedNonceLedger:
    path = getattr(cfg, "handover_ledger_path", None) or os.environ.get(LEDGER_ENV, "").strip()
    if not path:
        base = Path(work_dir or ".")
        path = str(base / "consumed_nonces.json")
    return ConsumedNonceLedger(Path(path))


def _authorized_objects(store: Any, cfg: Any, folder_id: str):
    if getattr(cfg, "authorized_objects", None) is not None:
        return cfg.authorized_objects
    isolated = str(getattr(cfg, "mode", "isolated") or "isolated") == "isolated" or bool(
        getattr(cfg, "isolated_root_folder_id", None)
    )
    if isolated:
        return load_isolated_authorized_objects(store, folder_id)
    return official_authorized_objects()


def _receipt_folder(cfg: Any, folder_id: str) -> str:
    return (
        getattr(cfg, "receipt_folder_id", None)
        or os.environ.get(RECEIPTS_FOLDER_ENV, "").strip()
        or folder_id
    )


def _receipt_meta_for_nonce(store: Any, folder_id: str, nonce: str) -> dict[str, Any] | None:
    for child in store.list_folder(folder_id):
        name = getattr(child, "name", "") or ""
        if "HANDOVER_CONSUMED__" in name and f"nonce_{nonce}" in name:
            payload = store.read_json(child.file_id)
            if isinstance(payload, dict):
                return payload
    return None


@dataclass
class StartupResult:
    successor_run_id: str
    record: dict[str, Any]
    resumed: bool
    receipt: dict[str, Any] | None = None
    scheduler: dict[str, Any] | None = None
    writes_before_receipt: list[str] = field(default_factory=list)


def enforce_authorized_startup(
    store: Any,
    cfg: Any,
    *,
    folder_id: str,
    work_dir: Path | None = None,
    write_log: list[str] | None = None,
) -> StartupResult:
    """Bind run_id, require scheduler stop, consume nonce before writer writes.

    ``write_log`` is an optional observer used by tests to prove that the
    receipt is the first write. This function itself performs at most the
    create-only receipt write (and only on first start, not on resume).
    """
    if getattr(cfg, "skip_scheduler_stop", False):
        raise HandoverError(
            "scheduler-stop check is mandatory on the authorized startup path; "
            "no bypass flag is accepted (including production mode)"
        )
    successor = resolve_successor_run_id(cfg)
    if not successor:
        raise HandoverError(
            "runner must use exactly the successor_run_id authorized in the "
            "handover record; refusing to create a new run_id"
        )
    record = load_handover_record(cfg)
    if successor != str(record.get("successor_run_id") or ""):
        raise HandoverError(
            f"this process run_id {successor!r} is not the successor_run_id "
            f"{record.get('successor_run_id')!r} bound in the handover; refusing"
        )

    authorized = _authorized_objects(store, cfg, folder_id)
    receipt_folder = _receipt_folder(cfg, folder_id)
    ledger = _ledger(cfg, work_dir)
    nonce = str(record.get("nonce") or "")
    names = list_receipt_names(store, receipt_folder)
    already = receipt_exists_for_nonce(names, nonce)
    scheduler = verify_writer_scheduler_stopped(
        store, folder_id, writer_run_id=str(record.get("codex_run_id") or "")
    )

    if already:
        meta = _receipt_meta_for_nonce(store, receipt_folder, nonce) or {}
        if str(meta.get("successor_run_id") or "") != successor:
            raise HandoverError(
                "handover nonce already has a consumption receipt bound to a "
                "different successor_run_id; refusing reuse"
            )
        # Same authorized successor resuming after a crash/watchdog restart.
        return StartupResult(
            successor_run_id=successor,
            record=record,
            resumed=True,
            receipt=meta,
            scheduler=scheduler,
        )

    # First start: live verify (lock must be RELEASED) then consume — first write.
    verify_handover_live(
        record,
        store,
        authorized=authorized,
        successor_run_id=successor,
        ledger=ledger,
        receipt_store=store,
        receipt_folder_id=receipt_folder,
    )
    if write_log is not None:
        write_log.append("about_to_consume_receipt")
    receipt = consume_handover(
        record,
        ledger,
        receipt_store=store,
        receipt_folder_id=receipt_folder,
    )
    if write_log is not None:
        write_log.append("consumed_receipt")
    return StartupResult(
        successor_run_id=successor,
        record=record,
        resumed=False,
        receipt=receipt,
        scheduler=scheduler,
    )
