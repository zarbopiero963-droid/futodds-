from dataclasses import replace
from datetime import UTC, datetime, timedelta
from fractions import Fraction
import random

import pytest

from futodds.science.quote_coverage_qa import QuoteInterval, quote_coverage

T0 = datetime(2026, 1, 1, tzinfo=UTC)
US = timedelta(microseconds=1)


def t(i):
    return T0 + i * US


def row(a, b, spread, bid_units, ask_units):
    return QuoteInterval("fixture", t(a), t(b), t(b), 10, 10 + spread, bid_units, ask_units)


def score(rows, end=20):
    return quote_coverage(rows, series="fixture", start=t(0), end=t(end), cutoff=t(end),
                          max_spread_ticks=2, min_side_units=3)


def test_separate_microsecond_grid_oracle():
    rng = random.Random(239)
    for _ in range(150):
        records = []
        end = 0
        while end < 60:
            begin = end + rng.randrange(3)
            if begin >= 60:
                break
            end = min(60, begin + rng.randrange(1, 7))
            records.append(row(begin, end, rng.randrange(5), rng.randrange(6), rng.randrange(6)))
        counts = dict(good=0, unknown=0, bad=0)
        for i in range(60):
            hits = [q for q in records if q.start <= t(i) < q.end]
            if not hits:
                counts["unknown"] += 1
            else:
                q = hits[0]
                counts["good" if q.ask_ticks <= 12 and q.bid_units >= 3 and q.ask_units >= 3 else "bad"] += 1
        result = score(tuple(records), end=60)
        assert result.covered_share == 1 - Fraction(counts["unknown"], 60)
        assert result.qualifying_lower == Fraction(counts["good"], 60)
        assert result.qualifying_upper == 1 - Fraction(counts["bad"], 60)


def test_missing_is_unknown_and_thresholds_inclusive():
    no_data = score(())
    assert (no_data.covered_share, no_data.qualifying_lower, no_data.qualifying_upper) == (0, 0, 1)
    mixed = score((row(1, 5, 2, 3, 3), row(7, 11, 0, 4, 2)))
    assert mixed.covered_share == Fraction(2, 5)
    assert mixed.qualifying_lower == Fraction(1, 5)
    assert mixed.qualifying_upper == Fraction(4, 5)


@pytest.mark.parametrize("changes", [
    {"series": "wrong"}, {"bid_ticks": 99}, {"ask_ticks": -1}, {"bid_units": True},
    {"ask_units": 2**64}, {"start": t(4)}, {"end": t(21)},
    {"available_at": t(4)}, {"available_at": t(21)}, {"available_at": t(7).replace(tzinfo=None)},
])
def test_bad_row_rejected(changes):
    rows = (row(0, 5, 1, 3, 3), row(5, 10, 1, 3, 3))
    with pytest.raises(ValueError):
        score((rows[0], replace(rows[1], **changes)))
