"""D3: pathname portability without changing lease identity or legacy elections."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

from futodds.parquet_master import lock
from futodds.parquet_master.drive import GoogleDriveStore, LocalDirBackend


@pytest.mark.parametrize("same_timestamp", [False, True])
def test_portable_ticket_roundtrip_through_filesystem(tmp_path, monkeypatch, same_timestamp):
    if same_timestamp:
        # Force the exact Windows timestamp tie independently of OS/filesystem.
        monkeypatch.setattr("futodds.parquet_master.drive.datetime_utc_ns", lambda _ns: "2026-01-01T00:00:00.000000000Z")
    store = GoogleDriveStore(LocalDirBackend(tmp_path), root_folder_id="root", isolated=True)
    # Legacy run IDs have colons; supplied IDs need not even fit in a basename.
    run_id = 'uuid:host:boot/\\<>:"?*|雪' + 'x' * 255
    lease = lock.MasterLock(
        store=store, folder_id=store.root_folder_id, mode="isolated", run_id=run_id
    )
    acquired = lease.acquire()
    assert acquired["run_id"] == run_id
    assert lease.assert_fence().run_id == run_id
    tickets = [o for o in store.list_folder() if o.name.startswith(lock.TICKET_PREFIX)]
    assert len(tickets) == 1
    assert re.fullmatch(r"MASTER_LOCK_ACQUIRE__[0-9a-f]{32}\.json", tickets[0].name)
    assert store.read_json(tickets[0].file_id)["run_id"] == run_id
    first = tickets[0].name
    first_token = acquired["fencing_token"]
    lease.release()
    # An authorized successor may reuse the run ID; it needs a new ticket.
    assert lease.acquire()["fencing_token"] == first_token + 1
    tickets = [o for o in store.list_folder() if o.name.startswith(lock.TICKET_PREFIX)]
    assert len(tickets) == 2
    assert {o.name for o in tickets} > {first}


def test_cim_boot_stamp_stable_in_process_and_changes_for_different_boot(monkeypatch, tmp_path):
    monkeypatch.setattr(lock.sys, "platform", "win32")
    monkeypatch.setenv("SystemRoot", str(tmp_path))
    commands = []
    values = iter([b"134000000000000000\r\n", b"134010000000000000\r\n"])

    def invoke(args, **kwargs):
        commands.append((args, kwargs))
        return subprocess.CompletedProcess(args, 0, stdout=next(values), stderr=b"")

    monkeypatch.setattr(lock.subprocess, "run", invoke)
    lock._windows_boot_id.cache_clear()
    try:
        boot = lock.read_boot_id()
        assert boot == "win-boot-134000000000000000"
        assert lock.read_boot_id() == boot
        assert len(commands) == 1
        args, kwargs = commands[0]
        assert Path(args[0]).is_absolute()
        assert "-NoProfile" in args and "-NonInteractive" in args
        assert "LastBootUpTime" in args[-1] and "ToFileTimeUtc" in args[-1]
        assert kwargs == {"capture_output": True, "check": True, "timeout": 15}
        lock._windows_boot_id.cache_clear()  # different process after reboot
        assert lock.read_boot_id() == "win-boot-134010000000000000"
        assert len(commands) == 2
    finally:
        lock._windows_boot_id.cache_clear()


@pytest.mark.parametrize("failure", [OSError(), subprocess.TimeoutExpired("cim", 15), b"", b"-1", b"123\n456"])
def test_failed_cim_is_not_an_identity_or_cached(monkeypatch, tmp_path, failure):
    monkeypatch.setattr(lock.sys, "platform", "win32")
    monkeypatch.setenv("SystemRoot", str(tmp_path))
    values = iter([failure, b"134000000000000000"])

    def invoke(args, **kwargs):
        next_value = next(values)
        if isinstance(next_value, Exception):
            raise next_value
        return subprocess.CompletedProcess(args, 0, stdout=next_value, stderr=b"")

    monkeypatch.setattr(lock.subprocess, "run", invoke)
    lock._windows_boot_id.cache_clear()
    try:
        assert lock.read_boot_id() == "boot-unknown"
        assert lock.read_boot_id() == "win-boot-134000000000000000"
    finally:
        lock._windows_boot_id.cache_clear()


@pytest.mark.skipif(sys.platform != "win32", reason="requires native Windows CIM")
def test_native_windows_cim_same_boot_in_two_fresh_interpreters():
    root = Path(__file__).resolve().parents[2]
    env = dict(os.environ, PYTHONPATH=str(root / "src"))
    cmd = [
        sys.executable, "-c",
        "from futodds.parquet_master.lock import read_boot_id; print(read_boot_id())",
    ]
    first = subprocess.check_output(cmd, env=env, timeout=30).strip()
    second = subprocess.check_output(cmd, env=env, timeout=30).strip()
    assert re.fullmatch(rb"win-boot-[1-9][0-9]+", first) and first == second
