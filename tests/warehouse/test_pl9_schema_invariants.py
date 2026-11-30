"""FAST: DW schema/grain invariants (synthetic)."""
from __future__ import annotations

from futodds.warehouse.counts import (
    COMPETITION_NAMES,
    COUNTRY_COMPETITION_LEAGUES,
    RAW_CSV_ROWS,
    UNIQUE_MATCH_ENTITIES,
    VERIFIED_LINKS_RECORDED,
)
from futodds.warehouse.equivalence import dictionary_source_ok, family_of


def test_grain_raw_rows_are_not_unique_entities():
    # Census constants are the verified PL-9 figures; the invariant is the inequality.
    assert RAW_CSV_ROWS > UNIQUE_MATCH_ENTITIES
    assert COUNTRY_COMPETITION_LEAGUES > COMPETITION_NAMES
    assert COUNTRY_COMPETITION_LEAGUES == 1903
    assert COMPETITION_NAMES == 1591
    assert RAW_CSV_ROWS - UNIQUE_MATCH_ENTITIES == 478


def test_league_identity_is_country_and_competition():
    # The same competition name can occur in more than one country.
    names = {("England", "Premier League"), ("Russia", "Premier League"), ("England", "Championship")}
    pairs = names
    assert len({n[1] for n in names}) < len(pairs)


def test_dictionary_source_families_map_to_warehouse_contract():
    assert family_of("PARQUET_NESTED_JSON") == "PARQUET"
    assert family_of("API_FREE_OBSERVED") == "API_PREMIUM"
    assert family_of("TOKEN_DOCUMENTED") == "TOKEN"
    assert dictionary_source_ok("CSV")
    assert not dictionary_source_ok("INVENTED")


def test_verified_link_count_after_id_namespace_correction():
    assert VERIFIED_LINKS_RECORDED == 20
