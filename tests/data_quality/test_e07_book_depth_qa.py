from dataclasses import replace
from fractions import Fraction
from random import Random

import pytest

from futodds.science.book_depth_qa import (
    BookSnapshot, multilevel_order_flow, visible_book_geometry, visible_depth_profile,
)

BASE = BookSnapshot("fixture-market-unit", 30, ((98, 3), (96, 7)), ((101, 2), (104, 8)))


@pytest.mark.hard
def test_geometric_identities_and_prefix_oracles():
    rng = Random(107235)
    for _ in range(90):
        bids = tuple(zip(sorted(rng.sample(range(1, 50), 6), reverse=True),
                         (rng.randint(1, 19) for _ in range(6))))
        asks = tuple(zip(sorted(rng.sample(range(52, 97), 7)),
                         (rng.randint(1, 19) for _ in range(7))))
        book = replace(BASE, bids=bids, asks=asks)
        midpoint, spread = visible_book_geometry(book)
        endpoints = midpoint - Fraction(spread, 2), midpoint + Fraction(spread, 2)
        assert endpoints == (max(p for p, _ in bids), min(p for p, _ in asks))
        for side, profile in zip((bids, asks), visible_depth_profile(book)):
            assert tuple(q2 - q1 for q1, q2 in zip((0, *profile), profile)) == tuple(q for _, q in side)


@pytest.mark.hard
def test_order_flow_against_exhaustive_rank_table():
    # Hand-derived truth table: ask contribution has opposite sign to bid.
    for bid_change in (-1, 0, 1):
        for ask_change in (-1, 0, 1):
            later = BookSnapshot(BASE.book_key, 31,
                                 ((98 + bid_change, 5), (96 + bid_change, 11)),
                                 ((101 + ask_change, 4), (104 + ask_change, 13)))
            bid_lookup = {-1: (-3, -7), 0: (2, 4), 1: (5, 11)}
            ask_lookup = {-1: (-4, -13), 0: (-2, -5), 1: (2, 8)}
            oracle = tuple(b + a for b, a in zip(bid_lookup[bid_change], ask_lookup[ask_change]))
            assert multilevel_order_flow(BASE, later, levels=2) == oracle


@pytest.mark.parametrize("changes", [
    {"bids": ()}, {"asks": ((98, 2),)}, {"bids": ((98, 1), (98, 2))},
    {"bids": ((96, 1), (98, 2))}, {"asks": ((101, 0),)}, {"asks": ((101.0, 2),)},
    {"event_sequence": True}, {"book_key": "  "},
])
def test_bad_books_are_not_repaired(changes):
    with pytest.raises(ValueError):
        replace(BASE, **changes)


@pytest.mark.parametrize(("changes", "levels"), [
    ({"event_sequence": 32}, 2), ({"event_sequence": 30}, 1),
    ({"book_key": "another"}, 1), ({}, 3), ({}, True),
])
def test_flow_refuses_gaps_and_unobserved_ranks(changes, levels):
    later = replace(replace(BASE, event_sequence=31), **changes)
    with pytest.raises(ValueError):
        multilevel_order_flow(BASE, later, levels=levels)


@pytest.mark.hard
def test_mixed_rank_movements_and_new_best_level():
    mixed = BookSnapshot(BASE.book_key, 31, ((99, 2), (95, 11)), ((100, 4), (106, 13)))
    assert multilevel_order_flow(BASE, mixed, levels=2) == (-2, 1)
    inserted = BookSnapshot(BASE.book_key, 31, ((99, 5), (98, 3), (96, 7)), BASE.asks)
    assert multilevel_order_flow(BASE, inserted, levels=2) == (5, 3)
