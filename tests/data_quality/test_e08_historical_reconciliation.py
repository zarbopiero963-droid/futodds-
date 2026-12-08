from collections import Counter
import csv
import json
from pathlib import Path
import re

import pytest

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "docs" / "v6-prematch-evidence"


@pytest.mark.fast
def test_e08_reconciles_511_historical_rows_without_promoting_122_claims():
    legacy = ROOT / "docs" / "science" / "MASTER_SCIENTIFIC_FORMULA_REGISTRY.csv"
    with legacy.open(newline="") as file:
        old = list(csv.DictReader(file))
    with (EVIDENCE / "SCIENCE_FIVE_STAGES.csv").open(newline="") as file:
        matrix = list(csv.DictReader(file))
    lookup = {row["slot_id"]: row for row in matrix}
    assert len(lookup) == len(matrix) == len(old) == 511
    assert {row["slot_id"] for row in old} == set(lookup)
    cross = Counter((row["math_equivalence_state"], lookup[row["slot_id"]]["math_evidence"])
                    for row in old)
    assert cross == {
        ("VERIFIED_INDEPENDENT", "YES_INDEPENDENT"): 144,
        ("VERIFIED_INDEPENDENT", "YES_SYNTHETIC_UNIT"): 122,
        ("SPEC_DOCUMENTED", "YES_SYNTHETIC_UNIT"): 201,
        ("UNRESOLVED", "NO"): 44,
    }
    registry = json.loads((EVIDENCE / "FORMULA_REGISTRY.json").read_text())
    registered = {row["id"] for row in registry["entries"]}
    residual = {x["slot_id"] for x in old if x["math_equivalence_state"] == "VERIFIED_INDEPENDENT"
                and lookup[x["slot_id"]]["math_evidence"] != "YES_INDEPENDENT"}
    assert {"7", "9", "10"} <= registered & residual
    plan = (ROOT / "docs" / "ROADMAP_V6_EXECUTION_PLAN.md").read_text()
    scope = plan.split("### V6-E08\n", 1)[1].split("### V6-E09", 1)[0]
    ids = set(re.findall(r"`([A-Z]*\d+)`", scope.split("- **Componenti:**", 1)[1].splitlines()[0]))
    assert {"7", "8", "9", "10"} <= ids & residual
