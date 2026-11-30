import math

import numpy as np
import pytest

from futodds.science.distributions import (
    DistributionError,
    bivariate_poisson_score_matrix,
    dixon_coles_rho_bounds,
    dixon_coles_score_matrix,
    gamma_poisson_pmf,
    independent_poisson_score_matrix,
    negative_binomial_pmf,
    negative_binomial_variance,
    poisson_pmf,
    score_matrix_from_lambdas,
)


def test_poisson_known_values():
    lam = 2.0
    p0 = float(poisson_pmf(0, lam))
    assert p0 == pytest.approx(math.exp(-2.0))
    p1 = float(poisson_pmf(1, lam))
    assert p1 == pytest.approx(2.0 * math.exp(-2.0))
    # PMF sums close to 1 over a wide grid
    ks = np.arange(0, 30)
    assert float(poisson_pmf(ks, lam).sum()) == pytest.approx(1.0, abs=1e-10)


def test_poisson_lambda_zero_and_vectorization():
    ks = np.array([0, 1, 2])
    got = poisson_pmf(ks, 0.0)
    np.testing.assert_allclose(got, [1.0, 0.0, 0.0])
    # broadcasting
    mat = poisson_pmf(ks[:, None], np.array([0.0, 1.0]))
    assert mat.shape == (3, 2)


def test_poisson_rejects_negatives_and_non_integers():
    with pytest.raises(DistributionError):
        poisson_pmf(-1, 1.0)
    with pytest.raises(DistributionError):
        poisson_pmf(1, -0.1)
    with pytest.raises(DistributionError):
        poisson_pmf(1.5, 1.0)
    assert np.isnan(poisson_pmf(np.nan, 1.0))


def test_independent_poisson_factorizes_and_renormalizes():
    matrix, tail = independent_poisson_score_matrix(1.2, 0.8, max_goals=8, renormalize=False)
    # Factorisation
    from futodds.science.distributions import poisson_pmf_range

    home = poisson_pmf_range(1.2, 8)
    away = poisson_pmf_range(0.8, 8)
    np.testing.assert_allclose(matrix, np.outer(home, away))
    assert 0 <= tail < 0.05
    matrix_r, _ = independent_poisson_score_matrix(1.2, 0.8, max_goals=8, renormalize=True)
    assert matrix_r.sum() == pytest.approx(1.0)


def test_dixon_coles_rho_zero_matches_independent():
    a, _ = dixon_coles_score_matrix(1.4, 1.1, rho=0.0, max_goals=7, renormalize=False)
    b, _ = independent_poisson_score_matrix(1.4, 1.1, max_goals=7, renormalize=False)
    np.testing.assert_allclose(a, b)


def test_dixon_coles_low_score_correlation_effect():
    # Positive rho reduces 1-1 and 0-0 relative to the tau formula when λ>0
    lam_h, lam_a, rho = 1.2, 1.0, -0.1  # negative rho increases 1-1
    lo, hi = dixon_coles_rho_bounds(lam_h, lam_a)
    assert lo <= rho <= hi
    base, _ = independent_poisson_score_matrix(lam_h, lam_a, 6, renormalize=False)
    dc, _ = dixon_coles_score_matrix(lam_h, lam_a, rho, 6, renormalize=False)
    # τ(1,1)=1-ρ > 1 when rho is negative
    assert dc[1, 1] == pytest.approx(base[1, 1] * (1 - rho))
    assert dc[0, 0] == pytest.approx(base[0, 0] * (1 - lam_h * lam_a * rho))


def test_dixon_coles_rejects_out_of_range_rho():
    with pytest.raises(DistributionError):
        dixon_coles_score_matrix(1.0, 1.0, rho=1.5, max_goals=5)


def test_bivariate_poisson_margins_and_covariance_effect():
    # λ1=1, λ2=1, λ3=0 reduces to independent Poisson(1,1)
    ind, _ = independent_poisson_score_matrix(1.0, 1.0, 8, renormalize=False)
    bp0, _ = bivariate_poisson_score_matrix(1.0, 1.0, 0.0, 8, renormalize=False)
    np.testing.assert_allclose(bp0, ind, atol=1e-12)

    # With λ3>0, P(equal scores) should increase vs independence of the same marginals
    # marginals: H~Poi(1.4), A~Poi(1.4) when λ1=λ2=1.0, λ3=0.4
    bp, _ = bivariate_poisson_score_matrix(1.0, 1.0, 0.4, 10, renormalize=False)
    ind_m, _ = independent_poisson_score_matrix(1.4, 1.4, 10, renormalize=False)
    p_draw_bp = float(np.trace(bp))
    p_draw_ind = float(np.trace(ind_m))
    assert p_draw_bp > p_draw_ind


def test_bivariate_poisson_rejects_negative_cov():
    with pytest.raises(DistributionError):
        score_matrix_from_lambdas(1.0, 1.0, model="bivariate_poisson", covariance=-0.1)


def test_negative_binomial_reduces_to_poisson_and_overdisperses():
    ks = np.arange(0, 80)
    mu = 2.5
    pois = poisson_pmf(ks, mu)
    nb0 = negative_binomial_pmf(ks, mu, 0.0)
    gp0 = gamma_poisson_pmf(ks, mu, 0.0)
    np.testing.assert_allclose(nb0, pois, atol=1e-12)
    np.testing.assert_allclose(gp0, pois, atol=1e-12)
    # overdispersion: Var = μ + αμ²
    assert negative_binomial_variance(mu, 0.4) == pytest.approx(mu + 0.4 * mu * mu)
    # more mass in the tail than Poisson
    nb = negative_binomial_pmf(ks, mu, 0.4)
    assert float(nb[ks >= 8].sum()) > float(pois[ks >= 8].sum())
    assert float(nb.sum()) == pytest.approx(1.0, abs=1e-5)


def test_negative_binomial_guards():
    with pytest.raises(DistributionError):
        negative_binomial_pmf(0, 1.0, -0.2)
    assert float(negative_binomial_pmf(0, 0.0, 0.5)) == pytest.approx(1.0)
    assert float(negative_binomial_pmf(3, 0.0, 0.5)) == pytest.approx(0.0)
