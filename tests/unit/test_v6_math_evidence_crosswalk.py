"""Crosswalk cannot substitute declarations for an independent test result."""
import pytest
from scripts import v6_math_evidence_crosswalk as audit


def inputs():
    doc = {"slot_id":"1", "math_equivalence_state":"VERIFIED_INDEPENDENT",
           "independent_reference_method":"NOT_YET_EXECUTED", "verification_batch":"legacy",
           "math_max_abs_error":"see tests/scientific/missing.py"}
    tech = {"slot_id":"1", "mathematics_verified":"YES_SYNTHETIC_UNIT", "pr9_unit_test_evidence":""}
    stage = {"slot_id":"1", "math_evidence":"YES_SYNTHETIC_UNIT","code":"YES",
             "software_hard":"NO","real_data_exercised":"NO","predictive_oos_certified":"NO"}
    return [doc],[tech],[stage]


@pytest.mark.fast
def test_unexecuted_legacy_reference_remains_pending(tmp_path, monkeypatch):
    monkeypatch.setattr(audit,"SLOTS",1)
    row, = audit.crosswalk(*inputs(), tmp_path)
    assert row["crosswalk"] == "REGISTRY_REFERENCE_NOT_EXECUTED"
    assert row["oos_certified"] == "NO"
    assert row["test_paths_missing"] == "tests/scientific/missing.py"


@pytest.mark.fast
def test_documented_reference_is_not_a_test_result(tmp_path, monkeypatch):
    monkeypatch.setattr(audit,"SLOTS",1)
    a,b,c = inputs()
    a[0]["independent_reference_method"] = "Known independent expression"
    row, = audit.crosswalk(a,b,c,tmp_path)
    assert row["crosswalk"] == "REGISTRY_ONLY_REVIEW_REFERENCE"


@pytest.mark.hard
@pytest.mark.parametrize("defect",["wrong-id","duplicate-id","trace-drift"])
def test_crosswalk_rejects_bad_join(tmp_path, monkeypatch, defect):
    monkeypatch.setattr(audit,"SLOTS",1)
    a,b,c = inputs()
    if defect == "wrong-id":
        b[0]["slot_id"] = "2"
    elif defect == "duplicate-id":
        a.append(a[0].copy())
    else:
        c[0]["math_evidence"] = "YES_INDEPENDENT"
    with pytest.raises(ValueError):
        audit.crosswalk(a,b,c,tmp_path)
