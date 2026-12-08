from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from agent37_v2 import qa_archive_commit_runner as runner
from agent37_v2.drive_v3 import DriveV3Reads
from agent37_v2.qa_commit_intent import QACommitIntent
from agent37_v2.state import Stop


def ref(raw, **fields):
    return {"size": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), **fields}


class FakeRead(DriveV3Reads):
    def __init__(self, source, manifest):
        self.allowed = {"qa_results", "source_data"}
        self.rows = {"file-manifest": {**ref(manifest), "folder":"qa_results"},
                     "file-source": dict(source, folder="source_data")}
        self.manifest = manifest
        self.downloaded = 0

    def _metadata(self, file_id, **_):
        return self.rows[file_id]

    def download(self, file_id, destination, maximum):
        assert file_id == "file-manifest"
        self.downloaded += 1
        Path(destination).write_bytes(self.manifest)


class FakeIntent(QACommitIntent):
    def __init__(self):
        self.invocations = []

    def stage_once(self, **args):
        self.invocations.append(args)
        return "OBSERVED_QA_ONLY"


@pytest.fixture
def case(monkeypatch, tmp_path):
    import json
    source = {"name":"2025-09-29.parquet", "drive_id":"file-source", **ref(b"source")}
    flags = {field: True for field in runner._GATES}
    raw = json.dumps({"source":source, "destination":"qa_results", "integrity":flags}).encode()
    receipt = {"status":"VERIFIED", "source":source, "manifest":ref(raw, drive_id="file-manifest"),
               "integrity":dict(flags)}
    # Manifest structure is independently tested by the worker suite; fix a
    # minimal manifest here to isolate first-to-last runner orchestration.
    verified = []
    monkeypatch.setattr(runner, "verify_manifest", verified.append)
    return FakeIntent(), FakeRead(source, raw), {
        "epoch":1, "writer":"test", "qa_folder":"qa_results",
        "expected_source":source, "receipt":receipt, "workspace":tmp_path}, verified


def test_downloaded_bytes_authorize_qa_intent_once(case):
    intent, remote, options, verified = case
    assert runner.stage_worker_receipt(intent, remote, **options) == "OBSERVED_QA_ONLY"
    assert remote.downloaded == 1 and len(verified) == 1 and len(intent.invocations) == 1
    assert intent.invocations[0]["manifest_bytes"] == remote.manifest
    assert list(options["workspace"].iterdir()) == []


@pytest.mark.parametrize("problem,reason",[
    ("wrong_folder","QA_STAGE_MANIFEST_METADATA_MISMATCH"),
    ("source_checksum","QA_STAGE_ORIGINAL_METADATA_MISMATCH"),
    ("bytes","QA_STAGE_MANIFEST_BYTES_MISMATCH"),
    ("failed_gate","QA_STAGE_RECEIPT_UNCERTIFIED")])
def test_integrity_break_never_sends(case, problem, reason):
    intent, remote, options, _ = case
    if problem == "wrong_folder":
        remote.rows["file-manifest"]["folder"] = "source_data"
    elif problem == "source_checksum":
        remote.rows["file-source"]["sha256"] = "0"*64
    elif problem == "bytes":
        remote.manifest = b"corrupt"
    elif problem == "failed_gate":
        options["receipt"]["integrity"]["MANIFEST_READBACK_PASS"] = False
    with pytest.raises(Stop, match=reason):
        runner.stage_worker_receipt(intent, remote, **options)
    assert intent.invocations == []
