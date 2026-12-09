"""ID1 Poisson PMF: independent high-precision reference and binary64 limits."""

import math
from decimal import Decimal, localcontext

import numpy as np
import pytest

from futodds.science.distributions import DistributionError, poisson_pmf


_TERMS = (
    (1, 12, 1), (-1, 360, 3), (1, 1260, 5), (-1, 1680, 7),
    (1, 1188, 9), (-691, 360360, 11), (1, 156, 13), (-3617, 122400, 15),
)
_TWO_PI = Decimal(
    "6.28318530717958647692528676655900576839433879875021"
    "1641949889184615632812572417997256069650684234136"
)


def _decimal_mass(k, rate):
    with localcontext() as ctx:
        ctx.prec = 98
        lam = Decimal.from_float(rate)
        n = Decimal(k)
        if k <= 1000:
            log_factorial = Decimal(math.factorial(k)).ln()
        else:
            # At the smallest large-reference n (>=1e5), the first omitted
            # Stirling term is <1e-82, before conservative rounding tolerance.
            assert k >= 10**5
            log_factorial = ((n + Decimal("0.5")) * n.ln() - n + _TWO_PI.ln() / 2
                             + sum(Decimal(a) / (Decimal(b) * n**power)
                                   for a, b, power in _TERMS))
        return float((n * lam.ln() - lam - log_factorial).exp())


@pytest.mark.fast
def test_e08_1_poisson_vectorized_cutover_matches_exact_factorials():
    counts = np.asarray([[0], [1], [15], [16], [17], [30]], dtype=float)
    rates = np.asarray([0.01, 15.0, 16.0, 41.0], dtype=float)
    expected = [[_decimal_mass(int(k), float(lam)) for lam in rates] for [k] in counts]
    np.testing.assert_allclose(poisson_pmf(counts, rates), expected, rtol=4e-13, atol=0.0)


@pytest.mark.hard
@pytest.mark.parametrize(("k", "lam"), [
    (10**6, 1e6), (10**9, 1e9), (10**12, 1e12), (10**16, 1e16),
    (10**6 - 1000, 1e6), (10**6 + 1000, 1e6),
    (10**12 - 10**6, 1e12), (10**12 + 10**6, 1e12),
    (10**16 - 10**8, 1e16), (10**16 + 10**8, 1e16),
    (10**16, math.nextafter(1e16, math.inf)),
    (16, float(np.nextafter(16.0 / 0.6, math.inf))),
    (16, float(np.nextafter(16.0 / 0.6, 0.0))),
    (1000, 450.0), (1000, 2600.0), (1000, 500.0),
])
def test_e08_1_poisson_matches_decimal_direct_log_mass(k, lam):
    want = _decimal_mass(k, lam)
    assert poisson_pmf(k, lam) == pytest.approx(want, rel=4e-13, abs=0)


@pytest.mark.hard
def test_e08_1_poisson_binary64_limit_and_zero_nan_validation():
    largest = np.finfo(float).max
    smallest = math.ulp(0.0)
    # Stirling correction at this count is subnormal and immaterial.
    expected_mode = (1.0 / math.sqrt(largest)) / math.sqrt(math.tau)
    assert poisson_pmf(largest, largest) == pytest.approx(expected_mode, rel=4e-13, abs=0)
    assert poisson_pmf(largest, math.nextafter(largest, 0.0)) == 0.0
    assert poisson_pmf(largest, smallest) == 0.0
    assert poisson_pmf(16, largest) == 0.0
    assert poisson_pmf([0, 1, 2], 0).tolist() == [1, 0, 0]
    assert np.isnan(poisson_pmf(1, np.nan))
    for k, lam in [(-1, 2), (0.25, 2), (np.inf, 2), (2, -1), (2, np.inf)]:
        with pytest.raises(DistributionError):
            poisson_pmf(k, lam)
