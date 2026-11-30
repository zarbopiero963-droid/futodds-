"""HARD: namespace separation and rejection of cross-namespace ID collisions."""
from __future__ import annotations

import random

import pytest

from futodds.warehouse.equivalence import refuse_illegal_upgrade
from futodds.warehouse.identifiers import (
    ARCHIVE_ATLETICO_GO_FIXTURE_ID,
    ARCHIVE_ATLETICO_GO_ID_BETFAIR,
    assert_legal_verified_exact_link,
    known_illegal_links,
    reject_cross_namespace_id_collision,
)
from futodds.reconcile.csv_collisions import classify_dtha_group, assert_no_drops

pytestmark = pytest.mark.hard


def test_hard_archive_triple_and_illegal_links():
    rec = reject_cross_namespace_id_collision(
        id_betfair=ARCHIVE_ATLETICO_GO_ID_BETFAIR,
        event_id=ARCHIVE_ATLETICO_GO_FIXTURE_ID,
        fixture_id=int(ARCHIVE_ATLETICO_GO_FIXTURE_ID),
    )
    assert rec["event_id_equals_fixture_id"] is True
    assert rec["cross_namespace_collision"] is False
    assert rec["id_betfair"] != rec["event_id"]
    for left, right in known_illegal_links():
        with pytest.raises(ValueError):
            assert_legal_verified_exact_link(left, right)


def test_hard_rejects_cross_namespace_collisions_including_numeric_ties():
    rng = random.Random(20261130)
    # Always include the known real pair and a synthetic equal-digit trap.
    samples = [
        (ARCHIVE_ATLETICO_GO_ID_BETFAIR, ARCHIVE_ATLETICO_GO_FIXTURE_ID, ARCHIVE_ATLETICO_GO_FIXTURE_ID),
        ("1001", "1001", "1001"),
        ("", "10730319", "10730319"),
    ]
    for _ in range(400):
        bf = str(rng.randint(10_000_000, 99_999_999))
        fx = str(rng.randint(1_000_000, 19_999_999))
        if rng.random() < 0.05:
            bf = fx  # numeric coincidence must still be rejected
        samples.append((bf, fx, fx))
    n_rejected_ties = 0
    for bf, ev, fx in samples:
        if bf and ev and bf == ev:
            with pytest.raises(ValueError, match="cross-namespace"):
                reject_cross_namespace_id_collision(id_betfair=bf, event_id=ev, fixture_id=fx)
            n_rejected_ties += 1
        else:
            rec = reject_cross_namespace_id_collision(id_betfair=bf, event_id=ev, fixture_id=fx)
            assert rec["id_betfair_equals_event_id"] is False
            if ev and fx:
                assert rec["event_id_equals_fixture_id"] is True
    assert n_rejected_ties >= 1


def test_hard_classification_never_drops_rows_on_synthetic_stress():
    rng = random.Random(9)
    cols = ["date", "time", "home", "away", "country", "competition", "home_goals", "away_goals", "ht_score", "odds_ft_home", "id_betfair", "source_zip", "source_row_num"]
    records = []
    for i in range(200):
        n = rng.randint(2, 5)
        rows = []
        for j in range(n):
            rows.append({
                "date": "2026-04-25T22:30:00+00:00" if rng.random() > 0.1 else "2026-04-25T22:30:42+00:00",
                "time": "Sat 25th, 19:30",
                "home": rng.choice(["Alpha", "TBC", "Alpha"]),
                "away": "Beta",
                "country": rng.choice(["X", "X", "Y"]),
                "competition": rng.choice(["League", "League", "Play-offs 1/2"]),
                "home_goals": rng.choice(["1", "1", "2", ""]),
                "away_goals": rng.choice(["0", "0", "1", ""]),
                "ht_score": "0-0",
                "odds_ft_home": rng.choice(["1.90", "2.00", "2.10"]),
                "id_betfair": rng.choice(["111", "111", "222", ""]),
                "source_zip": f"{i}-{j}.zip",
                "source_row_num": j,
            })
        rec = classify_dtha_group(rows, cols)
        assert rec["confidence"] in {"CERTAIN", "PROBABLE", "UNRESOLVED"}
        assert rec["rows_dropped"] == 0
        records.append(rec)
    assert_no_drops(records)
    with pytest.raises(ValueError):
        refuse_illegal_upgrade("CANDIDATE_UNVERIFIED", "VERIFIED_EXACT")
