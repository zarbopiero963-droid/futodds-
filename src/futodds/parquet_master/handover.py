"""Single-writer handover record verification (never performs a handover).

SHA-256 bindings in this module are integrity checksums only. They are
NOT authenticated signatures: anyone who knows the canonical payload and
the declared run_ids can recompute them. Authorization depends on
mandatory live (read-only) verification of the official lock and
checkpoint, a nonce with expiry, binding to the successor run_id, and
single-use consumption — not on those digests.

This module never writes official Codex folders. See
docs/PARQUET_MASTER_CODEX_HANDOVER.md and
docs/PARQUET_MASTER_TRANSFER_PROCEDURE.md.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Protocol

from futodds.parquet_master.errors import HandoverError

HANDOVER_SCHEMA_V1 = "PARQUET_MASTER_CODEX_HANDOVER_V1"
HANDOVER_SCHEMA = "PARQUET_MASTER_CODEX_HANDOVER_V2"
HANDOVER_ENV = "FUTODDS_CODEX_HANDOVER_PATH"
SUCCESSOR_RUN_ID_ENV = "FUTODDS_SUCCESSOR_RUN_ID"
LEDGER_ENV = "FUTODDS_HANDOVER_LEDGER_PATH"
RECEIPTS_FOLDER_ENV = "FUTODDS_HANDOVER_RECEIPTS_FOLDER_ID"
CONSUMED_RECEIPT_PREFIX = "HANDOVER_CONSUMED__"
NONCE_RE = re.compile(r"^[0-9a-f]{32}$")

# Integrity checksums live under this key. A record must not call them signatures.
CHECKSUMS_KEY = "integrity_checksums"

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
    "expires_at",
    "nonce",
)


class LiveBytesReader(Protocol):
    def read_bytes(self, file_id: str) -> bytes: ...


@dataclass(frozen=True)
class LiveOfficialState:
    lock: dict[str, Any]
    lock_bytes: bytes
    checkpoint: dict[str, Any]
    checkpoint_bytes: bytes
    checkpoint_sha256: str
    lock_file_id: str
    checkpoint_file_id: str


@dataclass(frozen=True)
class AuthorizedHandoverObjects:
    """Lock and checkpoint file ids from a trusted allowlist, never from the handover record."""

    lock_file_id: str
    checkpoint_file_id: str
    source: str

    def __post_init__(self) -> None:
        if not self.lock_file_id or not self.checkpoint_file_id:
            raise HandoverError("authorized lock and checkpoint file ids are required")
        if self.lock_file_id == self.checkpoint_file_id:
            raise HandoverError("authorized lock and checkpoint must be distinct objects")
        if self.source not in {"official_trusted_config", "isolated_pinned_allowlist"}:
            raise HandoverError(f"unrecognized authorized-objects source {self.source!r}")


def official_authorized_objects() -> AuthorizedHandoverObjects:
    from futodds.parquet_master.config import (
        OFFICIAL_MASTER_CHECKPOINT_FILE_ID,
        OFFICIAL_MASTER_LOCK_FILE_ID,
    )

    return AuthorizedHandoverObjects(
        lock_file_id=OFFICIAL_MASTER_LOCK_FILE_ID,
        checkpoint_file_id=OFFICIAL_MASTER_CHECKPOINT_FILE_ID,
        source="official_trusted_config",
    )


def pin_isolated_authorized_objects(
    store: Any,
    folder_id: str,
    *,
    lock_file_id: str,
    checkpoint_file_id: str,
) -> AuthorizedHandoverObjects:
    """Create-only isolated allowlist, independent of any handover record."""
    from futodds.parquet_master.config import (
        AUTHORIZED_OBJECTS_NAME,
        CODEX_RESERVED_FOLDER_IDS,
        OFFICIAL_MASTER_CHECKPOINT_FILE_ID,
        OFFICIAL_MASTER_LOCK_FILE_ID,
    )

    if folder_id in CODEX_RESERVED_FOLDER_IDS or getattr(store, "root_folder_id", None) in CODEX_RESERVED_FOLDER_IDS:
        raise HandoverError("refusing to pin authorized objects in an official Codex folder")
    if lock_file_id == OFFICIAL_MASTER_LOCK_FILE_ID or checkpoint_file_id == OFFICIAL_MASTER_CHECKPOINT_FILE_ID:
        raise HandoverError("isolated allowlist must not pin official Codex lock/checkpoint file ids")
    auth = AuthorizedHandoverObjects(
        lock_file_id=lock_file_id,
        checkpoint_file_id=checkpoint_file_id,
        source="isolated_pinned_allowlist",
    )
    payload = {
        "schema": "PARQUET_MASTER_AUTHORIZED_OBJECTS_V1",
        "source": auth.source,
        "lock_file_id": auth.lock_file_id,
        "checkpoint_file_id": auth.checkpoint_file_id,
    }
    store.create_exclusive_json(payload, AUTHORIZED_OBJECTS_NAME, folder_id=folder_id)
    return auth


def load_isolated_authorized_objects(store: Any, folder_id: str) -> AuthorizedHandoverObjects:
    from futodds.parquet_master.config import AUTHORIZED_OBJECTS_NAME

    matches = [c for c in store.list_folder(folder_id) if c.name == AUTHORIZED_OBJECTS_NAME]
    if len(matches) != 1:
        raise HandoverError(
            "isolated authorized-objects allowlist is missing or not unique; "
            "file ids must come from the pinned allowlist, not the handover record"
        )
    payload = store.read_json(matches[0].file_id)
    return AuthorizedHandoverObjects(
        lock_file_id=str(payload["lock_file_id"]),
        checkpoint_file_id=str(payload["checkpoint_file_id"]),
        source="isolated_pinned_allowlist",
    )


def consumed_receipt_name(nonce: str, successor_run_id: str) -> str:
    from futodds.parquet_master.manifest import sanitize_run_id

    return f"{CONSUMED_RECEIPT_PREFIX}nonce_{nonce}__run_{sanitize_run_id(successor_run_id)}.json"


def list_receipt_names(store: Any, folder_id: str | None) -> list[str]:
    if store is None:
        raise HandoverError(
            "persistent used-nonce registry on the shared Drive store is mandatory; "
            "missing store, refusing"
        )
    folder = folder_id or getattr(store, "root_folder_id", None)
    try:
        return [c.name for c in store.list_folder(folder)]
    except HandoverError:
        raise
    except Exception as exc:
        raise HandoverError(
            f"persistent used-nonce registry is mandatory and could not be listed: {exc}"
        ) from exc


def receipt_exists_for_nonce(names: list[str], nonce: str) -> bool:
    token = f"{CONSUMED_RECEIPT_PREFIX}nonce_{nonce}"
    legacy = f"{CONSUMED_RECEIPT_PREFIX}{nonce}"
    return any(n.startswith(token) or n.startswith(legacy) for n in names)


class ConsumedNonceLedger:
    """Write-once local ledger of consumed handover nonces (single-use)."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._write({"schema": "PARQUET_MASTER_HANDOVER_LEDGER_V1", "consumed": {}})

    def _read(self) -> dict[str, Any]:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _write(self, data: dict[str, Any]) -> None:
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        tmp.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        os.replace(tmp, self.path)

    def is_consumed(self, nonce: str) -> bool:
        data = self._read()
        return nonce in (data.get("consumed") or {})

    def consume(self, nonce: str, meta: dict[str, Any]) -> None:
        data = self._read()
        consumed = dict(data.get("consumed") or {})
        if nonce in consumed:
            raise HandoverError(
                f"handover nonce {nonce} is already consumed (single-use); refusing reuse"
            )
        consumed[nonce] = meta
        data["consumed"] = consumed
        data["schema"] = "PARQUET_MASTER_HANDOVER_LEDGER_V1"
        self._write(data)


