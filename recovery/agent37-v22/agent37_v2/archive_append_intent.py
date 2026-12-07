"""Prepare one certified archive append and reconcile an ambiguous CAS once.

The producer must pass a readback from its actual destination, not a QA receipt.
This module is a transaction primitive, not a cutover or service entry point.
"""
from pathlib import Path
import os

from .archive_master_checkpoint import digest, inspect_checkpoint
from .drive_v2_cas import PinnedRecordCAS, Snapshot
from .master_transition import _mapping
from .qa_archive_commit_runner import verify_worker_receipt
from .state import canonical, lock, read, require, save

LIMIT = 4 * 1024 * 1024


def prepare_append(snapshot, *, epoch, writer, receipt, raw_manifest, previous_pin, pins):
    """Build new bytes without overwriting the immutable baseline or prior entries."""
    require(type(snapshot) is Snapshot and type(epoch) is int and epoch > 0,
            "ARCHIVE_APPEND_FENCE")
    old = inspect_checkpoint(snapshot.body, checkpoint_sha=digest(snapshot.body), **pins)
    current = _mapping(snapshot.body)
    require((current["epoch"], current["writer"]) == (epoch, writer), "ARCHIVE_APPEND_FENCE")
    require(type(receipt) is dict and receipt.get("status") == "VERIFIED"
            and type(receipt.get("source")) is dict and type(receipt.get("manifest")) is dict
            and type(raw_manifest) is bytes and 0 < len(raw_manifest) <= 8_000_000,
            "ARCHIVE_APPEND_UNVERIFIED")
    ref = receipt["manifest"]
    require(ref.get("sha256") == digest(raw_manifest) and ref.get("size") == len(raw_manifest),
            "ARCHIVE_APPEND_MANIFEST_PIN")
    manifest = _mapping(raw_manifest)
    require(manifest.get("source") == receipt["source"]
            and manifest.get("destination") == pins["destination"],
            "ARCHIVE_APPEND_DESTINATION")
    require("previous" in manifest and canonical(manifest["previous"]) == canonical(previous_pin),
            "ARCHIVE_APPEND_PREDECESSOR")
    entry = {"source": receipt["source"], "manifest": ref, "status": "MASTER_PASS",
             "integrity": receipt.get("integrity"), "previous": manifest["previous"]}
    day = entry["source"].get("name")
    existing = [row for row in old["records"] if row["source"]["name"] == day]
    if existing:
        require(existing == [entry], "ARCHIVE_APPEND_REBIND")
        return snapshot.body
    require(day is not None and day == old["next_file"], "ARCHIVE_APPEND_OUT_OF_ORDER")
    current["commits"].append(entry)
    raw = canonical(current)
    require(len(raw) <= LIMIT, "ARCHIVE_APPEND_CAPACITY")
    inspect_checkpoint(raw, checkpoint_sha=digest(raw), **pins)
    return raw


class ArchiveAppendIntent:
    """One durable, record-bound CAS intent. An unchanged remote is not retry permission."""
    def __init__(self, path, cas):
        self.path = Path(path)
        root = self.path.parent
        require(self.path.is_absolute() and not root.is_symlink() and root.is_dir()
                and root == root.resolve()
                and (os.name != "posix" or (root.stat().st_uid == os.geteuid()
                     and root.stat().st_mode & 0o077 == 0))
                and isinstance(cas, PinnedRecordCAS), "ARCHIVE_INTENT_UNSAFE")
        self.cas = cas

    def _load(self):
        require(not self.path.is_symlink() and (not self.path.exists() or self.path.is_file()),
                "ARCHIVE_INTENT_UNSAFE")
        return read(self.path) if self.path.is_file() else None

    def _observe(self, pending):
        actual = self.cas.snapshot()
        require(type(actual) is Snapshot and actual.record_id == pending["record"],
                "ARCHIVE_INTENT_RECORD_MISMATCH")
        actual_sha = digest(actual.body)
        if actual_sha == pending["after"] and actual.etag != pending["etag"]:
            save(self.path, {**pending, "state": "OBSERVED", "committed_etag": actual.etag})
            return "APPEND_OBSERVED"
        require(pending["state"] != "OBSERVED", "ARCHIVE_INTENT_REMOTE_ROLLBACK")
        if actual_sha == pending["before"] and actual.etag == pending["etag"]:
            return "APPEND_HOLD_ABSENT"
        return "APPEND_HOLD_DIVERGED"

    def recover(self):
        with lock(self.path.with_suffix(".lock")):
            pending = self._load()
            require(pending is not None, "ARCHIVE_INTENT_MISSING")
            return self._observe(pending)

    def commit_one(self, snapshot, candidate, *, before_replace=None):
        """One attempt only; subsequent calls observe, never resend on absent bytes."""
        require(type(snapshot) is Snapshot and type(candidate) is bytes
                and 0 < len(candidate) <= LIMIT, "ARCHIVE_INTENT_INPUT")
        desired = {"record": snapshot.record_id, "etag": snapshot.etag,
                   "before": digest(snapshot.body), "after": digest(candidate), "state": "PENDING"}
        with lock(self.path.with_suffix(".lock")):
            old = self._load()
            if candidate == snapshot.body:
                require(self.cas.snapshot() == snapshot, "ARCHIVE_INTENT_SNAPSHOT_CHANGED")
                if old:
                    require(old.get("record") == snapshot.record_id and old.get("after") == desired["after"],
                            "ARCHIVE_INTENT_REBIND")
                    return self._observe(old)
                return "APPEND_ALREADY_PRESENT"
            if old:
                require(all(old.get(k) == desired[k] for k in ("record","etag","before","after")),
                        "ARCHIVE_INTENT_REBIND")
                return self._observe(old)
            if before_replace is not None:
                before_replace()
            save(self.path, desired)
            self.cas.replace(snapshot, candidate)
            return self._observe(desired)


def append_verified_day(intent, remote, *, epoch, writer, receipt, source, previous, pins, workspace,
                        before_replace=None):
    """Drive readback + candidate validation + durable CAS in one guarded call.

    No worker launch, legacy lock change, or implicit permission upgrade.
    The caller must enforce the approved service lease and pinned target.
    """
    require(isinstance(intent, ArchiveAppendIntent), "ARCHIVE_INTENT_REQUIRED")
    snapshot = intent.cas.snapshot()
    raw = verify_worker_receipt(remote, qa_folder=pins["destination"], expected_source=source,
                                receipt=receipt, workspace=workspace)
    proposed = prepare_append(snapshot, epoch=epoch, writer=writer, receipt=receipt,
                              raw_manifest=raw, previous_pin=previous, pins=pins)
    return intent.commit_one(snapshot, proposed, before_replace=before_replace)
