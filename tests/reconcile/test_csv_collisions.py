"""FAST: anomaly classification rules (CERTAIN/PROBABLE/UNRESOLVED, 0 drops)."""
from __future__ import annotations

from futodds.reconcile.csv_collisions import (
    CONFIDENCE_LEVELS,
    assert_no_drops,
    classify_dtha_group,
    classify_idbf_group,
    is_placeholder_team,
    season_flag,
)


COLS = ["date", "time", "home", "away", "country", "competition", "home_goals", "away_goals", "ht_score", "odds_ft_home", "id_betfair", "source_zip", "source_member", "source_row_num"]


def _row(**kw):
    base = {
        "date": "2026-04-25T22:30:00+00:00",
        "time": "Sat 25th, 19:30",
        "home": "Alpha",
        "away": "Beta",
        "country": "X",
        "competition": "League",
        "home_goals": "1",
        "away_goals": "0",
        "ht_score": "0-0",
        "odds_ft_home": "1.90",
        "id_betfair": "111",
        "source_zip": "a.zip",
        "source_member": "a.csv",
        "source_row_num": 1,
    }
    base.update(kw)
    return base


def test_exact_duplicate_is_certain_merge_with_zero_drops():
    a = _row()
    b = _row(source_zip="b.zip", source_member="b.csv", source_row_num=2)
    rec = classify_dtha_group([a, b], COLS)
    assert rec["collision_class"] == "EXACT_DUPLICATE"
    assert rec["confidence"] == "CERTAIN"
    assert rec["entity_policy"] == "MERGE"
    assert rec["rows_dropped"] == 0
    assert_no_drops([rec])


def test_odds_update_same_identity_is_certain_or_probable_merge():
    a = _row()
    b = _row(odds_ft_home="2.10", source_row_num=2)
    rec = classify_dtha_group([a, b], COLS)
    assert rec["collision_class"] == "ODDS_UPDATED_DUPLICATE"
    assert rec["confidence"] in {"CERTAIN", "PROBABLE"}
    assert rec["entity_policy"] == "MERGE"
    assert rec["rows_dropped"] == 0


def test_different_competition_stays_unresolved_not_merged():
    a = _row()
    b = _row(competition="Play-offs 1/2", home_goals="", away_goals="", source_row_num=2)
    rec = classify_dtha_group([a, b], COLS)
    assert rec["confidence"] == "UNRESOLVED"
    assert rec["entity_policy"] == "KEEP_SEPARATE"
    assert rec["rows_dropped"] == 0


def test_conflicting_scores_unresolved():
    a = _row(home_goals="3", away_goals="2")
    b = _row(home_goals="0", away_goals="0", source_row_num=2)
    rec = classify_dtha_group([a, b], COLS)
    assert rec["collision_class"] == "CONFLICTING_RESULTS"
    assert rec["confidence"] == "UNRESOLVED"
    assert rec["rows_dropped"] == 0


def test_placeholder_tbc_not_merged():
    assert is_placeholder_team("TBC")
    rec = classify_dtha_group([_row(home="TBC"), _row(home="TBC", odds_ft_home="2.0", source_row_num=2)], COLS)
    assert rec["confidence"] == "UNRESOLVED"
    assert rec["entity_policy"] == "KEEP_SEPARATE"


def test_idbf_reused_on_different_teams_is_unresolved():
    rec = classify_idbf_group([_row(), _row(home="Gamma", away="Delta", source_row_num=2)])
    assert rec["collision_class"] == "ID_BETFAIR_REUSED_DIFFERENT_TEAMS"
    assert rec["confidence"] == "UNRESOLVED"
    assert rec["rows_dropped"] == 0
    assert rec["confidence"] in CONFIDENCE_LEVELS


def test_season_flags_preserve_anomalous_labels():
    assert season_flag("Play-offs 1/2") == "COMPETITION_PHASE_LABEL"
    assert season_flag("2028") == "UNUSUAL_SEASON_YEAR"
    assert season_flag("2025") == "CANONICAL_YEAR_LABEL"
