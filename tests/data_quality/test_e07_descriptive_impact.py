from dataclasses import replace
from datetime import UTC, datetime, timedelta
from fractions import Fraction
from itertools import combinations
import random

import pytest

from futodds.science.descriptive_impact_qa import ImpactWindow, descriptive_impact

T0 = datetime(2026, 1, 1, tzinfo=UTC)
MINUTE = timedelta(minutes=1)


def windows(x, y):
    p = 10000
    output = []
    for i, (q, movement) in enumerate(zip(x, y, strict=True)):
        start, end = T0 + i * MINUTE, T0 + (i + 1) * MINUTE
        output.append(ImpactWindow("venue/market/runner/unit/tick", start, end, end,
                                   max(q, 0), max(-q, 0), p, p + movement, True))
        p += movement
    return tuple(output)


def test_pairwise_difference_oracle():
    rng = random.Random(240)
    for i in range(160):
        n = 3 + i % 12
        x = [-5, 5, *[rng.randint(-5, 5) for _ in range(n - 2)]]
        y = [rng.randint(-20, 20) for _ in range(n)]
        rows = windows(x, y)
        fit = descriptive_impact(rows, rows[-1].end)
        pairs = [(x[a]-x[b], y[a]-y[b]) for a,b in combinations(range(n), 2)]
        slope = Fraction(sum(a*b for a,b in pairs), sum(a*a for a,_ in pairs))
        assert fit.slope_ticks_per_unit == slope
        assert sum(b - slope*a - fit.intercept_ticks for a,b in zip(x, y, strict=True)) == 0
        assert fit.count == n


@pytest.mark.parametrize("slope", [-3, 0, 5])
def test_known_line_with_intercept(slope):
    x = [-20, 0, 1, 7]
    rows = windows(x, [2 + slope*a for a in x])
    fit = descriptive_impact(rows, rows[-1].end)
    assert fit.slope_ticks_per_unit == slope
    assert fit.intercept_ticks == 2


@pytest.mark.parametrize("changes", [
    {"series": "wrong"}, {"complete": False}, {"complete": 1},
    {"buy_units": True}, {"buy_units": 2**64}, {"sell_units": -1},
    {"close_ticks": float("inf")}, {"open_ticks": 10003},
    {"available_at": T0}, {"available_at": T0 + 5*MINUTE},
    {"available_at": T0.replace(tzinfo=None)},
    {"start": T0 + MINUTE}, {"start": T0 + 2*MINUTE + timedelta(seconds=1)},
])
def test_bad_row_rejected(changes):
    rows = windows([0, 1, 2], [0, 1, 2])
    with pytest.raises(ValueError):
        descriptive_impact((*rows[:-1], replace(rows[-1], **changes)), rows[-1].end)


def test_constant_flow_rejected_even_when_prices_move():
    rows = windows([1, 1, 1], [1, 2, 3])
    with pytest.raises(ValueError, match="lacks variation"):
        descriptive_impact(rows, rows[-1].end)


def test_future_window_excluded_by_cutoff():
    rows = windows([1, 2, 0, 3], [1, 2, 3, 8])
    cutoff = rows[-2].end
    with pytest.raises(ValueError):
        descriptive_impact(rows, cutoff)
    assert descriptive_impact(rows[:-1], cutoff).count == 3
