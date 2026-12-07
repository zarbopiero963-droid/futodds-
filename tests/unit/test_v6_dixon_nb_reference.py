"""Independent high-precision references for FUTODDS math slots 3 and 5."""
import math

import mpmath as mp
import numpy as np
import pytest

from futodds.science.distributions import (DistributionError, dixon_coles_score_matrix,
                                          negative_binomial_pmf, negative_binomial_variance)

pytestmark = pytest.mark.fast


def _dc_mass_transfer(home, away, rho, limit):
    """Use additive symmetric mass transfer, not production's four factors."""
    with mp.workdps(70):
        h, a, r = (mp.mpf(str(p)) for p in (home, away, rho))
        cells = [[mp.exp(-h-a)*h**i*a**j/(mp.factorial(i)*mp.factorial(j))
                  for j in range(limit+1)] for i in range(limit+1)]
        delta = r*h*a*mp.exp(-h-a)
        cells[0][0] -= delta
        if limit:
            cells[1][1] -= delta
            cells[0][1] += delta
            cells[1][0] += delta
        mass = mp.fsum(p for row in cells for p in row)
        return np.asarray(cells,dtype=float), float(1-mass)


@pytest.mark.parametrize("h,a,r,n", [(1.8,0.5,-0.23,9),(1.2,0.6,0.4,8),
                                     (2,1,-0.5,6),(0,0,0,0),(2,1,0.2,0),(2,1,0,9)])
def test_dixon_coles_additive_oracle(h,a,r,n):
    observed, tail = dixon_coles_score_matrix(h,a,r,n,renormalize=False)
    reference, remaining = _dc_mass_transfer(h,a,r,n)
    np.testing.assert_allclose(observed,reference,atol=5e-16,rtol=3e-13)
    assert math.isclose(tail,remaining,abs_tol=3e-14)
    conditional,raw_tail = dixon_coles_score_matrix(h,a,r,n)
    np.testing.assert_allclose(conditional,reference/reference.sum(),atol=5e-16,rtol=3e-13)
    assert raw_tail == tail


def test_dixon_coles_transfer_preserves_marginals_and_domain():
    p,_ = dixon_coles_score_matrix(2,1,-0.45,8,renormalize=False)
    p0,_ = _dc_mass_transfer(2,1,0,8)
    np.testing.assert_allclose(p.sum(axis=0), p0.sum(axis=0), atol=2e-15, rtol=2e-14)
    np.testing.assert_allclose(p.sum(axis=1), p0.sum(axis=1), atol=2e-15, rtol=2e-14)
    with pytest.raises(DistributionError):
        dixon_coles_score_matrix(2,1,-0.51,8)


def _negative_binomial_ratio(mu, alpha, limit):
    """Forward PMF ratio at 400 decimal digits; independent of production logs."""
    with mp.workdps(400):
        m, a = mp.mpf(str(mu)), mp.mpf(str(alpha))
        if a == 0:
            return np.asarray([float(mp.exp(-m)*m**k/mp.factorial(k)) for k in range(limit+1)])
        r = 1/a
        q = m/(r+m)
        values = [(r/(r+m))**r]
        for k in range(limit):
            values.append(values[-1]*(r+k)*q/(k+1))
        return np.asarray(values,dtype=float)


@pytest.mark.parametrize("mu,alpha,n", [(2,0,40),(2,0.5,40),(2,1e-12,80),(2,1e-100,80),
                                        (2,1e-310,80),(2,5e-324,80),(0,1.2,15),(35,1.2,256)])
def test_gamma_poisson_cells_at_normal_and_subnormal_dispersion(mu,alpha,n):
    got = negative_binomial_pmf(np.arange(n+1), mu, alpha)
    want = _negative_binomial_ratio(mu, alpha, n)
    np.testing.assert_allclose(got,want,atol=5e-16,rtol=2e-12)


def test_gamma_poisson_mass_and_variance():
    mu,a=2.3,0.4
    k=np.arange(128)
    p=negative_binomial_pmf(k,mu,a)
    assert math.isclose(float(p.sum()),1,abs_tol=4e-14)
    assert math.isclose(float(k @ p),mu,abs_tol=6e-14)
    reference_variance = ((k-mu)**2) @ _negative_binomial_ratio(mu,a,127)
    assert math.isclose(float(((k-mu)**2) @ p),reference_variance,abs_tol=5e-13)
    assert math.isclose(float(negative_binomial_variance(mu,a)), reference_variance,abs_tol=5e-13)
