from unittest.mock import Mock

import pytest

from agent37_v2.archive_writer_claim import acquire_claim, verify_live_claim
from agent37_v2.drive_v2_cas import PinnedRecordCAS, Snapshot
from agent37_v2.state import Stop, canonical

CONTROL, CATALOG = "control-record-123", "catalog-record-123"
PROFILE, CLAIM = "a"*64, "b"*64


@pytest.fixture
def election():
    base = {"schema":"ARCHIVE_WRITER_CLAIM_V1", "catalog_id":CATALOG,
            "profile_sha256":PROFILE, "state":"UNCLAIMED"}
    old = Snapshot(CONTROL, '"before"', canonical(base))
    new = Snapshot(CONTROL, '"after"', canonical(dict(base,state="CLAIMED",claim_sha256=CLAIM)))
    cas = Mock(spec=PinnedRecordCAS)
    cas.replace.return_value = new
    cas.snapshot.return_value = new
    return cas, old, new


def acquire(cas, old):
    return acquire_claim(cas, unclaimed=old, catalog_id=CATALOG, profile_sha=PROFILE, claim_sha=CLAIM)


def test_claim_once_and_observe(election):
    cas, old, new = election
    assert acquire(cas, old) == new
    cas.replace.assert_called_once_with(old, new.body)
    assert len(verify_live_claim(cas,pinned=new,catalog=Snapshot(CATALOG,'"cat"',b'{}'),
                                 profile_sha=PROFILE,claim_sha=CLAIM)) == 64


@pytest.mark.parametrize("reason", ["CAS_CONFLICT","CAS_OUTCOME_UNKNOWN"])
def test_failed_conditional_claim_is_not_replayed(election, reason):
    cas, old, _ = election
    cas.replace.side_effect = Stop(reason)
    with pytest.raises(Stop, match=reason):
        acquire(cas, old)
    assert cas.replace.call_count == 1
    cas.snapshot.assert_not_called()


def test_never_take_over_existing_claim(election):
    cas, _, new = election
    with pytest.raises(Stop, match="ARCHIVE_WRITER_CLAIM_SEED"):
        acquire(cas, new)
    cas.replace.assert_not_called()


@pytest.mark.parametrize("change", ["etag","body","catalog","profile","claim"])
def test_live_claim_binds_exact_identity(election, change):
    cas, _, new = election
    catalog = CATALOG if change!="catalog" else "other-catalog-123"
    if change=="etag":
        cas.snapshot.return_value = Snapshot(CONTROL,'"replacement"',new.body)
    if change=="body":
        cas.snapshot.return_value = Snapshot(CONTROL,new.etag,b"{}")
    with pytest.raises(Stop, match="ARCHIVE_WRITER_CLAIM_LOST"):
        verify_live_claim(cas,pinned=new,catalog=Snapshot(catalog,'"cat"',b'{}'),
                          profile_sha=PROFILE if change!="profile" else "c"*64,
                          claim_sha=CLAIM if change!="claim" else "d"*64)
