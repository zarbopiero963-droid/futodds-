"""Offline seam tests: strict sequencing and no candidate on failed restore."""
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from agent37_v2 import archive_stage_promotion as promotion
from agent37_v2.archive_master_checkpoint import digest
from agent37_v2.state import Stop, canonical


def fixture(tmp_path, monkeypatch):
    staging = tmp_path / "staging"
    staging.mkdir(mode=0o700)
    receipt = staging / "receipt.json"
    subject = {"name": "day.parquet"}
    raw = canonical({"status":"VERIFIED", "source":subject,
                     "integrity":{key:True for key in promotion._MARKS}})
    receipt.write_bytes(raw)
    receipt.chmod(0o600)
    scratch = tmp_path / "scratch"
    scratch.mkdir(mode=0o700)
    part = {"drive_id":"segment", "size":1, "sha256":"a"*64}
    manifest = canonical({"archive":{"segments":[part]}})
    reader = Mock()
    reader._metadata.return_value = {"folder":"dest","size":1,"sha256":"a"*64}
    steps = []
    def verify(*a, **k):
        steps.append("manifest")
        return manifest
    def plan(*a, **k):
        steps.append("sequence")
        return b"one-candidate"
    def restore(*a, **k):
        steps.append("restore")
        assert k == {"extract": False}
        assert Path(a[2]).parent == scratch
    monkeypatch.setattr(promotion, "verify_worker_receipt", verify)
    monkeypatch.setattr(promotion, "prepare_append", plan)
    monkeypatch.setattr(promotion, "restore_contents", restore)
    args = dict(snapshot=SimpleNamespace(body=b"before"), reader=reader, workspace=scratch,
                receipt_path=receipt, receipt_sha=digest(raw), source=subject, previous={},
                pins={"destination":"dest"}, epoch=1, writer="test")
    return args, steps


def test_prepares_only_after_independent_restore(tmp_path, monkeypatch):
    args, steps = fixture(tmp_path, monkeypatch)
    before = args["receipt_path"].read_bytes()
    result = promotion.prepare_staged_catalog_entry(**args)
    assert steps == ["manifest", "sequence", "restore"]
    assert result["status"] == "STAGED_RESTORE_VERIFIED_NOT_COMMITTED"
    assert result["catalog_before_sha256"] == digest(b"before")
    assert result["catalog_candidate_sha256"] == digest(result["candidate"])
    assert args["receipt_path"].read_bytes() == before
    assert list(args["workspace"].iterdir()) == []


def test_wrong_pin_rejected_before_provider_access(tmp_path, monkeypatch):
    args, steps = fixture(tmp_path, monkeypatch)
    args["receipt_sha"] = "0"*64
    with pytest.raises(Stop, match="ARCHIVE_SERVICE_PROFILE_PIN"):
        promotion.prepare_staged_catalog_entry(**args)
    assert not steps
    args["reader"]._metadata.assert_not_called()


def test_wrong_drive_parent_never_restores(tmp_path, monkeypatch):
    args, steps = fixture(tmp_path, monkeypatch)
    args["reader"]._metadata.return_value["folder"] = "other"
    with pytest.raises(Stop, match="STAGED_CATALOG_PART_METADATA"):
        promotion.prepare_staged_catalog_entry(**args)
    assert steps == ["manifest", "sequence"]


def test_failed_restore_returns_no_candidate(tmp_path, monkeypatch):
    args, steps = fixture(tmp_path, monkeypatch)
    def fail(*a, **k):
        with (a[2] / "partial").open("xb") as f:
            f.write(b"partial")
        raise Stop("DRIVE_SEGMENT_MISMATCH")
    monkeypatch.setattr(promotion, "restore_contents", fail)
    with pytest.raises(Stop, match="DRIVE_SEGMENT_MISMATCH"):
        promotion.prepare_staged_catalog_entry(**args)
    assert list(args["workspace"].iterdir()) == []
