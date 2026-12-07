import os
from unittest.mock import Mock, patch

import pytest

from agent37_v2.archive_claimed_service import run_claimed_foreground
from agent37_v2.drive_v2_cas import PinnedRecordCAS, Snapshot
from agent37_v2.legacy_handoff_gate import LegacyPauseGuard
from agent37_v2.state import Stop, canonical, save
from agent37_v2.archive_master_checkpoint import digest

pytestmark = pytest.mark.skipif(os.name != "posix", reason="POSIX private receipt")


@pytest.fixture
def lane(tmp_path):
    tmp_path.chmod(0o700)
    doc = {"version":"ARCHIVE_CLAIM_RECEIPT_V1","profile_sha256":"a"*64,"claim_sha256":"b"*64,
           "control":"control-record-123","catalog":"catalog-record-123","etag":'"issued"',
           "workspace":str(tmp_path),"epoch":1,"writer":"qa-writer-123"}
    receipt = tmp_path/"archive-writer-claim.json"
    save(receipt,doc)
    control = Mock(spec=PinnedRecordCAS)
    control.snapshot.return_value = Snapshot(doc["control"],doc["etag"],canonical({
        "schema":"ARCHIVE_WRITER_CLAIM_V1","catalog_id":doc["catalog"],"profile_sha256":"a"*64,
        "state":"CLAIMED","claim_sha256":"b"*64}))
    # Exact mock instance type for the existing guard check. No fixture
    # claims production authority and no provider API is contacted.
    guard = object.__new__(LegacyPauseGuard)
    return doc,receipt,dict(workspace=tmp_path,profile_sha="a"*64,receipt_sha=digest(receipt.read_bytes()),
                            claim_cas=control,cas=Mock(spec=PinnedRecordCAS),reader=None,uploader=None,
                            pins={},first_previous={},segment_bytes=1024,legacy_guard=guard)


def test_service_restart_reverifies_same_claim_without_acquiring(lane):
    doc, _, args = lane
    def cycle(**kwargs):
        assert kwargs["lease_probe"](Snapshot(doc["catalog"],'"catalog"',b"{}"),1,doc["writer"])
        return "ARCHIVE_COMPLETE"
    module = "agent37_v2.archive_claimed_service"
    with patch(module+".run_foreground",side_effect=lambda **k:k["step"]()), patch(module+".run_one_day",side_effect=cycle):
        assert run_claimed_foreground(**args) == "ARCHIVE_COMPLETE"
        assert run_claimed_foreground(**args) == "ARCHIVE_COMPLETE"
    assert args["claim_cas"].snapshot.call_count == 2
    args["claim_cas"].replace.assert_not_called()


def test_refuses_changed_local_receipt_pin(lane):
    doc, path, args = lane
    save(path,dict(doc,writer="other-writer"))
    with pytest.raises(Stop,match="ARCHIVE_SERVICE_CLAIM_RECEIPT_PIN"):
        run_claimed_foreground(**args)
    args["claim_cas"].snapshot.assert_not_called()


def test_drift_between_cycle_checks_stops(lane):
    doc, _, args = lane
    control = args["claim_cas"]
    original = control.snapshot.return_value
    control.snapshot.side_effect = [original,Snapshot(original.record_id,'"changed"',original.body)]
    def cycle(**kwargs):
        snap = Snapshot(doc["catalog"],'"catalog"',b"{}")
        lease = kwargs["lease_probe"]
        assert lease(snap,1,doc["writer"])
        lease(snap,1,doc["writer"])
    module = "agent37_v2.archive_claimed_service"
    with patch(module+".run_foreground",side_effect=lambda **k:k["step"]()), patch(module+".run_one_day",side_effect=cycle):
        with pytest.raises(Stop,match="ARCHIVE_WRITER_CLAIM_LOST"):
            run_claimed_foreground(**args)
    control.replace.assert_not_called()


def test_foreground_real_local_lock_and_persistent_restart(lane):
    from agent37_v2.state import lock, read

    doc, _, args = lane
    root = args["workspace"]
    steps = []
    def cycle(**kwargs):
        snap = Snapshot(doc["catalog"],'"catalog"',b"{}")
        assert kwargs["lease_probe"](snap,1,doc["writer"])
        steps.append(kwargs["recovery_only"])
        if len(steps) == 1:
            raise Stop("STOP_REQUESTED")
        return "ARCHIVE_COMPLETE"

    with patch("agent37_v2.archive_claimed_service.run_one_day",side_effect=cycle):
        with lock(root/"archive-service.lock"), pytest.raises(Stop,match="ALREADY_RUNNING"):
            run_claimed_foreground(**args)
        assert not steps
        assert run_claimed_foreground(**args) == "STOPPED"
        previous = read(root/"archive-service-state.json")
        assert previous["state"] == "STOPPED"
        assert run_claimed_foreground(**args) == "COMPLETE"
        later = read(root/"archive-service-state.json")
        assert previous["service_pin"] == later["service_pin"]
    assert steps == [False,False]
    args["claim_cas"].replace.assert_not_called()
