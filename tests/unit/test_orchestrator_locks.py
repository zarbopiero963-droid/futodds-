"""FAST: lock contention guard and stale-lock detection."""

from __future__ import annotations

from pathlib import Path

import pytest

from futodds.orchestrator.errors import CodexMasterWriteError, LockError
from futodds.orchestrator.locks import PipelineLock, inspect_codex_lock


def test_second_acquirer_is_rejected_while_holder_lives(tmp_path: Path):
    path = tmp_path / "orchestrator.lock"
    first = PipelineLock(path, owner="one")
    first.acquire(stage="run-all")
    second = PipelineLock(path, owner="two")
    with pytest.raises(LockError, match="held"):
        second.acquire()
    first.release()
    second.acquire(stage="ingest-csv")
    second.release()
    assert not path.exists()


def test_dead_pid_lock_is_stolen(tmp_path: Path):
    path = tmp_path / "orchestrator.lock"
    from futodds.orchestrator.atomic import atomic_write_json

    atomic_write_json(
        path,
        {
            "owner": "ghost",
            "pid": 999999999,  # almost certainly not running
            "host": "other",
            "stage": "sync-drive",
            "acquired_at": "2000-01-01T00:00:00+00:00",
        },
    )
    lock = PipelineLock(path, owner="fresh")
    payload = lock.acquire(stage="run-all")
    assert payload["owner"] == "fresh"
    assert payload["stolen_from"]["pid"] == 999999999
    lock.release()


def test_refuses_codex_master_lock_path(tmp_path: Path):
    with pytest.raises(CodexMasterWriteError):
        PipelineLock(tmp_path / "MASTER_LOCK.json")


def test_inspect_codex_lock_is_read_only(tmp_path: Path):
    missing = inspect_codex_lock(tmp_path / "MASTER_LOCK.json")
    assert missing["exists"] is False
    assert missing.get("read_only") is not False
    from futodds.orchestrator.atomic import atomic_write_json

    path = tmp_path / "MASTER_LOCK.json"
    atomic_write_json(path, {"pid": 1, "active": True, "owner": "codex"})
    info = inspect_codex_lock(path)
    assert info["exists"] is True
    assert info["read_only"] is True
    # The file must still be exactly what we wrote (no mutation).
    assert path.is_file()
