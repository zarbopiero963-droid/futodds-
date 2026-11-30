"""Verified single-writer handover record from official Codex.

This module verifies a handover; it never performs one and never writes
to official Codex folders. See docs/PARQUET_MASTER_CODEX_HANDOVER.md.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any

from futodds.parquet_master.errors import HandoverError

HANDOVER_SCHEMA = "PARQUET_MASTER_CODEX_HANDOVER_V1"
HANDOVER_ENV = "FUTODDS_CODEX_HANDOVER_PATH"

REQUIRED_FIELDS = (
    "schema",
    "official_lock_file_id",
    "official_lock_status",
    "official_lock_released_at",
    "official_lock_owner",
    "official_lock_execution_id",
    "official_checkpoint_file_id",
    "official_checkpoint_sha256",
    "official_last_master_pass",
    "official_master_pass_files",
    "codex_run_id",
    "successor_run_id",
    "successor_holder",
    "issued_at",
)


def canonical_payload(record: dict[str, Any]) -> str:
    """Canonical JSON of the handover body, excluding attestations."""
    body = {k: record[k] for k in REQUIRED_FIELDS if k in record}
    # include any extra official fields except attestations / internal flags
    for k, v in record.items():
        if k in {"attestations", "_verified"}:
            continue
        if k not in body:
            body[k] = v
    return json.dumps(body, sort_keys=True, separators=(",", ":"), default=str)


def attest(payload_json: str, role: str, run_id: str) -> str:
    """Deterministic run_id-bound attestation (not a PKI signature)."""
    if not role or not run_id:
        raise HandoverError("attestation requires a role and a run_id")
    material = f"{payload_json}\n{role}\n{run_id}".encode("utf-8")
    return hashlib.sha256(material).hexdigest()


def build_attestations(record: dict[str, Any]) -> dict[str, str]:
    payload = canonical_payload(record)
    return {
        "codex": attest(payload, "CODEX", str(record["codex_run_id"])),
        "successor": attest(payload, "SUCCESSOR", str(record["successor_run_id"])),
        "canonical_sha256": hashlib.sha256(payload.encode("utf-8")).hexdigest(),
    }


def verify_handover(
    record: dict[str, Any],
    *,
    official_lock: dict[str, Any] | None = None,
    official_checkpoint_sha256: str | None = None,
    successor_run_id: str | None = None,
) -> dict[str, Any]:
    """Return the record annotated with _verified=True, or raise HandoverError.

    Does not write anything. Official lock, if supplied, must be RELEASED and
    the checkpoint hash must match. Attestations must recompute from the
    declared run_ids.
    """
    if not isinstance(record, dict):
        raise HandoverError("handover record is not a JSON object")
    if record.get("schema") != HANDOVER_SCHEMA:
        raise HandoverError(f"unsupported handover schema {record.get('schema')!r}")
    missing = [f for f in REQUIRED_FIELDS if not record.get(f)]
    if missing:
        raise HandoverError(f"handover record missing required fields: {missing}")
    if str(record["official_lock_status"]).upper() != "RELEASED":
        raise HandoverError(
            f"Codex lock is not RELEASED (status={record['official_lock_status']!r}); "
            "refusing to treat this as a single-writer handover"
        )
    expected = build_attestations(record)
    got = record.get("attestations") or {}
    for key in ("codex", "successor"):
        if got.get(key) != expected[key]:
            raise HandoverError(
                f"handover {key} attestation does not match sha256(canonical_payload + role + run_id)"
            )
    if official_lock is not None:
        status = str(official_lock.get("status") or "").upper()
        if status != "RELEASED":
            raise HandoverError(
                f"live official lock is {status or 'missing'}, not RELEASED; handover is not valid"
            )
        if official_lock.get("execution_id") and record.get("official_lock_execution_id"):
            if official_lock["execution_id"] != record["official_lock_execution_id"]:
                raise HandoverError("live official lock execution_id does not match the handover record")
    if official_checkpoint_sha256 is not None:
        if official_checkpoint_sha256 != record["official_checkpoint_sha256"]:
            raise HandoverError(
                "official checkpoint SHA-256 does not match the handover record; "
                "refusing to treat this as a verified handover"
            )
    if successor_run_id is not None and successor_run_id != record["successor_run_id"]:
        raise HandoverError(
            f"this process run_id {successor_run_id!r} is not the successor_run_id in the handover"
        )
    out = dict(record)
    out["_verified"] = True
    out["_canonical_sha256"] = expected["canonical_sha256"]
    return out


def verify_handover_file(
    path: str,
    *,
    official_lock: dict[str, Any] | None = None,
    official_checkpoint_sha256: str | None = None,
    successor_run_id: str | None = None,
) -> dict[str, Any]:
    from pathlib import Path

    raw = Path(path).read_text(encoding="utf-8")
    record = json.loads(raw)
    return verify_handover(
        record,
        official_lock=official_lock,
        official_checkpoint_sha256=official_checkpoint_sha256,
        successor_run_id=successor_run_id,
    )


def checkpoint_sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()
