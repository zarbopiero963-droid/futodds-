from dataclasses import replace
from datetime import UTC, datetime, timedelta
from fractions import Fraction
from itertools import product
import random

import pytest

from futodds.science.execution_quote_qa import TradePrint, signed_execution_bounds, weighted_midpoint

ORIGIN = datetime(2026, 1, 1, tzinfo=UTC)
SECOND = timedelta(seconds=1)


def print_(i, size, side):
    event = ORIGIN + i * SECOND
    return TradePrint("fixture", str(i), event, event, size, side)


def flow(records, complete=True):
    return signed_execution_bounds(records, series="fixture", start=ORIGIN, end=ORIGIN + 10*SECOND,
                                   cutoff=ORIGIN + 11*SECOND, complete=complete)


def quote(bid, ask, b, a, **kwargs):
    values = dict(bid_ticks=bid, ask_ticks=ask, bid_units=b, ask_units=a,
                  observed_at=ORIGIN, available_at=ORIGIN, cutoff=ORIGIN + SECOND, max_age=SECOND)
    return weighted_midpoint(**(values | kwargs))


def test_exhaustive_missing_sign_oracle():
    rng = random.Random(233)
    for _ in range(120):
        sizes = [rng.randrange(1, 7) for _ in range(7)]
        sides = [rng.choice(("BUY", "SELL", "UNKNOWN")) for _ in sizes]
        rows = tuple(print_(i, size, side) for i, (size, side) in enumerate(zip(sizes, sides, strict=True)))
        outcomes = [
            Fraction(sum(size * sign for size, sign in zip(sizes, signs, strict=True)), sum(sizes))
            for signs in product(*[(-1, 1) if s == "UNKNOWN" else ((1,) if s == "BUY" else (-1,)) for s in sides])
        ]
        q = flow(rows)
        assert (q.lower, q.upper) == (min(outcomes), max(outcomes))
        assert q.total_units == sum(sizes)


@pytest.mark.parametrize("changes", [
    {"units": 0}, {"units": True}, {"event_key": "0"}, {"series": "another"},
    {"aggressor": "BACK"}, {"occurred_at": ORIGIN + 10*SECOND},
    {"available_at": ORIGIN - SECOND}, {"available_at": ORIGIN + 12*SECOND},
])
def test_bad_trade(changes):
    with pytest.raises(ValueError):
        flow((print_(0, 1, "BUY"), replace(print_(1, 1, "SELL"), **changes)))


def test_empty_does_not_mean_balanced_and_complete_must_be_attested():
    for rows, complete in [((), True), ((print_(0, 1, "BUY"),), False), ((print_(0, 1, "BUY"),), 1)]:
        with pytest.raises(ValueError):
            flow(rows, complete)


def test_integer_atom_weighted_mean_oracle():
    for bid, spread, a, b in product(range(4), range(6), range(1, 5), range(1, 4)):
        ask = bid + spread
        atoms = [bid] * a + [ask] * b
        expected = Fraction(sum(atoms), len(atoms))
        assert quote(bid, ask, b, a) == expected
        assert bid <= expected <= ask
        assert quote(bid, ask, a, b) + expected == bid + ask


@pytest.mark.parametrize("changes", [
    {"bid_ticks": 90}, {"bid_units": 0}, {"ask_units": True},
    {"available_at": ORIGIN + 2*SECOND}, {"available_at": ORIGIN - SECOND},
    {"max_age": timedelta(0)}, {"cutoff": ORIGIN.replace(tzinfo=None)},
])
def test_bad_quote(changes):
    args = dict(bid_ticks=12, ask_ticks=14, bid_units=3, ask_units=6,
                observed_at=ORIGIN, available_at=ORIGIN, cutoff=ORIGIN + SECOND, max_age=SECOND)
    with pytest.raises(ValueError):
        weighted_midpoint(**(args | changes))
