"""Transactional, single-host pending queue. This is not the remote MASTER.

The queue is local to the intended service host. A queued receipt is a
candidate for promotion, not permission to change the official checkpoint.
"""
from contextlib import contextmanager
from datetime import date
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3

from .state import fingerprint, matches, read, require
from .worker import source_entry, verify_manifest

_GATES = ("DRIVE_RESTORE_PASS", "ZIP_MEMBERS_SHA256_PASS",
          "ORIGINAL_SHA256_PASS", "MANIFEST_READBACK_PASS")


def _hash(value):
    return type(value) is str and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def _json(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)


class NativeH24Ledger:
    """One local writer at transaction time; no Drive calls or MASTER writes."""
    def __init__(self, path, inventory_path, inventory_sha, certified_prefix,
                 destination, *, first_previous):
        path, inventory_path = Path(path), Path(inventory_path)
        require(path.is_absolute() and not path.is_symlink() and path.parent.is_dir()
                and (not path.exists() or path.is_file()), "H24_UNSAFE_LEDGER")
        raw = inventory_path.read_bytes()
        require(_hash(inventory_sha) and hashlib.sha256(raw).hexdigest() == inventory_sha,
                "H24_INVENTORY_PIN")
        original = [source_entry(s) for s in json.loads(raw)["files"]]
        days = [date.fromisoformat(s["name"][:-8]) for s in original]
        require(len(days) == 437 and len({s["drive_id"] for s in original}) == 437
                and all((b-a).days == 1 for a,b in zip(days,days[1:])), "H24_INVENTORY_ORDER")
        require(certified_prefix == original[:13], "H24_BASELINE_PREFIX_MISMATCH")
        from .transport import identifier
        self.destination = identifier(destination)
        require(type(first_previous) is dict and first_previous.get("kind") == "DW2_DIRECTORY"
                and _hash(first_previous.get("official_snapshot_manifest", {}).get("sha256")),
                "H24_PREDECESSOR_NOT_PINNED")
        self.base = _json({"schema":"H24_NATIVE_STAGING_V1", "inventory":inventory_sha,
                           "prefix":certified_prefix, "destination":self.destination,
                           "first_previous":first_previous})
        self.prefix = first_previous
        self.sources = original
        # Create with restrictive permissions before SQLite opens the inode.
        try:
            fd=os.open(path, os.O_CREAT | os.O_EXCL | os.O_RDWR, 0o600)
        except FileExistsError:
            info=path.lstat()
            require(not path.is_symlink() and path.is_file()
                    and (os.name != "posix" or (info.st_uid == os.geteuid() and info.st_mode & 0o077 == 0)),
                    "H24_UNSAFE_LEDGER")
        else:
            os.close(fd)
        self.db = sqlite3.connect(path, timeout=1.0, isolation_level=None)
        try:
            self.db.execute("PRAGMA journal_mode=DELETE")
            self.db.execute("PRAGMA synchronous=FULL")
            with self._transaction():
                self.db.execute("CREATE TABLE IF NOT EXISTS binding (id INTEGER PRIMARY KEY CHECK(id=1), body TEXT NOT NULL)")
                self.db.execute("CREATE TABLE IF NOT EXISTS staged (seq INTEGER PRIMARY KEY CHECK(seq>=13 AND seq<437), "
                                "receipt TEXT NOT NULL, manifest_sha TEXT NOT NULL UNIQUE, manifest_id TEXT NOT NULL UNIQUE)")
                self.db.execute("INSERT OR IGNORE INTO binding VALUES (1, ?)", (self.base,))
                require(self.db.execute("SELECT body FROM binding WHERE id=1").fetchone() == (self.base,),
                        "H24_QUEUE_REBIND_REFUSED")
        except BaseException:
            self.close()
            raise

    @contextmanager
    def _transaction(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.db.execute("COMMIT")
        except BaseException:
            if self.db.in_transaction:
                self.db.execute("ROLLBACK")
            raise

    def close(self):
        self.db.close()

    def _position(self):
        rows = self.db.execute("SELECT seq,receipt FROM staged ORDER BY seq").fetchall()
        require(all(seq == i for i,(seq,_) in enumerate(rows,13)), "H24_QUEUE_GAP")
        return 13+len(rows), json.loads(rows[-1][1])["manifest"] if rows else self.prefix

    def next_job(self):
        seq, previous = self._position()
        return (self.sources[seq], previous) if seq < len(self.sources) else None

    def stage_verified(self, receipt, readback):
        """Admit only the next complete, byte-pinned native worker receipt."""
        readback = Path(readback)
        require(type(receipt) is dict and receipt.get("status") == "VERIFIED"
                and type(receipt.get("integrity")) is dict
                and all(receipt["integrity"].get(k) is True for k in _GATES),
                "H24_RECEIPT_GATES_UNMET")
        source, manifest_ref = receipt.get("source"), receipt.get("manifest")
        require(source in self.sources[13:], "H24_SOURCE_NOT_IN_PENDING_INVENTORY")
        seq = self.sources.index(source)
        from .archive import validate_entry
        from .transport import identifier
        require(type(manifest_ref) is dict and _hash(manifest_ref.get("sha256")), "H24_MANIFEST_REF")
        validate_entry(manifest_ref)
        identifier(manifest_ref.get("drive_id"))
        require(not readback.is_symlink() and readback.is_file() and readback.stat().st_size <= 8_000_000
                and matches(fingerprint(readback), manifest_ref), "H24_READBACK_HASH_MISMATCH")
        manifest = read(readback)
        verify_manifest(manifest)
        require(manifest.get("source") == source and manifest.get("destination") == self.destination,
                "H24_MANIFEST_BINDING")
        canonical = _json(receipt)
        with self._transaction():
            row = self.db.execute("SELECT receipt FROM staged WHERE seq=?", (seq,)).fetchone()
            if row:
                require(row == (canonical,), "H24_RECEIPT_CONFLICT")
                return "ALREADY_STAGED"
            next_seq, previous = self._position()
            require(seq == next_seq and manifest.get("previous") == previous, "H24_RECEIPT_OUT_OF_ORDER")
            require(self.db.execute("SELECT 1 FROM staged WHERE manifest_id=? OR manifest_sha=?",
                                    (manifest_ref["drive_id"], manifest_ref["sha256"])).fetchone() is None,
                    "H24_MANIFEST_ALREADY_STAGED")
            self.db.execute("INSERT INTO staged VALUES (?, ?, ?, ?)",
                            (seq, canonical, manifest_ref["sha256"], manifest_ref["drive_id"]))
        return "STAGED_NOT_PROMOTED"
