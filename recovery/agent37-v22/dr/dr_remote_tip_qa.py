"""QA-only publication bridge. Real independent atomic authority is not supplied."""
from dr_backup_sidecar import (
    DESCRIPTOR, REMOTE, _closed, _descriptor, _remote, advance,
)


class TipConflict(ValueError):
    """Stop: remote authority is missing, behind, or not our exact pending tip."""


def _tip(descriptor, receipt):
    _descriptor(descriptor)
    _remote(receipt, descriptor)
    return {
        "generation": descriptor["generation"],
        "cursor_sha256": descriptor["cursor_sha256"],
        "previous_cursor_sha256": descriptor["previous_cursor_sha256"],
        **receipt,
    }


def _checked_tip(raw):
    keys = DESCRIPTOR | REMOTE
    _closed(raw, keys)
    return _tip({k: raw[k] for k in DESCRIPTOR}, {k: raw[k] for k in REMOTE})


def advance_with_tip(journal, exporter, publisher, readback, *,
                     bootstrap_tip, read_tip, compare_and_set):
    """Advance one backed-up generation through an independently durable CAS port.

    bootstrap_tip must come from an independently trusted exact anchor, not a
    Drive listing or this machine's journal. read_tip must return authenticated,
    authoritative current tip (not an eventually-consistent listing/cache).
    compare_and_set(expected, proposed) must atomically replace *only* expected,
    never insert on absence, delivering an unknown result if outcome is unclear.
    Its return value is ignored: only the independent read_tip confirms commit.
    A transport error may propagate; the durable pending journal survives.
    The readback adapter verifies bytes, destination, id and delta lineage
    against a trusted predecessor. This module does not verify a tar itself. The adapter receives the exact predecessor tip.
    No implementation of the actual authority or automatic gap recovery is
    provided. A Drive overwrite/version/listing is not this CAS contract.
    """
    trusted_anchor = _checked_tip(bootstrap_tip)
    if trusted_anchor["generation"] < 1:
        raise ValueError("confirmed nonempty anchor required")

    class GuardedJournal:
        def locked(self):
            return journal.locked()

        def save(self, payload):
            return journal.save(payload)

        def load(self):
            state = journal.load()
            if state["last_backup"] is not None:
                saved = state["last_backup"]
                predecessor = _tip(saved["descriptor"], saved["readback"])
            else:
                predecessor = trusted_anchor
            if (state["head"]["generation"] != predecessor["generation"]
                    or state["head"]["cursor_sha256"] != predecessor["cursor_sha256"]):
                raise TipConflict("journal head does not match exact confirmed anchor")
            pending = state["pending"]
            target = None
            if pending is not None and pending["object_id"] is not None:
                d = pending["descriptor"]
                target = _tip(d, {"object_id": pending["object_id"],
                                  "artifact_sha256": d["artifact_sha256"], "size": d["size"]})
            current = _checked_tip(read_tip())
            if current != predecessor and current != target:
                raise TipConflict("remote tip ahead, behind, or forked from local journal")
            self.predecessor = predecessor
            return state

    guarded = GuardedJournal()

    def confirm(object_id, desc):
        old = guarded.predecessor
        target = _tip(desc, {"object_id": object_id,
                             "artifact_sha256": desc["artifact_sha256"], "size": desc["size"]})
        if object_id == old["object_id"]:
            raise TipConflict("backup reused the previous object")
        verified = readback(object_id, dict(desc), dict(old))
        if verified is None:
            return None
        if _tip(desc, verified) != target:
            raise TipConflict("independent readback pointed at another object")
        current = _checked_tip(read_tip())
        if current == old:
            compare_and_set(dict(old), dict(target))
            current = _checked_tip(read_tip())
        if current == old:
            return None
        if current != target:
            raise TipConflict("remote tip changed to a conflicting publication")
        return verified

    return advance(guarded, exporter, publisher, confirm)
