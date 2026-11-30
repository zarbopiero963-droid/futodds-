"""Distributed MASTER_LOCK.json with fencing and fail-closed corruption handling.

The production lock lives on Google Drive so two agents on different machines
cannot both believe they hold it. Every commit re-reads the remote lock and
checks the monotonic ``fencing_token``.

Unreadable JSON, missing required fields, or an unparseable ``expires_at``
are CORRUPT — never expired — and block acquisition.
"""

from __future__ import annotations

import os
import socket
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from futodds.parquet_master.atomic import atomic_write_json, read_json
from futodds.parquet_master.config import REQUIRED_LOCK_FIELDS, RESERVED_LOCK_NAME
from futodds.parquet_master.errors import FenceError, IsolatedModeError, LockCorruptError, TakeoverRefused
from futodds.parquet_master.drive import GoogleDriveStore, RemoteObject

LOCK_VERSION = "MASTER_UNIFIED_V2"
DEFAULT_HOLDER = "GROK_PARQUET_MASTER"
DEFAULT_LEASE_SECONDS = 7200
# A lock whose last heartbeat is older than this is treated as expired so a
# crashed holder (SIGKILL, machine death) can be resumed from another checkout.
STALE_HEARTBEAT_SECONDS = 600


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_ts_strict(value: Any, *, field_name: str = "expires_at") -> datetime:
    """Parse a timestamp or raise LockCorruptError (never silent-expire)."""
    if value is None or str(value).strip() == "":
        raise LockCorruptError(f"MASTER_LOCK.json missing required field {field_name}")
    text = str(value).strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError as exc:
        raise LockCorruptError(
            f"MASTER_LOCK.json has unparseable {field_name}={value!r}; fail-closed, not expired"
        ) from exc
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


# Backward-compatible alias used by older helpers; still fail-closed.
def parse_ts(value: Any) -> datetime | None:
    try:
        return parse_ts_strict(value)
    except LockCorruptError:
        return None


@dataclass
class LockView:
    path: str
    exists: bool
    status: str | None = None
    owner: str | None = None
    execution_id: str | None = None
    run_id: str | None = None
    fencing_token: int | None = None
    acquired_at: str | None = None
    expires_at: str | None = None
    target_file: str | None = None
    payload: dict[str, Any] | None = None
    expired: bool = False
    active_non_expired: bool = False
    corrupt: bool = False
    corrupt_reason: str | None = None
    file_id: str | None = None
    duplicate_ids: list[str] = field(default_factory=list)
    read_only: bool = True

    def to_dict(self) -> dict[str, Any]:
        return {
            "path": self.path,
            "exists": self.exists,
            "status": self.status,
            "owner": self.owner,
            "execution_id": self.execution_id,
            "run_id": self.run_id,
            "fencing_token": self.fencing_token,
            "acquired_at": self.acquired_at,
            "expires_at": self.expires_at,
            "target_file": self.target_file,
            "expired": self.expired,
            "active_non_expired": self.active_non_expired,
            "corrupt": self.corrupt,
            "corrupt_reason": self.corrupt_reason,
            "file_id": self.file_id,
            "duplicate_ids": self.duplicate_ids,
            "read_only": self.read_only,
            "payload": self.payload,
        }


