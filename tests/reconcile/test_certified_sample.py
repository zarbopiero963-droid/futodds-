"""Duplicate / collision reconciliation (GATE 4)."""

from __future__ import annotations

import pandas as pd
import pytest

from futodds.reconcile.certified_sample import classify_duplicate_group, prepare_certified_frame

pytestmark = pytest.mark.fast


def _row(**kw):
    base = {
        "kickoff": "2025-08-01T15:00:00Z",
        "home": "Alpha",
        "away": "Beta",
        "country": "England",
        "competition": "League One",
        "status": "FT",
        "home_goals": 1,
        "away_goals": 0,
        "ht_home_goals": 0,
        "ht_away_goals": 0,
        "is_tbc": False,
        "source_member": "a.csv",
        "source_row_num": 1,
        "season": "2025",
    }
    base.update(kw)
    return base


def test_identical_and_complementary_keep_one_primary_and_all_rows():
    rows = [
        _row(odds_ft_home=1.8, source_row_num=1),
        _row(odds_ft_home=1.9, odds_ft_draw=3.5, odds_ft_away=4.2, source_row_num=2),
    ]
    info = classify_duplicate_group(rows)
    assert info["class"] == "COMPLEMENTARY_RECORD"
    assert info["exclude_from_certified"] is False
    df = pd.DataFrame(rows + [_row(home="Gamma", away="Delta", source_row_num=3)])
    out, report = prepare_certified_frame(df)
    assert report["rows_deleted"] == 0
    assert report["original_rows_retained"] == 3
    # complementary pair -> one certified primary
    pair = out[(out["home"] == "Alpha") & (out["away"] == "Beta")]
    assert int(pair["is_certified_primary"].sum()) == 1
    # richest odds row is primary
    prim = pair[pair["is_certified_primary"]].iloc[0]
    assert int(prim["source_row_num"]) == 2


def test_conflicting_scores_are_excluded_but_rows_retained():
    rows = [_row(home_goals=1, away_goals=0), _row(home_goals=2, away_goals=2, source_row_num=2)]
    info = classify_duplicate_group(rows)
    assert info["class"] == "CONFLICTING_COLLISION"
    assert info["exclude_from_certified"] is True
    out, report = prepare_certified_frame(pd.DataFrame(rows))
    assert len(out) == 2
    assert report["rows_deleted"] == 0
    assert bool(out["excluded_unresolved_or_conflict"].all())
    assert int(out["is_certified_eval"].sum()) == 0


def test_multi_leg_different_league_kept_separate():
    a = _row(competition="Copa do Brasil", country="Brazil")
    b = _row(competition="Copa do Brasil U17", country="Brazil", source_row_num=2, home_goals=3, away_goals=1)
    info = classify_duplicate_group([{**a, "league_id": "L1"}, {**b, "league_id": "L2"}])
    assert info["class"] == "MULTI_LEG_OR_DIFFERENT_MATCH"
    assert info["keep_separate"] is True
    assert info["exclude_from_certified"] is False
    out, report = prepare_certified_frame(pd.DataFrame([a, b]))
    pair = out[(out["home"] == "Alpha")]
    assert int(pair["is_certified_primary"].sum()) == 2
    assert pair["league_id"].nunique() == 2
    assert int(pair["is_certified_eval"].sum()) == 2


def test_wide_columns_survive_certified_reconciliation_unchanged():
    rows = [_row(source_row_num=1, odds_ft_home=1.5),
            _row(source_row_num=2, odds_ft_home=2.1, odds_ft_draw=3.0),
            _row(source_row_num=3, home="TBC", is_tbc=True)]
    df = pd.DataFrame(rows)
    wide = pd.concat([df, pd.DataFrame({f"raw_{i}": [i, None, str(i)] for i in range(160)})], axis=1)
    small_out, small_report = prepare_certified_frame(df)
    wide_out, wide_report = prepare_certified_frame(wide)
    pd.testing.assert_frame_equal(wide_out[list(small_out.columns)], small_out)
    assert wide_report == small_report
    rows_sorted = wide_out.sort_values("source_row_num", kind="stable").reset_index(drop=True)
    raw_columns = wide.columns[len(df.columns):]
    pd.testing.assert_frame_equal(rows_sorted[raw_columns], wide[raw_columns])
