"""Exclusive MASTER_LOCK.json manager with a fail-closed takeover guard.

Default mode is ``isolated``: the pipeline may inspect a Codex lock (read-only)
but will never create, renew, or overwrite ``MASTER_LOCK.json``. Acquiring the
production Codex lock requires both:

* ``--authorize-takeover`` (explicit operator authorization), and
* verification that no *active non-expired* Codex lock is present.

An active, non-expired Codex lock is never stolen, even with
``--authorize-takeover``. A stale / expired lock may be replaced only after
authorization. Heartbeats extend the lease of a lock this process already holds.
"""

from __future__ import annotations

import os
import socket
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from futodds.parquet_master.atomic import atomic_write_json, read_json
from futodds.parquet_master.errors import IsolatedModeError, TakeoverRefused

LOCK_VERSION = "MASTER_UNIFIED_V2"
DEFAULT_HOLDER = "GROK_PARQUET_MASTER"
DEFAULT_LEASE_SECONDS = 7200
RESERVED_LOCK_NAME = "MASTER_LOCK.json"

# Path fragments that identify the production Codex MASTER area. Isolated
# work directories must not match these unless they also contain an
# explicit isolation marker (isolated / bench / parquet_master_bench).
_CODEX_HINTS = (
    "/lossless_products",
    "loss_less_products",  # typo-safe
    "/master_lock.json",
)


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def parse_ts(value: Any) -> datetime | None:
    if not value:
        return None
    text = str(value).strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def looks_like_codex_master_path(path: Path) -> bool:
    """True for a reserved production Codex MASTER lock path.

    The reserved file name ``MASTER_LOCK.json`` is always treated as a
    production lock. Isolated runs must use a different file name (for
    example ``ISOLATED_LOCK.json``) so Codex MASTER cannot be touched by
    accident, including when tests run under a ``/tmp/pytest-...`` path.
    """
    if path.name == RESERVED_LOCK_NAME:
        return True
    lowered = str(path).replace("\\", "/").lower()
    if "lossless_products" in lowered:
        return True
    return False


@dataclass(frozen=True)
class LockView:
    path: Path
    exists: bool
    status: str | None = None
    owner: str | None = None
    execution_id: str | None = None
    acquired_at: str | None = None
    expires_at: str | None = None
    target_file: str | None = None
    payload: dict[str, Any] | None = None
    expired: bool = True
    active_non_expired: bool = False
    read_only: bool = True

    def to_dict(self) -> dict[str, Any]:
        return {
            "path": str(self.path),
            "exists": self.exists,
            "status": self.status,
            "owner": self.owner,
            "execution_id": self.execution_id,
            "acquired_at": self.acquired_at,
            "expires_at": self.expires_at,
            "target_file": self.target_file,
            "expired": self.expired,
            "active_non_expired": self.active_non_expired,
            "read_only": self.read_only,
            "payload": self.payload,
        }


def inspect_lock(path: Path | str) -> LockView:
    """Read-only inspection. Never creates or mutates the file."""
    path = Path(path)
    if not path.exists():
        return LockView(path=path, exists=False, expired=True, active_non_expired=False)
    try:
        payload = read_json(path)
    except (OSError, ValueError):
        return LockView(path=path, exists=True, status="UNREADABLE", expired=True)
    if not isinstance(payload, dict):
        return LockView(path=path, exists=True, status="UNREADABLE", expired=True)
    status = payload.get("status")
    expires = parse_ts(payload.get("expires_at"))
    now = utc_now()
    expired = True if expires is None else expires <= now
    active = str(status).upper() == "ACTIVE"
    return LockView(
        path=path,
        exists=True,
        status=None if status is None else str(status),
        owner=payload.get("owner"),
        execution_id=payload.get("execution_id"),
        acquired_at=payload.get("acquired_at"),
        expires_at=payload.get("expires_at"),
        target_file=payload.get("target_file"),
        payload=payload,
        expired=expired,
        active_non_expired=bool(active and not expired),
    )


