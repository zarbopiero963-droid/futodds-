"""FAST: local-mirror new-file detection, Google Drive env-only credentials."""

from __future__ import annotations

from pathlib import Path

import pytest

from futodds.orchestrator.drive_sync import (
    CREDENTIAL_ENV_VARS,
    GoogleDriveTransport,
    LocalMirrorTransport,
    diff_manifest,
    manifest_from_listing,
    verify_restore,
)
from futodds.orchestrator.errors import DriveSyncError, IntegrityError
from futodds.orchestrator.fingerprints import sha256_file
from futodds.orchestrator.runner import run_pipeline


def test_manifest_diff_detects_added_changed_removed():
    previous = {"files": {"a.txt": {"sha256": "aaa", "size": 1}, "b.txt": {"sha256": "bbb", "size": 2}}}
    current = {"files": {"b.txt": {"sha256": "BBB", "size": 2}, "c.txt": {"sha256": "ccc", "size": 3}}}
    delta = diff_manifest(previous, current)
    assert delta["added"] == ["c.txt"]
    assert delta["removed"] == ["a.txt"]
    assert delta["changed"] == ["b.txt"]
    assert delta["unchanged"] == []


def test_sync_drive_downloads_only_new_and_changed_files(seeded_env):
    report = run_pipeline(seeded_env, only=["sync-drive"])
    assert report.success, report.error
    incoming = Path(seeded_env.incoming_dir)
    assert (incoming / "sample_2025-06.zip").is_file()
    assert (incoming / "2025-09-26.parquet").is_file()
    # Second run: no remote change → unchanged detection, files remain.
    first_sha = sha256_file(incoming / "sample_2025-06.zip")
    report2 = run_pipeline(seeded_env, only=["sync-drive"], resume=True)
    assert report2.success
    assert report2.stages[0].action == "skipped"
    assert sha256_file(incoming / "sample_2025-06.zip") == first_sha
    # Add a new remote file and confirm it is detected.
    (Path(seeded_env.mirror_root) / "new_file.txt").write_text("hello", encoding="utf-8")
    report3 = run_pipeline(seeded_env, only=["sync-drive"], resume=True)
    assert report3.success
    assert report3.stages[0].action == "ran"
    assert (incoming / "new_file.txt").read_text(encoding="utf-8") == "hello"


def test_google_drive_adapter_requires_env_and_never_hardcodes_secrets(monkeypatch, tmp_path):
    for var in CREDENTIAL_ENV_VARS:
        monkeypatch.delenv(var, raising=False)
    with pytest.raises(DriveSyncError, match="not configured"):
        GoogleDriveTransport.from_env()
    creds = tmp_path / "sa.json"
    creds.write_text('{"type": "service_account", "client_email": "x@example.com"}', encoding="utf-8")
    monkeypatch.setenv("GOOGLE_APPLICATION_CREDENTIALS", str(creds))
    transport = GoogleDriveTransport.from_env()
    assert transport.mode == "google-drive"
    with pytest.raises(DriveSyncError, match="not bound"):
        transport.list_files()


def test_local_mirror_roundtrip(tmp_path: Path):
    root = tmp_path / "mirror"
    transport = LocalMirrorTransport(root)
    src = tmp_path / "local.txt"
    src.write_text("payload", encoding="utf-8")
    remote = transport.upload(src, dest_folder="out")
    dest = tmp_path / "restored.txt"
    transport.download(remote, dest)
    assert dest.read_text(encoding="utf-8") == "payload"
    listing = transport.list_files()
    manifest = manifest_from_listing(listing)
    assert manifest["n_files"] == 1
