"""Independent direct Poisson convolution; does not call SciPy for the oracle."""
from decimal import Decimal, localcontext

import numpy as np
import pytest

from futodds.science.distributions import skellam_pmf


def _poisson_weights(rate, limit):
    lam = Decimal(rate)
    out = [(-lam).exp()]
    for k in range(1, limit + 1):
        out.append(out[-1] * lam / k)
    return out


def _convolution_grid(rate1, rate2, keys, limit):
    with localcontext() as ctx:
        ctx.prec = 100
        x, y = _poisson_weights(rate1, limit), _poisson_weights(rate2, limit)
        omitted = abs(1-sum(x)) + abs(1-sum(y))
        assert omitted < Decimal("1e-55")
        matches = [sum(x[j+k]*y[j] for j in range(max(0, -k), min(limit, limit-k)+1)) for k in keys]
        return np.array([float(m) for m in matches])


@pytest.mark.hard
@pytest.mark.parametrize("a,b,ks,limit", [
    ("0", "0", [-2, 0, 3], 12),
    ("0", "2.5", [-5, -2, 0, 2], 100),
    ("5", "0", [-5, 0, 2, 3], 100),
    ("1.5", "2", [-12, -1, 0, 2, 12], 100),
    ("1000", "1000", [-150, -20, 0, 20, 150], 2000),
    ("900", "100", [550, 750, 799, 800, 801, 850, 1050], 2000),
    ("100", "900", [-1050, -850, -800, -750, -550], 2000),
    ("0.1", "60", [-100, -61, -60, -55, 1, 9], 400),
])
def test_skellam_high_precision_convolution(a, b, ks, limit):
    reference = _convolution_grid(a, b, ks, limit)
    actual = skellam_pmf(ks, float(a), float(b))
    np.testing.assert_allclose(actual, reference, rtol=2e-10, atol=1e-45)
    np.testing.assert_allclose(actual, skellam_pmf(-np.array(ks), float(b), float(a)),
                               rtol=2e-10, atol=1e-45)


@pytest.mark.hard
def test_skellam_large_grid_mass_mean_variance():
    ks = np.arange(500, 1101)
    p = skellam_pmf(ks, 900, 100)
    assert np.sum(p) == pytest.approx(1, abs=1e-12)
    assert np.sum(ks*p) == pytest.approx(800, abs=1e-9)
    assert np.sum((ks-800)**2*p) == pytest.approx(1000, abs=2e-7)


@pytest.mark.fast
def test_skellam_fraction_and_missing_rates_are_not_snapped_or_imputed():
    assert not np.isfinite(skellam_pmf(10000.05, 12000, 2000))
    assert np.isnan(skellam_pmf(0, np.nan, 0))


@pytest.mark.hard
def test_skellam_representable_tiny_tail_has_relative_agreement():
    expected = _convolution_grid("0.1", "60", [9], 400)[0]
    actual = float(skellam_pmf(9, 0.1, 60))
    assert 0 < expected < 1e-40
    assert actual > 0
    assert actual == pytest.approx(expected, rel=2e-10, abs=0)
