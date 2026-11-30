"""Canonical league_id / team_id and namespace guards (GATE 3)."""

from __future__ import annotations

import pytest

from futodds.identity.canonical_entities import (
    IdentityError,
    IdNamespace,
    forbid_cross_namespace_join,
    is_placeholder_team,
    make_league_id,
    make_team_id,
    parse_typed_id,
)

pytestmark = pytest.mark.fast


def test_homonymous_premier_league_not_aggregated():
    england = make_league_id("England", "Premier League")
    ghana = make_league_id("Ghana", "Premier League")
    russia = make_league_id("Russia", "Premier League")
    assert len({england, ghana, russia}) == 3
    # Same pair is stable
    assert make_league_id("England", "Premier League") == england


def test_1903_style_pair_is_the_key_not_the_name():
    # Two countries sharing a competition name must never collapse.
    a = make_league_id("Argentina", "Primera División")
    b = make_league_id("Chile", "Primera División")
    assert a != b


def test_homonymous_clubs_in_different_countries_not_aggregated():
    ar = make_team_id("Argentina", "River Plate")
    uy = make_team_id("Uruguay", "River Plate")
    assert ar != uy
    assert make_team_id("Argentina", "River Plate") == ar


def test_tbc_placeholders_never_share_an_id():
    a = make_team_id("England", "TBC", is_tbc=True, appearance_key="2025-01-01|A|B|home")
    b = make_team_id("England", "TBC", is_tbc=True, appearance_key="2025-01-01|C|D|home")
    c = make_team_id("England", "TBC", is_tbc=True, appearance_key="2025-01-01|A|B|away")
    assert is_placeholder_team("TBC", is_tbc=True)
    assert len({a, b, c}) == 3
    with pytest.raises(IdentityError):
        make_team_id("England", "TBC", is_tbc=True)


def test_id_betfair_is_never_equated_with_event_or_fixture_id():
    with pytest.raises(IdentityError):
        forbid_cross_namespace_join(IdNamespace.CSV_ID_BETFAIR, IdNamespace.PARQUET_EVENT_ID)
    with pytest.raises(IdentityError):
        forbid_cross_namespace_join("csv.id_betfair", "api.fixture_id")
    # Same canonical namespace is allowed (event_id = fixture_id).
    forbid_cross_namespace_join(IdNamespace.PARQUET_EVENT_ID, IdNamespace.API_FIXTURE_ID)
    betfair = parse_typed_id(IdNamespace.CSV_ID_BETFAIR, "9568409")
    fixture = parse_typed_id(IdNamespace.API_FIXTURE_ID, "9568409")
    assert betfair != fixture
