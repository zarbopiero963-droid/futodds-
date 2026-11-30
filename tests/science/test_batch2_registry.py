"""Registry integrity for PL-15: unique symbols, unresolved untouched, states separate."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from futodds.science.batch2_registry import (
    SKIPPED_AS_EXISTING_OR_ALIAS,
    SLOTS,
    UNRESOLVED_SLOT_IDS,
    assert_unique_symbols,
    slot_ids,
    symbols,
)

pytestmark = pytest.mark.fast


def test_unique_symbols_and_no_unresolved_overlap():
    assert_unique_symbols()
    assert len(SLOTS) == 137
    assert len(set(slot_ids())) == 137
    assert len(set(symbols().values())) == 137
    assert set(slot_ids()) & UNRESOLVED_SLOT_IDS == set()
    assert len(UNRESOLVED_SLOT_IDS) == 44


def test_skipped_duplicates_are_documented_and_not_claimed():
    claimed = set(slot_ids())
    for skipped in SKIPPED_AS_EXISTING_OR_ALIAS:
        assert skipped not in claimed
        assert SKIPPED_AS_EXISTING_OR_ALIAS[skipped].strip()


def test_states_are_independent_and_not_overclaimed():
    for s in SLOTS:
        assert s["technical_status"] == "IMPLEMENTED"
        assert s["training_status"] == "NOT_TRAINED"
        assert s["calibration_status"] == "NOT_CALIBRATED"
        assert s["validation_status"] == "NOT_VALIDATED"
        assert s["scientifically_validated_oos"] is False
        assert s["integration_tested"] is False
        assert s["certification_state"] == "NOT_SCIENTIFICALLY_CERTIFIED"
        assert s["implementation_symbol"]
        assert s["acceptance_criteria"]
        assert "vendor formula" in s["formula_attribution"].lower() or "not a futodds vendor" in s["formula_attribution"].lower()


def test_unresolved_ids_match_policy():
    expected = {
        "108", "110", "111", "112", "114", "116",
        *[str(i) for i in range(128, 139)],
        *[str(i) for i in range(145, 151)],
        "176", "192", "193",
        *[str(i) for i in range(233, 251)],
    }
    assert UNRESOLVED_SLOT_IDS == expected
    assert len(expected) == 44


def test_payload_sources_do_not_mention_unresolved_formulas():
    """New modules must not invent formulas for the reserved unresolved IDs."""
    root = Path(__file__).resolve().parents[2] / "src" / "futodds" / "science"
    offenders = []
    for path in root.glob("*.py"):
        src = path.read_text(encoding="utf-8")
        tree = ast.parse(src)
        text = src
        for uid in sorted(UNRESOLVED_SLOT_IDS, key=lambda x: (len(x), x)):
            # flag only explicit slot attributions like "slot 108" or "Slot 108"
            if f"slot {uid}" in text.lower() or f"slot_{uid}" in text.lower():
                offenders.append((path.name, uid))
    assert offenders == []
