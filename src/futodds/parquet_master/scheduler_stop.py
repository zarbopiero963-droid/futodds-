"""Verified stop of a previous writer's scheduler (cron / timer / trigger).

Used during a future authorized transfer. This module never disables an
official Codex scheduler and never writes official Codex folders. Isolated
simulations use a fake Codex writer and a create-only status object.
"""

from __future__ import annotations

from typing import Any

from futodds.parquet_master.config import CODEX_RESERVED_FOLDER_IDS, SCHEDULER_STATUS_NAME
from futodds.parquet_master.errors import HandoverError

SCHEDULER_SCHEMA = "PARQUET_MASTER_WRITER_SCHEDULER_V1"


def scheduler_payload(
    *,
    writer_run_id: str,
    status: str,
    updated_at: str,
    cron_enabled: bool = False,
    timer_enabled: bool = False,
    trigger_armed: bool = False,
) -> dict[str, Any]:
    disabled = str(status).upper() == "DISABLED"
    return {
        "schema": SCHEDULER_SCHEMA,
        "status": str(status).upper(),
        "writer_run_id": writer_run_id,
        "updated_at": updated_at,
        "disabled_at": updated_at if disabled else None,
        "cron": {"enabled": bool(cron_enabled), "expression": None if not cron_enabled else "* * * * *"},
        "timer": {"enabled": bool(timer_enabled)},
        "trigger": {"enabled": bool(trigger_armed), "armed": bool(trigger_armed)},
        "auto_reactivation": "forbidden",
    }


def _is_reserved(folder_id: str | None) -> bool:
    return bool(folder_id) and folder_id in CODEX_RESERVED_FOLDER_IDS


def publish_scheduler_status(
    store: Any,
    folder_id: str,
    payload: dict[str, Any],
) -> Any:
    """Create a new scheduler status object (never overwrite; never official Codex)."""
    if _is_reserved(folder_id) or _is_reserved(getattr(store, "root_folder_id", None)):
        raise HandoverError("refusing to write a scheduler status into an official Codex folder")
    import uuid
    stamp = str(payload.get("updated_at") or "unknown").replace(":", "").replace("-", "")
    name = f"WRITER_SCHEDULER__{payload['status']}__{stamp}__{uuid.uuid4().hex[:8]}.json"
    return store.upload_json(payload, name, folder_id=folder_id)


def _elect_latest(children: list[Any]) -> Any:
    from futodds.parquet_master.manifest import elect_by_created_time_id

    # Latest = max(createdTime, id). elect_by_created_time_id is min(), so invert via sort.
    if not children:
        raise HandoverError(
            "previous writer scheduler status is missing; verified stop is mandatory, refusing transfer"
        )
    dated = []
    for c in children:
        if not getattr(c, "created_time", None):
            raise HandoverError(
                "scheduler status is missing createdTime; refusing to elect a stop record"
            )
        dated.append(c)
    dated.sort(key=lambda o: (str(o.created_time), str(o.file_id)))
    return dated[-1]


def verify_writer_scheduler_stopped(
    store: Any,
    folder_id: str,
    *,
    writer_run_id: str,
) -> dict[str, Any]:
    """Read-only: the previous writer's cron/timer/trigger must be DISABLED and not armed."""
    kids = [c for c in store.list_folder(folder_id) if c.name == SCHEDULER_STATUS_NAME or c.name.startswith("WRITER_SCHEDULER__")]
    latest = _elect_latest(kids)
    payload = store.read_json(latest.file_id)
    if not isinstance(payload, dict) or payload.get("schema") != SCHEDULER_SCHEMA:
        raise HandoverError("previous writer scheduler status is not a recognized record; refusing transfer")
    if str(payload.get("writer_run_id") or "") != writer_run_id:
        raise HandoverError(
            f"scheduler status is bound to {payload.get('writer_run_id')!r}, not previous writer {writer_run_id!r}"
        )
    status = str(payload.get("status") or "").upper()
    if status != "DISABLED":
        raise HandoverError(
            f"previous writer scheduler is {status or 'missing'}, not DISABLED; "
            "verified stop is required and auto-reactivation is forbidden"
        )
    cron = payload.get("cron") or {}
    timer = payload.get("timer") or {}
    trigger = payload.get("trigger") or {}
    if cron.get("enabled") or timer.get("enabled") or trigger.get("enabled") or trigger.get("armed"):
        raise HandoverError(
            "previous writer scheduler still has cron/timer/trigger enabled or armed; refusing transfer"
        )
    if str(payload.get("auto_reactivation") or "") != "forbidden":
        raise HandoverError("scheduler auto-reactivation must be explicitly forbidden")
    if not payload.get("disabled_at"):
        raise HandoverError("scheduler DISABLED record is missing disabled_at")
    return {"file_id": latest.file_id, "payload": payload, "name": latest.name}
