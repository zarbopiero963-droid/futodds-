import pytest

from futodds.reconcile.entities import normalize_name, propose_name_matches
from futodds.reconcile.parquet_master_anomalies import (
    ANOMALIES,
    MasterWriteAttemptError,
    evaluate_snapshot,
    refuse_master_write,
)


def test_name_normalization_and_unproven_matches():
    assert normalize_name("  Atlético  Madrid ") == "atletico madrid"
    proposed = propose_name_matches(
        [("t1", "Juventus"), ("t2", "Milan")],
        [("x9", "juventus"), ("x8", "Inter")],
    )
    assert len(proposed) == 1
    assert proposed[0].left_id == "t1"
    assert proposed[0].demonstrated is False


def test_anomaly_plan_is_read_only_and_complete():
    ids = {a.anomaly_id for a in ANOMALIES}
    assert "A1_2025_09_16_REFERENCE_CERTIFICATION" in ids
    assert "A2_INGEST_STATE_INCONSISTENT" in ids
    assert "A3_DUPLICATE_INDEX_FILENAMES" in ids
    assert "A4_LEGACY_MIXED_WITH_MASTER" in ids
    assert all(a.writes_master is False for a in ANOMALIES)
    # Physical absence is not automatically a failure
    a1 = next(a for a in ANOMALIES if a.anomaly_id.startswith("A1"))
    assert "not by itself a MASTER failure" in a1.observed or "not automatically" in a1.interpretation.lower() or "BEFORE any reclassification" in a1.planned_action or "before" in a1.interpretation.lower()


def test_refuse_master_write_and_lock_awareness():
    with pytest.raises(MasterWriteAttemptError):
        refuse_master_write("/drive/MASTER/CHECKPOINTS/MASTER_LOCK.json")
    with pytest.raises(MasterWriteAttemptError):
        refuse_master_write("C:\\foo\\MASTER\\ingest_state.json")
    # A Grok CSV path is fine (function only guards MASTER artefacts)
    refuse_master_write("/drive/CSV_MASTER/AUDIT/report.json")
    locked = evaluate_snapshot(
        {
            "lock_active": True,
            "lock_owner": "CODEX_FUTODDS_MASTER",
            "reference_only_days": ["2025-09-16"],
            "ingest_state_status": "MASTER_AUDIT_PENDING",
            "checkpoint_status": "MASTER_PASS",
            "indexes_duplicate_names": ["ingest_state.json"],
        }
    )
    assert locked["ready_to_verify"] is False
    assert locked["writes_master"] is False
    assert any("Lock is active" in f for f in locked["findings"])
    assert any("2025-09-16" in f for f in locked["findings"])
