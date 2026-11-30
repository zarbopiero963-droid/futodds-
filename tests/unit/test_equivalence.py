"""FAST: dictionary equivalence discipline (no unverified exact upgrades)."""
from __future__ import annotations

import pytest

from futodds.warehouse.equivalence import (
    EQUIVALENCE_CLASSES,
    cannot_upgrade_name_only,
    classify_correspondence,
    refuse_illegal_upgrade,
)


def test_legal_classes_are_exactly_the_four():
    assert EQUIVALENCE_CLASSES == {
        "VERIFIED_EXACT",
        "VERIFIED_PARTIAL",
        "CANDIDATE_UNVERIFIED",
        "SOURCE_SPECIFIC",
    }


def test_name_only_correspondence_stays_candidate():
    cls, note = classify_correspondence(csv_correspondence="name only: event_id")
    assert cls == "CANDIDATE_UNVERIFIED"
    assert "name-only" in note.lower() or "Name-only" in note


def test_opening_closing_peak_are_not_exact():
    cls, _ = classify_correspondence(path="data.bet365.ft_result.home.opening", csv_correspondence="odds_ft_home")
    assert cls == "CANDIDATE_UNVERIFIED"


def test_cannot_upgrade_candidate_or_specific_to_verified():
    assert cannot_upgrade_name_only("CANDIDATE_UNVERIFIED", "VERIFIED_EXACT")
    assert cannot_upgrade_name_only("SOURCE_SPECIFIC", "VERIFIED_PARTIAL")
    assert cannot_upgrade_name_only("VERIFIED_PARTIAL", "VERIFIED_EXACT")
    assert not cannot_upgrade_name_only("VERIFIED_EXACT", "VERIFIED_EXACT")
    with pytest.raises(ValueError, match="illegal equivalence upgrade"):
        refuse_illegal_upgrade("CANDIDATE_UNVERIFIED", "VERIFIED_EXACT")


def test_explicit_verified_requires_recorded_evidence_flag():
    cls, _ = classify_correspondence(explicitly_verified="VERIFIED_EXACT")
    assert cls == "VERIFIED_EXACT"
    cls, _ = classify_correspondence(csv_correspondence="id_betfair")
    assert cls == "CANDIDATE_UNVERIFIED"
