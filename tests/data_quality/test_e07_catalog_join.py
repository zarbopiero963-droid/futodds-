import ast
import csv
import importlib
import json
from pathlib import Path
import re

from futodds.science.catalog import UNRESOLVED_CALC_IDS, load_and_validate

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "docs" / "v6-prematch-evidence"


def test_e07_reconciles_every_legacy_unresolved_id_into_existing_511():
    catalog = load_and_validate()
    canonical = {x["slot_id"]: x for x in catalog["slots"]}
    with (EVIDENCE / "SCIENCE_FIVE_STAGES.csv").open(newline="", encoding="utf-8") as file:
        matrix = list(csv.DictReader(file))
    with (EVIDENCE / "E07_CATALOG_JOIN.json").open(encoding="utf-8") as file:
        manifest = json.load(file)
    entries = manifest["entries"]
    ids = {x["slot_id"] for x in entries}
    historical = {x["slot_id"] for x in matrix if x["scope"] == "UNRESOLVED"}
    assert len(canonical) == len(matrix) == 511
    assert {x["slot_id"] for x in matrix} == set(canonical)
    assert len(entries) == len(ids) == 44
    assert ids == {str(x) for x in UNRESOLVED_CALC_IDS} == historical
    assert all(canonical[slot]["status"] == "UNRESOLVED" for slot in ids)
    assert len({(e["module"], e["symbol"]) for e in entries}) == 44
    baseline = {(e.get("implementation_module"), e.get("implementation_symbol")) for e in canonical.values()}
    assert not baseline & {(e["module"], e["symbol"]) for e in entries}
    spec = (EVIDENCE / manifest["details"]).read_text()
    resolved = {(e["slot_id"], e["original_label"], e["label_source"]) for e in entries}
    assert set(re.findall(r"^\| (\d+) \| (.*?) \| \[Catalogo #94\]\(([^)]+)\)", spec, re.M)) == resolved
    plan = (ROOT / "docs" / "ROADMAP_V6_EXECUTION_PLAN.md").read_text()
    scope = plan.split("### V6-E07\n", 1)[1].split("### V6-E08", 1)[0]
    line = next(l for l in scope.splitlines() if l.startswith("- **Componenti:** "))
    assert set(re.findall(r"`(\d+)`", line)) == ids
    for entry in entries:
        assert entry["scientific_status"] == "CANDIDATE_QA"
        assert entry["resolution"] == ("ORIGINAL_RECOVERED" if entry["slot_id"] in {"242", "243"}
                                       else "REPLACEMENT_APPROVED")
        implementation = importlib.import_module(entry["module"])
        assert callable(getattr(implementation, entry["symbol"]))
        oracle = ast.parse((ROOT / entry["oracle"]).read_text())
        assert any(isinstance(n, ast.FunctionDef) and n.name.startswith("test_") for n in oracle.body)
