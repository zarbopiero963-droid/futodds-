"""FAST: distinct identifier namespaces (id_betfair vs event_id/fixture_id)."""
from __future__ import annotations

import pytest

from futodds.warehouse.identifiers import (
    ARCHIVE_ATLETICO_GO_FIXTURE_ID,
    ARCHIVE_ATLETICO_GO_ID_BETFAIR,
    BETFAIR_EVENT_ID,
    INTERNAL_FUTODDS_MATCH_ID,
    assert_dictionary_links_respect_namespaces,
    assert_legal_verified_exact_link,
    known_illegal_links,
    namespace_of,
    reject_cross_namespace_id_collision,
    same_namespace,
)


def test_archive_values_are_in_distinct_namespaces_and_are_not_equal():
    assert ARCHIVE_ATLETICO_GO_ID_BETFAIR == "34759166"
    assert ARCHIVE_ATLETICO_GO_FIXTURE_ID == "9568409"
    assert ARCHIVE_ATLETICO_GO_ID_BETFAIR != ARCHIVE_ATLETICO_GO_FIXTURE_ID
    rec = reject_cross_namespace_id_collision(
        id_betfair=ARCHIVE_ATLETICO_GO_ID_BETFAIR,
        event_id=int(ARCHIVE_ATLETICO_GO_FIXTURE_ID),
        fixture_id=ARCHIVE_ATLETICO_GO_FIXTURE_ID,
    )
    assert rec["event_id_equals_fixture_id"] is True
    assert rec["id_betfair_equals_event_id"] is False
    assert rec["id_betfair_namespace"] == BETFAIR_EVENT_ID
    assert rec["event_id_namespace"] == INTERNAL_FUTODDS_MATCH_ID


def test_parquet_event_id_shares_namespace_with_api_fixture_id_not_id_betfair():
    assert namespace_of("parquet.event_id") == INTERNAL_FUTODDS_MATCH_ID
    assert namespace_of("api.fixture_id") == INTERNAL_FUTODDS_MATCH_ID
    assert same_namespace("parquet.event_id", "api.data.fixture_id")
    assert namespace_of("csv.id_betfair") == BETFAIR_EVENT_ID
    assert same_namespace("csv.id_betfair", "api.data.id_betfair")
    assert not same_namespace("csv.id_betfair", "parquet.event_id")
    assert not same_namespace("csv.id_betfair", "api.fixture_id")


def test_illegal_cross_namespace_verified_exact_links_are_rejected():
    for left, right in known_illegal_links():
        with pytest.raises(ValueError, match="illegal"):
            assert_legal_verified_exact_link(left, right)
    assert assert_legal_verified_exact_link("parquet.event_id", "api.fixture_id") == INTERNAL_FUTODDS_MATCH_ID
    assert assert_legal_verified_exact_link("csv.id_betfair", "api.data.id_betfair") == BETFAIR_EVENT_ID


def test_numeric_coincidence_across_namespaces_is_still_rejected():
    # Even if some other match happened to reuse the same digits, namespaces stay distinct.
    with pytest.raises(ValueError, match="cross-namespace ID collision"):
        reject_cross_namespace_id_collision(id_betfair="9568409", event_id="9568409", fixture_id="9568409")


def test_recorded_links_helper_rejects_the_historical_bug():
    with pytest.raises(ValueError):
        assert_dictionary_links_respect_namespaces(
            [
                {
                    "csv_field": "id_betfair",
                    "parquet_field": "event_id",
                    "api_paths": ["data.event_id", "data.id_betfair"],
                    "class": "VERIFIED_EXACT",
                }
            ]
        )
    assert_dictionary_links_respect_namespaces(
        [
            {
                "csv_field": "id_betfair",
                "parquet_field": None,
                "api_paths": ["data.id_betfair", "data[].id_betfair"],
                "class": "VERIFIED_EXACT",
            },
            {
                "csv_field": None,
                "parquet_field": "event_id",
                "api_paths": ["data.fixture_id", "data[].fixture_id"],
                "class": "VERIFIED_EXACT",
            },
        ]
    )
