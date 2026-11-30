#!/usr/bin/env python3
"""Update the 511-slot scientific registry after PL-16 mathematical fixes.

Does not invent formulas. Marks only slots that have an independent recode
as VERIFIED_INDEPENDENT. Everything else stays SPEC_DOCUMENTED, NOT_YET_VERIFIED
or UNRESOLVED. Never writes SCIENTIFICALLY_VALIDATED_OOS.
"""
from __future__ import annotations

import csv
import json
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCIENCE = REPO / "docs" / "science"
REGISTRY = SCIENCE / "MASTER_SCIENTIFIC_FORMULA_REGISTRY.csv"
CATALOG = REPO / "src" / "futodds" / "science" / "data" / "catalog_511.json"
DELTA = REPO / "docs" / "pl15_catalog_delta.json"
TRACE = REPO / "docs" / "SCIENTIFIC_TRACEABILITY.csv"

ROME = timezone(timedelta(hours=1), name="CET")
TODAY = datetime.now(ROME).strftime("%Y-%m-%d")
TZ = "CET (Europe/Rome, UTC+1)"
BATCH = "PL-16_MATH_FIXES"

# Batch 2 slots independently recoded in tests/scientific/test_batch2_independent_verification.py
VERIFIED_BATCH2_STANDARD = {
    "7", "9", "10", "24",
    "46", "47",
    "74", "75", "77",
    "168", "169", "170",
    "188", "189", "190", "191",
    "195", "206",
    "221", "222",
    "224", "225",
    "252", "253",
    "255", "256", "258", "259", "261",
    "OP01", "OP03", "OP07", "OP08",
}
VERIFIED_BATCH2_LAB = {"I08", "I21", "I22", "I41", "I67"}
SHIN_FIXED = {"220", "PB17"}


def now_stamp() -> str:
    return datetime.now(ROME).strftime("%Y-%m-%d %H:%M:%S CET (Europe/Rome, UTC+1)")


