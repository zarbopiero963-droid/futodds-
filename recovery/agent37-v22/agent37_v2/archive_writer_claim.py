"""One-way CAS claim for a separately created, pinned writer-control record.

This is not a legacy fence. No expiry, automatic takeover, or retry after an
uncertain PUT: an apparently stale owner may still have an upload in flight.
"""
import re

from .archive_master_checkpoint import digest
from .drive_v2_cas import PinnedRecordCAS, Snapshot
from .state import canonical, require
from .transport import identifier

_SHA = re.compile(r"[a-f0-9]{64}")


def _sha(value):
    return type(value) is str and _SHA.fullmatch(value) is not None


def acquire_claim(cas, *, unclaimed, catalog_id, profile_sha, claim_sha):
    """Elect at most one holder from an independently pinned initial version."""
    require(isinstance(cas, PinnedRecordCAS) and type(unclaimed) is Snapshot
            and _sha(profile_sha) and _sha(claim_sha) and profile_sha != claim_sha,
            "ARCHIVE_WRITER_CLAIM_INPUT")
    control, catalog = identifier(unclaimed.record_id), identifier(catalog_id)
    require(control != catalog, "ARCHIVE_WRITER_CLAIM_ALIAS")
    initial = {"schema": "ARCHIVE_WRITER_CLAIM_V1", "catalog_id": catalog,
               "profile_sha256": profile_sha, "state": "UNCLAIMED"}
    require(unclaimed.body == canonical(initial), "ARCHIVE_WRITER_CLAIM_SEED")
    claimed = canonical(dict(initial, state="CLAIMED", claim_sha256=claim_sha))
    # replace verifies exact current version, performs one conditional PUT,
    # and confirms its result by readback. A conflict is never retried here.
    observed = cas.replace(unclaimed, claimed)
    require(type(observed) is Snapshot and observed.record_id == control
            and observed.etag != unclaimed.etag and observed.body == claimed,
            "ARCHIVE_WRITER_CLAIM_UNCONFIRMED")
    return observed


def verify_live_claim(cas, *, pinned, catalog, profile_sha, claim_sha):
    """Verify exact live control record, not just a matching writer string."""
    require(isinstance(cas, PinnedRecordCAS) and type(pinned) is Snapshot
            and type(catalog) is Snapshot and pinned.record_id != catalog.record_id
            and _sha(profile_sha) and _sha(claim_sha), "ARCHIVE_WRITER_CLAIM_INPUT")
    expected = {"schema": "ARCHIVE_WRITER_CLAIM_V1", "catalog_id": identifier(catalog.record_id),
                "profile_sha256": profile_sha, "state": "CLAIMED", "claim_sha256": claim_sha}
    actual = cas.snapshot()
    require(actual == pinned and pinned.body == canonical(expected), "ARCHIVE_WRITER_CLAIM_LOST")
    return digest(pinned.body)