def inspect_payload(payload: Any, *, path: str = "MASTER_LOCK.json", file_id: str | None = None) -> LockView:
    """Strict inspection. Corrupt payloads are never treated as expired."""
    if not isinstance(payload, dict):
        return LockView(
            path=path, exists=True, corrupt=True,
            corrupt_reason="lock payload is not a JSON object",
            file_id=file_id,
        )
    missing = [f for f in REQUIRED_LOCK_FIELDS if not payload.get(f)]
    if missing:
        return LockView(
            path=path, exists=True, corrupt=True,
            corrupt_reason=f"missing required fields: {', '.join(missing)}",
            payload=payload, file_id=file_id,
            status=None if payload.get("status") is None else str(payload.get("status")),
            owner=payload.get("owner"),
        )
    try:
        expires = parse_ts_strict(payload.get("expires_at"), field_name="expires_at")
        acquired = parse_ts_strict(payload.get("acquired_at"), field_name="acquired_at")
    except LockCorruptError as exc:
        return LockView(
            path=path, exists=True, corrupt=True, corrupt_reason=str(exc),
            payload=payload, file_id=file_id,
            status=str(payload.get("status")),
            owner=payload.get("owner"),
            acquired_at=payload.get("acquired_at"),
            expires_at=payload.get("expires_at"),
        )
    now = utc_now()
    expired = expires <= now
    status = str(payload.get("status"))
    if status.upper() == "RELEASED":
        expired = True
    # Only an explicit heartbeat_at can mark a still-unexpired lease as stale.
    # Official Codex locks may omit heartbeat_at; falling back to acquired_at
    # would wrongly treat a long-lived live Codex lease as dead.
    hb_raw = payload.get("heartbeat_at")
    if not expired and hb_raw:
        try:
            hb_dt = parse_ts_strict(hb_raw, field_name="heartbeat_at")
            stale_for = (now - hb_dt).total_seconds()
            if stale_for > STALE_HEARTBEAT_SECONDS:
                expired = True
        except LockCorruptError:
            # expires_at already parsed; an unreadable heartbeat is fail-closed corrupt.
            return LockView(
                path=path, exists=True, corrupt=True,
                corrupt_reason=f"unparseable heartbeat_at={hb_raw!r}; fail-closed, not expired",
                payload=payload, file_id=file_id,
                status=str(payload.get("status")),
                owner=payload.get("owner"),
                acquired_at=payload.get("acquired_at"),
                expires_at=payload.get("expires_at"),
            )
    active = status.upper() == "ACTIVE"
    token = payload.get("fencing_token")
    try:
        token_i = int(token) if token is not None else None
    except (TypeError, ValueError):
        token_i = None
    return LockView(
        path=path,
        exists=True,
        status=status,
        owner=payload.get("owner"),
        execution_id=payload.get("execution_id"),
        run_id=payload.get("run_id"),
        fencing_token=token_i,
        acquired_at=payload.get("acquired_at"),
        expires_at=payload.get("expires_at"),
        target_file=payload.get("target_file"),
        payload=payload,
        expired=expired,
        active_non_expired=bool(active and not expired),
        corrupt=False,
        file_id=file_id,
    )


def inspect_lock(path: Path | str) -> LockView:
    """Read-only local-file inspection with fail-closed corruption semantics."""
    path = Path(path)
    if not path.exists():
        return LockView(path=str(path), exists=False, expired=False, active_non_expired=False)
    try:
        raw = path.read_text(encoding="utf-8")
        payload = json_loads_strict(raw)
    except (OSError, ValueError, UnicodeDecodeError) as exc:
        return LockView(
            path=str(path), exists=True, corrupt=True,
            corrupt_reason=f"unreadable/corrupt JSON: {exc}",
        )
    return inspect_payload(payload, path=str(path))


def json_loads_strict(raw: str) -> Any:
    import json
    if not raw or not str(raw).strip():
        raise ValueError("empty lock file")
    return json.loads(raw)


