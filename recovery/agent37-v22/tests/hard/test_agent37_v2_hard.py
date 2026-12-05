"""Local fault injection. Provider billing and behavior are outside these tests."""
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from agent37_v2 import archive, science, state, supervisor, worker
from agent37_v2.state import Journal, Stop, fingerprint, save

sys.path.insert(0, str(Path(__file__).parents[1] / "unit"))
from test_agent37_v2 import FixtureRemote

pytestmark = pytest.mark.hard


@pytest.mark.parametrize("kind", ["missing", "corrupt", "order", "duplicate"])
def test_remote_reconstruction_rejects_bad_segments(tmp_path, kind):
    fixture = FixtureRemote()
    local = tmp_path / "origin"
    local.write_bytes(b"0123456789")
    parts = archive.segment_plan(local, 5)
    for index, part in enumerate(parts):
        part["drive_id"] = str(index)
        fixture.drive[str(index)] = local.read_bytes()[index * 5:(index + 1) * 5]
    if kind == "missing":
        del fixture.drive["0"]
    elif kind == "corrupt":
        fixture.drive["0"] = b"xxxxx"
    elif kind == "order":
        parts.reverse()
    else:
        parts[1]["drive_id"] = "0"
    with pytest.raises(Stop):
        archive.reconstruct(fixture, {**fingerprint(local), "segments": parts},
                            tmp_path / "restore", tmp_path / "segment")


@pytest.mark.parametrize("phase", ["DOWNLOAD_ORIGINAL", "VERIFY_ORIGINAL", "NORMALIZATION", "SCIENTIFIC_GATE_RESULTS",
                                  "SCIENTIFIC_GATES_PASS", "COMPRESSION", "SEGMENTATION", "BOX_UPLOAD",
                                  "DRIVE_INTENT", "DRIVE_TRANSFER", "DRIVE_LOCATION_CONFIRMED", "SEGMENT_READBACK", "RECONSTRUCTION_AND_MEMBERS",
                                  "REMOTE_MANIFEST_READBACK", "FINAL_RECEIPT", "CLEANUP"])
def test_resume_at_every_durable_boundary(tmp_path, monkeypatch, phase):
    source_file = tmp_path / "sample"
    source_file.write_bytes(os.urandom(18_000))
    fixture = FixtureRemote()
    fixture.drive["source"] = source_file.read_bytes()
    source = {"name": "2025-09-16.parquet", "drive_id": "source", **fingerprint(source_file)}
    genuine = Journal.record
    killed = False
    gates = {"intra": {"status": "MASTER_PASS_INTRA", "gates": dict.fromkeys(science.INTRA, True)},
             "specialized": dict.fromkeys(science.SPECIAL, True), "cross": {"applicability": "FIRST_ORIGINAL_IN_INVENTORY"}}
    def interruption(self, current, **details):
        nonlocal killed
        genuine(self, current, **details)
        if current == phase and not killed:
            killed = True
            raise InterruptedError(current)
    monkeypatch.setattr(Journal, "record", interruption)
    monkeypatch.setattr(worker, "run_science", lambda mode, *_: gates if mode == "certify" else {"fixture": True})
    with pytest.raises(InterruptedError, match=phase):
        worker.process(fixture, tmp_path / "production", source, 4500, first=True)
    if phase == "DRIVE_INTENT":
        # At this boundary the process may or may not have called the provider.
        # With no discoverable result the only safe recovery is to remain blocked.
        with pytest.raises(Stop, match="DRIVE_WRITE_UNRESOLVED"):
            worker.process(fixture, tmp_path / "production", source, 4500, first=True)
    else:
        result = worker.process(fixture, tmp_path / "production", source, 4500, first=True)
        assert result["status"] == "VERIFIED"
        assert fixture.uploads == len(fixture.staged)
        assert fixture.downloads.count("source") == 1


def test_sigkill_releases_lock_and_preserves_checkpoint(tmp_path):
    script = """from pathlib import Path
import sys, time
from agent37_v2.state import Journal, lock
p = Path(sys.argv[1])
with lock(p/'worker.lock'):
    Journal(p/'journal.json', {}).record('SEGMENT_READBACK')
    print('ready', flush=True)
    time.sleep(120)
"""
    child = subprocess.Popen([sys.executable, "-c", script, str(tmp_path)], stdout=subprocess.PIPE, text=True)
    try:
        assert child.stdout.readline().strip() == "ready"
        with pytest.raises(Stop, match="ALREADY_RUNNING"), state.lock(tmp_path / "worker.lock"):
            pytest.fail("unexpected lock acquisition")
        os.kill(child.pid, signal.SIGKILL)
        assert child.wait(timeout=10) == -signal.SIGKILL
        with state.lock(tmp_path / "worker.lock"):
            journal = Journal(tmp_path / "journal.json", {})
            assert journal.data["events"][0]["phase"] == "SEGMENT_READBACK"
    finally:
        if child.poll() is None:
            child.kill()
            child.wait()


