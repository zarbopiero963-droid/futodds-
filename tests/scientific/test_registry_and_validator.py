"""Structural checks for the 511-slot registry and the fail-closed docs validator."""

from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "docs/science/MASTER_SCIENTIFIC_FORMULA_REGISTRY.csv"
VALIDATOR = ROOT / "scripts/validate_scientific_docs.py"


@pytest.mark.fast
def test_single_registry_has_511_rows_and_family_counts():
    rows = list(csv.DictReader(REGISTRY.open(encoding="utf-8")))
    assert len(rows) == 511
    assert len({r["slot_id"] for r in rows}) == 511
    from collections import Counter
    fam = Counter(r["family"] for r in rows)
    assert fam == {
        "MATH_CALCULATION": 327,
        "INDICATOR": 97,
        "PROBABILISTIC_ENGINE": 30,
        "SCIENTIFIC_COMPONENT": 57,
    }
    unresolved = [r for r in rows if r["formula_provenance_class"] == "UNRESOLVED"]
    assert len(unresolved) == 44
    assert all(r["overall_scientific_certification"] == "UNRESOLVED" for r in unresolved)
    assert all(r["overall_scientific_certification"] != "SCIENTIFICALLY_VALIDATED_OOS" for r in rows)
    assert all(r["formula_provenance_class"] != "VENDOR_DOCUMENTED_FUTODDS" for r in rows)
    # Real-data / OOS certification is tracked separately from mathematical state.
    # This PR does not promote any slot to SCIENTIFICALLY_VALIDATED_OOS.
    math = {r["math_equivalence_state"] for r in rows}
    assert math <= {"VERIFIED_INDEPENDENT", "SPEC_DOCUMENTED", "NOT_YET_VERIFIED", "UNRESOLVED", "DISCREPANCY_RECORDED"}
    assert "DISCREPANCY_RECORDED" not in {r["math_equivalence_state"] for r in rows}
    assert sum(1 for r in rows if r["math_equivalence_state"] == "VERIFIED_INDEPENDENT") == 266
    assert sum(1 for r in rows if r["catalog_technical_status"] == "IMPLEMENTED") == 467
    # Reconciled E01 fixture attestations do not upgrade historical slot labels.
    manifest = json.loads((ROOT / "docs/science/verification/E01_SYNTHETIC_EVIDENCE.json").read_text(encoding="utf-8"))
    by_id = {r["slot_id"]: r for r in rows}
    ids = [sid for slots in manifest["batches"].values() for sid in slots]
    assert len(ids) == len(set(ids)) == 23
    assert all(by_id[sid]["math_equivalence_state"] == "SPEC_DOCUMENTED" for sid in ids)
    assert manifest["concordant_historical"] == 144
    assert manifest["historical_to_corroborate"] == 89
    assert manifest["historical_not_executed"] == 33
    assert manifest["overlap_with_concordant_historical"] == manifest["certification_promotions"] == 0


@pytest.mark.fast
def test_shared_symbol_warnings_cover_54_of_the_original_136():
    rows = list(csv.DictReader(REGISTRY.open(encoding="utf-8")))
    impl = [r for r in rows if r["catalog_technical_status"] == "IMPLEMENTED"]
    assert len(impl) == 467
    flagged = [r for r in impl if r["shared_symbol_warning"]]
    assert len(flagged) == 54


@pytest.mark.fast
def test_validate_scientific_docs_passes_fail_closed():
    proc = subprocess.run([sys.executable, str(VALIDATOR)], capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
    assert "PASS" in proc.stdout
