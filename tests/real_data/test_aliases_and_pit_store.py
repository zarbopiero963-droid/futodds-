"""REAL_DATA: alias engine and PIT query engine on the PL-9 warehouse.

Fail-closed under FUTODDS_STRICT_DATA=1 / FUTODDS_CERT_MODE=FULL
(``require_pl9_output`` calls ``pytest.fail``, never ``pytest.skip``).
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from futodds.warehouse.aliases import (
    attach_canonical_ids,
    canonical_league_id,
    CERTAIN_TEAM_ALIAS_GROUPS,
    CONFIDENCE_CANDIDATE,
    CONFIDENCE_CERTAIN,
    CONFIDENCE_UNRESOLVED,
    PLACEHOLDER_TEAM_STRINGS,
    TBC_TEAM_STRINGS,
    assert_non_destructive,
    export_alias_audit,
    resolve_from_warehouse,
    team_string_id,
)
from futodds.warehouse.counts import (
    COMPETITION_NAMES,
    COUNTRIES,
    COUNTRY_COMPETITION_LEAGUES,
    FEATURE_STORE_PARTITIONS,
    RAW_CSV_ROWS,
    TEAM_STRINGS,
    UNIQUE_MATCH_ENTITIES,
    require_pl9_output,
)
from futodds.warehouse.availability import (
    AVAILABILITY_ESTIMATED_CONSERVATIVE,
    AVAILABILITY_VERIFIED,
)
from futodds.warehouse.pit_store import (
    DEFAULT_TARGET_COLUMNS,
    TEMPORAL_STATUS_UNVERIFIED_CAVEAT,
    PitQueryEngine,
    discover_feature_store_dir,
    list_partition_paths,
    perturb_partition_targets,
)


pytestmark = pytest.mark.real_data

# A mid-archive cutoff so both past and future monthly partitions exist.
_AS_OF = "2026-01-01T00:00:00+00:00"
_FEATURE_COLS = (
    "odds_ft_home",
    "odds_ft_draw",
    "odds_ft_away",
    "prob_home_win",
    "prob_draw",
    "prob_away_win",
    "home_goals_scored_ft_avg",
    "away_goals_scored_ft_avg",
    "season_progress_pct",
)


def _out() -> Path:
    return require_pl9_output()


def test_real_alias_engine_preserves_all_strings_and_the_seventy_groups():
    teams, leagues, audit = resolve_from_warehouse(_out())
    assert len(teams) == TEAM_STRINGS == 21_492
    assert audit["n_team_strings"] == TEAM_STRINGS
    assert audit["n_certain_alias_groups"] == CERTAIN_TEAM_ALIAS_GROUPS == 70
    assert audit["n_placeholder"] == PLACEHOLDER_TEAM_STRINGS == 5
    assert audit["n_tbc"] == TBC_TEAM_STRINGS == 1
    assert audit["tbc_strings"] == ["TBC"]
    assert "TBC" in audit["placeholder_strings"]
    assert audit["destructive_merges"] == 0
    assert audit["tbc_or_placeholder_merged_with_real_teams"] == 0

    tbc = teams.lookup("TBC")
    assert tbc.is_tbc and tbc.is_placeholder
    assert tbc.confidence == CONFIDENCE_UNRESOLVED
    assert tbc.alias_partners == ()
    # No real team shares TBC's group.
    for raw in teams.originals_for_group(tbc.canonical_group_id):
        assert teams.lookup(raw).is_placeholder

    # Every raw string is preserved; ids match the PL-9 SHA-1 convention.
    raws = [r.raw_string for r in teams]
    assert len(set(raws)) == TEAM_STRINGS
    assert "TBC" in raws
    for r in teams:
        assert r.team_string_id == team_string_id(r.raw_string)
        if r.confidence == CONFIDENCE_CERTAIN:
            assert r.alias_partners
            assert not r.is_placeholder

    # Known typographic pair from the registry.
    al = teams.lookup("Al Ittihad")
    hyphen = teams.lookup("Al-Ittihad")
    assert al.canonical_group_id == hyphen.canonical_group_id
    assert al.team_string_id != hyphen.team_string_id
    assert al.confidence == CONFIDENCE_CERTAIN

    assert len(leagues) == COUNTRY_COMPETITION_LEAGUES == 1_903
    assert audit["n_leagues"] == 1_903
    assert audit["n_competition_names"] == COMPETITION_NAMES == 1_591
    assert audit["n_countries"] == COUNTRIES == 185
    assert audit["cross_country_league_collapses"] == 0

    # Homonymous Premier League is not collapsed.
    eng = leagues.lookup("England", "Premier League")
    egy = leagues.lookup("Egypt", "Premier League")
    assert eng.league_id != egy.league_id
    assert "Egypt" in eng.homonym_countries

    # Macedonia / North Macedonia: CANDIDATE only, distinct ids.
    mac = leagues.lookup("Macedonia", "First League")
    nm = leagues.lookup("North Macedonia", "First League")
    assert mac.league_id != nm.league_id
    assert mac.confidence == nm.confidence == CONFIDENCE_CANDIDATE
    assert audit["n_candidate_country_links"] >= 1
    for link in leagues.candidate_links:
        assert link.confidence == CONFIDENCE_CANDIDATE
        assert {link.left_country, link.right_country} == {"Macedonia", "North Macedonia"}
        assert link.left_league_key != link.right_league_key

    assert_non_destructive(teams, leagues)
    # Audit determinism on the real tables.
    assert export_alias_audit(teams, leagues) == audit
    # Gate 3: every real (country, competition) pair has a unique league_id.
    ids = [r.league_id for r in leagues]
    assert len(ids) == len(set(ids)) == COUNTRY_COMPETITION_LEAGUES
    assert canonical_league_id("England", "Premier League") != canonical_league_id(
        "Egypt", "Premier League"
    )


@pytest.mark.hard
def test_real_pit_engine_zero_future_rows_zero_target_leak_and_bit_identical_perturbation(
    tmp_path: Path,
):
    out = _out()
    store = discover_feature_store_dir(output_dir=out)
    assert store is not None
    paths = list_partition_paths(store)
    assert len(paths) == FEATURE_STORE_PARTITIONS == 25

    engine = PitQueryEngine(store)
    result = engine.query_history(_AS_OF, columns=list(_FEATURE_COLS), is_primary=True)
    result.assert_strictly_before(_AS_OF)
    result.assert_available_before(_AS_OF, mode="results")
    result.assert_no_target_leak()
    assert result.n_rows > 0
    assert result.n_rows <= UNIQUE_MATCH_ENTITIES
    # No future / same-kickoff rows, and no result available at/after cutoff.
    kickoff = pd.to_datetime(result.metadata["kickoff_utc"], utc=True)
    as_of = pd.Timestamp(_AS_OF)
    assert int((kickoff >= as_of).sum()) == 0
    available = pd.to_datetime(result.metadata["result_available_at_utc"], utc=True)
    assert int((available >= as_of).sum()) == 0
    assert available.notna().all()
    # Archive has no explicit publication timestamps: estimates only, never verified.
    assert (result.metadata["result_availability_flag"] == AVAILABILITY_ESTIMATED_CONSERVATIVE).all()
    assert AVAILABILITY_VERIFIED not in set(result.metadata["result_availability_flag"])
    # Gate 3: league_id present and never equal to the raw competition string.
    assert "league_id" in result.metadata.columns
    assert not (result.metadata["league_id"] == result.metadata["competition"]).any()
    assert result.metadata["league_id"].nunique() >= result.metadata["competition"].nunique()
    # Feature matrix isolation.
    for col in DEFAULT_TARGET_COLUMNS:
        assert col not in result.features.columns
    for col in _FEATURE_COLS:
        assert col in result.features.columns
    # Vendor caveat flags.
    assert result.column_flags["prob_home_win"] == TEMPORAL_STATUS_UNVERIFIED_CAVEAT
    assert result.column_flags["home_goals_scored_ft_avg"] == TEMPORAL_STATUS_UNVERIFIED_CAVEAT
    assert "odds_ft_home" not in result.column_flags
    # is_primary uniqueness on match_entity_id.
    if "match_entity_id" in result.metadata.columns:
        assert result.metadata["match_entity_id"].nunique() == result.n_rows
    # id_betfair may be present in metadata but is not the dedup key.
    assert result.query["join_key_policy"].startswith("match_entity_id")

    # Perturb a clearly future monthly partition (2026-06) and re-query.
    future = next(p for p in paths if "2026-06" in p.name)
    mutated = tmp_path / "mutated" / future.name
    perturb_partition_targets(future, mutated, seed=20260101, as_of_utc=_AS_OF)
    overlay = [mutated if p == future else p for p in paths]
    after = engine.query_history(
        _AS_OF, columns=list(_FEATURE_COLS), is_primary=True, partition_paths=overlay
    )
    after.assert_strictly_before(_AS_OF)
    after.assert_no_target_leak()
    assert after.n_rows == result.n_rows
    pd.testing.assert_frame_equal(
        result.features.reset_index(drop=True),
        after.features.reset_index(drop=True),
        check_dtype=True,
        atol=0,
        rtol=0,
    )
    pd.testing.assert_series_equal(
        result.metadata["kickoff_utc"].reset_index(drop=True),
        after.metadata["kickoff_utc"].reset_index(drop=True),
    )
    # Confirm the overlay file really changed (otherwise the test is vacuous).
    import pyarrow.parquet as pq

    original = pq.read_table(future, columns=["home_goals", "prob_home_win"]).to_pandas()
    changed = pq.read_table(mutated, columns=["home_goals", "prob_home_win"]).to_pandas()
    assert not original["home_goals"].equals(changed["home_goals"])
    assert not original["prob_home_win"].equals(changed["prob_home_win"])


def test_real_pit_primary_count_does_not_exceed_entity_census():
    out = _out()
    engine = PitQueryEngine(discover_feature_store_dir(output_dir=out))
    # Row census of the entire archive uses prematch_features + a cutoff after
    # the last kickoff. Results mode would still be excluding late 30/11
    # matches whose conservative result lag overruns 2026-12-01T00:00.
    raw = engine.query_history(
        "2026-12-01T00:00:00+00:00",
        columns=["odds_ft_home"],
        is_primary=False,
        availability="prematch_features",
    )
    raw.assert_no_target_leak()
    assert raw.n_rows == RAW_CSV_ROWS == 272_119
    assert raw.metadata["match_entity_id"].nunique() == UNIQUE_MATCH_ENTITIES == 271_641
    # Certified extract may drop CONFLICTING / UNRESOLVED entities (Gate 4):
    # that is required, not a silent first-row win.
    features = engine.query_history(
        "2026-12-01T00:00:00+00:00",
        columns=["odds_ft_home"],
        is_primary=True,
        availability="prematch_features",
    )
    features.assert_no_target_leak()
    excluded_entities = set()
    if "collision_class" in raw.metadata.columns:
        bad = raw.metadata["collision_class"].isin(["CONFLICTING", "UNRESOLVED"])
        excluded_entities = set(raw.metadata.loc[bad, "match_entity_id"])
    assert features.n_rows == UNIQUE_MATCH_ENTITIES - len(excluded_entities)
    assert features.n_rows <= UNIQUE_MATCH_ENTITIES
    if "collision_class" in features.metadata.columns:
        assert "CONFLICTING" not in set(features.metadata["collision_class"])
    # Results mode well after the default 180-minute lag: only completed,
    # non-conflicting, non-postponed entities are certified.
    results = engine.query_history(
        "2026-12-03T00:00:00+00:00",
        columns=["odds_ft_home"],
        is_primary=True,
        availability="results",
    )
    results.assert_available_before("2026-12-03T00:00:00+00:00", mode="results")
    assert results.n_rows <= UNIQUE_MATCH_ENTITIES
    assert results.n_rows > 200_000
    assert (results.metadata["result_availability_flag"] == AVAILABILITY_ESTIMATED_CONSERVATIVE).all()
    if "collision_class" in results.metadata.columns:
        assert "CONFLICTING" not in set(results.metadata["collision_class"])