class MasterLock:
    """Exclusive lock (local test path or remote Drive) with fencing tokens."""

    def __init__(
        self,
        path: str | Path | None = None,
        *,
        store: GoogleDriveStore | None = None,
        folder_id: str | None = None,
        holder: str = DEFAULT_HOLDER,
        lease_seconds: int = DEFAULT_LEASE_SECONDS,
        mode: str = "isolated",
        pid: int | None = None,
        execution_id: str | None = None,
        run_id: str | None = None,
    ) -> None:
        self.path = Path(path) if path is not None else Path(RESERVED_LOCK_NAME)
        self.store = store
        self.folder_id = folder_id or (store.root_folder_id if store is not None else None)
        self.holder = holder
        self.lease_seconds = int(lease_seconds)
        self.mode = mode
        self.pid = int(pid if pid is not None else os.getpid())
        self.host = socket.gethostname()
        self.execution_id = execution_id
        self.run_id = run_id or uuid.uuid4().hex
        self.fencing_token: int | None = None
        self.file_id: str | None = None
        self._held = False

    def inspect(self) -> LockView:
        if self.store is not None:
            return self._inspect_remote()
        return inspect_lock(self.path)

    def _inspect_remote(self) -> LockView:
        assert self.store is not None
        matches = self.store.list_by_name(RESERVED_LOCK_NAME, self.folder_id)
        if len(matches) > 1:
            return LockView(
                path=RESERVED_LOCK_NAME,
                exists=True,
                corrupt=True,
                corrupt_reason=f"duplicate MASTER_LOCK.json objects: {[m.file_id for m in matches]}",
                duplicate_ids=[m.file_id for m in matches],
            )
        if not matches:
            return LockView(path=RESERVED_LOCK_NAME, exists=False)
        obj = matches[0]
        try:
            raw = self.store.backend.read_bytes(obj.file_id).decode("utf-8")
            payload = json_loads_strict(raw)
        except Exception as exc:  # noqa: BLE001 — any decode/JSON issue is corrupt
            return LockView(
                path=RESERVED_LOCK_NAME, exists=True, corrupt=True,
                corrupt_reason=f"unreadable/corrupt JSON: {exc}",
                file_id=obj.file_id,
            )
        view = inspect_payload(payload, path=RESERVED_LOCK_NAME, file_id=obj.file_id)
        return view

    def _refuse_isolated_write_local(self) -> None:
        if self.mode != "isolated":
            return
        if self.path.name == RESERVED_LOCK_NAME and self.store is None:
            # Isolated local tests must use a non-reserved name unless a Drive
            # isolated root is in use.
            raise IsolatedModeError(
                f"isolated mode refuses to write {self.path}: default is read-only "
                "for Codex MASTER_LOCK.json. Use an isolated Drive root or "
                "mode='takeover' with --authorize-takeover."
            )

    def acquire(
        self,
        *,
        authorize_takeover: bool = False,
        target_file: str | None = None,
        master_pass_files_before: int | None = None,
    ) -> dict[str, Any]:
        production_name = self.path.name == RESERVED_LOCK_NAME and self.store is None
        if self.mode == "isolated" and production_name:
            raise IsolatedModeError(
                f"isolated mode cannot acquire production lock {self.path}. "
                "Codex MASTER remains untouched."
            )
        view = self.inspect()
        if view.corrupt:
            raise LockCorruptError(
                f"refusing to acquire a corrupt MASTER_LOCK.json ({view.corrupt_reason}). "
                "Fail-closed: corrupt/unreadable locks are never treated as expired."
            )
        if view.duplicate_ids:
            raise LockCorruptError(
                f"duplicate MASTER_LOCK.json on Drive: {view.duplicate_ids}; fail-closed."
            )
        if view.active_non_expired:
            same_holder = (
                view.owner == self.holder
                and view.payload is not None
                and (
                    view.run_id == self.run_id
                    or int((view.payload or {}).get("pid") or 0) == self.pid
                )
            )
            if same_holder:
                return self.heartbeat()
            raise TakeoverRefused(
                f"refusing to touch active non-expired lock at {view.path} "
                f"(owner={view.owner!r} expires_at={view.expires_at!r} "
                f"run_id={view.run_id!r} fencing_token={view.fencing_token!r}). "
                f"authorize_takeover={authorize_takeover}."
            )
        if self.store is None and production_name and not authorize_takeover:
            raise TakeoverRefused(
                f"refusing to acquire {self.path} without --authorize-takeover "
                f"(existing status={view.status!r} expired={view.expired})."
            )
        if self.store is None:
            self._refuse_isolated_write_local()
        # Isolated Drive roots may write MASTER_LOCK.json *inside the isolated
        # folder* (never a Codex reserved folder — GoogleDriveStore already guards).
        next_token = (view.fencing_token or 0) + 1
        now = utc_now()
        payload = {
            "lock_version": LOCK_VERSION,
            "status": "ACTIVE",
            "owner": self.holder,
            "execution_id": self.execution_id or f"{self.holder}_{now.strftime('%Y%m%dT%H%M%SZ')}",
            "run_id": self.run_id,
            "fencing_token": next_token,
            "acquired_at": _iso(now),
            "expires_at": _iso(now + timedelta(seconds=self.lease_seconds)),
            "heartbeat_at": _iso(now),
            "pid": self.pid,
            "host": self.host,
            "target_file": target_file,
            "master_pass_files_before": master_pass_files_before,
            "mode": self.mode,
            "stolen_from": None if not view.exists else {
                "owner": view.owner,
                "status": view.status,
                "expires_at": view.expires_at,
                "run_id": view.run_id,
                "fencing_token": view.fencing_token,
            },
        }
        self._write_payload(payload, file_id=view.file_id)
        # Post-write read-back and duplicate detection.
        confirm = self.inspect()
        if confirm.corrupt:
            raise LockCorruptError(f"lock read-back is corrupt: {confirm.corrupt_reason}")
        if confirm.duplicate_ids:
            raise LockCorruptError(f"lock write created duplicates: {confirm.duplicate_ids}")
        if confirm.run_id != self.run_id or confirm.fencing_token != next_token:
            raise FenceError(
                f"lock read-back fencing mismatch: remote token={confirm.fencing_token} "
                f"run_id={confirm.run_id} expected token={next_token} run_id={self.run_id}"
            )
        self.fencing_token = next_token
        self.execution_id = payload["execution_id"]
        self.file_id = confirm.file_id
        self._held = True
        return payload

    def _write_payload(self, payload: dict[str, Any], *, file_id: str | None) -> None:
        if self.store is not None:
            obj = self.store.upload_json(payload, RESERVED_LOCK_NAME, folder_id=self.folder_id)
            self.file_id = obj.file_id
            return
        atomic_write_json(self.path, payload)

    def heartbeat(self) -> dict[str, Any]:
        view = self.inspect()
        if view.corrupt:
            raise LockCorruptError(f"cannot heartbeat corrupt lock: {view.corrupt_reason}")
        if not view.exists or view.payload is None:
            raise TakeoverRefused("cannot heartbeat missing lock")
        if view.owner != self.holder:
            raise TakeoverRefused(f"cannot heartbeat lock not owned by {self.holder}")
        if view.run_id and view.run_id != self.run_id:
            raise FenceError(f"cannot heartbeat lock run_id={view.run_id} (ours={self.run_id})")
        now = utc_now()
        payload = dict(view.payload)
        payload["heartbeat_at"] = _iso(now)
        payload["expires_at"] = _iso(now + timedelta(seconds=self.lease_seconds))
        payload["status"] = "ACTIVE"
        payload["fencing_token"] = view.fencing_token or self.fencing_token or 1
        payload["run_id"] = self.run_id
        self._write_payload(payload, file_id=view.file_id)
        self.fencing_token = int(payload["fencing_token"])
        self._held = True
        return payload

    def assert_fence(self) -> LockView:
        """Re-read the remote lock and require our fencing token / run_id."""
        view = self.inspect()
        if view.corrupt:
            raise LockCorruptError(f"fence check hit corrupt lock: {view.corrupt_reason}")
        if not view.exists or not view.active_non_expired:
            raise FenceError(
                f"fence check failed: lock missing or not active (status={view.status!r} expired={view.expired})"
            )
        if view.run_id != self.run_id or view.fencing_token != self.fencing_token:
            raise FenceError(
                f"fencing_token mismatch: remote=({view.run_id},{view.fencing_token}) "
                f"local=({self.run_id},{self.fencing_token})"
            )
        return view

    def release(self) -> None:
        view = self.inspect()
        if not view.exists or view.payload is None:
            self._held = False
            return
        if view.corrupt:
            raise LockCorruptError(f"refusing to rewrite a corrupt lock on release: {view.corrupt_reason}")
        if view.owner != self.holder or (view.run_id and view.run_id != self.run_id):
            raise TakeoverRefused(f"refusing to release lock not owned by {self.holder}/{self.run_id}")
        now = utc_now()
        payload = dict(view.payload)
        payload["status"] = "RELEASED"
        payload["released_at"] = _iso(now)
        payload["expires_at"] = _iso(now)
        self._write_payload(payload, file_id=view.file_id)
        self._held = False
