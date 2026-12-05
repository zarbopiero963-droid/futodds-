"""Slot 4: independent high-precision enumeration of latent score components."""
import math

import mpmath as mp
import numpy as np
import pytest

from futodds.science.distributions import DistributionError, bivariate_poisson_score_matrix

pytestmark = pytest.mark.fast


def latent_reference(rates, limit):
    """Enumerate independent latent triples; never call the production PMF."""
    with mp.workdps(75):
        atoms = []
        for raw in rates:
            rate = mp.mpf(str(raw))
            series = [mp.exp(-rate)]
            for k in range(1, limit + 1):
                series.append(series[-1] * rate / k)
            atoms.append(series)
        first, second, common = atoms
        cells = [[mp.mpf(0) for _ in common] for _ in common]
        for k, pk in enumerate(common):
            for i, pi in enumerate(first[:limit+1-k]):
                for j, pj in enumerate(second[:limit+1-k]):
                    cells[i+k][j+k] += pi * pj * pk
        mass = mp.fsum(v for row in cells for v in row)
        return np.asarray(cells, dtype=float), float(1 - mass)


@pytest.mark.parametrize("rates,limit", [
    ((0,0,0),0), ((0,0,1.3),7), ((1.2,0.7,0),9),
    ((1.2,0.7,0.3),9), ((0,3.8,0.04),10), ((7,5,4),8), ((2,1,0.01),0),
])
def test_bivariate_cells_and_tail(rates,limit):
    expected, outside = latent_reference(rates,limit)
    got,tail = bivariate_poisson_score_matrix(*rates,limit,renormalize=False)
    np.testing.assert_allclose(got,expected,rtol=6e-13,atol=2e-17)
    assert math.isclose(tail,outside,abs_tol=3e-14)
    conditional,raw_tail = bivariate_poisson_score_matrix(*rates,limit)
    np.testing.assert_allclose(conditional,expected / expected.sum(),rtol=6e-13,atol=2e-17)
    assert tail == raw_tail


def test_bivariate_swap_and_marginal_invariants():
    a,b,c = 1.7,2.2,0.63
    mat,tail = bivariate_poisson_score_matrix(a,b,c,35,renormalize=False)
    trans,tt = bivariate_poisson_score_matrix(b,a,c,35,renormalize=False)
    np.testing.assert_allclose(mat,trans.T,rtol=4e-13,atol=2e-17)
    assert math.isclose(tail,tt,abs_tol=5e-14) and tail < 1e-14
    scores = np.arange(36)
    assert math.isclose(float((mat* scores[:,None]).sum()), a+c, abs_tol=4e-13)
    assert math.isclose(float((mat* scores[None,:]).sum()), b+c, abs_tol=4e-13)
    cov = float((mat*(scores[:,None]-(a+c))*(scores[None,:]-(b+c))).sum())
    assert math.isclose(cov,c,abs_tol=4e-13)


@pytest.mark.parametrize("rates", [(-1,1,1),(1,float("nan"),1),(1,1,float("inf"))])
def test_bivariate_refuses_bad_rates(rates):
    with pytest.raises(DistributionError):
        bivariate_poisson_score_matrix(*rates)
