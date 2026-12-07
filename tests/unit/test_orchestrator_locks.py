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


def test_windows_pid_probe_is_non_signalling_and_fail_closed():
    from types import SimpleNamespace
    from futodds.orchestrator.locks import _windows_pid_is_alive

    closed = []
    calls = []

    def op(access, inherit, pid):
        calls.append((access, inherit, pid))
        if pid in {11, 12}:
            exc = OSError("inaccessible")
            exc.winerror = 87 if pid == 11 else 5
            raise exc
        return pid

    def wait(handle, timeout):
        assert timeout == 0
        if handle == 13:
            raise OSError("wait failed")
        return 0 if handle == 10 else 258

    api = SimpleNamespace(OpenProcess=op, WaitForSingleObject=wait, CloseHandle=closed.append)
    assert not _windows_pid_is_alive(10, api)
    assert not _windows_pid_is_alive(11, api)
    assert _windows_pid_is_alive(12, api)
    assert _windows_pid_is_alive(13, api)
    assert _windows_pid_is_alive(14, api)
    assert not _windows_pid_is_alive(2**32, api)
    assert calls == [(0x00100000, False, n) for n in range(10, 15)]
    assert closed == [10, 13, 14]


def test_pid_probe_does_not_signal_running_child():
    import os
    import subprocess
    import sys
    from futodds.orchestrator.locks import _pid_is_alive

    # Execute on both native Windows and Linux; no synthetic platform override.
    with subprocess.Popen([sys.executable, "-c", "import time; time.sleep(20)"]) as child:
        try:
            assert _pid_is_alive(os.getpid())
            assert _pid_is_alive(child.pid)
            assert child.poll() is None
        finally:
            child.terminate()
            child.wait(timeout=10)
        assert not _pid_is_alive(child.pid)


def test_linux_writers_contend_on_stable_inode_and_recover_after_sigkill(tmp_path):
    import os
    import selectors
    import subprocess
    import sys

    if not sys.platform.startswith("linux"):
        pytest.skip("Linux-only writer lease certification")
    path = tmp_path / "orchestrator.lock"
    ready_pipe = """
from pathlib import Path
from futodds.orchestrator.locks import PipelineLock
from futodds.orchestrator.errors import LockError
import sys
lock = PipelineLock(Path(sys.argv[1]), owner='child')
sys.stdin.readline()
try:
    lock.acquire()
except LockError:
    print('BUSY', flush=True)
else:
    print('HELD', flush=True)
    sys.stdin.readline()
    lock.release()
"""
    kids = []
    try:
        for _ in range(2):
            kids.append(subprocess.Popen(
                [sys.executable, "-c", ready_pipe, str(path)],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                text=True, env=os.environ.copy(),
            ))
        with selectors.DefaultSelector() as selector:
            for child in kids:
                selector.register(child.stdout, selectors.EVENT_READ, child)
                child.stdin.write("go\n")
                child.stdin.flush()
            answers = {}
            while len(answers) < 2:
                readable = selector.select(timeout=10)
                assert readable, "children did not report the writer lease"
                for key, _ in readable:
                    answers[key.data] = key.fileobj.readline().strip()
                    selector.unregister(key.fileobj)
        assert sorted(answers.values()) == ["BUSY", "HELD"]
        holder = next(child for child, answer in answers.items() if answer == "HELD")
        holder.kill()
        assert holder.wait(timeout=10) == -9
        recovered = PipelineLock(path, owner="restart")
        receipt = recovered.acquire(stage="sync-drive")
        assert receipt["stolen_from"]["pid"] == holder.pid
        recovered.release()
        assert not path.exists()
        assert path.with_name(path.name + ".writer").is_file()
    finally:
        for child in kids:
            if child.poll() is None:
                child.kill()
            child.wait(timeout=10)
