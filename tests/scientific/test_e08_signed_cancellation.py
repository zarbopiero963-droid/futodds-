from decimal import Decimal, localcontext
from itertools import permutations
import math
import sys

import numpy as np
import pytest

from futodds.science.descriptive import sample_mean
from futodds.science.ratings import RatingError, rolling_form
from futodds.science.shrinkage import ShrinkageError, shrink_toward_prior


def _mean_reference(x):
    with localcontext() as ctx:
        ctx.prec = 2000
        terms = [Decimal.from_float(float(v)) for v in x if math.isfinite(v)]
        return float(sum(terms) / len(terms))


def _shrink_reference(x, n, prior, strength):
    with localcontext() as ctx:
        ctx.prec = 2000
        a, b, c, d = (Decimal.from_float(float(v)) for v in (x, n, prior, strength))
        return float((a * b + c * d) / (b + d))


@pytest.mark.fast
@pytest.mark.hard
def test_e08_id48_mean_cancellation_does_not_depend_on_order():
    for x in permutations([1e16, 1.0, -1e16]):
        assert sample_mean(x) == _mean_reference(x) == 1.0 / 3


@pytest.mark.hard
def test_e08_id48_mean_extremes_and_nonfinite_filter():
    high = sys.float_info.max
    tiny = math.nextafter(0.0, 1.0)
    for x in ([high, high, -high], [high, high], [-high, -high],
              [high, tiny, 2 * tiny, -high], [1e16, math.nan, 1.0, math.inf, -1e16],
              [high, -high] * 1000 + [987.0]):
        assert sample_mean(x) == _mean_reference(x)
    assert math.isnan(sample_mean([]))
    assert math.isnan(sample_mean([math.nan, math.inf, -math.inf]))


@pytest.mark.fast
@pytest.mark.hard
@pytest.mark.parametrize('window', [3, 5, 10])
def test_e08_ids52_to56_rolling_mean_propagates_stable_selection(window):
    finite = [1e16] + [1.0] * (window - 2) + [-1e16]
    values = [999.0, math.inf] + finite + [math.nan]
    assert rolling_form(values, window=window) == _mean_reference(finite)
    with pytest.raises(RatingError):
        rolling_form(values, window=0)


@pytest.mark.fast
@pytest.mark.hard
def test_e08_id49_shrink_preserves_the_product_residual():
    e = math.ulp(1.0)
    args = (1 + e, 1 + e, -1.0, 1 + 2 * e)
    expected = _shrink_reference(*args)
    assert expected > 0.0
    assert float(shrink_toward_prior(*args)) == expected
    assert float(shrink_toward_prior(-args[0], args[1], -args[2], args[3])) == -expected


@pytest.mark.hard
def test_e08_id49_broadcast_extremes_inactive_values_and_invalid_weights():
    e, high = math.ulp(1.0), sys.float_info.max
    tiny = math.nextafter(0.0, 1.0)
    cases = [(1 + e, 1 + e, -1.0, 1 + 2 * e), (high, high, high, high),
             (high, high, -high, high), (tiny, 3 * tiny, 0.0, tiny),
             (9.0, 2.0, 3.0, 1.0)]
    xs, ns, ps, ks = map(np.array, zip(*cases))
    np.testing.assert_array_equal(shrink_toward_prior(xs, ns, ps, ks),
                                  [_shrink_reference(*case) for case in cases])
    np.testing.assert_array_equal(shrink_toward_prior(
        [math.nan, 7.0, math.nan], [0.0, 2.0, 0.0], [3.0, math.nan, 9.0], [2.0, 0.0, 0.0]),
        [3.0, 7.0, 9.0])
    for n in (-1.0, math.inf, math.nan):
        with pytest.raises(ShrinkageError):
            shrink_toward_prior(1.0, n, 2.0, 1.0)
