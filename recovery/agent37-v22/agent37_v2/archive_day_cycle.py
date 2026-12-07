"""One sequential archive unit using the native worker and the append journal.

The caller supplies an already acquired and verified service lease; the
entrypoint issuing production leases is deliberately not in this module.
"""
from pathlib import Path
import os

from .archive_append_intent import ArchiveAppendIntent, append_verified_day
from .archive_master_checkpoint import BASELINE_COUNT, digest, inspect_checkpoint, validate_inventory
from .drive_v2_cas import PinnedRecordCAS
from .drive_v3 import DriveV3Reads
from .drive_v3_upload import DriveV3Uploads
from .master_transition import _mapping
from .legacy_handoff_gate import LegacyPauseGuard
from .state import canonical, lock, read, require, save
from .worker import process


def _check_private(root):
    require(root.is_absolute() and root == root.resolve() and root.is_dir()
            and not root.is_symlink() and (os.name != "posix" or
                (root.stat().st_uid == os.geteuid() and root.stat().st_mode & 0o077 == 0)),
            "ARCHIVE_CYCLE_PRIVATE_ROOT")


def _cursor_binding(snapshot, pins, epoch, writer):
    return digest(canonical({"checkpoint": snapshot.record_id, "inventory": pins["inventory_sha"],
        "baseline": pins["baseline_sha"], "destination": pins["destination"],
        "predecessor": pins["predecessor_sha"], "epoch": epoch, "writer": writer}))


def run_one_day(*, workspace, cas, reader, uploader, segment_bytes, lease_probe,
                epoch, writer, pins, first_previous, run_worker=process, recovery_only=False,
                scratch_workspace=None, legacy_guard=None):
    """Process or recover one entry; never silently skip an ambiguous write.

    A caller may loop only on APPEND_OBSERVED. All holds stop the cycle. This
    function deliberately does not implement cutover, grant assignment, rate
    allowances, or a scheduler installed into the target environment.
    """
    root = Path(workspace)
    _check_private(root)
    scratch_root=None if scratch_workspace is None else Path(scratch_workspace)
    if scratch_root is not None:
        _check_private(scratch_root)
        require(not (scratch_root == root or scratch_root in root.parents or root in scratch_root.parents)
                and root.stat().st_dev != scratch_root.stat().st_dev, "ARCHIVE_CYCLE_SPLIT_LAYOUT")
    require(isinstance(cas, PinnedRecordCAS) and isinstance(reader, DriveV3Reads)
            and isinstance(uploader, DriveV3Uploads) and reader is not uploader
            and uploader.folder == pins["destination"] and pins["destination"] in reader.allowed,
            "ARCHIVE_CYCLE_TRANSPORT_BINDING")
    require(type(segment_bytes) is int and 0 < segment_bytes <= 1024**3, "ARCHIVE_CYCLE_SEGMENT")
    require(digest(canonical(first_previous)) == pins["predecessor_sha"], "ARCHIVE_CYCLE_PREDECESSOR_PIN")
    require(legacy_guard is None or type(legacy_guard) is LegacyPauseGuard,
            "ARCHIVE_CYCLE_LEGACY_GUARD")
    files = validate_inventory(pins["inventory_raw"], pins["inventory_sha"])

    def check_legacy():
        if legacy_guard is not None:
            legacy_guard.check()

    def view():
        check_legacy()
        snapshot = cas.snapshot()
        require(lease_probe(snapshot, epoch, writer) is True, "ARCHIVE_CYCLE_LEASE_REQUIRED")
        doc = _mapping(snapshot.body)
        require((doc.get("epoch"), doc.get("writer")) == (epoch, writer), "ARCHIVE_CYCLE_FENCED")
        return snapshot, inspect_checkpoint(snapshot.body, checkpoint_sha=digest(snapshot.body), **pins)

    with lock(root/"archive-cycle.lock"):
        snapshot, catalog = view()
        pin = _cursor_binding(snapshot,pins,epoch,writer)
        cursor = root/"archive-cycle.json"
        require(not cursor.is_symlink() and (not cursor.exists() or cursor.is_file()),
                "ARCHIVE_CYCLE_UNSAFE_STATE")
        if cursor.exists():
            pos = read(cursor)
            require(type(pos) is dict and set(pos) == {"binding","position"}
                    and pos["binding"] == pin and type(pos["position"]) is int
                    and BASELINE_COUNT <= pos["position"] < len(files), "ARCHIVE_CYCLE_STATE_BINDING")
            index = pos["position"]
        else:
            if recovery_only:
                return "APPEND_HOLD_ABSENT"
            index = catalog["master_pass"]
            if index == len(files):
                return "ARCHIVE_COMPLETE"
            save(cursor, {"binding":pin,"position":index})
        require(catalog["master_pass"] in {index,index+1}, "ARCHIVE_CYCLE_POSITION_DIVERGED")

        def confirm():
            actual, confirmed = view()
            require(_cursor_binding(actual,pins,epoch,writer) == pin
                    and confirmed["master_pass"] == index+1
                    and confirmed["records"][index-BASELINE_COUNT]["source"] == files[index],
                    "ARCHIVE_CYCLE_APPEND_NOT_CONFIRMED")
            cursor.unlink()
            from .state import sync_dir
            sync_dir(root)
            return "APPEND_OBSERVED"

        # Deterministic day directory: a retry cannot switch to another worker
        # spool or create another archive generation for an unresolved day.
        day = root/("day-"+files[index]["name"][:-8])
        day.mkdir(mode=0o700,exist_ok=True)
        _check_private(day)
        path=day/"append-intent.json"
        intent=ArchiveAppendIntent(path,cas)
        require(not path.is_symlink(), "ARCHIVE_CYCLE_UNSAFE_STATE")
        if path.exists():
            outcome = intent.recover()
            return confirm() if outcome=="APPEND_OBSERVED" else outcome

        if recovery_only:
            return "APPEND_HOLD_ABSENT"
        require(catalog["master_pass"] == index, "ARCHIVE_CYCLE_NO_DURABLE_INTENT")
        previous=first_previous if index == BASELINE_COUNT else catalog["records"][-1]["manifest"]
        def check_publication():
            current, current_catalog = view()
            require(current == snapshot and current_catalog["master_pass"] == index,
                    "ARCHIVE_CYCLE_SNAPSHOT_CHANGED")

        extra={} if scratch_root is None else {"scratch_directory":scratch_root/day.name}
        if legacy_guard is not None:
            extra["before_remote_publication"] = check_publication
        output=run_worker(uploader,day/"worker",files[index],segment_bytes,
                          previous,False,files[index-1],**extra)
        before, rechecked=view()
        require(before == snapshot and rechecked["master_pass"] == index,
                "ARCHIVE_CYCLE_SNAPSHOT_CHANGED")
        outcome=append_verified_day(intent,reader,epoch=epoch,writer=writer,receipt=output,
                                    source=files[index],previous=previous,pins=pins,workspace=day,
                                    **({"before_replace": check_publication} if legacy_guard is not None else {}))
        require(outcome != "APPEND_ALREADY_PRESENT", "ARCHIVE_CYCLE_NO_DURABLE_INTENT")
        return confirm() if outcome=="APPEND_OBSERVED" else outcome
