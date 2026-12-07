from contextlib import contextmanager
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from agent37_v2.archive_service_check import inspect_service
from agent37_v2.drive_v2_cas import Snapshot
from agent37_v2.state import Stop, canonical


@pytest.fixture
def wired(tmp_path):
    module = "agent37_v2.archive_service_check"
    bound={"preflight":{"workspace":str(tmp_path),"reader_grant":"r","writer_grant":"w",
                        "drive":{"origins":{"folder":"originals"},"records":{
                            "checkpoint":{"id":"old-catalog","parent":"historic"},
                            "lock":{"id":"old-lock","parent":"historic","sha256":"e"*64}}},
                        "titles":{"checkpoint":"master.json","lock":"lock.json"}},
           "proposal":{"claim":{"id":"new-claim","title":"claim"},
                       "catalog":{"id":"new-catalog","title":"catalog"},
                       "legacy_etags":['"one"','"two"'],"predecessor":{"folder":"old-products"}},
           "pins":{"destination":"new-products","baseline_sha":"c"*64}}
    receipt={"control":"new-claim","catalog":"new-catalog","epoch":1,"writer":"bound-writer","claim_sha256":"b"*64}
    pin=Snapshot("new-claim",'"claim-etag"',b"claim")
    reader = lambda: "read-fixture"
    writer = lambda: "write-fixture"
    handles = {}

    @contextmanager
    def grants(**kwargs):
        assert kwargs["originals_folder"] == "originals"
        assert kwargs["legacy_folder"] == "old-products"
        yield SimpleNamespace(token_supplier=reader), object(), writer

    def record(*,file_id,folder_id,title,access_token,transport):
        historical = file_id.startswith("old-")
        assert access_token is (reader if historical else writer)
        assert folder_id==("historic" if historical else "new-products")
        h=Mock()
        h.snapshot.return_value=Snapshot(file_id,'"stable"',canonical({"epoch":1,"writer":"bound-writer"}))
        handles[file_id]=h
        return h

    with (patch(module+".bind_profile",return_value=bound),
          patch(module+"._receipt",return_value=(receipt,pin)),
          patch(module+".archive_drive_split",side_effect=grants),
          patch(module+".PinnedRecordCAS",side_effect=record),
          patch(module+".LegacyPauseGuard") as guard,
          patch(module+".verify_live_claim") as claim,
          patch(module+".inspect_checkpoint",return_value={"master_pass":13,"next_file":"2025-09-29.parquet"})):
        yield receipt,handles,guard,claim


def test_bound_remote_records_are_only_observed(wired):
    _,handles,guard,claim = wired
    result = inspect_service("private-profile","a"*64,"d"*64)
    assert result=={"status":"SERVICE_RECORDS_OBSERVED_NO_AUTHORITY","catalog_candidate_count":13,
                    "inventory_count":437,"next_file":"2025-09-29.parquet","legacy_writer_excluded":False,
                    "production_started":False}
    assert set(handles)=={"old-catalog","old-lock","new-catalog","new-claim"}
    assert handles["new-catalog"].snapshot.call_count == 2
    assert guard.call_args.kwargs["expected_etags"] == ('"one"','"two"')
    guard.return_value.check.assert_called_once()
    claim.assert_called_once()
    for handle in handles.values():
        handle.replace.assert_not_called()
        handle.close.assert_called_once()


def test_refuse_receipt_with_wrong_record_before_connecting(wired):
    receipt,handles,_,claim = wired
    receipt["catalog"]="old-catalog"
    with pytest.raises(Stop,match="ARCHIVE_SERVICE_PROFILE_CLAIM_ALIAS"):
        inspect_service("private-profile","a"*64,"d"*64)
    assert handles=={}
    claim.assert_not_called()


def test_refuse_failed_legacy_guard_before_opening_new_records(wired):
    _,handles,guard,claim = wired
    guard.side_effect=Stop("HANDOFF_LEGACY_VERSION_DRIFT")
    with pytest.raises(Stop,match="HANDOFF_LEGACY_VERSION_DRIFT"):
        inspect_service("private-profile","a"*64,"d"*64)
    assert set(handles)=={"old-catalog","old-lock"}
    claim.assert_not_called()
