"""Independent Decimal oracle for cause-specific subnormal cumulative incidence."""
import math
from decimal import Decimal, localcontext

import numpy as np
import pytest

from futodds.science.survival import competing_risks_cif

_Q = math.ulp(0.0)


def _decimal_reference(time, rates):
    with localcontext() as ctx:
        # Distinguishes exact binary64 midpoint from the negative correction
        # of size ~1e-648, even at the smallest subnormal exposure.
        ctx.prec = 1200
        hazards = [Decimal.from_float(value) for value in rates]
        total = sum(hazards)
        event = 1 - (-total * Decimal.from_float(time)).exp()
        return [float(hazard / total * event) if total else 0. for hazard in hazards]


@pytest.mark.hard
@pytest.mark.parametrize(('time', 'rates'), [
    (.5625, [_Q, _Q, 0.]),
    (.5, [_Q, 3 * _Q, 5 * _Q, 7 * _Q, 0.]),
    (1., [0., _Q, 2 * _Q, 3 * _Q]),
    (_Q, [0., .5, 1.5, 2.5, 3.5]),
    (0., [_Q, _Q, 0.]),
    (1., [0., 0.]),
    (math.nextafter(1., math.inf), [_Q, 3 * _Q, 0.]),
    (math.nextafter(1., 0.), [_Q, 3 * _Q, 0.]),
])
def test_cif_subnormal_matches_decimal_with_exact_zero_distinction(time, rates):
    got = competing_risks_cif(time, rates)
    assert got['cif'].shape == (len(rates),)
    assert got['cif'].tolist() == _decimal_reference(time, rates)
    assert got['event_cdf'].shape == got['survival'].shape == ()


@pytest.mark.hard
def test_cif_subnormal_vector_and_missing_preserve_shape_and_special_values():
    rates = [_Q, 3 * _Q, 0.]
    times = np.array([[.5625, .5], [0., np.nan]])
    got = competing_risks_cif(times, rates)
    assert got['cif'].shape == (3, 2, 2)
    for index in [(0, 0), (0, 1), (1, 0)]:
        assert got['cif'][(slice(None),) + index].tolist() == _decimal_reference(
            times[index], rates,
        )
    assert np.isnan(got['cif'][:, 1, 1]).all()
    assert math.isnan(got['event_cdf'][1, 1])
    assert math.isnan(got['survival'][1, 1])
    assert got['survival'][1, 0] == 1.


@pytest.mark.fast
def test_cif_ordinary_rates_match_decimal():
    got = competing_risks_cif(2., [.5, 2., 0.])
    np.testing.assert_allclose(got['cif'], _decimal_reference(2., [.5, 2., 0.]),
                               atol=0, rtol=2e-15)
    assert got['cif'][2] == 0.
