import pytest

from futodds.warehouse.source_boundaries import (
    require_prematch_same_fixture_candidate,
    shared_identifier_namespace,
)


def test_demonstrated_namespace_is_not_generic_event_id():
    assert shared_identifier_namespace(("CSV", "id_betfair"), ("API_PREMIUM", "id_betfair")) == "betfair_event_id"
    assert shared_identifier_namespace(("PARQUET", "event_id"), ("API_PREMIUM", "fixture_id")) == "internal_futodds_match_id"
    assert shared_identifier_namespace(("CSV", "id_betfair"), ("PARQUET", "event_id")) is None
    assert shared_identifier_namespace(("PARQUET", "event_id"), ("API_PREMIUM", "event_id")) is None
    assert shared_identifier_namespace(("CSV", "fixture_id"), ("API_PREMIUM", "fixture_id")) is None


@pytest.mark.parametrize("source,field", [
    ("CSV", "unknown"), ("CSV", "corners_home"), ("CSV", "home_goals"), ("CSV", "away_goals"), ("CSV", "ht_score"),
    ("PARQUET", "scores"), ("PARQUET", "home_name"),
    ("API_PREMIUM", "home_goals"), ("TOKEN", "home_goals"),
])
def test_unqualified_sources_and_outcomes_are_not_prematch_inputs(source, field):
    with pytest.raises(ValueError, match="PRE-MATCH"):
        require_prematch_same_fixture_candidate(source, field)


def test_csv_candidate_does_not_assert_availability():
    assert require_prematch_same_fixture_candidate("CSV", "id_betfair") is None
