"""Transactional proof for an isolated clone; never the production checkpoint."""
from datetime import date
import base64
import hashlib
import json
import re

from .drive_v2_cas import PinnedRecordCAS
from .state import Stop, require

_SCHEMA = "FUTODDS_MASTER_TX_QA_V1"
_HASH = re.compile(r"[0-9a-f]{64}")
_RUN = re.compile(r"[a-zA-Z0-9_-]{1,80}")
_GATES = ("DRIVE_RESTORE_PASS", "ZIP_MEMBERS_SHA256_PASS",
          "ORIGINAL_SHA256_PASS", "MANIFEST_READBACK_PASS")


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _json(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def initial_state(base, inventory, predecessor):
    """Embed exact historical checkpoint bytes; never reserialize the baseline."""
    require(isinstance(base, bytes) and 0 < len(base) <= 1024 * 1024, "TX_BASE_SIZE")
    return _json({"schema": _SCHEMA, "base": base64.b64encode(base).decode(),
                  "base_sha256": _digest(base), "inventory_sha256": _digest(_json(inventory)),
                  "predecessor_sha256": _digest(_json(predecessor)),
                  "epoch": 0, "writer": None, "pending_commits": []})


class MasterCloneTransaction:
    """A single CAS is the commit point for both fence and candidate entry.

    An unknown outcome is resolved by a new read, not an unconditional replay.
    The immutable baseline and all previously appended entries are retained.
    Entries are staging evidence, never official MASTER_PASS declarations.
    """
    def __init__(self, *, file_id, folder_id, title, access_token,
                 baseline_sha256, inventory, predecessor_sha256, transport=None):
        require(bool(re.fullmatch(r"FUTODDS_QA_MASTER_TX_[a-f0-9]{32}\.json", title)),
                "TX_QA_TITLE_REQUIRED")
        require(isinstance(baseline_sha256, str) and _HASH.fullmatch(baseline_sha256),
                "TX_BASE_PIN")
        require(type(inventory) is list and len(inventory) == 437, "TX_INVENTORY_COUNT")
        try:
            require(all(isinstance(n, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}\.parquet", n)
                        for n in inventory), "TX_INVENTORY_NAME")
            days = [date.fromisoformat(n[:-8]) for n in inventory]
        except ValueError:
            raise Stop("TX_INVENTORY_NAME") from None
        require(all((b-a).days == 1 for a,b in zip(days, days[1:])), "TX_INVENTORY_ORDER")
        self._cas = PinnedRecordCAS(file_id=file_id, folder_id=folder_id, title=title,
                                    access_token=access_token, transport=transport)
        require(isinstance(predecessor_sha256, str) and _HASH.fullmatch(predecessor_sha256),
                "TX_PREDECESSOR_PIN")
        self._predecessor = predecessor_sha256
        self._base = baseline_sha256
        self._folder = folder_id
        self._inventory = tuple(inventory)
        self._inventory_hash = _digest(_json(inventory))
        self._intent_scope = _digest(_json([file_id, folder_id, title, self._base,
                                           self._inventory_hash, self._predecessor]))

    @property
    def intent_scope(self):
        return self._intent_scope


    def close(self):
        self._cas.close()

    def _read(self):
        snap = self._cas.snapshot()
        try:
            d = json.loads(snap.body)
            base = base64.b64decode(d["base"], validate=True)
        except (ValueError, KeyError, TypeError):
            raise Stop("TX_BAD_RECORD") from None
        require(d.get("schema") == _SCHEMA and d.get("base_sha256") == self._base
                and _digest(base) == self._base and d.get("inventory_sha256") == self._inventory_hash
                and d.get("predecessor_sha256") == self._predecessor,
                "TX_PIN_MISMATCH")
        epoch, writer, entries = (d.get(k) for k in ("epoch", "writer", "pending_commits"))
        require(type(epoch) is int and epoch >= 0
                and ((epoch == 0 and writer is None)
                     or (epoch > 0 and isinstance(writer, str) and _RUN.fullmatch(writer)))
                and type(entries) is list and len(entries) <= 424, "TX_BAD_RECORD")
        ids = set()
        for index, entry in enumerate(entries, 13):
            require(type(entry) is dict and entry.get("source") == self._inventory[index]
                    and entry.get("status") == "CLONE_STAGED"
                    and isinstance(entry.get("manifest_id"), str)
                    and entry["manifest_id"] not in ids
                    and isinstance(entry.get("manifest_sha256"), str)
                    and _HASH.fullmatch(entry["manifest_sha256"]), "TX_CHAIN_MISMATCH")
            ids.add(entry["manifest_id"])
        return snap, d

    def status(self):
        _, d = self._read()
        return d["epoch"], d["writer"], len(d["pending_commits"])

    def fence(self, *, expected_epoch, new_writer):
        """Explicit takeover conditional on the epoch observed by the caller."""
        require(type(expected_epoch) is int and isinstance(new_writer, str)
                and _RUN.fullmatch(new_writer), "TX_WRITER_INVALID")
        snap, d = self._read()
        require(d["epoch"] == expected_epoch, "TX_STALE_WRITER")
        d["epoch"], d["writer"] = expected_epoch + 1, new_writer
        self._cas.replace(snap, _json(d))
        return d["epoch"]

    def stage(self, *, epoch, writer, receipt, manifest_bytes):
        require(type(epoch) is int and epoch > 0 and isinstance(writer, str)
                and _RUN.fullmatch(writer), "TX_STALE_WRITER")
        entry, manifest = self.validate_stage(receipt, manifest_bytes)
        return self._write_validated_stage(epoch, writer, entry, manifest)

    def validate_stage(self, receipt, manifest_bytes):
        require(type(receipt) is dict and receipt.get("status") == "VERIFIED"
                and type(receipt.get("integrity")) is dict
                and all(receipt["integrity"].get(g) is True for g in _GATES),
                "TX_UNCERTIFIED")
        source, ref = receipt.get("source"), receipt.get("manifest")
        require(type(source) is dict and type(ref) is dict
                and type(manifest_bytes) is bytes and 0 < len(manifest_bytes) <= 8_000_000
                and ref.get("sha256") == _digest(manifest_bytes)
                and ref.get("size") == len(manifest_bytes)
                and isinstance(ref.get("drive_id"), str) and _RUN.fullmatch(ref["drive_id"]),
                "TX_MANIFEST_PIN")
        try:
            manifest = json.loads(manifest_bytes)
        except ValueError:
            raise Stop("TX_MANIFEST_PIN") from None
        require(type(manifest) is dict and manifest.get("source") == source
                and manifest.get("destination") == self._folder, "TX_MANIFEST_BINDING")
        entry = {"source": source.get("name"), "manifest_id": ref["drive_id"],
                 "manifest_sha256": ref["sha256"], "status": "CLONE_STAGED"}
        require(type(entry["source"]) is str and entry["source"] in self._inventory[13:],
                "TX_SOURCE_OUT_OF_ORDER")
        return entry, manifest

    @staticmethod
    def _entry_is_present(d, entry):
        existing = next((e for e in d["pending_commits"] if e["source"] == entry["source"]), None)
        if existing is None:
            return False
        require(existing == entry, "TX_REPLAY_MISMATCH")
        return True

    def observe_stage(self, entry):
        """Read only: authenticate an exact append by its source and manifest identity."""
        _, d = self._read()
        return self._entry_is_present(d, entry)

    def fence_absent_stage(self, entry, *, prior_epoch, expected_epoch, new_writer):
        """Prove absence at a new fenced epoch, or observe the original append."""
        require(type(prior_epoch) is int and type(expected_epoch) is int
                and 0 < prior_epoch <= expected_epoch
                and type(new_writer) is str and _RUN.fullmatch(new_writer),
                "TX_WRITER_INVALID")
        snap, d = self._read()
        if self._entry_is_present(d, entry):
            return True
        require(d["epoch"] == expected_epoch and d["writer"] != new_writer, "TX_STALE_WRITER")
        d["epoch"], d["writer"] = expected_epoch + 1, new_writer
        self._cas.replace(snap, _json(d))
        _, observed = self._read()
        require((observed["epoch"], observed["writer"]) == (expected_epoch + 1, new_writer),
                "TX_STALE_WRITER")
        return self._entry_is_present(observed, entry)

    def _write_validated_stage(self, epoch, writer, entry, manifest):
        snap, d = self._read()
        require((d["epoch"], d["writer"]) == (epoch, writer), "TX_STALE_WRITER")
        entries = d["pending_commits"]
        existing = next((e for e in entries if e["source"] == entry["source"]), None)
        if existing is not None:
            require(existing == entry, "TX_REPLAY_MISMATCH")
            return "ALREADY_STAGED"
        require(len(entries) < 424 and self._inventory[len(entries)+13] == entry["source"]
                and all(e["manifest_id"] != entry["manifest_id"] for e in entries),
                "TX_SOURCE_OUT_OF_ORDER")
        if entries:
            prev = manifest.get("previous")
            require(type(prev) is dict and prev.get("drive_id") == entries[-1]["manifest_id"]
                    and prev.get("sha256") == entries[-1]["manifest_sha256"], "TX_PREDECESSOR_MISMATCH")
        else:
            require(_digest(_json(manifest.get("previous"))) == self._predecessor,
                    "TX_PREDECESSOR_MISMATCH")
        entries.append(entry)
        self._cas.replace(snap, _json(d))
        return "STAGED_NOT_PROMOTED"
