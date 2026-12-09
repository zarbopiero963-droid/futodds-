"""Synthetic HARD witnesses of documented rolling-window tie and denominator rules."""
import math
from fractions import Fraction

import pytest

from futodds.science.ratings import rolling_form


def _dyadic_mean(selected):
    # Ages are relative integer offsets; selected rows are listed by hand.
    weights = [Fraction(1, 2)**age for _, age in selected]
    return float(sum(value*weight for (value, _), weight in zip(selected, weights, strict=True))
                 / sum(weights))


@pytest.mark.hard
@pytest.mark.parametrize("window", [3, 5, 10])
def test_e08_52_54_aged_windows_stable_cutoff_and_finite_pair_mask(window):
    recent = [(i+1, i) for i in range(window-1)]
    first, second = (73, window-1), (-91, window-1)
    old = (100_000, window+10)
    excluded = (math.nan, 0)
    # Both tied records have the exact cut-off age. The first occurrence wins.
    for tie in ((first, second), (second, first)):
        stream = [old, excluded, tie[0], *reversed(recent), tie[1]]
        actual = rolling_form([value for value, _ in stream],
                              ages=[4096+age for _, age in stream],
                              window=window, half_life=1)
        assert actual == pytest.approx(_dyadic_mean([*recent, tie[0]]), rel=5e-15, abs=0)
    assert _dyadic_mean([*recent, first]) != _dyadic_mean([*recent, second])


@pytest.mark.hard
@pytest.mark.parametrize("venue,expected", [("H", Fraction(44, 5)), ("A", Fraction(28, 5))])
def test_e08_55_56_prefiltered_venue_keeps_first_tied_row(venue, expected):
    # Team/venue selection is a caller obligation. Other-venue recent records
    # never reach rolling_form. Future causality is not inferred by this test.
    observations = [("H", 12, 0), ("A", 8, 0), ("A", -4, 2), ("H", -4, 2),
                    ("H", 42, 2), ("A", 54, 2), ("A", 101, 3), ("H", math.nan, 0)]
    rows = [(value, age) for side, value, age in observations if side == venue]
    actual = rolling_form([v for v, _ in rows], ages=[4096+a for _, a in rows],
                          window=2, half_life=1)
    assert actual == pytest.approx(float(expected), rel=5e-15, abs=0)
