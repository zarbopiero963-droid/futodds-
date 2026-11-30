"""FAST: point-in-time Feature Store query engine, synthetic partitions."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from futodds.identity import IdentityError
from futodds.warehouse.pit_store import (
    DEFAULT_TARGET_COLUMNS,
    TEMPORAL_STATUS_UNVERIFIED_CAVEAT,
    PitQueryEngine,
    PitQueryError,
    assert_legal_join_key,
    is_vendor_unverified_column,
    perturb_partition_targets,
    write_partition,
)


def _rows():
    """Two months of synthetic matches, including a same-kickoff pair and a duplicate entity."""
    base = [
        # 2025-01
        _row("2025-01-10T15:00:00+00:00", "A", "B", "ME_1", goals=(1, 0), month="2025-01", row=1, prob=0.4, avg=1.2),
        _row("2025-01-17T15:00:00+00:00", "B", "C", "ME_2", goals=(2, 2), month="2025-01", row=2, prob=0.3, avg=1.5),
        # same kickoff, two matches (must not see each other when as_of equals this kickoff)
        _row("2025-01-24T18:00:00+00:00", "A", "C", "ME_3", goals=(3, 0), month="2025-01", row=3, prob=0.5, avg=1.1),
        _row("2025-01-24T18:00:00+00:00", "D", "B", "ME_4", goals=(0, 1), month="2025-01", row=4, prob=0.6, avg=0.9),
        # 2025-02, including a duplicate CSV row of ME_5
        _row("2025-02-01T15:00:00+00:00", "A", "D", "ME_5", goals=(1, 1), month="2025-02", row=5, prob=0.55, avg=1.4),
        _row("2025-02-01T15:00:00+00:00", "A", "D", "ME_5", goals=(1, 1), month="2025-02", row=6, prob=0.55, avg=1.4, member="b.csv"),
        _row("2025-02-14T15:00:00+00:00", "C", "A", "ME_6", goals=(0, 2), month="2025-02", row=7, prob=0.2, avg=1.8),
        _row("2025-02-28T15:00:00+00:00", "B", "D", "ME_7", goals=(4, 0), month="2025-02", row=8, prob=0.7, avg=2.0),
    ]
    return base


def _row(kickoff, home, away, entity, *, goals, month, row, prob, avg, member="a.csv"):
    return {
        "date_raw": kickoff,
        "date": kickoff,
        "calendar_date": kickoff[:10],
        "time": "label",
        "home": home,
        "away": away,
        "country": "X",
        "competition": "Test League",
        "competition_type": "League",
        "season": "2025",
        "venue": "Stadium",
        "is_cup": False,
        "is_friendly": False,
        "is_betfair": False,
        "id_betfair": 1000 + row,  # present, must never be used as a join key
        "status": "FT",
        "home_goals": goals[0],
        "away_goals": goals[1],
        "ht_score": f"{goals[0]}-{goals[1]}",
        "corners_home": 4,
        "corners_away": 3,
        "yellow_cards_home": 1,
        "yellow_cards_away": 2,
        "red_cards_home": 0,
        "red_cards_away": 0,
        "prob_home_win": prob,
        "prob_draw": 0.25,
        "prob_away_win": round(1 - prob - 0.25, 4),
        "home_goals_scored_ft_avg": avg,
        "odds_ft_home": 1.8,
        "match_entity_id": entity,
        "entity_confidence": "CERTAIN",
        "entity_class": "SINGLETON" if entity != "ME_5" else "DUPLICATE",
        "source_zip": "synth.zip",
        "source_member": member,
        "source_row_num": row,
        "source_month": month,
        "source_file_date": kickoff[:10],
    }


def _write_store(tmp_path: Path) -> Path:
    store = tmp_path / "dw" / "FEATURE_STORE"
    df = pd.DataFrame(_rows())
    jan = df[df["source_month"] == "2025-01"]
    feb = df[df["source_month"] == "2025-02"]
    write_partition(store / "feature_store_2025-01_part000.parquet", jan)
    write_partition(store / "feature_store_2025-02_part000.parquet", feb)
    return store


@pytest.fixture
def store(tmp_path: Path) -> Path:
    return _write_store(tmp_path)


def test_strict_cutoff_excludes_same_kickoff_and_future(store: Path):
    engine = PitQueryEngine(store)
    as_of = "2025-01-24T18:00:00+00:00"
    result = engine.query_history(as_of, columns=["odds_ft_home", "prob_home_win"])
    result.assert_strictly_before(as_of)
    result.assert_available_before(as_of, mode="results")
    kickoffs = set(result.metadata["kickoff_utc"].astype(str))
    # Only the two January matches whose results are already available
    # (kickoff + 180 min < 24 Jan 18:00). The 24 Jan 18:00 pair is excluded.
    assert len(result.features) == 2
    assert all("2025-01-24" not in k for k in kickoffs)
    assert all("2025-02" not in k for k in kickoffs)
    # One second after the shared kickoff: RESULTS of those matches are still
    # unavailable (Gate 1). Prematch features of the same two earlier matches
    # remain; the 18:00 pair's features become visible only in feature mode.
    later_results = engine.query_history(
        "2025-01-24T18:00:01+00:00", columns=["odds_ft_home"]
    )
    assert later_results.n_rows == 2
    later_features = engine.query_history(
        "2025-01-24T18:00:01+00:00",
        columns=["odds_ft_home"],
        availability="prematch_features",
    )
    assert later_features.n_rows == 4
    later_features.assert_strictly_before("2025-01-24T18:00:01+00:00")


def test_same_kickoff_matches_are_excluded_as_of_their_kickoff(store: Path):
    engine = PitQueryEngine(store)
    # History for A vs C at 2025-01-24 18:00 must not include D vs B at the same instant.
    result = engine.features_for_match(
        kickoff_utc="2025-01-24T18:00:00+00:00",
        home="A",
        away="C",
        columns=["odds_ft_home"],
    )
    pairs = list(zip(result.metadata["home"], result.metadata["away"]))
    assert ("A", "C") not in pairs
    assert ("D", "B") not in pairs
    assert set(pairs) == {("A", "B"), ("B", "C")}


def test_target_columns_are_refused_as_features_and_isolated_when_requested(store: Path):
    engine = PitQueryEngine(store)
    with pytest.raises(PitQueryError, match="refusing to return outcome"):
        engine.query_history("2025-02-01T00:00:00+00:00", columns=["odds_ft_home", "home_goals"])
    result = engine.query_history(
        "2025-02-14T00:00:00+00:00",
        columns=["odds_ft_home", "prob_home_win", "home_goals_scored_ft_avg"],
        include_targets=True,
    )
    result.assert_no_target_leak()
    for col in DEFAULT_TARGET_COLUMNS:
        assert col not in result.features.columns
    assert result.targets is not None
    assert "home_goals" in result.targets.columns
    assert "status" in result.targets.columns
    # Vendor columns are flagged, not silently treated as verified pre-kickoff.
    assert result.column_flags["prob_home_win"] == TEMPORAL_STATUS_UNVERIFIED_CAVEAT
    assert result.column_flags["home_goals_scored_ft_avg"] == TEMPORAL_STATUS_UNVERIFIED_CAVEAT
    assert "odds_ft_home" not in result.column_flags


def test_is_primary_dedup_does_not_use_id_betfair(store: Path):
    engine = PitQueryEngine(store)
    # Default is_primary=True: the two CSV rows of ME_5 collapse to one.
    primary = engine.query_history("2025-02-14T00:00:00+00:00", columns=["odds_ft_home"])
    n_me5 = int((primary.metadata["match_entity_id"] == "ME_5").sum())
    assert n_me5 == 1
    all_rows = engine.query_history(
        "2025-02-14T00:00:00+00:00", columns=["odds_ft_home"], is_primary=False
    )
    assert int((all_rows.metadata["match_entity_id"] == "ME_5").sum()) == 2
    with pytest.raises(IdentityError, match="id_betfair"):
        engine.query_history(
            "2025-02-14T00:00:00+00:00",
            columns=["odds_ft_home"],
            join_key="id_betfair",
        )
    with pytest.raises(IdentityError, match="id_betfair"):
        assert_legal_join_key("csv.id_betfair")
    with pytest.raises(IdentityError, match="internal_futodds_match_id"):
        assert_legal_join_key("parquet.event_id")


def test_rolling_windows_last_n_lookback_and_venue_split(store: Path):
    engine = PitQueryEngine(store)
    as_of = "2025-03-01T00:00:00+00:00"
    last3 = engine.query_history(as_of, last_n_matches=3, columns=["odds_ft_home"])
    assert last3.n_rows == 3
    # With is_primary, 7 entities exist before March.
    hist = engine.query_history(as_of, columns=["odds_ft_home"])
    assert hist.n_rows == 7
    # lookback of 20 days before 1 March: from 2025-02-09, so ME_6 and ME_7 only
    # (ME_5 is 1 Feb, 28 days earlier).
    recent = engine.query_history(as_of, lookback_days=20, columns=["odds_ft_home"])
    entities = set(recent.metadata["match_entity_id"])
    assert entities == {"ME_6", "ME_7"}
    # Team A overall / home / away
    overall = engine.query_history(as_of, team="A", venue_split="overall", columns=["odds_ft_home"])
    home = engine.query_history(as_of, team="A", venue_split="home", columns=["odds_ft_home"])
    away = engine.query_history(as_of, team="A", venue_split="away", columns=["odds_ft_home"])
    assert overall.n_rows == home.n_rows + away.n_rows
    assert set(home.metadata["home"]) == {"A"}
    assert set(away.metadata["away"]) == {"A"}
    # last_n of team A home
    last_home = engine.query_history(
        as_of, team="A", venue_split="home", last_n_matches=1, columns=["odds_ft_home"]
    )
    assert last_home.n_rows == 1
    assert last_home.metadata.iloc[0]["match_entity_id"] == "ME_5"


def test_future_perturbation_is_bit_identical_on_features(store: Path, tmp_path: Path):
    engine = PitQueryEngine(store)
    as_of = "2025-02-01T15:00:00+00:00"
    cols = ["odds_ft_home", "prob_home_win", "home_goals_scored_ft_avg"]
    before = engine.query_history(as_of, columns=cols)
    # Mutate the February partition (includes the as_of match and everything after).
    mutated = tmp_path / "mutated" / "feature_store_2025-02_part000.parquet"
    perturb_partition_targets(store / "feature_store_2025-02_part000.parquet", mutated)
    overlay = [
        store / "feature_store_2025-01_part000.parquet",
        mutated,
    ]
    after = engine.query_history(as_of, columns=cols, partition_paths=overlay)
    assert before.n_rows == after.n_rows
    pd.testing.assert_frame_equal(
        before.features.reset_index(drop=True),
        after.features.reset_index(drop=True),
        check_dtype=True,
        atol=0,
        rtol=0,
    )
    pd.testing.assert_frame_equal(
        before.metadata[["kickoff_utc", "home", "away", "match_entity_id"]].reset_index(drop=True),
        after.metadata[["kickoff_utc", "home", "away", "match_entity_id"]].reset_index(drop=True),
    )
    # Sanity: the mutated file actually changed future values.
    import pyarrow.parquet as pq

    original = pq.read_table(store / "feature_store_2025-02_part000.parquet").to_pandas()
    changed = pq.read_table(mutated).to_pandas()
    assert (changed["home_goals"] != original["home_goals"]).all()
    assert (changed["prob_home_win"] != original["prob_home_win"]).all()


def test_vendor_unverified_detector():
    assert is_vendor_unverified_column("prob_home_win")
    assert is_vendor_unverified_column("home_goals_scored_ft_avg")
    assert is_vendor_unverified_column("index_home_media_gols_feitos_ft")
    assert not is_vendor_unverified_column("odds_ft_home")
    assert not is_vendor_unverified_column("home")


def test_gate1_1500_kickoff_result_not_available_at_1530(tmp_path: Path):
    """CRITICAL: a 15:00 kickoff does not yield a usable FT result at 15:30."""
    store = tmp_path / "FEATURE_STORE"
    rows = [
        _row("2025-04-01T12:00:00+00:00", "A", "B", "ME_early", goals=(1, 0), month="2025-04", row=1, prob=0.4, avg=1.0),
        _row("2025-04-01T15:00:00+00:00", "C", "D", "ME_overlap", goals=(3, 0), month="2025-04", row=2, prob=0.6, avg=1.2),
    ]
    write_partition(store / "feature_store_2025-04_part000.parquet", pd.DataFrame(rows))
    engine = PitQueryEngine(store)
    cutoff = "2025-04-01T15:30:00+00:00"
    results = engine.query_history(cutoff, columns=["odds_ft_home"], include_targets=True)
    results.assert_available_before(cutoff, mode="results")
    entities = set(results.metadata["match_entity_id"])
    assert "ME_overlap" not in entities
    # 12:00 + 180 min = 15:00, which is NOT < 15:30? 15:00 < 15:30, so early IS available.
    assert "ME_early" in entities
    # Flags are estimated, never verified.
    assert (results.metadata["result_availability_flag"] == "AVAILABILITY_ESTIMATED_CONSERVATIVE").all()
    assert "AVAILABILITY_VERIFIED" not in set(results.metadata["result_availability_flag"])
    # Prematch features of the 15:00 match ARE available at 15:30 (kickoff < cutoff).
    feats = engine.query_history(
        cutoff, columns=["odds_ft_home"], availability="prematch_features"
    )
    assert set(feats.metadata["match_entity_id"]) == {"ME_early", "ME_overlap"}
    # And those features still must not include the 15:00 FT score.
    assert "home_goals" not in feats.features.columns


def test_gate1_postponement_delay_extra_time_and_late_update(tmp_path: Path):
    store = tmp_path / "FEATURE_STORE"
    rows = [
        # Finished early enough that default lag has elapsed by 20:00
        _row("2025-05-01T12:00:00+00:00", "A", "B", "ME_ft", goals=(1, 0), month="2025-05", row=1, prob=0.4, avg=1.0),
        # Postponed: kickoff is stale; result must stay unavailable.
        {**_row("2025-05-01T12:00:00+00:00", "E", "F", "ME_pst", goals=(0, 0), month="2025-05", row=2, prob=0.3, avg=1.0), "status": "PST"},
        # Cup match kicking off at 15:00: default lag includes ET, so not available at 17:30.
        {**_row("2025-05-01T15:00:00+00:00", "C", "D", "ME_cup", goals=(2, 1), month="2025-05", row=3, prob=0.5, avg=1.1), "is_cup": True, "competition_type": "Cup"},
        # "Delayed" in-play / delayed start.
        {**_row("2025-05-01T14:00:00+00:00", "G", "H", "ME_delay", goals=(0, 0), month="2025-05", row=4, prob=0.4, avg=1.0), "status": "DELAYED"},
    ]
    write_partition(store / "feature_store_2025-05_part000.parquet", pd.DataFrame(rows))
    engine = PitQueryEngine(store)
    at_1730 = engine.query_history(
        "2025-05-01T17:30:00+00:00", columns=["odds_ft_home"], include_targets=True
    )
    ids = set(at_1730.metadata["match_entity_id"])
    assert ids == {"ME_ft"}  # 12:00+180=15:00 < 17:30
    assert "ME_cup" not in ids
    assert "ME_pst" not in ids
    assert "ME_delay" not in ids

    # A non-conservative 105-minute lag would leak the cup match at 17:30
    # (15:00+105=16:45). The default must not.
    leaky = engine.query_history(
        "2025-05-01T17:30:00+00:00",
        columns=["odds_ft_home"],
        result_lag_minutes=105,
    )
    assert "ME_cup" in set(leaky.metadata["match_entity_id"])

    # Late-update buffer: even a 90-minute "FT" is not usable at 16:40
    # (12:00 kickoff, 16:40 is +280? Wait 12:00+90=13:30, 16:40 is later).
    # Use a 15:00 FT queried at 16:40: 15:00+90=16:30 < 16:40 would leak
    # under a 90-minute lag, but default 180 keeps it out (available 18:00).
    at_1640 = engine.query_history(
        "2025-05-01T16:40:00+00:00", columns=["odds_ft_home"]
    )
    assert "ME_cup" not in set(at_1640.metadata["match_entity_id"])
    short = engine.query_history(
        "2025-05-01T16:40:00+00:00",
        columns=["odds_ft_home"],
        result_lag_minutes=90,
    )
    assert "ME_cup" in set(short.metadata["match_entity_id"])

    # After the conservative lag the cup result becomes available, postponed still not.
    at_1830 = engine.query_history(
        "2025-05-01T18:30:00+00:00", columns=["odds_ft_home"]
    )
    late_ids = set(at_1830.metadata["match_entity_id"])
    assert "ME_cup" in late_ids and "ME_ft" in late_ids
    assert "ME_pst" not in late_ids and "ME_delay" not in late_ids
    assert (at_1830.metadata["result_availability_flag"] == "AVAILABILITY_ESTIMATED_CONSERVATIVE").all()


def test_gate1_explicit_verified_timestamp_is_honoured(tmp_path: Path):
    store = tmp_path / "FEATURE_STORE"
    row = _row("2025-06-01T15:00:00+00:00", "A", "B", "ME_v", goals=(1, 0), month="2025-06", row=1, prob=0.4, avg=1.0)
    row["result_available_at_utc"] = "2025-06-01T16:10:00+00:00"
    write_partition(store / "feature_store_2025-06_part000.parquet", pd.DataFrame([row]))
    engine = PitQueryEngine(store)
    before = engine.query_history("2025-06-01T16:00:00+00:00", columns=["odds_ft_home"])
    assert before.n_rows == 0
    after = engine.query_history("2025-06-01T16:11:00+00:00", columns=["odds_ft_home"])
    assert after.n_rows == 1
    assert after.metadata.iloc[0]["result_availability_flag"] == "AVAILABILITY_VERIFIED"


def test_gate4_conflicts_are_excluded_identical_kept_complementary_coalesced(tmp_path: Path):
    store = tmp_path / "FEATURE_STORE"
    # IDENTICAL pair
    a1 = _row("2025-07-01T12:00:00+00:00", "A", "B", "ME_id", goals=(1, 0), month="2025-07", row=1, prob=0.4, avg=1.0)
    a2 = {**a1, "source_member": "b.csv", "source_row_num": 2}
    # COMPLEMENTARY: same score, second row fills odds that the first left null
    c1 = _row("2025-07-01T12:00:00+00:00", "C", "D", "ME_co", goals=(2, 2), month="2025-07", row=3, prob=0.3, avg=1.0)
    c1["odds_ft_home"] = None
    c2 = {**c1, "source_member": "b.csv", "source_row_num": 4, "odds_ft_home": 2.05, "prob_home_win": 0.3}
    # CONFLICTING scores
    k1 = _row("2025-07-01T12:00:00+00:00", "E", "F", "ME_cf", goals=(1, 0), month="2025-07", row=5, prob=0.5, avg=1.0)
    k2 = {**k1, "source_member": "b.csv", "source_row_num": 6, "home_goals": 4}
    write_partition(store / "feature_store_2025-07_part000.parquet", pd.DataFrame([a1, a2, c1, c2, k1, k2]))
    engine = PitQueryEngine(store)
    cutoff = "2025-07-01T18:00:00+00:00"
    certified = engine.query_history(
        cutoff, columns=["odds_ft_home", "prob_home_win"], include_targets=True
    )
    ids = list(certified.metadata["match_entity_id"])
    assert "ME_cf" not in ids
    assert ids.count("ME_id") == 1
    assert ids.count("ME_co") == 1
    # Complementary row was coalesced, not blindly the first (which had null odds).
    co = certified.features[certified.metadata["match_entity_id"].values == "ME_co"]
    assert float(co["odds_ft_home"].iloc[0]) == 2.05
    assert certified.metadata.loc[
        certified.metadata["match_entity_id"] == "ME_co", "certified_exclusion_reason"
    ].iloc[0] == "COALESCED_REPRESENTATIVE"

    # All originals preserved when is_primary=False.
    raw = engine.query_history(
        cutoff, columns=["odds_ft_home"], is_primary=False, include_targets=True
    )
    classes = raw.metadata.groupby("match_entity_id")["collision_class"].first()
    assert classes["ME_id"] == "IDENTICAL"
    assert classes["ME_co"] == "COMPLEMENTARY"
    assert classes["ME_cf"] == "CONFLICTING"
    assert (raw.metadata["match_entity_id"] == "ME_cf").sum() == 2
    assert (raw.metadata["match_entity_id"] == "ME_id").sum() == 2


def test_gate3_canonical_ids_on_query_metadata(store: Path):
    engine = PitQueryEngine(store)
    result = engine.query_history(
        "2025-03-01T00:00:00+00:00", columns=["odds_ft_home"]
    )
    assert "league_id" in result.metadata.columns
    assert result.metadata["league_id"].nunique() == 1  # all X|Test League
    assert "home_canonical_team_id" in result.metadata.columns
    assert "away_canonical_team_id" in result.metadata.columns
    # league_id is not the raw competition string
    assert set(result.metadata["league_id"]) != {"Test League"}
    assert result.metadata["league_key"].iloc[0] == "X|Test League"