class MasterLock:
    """Exclusive lock with lease, heartbeat, and fail-closed takeover."""

    def __init__(
        self,
        path: str | Path,
        *,
        holder: str = DEFAULT_HOLDER,
        lease_seconds: int = DEFAULT_LEASE_SECONDS,
        mode: str = "isolated",
        pid: int | None = None,
        execution_id: str | None = None,
    ) -> None:
        self.path = Path(path)
        self.holder = holder
        self.lease_seconds = int(lease_seconds)
        self.mode = mode
        self.pid = int(pid if pid is not None else os.getpid())
        self.host = socket.gethostname()
        self.execution_id = execution_id
        self._held = False

    def inspect(self) -> LockView:
        return inspect_lock(self.path)

    def _refuse_isolated_write(self) -> None:
        if self.mode != "isolated":
            return
        if looks_like_codex_master_path(self.path) or self.path.name == RESERVED_LOCK_NAME:
            raise IsolatedModeError(
                f"isolated mode refuses to write {self.path}: default is read-only "
                "for Codex MASTER_LOCK.json. Pass mode='takeover' and --authorize-takeover."
            )

    def acquire(
        self,
        *,
        authorize_takeover: bool = False,
        target_file: str | None = None,
        master_pass_files_before: int | None = None,
    ) -> dict[str, Any]:
        """Acquire the lock or refuse fail-closed.

        Rules:
        - isolated mode + production-looking path → IsolatedModeError (no write)
        - production path without ``authorize_takeover`` → TakeoverRefused
        - existing *active non-expired* lock owned by someone else → TakeoverRefused
          even when ``authorize_takeover`` is true
        - stale / expired lock may be replaced only with ``authorize_takeover``
          (or when the path is an isolated test lock we ourselves manage)
        """
        production = looks_like_codex_master_path(self.path)
        if self.mode == "isolated" and production:
            raise IsolatedModeError(
                f"isolated mode cannot acquire production lock {self.path}. "
                "Codex MASTER remains untouched."
            )
        view = inspect_lock(self.path)
        if view.active_non_expired:
            same_holder = (
                view.owner == self.holder
                and view.payload is not None
                and int(view.payload.get("pid") or 0) == self.pid
            )
            if same_holder:
                return self.heartbeat()
            # Fail-closed: never touch an active non-expired foreign lock.
            raise TakeoverRefused(
                f"refusing to touch active non-expired lock at {self.path} "
                f"(owner={view.owner!r} expires_at={view.expires_at!r} "
                f"status={view.status!r}). authorize_takeover={authorize_takeover}."
            )
        if production and not authorize_takeover:
            raise TakeoverRefused(
                f"refusing to acquire {self.path} without --authorize-takeover "
                f"(existing status={view.status!r} expired={view.expired})."
            )
        if view.exists and not view.expired and view.status and str(view.status).upper() == "ACTIVE":
            # Defensive: active_non_expired already covers this, kept explicit.
            raise TakeoverRefused(f"active lock still present at {self.path}")
        if self.mode == "isolated":
            self._refuse_isolated_write()
        now = utc_now()
        payload = {
            "lock_version": LOCK_VERSION,
            "status": "ACTIVE",
            "owner": self.holder,
            "execution_id": self.execution_id or f"{self.holder}_{now.strftime('%Y%m%dT%H%M%SZ')}",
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
            },
        }
        atomic_write_json(self.path, payload)
        self._held = True
        self.execution_id = payload["execution_id"]
        return payload

    def heartbeat(self) -> dict[str, Any]:
        if not self.path.exists():
            raise TakeoverRefused(f"cannot heartbeat missing lock {self.path}")
        current = read_json(self.path)
        if not isinstance(current, dict) or current.get("owner") != self.holder:
            raise TakeoverRefused(f"cannot heartbeat lock not owned by {self.holder}")
        if int(current.get("pid") or 0) not in {0, self.pid}:
            raise TakeoverRefused("cannot heartbeat lock owned by a different pid")
        now = utc_now()
        current["heartbeat_at"] = _iso(now)
        current["expires_at"] = _iso(now + timedelta(seconds=self.lease_seconds))
        current["status"] = "ACTIVE"
        atomic_write_json(self.path, current)
        self._held = True
        return current

    def release(self) -> None:
        if not self.path.exists():
            self._held = False
            return
        try:
            current = read_json(self.path)
        except (OSError, ValueError):
            self._held = False
            return
        if not isinstance(current, dict):
            self._held = False
            return
        if current.get("owner") != self.holder or int(current.get("pid") or 0) != self.pid:
            # Fail-closed: do not delete someone else's lock.
            raise TakeoverRefused(f"refusing to release lock not owned by {self.holder}/{self.pid}")
        now = utc_now()
        current["status"] = "RELEASED"
        current["released_at"] = _iso(now)
        current["expires_at"] = _iso(now)
        atomic_write_json(self.path, current)
        self._held = False
