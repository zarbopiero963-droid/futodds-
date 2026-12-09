"""E08 independent high-precision reference cases for count slots 7, 9 and 10."""
from decimal import Decimal, localcontext
from math import factorial

import numpy as np
import pytest

from futodds.science.count_models import (
    ScienceBatch2Error, xg_goal_model, xga_model, zero_inflated_negative_binomial_pmf,
)

D = Decimal


def _integer_poisson(k, rate):
    with localcontext() as ctx:
        ctx.prec = 100
        return (-rate).exp() * ((rate**k) if k else D(1)) / factorial(k)


def _negative_binomial_series(ks, mean, dispersion):
    with localcontext() as ctx:
        ctx.prec = 100
        if not dispersion:
            return [_integer_poisson(k, mean) for k in ks]
        q = 1 + mean * dispersion
        row = [(-q.ln() / dispersion).exp()]
        for n in range(1, max(ks) + 1):
            row.append(row[-1] * mean * (1+(n-1)*dispersion) / (n*q))
        return [row[k] for k in ks]


@pytest.mark.hard
@pytest.mark.parametrize("mu,alpha,pi", [
    ("0", "0", "0"), ("0", ".7", ".35"), ("2.125", "0", ".125"),
    ("2.125", ".4", "0"), ("2.125", ".4", "1"), ("2.125", ".4", ".35"),
    ("3.5", "1e-30", ".33"), ("80", "1e-6", ".25"), ("24", "3", ".99999"),
])
def test_zinb_decimal_reference(mu, alpha, pi):
    keys = [0, 1, 2, 5, 16, 32, 79, 80, 81, 160, 256]
    mu, alpha, pi = map(D, (mu, alpha, pi))
    nb = _negative_binomial_series(keys, mu, alpha)
    expected = piecewise(keys, nb, pi)
    observed = zero_inflated_negative_binomial_pmf(keys, float(mu), float(alpha), float(pi))
    np.testing.assert_allclose(observed, expected, rtol=2e-11, atol=2e-15)


def piecewise(keys, nb, pi):
    return [float((1-pi)*p + (pi if k == 0 else D(0))) for k,p in zip(keys, nb, strict=True)]


@pytest.mark.hard
def test_zinb_mass_moment_broadcast_and_mutation_sensitivity():
    ks = np.arange(257)[:, None]
    mus, alphas, pis = np.array([4.0, 3.0]), np.array([0.3, 0.1]), np.array([0.25, 0.75])
    p = zero_inflated_negative_binomial_pmf(ks, mus, alphas, pis)
    np.testing.assert_allclose(np.sum(p, axis=0), [1, 1], rtol=0, atol=2e-13)
    np.testing.assert_allclose(np.sum(ks*p, axis=0), (1-pis)*mus, rtol=0, atol=2e-13)
    nb = _negative_binomial_series([0, 1], D("4"), D(".3"))
    oracle = np.array(piecewise([0, 1], nb, D(".25")))
    # Demonstrate rejection of plausible errors: omit atom at zero;
    # then put the atom at precisely one goal instead.
    for mutant in (oracle - [.25, 0], oracle + [-.25, .25]):
        with pytest.raises(AssertionError):
            np.testing.assert_allclose(mutant, oracle, atol=1e-12)


@pytest.mark.fast
@pytest.mark.parametrize("k,mu,alpha,pi", [
    (True, 1., 0., -0.01), (0, 1., 0., 1.01), (0, 1., 0., float("inf")),
    (-1, 1., 0., 0.2), (1.1, 1., 0., 0.2), (0, 1., -1., 0.2),
])
def test_zinb_invalid_values(k, mu, alpha, pi):
    with pytest.raises(ScienceBatch2Error):
        zero_inflated_negative_binomial_pmf(k, mu, alpha, pi)


@pytest.mark.hard
@pytest.mark.parametrize("home,away,grid", [(0, 0, 0), (0, 2, 4), (2, 0, 4), (2, 3, 2), (3, 5, 12)])
def test_xg_margins_and_conditional_grid(home, away, grid):
    h = [_integer_poisson(k, D(home)) for k in range(grid + 1)]
    a = [_integer_poisson(k, D(away)) for k in range(grid + 1)]
    raw = [[x*y for y in a] for x in h]
    mass = sum(map(sum, raw))
    expected = [[float(x/mass) for x in row] for row in raw]
    result = xg_goal_model(home, away, max_goals=grid)
    np.testing.assert_allclose(result["home_scored_pmf"], list(map(float, h)), rtol=0, atol=3e-15)
    np.testing.assert_allclose(result["away_scored_pmf"], list(map(float, a)), rtol=0, atol=3e-15)
    np.testing.assert_allclose(result["score_matrix"], expected, rtol=0, atol=3e-15)
    assert result["tail_mass"] == pytest.approx(float(1-mass), abs=3e-15)


@pytest.mark.hard
@pytest.mark.parametrize("home,away,grid", [(0, 0, 0), (0, 4, 12), (4, 0, 1), (2, 3, 2), (3, 8, 24)])
def test_xga_concession_and_clean_sheet(home, away, grid):
    result = xga_model(home, away, max_goals=grid)
    for side, rate in (("home", home), ("away", away)):
        expected = [float(_integer_poisson(k, D(rate))) for k in range(grid+1)]
        np.testing.assert_allclose(result[side+"_conceded_pmf"], expected, rtol=0, atol=3e-15)
        assert result["p_"+side+"_clean_sheet"] == pytest.approx(expected[0], abs=3e-15)
    assert result["expected_total_conceded"] == home + away
