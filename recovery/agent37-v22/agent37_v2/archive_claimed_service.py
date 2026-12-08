"""Run an already admitted archive lane with a durable writer claim.

This consumes a pinned receipt; it cannot issue or recover an ambiguous
claim, grant production custody, create a catalog, or enable a scheduler.
"""
from pathlib import Path
import stat

from .archive_day_cycle import _check_private, run_one_day
from .archive_master_checkpoint import digest
from .archive_service import run_foreground
from .archive_writer_claim import _sha, verify_live_claim
from .drive_v2_cas import PinnedRecordCAS, Snapshot, _STRONG_ETAG
from .legacy_handoff_gate import LegacyPauseGuard
from .master_transition import _mapping
from .state import canonical, require
from .transport import identifier


def _receipt(root, expected_sha, workspace_profile_sha):
    path = root/"archive-writer-claim.json"
    require(_sha(expected_sha) and _sha(workspace_profile_sha)
            and not path.is_symlink() and path.is_file(), "ARCHIVE_SERVICE_CLAIM_RECEIPT")
    meta = path.stat()
    require(stat.S_IMODE(meta.st_mode) == 0o600 and 0 < meta.st_size <= 8192,
            "ARCHIVE_SERVICE_CLAIM_RECEIPT")
    raw = path.read_bytes()
    require(len(raw) <= 8192 and digest(raw) == expected_sha, "ARCHIVE_SERVICE_CLAIM_RECEIPT_PIN")
    doc = _mapping(raw)
    require(set(doc) == {"version","profile_sha256","control","catalog","etag","claim_sha256",
                         "workspace","epoch","writer"}
            and doc["version"] == "ARCHIVE_CLAIM_RECEIPT_V1"
            and doc["workspace"] == str(root)
            and doc["profile_sha256"] == workspace_profile_sha
            and _sha(doc["claim_sha256"]) and doc["claim_sha256"] != workspace_profile_sha
            and type(doc["etag"]) is str and _STRONG_ETAG.fullmatch(doc["etag"])
            and type(doc["epoch"]) is int and doc["epoch"] > 0
            and type(doc["writer"]) is str and identifier(doc["writer"]) == doc["writer"],
            "ARCHIVE_SERVICE_CLAIM_RECEIPT_BINDING")
    control, catalog = identifier(doc["control"]), identifier(doc["catalog"])
    require(control != catalog, "ARCHIVE_WRITER_CLAIM_ALIAS")
    body = canonical({"schema":"ARCHIVE_WRITER_CLAIM_V1","catalog_id":catalog,
                      "profile_sha256":workspace_profile_sha,"state":"CLAIMED",
                      "claim_sha256":doc["claim_sha256"]})
    return doc, Snapshot(control,doc["etag"],body)


def run_claimed_foreground(*, workspace, profile_sha, receipt_sha, claim_cas, cas, reader, uploader,
                           pins, first_previous, segment_bytes, legacy_guard, scratch_workspace=None):
    """Use one pinned receipt with the existing service and journal locks."""
    root = Path(workspace)
    _check_private(root)
    require(type(legacy_guard) is LegacyPauseGuard
            and isinstance(claim_cas,PinnedRecordCAS) and isinstance(cas,PinnedRecordCAS)
            and claim_cas is not cas, "ARCHIVE_SERVICE_CLAIM_TRANSPORT")
    receipt, pinned = _receipt(root,receipt_sha,profile_sha)
    epoch, writer = receipt["epoch"],receipt["writer"]

    def lease_probe(candidate, expected_epoch, expected_writer):
        require(_receipt(root,receipt_sha,profile_sha) == (receipt,pinned)
                and candidate.record_id == receipt["catalog"]
                and (expected_epoch,expected_writer) == (epoch,writer),
                "ARCHIVE_SERVICE_CLAIM_RECEIPT_BINDING")
        verify_live_claim(claim_cas,pinned=pinned,catalog=candidate,profile_sha=profile_sha,
                          claim_sha=receipt["claim_sha256"])
        return True

    def step(recovery_only=False):
        return run_one_day(workspace=root,cas=cas,reader=reader,uploader=uploader,
                           segment_bytes=segment_bytes,epoch=epoch,writer=writer,lease_probe=lease_probe,
                           pins=pins,first_previous=first_previous,legacy_guard=legacy_guard,
                           scratch_workspace=scratch_workspace,recovery_only=recovery_only)

    service_pin = digest(canonical({"profile":profile_sha,"receipt":receipt_sha}))
    return run_foreground(workspace=root,service_pin=service_pin,step=step,
                          recover_only=lambda:step(True))
