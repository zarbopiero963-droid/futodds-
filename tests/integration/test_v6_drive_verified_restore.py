"""E05: verified local promotion and recovery for PRE-MATCH inputs."""

import hashlib
from dataclasses import replace
from pathlib import Path

import pytest

from futodds.orchestrator.drive_sync import LocalMirrorTransport, RemoteFile, manifest_from_listing
from futodds.orchestrator.errors import IntegrityError
from futodds.orchestrator.runner import run_pipeline


def digest(data):
    return hashlib.sha256(data).hexdigest()


@pytest.mark.hard
def test_restore_rejects_bad_bytes_and_recovers_without_advancing_manifest(seeded_env):
    mirror = Path(seeded_env.mirror_root)
    path = "zz-source.bin"
    (mirror / path).write_bytes(b"old")
    assert run_pipeline(seeded_env, only=["sync-drive"]).success
    dest = Path(seeded_env.incoming_dir) / path
    state = seeded_env.state_dir / "drive_manifest.json"
    previous = state.read_bytes()
    (mirror / path).write_bytes(b"new")

    class Corrupt(LocalMirrorTransport):
        def download(self, remote, temporary):
            temporary.write_bytes(b"bad")
            return temporary

    assert not run_pipeline(seeded_env, only=["sync-drive"], transport=Corrupt(mirror)).success
    assert dest.read_bytes() == b"old"
    assert state.read_bytes() == previous
    assert not list(dest.parent.glob(".futodds-restore-*"))
    assert run_pipeline(seeded_env, only=["sync-drive"], resume=True).success
    assert dest.read_bytes() == b"new"
    assert state.read_bytes() != previous


@pytest.mark.hard
def test_resume_repairs_local_corruption_even_without_remote_delta(seeded_env):
    source = "e05-source.bin"
    (Path(seeded_env.mirror_root) / source).write_bytes(b"correct")
    assert run_pipeline(seeded_env, only=["sync-drive"]).success
    dest = Path(seeded_env.incoming_dir) / source
    dest.write_bytes(b"invalid")
    resumed = run_pipeline(seeded_env, only=["sync-drive"], resume=True)
    assert resumed.success and resumed.stages[0].action == "ran"
    assert dest.read_bytes() == b"correct"


@pytest.mark.fast
def test_run_uses_one_pinned_listing(seeded_env):
    class CountListing(LocalMirrorTransport):
        calls = 0

        def list_files(self, folder=""):
            self.calls += 1
            assert self.calls == 1
            return super().list_files(folder)

    transport = CountListing(seeded_env.mirror_root)
    assert run_pipeline(seeded_env, only=["sync-drive"], transport=transport).success
    assert transport.calls == 1


@pytest.mark.fast
@pytest.mark.parametrize("size,checksum", [(1, None), (1, "bad"), (-1, digest(b"x")), (True, digest(b"x"))])
def test_manifest_requires_size_and_sha(size, checksum):
    with pytest.raises(IntegrityError):
        manifest_from_listing([RemoteFile("archive.bin", size, checksum)])


@pytest.mark.hard
def test_manifest_rejects_ambiguous_names():
    remote = RemoteFile("archive.bin", 1, digest(b"x"))
    with pytest.raises(IntegrityError, match="Duplicate"):
        manifest_from_listing([remote, replace(remote, file_id="another")])


@pytest.mark.hard
def test_disappearing_source_needs_reconciliation(seeded_env):
    source = "e05-source.bin"
    path = Path(seeded_env.mirror_root) / source
    path.write_bytes(b"keep")
    assert run_pipeline(seeded_env, only=["sync-drive"]).success
    manifest = seeded_env.state_dir / "drive_manifest.json"
    previous = manifest.read_bytes()
    path.unlink()
    refused = run_pipeline(seeded_env, only=["sync-drive"], resume=True)
    assert not refused.success
    assert "reconciliation required" in refused.error
    assert (Path(seeded_env.incoming_dir) / source).read_bytes() == b"keep"
    assert manifest.read_bytes() == previous


@pytest.mark.hard
@pytest.mark.parametrize("filename", ["extra.zip", "extra.parquet"])
def test_unlisted_ingest_input_cannot_inherit_successful_sync(seeded_env, filename):
    incoming = Path(seeded_env.incoming_dir)
    (incoming / "local-only").mkdir(parents=True)
    (incoming / "local-only" / filename).write_bytes(b"not in remote inventory")
    failed = run_pipeline(seeded_env, only=["sync-drive"])
    assert not failed.success
    assert "Unlisted ingest input" in failed.error
    assert not (seeded_env.state_dir / "drive_manifest.json").exists()
