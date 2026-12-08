from dataclasses import replace
from datetime import UTC, datetime, timedelta
from fractions import Fraction
import random

import pytest

from futodds.science.volume_deviation_qa import VolumeWindow, volume_deviation

ORIGIN = datetime(2026, 1, 1, tzinfo=UTC)
MINUTE = timedelta(minutes=1)


def windows(values):
    return tuple(
        VolumeWindow("fixture/selection/venue/unit", ORIGIN + i * MINUTE,
                     ORIGIN + (i + 1) * MINUTE, ORIGIN + (i + 1) * MINUTE, n, True)
        for i, n in enumerate(values)
    )


def test_counting_oracle_with_ties():
    rng = random.Random(234)
    for i in range(200):
        nums = [rng.randrange(10) for _ in range(5 + i % 12)]
        current = rng.randrange(12)
        periods = windows([*nums, current])
        result = volume_deviation(periods[:-1], periods[-1], periods[-1].end)
        below = sum(x < current for x in nums)
        assert result.reference_count == len(nums)
        assert result.inclusive_upper_tail == 1 - Fraction(below, len(nums))


@pytest.mark.parametrize(("current", "expected"), [(0, 1), (7, 1), (100, 0)])
def test_constant_reference_includes_ties(current, expected):
    periods = windows([7] * 5 + [current])
    result = volume_deviation(periods[:-1], periods[-1], periods[-1].end)
    assert result.inclusive_upper_tail == expected


@pytest.mark.parametrize("bad", [
    {"series": "different"}, {"complete": False}, {"complete": 1},
    {"matched_units": True}, {"matched_units": -1}, {"matched_units": 2**64},
    {"matched_units": 1.0}, {"available_at": ORIGIN},
    {"available_at": ORIGIN + 7 * MINUTE}, {"available_at": ORIGIN.replace(tzinfo=None)},
    {"start": ORIGIN + 4 * MINUTE}, {"start": ORIGIN + 5 * MINUTE + timedelta(seconds=1)},
])
def test_invalid_current_rejected(bad):
    periods = windows([7] * 6)
    with pytest.raises(ValueError):
        volume_deviation(periods[:-1], replace(periods[-1], **bad), periods[-1].end)


def test_incomplete_or_reordered_baseline_rejected():
    periods = windows([7] * 6)
    reference = periods[:-1]
    for bad in (reference[::-1], (*reference[:2], replace(reference[2], complete=False), *reference[3:]),
                reference[1:], (*reference[:2], reference[1], *reference[3:])):
        with pytest.raises(ValueError):
            volume_deviation(bad, periods[-1], periods[-1].end)


def test_reference_does_not_include_current_and_is_scale_invariant():
    values = [5, 6, 8, 10, 11, 9]
    for factor in (1, 100):
        periods = windows([x * factor for x in values])
        result = volume_deviation(periods[:-1], periods[-1], periods[-1].end)
        assert result.inclusive_upper_tail == Fraction(2, 5)
