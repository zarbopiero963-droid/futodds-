import hashlib
import json

import pytest

from agent37_v2.drive_v2_cas import Snapshot
from agent37_v2.legacy_handoff_gate import inspect_handoff
from agent37_v2.state import Stop


def record(i, value, etag='"first"'):
    return Snapshot(i, etag, json.dumps(value).encode())


def pins(cp, lk):
    return {"checkpoint_sha": hashlib.sha256(cp.body).hexdigest(),
            "lock_sha": hashlib.sha256(lk.body).hexdigest()}


def pair():
    same = {"processing_state": "STOPPED_CONTROLLED", "transfer_authorized": False,
            "new_parquet_started": False, "in_progress_parquet": None,
            "next_file": "2025-09-29.parquet", "handover_report_drive_id": "ref",
            "transfer_gate": "pending"}
    cp = record("checkpoint", {**same, "status": "PAUSED_HANDOVER_PENDING_PR16",
                "checkpoint_version": "MASTER_UNIFIED_V2", "master_pass_files": 13,
                "total_files": 437, "last_master_pass": "2025-09-28.parquet"})
    lk = record("lock", {**same, "status": "RELEASED_HANDOVER", "master_pass_files_after": 13,
                "committed_checkpoint_sha256": hashlib.sha256(cp.body).hexdigest()})
    return cp, lk


def test_paired_pause_is_not_a_lease():
    cp, lk = pair()
    r = inspect_handoff(lambda: cp, lambda: lk, **pins(cp, lk))
    assert r == {"status": "LEGACY_PAUSE_PAIR_OBSERVED", "master_pass": 13, "total": 437,
                 "legacy_writer_excluded": False, "production_write_authorized_by_report": False}


@pytest.mark.parametrize("role", ["cp", "lock"])
def test_same_bytes_with_new_version_break_stability(role):
    cp, lk = pair()
    cpx = Snapshot(cp.record_id, '"second"', cp.body) if role == "cp" else cp
    lkx = Snapshot(lk.record_id, '"second"', lk.body) if role == "lock" else lk
    with pytest.raises(Stop, match="HANDOFF_CHANGED_DURING_OBSERVATION"):
        inspect_handoff(iter([cp,cpx]).__next__, iter([lk,lkx]).__next__, **pins(cp, lk))


@pytest.mark.parametrize("delta, code", [
    ({"committed_checkpoint_sha256": "0"*64}, "HANDOFF_CROSS_LINK_MISMATCH"),
    ({"next_file": "2025-09-30.parquet"}, "HANDOFF_CROSS_LINK_MISMATCH"),
    ({"master_pass_files_after": 14}, "HANDOFF_CROSS_LINK_MISMATCH"),
    ({"transfer_authorized": 0}, "HANDOFF_NOT_CONTROLLED_STOP"),
    ({"in_progress_parquet": "active"}, "HANDOFF_NOT_CONTROLLED_STOP"),
    ({"status": "ACTIVE"}, "HANDOFF_LEGACY_STATE_MISMATCH"),
])
def test_mixed_or_active_records_fail_closed(delta, code):
    cp, lk = pair()
    lk = record("lock", {**json.loads(lk.body), **delta})
    with pytest.raises(Stop, match=code):
        inspect_handoff(lambda: cp, lambda: lk, **pins(cp, lk))


def test_alias_and_bad_pin_rejected():
    cp, lk = pair()
    alias = Snapshot(cp.record_id, lk.etag, lk.body)
    with pytest.raises(Stop, match="HANDOFF_DISTINCT_RECORDS_REQUIRED"):
        inspect_handoff(lambda: cp, lambda: alias, **pins(cp, lk))
    with pytest.raises(Stop, match="HANDOFF_RECORD_PIN_MISMATCH"):
        inspect_handoff(lambda: cp, lambda: lk, checkpoint_sha="0"*64,
                        lock_sha=pins(cp, lk)["lock_sha"])


@pytest.mark.parametrize("role", [0, 1])
def test_guard_keeps_original_etags_over_entire_session(role):
    from agent37_v2.legacy_handoff_gate import LegacyPauseGuard
    cp, lk = pair()
    state = [cp, lk]
    guard = LegacyPauseGuard(lambda: state[0], lambda: state[1], **pins(cp, lk))
    assert guard.check() is True
    previous = state[role]
    state[role] = Snapshot(previous.record_id, '"new"', previous.body)
    with pytest.raises(Stop, match="HANDOFF_LEGACY_VERSION_DRIFT"):
        guard.check()


def test_external_version_pins_prevent_same_byte_rebind_on_restart():
    from agent37_v2.legacy_handoff_gate import LegacyPauseGuard
    cp,lk=pair()
    prior=(cp.etag,lk.etag)
    assert LegacyPauseGuard(lambda:cp,lambda:lk,expected_etags=prior,**pins(cp,lk)).check()
    revoked=Snapshot(cp.record_id,'"other-version"',cp.body)
    with pytest.raises(Stop,match="HANDOFF_LEGACY_VERSION_DRIFT"):
        LegacyPauseGuard(lambda:revoked,lambda:lk,expected_etags=prior,**pins(cp,lk))


@pytest.mark.parametrize("pins_invalid", [("weak", '"ok"'), ('W/"weak"', '"ok"'), ('"only"',)])
def test_bad_version_pins_require_no_read(pins_invalid):
    from agent37_v2.legacy_handoff_gate import LegacyPauseGuard
    def no_read(): pytest.fail("Invalid version pin invoked a reader")
    with pytest.raises(Stop,match="HANDOFF_LEGACY_ETAG_PIN"):
        LegacyPauseGuard(no_read,no_read,checkpoint_sha="a"*64,lock_sha="b"*64,
                         expected_etags=pins_invalid)