def _parse_iso(ts: str) -> datetime:
    raw = str(ts or "").strip()
    if not raw:
        raise HandoverError("missing timestamp")
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(raw)
    except ValueError as exc:
        raise HandoverError(f"invalid ISO-8601 timestamp {ts!r}") from exc
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def new_nonce() -> str:
    return uuid.uuid4().hex


def canonical_payload(record: dict[str, Any]) -> str:
    """Canonical JSON of the handover body, excluding checksums and internal flags."""
    body = {k: record[k] for k in REQUIRED_FIELDS if k in record}
    skip = {CHECKSUMS_KEY, "attestations", "_verified", "_canonical_sha256", "_integrity_only"}
    for k, v in record.items():
        if k in skip:
            continue
        if k not in body:
            body[k] = v
    return json.dumps(body, sort_keys=True, separators=(",", ":"), default=str)


def integrity_binding(payload_json: str, role: str, run_id: str) -> str:
    """SHA-256 integrity checksum over the canonical record and a declared run_id.

    This is not an authenticated signature and must not be treated as one.
    Anyone who knows the payload and the declared run_id can recompute it.
    """
    if not role or not run_id:
        raise HandoverError("integrity checksum requires a role and a run_id")
    material = f"{payload_json}\n{role}\n{run_id}".encode("utf-8")
    return hashlib.sha256(material).hexdigest()