@pytest.mark.parametrize(("stats", "code"), [
    ({"disk_free": 1, "rss": 1, "cgroup_memory": 0, "cgroup_limit": 0}, "DISK_HEADROOM"),
    ({"disk_free": 10**12, "rss": 1, "cgroup_memory": 9_000, "cgroup_limit": 10_000}, "MEMORY_HEADROOM"),
])
def test_resource_headroom(tmp_path, monkeypatch, stats, code):
    monkeypatch.setattr(state, "resources", lambda _: stats)
    with pytest.raises(Stop, match=code):
        state.guard(tmp_path)


def test_supervisor_retries_are_finite_and_suspension_survives_new_process(tmp_path, monkeypatch):
    save(tmp_path / "pilot_state.json", {"files": {}})
    save(tmp_path / "call_counter.json", {"label": "composio", "calls": 0, "micros_spent": 0})
    started = []
    class Child:
        returncode = 75
        def poll(self):
            return self.returncode
    def popen(*args, **kwargs):
        started.append(args)
        return Child()
    monkeypatch.setattr(supervisor.subprocess, "Popen", popen)
    monkeypatch.setattr(supervisor.time, "monotonic", lambda: time.time() * 1_000_000)
    monkeypatch.setattr(supervisor, "stopping", False)
    monkeypatch.setattr(supervisor, "MAX_RESTARTS", 0)
    assert supervisor.supervise(tmp_path, tmp_path / "config.json") == 2
    assert (tmp_path / supervisor.SUSPENSION).exists()
    monkeypatch.setattr(supervisor, "stopping", False)
    assert supervisor.supervise(tmp_path, tmp_path / "config.json") == 0
    assert len(started) == 1


def test_probe_adapts_only_to_structured_size_rejection(tmp_path):
    fixture = FixtureRemote()
    fixture.config = {"drive_folder": "fixture", "box_folder": "box", "connected_account_id": "account",
                      "composio_base": "https://backend.composio.dev"}
    genuine = fixture.transfer
    def transfer(signed, name):
        if len(fixture.staged[signed]) > 5_000_000:
            raise Stop("CONNECTOR_SIZE_LIMIT")
        return genuine(signed, name)
    fixture.transfer = transfer
    worker.probe(fixture, tmp_path)
    assert state.read(tmp_path / "segment-profile.json")["passed"] == [1_000_000, 5_000_000]
    calls = len(fixture.downloads)
    worker.probe(fixture, tmp_path)
    assert len(fixture.downloads) == calls


def test_box_purge_only_after_committed_receipt_and_only_own_objects(tmp_path, monkeypatch):
    fixture = FixtureRemote()
    fixture.config = {"box_cleanup_enabled": True}
    fixture.drive["source"] = b"source"
    source_path = tmp_path / "source"
    source_path.write_bytes(fixture.drive["source"])
    source = {"name": "2025-09-16.parquet", "drive_id": "source", **fingerprint(source_path)}
    root = tmp_path / "production"
    fixture.staged["not-owned"] = b"unrelated"
    purged = []

    def purge(file_id, name, size, sha1):
        assert file_id == name and name != "not-owned"
        checkpoint = state.read(root / "checkpoint.json")["data"]
        assert checkpoint["receipt"]["integrity"]["MANIFEST_READBACK_PASS"] is True
        assert checkpoint["objects"][name]["box_purge_intent"] is True
        purged.append(name)
        del fixture.staged[name]

    fixture.purge_staging = purge
    gates = {"intra": {"status": "MASTER_PASS_INTRA", "gates": dict.fromkeys(science.INTRA, True)},
             "specialized": dict.fromkeys(science.SPECIAL, True), "cross": {"applicability": "FIRST_ORIGINAL_IN_INVENTORY"}}
    monkeypatch.setattr(worker, "run_science", lambda mode, *_: gates if mode == "certify" else {})
    receipt = worker.process(fixture, root, source, 128, first=True)
    assert purged and set(fixture.staged) == {"not-owned"}
    assert receipt["manifest"]["drive_id"] in fixture.drive
    assert receipt == worker.process(fixture, root, source, 128, first=True)
    assert len(purged) == len(set(purged))


def test_inplace_refuses_corrupt_bytes_and_resumes_verified_prefix(tmp_path):
    target, scratch = tmp_path / "archive.zip", tmp_path / "segment"
    target.write_bytes(b"abcdefghij")
    fixture = FixtureRemote()
    fixture.drive.update(first=b"abcde", second=b"XXXXX")
    parts = archive.segment_plan(target, 5)
    parts[0]["drive_id"], parts[1]["drive_id"] = "first", "second"
    description = {**fingerprint(target), "segments": parts}
    committed = []
    with pytest.raises(Stop, match="DRIVE_SEGMENT_MISMATCH"):
        archive.verify_in_place(fixture, description, target, scratch, 0, committed.append)
    assert committed == [1] and target.read_bytes() == b"abcdefghij"
    fixture.drive["second"] = b"fghij"
    archive.verify_in_place(fixture, description, target, scratch, 1, committed.append)
    assert fixture.downloads.count("first") == 1
    assert committed == [1, 2]
    assert set(p.name for p in tmp_path.iterdir()) == {"archive.zip", "segment"}
