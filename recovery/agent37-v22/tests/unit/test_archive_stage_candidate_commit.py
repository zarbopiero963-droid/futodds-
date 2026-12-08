"""Private candidate transaction fixtures: real local journal, no provider API."""
import os
from unittest.mock import Mock, patch

import pytest

from agent37_v2 import archive_stage_candidate_commit as module
from agent37_v2.archive_master_checkpoint import digest
from agent37_v2.drive_v2_cas import PinnedRecordCAS, Snapshot
from agent37_v2.legacy_handoff_gate import LegacyPauseGuard
from agent37_v2.state import Stop, canonical, save

pytestmark = pytest.mark.skipif(os.name != "posix", reason="POSIX private receipt")


@pytest.fixture
def candidate(tmp_path, monkeypatch):
    root, scratch = tmp_path / "state", tmp_path / "scratch"
    root.mkdir(mode=0o700)
    scratch.mkdir(mode=0o700)
    record = "candidate-record"
    source = {"name": "2025-09-29.parquet"}
    baseline = Snapshot(record, '"before"', b"before")
    result = Snapshot(record, '"after"', b"after")
    doc = {"version": "ARCHIVE_CLAIM_RECEIPT_V1", "profile_sha256": "a" * 64, "claim_sha256": "b" * 64,
           "control": "control-record", "catalog": record, "etag": '"issued"', "workspace": str(root),
           "epoch": 1, "writer": "qa-writer"}
    receipt = root / "archive-writer-claim.json"
    save(receipt, doc)
    cas, control = Mock(spec=PinnedRecordCAS), Mock(spec=PinnedRecordCAS)
    cas._file, cas._folder, cas._title = record, "qa-folder", "FUTODDS_QA_STAGE_CANDIDATE_Test"
    control._file, control._folder, control._title = doc["control"], cas._folder, "FUTODDS_QA_STAGE_CLAIM_Test"
    control.snapshot.return_value = Snapshot(control._file, doc["etag"], canonical({
        "schema": "ARCHIVE_WRITER_CLAIM_V1", "catalog_id": record, "profile_sha256": "a" * 64,
        "state": "CLAIMED", "claim_sha256": "b" * 64,
    }))
    cas.snapshot.return_value = baseline

    def replace(expected, payload):
        assert expected == baseline and payload == result.body
        cas.snapshot.return_value = result
        return result

    cas.replace.side_effect = replace
    guard = object.__new__(LegacyPauseGuard)
    guard._observed = (Snapshot("legacy", '"legacy"', b"history"), Snapshot("lock", '"lock"', b"lock"))
    with patch.object(LegacyPauseGuard, "check", return_value=True):
        monkeypatch.setattr(module, "inspect_checkpoint", lambda body, **k: (
            {"master_pass": 13, "next_file": source["name"]} if body == baseline.body else
            {"master_pass": 14, "records": [{"source": source}]}))
        prepare = Mock(return_value={"candidate": result.body})
        monkeypatch.setattr(module, "prepare_staged_catalog_entry", prepare)
        yield prepare, result, dict(root=root, scratch=scratch, cas=cas, claim_cas=control,
                                    baseline=baseline, legacy_guard=guard, profile_sha="a" * 64,
                                    claim_receipt_sha=digest(receipt.read_bytes()), staged_receipt=scratch / "staged.json",
                                    staged_sha="c" * 64, reader=Mock(), source=source, previous=None,
                                    pins={"destination": "staging-archive-folder"})


def test_claimed_qa_append_and_resume_do_not_restore_again(candidate):
    prepare, result, args = candidate
    first = module.append_first_staged_candidate(**args)
    assert first == {"status": "STAGE_QA_APPEND_OBSERVED", "authoritative_master": False,
                     "candidate_count": 14, "candidate_sha256": digest(result.body)}
    assert module.append_first_staged_candidate(**args) == first
    prepare.assert_called_once()
    args["cas"].replace.assert_called_once()


def test_ambiguous_append_cannot_be_resent_or_rebound(candidate):
    prepare, _, args = candidate
    args["cas"].replace.side_effect = Stop("CAS_OUTCOME_UNKNOWN")
    with pytest.raises(Stop, match="CAS_OUTCOME_UNKNOWN"):
        module.append_first_staged_candidate(**args)
    assert module.append_first_staged_candidate(**args)["status"] == "APPEND_HOLD_ABSENT"
    with pytest.raises(Stop, match="STAGE_QA_IDENTITY"):
        module.append_first_staged_candidate(**dict(args, staged_sha="d" * 64))
    prepare.assert_called_once()
    args["cas"].replace.assert_called_once()


def test_legacy_or_non_qa_destination_refused(candidate):
    prepare, _, args = candidate
    args["cas"]._title = "FUTODDS_MASTER"
    with pytest.raises(Stop, match="STAGE_QA_CATALOG_ONLY"):
        module.append_first_staged_candidate(**args)
    prepare.assert_not_called()
    args["cas"].replace.assert_not_called()


def test_lost_claim_during_restore_refuses_write(candidate):
    prepare, result, args = candidate
    control = args["claim_cas"].snapshot
    initial = control.return_value
    control.side_effect = [initial, Snapshot(initial.record_id, '"changed"', initial.body)]
    with pytest.raises(Stop, match="ARCHIVE_WRITER_CLAIM_LOST"):
        module.append_first_staged_candidate(**args)
    prepare.assert_called_once()
    args["cas"].replace.assert_not_called()


def test_committed_but_lost_response_recovers_by_observation(candidate):
    prepare, result, args = candidate
    cas = args["cas"]

    def lost_response(expected, payload):
        assert expected == args["baseline"] and payload == result.body
        cas.snapshot.return_value = result
        raise Stop("CAS_OUTCOME_UNKNOWN")

    cas.replace.side_effect = lost_response
    with pytest.raises(Stop, match="CAS_OUTCOME_UNKNOWN"):
        module.append_first_staged_candidate(**args)
    assert module.append_first_staged_candidate(**args)["status"] == "STAGE_QA_APPEND_OBSERVED"
    prepare.assert_called_once()
    cas.replace.assert_called_once()


def test_candidate_id_must_not_alias_a_legacy_record(candidate):
    prepare, _, args = candidate
    args["legacy_guard"]._observed = (args["baseline"],) + args["legacy_guard"]._observed[1:]
    with pytest.raises(Stop, match="STAGE_QA_LEGACY_ALIAS"):
        module.append_first_staged_candidate(**args)
    prepare.assert_not_called()
    args["cas"].replace.assert_not_called()
