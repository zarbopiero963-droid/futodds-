"""Portable locking and checkpoint-file replacement, not a VPS qualification."""
import os
from pathlib import Path
import subprocess
import sys
import time

import pytest

from agent37_v2.state import Journal, Stop, atomic_file, lock, read, save


def test_atomic_replace_and_aborted_update(tmp_path):
    p = tmp_path / "checkpoint.json"
    save(p, {"epoch": 1})
    with pytest.raises(RuntimeError):
        with atomic_file(p) as f:
            f.write(b"partial")
            raise RuntimeError("interrupted before replace")
    assert read(p) == {"epoch": 1}
    save(p, {"epoch": 2})
    assert read(p) == {"epoch": 2}
    assert sorted(x.name for x in tmp_path.iterdir()) == ["checkpoint.json"]


def test_child_process_writer_lock_released_after_forced_exit(tmp_path):
    lockfile = tmp_path / "test.lock"
    checkpoint = tmp_path / "checkpoint.json"
    ready = tmp_path / "ready"
    snippet = """
import sys,time
from pathlib import Path
from agent37_v2.state import Journal,lock
lockfile, checkpoint, ready=map(Path,sys.argv[1:])
with lock(lockfile):
    Journal(checkpoint,{"a":"same"}).record("COMMITTED", rows=128)
    ready.touch()
    while True:
        time.sleep(1)
"""
    proc = subprocess.Popen([sys.executable,"-c",snippet,str(lockfile),str(checkpoint),str(ready)],
                            env=os.environ.copy(), stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    try:
        until=time.monotonic()+15
        while not ready.exists() and proc.poll() is None and time.monotonic()<until:
            time.sleep(.025)
        assert ready.exists(), proc.communicate()[1].decode() if proc.poll() is not None else "child not ready"
        with pytest.raises(Stop,match="ALREADY_RUNNING"):
            with lock(lockfile):
                pytest.fail("A second writer acquired the lock")
        proc.kill()
        proc.wait(timeout=10)
        assert proc.returncode != 0
        with lock(lockfile):
            journal=Journal(checkpoint,{"a":"same"})
            assert len(journal.data["events"])==1
            assert journal.data["events"][0]["rows"]==128
            journal.record("RESUMED",rows=256)
        assert [x["rows"] for x in Journal(checkpoint,{"a":"same"}).data["events"]]==[128,256]
    finally:
        if proc.poll() is None:
            proc.kill()
        proc.wait(timeout=10)
        proc.stderr.close()


def test_nonregular_lock_file_never_accepted(tmp_path):
    target=tmp_path/"directory"
    target.mkdir()
    with pytest.raises(Stop,match="SYMLINK_LOCK"):
        with lock(target):
            pytest.fail("Directory accepted as lock file")
