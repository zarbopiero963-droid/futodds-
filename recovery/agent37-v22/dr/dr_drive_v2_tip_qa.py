"""QA-only remote-tip port over an already authorized Drive v2 CAS record."""
import json
import re

import httpx

from agent37_v2.drive_v2_cas import PinnedRecordCAS
from agent37_v2.state import Stop
from dr_remote_tip_qa import TipConflict, _checked_tip

SCHEMA = "FUTODDS_DR_REMOTE_TIP_V1"
SCOPE = "ISOLATED_BACKUP_QA_ONLY"
MAX_BODY = 2048
CHAIN = re.compile(r"[0-9a-f]{64}")


class QAPinnedTipPort:
    """Bind two independent clients to a pre-existing, externally qualified QA pin.

    Caller must verify owner-only ACL/folder pin, independent readonly grant,
    and trust anchor out of band. Client identity is not OAuth scope evidence.
    No provisioning, grant creation, listing, insert, or retries. Readback here
    confirms authority record bytes only; the bridge still verifies delta bytes
    and reconstructs against the predecessor via a separate artifact port.
    """

    def __init__(self, *, reader, writer, record_id, folder_id, title, chain):
        if (type(reader) is not PinnedRecordCAS or type(writer) is not PinnedRecordCAS
                or reader is writer or type(chain) is not str or not CHAIN.fullmatch(chain)
                or chain == "0" * 64
                or any((client._file, client._folder, client._title) !=
                       (record_id, folder_id, title) for client in (reader, writer))):
            raise ValueError("invalid or nonindependent QA authority pin")
        self.reader, self.writer = reader, writer
        self.record_id, self.chain = record_id, chain

    def _encode(self, tip):
        tip = _checked_tip(tip)
        if tip["generation"] < 1 or tip["object_id"] == self.record_id:
            raise ValueError("unconfirmed tip or authority/artifact alias")
        return json.dumps({"schema": SCHEMA, "scope": SCOPE, "chain": self.chain, "tip": tip},
                          sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")

    def _read(self):
        snap = self.reader.snapshot()
        if snap.record_id != self.record_id or not 1 <= len(snap.body) <= MAX_BODY:
            raise TipConflict("wrong QA authority object or body size")
        try:
            raw = json.loads(snap.body)
            tip = raw["tip"]
            if self._encode(tip) != snap.body:
                raise ValueError("noncanonical or unbound QA authority body")
        except (ValueError, KeyError, TypeError, RecursionError):
            raise TipConflict("malformed or unbound QA authority record") from None
        return snap, tip

    def read_tip(self):
        return self._read()[1]

    def compare_and_set(self, expected, proposed):
        """One conditional attempt; callers independently reread the tip for progress.

        Returning None intentionally conveys no confirmation, even after 200;
        412 and ambiguous failures are reconciled via independent read_tip.
        A changed expected tip stops before attempting any write.
        """
        before, after = self._encode(expected), self._encode(proposed)
        if (proposed["generation"] != expected["generation"] + 1
                or proposed["previous_cursor_sha256"] != expected["cursor_sha256"]
                or any(proposed[k] == expected[k] for k in ("cursor_sha256", "object_id"))):
            raise TipConflict("nonadjacent or aliased QA authority update")
        snapshot, _ = self._read()
        if snapshot.body != before:
            return None
        try:
            self.writer.replace(snapshot, after)
        except Stop as exc:
            if exc.code not in {"CAS_CONFLICT", "CAS_OUTCOME_UNKNOWN"}:
                raise
        except httpx.HTTPError:
            pass
        return None
