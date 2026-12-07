"""Unit evidence for per-formula control counts, not a math PASS."""
from xml.etree import ElementTree as ET

import pytest

from scripts.v6_permanent_gate_report import reference_case_counts

pytestmark = pytest.mark.fast


def evidence(cases):
    root = ET.Element("testsuite")
    for cls, name, outcome in cases:
        row = ET.SubElement(root, "testcase", classname=cls, name=name)
        if outcome != "pass":
            ET.SubElement(row, outcome)
    return root


def test_passing_module_does_not_prove_all_references_in_that_module():
    one = {"oracle": "tests/unit/test_shared.py", "case_counts": {"test_one": 2}}
    two = {"oracle": "tests/unit/test_shared.py", "case_counts": {"test_two": 1}}
    root = evidence([("tests.unit.test_shared","test_one[a]","pass"),
                     ("tests.unit.test_shared","test_one[b]","pass"),
                     ("tests.unit.another","test_two","pass")])
    assert reference_case_counts(one,root) == one["case_counts"]
    assert reference_case_counts(two,root) == {"test_two": 0}


def test_missing_skipped_and_duplicate_controls_are_not_passes():
    spec = {"oracle": "tests/unit/test_shared.py", "case_counts": {"test_param": 2}}
    assert reference_case_counts(spec, None) == {"test_param": 0}
    good = ("tests.unit.test_shared","test_param[a]","pass")
    assert reference_case_counts(spec, evidence([good,("test_shared","test_param[b]","skipped")])) == {"test_param": 1}
    with pytest.raises(ValueError, match="Duplicate"):
        reference_case_counts(spec, evidence([good, good]))


@pytest.mark.parametrize("bad", [{}, {"test_p":True}, {"bad":1}, {"test_p":0}])
def test_invalid_case_declaration_fails_closed(bad):
    with pytest.raises(ValueError, match="case counts"):
        reference_case_counts({"oracle": "tests/unit/test_shared.py", "case_counts": bad}, None)


def _graph(tmp_path):
    entries = {}
    for slot, deps in (("A", []), ("B", ["A"]), ("C", ["B"]), ("D", [])):
        files = [f"formula-{slot}.md", f"source-{slot}.py", f"oracle-{slot}.py"]
        entries[slot] = dict(zip(("formula", "symbol", "oracle"), files), id=slot,
                             version="1", dependencies=deps)
        for file in files:
            (tmp_path / file).write_text(file, encoding="utf-8")
    (tmp_path / "scripts").mkdir()
    for file in ("pyproject.toml", "requirements.lock", "scripts/v6_permanent_gate_report.py"):
        (tmp_path / file).write_text(file, encoding="utf-8")
    return entries


def test_new_source_and_formula_version_invalidate_transitive_dependents(tmp_path):
    from scripts.v6_permanent_gate_report import formula_provenance

    entries = _graph(tmp_path)
    original = formula_provenance(tmp_path, entries)
    assert original["C"]["dependency_closure"] == ["A", "B"]
    assert "oracle-A.py" in original["C"]["input_hashes"]
    (tmp_path / "source-A.py").write_text("new version", encoding="utf-8")
    changed = formula_provenance(tmp_path, entries)
    assert {s for s in changed if changed[s] != original[s]} == {"A", "B", "C"}
    entries["B"]["version"] = "2"
    assert {s for s, record in formula_provenance(tmp_path, entries).items() if record != changed[s]} == {"B", "C"}


@pytest.mark.parametrize("dependencies", [["C"], ["MISSING"], ["D", "D"]])
def test_bad_dependency_graph_cannot_supply_a_fingerprint(tmp_path, dependencies):
    from scripts.v6_permanent_gate_report import formula_provenance

    entries = _graph(tmp_path)
    entries["A"]["dependencies"] = dependencies
    with pytest.raises(ValueError, match="dependency"):
        formula_provenance(tmp_path, entries)
