"""Distributed MASTER_LOCK.json with fencing and fail-closed corruption handling.

The production lock lives on Google Drive so two agents on different machines
cannot both believe they hold it. Acquisition uses a create-only ticket
(unique name via ``files.create``) and elects the winner by
``(createdTime, id)``. Updates of an existing ``MASTER_LOCK.json`` use
If-Match / etag (``update_if_match``). PID is never identity; ``run_id`` is
mandatory and globally unique across hosts. Checkpoint and product commits
carry the fencing token and are themselves conditional (CAS).

Unreadable JSON, missing required fields, or an unparseable ``expires_at``
are CORRUPT — never expired — and block acquisition.
"""

from __future__ import annotations

import os
import re
import socket
import subprocess
import sys
import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path
from typing import Any

from futodds.parquet_master.atomic import atomic_write_json, read_json
from futodds.parquet_master.config import REQUIRED_LOCK_FIELDS, RESERVED_LOCK_NAME
from futodds.parquet_master.errors import (
    FenceError,
    IsolatedModeError,
    LockCorruptError,
    PreconditionFailed,
    TakeoverRefused,
)
from futodds.parquet_master.drive import GoogleDriveStore, LocalDirBackend, RemoteObject

LOCK_VERSION = "MASTER_UNIFIED_V2"
DEFAULT_HOLDER = "GROK_PARQUET_MASTER"
DEFAULT_LEASE_SECONDS = 7200
# A lock whose last heartbeat is older than this is treated as expired so a
# crashed holder (SIGKILL, machine death) can be resumed from another checkout.
STALE_HEARTBEAT_SECONDS = 600
TICKET_PREFIX = "MASTER_LOCK_ACQUIRE__"
DEFAULT_TICKET_SETTLE_SEC = 0.0
DEFAULT_TICKET_LIST_ATTEMPTS = 3


@lru_cache(maxsize=1)
def _windows_boot_id() -> str:
    """Stable startup identity across processes; successful queries only are cached."""
    system_root = os.environ.get("SystemRoot")
    if not system_root:
        raise OSError("SystemRoot unavailable")
    powershell = Path(system_root) / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
    if not powershell.is_absolute():
        raise OSError("SystemRoot must be absolute")
    # Use the provider's recorded boot time, not wall-clock minus uptime (which
    # can drift across processes). Use UTC FILETIME with invariant formatting
    # to avoid locale, date rendering and newline differences.
    command = (
        "$ErrorActionPreference='Stop'; "
        "$boot=(Get-CimInstance -ClassName Win32_OperatingSystem -Property LastBootUpTime).LastBootUpTime; "
        "if ($null -eq $boot) { throw 'LastBootUpTime unavailable' }; "
        "$boot.ToFileTimeUtc().ToString([System.Globalization.CultureInfo]::InvariantCulture)"
    )
    result = subprocess.run(
        [str(powershell), "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", command],
        capture_output=True,
        check=True,
        timeout=15,
    )
    value = result.stdout.strip()
    if not re.fullmatch(rb"[1-9][0-9]{0,18}", value) or int(value) > 2**63 - 1:
        raise ValueError("invalid Windows boot FILETIME")
    return f"win-boot-{value.decode('ascii')}"


def read_boot_id() -> str:
    """Best-effort boot / machine identity; never used alone as the run id."""
    if sys.platform == "win32":
        try:
            return _windows_boot_id()
        except (OSError, ValueError, subprocess.SubprocessError):
            # Diagnostics must not prevent read-only inspection. "Unknown" is
            # never proof of a restart or used by itself to infer lock ownership.
            return "boot-unknown"
    for candidate in (Path("/proc/sys/kernel/random/boot_id"), Path("/etc/machine-id")):
        try:
            text = candidate.read_text(encoding="utf-8").strip()
            if text:
                return text.split()[0][:64]
        except OSError:
            continue
    return "boot-unknown"


