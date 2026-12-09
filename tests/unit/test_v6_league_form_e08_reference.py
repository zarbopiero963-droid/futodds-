"""E08 independent finite-sample and form-window references."""
from decimal import Decimal, localcontext
import math

import numpy as np
import pytest

from futodds.science.descriptive import sample_mean
from futodds.science.ratings import RatingError, rolling_form, time_decay_weighted_mean
from futodds.science.shrinkage import ShrinkageError, shrink_toward_prior


def _d(x):
    return Decimal.from_float(float(x))


@pytest.mark.parametrize("values", [
    [0, 3, 5], [math.nan, 1, math.inf, 2], [1e308, 1e308],
    [1e308, 1e308, -1e308, -1e308, 1e-100], [math.inf, math.nan],
])
@pytest.mark.hard
def test_league_sample_mean_decimal(values):
    clean = [x for x in values if math.isfinite(x)]
    actual = sample_mean(values)
    if not clean:
        assert math.isnan(actual)
        return
    with localcontext() as c:
        c.prec = 1000
        expected = float(sum(map(_d, clean)) / len(clean))
    assert actual == pytest.approx(expected, rel=2e-15, abs=0)


@pytest.mark.parametrize("observed,n,prior,k", [
    (7, 3, 2, 5), (math.nan, 0, 2, 5), (7, 3, math.nan, 0),
    (math.nan, 0, 2, 0), (1e308, 1e308, 1e308, 1e308),
    (1e308, 1e308, -1e308, 1e308), (1e308, 5e-324, 0, 1e308),
    (2e-305, 1e-100, 1e-305, 1e-100), (7, 5e-324, 2, 5e-324),
])
@pytest.mark.hard
def test_promotion_shrinkage_decimal(observed, n, prior, k):
    with localcontext() as c:
        c.prec = 1000
        if n == 0:
            expected = prior
        elif k == 0:
            expected = observed
        else:
            expected = float((_d(observed) * _d(n) + _d(prior) * _d(k)) / (_d(n) + _d(k)))
    actual = float(shrink_toward_prior(observed, n, prior, k))
    assert actual == pytest.approx(expected, rel=2e-15, abs=0)


def test_promotion_shrinkage_broadcast_and_invalid_weights():
    actual = shrink_toward_prior([[2], [1e308]], [0, 1e308], 1, 1e308)
    expected = [[1, 1.5], [1, 5e307]]
    np.testing.assert_allclose(actual, expected, rtol=2e-15, atol=0)
    for n, k in [(-1, 0), (1, math.inf), (math.nan, 1)]:
        with pytest.raises(ShrinkageError):
            shrink_toward_prior(1, n, 2, k)
    with pytest.raises(ShrinkageError):
        shrink_toward_prior(math.nan, 2, 1, 1)


def _half_life_oracle(values, ages, half_life):
    with localcontext() as c:
        c.prec = 65
        observed = [(v, t) for v, t in zip(values, ages) if math.isfinite(v) and math.isfinite(t)]
        base = min(t for _, t in observed)
        weights = [(_d(2).ln() * (_d(base) - _d(t)) / _d(half_life)).exp() for _, t in observed]
        return float(sum(_d(v) * w for (v, _), w in zip(observed, weights)) / sum(weights))


@pytest.mark.parametrize("values,ages,half_life", [
    ([2, 4, 8], [0, 1.5, 6], 1.5), ([math.nan, 3, 12], [0, 5, 15], 3),
    ([1, 2, 5], [4096, 4097, 4103], 1),
])
@pytest.mark.hard
def test_form_engine_and_weighted_form_decimal(values, ages, half_life):
    assert time_decay_weighted_mean(values, ages, half_life) == pytest.approx(
        _half_life_oracle(values, ages, half_life), rel=5e-15, abs=0)


@pytest.mark.parametrize("window,expected", [(3, 14.0), (5, 13.0), (10, 12.0)])
@pytest.mark.fast
def test_rolling_last_3_5_10_finite(window, expected):
    assert rolling_form([9, 10, 11, 12, 13, math.nan, 14, 15], window=window) == expected
    assert rolling_form([1e308, 1e308], window=window) == 1e308


@pytest.mark.parametrize("venue,expected", [("H", 5/3), ("A", 4.0)])
@pytest.mark.fast
def test_rolling_by_venue_preselected_smallest_ages(venue, expected):
    data = [("H", 4, 4), ("A", 2, 3), ("H", 1, 0), ("A", 7, 1), ("H", 3, 2), ("A", 1, 1)]
    subset = [(v, a) for side, v, a in data if side == venue]
    assert rolling_form([v for v, _ in subset], ages=[a for _, a in subset], window=2,
                        half_life=2) == pytest.approx(expected, rel=2e-15, abs=0)


def test_rolling_validates_before_filter_and_does_not_infer_venue():
    for values, ages, limit, half in [
        ([math.nan, 2], [-3, 1], 1, 1), ([math.nan], [math.nan], 1, 0),
        ([1, 2], [0, math.inf], 1, 1), ([[1, 2]], None, 1, None),
        ([1, 2], None, 1.5, None), ([1], [1, 2], 1, 1), ([1], None, True, None),
    ]:
        with pytest.raises(RatingError):
            rolling_form(values, ages=ages, window=limit, half_life=half)
    assert math.isnan(rolling_form([math.nan], ages=[math.nan], window=1, half_life=1))

@pytest.mark.parametrize("data", [
    [], [(None, [1.0, math.nan], [1.0, 0.0])],
    [(None, [1.0, 1e308], [1.0, -1e308])],
])
def test_real_qa_rejects_missing_or_nonfinite_evidence(data):
    from scripts.e08_league_form_real_qa import finite_max_error

    with pytest.raises(ValueError):
        finite_max_error(data)
