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


@pytest.mark.fast
def test_named_hard_evidence_requires_exact_class_and_preserves_outcome(tmp_path):
    for file in (audit.SURVIVAL_FILE, audit.SURVIVAL_SOURCE):
        p = tmp_path / file
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("pinned", encoding="utf-8")
    xml = tmp_path/"hard.xml"
    assert audit.named_survival_evidence(tmp_path, xml) == {}
    module = audit.SURVIVAL_FILE.removesuffix(".py").replace("/", ".")
    names = {slot: case[0] for slot, case in audit.SURVIVAL_CASES.items()}
    xml.write_text(
        f'<testsuite><testcase classname="{module}" name="{names["74"]}"/>'
        f'<testcase classname="{module}" name="{names["75"]}"><skipped/></testcase>'
        f'<testcase classname="{module}" name="{names["77"]}"><failure/></testcase>'
        f'<testcase classname="other" name="{names["77"]}"/></testsuite>',
        encoding="utf-8",
    )
    result = audit.named_survival_evidence(tmp_path, xml)
    assert {k: v["status"] for k, v in result["slots"].items()} == {
        "74": "HARD_CASE_PASSED", "75": "HARD_CASE_SKIPPED", "77": "HARD_CASE_FAILED",
    }
    assert set(result["code_sha256"]) == {audit.SURVIVAL_FILE, audit.SURVIVAL_SOURCE}
    duplicate = f'<testcase classname="{module}" name="{names["74"]}"/>'
    xml.write_text(f"<testsuite>{duplicate}{duplicate}</testsuite>", encoding="utf-8")
    with pytest.raises(ValueError, match="Duplicate named HARD case"):
        audit.named_survival_evidence(tmp_path, xml)
