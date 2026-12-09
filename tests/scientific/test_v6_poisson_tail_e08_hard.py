"""ID 2: resolve real positive upper tails below rounding error near one."""
import math

import mpmath as mp
import numpy as np
import pytest

from futodds.science.distributions import independent_poisson_score_matrix


def upper_tail_series(rate, cap):
    # Sum from the first excluded mass; no incomplete gamma or subtraction
    # from one. The remainder beyond 256 terms is geometrically negligible
    # for the rates and cutoffs selected here.
    rate = mp.mpf(rate)
    term = mp.exp(-rate) * rate ** (cap + 1) / mp.factorial(cap + 1)
    total = term
    for j in range(cap + 2, cap + 258):
        term *= rate / j
        total += term
    return total


@pytest.mark.hard
@pytest.mark.parametrize("home,away,cap", [
    (0.0, 0.0, 0),
    (0.0, 1e-20, 0),
    (1e-310, 5e-324, 0),
    (0.01, 0.0, 10),
    (0.25, 0.125, 31),
    (0.7, 0.35, 30),
    (1.0, 1.0, 20),
    (10.0, 6.0, 100),
    (2.5, 1.25, 4),
])
def test_e08_2_tail_mass_against_upper_mass_series(home, away, cap):
    with mp.workdps(90):
        h, a = upper_tail_series(home, cap), upper_tail_series(away, cap)
        expected = float(h + a - h * a)
    matrix, tail = independent_poisson_score_matrix(home, away, cap, renormalize=False)
    conditional, conditional_tail = independent_poisson_score_matrix(home, away, cap)
    transposed, reversed_tail = independent_poisson_score_matrix(away, home, cap, renormalize=False)
    assert 0.0 <= tail <= 1.0
    if expected:
        assert tail > 0.0
        assert tail == pytest.approx(expected, rel=5e-13, abs=0)
    else:
        assert tail == 0.0
    assert conditional_tail == tail
    assert reversed_tail == tail
    np.testing.assert_array_equal(transposed, matrix.T)
    np.testing.assert_allclose(conditional, matrix / matrix.sum(), rtol=0, atol=0)
    assert math.fsum((float(matrix.sum()), tail)) == pytest.approx(1.0, abs=5e-14)