def build_integrity_checksums(record: dict[str, Any]) -> dict[str, str]:
    payload = canonical_payload(record)
    return {
        "codex": integrity_binding(payload, "CODEX", str(record["codex_run_id"])),
        "successor": integrity_binding(payload, "SUCCESSOR", str(record["successor_run_id"])),
        "canonical_sha256": hashlib.sha256(payload.encode("utf-8")).hexdigest(),
        "kind": "sha256_integrity_checksum_not_a_signature",
    }


# Back-compat aliases that must not imply authentication.
def attest(payload_json: str, role: str, run_id: str) -> str:
    """Deprecated alias of integrity_binding. Not a signature."""
    return integrity_binding(payload_json, role, run_id)


def build_attestations(record: dict[str, Any]) -> dict[str, str]:
    """Deprecated alias of build_integrity_checksums. Not a signature."""
    return build_integrity_checksums(record)


def checkpoint_sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def fetch_live_lock_and_checkpoint(
    reader: LiveBytesReader,
    lock_file_id: str | None,
    checkpoint_file_id: str | None,
) -> LiveOfficialState:
    """Read-only live fetch of lock and checkpoint. Refuses if either is unavailable."""
    if not lock_file_id or not checkpoint_file_id:
        raise HandoverError(
            "live verification of the official checkpoint and lock is mandatory; "
            "file ids are missing, so the live state is unavailable"
        )
    try:
        lock_bytes = reader.read_bytes(str(lock_file_id))
        checkpoint_bytes = reader.read_bytes(str(checkpoint_file_id))
    except HandoverError:
        raise
    except Exception as exc:
        raise HandoverError(
            "live verification of the official checkpoint and lock is mandatory "
            f"and unavailable: {exc}"
        ) from exc
    if not lock_bytes:
        raise HandoverError(
            "live verification of the official lock is mandatory and unavailable "
            "(empty or unreadable lock bytes)"
        )
    if not checkpoint_bytes:
        raise HandoverError(
            "live verification of the official checkpoint is mandatory and unavailable "
            "(empty or unreadable checkpoint bytes)"
        )
    try:
        lock = json.loads(lock_bytes.decode("utf-8"))
        checkpoint = json.loads(checkpoint_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise HandoverError(
            f"live official lock/checkpoint could not be parsed as JSON: {exc}"
        ) from exc
    if not isinstance(lock, dict) or not isinstance(checkpoint, dict):
        raise HandoverError("live official lock and checkpoint must be JSON objects")
    return LiveOfficialState(
        lock=lock,
        lock_bytes=lock_bytes,
        checkpoint=checkpoint,
        checkpoint_bytes=checkpoint_bytes,
        checkpoint_sha256=checkpoint_sha256_bytes(checkpoint_bytes),
        lock_file_id=str(lock_file_id),
        checkpoint_file_id=str(checkpoint_file_id),
    )


def _require_live_args(
    official_lock: dict[str, Any] | None,
    official_checkpoint_sha256: str | None,
    successor_run_id: str | None,
    ledger: ConsumedNonceLedger | None,
    *,
    authorized: AuthorizedHandoverObjects | None,
    receipt_store: Any | None,
) -> None:
    if authorized is None:
        raise HandoverError(
            "authorized lock and checkpoint file ids must come from a trusted "
            "allowlist (official config or isolated pin), not from the handover record"
        )
    if receipt_store is None:
        raise HandoverError(
            "persistent used-nonce registry on the shared Drive store is mandatory; "
            "missing store, refusing"
        )
    if official_lock is None:
        raise HandoverError(
            "live verification of the official lock is mandatory; "
            "refusing because the live lock snapshot is unavailable"
        )
    if not official_checkpoint_sha256:
        raise HandoverError(
            "live verification of the official checkpoint is mandatory; "
            "refusing because the live checkpoint SHA-256 is unavailable"
        )
    if not successor_run_id:
        raise HandoverError(
            "handover verification requires this process successor_run_id; refusing reuse by another run_id"
        )
    if ledger is None:
        raise HandoverError(
            "single-use consumption ledger is required; refusing to verify a handover without it"
        )


def verify_handover(
    record: dict[str, Any],
    *,
    official_lock: dict[str, Any] | None = None,
    official_checkpoint_sha256: str | None = None,
    successor_run_id: str | None = None,
    ledger: ConsumedNonceLedger | None = None,
    live: LiveOfficialState | None = None,
    now: datetime | None = None,
    receipt_names: list[str] | None = None,
    authorized: AuthorizedHandoverObjects | None = None,
    receipt_store: Any | None = None,
    receipt_folder_id: str | None = None,
) -> dict[str, Any]:
    """Verify a V2 handover against mandatory live official state.

    Does not write anything. Live lock and live checkpoint SHA-256 are
    required; if they are unavailable the handover is refused. Integrity
    checksums are recomputed as self-consistency checks only — they are
    not authenticated signatures.
    """
    if live is not None:
        official_lock = live.lock
        official_checkpoint_sha256 = live.checkpoint_sha256
    _require_live_args(
        official_lock, official_checkpoint_sha256, successor_run_id, ledger,
        authorized=authorized, receipt_store=receipt_store,
    )
    assert official_lock is not None
    assert official_checkpoint_sha256 is not None
    assert successor_run_id is not None
    assert ledger is not None
    assert authorized is not None
    if record.get("official_lock_file_id") != authorized.lock_file_id:
        raise HandoverError(
            "handover lock file id does not match the authorized official object "
            f"(record={record.get('official_lock_file_id')!r}, "
            f"authorized={authorized.lock_file_id!r}, source={authorized.source})"
        )
    if record.get("official_checkpoint_file_id") != authorized.checkpoint_file_id:
        raise HandoverError(
            "handover checkpoint file id does not match the authorized official object "
            f"(record={record.get('official_checkpoint_file_id')!r}, "
            f"authorized={authorized.checkpoint_file_id!r}, source={authorized.source})"
        )
    if live is not None and (
        live.lock_file_id != authorized.lock_file_id
        or live.checkpoint_file_id != authorized.checkpoint_file_id
    ):
        raise HandoverError(
            "live lock/checkpoint file ids must be the authorized official objects, "
            "not ids taken only from the handover record"
        )
    listed = receipt_names
    if listed is None:
        listed = list_receipt_names(receipt_store, receipt_folder_id)

    if not isinstance(record, dict):
        raise HandoverError("handover record is not a JSON object")
    schema = record.get("schema")
    if schema == HANDOVER_SCHEMA_V1:
        raise HandoverError(
            "refusing PARQUET_MASTER_CODEX_HANDOVER_V1: old handover records "
            "lack nonce, expiry, and single-use bindings and must not be reused"
        )
    if schema != HANDOVER_SCHEMA:
        raise HandoverError(f"unsupported handover schema {schema!r}")
    missing = [f for f in REQUIRED_FIELDS if record.get(f) is None or record.get(f) == ""]
    if missing:
        raise HandoverError(f"handover record missing required fields: {missing}")
    nonce = str(record["nonce"])
    if not NONCE_RE.match(nonce):
        raise HandoverError(f"handover nonce {nonce!r} is not a 32-char lowercase hex value")
    if str(record["official_lock_status"]).upper() != "RELEASED":
        raise HandoverError(
            f"Codex lock is not RELEASED (status={record['official_lock_status']!r}); "
            "refusing to treat this as a single-writer handover"
        )

    moment = now or utcnow()
    issued = _parse_iso(str(record["issued_at"]))
    expires = _parse_iso(str(record["expires_at"]))
    if expires <= issued:
        raise HandoverError("handover expires_at must be strictly after issued_at")
    if moment > expires:
        raise HandoverError(
            f"handover record expired at {record['expires_at']} (nonce={nonce}); refusing reuse"
        )

    if ledger.is_consumed(nonce):
        raise HandoverError(
            f"handover nonce {nonce} is already consumed (single-use); refusing reuse"
        )
    if receipt_exists_for_nonce(listed or [], nonce):
        raise HandoverError(
            f"handover nonce {nonce} already has a consumption receipt on the shared store; refusing reuse"
        )

    if successor_run_id != record["successor_run_id"]:
        raise HandoverError(
            f"this process run_id {successor_run_id!r} is not the successor_run_id "
            f"{record['successor_run_id']!r} bound in the handover; refusing reuse by another run_id"
        )

    # Live lock state is mandatory and must match the record binding.
    status = str(official_lock.get("status") or "").upper()
    if status != "RELEASED":
        raise HandoverError(
            f"live official lock is {status or 'missing'}, not RELEASED; handover is not valid"
        )
    if official_lock.get("execution_id") != record["official_lock_execution_id"]:
        raise HandoverError("live official lock execution_id does not match the handover record")
    if live is not None and live.lock_file_id != record["official_lock_file_id"]:
        raise HandoverError("live official lock file id does not match the handover record")

    if official_checkpoint_sha256 != record["official_checkpoint_sha256"]:
        raise HandoverError(
            "live official checkpoint SHA-256 does not match the handover record; "
            "refusing to treat this as a verified handover"
        )
    if live is not None:
        if live.checkpoint_file_id != record["official_checkpoint_file_id"]:
            raise HandoverError("live official checkpoint file id does not match the handover record")
        last = live.checkpoint.get("last_master_pass")
        files = live.checkpoint.get("master_pass_files")
        if last is not None and last != record["official_last_master_pass"]:
            raise HandoverError("live official last_master_pass does not match the handover record")
        if files is not None and int(files) != int(record["official_master_pass_files"]):
            raise HandoverError("live official master_pass_files does not match the handover record")

    if record.get("attestations") and not record.get(CHECKSUMS_KEY):
        raise HandoverError(
            "handover records must use integrity_checksums; "
            "SHA-256 attestations are not authenticated signatures and the legacy "
            "attestations field is not accepted"
        )
    expected = build_integrity_checksums(record)
    got = record.get(CHECKSUMS_KEY) or {}
    if not isinstance(got, dict):
        raise HandoverError("integrity_checksums must be an object")
    for key in ("codex", "successor"):
        if got.get(key) != expected[key]:
            raise HandoverError(
                f"handover {key} integrity checksum does not match "
                "sha256(canonical_payload + role + run_id); this is a self-consistency "
                "check, not an authenticated signature"
            )

    out = dict(record)
    out["_verified"] = True
    out["_canonical_sha256"] = expected["canonical_sha256"]
    out["_integrity_only"] = True
    out["_not_an_authenticated_signature"] = True
    return out


def verify_handover_live(
    record: dict[str, Any],
    reader: LiveBytesReader,
    *,
    authorized: AuthorizedHandoverObjects,
    successor_run_id: str,
    ledger: ConsumedNonceLedger,
    receipt_store: Any,
    receipt_folder_id: str | None = None,
    now: datetime | None = None,
    receipt_names: list[str] | None = None,
) -> dict[str, Any]:
    """Fetch the *authorized* lock and checkpoint (read-only) and verify.

    File ids are taken from the trusted allowlist, not from the handover
    record. The record must match that allowlist or verification refuses.
    The shared receipt store is mandatory; a missing store refuses.
    """
    if authorized is None:
        raise HandoverError(
            "authorized lock and checkpoint file ids must come from a trusted allowlist"
        )
    if receipt_store is None:
        raise HandoverError(
            "persistent used-nonce registry on the shared Drive store is mandatory; "
            "missing store, refusing"
        )
    if not isinstance(record, dict):
        raise HandoverError("handover record is not a JSON object")
    if record.get("official_lock_file_id") != authorized.lock_file_id:
        raise HandoverError(
            "handover lock file id does not match the authorized official object "
            f"(record={record.get('official_lock_file_id')!r}, "
            f"authorized={authorized.lock_file_id!r}, source={authorized.source})"
        )
    if record.get("official_checkpoint_file_id") != authorized.checkpoint_file_id:
        raise HandoverError(
            "handover checkpoint file id does not match the authorized official object "
            f"(record={record.get('official_checkpoint_file_id')!r}, "
            f"authorized={authorized.checkpoint_file_id!r}, source={authorized.source})"
        )
    live = fetch_live_lock_and_checkpoint(
        reader,
        authorized.lock_file_id,
        authorized.checkpoint_file_id,
    )
    return verify_handover(
        record,
        live=live,
        official_lock=live.lock,
        official_checkpoint_sha256=live.checkpoint_sha256,
        successor_run_id=successor_run_id,
        ledger=ledger,
        now=now,
        receipt_names=receipt_names,
        authorized=authorized,
        receipt_store=receipt_store,
        receipt_folder_id=receipt_folder_id,
    )


def verify_handover_file(
    path: str,
    *,
    reader: LiveBytesReader,
    authorized: AuthorizedHandoverObjects,
    successor_run_id: str,
    ledger: ConsumedNonceLedger,
    receipt_store: Any,
    receipt_folder_id: str | None = None,
    now: datetime | None = None,
    receipt_names: list[str] | None = None,
) -> dict[str, Any]:
    raw = Path(path).read_text(encoding="utf-8")
    record = json.loads(raw)
    return verify_handover_live(
        record,
        reader,
        authorized=authorized,
        successor_run_id=successor_run_id,
        ledger=ledger,
        receipt_store=receipt_store,
        receipt_folder_id=receipt_folder_id,
        now=now,
        receipt_names=receipt_names,
    )


def consume_handover(
    record: dict[str, Any],
    ledger: ConsumedNonceLedger,
    *,
    receipt_store: Any,
    receipt_folder_id: str | None = None,
    consumed_at: str | None = None,
) -> dict[str, Any]:
    """Mark a verified handover nonce as consumed (single-use).

    A create-only receipt on the shared Drive store is mandatory so a
    completely empty environment can still refuse replay. Never writes
    official Codex reserved folders.
    """
    if receipt_store is None:
        raise HandoverError(
            "persistent used-nonce registry on the shared Drive store is mandatory; "
            "missing store, refusing"
        )
    nonce = str(record.get("nonce") or "")
    if not NONCE_RE.match(nonce):
        raise HandoverError("cannot consume a handover without a valid nonce")
    folder = receipt_folder_id or getattr(receipt_store, "root_folder_id", None)
    names = list_receipt_names(receipt_store, folder)
    if receipt_exists_for_nonce(names, nonce):
        raise HandoverError(
            f"handover nonce {nonce} already has a consumption receipt on the shared store; refusing reuse"
        )
    if ledger.is_consumed(nonce):
        raise HandoverError(
            f"handover nonce {nonce} is already consumed (single-use); refusing reuse"
        )
    stamp = consumed_at or utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
    run_id = str(record.get("successor_run_id") or "")
    meta = {
        "nonce": nonce,
        "successor_run_id": run_id,
        "official_checkpoint_sha256": record.get("official_checkpoint_sha256"),
        "official_lock_execution_id": record.get("official_lock_execution_id"),
        "consumed_at": stamp,
        "kind": "single_use_consumption_receipt_not_a_signature",
    }
    from futodds.parquet_master.config import CODEX_RESERVED_FOLDER_IDS

    if folder in set(CODEX_RESERVED_FOLDER_IDS):
        raise HandoverError(
            "refusing to write a handover consumption receipt into an official Codex folder"
        )
    name = consumed_receipt_name(nonce, run_id)
    receipt_store.upload_json(meta, name, folder_id=folder)
    meta["receipt_name"] = name
    ledger.consume(nonce, meta)
    return meta


def issue_handover_record(
    *,
    official_lock: dict[str, Any],
    official_lock_file_id: str,
    official_checkpoint: dict[str, Any],
    official_checkpoint_file_id: str,
    official_checkpoint_sha256: str,
    codex_run_id: str,
    successor_run_id: str,
    successor_holder: str,
    issued_at: str,
    expires_at: str,
    nonce: str | None = None,
    official_lock_released_at: str | None = None,
) -> dict[str, Any]:
    """Build a V2 record for tests and isolated simulations. Does not contact official Codex."""
    rec = {
        "schema": HANDOVER_SCHEMA,
        "official_lock_file_id": official_lock_file_id,
        "official_lock_status": str(official_lock.get("status") or ""),
        "official_lock_released_at": official_lock_released_at
        or official_lock.get("released_at")
        or official_lock.get("heartbeat_at")
        or issued_at,
        "official_lock_owner": official_lock.get("owner") or official_lock.get("holder") or "CODEX",
        "official_lock_execution_id": official_lock.get("execution_id") or official_lock.get("run_id") or "",
        "official_checkpoint_file_id": official_checkpoint_file_id,
        "official_checkpoint_sha256": official_checkpoint_sha256,
        "official_last_master_pass": official_checkpoint.get("last_master_pass"),
        "official_master_pass_files": official_checkpoint.get("master_pass_files"),
        "codex_run_id": codex_run_id,
        "successor_run_id": successor_run_id,
        "successor_holder": successor_holder,
        "issued_at": issued_at,
        "expires_at": expires_at,
        "nonce": nonce or new_nonce(),
        "binding": {
            "successor_run_id": successor_run_id,
            "official_checkpoint_sha256": official_checkpoint_sha256,
            "official_lock_status": str(official_lock.get("status") or ""),
            "official_lock_execution_id": official_lock.get("execution_id") or official_lock.get("run_id") or "",
            "nonce_bound": True,
        },
    }
    rec[CHECKSUMS_KEY] = build_integrity_checksums(rec)
    return rec
