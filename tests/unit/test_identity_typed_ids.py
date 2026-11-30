"""FAST: typed IDs on top of PL-9 canonical namespaces (no second model)."""
from __future__ import annotations

import pytest

from futodds.identity import (
    ARCHIVE_ATLETICO_GO_FIXTURE_ID,
    ARCHIVE_ATLETICO_GO_ID_BETFAIR,
    BETFAIR_EVENT_ID,
    FORBIDDEN_CROSS_NAMESPACE_JOINS,
    ID_NAMESPACE_API_FIXTURE_ID,
    ID_NAMESPACE_CSV_ID_BETFAIR,
    ID_NAMESPACE_PARQUET_EVENT_ID,
    INTERNAL_FUTODDS_MATCH_ID,
    IdentityError,
    TypedId,
    assert_same_namespace,
    canonical_namespace,
    forbid_cross_namespace_join,
    parse_typed_id,
)
from futodds.warehouse.identifiers import namespace_of, same_namespace


def test_archive_ids_respect_pl9_canonical_namespaces():
    # 2025-09-26 Atletico GO vs America MG: event_id == fixture_id == 9568409,
    # id_betfair == 34759166. These are the PL-9 archive values.
    betfair = parse_typed_id(ID_NAMESPACE_CSV_ID_BETFAIR, ARCHIVE_ATLETICO_GO_ID_BETFAIR)
    fixture = parse_typed_id(ID_NAMESPACE_API_FIXTURE_ID, ARCHIVE_ATLETICO_GO_FIXTURE_ID)
    event = parse_typed_id(ID_NAMESPACE_PARQUET_EVENT_ID, ARCHIVE_ATLETICO_GO_FIXTURE_ID)
    assert betfair.value == "34759166"
    assert fixture.value == event.value == "9568409"
    assert betfair != fixture
    assert betfair != event
    # Same canonical namespace and value: parquet.event_id == api.fixture_id.
    assert event == fixture
    assert_same_namespace(event, fixture)
    with pytest.raises(IdentityError, match="Distinct namespaces"):
        assert_same_namespace(betfair, fixture)
    with pytest.raises(IdentityError, match="Distinct namespaces"):
        assert_same_namespace(betfair, event)
    assert canonical_namespace(ID_NAMESPACE_PARQUET_EVENT_ID) == INTERNAL_FUTODDS_MATCH_ID
    assert canonical_namespace(ID_NAMESPACE_API_FIXTURE_ID) == INTERNAL_FUTODDS_MATCH_ID
    assert canonical_namespace(ID_NAMESPACE_CSV_ID_BETFAIR) == BETFAIR_EVENT_ID
    assert namespace_of("parquet.event_id") == INTERNAL_FUTODDS_MATCH_ID
    assert same_namespace("parquet.event_id", "api.fixture_id")
    assert not same_namespace("csv.id_betfair", "parquet.event_id")


def test_same_numeric_string_is_not_equal_across_canonical_namespaces():
    a = TypedId(ID_NAMESPACE_CSV_ID_BETFAIR, "9568409")
    b = TypedId(ID_NAMESPACE_PARQUET_EVENT_ID, "9568409")
    c = TypedId(ID_NAMESPACE_API_FIXTURE_ID, "9568409")
    assert a != b and a != c
    assert b == c  # same canonical namespace
    assert hash(a) != hash(b)
    assert hash(b) == hash(c)


def test_same_namespace_equality():
    a = parse_typed_id("csv.id_betfair", "34759166")
    b = parse_typed_id(ID_NAMESPACE_CSV_ID_BETFAIR, 34759166)
    assert a == b
    assert_same_namespace(a, b)


def test_forbidden_join_pairs_use_canonical_namespaces():
    assert len(FORBIDDEN_CROSS_NAMESPACE_JOINS) >= 3
    for left, right in FORBIDDEN_CROSS_NAMESPACE_JOINS:
        with pytest.raises(IdentityError, match="forbidden cross-namespace join"):
            forbid_cross_namespace_join(left, right)
    # Same field, and parquet.event_id <-> api.fixture_id, are allowed.
    forbid_cross_namespace_join(ID_NAMESPACE_CSV_ID_BETFAIR, ID_NAMESPACE_CSV_ID_BETFAIR)
    forbid_cross_namespace_join(ID_NAMESPACE_PARQUET_EVENT_ID, ID_NAMESPACE_API_FIXTURE_ID)
    pair = {ID_NAMESPACE_PARQUET_EVENT_ID, ID_NAMESPACE_API_FIXTURE_ID}
    assert all(set(p) != pair for p in FORBIDDEN_CROSS_NAMESPACE_JOINS)


def test_empty_or_none_rejected():
    with pytest.raises(IdentityError):
        TypedId(ID_NAMESPACE_CSV_ID_BETFAIR, "  ")
    with pytest.raises(IdentityError):
        parse_typed_id(ID_NAMESPACE_PARQUET_EVENT_ID, None)
