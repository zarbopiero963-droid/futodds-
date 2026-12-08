"""Read-only preparation of a catalog entry from one sealed staging receipt.

This does not acquire a lease, touch the staging queue, publish a catalog,
or authorize a MASTER write. It never loads an uploader or calls the worker.
"""
from pathlib import Path
import tempfile

from .archive import matches
from .archive_append_intent import prepare_append
from .archive_day_cycle import _check_private
from .archive_master_checkpoint import digest
from .archive_service_profile import _private_bytes
from .archive_stage_queue import _MARKS
from .master_transition import _mapping
from .qa_archive_commit_runner import verify_worker_receipt
from .state import canonical, require
from .worker import restore_contents


def _pinned_staged_receipt(receipt_path, receipt_sha, source):
    raw_receipt = _private_bytes(str(receipt_path), 262144, receipt_sha)
    receipt = _mapping(raw_receipt)
    require(raw_receipt == canonical(receipt) and receipt.get("status") == "VERIFIED"
            and type(receipt.get("integrity")) is dict
            and set(receipt["integrity"]) == _MARKS
            and all(value is True for value in receipt["integrity"].values()),
            "STAGED_CATALOG_RECEIPT_GATES")
    require(receipt.get("source") == source, "STAGED_CATALOG_SOURCE_MISMATCH")
    return receipt


def _require_contiguous_cross(manifest):
    cross = manifest.get("gates", {}).get("cross")
    require(type(cross) is dict and cross.get("applicability") != "FIRST_ORIGINAL_IN_INVENTORY"
            and (cross.get("CROSS_FILE_RECONSTRUCTION_PASS") is True
                 or (cross.get("applicability") == "NO_SHARED_EVENTS"
                     and type(cross.get("cross_file")) is dict
                     and type(cross["cross_file"].get("shared_event_ids")) is int
                     and cross["cross_file"]["shared_event_ids"] == 0)),
            "STAGED_CATALOG_CROSS_FILE_REQUIRED")


def prepare_staged_catalog_entry(*, snapshot, reader, workspace, receipt_path, receipt_sha,
                                 source, previous, pins, epoch, writer, contiguous_cross=False):
    """Authenticate and independently restore an existing archive, without renormalizing.

    The caller must independently pin the receipt and supply an isolated scratch
    root. Output is candidate bytes, not a committed or certified MASTER record.
    A later CAS must still enforce the separately authorized lease and custody.
    """
    root = Path(workspace)
    _check_private(root)
    receipt = _pinned_staged_receipt(receipt_path, receipt_sha, source)
    raw_manifest = verify_worker_receipt(reader, qa_folder=pins["destination"],
                                         expected_source=source, receipt=receipt, workspace=root)
    # Reject out-of-order receipts, incorrect predecessor or destination before
    # reserving storage. No candidate bytes leave this function on restore error.
    candidate = prepare_append(snapshot, epoch=epoch, writer=writer, receipt=receipt,
                               raw_manifest=raw_manifest, previous_pin=previous, pins=pins)
    require(candidate != snapshot.body, "STAGED_CATALOG_ALREADY_PRESENT")
    manifest = _mapping(raw_manifest)
    if contiguous_cross:
        _require_contiguous_cross(manifest)
    detached = manifest.get("detached", [])
    require(type(detached) is list, "STAGED_CATALOG_PARTS")
    seen = set()
    for archive in [manifest["archive"], *detached]:
        parts = archive.get("segments")
        require(type(parts) is list and parts, "STAGED_CATALOG_PARTS")
        for part in parts:
            remote_id = part.get("drive_id")
            require(type(remote_id) is str and remote_id and remote_id not in seen,
                    "STAGED_CATALOG_PART_ID")
            seen.add(remote_id)
            meta = reader._metadata(remote_id)
            require(meta["folder"] == pins["destination"] and matches(meta, part),
                    "STAGED_CATALOG_PART_METADATA")
    with tempfile.TemporaryDirectory(prefix="stage-promotion-restore-", dir=root) as restore_root:
        restore_contents(reader, manifest, Path(restore_root), extract=False)
    return {
        "status": "STAGED_RESTORE_VERIFIED_NOT_COMMITTED",
        "catalog_before_sha256": digest(snapshot.body),
        "catalog_candidate_sha256": digest(candidate),
        "receipt_sha256": receipt_sha,
        "candidate": candidate,
    }