def make_run_id(*, host: str | None = None, boot_id: str | None = None, entropy: str | None = None) -> str:
    """Globally unique run id: uuid4 + hostname + boot id. PID is never included."""
    host = (host or socket.gethostname() or "unknown-host").replace(":", "_")
    boot = boot_id if boot_id is not None else read_boot_id()
    boot = (boot or "boot-unknown").replace(":", "_")
    entropy = entropy or uuid.uuid4().hex
    return f"{entropy}:{host}:{boot}"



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
    etag: str | None = None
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
            "etag": self.etag,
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
        ticket_settle_sec: float | None = None,
        ticket_list_attempts: int | None = None,
    ) -> None:
        self.path = Path(path) if path is not None else Path(RESERVED_LOCK_NAME)
        self.store = store
        self.folder_id = folder_id or (store.root_folder_id if store is not None else None)
        self.holder = holder
        self.lease_seconds = int(lease_seconds)
        self.mode = mode
        self.pid = int(pid if pid is not None else os.getpid())  # diagnostic only; never identity
        self.host = socket.gethostname()
        self.boot_id = read_boot_id()
        self.execution_id = execution_id
        self.run_id = run_id or make_run_id(host=self.host, boot_id=self.boot_id)
        if not self.run_id or not str(self.run_id).strip():
            raise LockCorruptError("run_id is mandatory and must be non-empty")
        self.fencing_token: int | None = None
        self.file_id: str | None = None
        self.etag: str | None = None
        self._held = False
        self.ticket_settle_sec = float(
            DEFAULT_TICKET_SETTLE_SEC if ticket_settle_sec is None else ticket_settle_sec
        )
        self.ticket_list_attempts = int(
            DEFAULT_TICKET_LIST_ATTEMPTS if ticket_list_attempts is None else ticket_list_attempts
        )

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
        view.etag = obj.etag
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
            # Identity is run_id only. PID is never identity (two hosts can share a PID).
            same_holder = bool(view.run_id) and view.run_id == self.run_id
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
        if self.store is not None:
            return self._acquire_remote_atomic(
                view,
                target_file=target_file,
                master_pass_files_before=master_pass_files_before,
            )
        return self._acquire_local(
            view,
            target_file=target_file,
            master_pass_files_before=master_pass_files_before,
        )

    def _new_payload(
        self,
        view: LockView,
        *,
        next_token: int,
        target_file: str | None,
        master_pass_files_before: int | None,
    ) -> dict[str, Any]:
        now = utc_now()
        return {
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
            "boot_id": self.boot_id,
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

    def _confirm(self, expected_token: int) -> LockView:
        confirm = self.inspect()
        if confirm.corrupt:
            raise LockCorruptError(f"lock read-back is corrupt: {confirm.corrupt_reason}")
        if confirm.duplicate_ids:
            raise LockCorruptError(f"lock write created duplicates: {confirm.duplicate_ids}")
        if confirm.run_id != self.run_id or confirm.fencing_token != expected_token:
            raise FenceError(
                f"lock read-back fencing mismatch: remote token={confirm.fencing_token} "
                f"run_id={confirm.run_id} expected token={expected_token} run_id={self.run_id}"
            )
        self.fencing_token = expected_token
        self.file_id = confirm.file_id
        self.etag = confirm.etag
        self._held = True
        return confirm

    def _list_tickets(self) -> list:
        assert self.store is not None
        return [
            o for o in self.store.list_folder(self.folder_id)
            if o.name.startswith(TICKET_PREFIX) and not o.trashed
        ]

    def _elect_ticket(self, tickets: list, our_id: str):
        visible = [t for t in tickets if t.file_id]
        if not any(t.file_id == our_id for t in visible):
            return None
        def key(t):
            return (t.created_time or "9999-99-99T99:99:99Z", t.file_id or "")
        return min(visible, key=key)

    def _stable_tickets(self, our_id: str):
        prev = None
        last = []
        attempts = max(1, self.ticket_list_attempts)
        for _ in range(attempts):
            last = self._list_tickets()
            ids = tuple(sorted(t.file_id for t in last if t.file_id))
            if our_id in ids and prev == ids:
                return last
            prev = ids
            if self.ticket_settle_sec > 0:
                time.sleep(self.ticket_settle_sec)
        return last


    @staticmethod
    def _local_ticket_generation(view: LockView) -> dict[str, Any]:
        return {"lock_id": view.file_id, "lock_etag": view.etag, "fencing_token": view.fencing_token}

    def _tickets_for_generation(self, tickets: list, view) -> list:
        """Ignore tickets that belonged to a previous lock generation.

        A ticket is current if there is no canonical lock yet, or if its
        createdTime is strictly after the lock file's last write (modifiedTime
        or createdTime). Tickets from a prior election or an expired holder
        must not beat a new acquirer.
        """
        if self.store is None:
            return list(tickets)
        local = isinstance(self.store.backend, LocalDirBackend)
        expected = self._local_ticket_generation(view)
        legacy = []
        current = []
        if local:
            # Windows can report equal (or rounded) create/modify timestamps
            # for adjacent filesystem writes. Bind isolated filesystem tickets
            # to the observed lock version, without weakening remote election.
            for ticket in tickets:
                body = self.store.read_json(ticket.file_id)
                if not isinstance(body, dict):
                    raise LockCorruptError("isolated acquisition ticket is not a JSON object")
                if "local_lock_generation" not in body:
                    legacy.append(ticket)
                elif body["local_lock_generation"] == expected:
                    current.append(ticket)
            tickets = legacy
        if not view.exists or not view.file_id:
            return [*current, *tickets]
        try:
            lock_obj = self.store.backend.get(view.file_id)
        except Exception:
            return list(tickets)
        cutoff = lock_obj.modified_time or lock_obj.created_time or ""
        return [*current, *(t for t in tickets if (t.created_time or "") > cutoff)]

    def _acquire_remote_atomic(
        self,
        view: LockView,
        *,
        target_file: str | None,
        master_pass_files_before: int | None,
    ) -> dict[str, Any]:
        """Create-only ticket + deterministic election + If-Match CAS on the lock body."""
        assert self.store is not None
        # Unique name per acquire attempt so the same authorized successor_run_id
        # can re-acquire after release/crash. Election and generation filtering
        # are unchanged; run_id stays in the ticket body.
        ticket_name = f"{TICKET_PREFIX}{uuid.uuid4().hex}.json"
        ticket_body = {
            "run_id": self.run_id,
            "host": self.host,
            "boot_id": self.boot_id,
            "pid": self.pid,
            "holder": self.holder,
            "issued_at": _iso(utc_now()),
        }
        local = isinstance(self.store.backend, LocalDirBackend)
        if local:
            ticket_body["local_lock_generation"] = self._local_ticket_generation(view)
        try:
            ticket = self.store.create_exclusive_json(ticket_body, ticket_name, folder_id=self.folder_id)
        except Exception as exc:  # full random UUID per attempt
            raise TakeoverRefused(f"failed to create acquire ticket {ticket_name}: {exc}") from exc

        tickets = self._stable_tickets(ticket.file_id)
        view2 = self.inspect()
        tickets = self._tickets_for_generation(tickets, view2)
        if view2.corrupt:
            raise LockCorruptError(f"lock became corrupt during acquire: {view2.corrupt_reason}")
        if view2.active_non_expired and view2.run_id != self.run_id:
            raise TakeoverRefused(
                f"refusing to touch active non-expired lock at {view2.path} "
                f"(owner={view2.owner!r} run_id={view2.run_id!r} fencing_token={view2.fencing_token!r})"
            )
        winner = self._elect_ticket(tickets, ticket.file_id)
        if winner is None or winner.file_id != ticket.file_id:
            raise TakeoverRefused(
                f"lost ticket election for {ticket_name}; winner="
                f"{None if winner is None else (winner.name, winner.file_id, winner.created_time)}"
            )

        # Re-elect after a final list in case a earlier ticket appeared (stale-list residual).
        tickets = self._tickets_for_generation(self._list_tickets(), view2)
        winner = self._elect_ticket(tickets, ticket.file_id)
        if winner is None or winner.file_id != ticket.file_id:
            raise TakeoverRefused("lost ticket election on re-list; residual listing window closed against us")

        # Snapshot the lock's last write time *before* we CAS so the post-write
        # re-list can still distinguish this generation's tickets from earlier ones.
        pre_write_cutoff = ""
        if view2.file_id and self.store is not None:
            try:
                lock_obj = self.store.backend.get(view2.file_id)
                pre_write_cutoff = lock_obj.modified_time or lock_obj.created_time or ""
            except Exception:
                pre_write_cutoff = ""

        next_token = (view2.fencing_token or 0) + 1
        payload = self._new_payload(
            view2, next_token=next_token, target_file=target_file,
            master_pass_files_before=master_pass_files_before,
        )
        try:
            if view2.file_id and view2.etag:
                obj = self.store.update_json_if_match(
                    payload, RESERVED_LOCK_NAME, file_id=view2.file_id, etag=view2.etag,
                    folder_id=self.folder_id,
                )
            elif view2.file_id and not view2.etag:
                raise FenceError(
                    "refusing unconditional overwrite of existing MASTER_LOCK.json; etag required"
                )
            else:
                obj = self.store.create_exclusive_json(
                    payload, RESERVED_LOCK_NAME, folder_id=self.folder_id
                )
        except PreconditionFailed as exc:
            raise TakeoverRefused(f"lost If-Match CAS on MASTER_LOCK.json: {exc}") from exc
        except Exception as exc:
            # A concurrent first-create of the canonical lock file.
            if "already exists" in str(exc) or "create_exclusive" in str(exc) or "lost post-create election" in str(exc):
                raise TakeoverRefused(f"lost exclusive create of MASTER_LOCK.json: {exc}") from exc
            raise

        self.execution_id = payload["execution_id"]
        self.file_id = obj.file_id
        self.etag = obj.etag
        confirm = self._confirm(next_token)
        # Post-write re-list uses the *pre-write* cutoff so earlier-generation
        # tickets (previous holders) cannot steal the election, while a
        # previously-invisible earlier ticket from *this* generation still aborts us.
        if local:
            # Keep the pre-write generation without re-reading the modified
            # lock for the timestamp cutoff of legacy filesystem tickets.
            tickets = []
            expected = self._local_ticket_generation(view2)
            for t in self._list_tickets():
                body = self.store.read_json(t.file_id)
                if not isinstance(body, dict):
                    raise LockCorruptError("isolated acquisition ticket is not a JSON object")
                if (body.get("local_lock_generation") == expected or
                    ("local_lock_generation" not in body and (t.created_time or "") > pre_write_cutoff)):
                    tickets.append(t)
        else:
            tickets = [t for t in self._list_tickets() if (t.created_time or "") > pre_write_cutoff]
        winner = self._elect_ticket(tickets, ticket.file_id)
        if winner is not None and winner.file_id != ticket.file_id:
            raise TakeoverRefused(
                "post-write re-list found an earlier acquire ticket; aborting so the earlier writer can win"
            )
        return payload

    def _acquire_local(
        self,
        view: LockView,
        *,
        target_file: str | None,
        master_pass_files_before: int | None,
    ) -> dict[str, Any]:
        """Local-file acquire: flock serializes the read-modify-write on one host."""
        self._refuse_isolated_write_local()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        flock_path = self.path.with_suffix(self.path.suffix + ".flock")
        with flock_path.open("a+") as fh:
            if sys.platform == "win32":
                import msvcrt

                fh.seek(0)
                if fh.read(1) == "":
                    fh.write("\\0")
                    fh.flush()
                fh.seek(0)
                msvcrt.locking(fh.fileno(), msvcrt.LK_LOCK, 1)
            else:
                import fcntl

                fcntl.flock(fh, fcntl.LOCK_EX)
            view = inspect_lock(self.path)
            if view.corrupt:
                raise LockCorruptError(
                    f"refusing to acquire a corrupt MASTER_LOCK.json ({view.corrupt_reason}). "
                    "Fail-closed: corrupt/unreadable locks are never treated as expired."
                )
            if view.active_non_expired:
                same_holder = bool(view.run_id) and view.run_id == self.run_id
                if same_holder:
                    return self.heartbeat()
                raise TakeoverRefused(
                    f"refusing to touch active non-expired lock at {view.path} "
                    f"(owner={view.owner!r} expires_at={view.expires_at!r} "
                    f"run_id={view.run_id!r} fencing_token={view.fencing_token!r})."
                )
            next_token = (view.fencing_token or 0) + 1
            payload = self._new_payload(
                view, next_token=next_token, target_file=target_file,
                master_pass_files_before=master_pass_files_before,
            )
            atomic_write_json(self.path, payload)
        self.execution_id = payload["execution_id"]
        self._confirm(next_token)
        return payload

    def _write_payload(
        self, payload: dict[str, Any], *, file_id: str | None, etag: str | None = None, exclusive: bool = False
    ) -> None:
        if self.store is not None:
            if exclusive or not file_id:
                obj = self.store.create_exclusive_json(payload, RESERVED_LOCK_NAME, folder_id=self.folder_id)
            else:
                if not etag:
                    raise FenceError(
                        "refusing unconditional overwrite of MASTER_LOCK.json; etag/If-Match is required"
                    )
                obj = self.store.update_json_if_match(
                    payload, RESERVED_LOCK_NAME, file_id=file_id, etag=etag, folder_id=self.folder_id
                )
            self.file_id = obj.file_id
            self.etag = obj.etag
            return
        atomic_write_json(self.path, payload)


    def heartbeat(self) -> dict[str, Any]:
        view = self.inspect()
        if view.corrupt:
            raise LockCorruptError(f"cannot heartbeat corrupt lock: {view.corrupt_reason}")
        if not view.exists or view.payload is None:
            raise TakeoverRefused("cannot heartbeat missing lock")
        if not view.run_id or view.run_id != self.run_id:
            raise FenceError(f"cannot heartbeat lock run_id={view.run_id} (ours={self.run_id}); PID is not identity")
        if self.fencing_token is not None and view.fencing_token is not None and view.fencing_token > self.fencing_token:
            raise FenceError(
                f"cannot heartbeat: remote fencing_token {view.fencing_token} > local {self.fencing_token}"
            )
        now = utc_now()
        payload = dict(view.payload)
        payload["heartbeat_at"] = _iso(now)
        payload["expires_at"] = _iso(now + timedelta(seconds=self.lease_seconds))
        payload["status"] = "ACTIVE"
        payload["fencing_token"] = view.fencing_token or self.fencing_token or 1
        payload["run_id"] = self.run_id
        try:
            self._write_payload(payload, file_id=view.file_id, etag=view.etag)
        except PreconditionFailed as exc:
            raise FenceError(f"heartbeat lost If-Match CAS: {exc}") from exc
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
        if not view.run_id or view.run_id != self.run_id:
            raise TakeoverRefused(f"refusing to release lock not owned by run_id={self.run_id}")
        now = utc_now()
        payload = dict(view.payload)
        payload["status"] = "RELEASED"
        payload["released_at"] = _iso(now)
        payload["expires_at"] = _iso(now)
        try:
            self._write_payload(payload, file_id=view.file_id, etag=view.etag)
        except PreconditionFailed as exc:
            raise FenceError(f"release lost If-Match CAS: {exc}") from exc
        self._held = False
