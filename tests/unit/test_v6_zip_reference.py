"""Independent decimal oracle for the structural-zero Poisson mixture."""
from decimal import Decimal, localcontext
import math

import numpy as np
import pytest

from futodds.science.distributions import DistributionError, zero_inflated_poisson_pmf

pytestmark = pytest.mark.fast


def _reference(rate, weight, limit):
    with localcontext() as ctx:
        ctx.prec = 80
        lam, pi = (Decimal(float(x)) for x in (rate, weight))
        # Construct the non-structural branch by adjacent-mass recurrence;
        # no production PMF, log-gamma, or normalisation of the finite grid.
        cell = (1 - pi) * (-lam).exp()
        masses = [pi + cell]
        for k in range(1, limit + 1):
            cell = cell * lam / k
            masses.append(cell)
        return np.array([float(cell) for cell in masses])


@pytest.mark.parametrize("rate,weight,limit", [
    (0, 0, 8), (0, 0.63, 8), (1.7, 0, 30), (1.7, 1, 30),
    (1e-14, 0.21, 12), (2.1, 0.46, 35), (70, 0.19, 150),
    (3, np.nextafter(1.0, 0.0), 24),
])
def test_zip_decimal_cells(rate, weight, limit):
    want = _reference(rate, weight, limit)
    got = zero_inflated_poisson_pmf(np.arange(limit + 1), rate, weight)
    np.testing.assert_allclose(got, want, rtol=5e-13, atol=0)
    assert np.all((0 <= got) & (got <= 1))


def test_zip_broadcast_and_moments():
    weights = np.array([0.0, 0.35, 0.9])
    rates = np.array([0.0, 2.3, 10.0, 15.0])[:, None]
    counts = np.arange(128)
    pmf = zero_inflated_poisson_pmf(counts[:, None, None], rates, weights)
    np.testing.assert_allclose(pmf.sum(axis=0), 1.0, rtol=0, atol=3e-14)
    expected_mean = (1 - weights) * rates
    expected_var = expected_mean * (1 + weights * rates)
    mean = (counts[:, None, None] * pmf).sum(axis=0)
    variance = (((counts[:, None, None] - mean) ** 2) * pmf).sum(axis=0)
    np.testing.assert_allclose(mean, expected_mean, rtol=5e-14, atol=4e-15)
    np.testing.assert_allclose(variance, expected_var, rtol=5e-14, atol=4e-14)
    assert (np.diff(pmf[0], axis=1) >= 0).all()
    assert math.isclose(float(pmf[0, 1, 1]), _reference(2.3, 0.35, 0)[0])


@pytest.mark.parametrize("count,rate,weight", [
    (-1, 2, 0.3), (0.25, 2, 0.3), (1e-13, 2, 0.3), (0, -1, 0.3),
    (0, 2, -0.01), (0, 2, 1.01), (0, 2, float("inf")), (0, 2, -float("inf")),
])
def test_zip_refuses_invalid_finite_domain_and_infinite_weights(count, rate, weight):
    with pytest.raises(DistributionError):
        zero_inflated_poisson_pmf(count, rate, weight)


def test_zip_missing_values_are_not_silently_counted_as_zero():
    got = zero_inflated_poisson_pmf([0, np.nan, 0, 1], [1, 1, np.nan, 1],
                                   [0.2, 0.2, 0.2, np.nan])
    assert np.isfinite(got[0])
    assert np.isnan(got[1:]).all()