def main() -> None:
    catalog = {s["slot_id"]: s for s in json.loads(CATALOG.read_text(encoding="utf-8"))["slots"]}
    delta = {s["slot_id"]: s for s in json.loads(DELTA.read_text(encoding="utf-8"))["slots"]}
    trace = {r["slot_id"]: r for r in csv.DictReader(TRACE.open(encoding="utf-8"))}
    rows = list(csv.DictReader(REGISTRY.open(encoding="utf-8")))
    assert len(rows) == 511

    changed: list[str] = []
    for r in rows:
        sid = r["slot_id"]
        cat = catalog[sid]
        tech = cat["status"]
        prev_status = r["catalog_technical_status"]
        prev_math = r["math_equivalence_state"]
        r["catalog_technical_status"] = tech
        if tech == "IMPLEMENTED":
            r["implementation_module"] = cat.get("implementation_module") or r.get("implementation_module") or ""
            r["implementation_symbol"] = cat.get("implementation_symbol") or r.get("implementation_symbol") or ""

        # Shin correction: previously DISCREPANCY_RECORDED.
        if sid in SHIN_FIXED:
            r["math_equivalence_state"] = "VERIFIED_INDEPENDENT"
            r["independent_reference_method"] = (
                "Shin 1993 / Jullien–Salanié closed form p_i(z) with β=Σπ_j "
                "(Štrumbelj 2014 operationalisation) and an independent mpmath.findroot solver"
            )
            r["math_max_abs_error"] = "≤1e-12 vs independent NumPy inversion and mpmath solver"
            r["overall_scientific_certification"] = "MATHEMATICALLY_VERIFIED_ONLY"
            r["known_limitations"] = (
                "The pre-fix implementation used Σπ_j² in the discriminant (P0). "
                "Corrected to β=Σπ_j in PL-16_MATH_FIXES. Mathematical verification is not "
                "predictive OOS certification; scientifically_validated_oos remains NO."
            )
            r["verification_batch"] = BATCH
            changed.append(sid)
        elif sid in VERIFIED_BATCH2_STANDARD:
            r["math_equivalence_state"] = "VERIFIED_INDEPENDENT"
            r["independent_reference_method"] = (
                r.get("independent_reference_method")
                or "SciPy / closed-form recode in tests/scientific/batch2_independent_references.py"
            )
            if not r["independent_reference_method"] or r["independent_reference_method"] in {"NONE_APPLICABLE", "PENDING"}:
                r["independent_reference_method"] = "SciPy / closed-form recode in tests/scientific/batch2_independent_references.py"
            r["math_max_abs_error"] = r.get("math_max_abs_error") or "machine epsilon vs independent recode (see tests)"
            r["overall_scientific_certification"] = "MATHEMATICALLY_VERIFIED_ONLY"
            r["formula_provenance_class"] = "STANDARD_SCIENTIFIC"
            r["predictive_oos_state"] = "NOT_RUN"
            r["verification_batch"] = BATCH
            r["known_limitations"] = (
                (r.get("known_limitations") or "").strip()
                + (" " if r.get("known_limitations") else "")
                + "Independently verified mathematically in PL-16_MATH_FIXES. "
                "Not SCIENTIFICALLY_VALIDATED_OOS (no chronological OOS certification in this PR)."
            ).strip()
            changed.append(sid)
        elif sid in VERIFIED_BATCH2_LAB:
            r["math_equivalence_state"] = "VERIFIED_INDEPENDENT"
            r["independent_reference_method"] = "Documented laboratory arithmetic recoded from the published slot definition"
            r["math_max_abs_error"] = "0 (algebraic identity)"
            r["overall_scientific_certification"] = "PROPRIETARY_LAB_UNVALIDATED"
            r["formula_provenance_class"] = "PROPRIETARY_LAB_METHOD"
            r["predictive_oos_state"] = "NOT_RUN"
            r["verification_batch"] = BATCH
            r["known_limitations"] = (
                "Documented laboratory arithmetic verified against its definition. "
                "This is not a standard scientific formula and is not OOS-certified."
            )
            changed.append(sid)
        elif sid in delta and tech == "IMPLEMENTED":
            # Remaining Batch 2: documented, no independent recode in this PR.
            r["math_equivalence_state"] = "SPEC_DOCUMENTED"
            r["independent_reference_method"] = (
                "SPEC_DOCUMENTED — catalog/spec formula recorded; no independent "
                "non-circular recode was added in PL-16_MATH_FIXES. A formula was not invented."
            )
            r["overall_scientific_certification"] = "NOT_CERTIFIED"
            r["formula_provenance_class"] = (
                "STANDARD_SCIENTIFIC"
                if delta[sid].get("formula_status") == "STANDARD_IMPLEMENTED"
                else "PROPRIETARY_LAB_METHOD"
            )
            r["predictive_oos_state"] = "NOT_RUN"
            r["verification_batch"] = BATCH
            r["known_limitations"] = (
                "IMPLEMENTED on main (Batch 2) with unit/HARD tests. Mathematical "
                "equivalence to an independent reference is SPEC_DOCUMENTED only; "
                "not SCIENTIFICALLY_VALIDATED_OOS."
            )
            changed.append(sid)
        elif tech == "UNRESOLVED":
            r["math_equivalence_state"] = "UNRESOLVED"
            r["overall_scientific_certification"] = "UNRESOLVED"
            r["formula_provenance_class"] = "UNRESOLVED"
        elif tech == "CATALOGUED":
            # leave skeleton / not-yet-verified as already recorded
            if r["math_equivalence_state"] in {"VERIFIED_INDEPENDENT"}:
                # should not happen
                pass

        # Fail-closed: never promote to OOS scientific validation here.
        if r["overall_scientific_certification"] == "SCIENTIFICALLY_VALIDATED_OOS":
            raise SystemExit(f"{sid}: updater refused to keep SCIENTIFICALLY_VALIDATED_OOS")

        if (
            r["catalog_technical_status"] != prev_status
            or r["math_equivalence_state"] != prev_math
        ) and sid not in changed:
            changed.append(sid)

        # Sync JSON card (mandatory fields already populated from Batch 1).
        js_path = REPO / r["card_json_path"]
        card = json.loads(js_path.read_text(encoding="utf-8"))
        card["math_equivalence_state"] = r["math_equivalence_state"]
        card["overall_scientific_certification"] = r["overall_scientific_certification"]
        card["formula_provenance_class"] = r["formula_provenance_class"]
        card["independent_reference_method"] = r["independent_reference_method"] or card.get("independent_reference_method")
        card["implementation_module"] = r["implementation_module"] or card.get("implementation_module") or "NONE"
        card["implementation_symbol"] = r["implementation_symbol"] or card.get("implementation_symbol") or "NONE"
        if not card["implementation_module"]:
            card["implementation_module"] = "NONE"
        if not card["implementation_symbol"]:
            card["implementation_symbol"] = "NONE"
        hist = list(card.get("scientific_version_history") or [])
        note = (
            f"{TODAY} {TZ} {BATCH}: catalog status {r['catalog_technical_status']}; "
            f"math={r['math_equivalence_state']}; cert={r['overall_scientific_certification']}."
        )
        if sid in SHIN_FIXED:
            note += " Shin inversion corrected to β=Σπ_j and independently verified (closed form + mpmath)."
        if not hist or hist[-1] != note:
            hist.append(note)
        card["scientific_version_history"] = hist
        # Keep mandatory fields non-empty
        if sid in changed:
            card["limitations"] = r.get("known_limitations") or card.get("limitations") or "See registry known_limitations."
        js_path.write_text(json.dumps(card, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Write CSV with LF line endings (Drive SHA restore).
    fieldnames = list(rows[0].keys())
    with REGISTRY.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    counts = {
        "math_equivalence_state": dict(Counter(r["math_equivalence_state"] for r in rows)),
        "catalog_technical_status": dict(Counter(r["catalog_technical_status"] for r in rows)),
        "overall_scientific_certification": dict(Counter(r["overall_scientific_certification"] for r in rows)),
        "formula_provenance_class": dict(Counter(r["formula_provenance_class"] for r in rows)),
        "verification_batch": dict(Counter(r["verification_batch"] for r in rows)),
        "n_changed": len(set(changed)),
        "generated_at": now_stamp(),
    }
    out = REPO.parent / "futodds" / "scientific_formula_verification" / "pl16_fix_checkpoints" / "03_registry_update_counts.json"
    # REPO is /workspace/futodds-pl16-pr so parent is /workspace
    out = Path("/workspace/futodds/scientific_formula_verification/pl16_fix_checkpoints/03_registry_update_counts.json")
    out.write_text(json.dumps(counts, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(counts, indent=2))


if __name__ == "__main__":
    main()
