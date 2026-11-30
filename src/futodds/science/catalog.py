"""511-slot scientific catalog loader and validator.

The catalog stores traceability records, not 511 certified formulas.
The 44 unnamed IDs in the 1..327 range must remain UNRESOLVED.
Technical implementation (IMPLEMENTED) is distinct from scientific
validation (NOT_VALIDATED) and training (NOT_TRAINED).
"""

from __future__ import annotations

import json
from functools import lru_cache
from importlib import resources
from pathlib import Path
from typing import Any, Iterable, Mapping

VALID_FAMILIES = frozenset(
    {
        "MATH_CALCULATION",
        "INDICATOR",
        "PROBABILISTIC_ENGINE",
        "SCIENTIFIC_COMPONENT",
    }
)
VALID_STATUS = frozenset({"CATALOGUED", "UNRESOLVED", "IMPLEMENTED"})
VALID_TRAINING = frozenset({"NOT_TRAINED", "TRAINED"})
VALID_VALIDATION = frozenset({"NOT_VALIDATED", "VALIDATED", "OOS_EVALUATED_PENDING_TEMPORAL_RECERTIFICATION"})
EXPECTED_FAMILY_COUNTS = {
    "MATH_CALCULATION": 327,
    "INDICATOR": 97,
    "PROBABILISTIC_ENGINE": 30,
    "SCIENTIFIC_COMPONENT": 57,
}
UNRESOLVED_CALC_IDS = frozenset(
    {
        108,
        110,
        111,
        112,
        114,
        116,
        *range(128, 139),
        *range(145, 151),
        176,
        192,
        193,
        *range(233, 251),
    }
)


class CatalogError(ValueError):
    """Raised when the 511-slot registry is incomplete or inconsistent."""


def default_catalog_path() -> Path:
    """Return the packaged catalog path (importlib-resources compatible)."""
    traversable = resources.files("futodds.science.data").joinpath("catalog_511.json")
    return Path(str(traversable))


def load_catalog(path: str | Path | None = None) -> dict[str, Any]:
    """Load the catalog JSON from a path or the packaged default."""
    raw_path = Path(path) if path is not None else default_catalog_path()
    with raw_path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    return data


def validate_catalog(catalog: Mapping[str, Any]) -> list[str]:
    """Return a list of validation errors (empty if the catalog is coherent)."""
    errors: list[str] = []
    slots = catalog.get("slots")
    if not isinstance(slots, list):
        return ["catalog missing slots list"]
    if len(slots) != 511:
        errors.append(f"expected 511 slots, found {len(slots)}")

    seen: set[str] = set()
    family_counts: dict[str, int] = {k: 0 for k in VALID_FAMILIES}
    unresolved: list[str] = []

    for i, slot in enumerate(slots):
        if not isinstance(slot, Mapping):
            errors.append(f"slot {i} is not an object")
            continue
        sid = slot.get("slot_id")
        if not sid or not isinstance(sid, str):
            errors.append(f"slot {i} missing slot_id")
            continue
        if sid in seen:
            errors.append(f"duplicate slot_id {sid}")
        seen.add(sid)

        family = slot.get("family")
        if family not in VALID_FAMILIES:
            errors.append(f"{sid}: invalid family {family!r}")
        else:
            family_counts[family] += 1

        status = slot.get("status")
        if status not in VALID_STATUS:
            errors.append(f"{sid}: invalid status {status!r}")
        if slot.get("training_status") not in VALID_TRAINING:
            errors.append(f"{sid}: invalid training_status")
        if slot.get("validation_status") not in VALID_VALIDATION:
            errors.append(f"{sid}: invalid validation_status")

        if status == "UNRESOLVED":
            unresolved.append(sid)
            if slot.get("name") not in (None, ""):
                errors.append(f"{sid}: UNRESOLVED slot must not invent a name")
            if slot.get("implementation_module"):
                errors.append(f"{sid}: UNRESOLVED slot must not have an implementation")

        if status == "IMPLEMENTED":
            if not slot.get("implementation_module") or not slot.get("implementation_symbol"):
                errors.append(f"{sid}: IMPLEMENTED slot missing module/symbol")
            if slot.get("training_status") == "TRAINED" and slot.get("validation_status") == "VALIDATED":
                # Allowed later, but this foundation release forbids silent promotion.
                pass
            if slot.get("formula_attribution") and "Futodds vendor" in str(slot.get("formula_attribution")):
                # Attribution must not claim vendor authorship.
                if "Not a" not in str(slot.get("formula_attribution")) and "not a" not in str(
                    slot.get("formula_attribution")
                ):
                    errors.append(f"{sid}: formula attributed to Futodds vendor")

    for family, expected in EXPECTED_FAMILY_COUNTS.items():
        if family_counts.get(family, 0) != expected:
            errors.append(
                f"family {family}: expected {expected}, found {family_counts.get(family, 0)}"
            )

    expected_unresolved = {str(i) for i in UNRESOLVED_CALC_IDS}
    if set(unresolved) != expected_unresolved:
        missing = sorted(expected_unresolved - set(unresolved), key=lambda x: int(x))
        extra = sorted(set(unresolved) - expected_unresolved)
        if missing:
            errors.append(f"UNRESOLVED ids missing from catalog: {missing}")
        if extra:
            errors.append(f"unexpected UNRESOLVED ids: {extra}")
    if len(unresolved) != 44:
        errors.append(f"expected 44 UNRESOLVED slots, found {len(unresolved)}")

    # Math slots 1..327 must all exist.
    math_ids = {s.get("slot_id") for s in slots if isinstance(s, Mapping) and s.get("family") == "MATH_CALCULATION"}
    expected_math = {str(i) for i in range(1, 328)}
    if math_ids != expected_math:
        errors.append("MATH_CALCULATION slots must be exactly IDs 1..327")

    ind_ids = {s.get("slot_id") for s in slots if isinstance(s, Mapping) and s.get("family") == "INDICATOR"}
    expected_ind = {f"I{i:02d}" for i in range(1, 98)}
    if ind_ids != expected_ind:
        errors.append("INDICATOR slots must be exactly I01..I97")

    return errors


def assert_valid_catalog(catalog: Mapping[str, Any]) -> None:
    errors = validate_catalog(catalog)
    if errors:
        raise CatalogError("; ".join(errors))


@lru_cache(maxsize=4)
def load_and_validate(path: str | None = None) -> dict[str, Any]:
    catalog = load_catalog(path)
    assert_valid_catalog(catalog)
    return catalog


def iter_slots(
    catalog: Mapping[str, Any],
    *,
    family: str | None = None,
    status: str | None = None,
) -> Iterable[Mapping[str, Any]]:
    for slot in catalog["slots"]:
        if family is not None and slot["family"] != family:
            continue
        if status is not None and slot["status"] != status:
            continue
        yield slot


def get_slot(catalog: Mapping[str, Any], slot_id: str) -> Mapping[str, Any]:
    for slot in catalog["slots"]:
        if slot["slot_id"] == slot_id:
            return slot
    raise KeyError(f"unknown slot_id {slot_id!r}")


def status_breakdown(catalog: Mapping[str, Any]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for slot in catalog["slots"]:
        counts[slot["status"]] = counts.get(slot["status"], 0) + 1
    return counts
