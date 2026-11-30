"""Overlapped I/O with fail-closed SHA-256 restore and chronological commits.

Prefetch of the next original, asynchronous product upload, and remote SHA-256
re-download verification may overlap CPU work. Promotion into the checkpoint
stays strictly chronological and transactional: a SHA mismatch or a failed
earlier day blocks later commits (fail-closed).
"""

from __future__ import annotations

import hashlib
import shutil
import threading
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterable, Protocol

from futodds.parquet_master.checkpoint import CheckpointStore
from futodds.parquet_master.errors import ChronologicalCommitError, RestoreMismatchError
from futodds.parquet_master.hashutil import sha256_file
from futodds.parquet_master.promote import chronological_commit, match_snapshot_paths
from futodds.parquet_master.gates import run_cross_file_gate


class ObjectStore(Protocol):
    """Minimal remote object store used by the overlapped I/O pipeline."""

    def upload(self, local: Path, remote_name: str) -> str: ...
    def download(self, remote_name: str, dest: Path) -> Path: ...


class LocalDirStore:
    """Filesystem-backed store (tests and isolated Drive staging)."""

    def __init__(self, root: Path) -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def upload(self, local: Path, remote_name: str) -> str:
        dest = self.root / remote_name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(local, dest)
        return remote_name

    def download(self, remote_name: str, dest: Path) -> Path:
        src = self.root / remote_name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        return dest


def verify_restore(original: Path, restored: Path) -> dict[str, Any]:
    """Compare SHA-256 of a re-downloaded artifact with the local original."""
    expected = sha256_file(Path(original))
    actual = sha256_file(Path(restored))
    ok = expected == actual
    name = Path(original).name
    product = {
        "name": name,
        "local_sha256": expected,
        "remote_sha256": actual,
        "DRIVE_RESTORE_PASS": ok,
        "pass": ok,
        "file_id": None,
    }
    result = {
        "DRIVE_RESTORE_PASS": ok,
        "original": str(original),
        "restored": str(restored),
        "expected_sha256": expected,
        "actual_sha256": actual,
        "local_sha256": expected,
        "remote_sha256": actual,
        "name": name,
        "bytes": Path(restored).stat().st_size,
        "products": [product],
    }
    if not ok:
        raise RestoreMismatchError(
            f"SHA-256 restore mismatch for {name}: "
            f"expected {expected}, got {actual}"
        )
    return result


def upload_and_verify(
    store: ObjectStore,
    local: Path,
    remote_name: str,
    restore_dir: Path,
) -> dict[str, Any]:
    store.upload(local, remote_name)
    restored = Path(restore_dir) / f"restore__{Path(remote_name).name}"
    store.download(remote_name, restored)
    try:
        return verify_restore(local, restored)
    except RestoreMismatchError:
        # Fail-closed: do not treat the remote object as certified.
        raise


@dataclass
class OverlappedIO:
    """Run prefetch / upload / verify on a side thread pool.

    CPU workers stay independent. The ``commit`` method enforces calendar
    order on the checkpoint regardless of the order in which futures finish.
    """

    store: ObjectStore
    checkpoint: CheckpointStore
    restore_dir: Path
    max_io_workers: int = 4
    _pool: ThreadPoolExecutor | None = field(default=None, init=False, repr=False)
    _lock: threading.Lock = field(default_factory=threading.Lock, init=False, repr=False)
    _pending_commits: dict[str, dict[str, Any]] = field(default_factory=dict, init=False)

    def __enter__(self) -> "OverlappedIO":
        self._pool = ThreadPoolExecutor(max_workers=self.max_io_workers, thread_name_prefix="pm-io")
        Path(self.restore_dir).mkdir(parents=True, exist_ok=True)
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        if self._pool is not None:
            self._pool.shutdown(wait=True)
            self._pool = None

    def _submit(self, fn, *args, **kwargs) -> Future:
        if self._pool is None:
            raise RuntimeError("OverlappedIO must be used as a context manager")
        return self._pool.submit(fn, *args, **kwargs)

    def prefetch(self, remote_name: str, dest: Path) -> Future:
        return self._submit(self.store.download, remote_name, dest)

    def upload_verify(self, local: Path, remote_name: str) -> Future:
        return self._submit(upload_and_verify, self.store, local, remote_name, self.restore_dir)

    def record_ready(self, result: dict[str, Any]) -> None:
        """Buffer a certified (and optionally restore-verified) day for commit."""
        with self._lock:
            self._pending_commits[result["source_file"]] = result

    def commit_ready_in_order(self, expected_order: Iterable[str]) -> dict[str, Any]:
        """Commit every prefix of ``expected_order`` that is ready and passing.

        Stops at the first missing or failed day so later files cannot jump
        the queue. SHA-256 restore mismatches must already have been raised
        by ``upload_and_verify`` before a result is recorded; a result that
        still carries ``DRIVE_RESTORE_PASS is False`` is treated as a failure.
        """
        committed, blocked = [], []
        halt = None
        for name in expected_order:
            if self.checkpoint.should_skip(name) or name in self.checkpoint.committed_files():
                continue
            with self._lock:
                result = self._pending_commits.get(name)
            if result is None:
                halt = {"source_file": name, "reason": "not-ready"}
                break
            restore = result.get("drive_restore") or {}
            if "DRIVE_RESTORE_PASS" in restore and not restore.get("DRIVE_RESTORE_PASS"):
                halt = {"source_file": name, "reason": "DRIVE_RESTORE_FAIL"}
                blocked.append(halt)
                break
            if result.get("status") != "MASTER_PASS_INTRA":
                halt = {"source_file": name, "reason": result.get("status")}
                blocked.append(halt)
                break
            try:
                entry = self.checkpoint.commit_day(result)
            except Exception as exc:
                halt = {"source_file": name, "reason": str(exc)}
                blocked.append(halt)
                break
            committed.append(entry)
        return {
            "committed": committed,
            "blocked": blocked,
            "halt": halt,
            "resume_from": self.checkpoint.next_resume_file(),
        }
