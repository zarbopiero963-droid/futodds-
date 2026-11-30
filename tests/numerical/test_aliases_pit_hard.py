"""HARD: mathematical / structural invariance of alias canonicalization and PIT queries."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from futodds.warehouse.aliases import (
    CONFIDENCE_CANDIDATE,
    assert_non_destructive,
    export_alias_audit,
    resolve_leagues,
    resolve_teams,
    team_string_id,
)
from futodds.warehouse.pit_store import PitQueryEngine, perturb_partition_targets, write_partition

pytestmark = pytest.mark.hard


def test_canonicalization_idempotency_over_repeated_application():
    raw = [
        "Al Ittihad",
        "Al-Ittihad",
        "Olímpia",
        "Olimpia",
        "Atletico Nacional",
        "Atlético Nacional",
        "TBC",
        "Winner Semi-final 1",
        "Loser Semi-final 2",
        "River Plate",
        "Jagiellonia Białystok",
    ]
    table = resolve_teams(raw)
    for _ in range(5):
        again = resolve_teams(r.raw_string for r in table)
        assert [r.raw_string for r in again] == [r.raw_string for r in table]
        assert [r.team_string_id for r in again] == [r.team_string_id for r in table]
        assert [r.canonical_group_id for r in again] == [r.canonical_group_id for r in table]
        assert [r.confidence for r in again] == [r.confidence for r in table]
        assert [r.alias_partners for r in again] == [r.alias_partners for r in table]
        table = again
    # team_string_id is a pure function of the raw string, always.
    for r in table:
        assert r.team_string_id == team_string_id(r.raw_string)
    assert_non_destructive(table)
    audit = export_alias_audit(table)
    assert audit["destructive_merges"] == 0
    assert audit["tbc_or_placeholder_merged_with_real_teams"] == 0


def test_zero_cross_country_league_collapse_over_many_homonyms():
    countries = [
        "England",
        "Egypt",
        "Russia",
        "Ghana",
        "Kenya",
        "Malta",
        "Wales",
        "Canada",
        "Singapore",
        "Macedonia",
        "North Macedonia",
    ]
    pairs = [(c, "Premier League") for c in countries]
    pairs += [(c, "First League") for c in ("Macedonia", "North Macedonia", "Serbia")]
    pairs += [("England", "FA Cup"), ("France", "Ligue 1")]
    leagues = resolve_leagues(pairs)
    ids = [r.league_id for r in leagues]
    keys = [r.league_key for r in leagues]
    assert len(ids) == len(set(ids)) == len(set(keys)) == len(pairs)
    # Macedonia / North Macedonia First League stay distinct with a CANDIDATE link.
    mac = leagues.lookup("Macedonia", "First League")
    nm = leagues.lookup("North Macedonia", "First League")
    assert mac.league_id != nm.league_id
    assert mac.confidence == nm.confidence == CONFIDENCE_CANDIDATE
    # Premier League in Macedonia vs North Macedonia is also CANDIDATE (same name)
    # and still distinct from England's Premier League.
    eng_pl = leagues.lookup("England", "Premier League")
    mac_pl = leagues.lookup("Macedonia", "Premier League")
    assert eng_pl.league_id != mac_pl.league_id
    assert eng_pl.confidence != CONFIDENCE_CANDIDATE  # England is not a toponym peer
    assert mac_pl.confidence == CONFIDENCE_CANDIDATE
    audit = export_alias_audit(resolve_teams(["Arsenal"]), leagues)
    assert audit["cross_country_league_collapses"] == 0
    assert_non_destructive(resolve_teams(["Arsenal"]), leagues)


def _month_frame(month: str, start_day: int, n: int, seed: int) -> pd.DataFrame:
    rows = []
    teams = list("ABCDEFGH")
    for i in range(n):
        day = start_day + i
        kickoff = f"{month}-{day:02d}T15:00:00+00:00"
        home = teams[i % 8]
        away = teams[(i + 3) % 8]
        if home == away:
            away = teams[(i + 1) % 8]
        rows.append(
            {
                "date_raw": kickoff,
                "date": kickoff,
                "calendar_date": kickoff[:10],
                "time": "15:00",
                "home": home,
                "away": away,
                "country": "X",
                "competition": "L",
                "competition_type": "League",
                "season": "2025",
                "venue": "S",
                "is_cup": False,
                "is_friendly": False,
                "is_betfair": False,
                "id_betfair": seed * 100 + i,
                "status": "FT",
                "home_goals": (i + seed) % 5,
                "away_goals": (i * 2 + seed) % 4,
                "ht_score": "0-0",
                "corners_home": i % 8,
                "corners_away": (i + 1) % 8,
                "yellow_cards_home": i % 3,
                "yellow_cards_away": (i + 1) % 3,
                "red_cards_home": 0,
                "red_cards_away": 0,
                "prob_home_win": 0.3 + (i % 5) * 0.05,
                "home_goals_scored_ft_avg": 1.0 + (i % 4) * 0.25,
                "odds_ft_home": 1.5 + (i % 6) * 0.1,
                "match_entity_id": f"ME_{month}_{i:03d}",
                "entity_confidence": "CERTAIN",
                "entity_class": "SINGLETON",
                "source_zip": "s.zip",
                "source_member": f"{month}.csv",
                "source_row_num": i + 1,
                "source_month": month,
                "source_file_date": kickoff[:10],
            }
        )
    return pd.DataFrame(rows)


def test_multipartition_future_perturbation_is_bit_identical(tmp_path: Path):
    store = tmp_path / "FEATURE_STORE"
    months = {
        "2025-01": _month_frame("2025-01", 1, 12, seed=1),
        "2025-02": _month_frame("2025-02", 1, 12, seed=2),
        "2025-03": _month_frame("2025-03", 1, 12, seed=3),
    }
    paths = []
    for month, frame in months.items():
        path = store / f"feature_store_{month}_part000.parquet"
        write_partition(path, frame)
        paths.append(path)

    engine = PitQueryEngine.from_paths(paths)
    as_of = "2025-02-01T00:00:00+00:00"
    cols = ["odds_ft_home", "prob_home_win", "home_goals_scored_ft_avg"]
    before = engine.query_history(as_of, columns=cols)
    before.assert_strictly_before(as_of)
    before.assert_no_target_leak()
    assert before.n_rows > 0
    assert (before.metadata["kickoff_utc"] >= pd.Timestamp(as_of, tz="UTC")).sum() == 0

    # Perturb February (contains dates after as_of) AND all of March.
    overlay = []
    for path in paths:
        if "2025-01" in path.name:
            overlay.append(path)
            continue
        dest = tmp_path / "mutated" / path.name
        perturb_partition_targets(path, dest, seed=99, as_of_utc=as_of)
        overlay.append(dest)

    after = engine.query_history(as_of, columns=cols, partition_paths=overlay)
    after.assert_strictly_before(as_of)
    pd.testing.assert_frame_equal(
        before.features.reset_index(drop=True),
        after.features.reset_index(drop=True),
        check_dtype=True,
        atol=0,
        rtol=0,
    )
    pd.testing.assert_series_equal(
        before.metadata["kickoff_utc"].reset_index(drop=True),
        after.metadata["kickoff_utc"].reset_index(drop=True),
    )
    # Flags stay attached to vendor columns.
    assert "prob_home_win" in after.column_flags
    assert "home_goals_scored_ft_avg" in after.column_flags


def test_gate1_overlapping_matches_extra_time_delays_postponements_late_updates(tmp_path: Path):
    """HARD: result availability, not kickoff, is the results-history guard."""
    from futodds.warehouse.availability import (
        AVAILABILITY_ESTIMATED_CONSERVATIVE,
        AVAILABILITY_UNAVAILABLE,
        DEFAULT_RESULT_LAG_MINUTES,
        result_available_at_utc,
    )
    from futodds.warehouse.pit_store import PitQueryEngine, write_partition

    assert DEFAULT_RESULT_LAG_MINUTES == 180
    # 15:00 vs 15:30
    ts, flag = result_available_at_utc("2025-08-01T15:00:00+00:00", status="FT")
    assert flag == AVAILABILITY_ESTIMATED_CONSERVATIVE
    assert ts == pd.Timestamp("2025-08-01T18:00:00+00:00")
    assert not (ts < pd.Timestamp("2025-08-01T15:30:00+00:00", tz="UTC"))
    # Postponement / live / delayed
    for status in ("PST", "POSTPONED", "LIVE", "ET", "DELAYED", "NS"):
        available, st_flag = result_available_at_utc(
            "2025-08-01T12:00:00+00:00", status=status
        )
        assert available is None and st_flag == AVAILABILITY_UNAVAILABLE
    # Extra time is inside the default lag: 15:00 + 120 < 17:15 would be unsafe;
    # 15:00 + 180 = 18:00, so 17:15 is still excluded.
    cup_ts, _ = result_available_at_utc(
        "2025-08-01T15:00:00+00:00", status="FT", is_cup=True
    )
    assert cup_ts == pd.Timestamp("2025-08-01T18:00:00+00:00")

    # End-to-end overlapping programme on two partitions.
    store = tmp_path / "FEATURE_STORE"
    def row(kickoff, home, away, entity, status="FT", is_cup=False):
        return {
            "date_raw": kickoff,
            "date": kickoff,
            "calendar_date": kickoff[:10],
            "time": "t",
            "home": home,
            "away": away,
            "country": "X",
            "competition": "Cup" if is_cup else "L",
            "competition_type": "Cup" if is_cup else "League",
            "season": "2025",
            "venue": "S",
            "is_cup": is_cup,
            "is_friendly": False,
            "is_betfair": False,
            "id_betfair": 1,
            "status": status,
            "home_goals": 1,
            "away_goals": 0,
            "ht_score": "0-0",
            "corners_home": 1,
            "corners_away": 1,
            "yellow_cards_home": 0,
            "yellow_cards_away": 0,
            "red_cards_home": 0,
            "red_cards_away": 0,
            "prob_home_win": 0.4,
            "odds_ft_home": 1.8,
            "home_goals_scored_ft_avg": 1.0,
            "match_entity_id": entity,
            "entity_confidence": "CERTAIN",
            "entity_class": "SINGLETON",
            "source_zip": "s.zip",
            "source_member": "a.csv",
            "source_row_num": 1,
            "source_month": kickoff[:7],
            "source_file_date": kickoff[:10],
        }

    jan = pd.DataFrame(
        [
            row("2025-08-01T15:00:00+00:00", "A", "B", "ME_1500", is_cup=True),
            row("2025-08-01T12:00:00+00:00", "C", "D", "ME_1200"),
            row("2025-08-01T12:00:00+00:00", "E", "F", "ME_pst", status="PST"),
        ]
    )
    write_partition(store / "feature_store_2025-08_part000.parquet", jan)
    engine = PitQueryEngine(store)
    at_1530 = engine.query_history("2025-08-01T15:30:00+00:00", columns=["odds_ft_home"])
    assert set(at_1530.metadata["match_entity_id"]) == {"ME_1200"}
    at_1715 = engine.query_history("2025-08-01T17:15:00+00:00", columns=["odds_ft_home"])
    assert "ME_1500" not in set(at_1715.metadata["match_entity_id"])
    at_1801 = engine.query_history("2025-08-01T18:01:00+00:00", columns=["odds_ft_home"])
    assert set(at_1801.metadata["match_entity_id"]) == {"ME_1200", "ME_1500"}
    assert "ME_pst" not in set(at_1801.metadata["match_entity_id"])
    assert (at_1801.metadata["result_availability_flag"] == AVAILABILITY_ESTIMATED_CONSERVATIVE).all()


def test_gate4_hard_never_first_row_wins_on_conflict(tmp_path: Path):
    from futodds.warehouse.collisions import (
        COLLISION_CONFLICTING,
        annotate_collisions,
        certified_extract,
        classify_group,
    )
    from futodds.warehouse.pit_store import PitQueryEngine, write_partition

    rows = []
    for i, goals in enumerate((1, 4)):
        rows.append(
            {
                "date_raw": "2025-09-01T12:00:00+00:00",
                "date": "2025-09-01T12:00:00+00:00",
                "calendar_date": "2025-09-01",
                "time": "t",
                "home": "A",
                "away": "B",
                "country": "X",
                "competition": "L",
                "competition_type": "League",
                "season": "2025",
                "venue": "S",
                "is_cup": False,
                "is_friendly": False,
                "is_betfair": False,
                "id_betfair": 10 + i,
                "status": "FT",
                "home_goals": goals,
                "away_goals": 0,
                "ht_score": "0-0",
                "corners_home": 1,
                "corners_away": 1,
                "yellow_cards_home": 0,
                "yellow_cards_away": 0,
                "red_cards_home": 0,
                "red_cards_away": 0,
                "prob_home_win": 0.4,
                "odds_ft_home": 1.8,
                "home_goals_scored_ft_avg": 1.0,
                "match_entity_id": "ME_conflict",
                "entity_confidence": "CERTAIN",
                "entity_class": "DUPLICATE",
                "source_zip": "s.zip",
                "source_member": f"{i}.csv",
                "source_row_num": i + 1,
                "source_month": "2025-09",
                "source_file_date": "2025-09-01",
            }
        )
    frame = pd.DataFrame(rows)
    assert classify_group(frame) == COLLISION_CONFLICTING
    certified = certified_extract(frame)
    assert len(certified) == 0
    annotated = annotate_collisions(frame)
    assert (annotated["collision_class"] == COLLISION_CONFLICTING).all()
    assert not bool(annotated["is_certified_primary"].any())
    assert len(annotated) == 2  # originals preserved

    store = tmp_path / "FEATURE_STORE"
    write_partition(store / "feature_store_2025-09_part000.parquet", frame)
    engine = PitQueryEngine(store)
    view = engine.query_history("2025-09-01T18:00:00+00:00", columns=["odds_ft_home"])
    assert view.n_rows == 0
    raw = engine.query_history(
        "2025-09-01T18:00:00+00:00", columns=["odds_ft_home"], is_primary=False
    )
    assert raw.n_rows == 2
    assert set(raw.metadata["collision_class"]) == {COLLISION_CONFLICTING}


def test_gate3_hard_zero_cross_country_league_id_collision():
    from futodds.warehouse.aliases import canonical_league_id

    countries = [
        "England", "Egypt", "Russia", "Ghana", "Kenya", "Malta", "Wales",
        "Canada", "Singapore", "Macedonia", "North Macedonia",
    ]
    ids = [canonical_league_id(c, "Premier League") for c in countries]
    assert len(ids) == len(set(ids)) == len(countries)
    assert canonical_league_id("Macedonia", "First League") != canonical_league_id(
        "North Macedonia", "First League"
    )
