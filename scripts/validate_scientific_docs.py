#!/usr/bin/env python3
"""Fail-closed completeness validator for the 511 scientific dossiers (t445u).

Checks:
- exactly one master registry CSV
- 511 rows, unique IDs, family counts 327/97/30/57
- 511 Markdown + 511 JSON cards, no unjustified duplicates
- every mandatory card field present and non-empty (shared_symbol_warning may be empty)
- unresolved / incomplete slots never claim mathematical or scientific certification
- DOIs look like real DOI strings when claimed
- formula–code mapping: IMPLEMENTED rows name a module and symbol
- no second registry CSV under docs/scientific_registry/
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCIENCE = ROOT / "docs" / "science"
REGISTRY = SCIENCE / "MASTER_SCIENTIFIC_FORMULA_REGISTRY.csv"
POINTER = ROOT / "docs" / "scientific_registry"

MANDATORY = [
    "slot_id", "name", "family", "category", "subcategory",
    "scientific_description", "equation_latex", "derivation", "variables",
    "parameters_and_hyperparameters", "units", "statistical_assumptions",
    "theoretical_algorithm_steps", "required_data", "applicability_conditions",
    "edge_cases", "numeric_examples", "expected_results", "variants",
    "limitations", "academic_sources", "formula_dependencies",
    "prematch_live_applicability", "implementation_module",
    "implementation_symbol", "independent_reference_method", "test_evidence",
    "math_equivalence_state", "hard_test_state", "real_data_test_state",
    "predictive_oos_state", "overall_scientific_certification",
    "formula_provenance_class", "scientific_version_history",
]
# shared_symbol_warning and math_max_abs_error may be empty strings.

CERTIFIED_MATH = {"VERIFIED_INDEPENDENT"}
CERTIFIED_SCI = {"MATHEMATICALLY_VERIFIED_ONLY", "SCIENTIFICALLY_VALIDATED_OOS"}
INCOMPLETE_STATUS = {"UNRESOLVED", "NOT_YET_VERIFIED", "SKELETON"}
DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")


def fail(errors: list[str]) -> int:
    print(f"validate_scientific_docs: FAIL ({len(errors)} error(s))", file=sys.stderr)
    for e in errors:
        print(f"  - {e}", file=sys.stderr)
    return 1


def main() -> int:
    errors: list[str] = []
    extra_csv = list(POINTER.glob("**/*.csv")) if POINTER.exists() else []
    if extra_csv:
        errors.append(f"duplicate registry CSV found under docs/scientific_registry/: {extra_csv}")
    all_csv = list(SCIENCE.glob("**/*REGISTRY*.csv")) + list(SCIENCE.glob("**/*registry*.csv"))
    if REGISTRY not in all_csv and not REGISTRY.exists():
        errors.append(f"missing single registry {REGISTRY}")
    others = [p for p in all_csv if p.resolve() != REGISTRY.resolve()]
    if others:
        errors.append(f"duplicate registry-like CSV under docs/science/: {others}")
    if not REGISTRY.exists():
        return fail(errors or ["registry missing"])

    rows = list(csv.DictReader(REGISTRY.open(encoding="utf-8")))
    if len(rows) != 511:
        errors.append(f"registry has {len(rows)} rows, expected 511")
    ids = [r["slot_id"] for r in rows]
    if len(set(ids)) != len(ids):
        errors.append("duplicate slot_id in registry")
    fam = Counter(r["family"] for r in rows)
    expected = {"MATH_CALCULATION": 327, "INDICATOR": 97, "PROBABILISTIC_ENGINE": 30, "SCIENTIFIC_COMPONENT": 57}
    if fam != expected:
        errors.append(f"family counts {dict(fam)} != {expected}")

    json_cards = list(SCIENCE.glob("*/*.json"))
    md_cards = list(SCIENCE.glob("*/*.md"))
    # exclude folder readmes / sources
    json_cards = [p for p in json_cards if p.parent.name in {
        "formulas", "indicators", "probabilistic_engines", "advanced_components", "unresolved"
    }]
    md_cards = [p for p in md_cards if p.parent.name in {
        "formulas", "indicators", "probabilistic_engines", "advanced_components", "unresolved"
    } and p.name != "README.md"]
    if len(json_cards) != 511:
        errors.append(f"expected 511 JSON cards, found {len(json_cards)}")
    if len(md_cards) != 511:
        errors.append(f"expected 511 Markdown cards, found {len(md_cards)}")
    json_ids = [p.stem for p in json_cards]
    if len(set(json_ids)) != len(json_ids):
        errors.append("unjustified duplicate JSON card stems")
    md_ids = [p.stem for p in md_cards]
    if len(set(md_ids)) != len(md_ids):
        errors.append("unjustified duplicate Markdown card stems")
    if set(json_ids) != set(ids) or set(md_ids) != set(ids):
        errors.append("card IDs do not match the registry exactly")

    for r in rows:
        sid = r["slot_id"]
        js_path = ROOT / r["card_json_path"]
        md_path = ROOT / r["card_path"]
        if not js_path.exists():
            errors.append(f"{sid}: missing JSON card {js_path}")
            continue
        if not md_path.exists():
            errors.append(f"{sid}: missing Markdown card {md_path}")
        try:
            card = json.loads(js_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{sid}: invalid JSON ({exc})")
            continue
        for field in MANDATORY:
            if field not in card:
                errors.append(f"{sid}: missing mandatory field {field}")
                continue
            val = card[field]
            if val in (None, "", [], {}):
                errors.append(f"{sid}: mandatory field {field} is empty")
        if card.get("slot_id") != sid or card.get("name") != r["name"]:
            errors.append(f"{sid}: card identity does not match the registry")
        # Fail closed: unresolved / skeleton / unidentified must not claim certification.
        prov = r["formula_provenance_class"]
        math = r["math_equivalence_state"]
        cert = r["overall_scientific_certification"]
        incomplete = (
            prov == "UNRESOLVED"
            or math in {"UNRESOLVED", "NOT_YET_VERIFIED"}
            or r.get("verification_batch") == "SKELETON"
            or (r.get("catalog_technical_status") or "").startswith("CATALOGUED")
        )
        if incomplete and (math in CERTIFIED_MATH or cert in CERTIFIED_SCI or cert == "SCIENTIFICALLY_VALIDATED_OOS"):
            errors.append(
                f"{sid}: incomplete/unidentified/catalogued slot claims certification "
                f"(math={math}, cert={cert}, prov={prov})"
            )
        if prov == "UNRESOLVED" and cert != "UNRESOLVED":
            errors.append(f"{sid}: UNRESOLVED provenance with cert={cert}")
        if cert == "SCIENTIFICALLY_VALIDATED_OOS" and r.get("predictive_oos_state") != "OOS_CERTIFIED":
            errors.append(f"{sid}: SCIENTIFICALLY_VALIDATED_OOS without OOS_CERTIFIED")
        doi = r.get("doi_or_standard_ref") or ""
        if doi.startswith("10.") and not DOI_RE.match(doi):
            errors.append(f"{sid}: claimed DOI failed format check: {doi}")
        # Formula-code mapping
        if r.get("catalog_technical_status") == "IMPLEMENTED":
            if not r.get("implementation_module") or not r.get("implementation_symbol"):
                errors.append(f"{sid}: IMPLEMENTED row missing module/symbol mapping")
        # Version history must be a non-empty append-only list
        hist = card.get("scientific_version_history")
        if not isinstance(hist, list) or not hist:
            errors.append(f"{sid}: scientific_version_history must be a non-empty list")

    if errors:
        return fail(errors)
    print("validate_scientific_docs: PASS (511 cards, single registry, fail-closed certification checks)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
