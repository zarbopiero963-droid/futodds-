#!/usr/bin/env python3
"""Apply the PL-15 catalog delta to catalog_511.json and SCIENTIFIC_TRACEABILITY.csv.

Does not invent names or formulas for the 44 UNRESOLVED slots.
Does not set TRAINED, CALIBRATED, INTEGRATION_TESTED, or SCIENTIFICALLY_VALIDATED.
Stores test-evidence flags independently of technical implementation.

When this script is applied to the main repository, tests/test_roadmap_v6.py
must be updated to allow hard_tested=YES / real_data_tested=YES and
certification_state in {HARD_TESTED, REAL_DATA_TESTED} for IMPLEMENTED
slots that are still NOT_TRAINED / NOT_VALIDATED. See
docs/pl15_catalog_delta.json policy notes. That change is an honesty
fix, not a weakening of scientific certification.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from collections import Counter

from futodds.science.batch2_registry import UNRESOLVED_SLOT_IDS, assert_unique_symbols
from futodds.science.catalog import assert_valid_catalog, load_catalog, status_breakdown

# Known PL-16 math discrepancies: do not retouch or promote these slots
# (Shin Σπ², ZIP ±inf). Skewness/kurtosis vs SciPy live in descriptive.py
# and are not recertified here. New OP08 is implemented+tested only, never
# scientifically certified by this script.
FROZEN_DISCREPANCY_SLOT_IDS = frozenset({"6", "220", "PB17"})
FROZEN_TRAINED_SLOT_IDS = frozenset({"1", "3", "5", "36", "37", "44", "48", "68", "71"})


def _load_delta(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _csv_state(slot: dict) -> str:
    # CSV certification_state is a single field in the existing schema.
    # It records the *highest test evidence reached*, never scientific
    # certification. scientifically_validated_oos remains NO.
    if slot.get("real_data_tested"):
        return "REAL_DATA_TESTED"
    if slot.get("hard_tested"):
        return "HARD_TESTED"
    if slot.get("unit_tested"):
        return "UNIT_TESTED"
    return "IMPLEMENTED"


def apply_json(catalog: dict, delta: dict) -> dict:
    by_id = {str(s["slot_id"]): s for s in catalog["slots"]}
    for rec in delta["slots"]:
        sid = str(rec["slot_id"])
        if sid in UNRESOLVED_SLOT_IDS:
            raise SystemExit(f"refusing to modify UNRESOLVED slot {sid}")
        if sid in FROZEN_DISCREPANCY_SLOT_IDS or sid in FROZEN_TRAINED_SLOT_IDS:
            raise SystemExit(f"refusing to modify frozen slot {sid}")
        slot = by_id[sid]
        if slot["status"] == "UNRESOLVED":
            raise SystemExit(f"slot {sid} is UNRESOLVED in the catalog")
        slot["status"] = "IMPLEMENTED"
        slot["training_status"] = "NOT_TRAINED"
        slot["validation_status"] = "NOT_VALIDATED"
        slot["formula"] = rec["formula"]
        slot["formula_status"] = rec["formula_status"]
        slot["formula_attribution"] = rec["formula_attribution"]
        slot["inputs"] = rec["inputs"]
        slot["outputs"] = rec["outputs"]
        slot["implementation_module"] = rec["implementation_module"]
        slot["implementation_symbol"] = rec["implementation_symbol"]
    # recompute status counts; family totals are invariant (327/97/30/57).
    c = Counter(s["status"] for s in catalog["slots"])
    catalog.setdefault("counts", {})
    catalog["counts"]["total_slots"] = len(catalog["slots"])
    catalog["counts"]["by_status"] = dict(c)
    catalog["counts"]["named"] = c.get("IMPLEMENTED", 0) + c.get("CATALOGUED", 0)
    catalog["counts"]["unresolved"] = c.get("UNRESOLVED", 0)
    catalog["counts"]["by_training_status"] = dict(Counter(s["training_status"] for s in catalog["slots"]))
    catalog["counts"]["by_validation_status"] = dict(Counter(s["validation_status"] for s in catalog["slots"]))
    return catalog


def apply_csv(rows: list[dict], delta: dict) -> list[dict]:
    by_id = {r["slot_id"]: r for r in rows}
    for rec in delta["slots"]:
        sid = str(rec["slot_id"])
        if sid in UNRESOLVED_SLOT_IDS:
            raise SystemExit(f"refusing to modify UNRESOLVED slot {sid}")
        if sid in FROZEN_DISCREPANCY_SLOT_IDS or sid in FROZEN_TRAINED_SLOT_IDS:
            raise SystemExit(f"refusing to modify frozen slot {sid}")
        row = by_id[sid]
        row["technical_status"] = "IMPLEMENTED"
        row["code_implemented"] = "YES"
        row["unit_tested"] = "YES" if rec.get("unit_tested") else "NO"
        row["hard_tested"] = "YES" if rec.get("hard_tested") else "NO"
        row["real_data_tested"] = "YES" if rec.get("real_data_tested") else "NO"
        row["integration_tested"] = "NO"
        row["training_status"] = "NOT_TRAINED"
        row["calibration_status"] = "NOT_CALIBRATED"
        row["validation_status"] = "NOT_VALIDATED"
        row["scientifically_validated_oos"] = "NO"
        row["mathematics_verified"] = "YES_SYNTHETIC_UNIT"
        row["certification_state"] = _csv_state(rec)
        ev = rec.get("evidence") or {}
        bits = [ev.get("unit_test") or "", ev.get("hard_test") or ""]
        if ev.get("real_data_test"):
            bits.append(ev["real_data_test"])
        bits.append("scientifically_validated_oos=NO")
        row["pr9_unit_test_evidence"] = " ".join(b for b in bits if b)
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, required=True)
    parser.add_argument(
        "--delta",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "docs" / "pl15_catalog_delta.json",
    )
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    assert_unique_symbols()
    delta = _load_delta(args.delta)
    if delta["counts"]["scientifically_validated"]:
        raise SystemExit("delta must not claim scientific validation")

    catalog_path = args.repo_root / "src/futodds/science/data/catalog_511.json"
    csv_path = args.repo_root / "docs/SCIENTIFIC_TRACEABILITY.csv"
    catalog = load_catalog(catalog_path)
    with csv_path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        fieldnames = reader.fieldnames
        rows = list(reader)

    frozen_ids = set(UNRESOLVED_SLOT_IDS) | set(FROZEN_DISCREPANCY_SLOT_IDS) | set(FROZEN_TRAINED_SLOT_IDS)
    before_frozen_csv = [r for r in rows if r["slot_id"] in frozen_ids]
    before_frozen_json = [s for s in catalog["slots"] if str(s["slot_id"]) in frozen_ids]
    catalog = apply_json(catalog, delta)
    rows = apply_csv(rows, delta)
    after_frozen_csv = [r for r in rows if r["slot_id"] in frozen_ids]
    after_frozen_json = [s for s in catalog["slots"] if str(s["slot_id"]) in frozen_ids]
    if before_frozen_csv != after_frozen_csv:
        raise SystemExit("frozen CSV rows changed — aborting")
    if before_frozen_json != after_frozen_json:
        raise SystemExit("frozen catalog JSON slots changed — aborting")
    for s in catalog["slots"]:
        if str(s["slot_id"]) in UNRESOLVED_SLOT_IDS and s["status"] != "UNRESOLVED":
            raise SystemExit(f"UNRESOLVED catalog slot {s['slot_id']} was modified")

    assert_valid_catalog(catalog)
    breakdown = status_breakdown(catalog)
    print("status_breakdown", breakdown)
    if args.dry_run:
        return
    catalog_path.write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    sidecar = {
        "by_status": dict(breakdown),
        "by_training_status": catalog["counts"]["by_training_status"],
        "by_validation_status": catalog["counts"]["by_validation_status"],
        "trained_validated_slot_ids": [],
        "oos_evaluated_pending_temporal_recertification_slot_ids": sorted(
            FROZEN_TRAINED_SLOT_IDS, key=lambda x: int(x)
        ),
        "pl15_newly_implemented": len(delta["slots"]),
        "pl15_unit_tested": sum(1 for s in delta["slots"] if s.get("unit_tested")),
        "pl15_hard_tested": sum(1 for s in delta["slots"] if s.get("hard_tested")),
        "pl15_real_data_tested": sum(1 for s in delta["slots"] if s.get("real_data_tested")),
        "scientifically_validated_oos": 0,
        "note": (
            "PL-15 added 137 technically IMPLEMENTED PRE-MATCH slots with unique "
            "symbols and independent unit/HARD tests (45 also REAL_DATA_TESTED on "
            "warehouse rows). None of these 137 are TRAINED, CALIBRATED, "
            "INTEGRATION_TESTED, or SCIENTIFICALLY_VALIDATED. The 9 slots "
            "previously measured on Benchmark V1 remain "
            "OOS_EVALUATED_PENDING_TEMPORAL_RECERTIFICATION (V1 SUPERSEDED; "
            "current artifact docs/benchmark_walkforward_v2.json). Known PL-16 "
            "discrepancies (Shin slots 220/PB17, ZIP slot 6, descriptive "
            "skewness/kurtosis vs SciPy) are unchanged and not certified. "
            "This is not a claim of superiority over Futodds."
        ),
    }
    sidecar_path = args.repo_root / "docs/catalog_511_status.json"
    sidecar_path.write_text(json.dumps(sidecar, indent=2) + "\n", encoding="utf-8")
    print("wrote", catalog_path)
    print("wrote", csv_path)
    print("wrote", sidecar_path)


if __name__ == "__main__":
    main()
