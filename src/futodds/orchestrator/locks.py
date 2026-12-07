"""Orchestrator lock file with stale-lock detection.

The lock is independent of Codex ``MASTER_LOCK.json``. This module refuses
to create or overwrite a Codex MASTER lock.
"""

from __future__ import annotations

import os
import socket
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from futodds.orchestrator.atomic import atomic_write_json, read_json
from futodds.orchestrator.checkpoint import FORBIDDEN_LEDGER_NAMES, assert_not_codex_master_path
from futodds.orchestrator.errors import CodexMasterWriteError, LockError

DEFAULT_STALE_SECONDS = 3600


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _windows_pid_is_alive(pid: int, api) -> bool:
    # POSIX kill(pid, 0) is not a probe on Windows: zero is CTRL_C_EVENT.
    # A process becomes signaled on exit; request only SYNCHRONIZE access.
    if not 0 < pid <= 0xFFFFFFFF:
        return False
    try:
        handle = api.OpenProcess(0x00100000, False, pid)  # SYNCHRONIZE
    except OSError as exc:
        # ERROR_INVALID_PARAMETER: PID does not identify a process. Access
        # denied or an unknown OS error must not make a lock available.
        return getattr(exc, "winerror", None) != 87
    try:
        return api.WaitForSingleObject(handle, 0) != 0  # WAIT_OBJECT_0 = exited
    except OSError:
        return True
    finally:
        api.CloseHandle(handle)


def _pid_is_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    if sys.platform == "win32":
        import _winapi

        return _windows_pid_is_alive(pid, _winapi)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        # Process exists but we cannot signal it — treat as alive.
        return True
    except OSError:
        return False
    return True


class PipelineLock:
    """Exclusive lock for a single orchestrator work directory."""

    def __init__(
        self,
        path: str | Path,
        *,
        stale_seconds: int = DEFAULT_STALE_SECONDS,
        owner: str = "futodds-orchestrator",
        pid: int | None = None,
    ) -> None:
        self.path = Path(path)
        assert_not_codex_master_path(self.path)
        if self.path.name in FORBIDDEN_LEDGER_NAMES or self.path.name == "MASTER_LOCK.json":
            raise CodexMasterWriteError(
                f"Refusing lock path {str(self.path)!r}: reserved for Codex Parquet MASTER."
            )
        self.stale_seconds = int(stale_seconds)
        self.owner = owner
        self.pid = int(pid if pid is not None else os.getpid())
        self.host = socket.gethostname()
        self._held = False
        self._fd: int | None = None

    def _read(self) -> dict[str, Any] | None:
        if not self.path.exists():
            return None
        try:
            data = read_json(self.path)
        except (OSError, ValueError):
            return None
        return data if isinstance(data, dict) else None

    def is_stale(self, data: dict[str, Any] | None = None) -> bool:
        data = data if data is not None else self._read()
        if not data:
            return True
        pid = int(data.get("pid") or 0)
        if pid and _pid_is_alive(pid):
            acquired = data.get("acquired_at")
            if acquired:
                try:
                    started = datetime.fromisoformat(str(acquired).replace("Z", "+00:00"))
                    age = (_utc_now() - started).total_seconds()
                    # A live holder is never stale, regardless of age.
                    return False
                except ValueError:
                    return False
            return False
        # Dead (or unreadable) holder: stale if missing timestamp or older than timeout.
        acquired = data.get("acquired_at")
        if not acquired:
            return True
        try:
            started = datetime.fromisoformat(str(acquired).replace("Z", "+00:00"))
        except ValueError:
            return True
        age = (_utc_now() - started).total_seconds()
        return age >= self.stale_seconds or True  # dead pid is always stealable

    def acquire(self, *, stage: str = "run-all") -> dict[str, Any]:
        assert_not_codex_master_path(self.path)
        if self._held:
            raise LockError("This orchestrator lock instance is already held.")
        if sys.platform.startswith("linux"):
            import fcntl

            self.path.parent.mkdir(parents=True, exist_ok=True)
            guard_path = self.path.with_name(self.path.name + ".writer")
            # A stable inode stays in the work directory across lock handoffs.
            # Unlinking it would let contenders flock two different inodes.
            fd = os.open(guard_path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                os.close(fd)
                raise LockError("Orchestrator lock is held by another local writer.") from exc
            except BaseException:
                os.close(fd)
                raise
            self._fd = fd
        try:
            return self._acquire_record(stage)
        except BaseException:
            self._close_writer()
            raise

    def _close_writer(self) -> None:
        if self._fd is not None:
            fd, self._fd = self._fd, None
            os.close(fd)

    def _acquire_record(self, stage: str) -> dict[str, Any]:
        existing = self._read()
        if existing is not None:
            holder_pid = int(existing.get("pid") or 0)
            if holder_pid == self.pid and existing.get("owner") == self.owner:
                self._held = True
                return existing
            if not self.is_stale(existing):
                raise LockError(
                    f"Orchestrator lock {self.path} is held by pid={holder_pid} "
                    f"owner={existing.get('owner')!r} host={existing.get('host')!r} "
                    f"stage={existing.get('stage')!r}."
                )
        payload = {
            "schema": "futodds.orchestrator.lock.v1",
            "owner": self.owner,
            "pid": self.pid,
            "host": self.host,
            "stage": stage,
            "acquired_at": _utc_now().isoformat(),
            "stale_seconds": self.stale_seconds,
            "stolen_from": None if existing is None else {
                "pid": existing.get("pid"),
                "acquired_at": existing.get("acquired_at"),
                "reason": "stale_or_dead_holder",
            },
            "codex_master_written": False,
        }
        self.path.parent.mkdir(parents=True, exist_ok=True)
        atomic_write_json(self.path, payload)
        self._held = True
        return payload

    def release(self) -> None:
        if not self._held:
            return
        try:
            existing = self._read()
            if existing is None or int(existing.get("pid") or 0) != self.pid:
                return
            try:
                self.path.unlink()
            except FileNotFoundError:
                pass
        finally:
            self._held = False
            self._close_writer()

    def __enter__(self) -> "PipelineLock":
        self.acquire()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.release()


def inspect_codex_lock(path: str | Path) -> dict[str, Any]:
    """Read-only inspection of a Codex MASTER_LOCK.json. Never writes."""
    dest = Path(path)
    if not dest.exists():
        return {"exists": False, "active": False, "path": str(dest)}
    try:
        data = read_json(dest)
    except (OSError, ValueError) as exc:
        return {"exists": True, "active": True, "path": str(dest), "unreadable": str(exc)}
    pid = int(data.get("pid") or data.get("holder_pid") or 0) if isinstance(data, dict) else 0
    active = bool(data.get("active", True)) if isinstance(data, dict) else True
    if pid:
        active = active and _pid_is_alive(pid)
    return {
        "exists": True,
        "active": active,
        "path": str(dest),
        "payload": data if isinstance(data, dict) else {"raw": str(data)},
        "read_only": True,
    }
