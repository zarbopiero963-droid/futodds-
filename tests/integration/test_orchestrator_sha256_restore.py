"""FAST: SHA-256 restore mismatch fails closed."""

from __future__ import annotations

from pathlib import Path

import pytest

from futodds.orchestrator.drive_sync import LocalMirrorTransport, verify_restore
from futodds.orchestrator.errors import IntegrityError
from futodds.orchestrator.fingerprints import sha256_file
from futodds.orchestrator.runner import run_pipeline


def test_verify_restore_detects_bit_flip(tmp_path: Path):
    original = tmp_path / "artefact.bin"
    original.write_bytes(b"FUTODDS-LOSSLESS")
    digest = sha256_file(original)
    assert verify_restore(original, digest) == digest
    original.write_bytes(b"FUTODDS-TAMPERED")
    with pytest.raises(IntegrityError, match="mismatch"):
        verify_restore(original, digest)
    with pytest.raises(IntegrityError, match="missing"):
        verify_restore(tmp_path / "nope.bin", digest)


def test_publish_stage_fails_closed_on_restore_mismatch(seeded_env):
    from futodds.orchestrator.dag import resolve_plan

    plan = resolve_plan()
    upto = plan[: plan.index("publish-drive")]

    class Sabotage(LocalMirrorTransport):
        def upload(self, local, dest_folder="", *, dest_name=None):
            remote = super().upload(local, dest_folder, dest_name=dest_name)
            # Flip the remote bytes after upload so restore cannot match.
            dest = self.root / remote.path
            dest.write_bytes(dest.read_bytes() + b"\x00")
            return remote

    # Ensure products exist.
    base = run_pipeline(seeded_env, only=upto)
    assert base.success, base.error
    transport = Sabotage(seeded_env.mirror_root)
    report = run_pipeline(seeded_env, only=["publish-drive"], transport=transport)
    assert report.success is False
    assert "IntegrityError" in (report.error or "") or "mismatch" in (report.error or "").lower()
