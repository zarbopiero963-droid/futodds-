"""Bind worker receipts to a fresh native Drive read before an isolated QA CAS."""
from __future__ import annotations

from pathlib import Path
import tempfile

from .drive_v3 import DriveV3Reads
from .master_clone_tx import _GATES
from .master_transition import _mapping
from .qa_commit_intent import QACommitIntent
from .state import fingerprint, matches, require
from .worker import verify_manifest

MAX_MANIFEST = 8_000_000


def verify_worker_receipt(remote, *, qa_folder, expected_source, receipt, workspace):
    """Authenticate input and manifest metadata; never infer a complete archive restore."""
    require(isinstance(remote, DriveV3Reads) and qa_folder in remote.allowed,
            "QA_STAGE_READ_SCOPE")
    require(type(receipt) is dict and receipt.get("status") == "VERIFIED"
            and receipt.get("source") == expected_source
            and type(receipt.get("integrity")) is dict
            and all(receipt["integrity"].get(g) is True for g in _GATES),
            "QA_STAGE_RECEIPT_UNCERTIFIED")
    ref = receipt.get("manifest")
    require(type(expected_source) is dict and type(ref) is dict
            and type(ref.get("size")) is int and 0 < ref["size"] <= MAX_MANIFEST,
            "QA_STAGE_INVALID_REFERENCE")
    # Refuse wrong folder even if the same client is also allowed to read originals.
    remote_meta = remote._metadata(ref["drive_id"])
    require(remote_meta["folder"] == qa_folder and matches(remote_meta, ref),
            "QA_STAGE_MANIFEST_METADATA_MISMATCH")
    source_meta = remote._metadata(expected_source["drive_id"])
    require(source_meta["folder"] != qa_folder and source_meta["name"] == expected_source["name"]
            and matches(source_meta, expected_source), "QA_STAGE_ORIGINAL_METADATA_MISMATCH")
    root = Path(workspace)
    require(root.is_dir() and not root.is_symlink(), "QA_STAGE_LOCAL_WORKSPACE")
    with tempfile.TemporaryDirectory(prefix="manifest-check-", dir=root) as temporary:
        candidate = Path(temporary) / "manifest.json"
        remote.download(ref["drive_id"], candidate, ref["size"])
        require(matches(fingerprint(candidate), ref), "QA_STAGE_MANIFEST_BYTES_MISMATCH")
        raw = candidate.read_bytes()
        manifest = _mapping(raw)
        verify_manifest(manifest)
        require(manifest.get("destination") == qa_folder and manifest.get("source") == expected_source,
                "QA_STAGE_MANIFEST_BINDING")
        require(all(manifest["integrity"].get(g) is True for g in _GATES if g != "MANIFEST_READBACK_PASS"),
                "QA_STAGE_REMOTE_INTEGRITY_FLAGS")
        return raw


def stage_worker_receipt(intent, remote, *, epoch, writer, qa_folder,
                         expected_source, receipt, workspace):
    """Append once via the durable journal, only to the existing QA-clone transaction."""
    require(isinstance(intent, QACommitIntent), "QA_STAGE_INTENT_REQUIRED")
    raw = verify_worker_receipt(remote, qa_folder=qa_folder,
                                expected_source=expected_source, receipt=receipt, workspace=workspace)
    return intent.stage_once(epoch=epoch, writer=writer, receipt=receipt, manifest_bytes=raw)
