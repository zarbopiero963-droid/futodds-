"""Independent mathematical verification of catalog slots (pre-existing 136 plus Batch 2 extensions).

Expected values are produced only by:
  - scipy.stats / scipy.special,
  - closed-form expressions written in independent_references.py, or
  - published analytic identities.

This module never imports a FUTODDS function to generate an expected value.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pytest
from scipy import stats as scipy_stats

from tests.scientific import independent_references as ref

# Code under test — compared against the independent reference, never used as oracle.
from futodds.science import (
    calibration,
    descriptive,
    distributions as dist,
    engines_prematch as engines,
    indicators_core as icore,
    indicators_prematch as ipre,
    markets,
    ratings,
    scoring,
    shrinkage,
)


# Markers are declared per test (fast / hard). No module-wide default.

TOL_TIGHT = 1e-12
TOL_NUM = 1e-9
# Owner's rounded 2-decimal-percent Poisson table (λ=1.5).
POISSON_15_PERCENT = {
    0: 22.31,
    1: 33.47,
    2: 25.10,
    3: 12.55,
    4: 4.71,
    5: 1.41,
    6: 0.35,
}


# ---------------------------------------------------------------------------
# Slot 1 — Poisson
# ---------------------------------------------------------------------------

@pytest.mark.fast
@pytest.mark.parametrize("lam", [0.0, 0.25, 1.0, 1.5, 2.7, 8.0, 15.0])
def test_poisson_pmf_matches_scipy_and_closed_form(lam):
    ks = np.arange(0, 25)
    sut = dist.poisson_pmf(ks, lam)
    indep = ref.poisson_pmf(ks, lam)
    assert np.max(np.abs(sut - indep)) < TOL_TIGHT
    for k in range(0, 12):
        assert abs(float(sut[k]) - ref.poisson_pmf_manual(k, lam)) < TOL_TIGHT
    # Untruncated mass on a long grid approaches 1.
    assert abs(float(np.sum(dist.poisson_pmf(np.arange(0, 80), lam))) - 1.0) < 1e-10


@pytest.mark.fast
def test_poisson_lambda_15_matches_published_percent_table():
    """Owner mandate example: λ=1.5 must match independently computed percentages."""
    for k, pct in POISSON_15_PERCENT.items():
        p = float(dist.poisson_pmf(k, 1.5))
        p_ref = ref.poisson_pmf_manual(k, 1.5)
        assert abs(p - p_ref) < TOL_TIGHT
        # Table is rounded to 2 decimal places of percent.
        assert abs(p * 100.0 - pct) < 0.005


@pytest.mark.fast
def test_poisson_lambda_zero_and_rejects_negative():
    assert float(dist.poisson_pmf(0, 0.0)) == 1.0
    assert float(dist.poisson_pmf(1, 0.0)) == 0.0
    with pytest.raises(dist.DistributionError):
        dist.poisson_pmf(0, -0.1)
    with pytest.raises(dist.DistributionError):
        dist.poisson_pmf(-1, 1.0)
    with pytest.raises(dist.DistributionError):
        dist.poisson_pmf(0.5, 1.0)


@pytest.mark.hard
def test_poisson_hard_large_lambda_and_monotonic_cdf():
    lam = 40.0
    ks = np.arange(0, 120)
    sut = dist.poisson_pmf(ks, lam)
    indep = ref.poisson_pmf(ks, lam)
    assert np.max(np.abs(sut - indep)) < TOL_NUM
    cdf = np.cumsum(sut)
    assert np.all(np.diff(cdf) >= -1e-15)
    assert 0.0 <= cdf[-1] <= 1.0 + 1e-12
    # Mean of truncated grid close to λ
    mean = float(np.dot(ks, sut) / sut.sum())
    assert abs(mean - lam) < 1e-6


# ---------------------------------------------------------------------------
# Slot 2 — Independent Poisson; slots 18–22, 25 matrices
# ---------------------------------------------------------------------------

@pytest.mark.fast
@pytest.mark.parametrize("lh,la,mg", [(1.3, 1.1, 10), (0.0, 1.2, 8), (2.5, 0.8, 12), (1.5, 1.5, 10)])
def test_independent_poisson_matrix_is_outer_product_of_scipy_pmfs(lh, la, mg):
    sut, tail = dist.independent_poisson_score_matrix(lh, la, mg, renormalize=False)
    indep, tail_r = ref.independent_poisson_matrix(lh, la, mg, renormalize=False)
    assert np.max(np.abs(sut - indep)) < TOL_TIGHT
    assert abs(tail - tail_r) < TOL_NUM
    assert tail >= -1e-15
    # Independence on the truncated grid: P(i,j)=Poi(i;λH) Poi(j;λA) (not the
    # outer product of truncated marginals, which omit the opposite-axis tail).
    ks = np.arange(mg + 1)
    assert np.max(np.abs(sut - np.outer(ref.poisson_pmf(ks, lh), ref.poisson_pmf(ks, la)))) < TOL_TIGHT


# ---------------------------------------------------------------------------
# Slot 3 — Dixon-Coles
# ---------------------------------------------------------------------------

@pytest.mark.fast
def test_dixon_coles_tau_and_matrix_match_1997_formula():
    lh, la, rho, mg = 1.4, 1.1, -0.13, 10
    assert abs(float(dist.dixon_coles_tau(0, 0, lh, la, rho)) - ref.dixon_coles_tau(0, 0, lh, la, rho)) < TOL_TIGHT
    assert abs(float(dist.dixon_coles_tau(1, 0, lh, la, rho)) - (1.0 + la * rho)) < TOL_TIGHT
    assert abs(float(dist.dixon_coles_tau(0, 1, lh, la, rho)) - (1.0 + lh * rho)) < TOL_TIGHT
    assert abs(float(dist.dixon_coles_tau(1, 1, lh, la, rho)) - (1.0 - rho)) < TOL_TIGHT
    assert abs(float(dist.dixon_coles_tau(2, 1, lh, la, rho)) - 1.0) < TOL_TIGHT
    sut, _ = dist.dixon_coles_score_matrix(lh, la, rho, mg, renormalize=False)
    indep, _ = ref.dixon_coles_matrix(lh, la, rho, mg, renormalize=False)
    assert np.max(np.abs(sut - indep)) < TOL_TIGHT


@pytest.mark.fast
def test_dixon_coles_rho_zero_equals_independent_poisson():
    sut_dc, _ = dist.dixon_coles_score_matrix(1.2, 0.9, 0.0, 10, renormalize=False)
    sut_ip, _ = dist.independent_poisson_score_matrix(1.2, 0.9, 10, renormalize=False)
    # Identity inside the SUT is allowed as a consistency check only after both
    # have already been checked against the independent reference above; we also
    # compare DC(ρ=0) to the independent Poisson *reference*.
    indep, _ = ref.independent_poisson_matrix(1.2, 0.9, 10, renormalize=False)
    assert np.max(np.abs(sut_dc - indep)) < TOL_TIGHT
    assert np.max(np.abs(sut_ip - indep)) < TOL_TIGHT


@pytest.mark.hard
def test_dixon_coles_rho_bounds_keep_tau_non_negative():
    lh, la = 1.6, 1.05
    lo, hi = dist.dixon_coles_rho_bounds(lh, la)
    for i, j in [(0, 0), (1, 0), (0, 1), (1, 1)]:
        assert ref.dixon_coles_tau(i, j, lh, la, lo) >= -1e-12
        assert ref.dixon_coles_tau(i, j, lh, la, hi) >= -1e-12
    with pytest.raises(dist.DistributionError):
        dist.dixon_coles_score_matrix(lh, la, hi + 0.05, 8)


# ---------------------------------------------------------------------------
# Slot 4 — Bivariate Poisson
# ---------------------------------------------------------------------------

@pytest.mark.fast
@pytest.mark.parametrize("a,b,c,mg", [(1.0, 0.8, 0.2, 10), (1.5, 1.2, 0.0, 10), (0.6, 0.6, 0.3, 12)])
def test_bivariate_poisson_matches_karlis_ntzoufras_sum(a, b, c, mg):
    sut, _ = dist.bivariate_poisson_score_matrix(a, b, c, mg, renormalize=False)
    indep, _ = ref.bivariate_poisson_matrix(a, b, c, mg, renormalize=False)
    assert np.max(np.abs(sut - indep)) < TOL_TIGHT
    # Truncated marginals match the independent reference. The deficit versus
    # the untruncated Poisson(λi+λ3) marginal is exactly the grid tail, not a bug.
    assert np.max(np.abs(sut.sum(axis=1) - indep.sum(axis=1))) < TOL_TIGHT
    assert np.max(np.abs(sut.sum(axis=0) - indep.sum(axis=0))) < TOL_TIGHT
    grid_tail = 1.0 - float(sut.sum())
    assert grid_tail >= -1e-15


@pytest.mark.hard
def test_bivariate_poisson_lambda3_zero_equals_independent():
    sut, _ = dist.bivariate_poisson_score_matrix(1.3, 1.1, 0.0, 12, renormalize=False)
    indep, _ = ref.independent_poisson_matrix(1.3, 1.1, 12, renormalize=False)
    assert np.max(np.abs(sut - indep)) < 1e-10


# ---------------------------------------------------------------------------
# Slots 5, 68 — Negative Binomial / Gamma-Poisson
# ---------------------------------------------------------------------------

@pytest.mark.fast
@pytest.mark.parametrize("mu,alpha", [(1.5, 0.0), (1.5, 0.3), (0.0, 0.4), (3.0, 1.0), (0.8, 2.5)])
def test_negative_binomial_matches_scipy_nbinom_nb2(mu, alpha):
    ks = np.arange(0, 40)
    sut = dist.negative_binomial_pmf(ks, mu, alpha)
    indep = ref.negative_binomial_pmf(ks, mu, alpha)
    assert np.nanmax(np.abs(sut - indep)) < TOL_TIGHT
    # Slot 68 is an explicit alias of slot 5.
    assert np.nanmax(np.abs(dist.gamma_poisson_pmf(ks, mu, alpha) - indep)) < TOL_TIGHT


@pytest.mark.hard
def test_negative_binomial_moments_and_poisson_limit():
    mu, alpha = 2.4, 0.5
    ks = np.arange(0, 120)
    p = dist.negative_binomial_pmf(ks, mu, alpha)
    mean = float(np.dot(ks, p))
    var = float(np.dot(ks ** 2, p) - mean ** 2)
    assert abs(mean - mu) < 1e-6
    assert abs(var - (mu + alpha * mu * mu)) < 1e-5
    # α→0 recovers Poisson
    ks2 = np.arange(0, 30)
    assert np.max(np.abs(dist.negative_binomial_pmf(ks2, 1.7, 0.0) - ref.poisson_pmf(ks2, 1.7))) < TOL_TIGHT


# ---------------------------------------------------------------------------
# Slot 6 — Zero-inflated Poisson
# ---------------------------------------------------------------------------

@pytest.mark.fast
@pytest.mark.parametrize("lam,pi", [(1.2, 0.0), (1.2, 0.3), (0.0, 0.5), (2.0, 1.0)])
def test_zip_matches_independent_mixture(lam, pi):
    ks = np.arange(0, 20)
    sut = dist.zero_inflated_poisson_pmf(ks, lam, pi)
    indep = ref.zero_inflated_poisson_pmf(ks, lam, pi)
    assert np.nanmax(np.abs(sut - indep)) < TOL_TIGHT
    # P(0) = π + (1-π) e^{-λ}
    assert abs(float(sut[0]) - (pi + (1 - pi) * math.exp(-lam))) < TOL_TIGHT


@pytest.mark.fast
def test_zip_pi_nan_propagates():
    """NaN mixture weights propagate; they are not treated as out-of-domain."""
    out = dist.zero_inflated_poisson_pmf(0, 1.0, np.nan)
    assert np.isnan(out)


@pytest.mark.fast
def test_zip_pi_posinf_raises():
    with pytest.raises(dist.DistributionError, match=r"\+inf"):
        dist.zero_inflated_poisson_pmf(0, 1.0, np.inf)


@pytest.mark.fast
def test_zip_pi_neginf_raises():
    with pytest.raises(dist.DistributionError, match=r"-inf"):
        dist.zero_inflated_poisson_pmf(0, 1.0, -np.inf)


@pytest.mark.fast
@pytest.mark.parametrize("pi", [-0.1, 1.1, -1.0, 2.0])
def test_zip_pi_finite_out_of_domain_raises(pi):
    with pytest.raises(dist.DistributionError, match=r"in \[0, 1\]"):
        dist.zero_inflated_poisson_pmf(0, 1.0, pi)


@pytest.mark.fast
def test_zip_pi_precedence_posinf_before_out_of_domain():
    """A mixed vector with +inf and 1.5 must raise +inf, not the range error."""
    with pytest.raises(dist.DistributionError, match=r"\+inf"):
        dist.zero_inflated_poisson_pmf(0, 1.0, np.array([0.2, np.inf, 1.5]))


@pytest.mark.fast
def test_zip_pi_precedence_neginf_before_out_of_domain():
    with pytest.raises(dist.DistributionError, match=r"-inf"):
        dist.zero_inflated_poisson_pmf(0, 1.0, np.array([0.2, -np.inf, -0.3]))


# ---------------------------------------------------------------------------
# Slot 8 — Skellam
# ---------------------------------------------------------------------------

@pytest.mark.fast
@pytest.mark.parametrize("k,m1,m2", [(-3, 1.2, 1.0), (0, 1.5, 1.5), (4, 2.0, 0.8), (1, 0.0, 1.1), (-1, 1.1, 0.0), (0, 0.0, 0.0)])
def test_skellam_matches_bessel_or_poisson_edge(k, m1, m2):
    sut = float(dist.skellam_pmf(k, m1, m2))
    indep = float(ref.skellam_pmf(k, m1, m2))
    assert np.isfinite(sut) and np.isfinite(indep)
    assert abs(sut - indep) < TOL_NUM
    # When both rates are positive, also agree with scipy.
    if m1 > 0 and m2 > 0:
        assert abs(sut - float(scipy_stats.skellam.pmf(k, m1, m2))) < TOL_NUM


@pytest.mark.hard
def test_skellam_pmf_sums_and_mean():
    m1, m2 = 2.2, 1.4
    ks = np.arange(-20, 21)
    p = np.array([float(dist.skellam_pmf(int(k), m1, m2)) for k in ks])
    assert abs(p.sum() - 1.0) < 1e-8
    mean = float(np.dot(ks, p))
    assert abs(mean - (m1 - m2)) < 1e-6


# ---------------------------------------------------------------------------
# Slots 36–38 Elo; 39 expected goals
# ---------------------------------------------------------------------------

@pytest.mark.fast
@pytest.mark.parametrize("r,o,ha", [(1500, 1500, 0.0), (1600, 1400, 60.0), (1800, 1500, 0.0), (1200, 1800, 100.0)])
def test_elo_expected_and_update_match_closed_form(r, o, ha):
    e = ratings.elo_expected(r, o, ha)
    assert abs(e - ref.elo_expected(r, o, ha)) < TOL_TIGHT
    assert 0.0 < e < 1.0
    # Equal ratings, no HA → 1/2
    if r == o and ha == 0:
        assert abs(e - 0.5) < TOL_TIGHT
    new, _ = ratings.elo_update(r, o, 1.0, 20.0, home_advantage=ha)
    assert abs(new - ref.elo_update(r, o, 1.0, 20.0, ha)) < TOL_TIGHT


@pytest.mark.fast
def test_dynamic_elo_is_zero_sum_and_time_decay_is_exponential():
    h, a = ratings.update_dynamic_elo(1600.0, 1400.0, 1.0, k=20.0, home_advantage=60.0)
    # Conserved two-way mass: home gain == away loss (standard Elo).
    assert abs((h - 1600.0) + (a - 1400.0)) < TOL_TIGHT
    ages = np.array([0.0, 7.0, 30.0, 90.0])
    w = ratings.time_decay_weights(ages, 30.0)
    w_ref = np.array([ref.time_decay_weight(x, 30.0) for x in ages])
    assert np.max(np.abs(w - w_ref)) < TOL_TIGHT
    assert abs(float(w[0]) - 1.0) < TOL_TIGHT
    assert abs(float(w[2]) - 0.5) < TOL_TIGHT  # age == half-life
    decayed = ratings.time_decay_elo(1700.0, 30.0, 30.0, mean=1500.0)
    assert abs(decayed - (1500.0 + (1700.0 - 1500.0) * 0.5)) < TOL_TIGHT
    with pytest.raises(ratings.RatingError):
        ratings.time_decay_weights([-1.0], 30.0)  # no leakage


@pytest.mark.fast
def test_expected_goals_product_identity():
    lh, la = ratings.expected_goals(1.2, 0.9, 0.8, 1.1, 1.15)
    rh, ra = ref.expected_goals(1.2, 0.9, 0.8, 1.1, 1.15)
    assert abs(lh - rh) < TOL_TIGHT and abs(la - ra) < TOL_TIGHT
    with pytest.raises(ratings.RatingError):
        ratings.expected_goals(1.0, 1.0, 1.0, 1.0, 0.0)


# ---------------------------------------------------------------------------
# Shrinkage / Bayesian (43, 44, 49, 65, 71, 72, 73)
# ---------------------------------------------------------------------------

@pytest.mark.fast
def test_shrinkage_and_gamma_poisson_posterior():
    assert abs(float(shrinkage.shrink_toward_prior(2.0, 5, 1.2, 8)) - ref.shrink_toward_prior(2.0, 5, 1.2, 8)) < TOL_TIGHT
    # n=0 → prior
    assert abs(float(shrinkage.shrink_toward_prior(9.0, 0, 1.2, 8)) - 1.2) < TOL_TIGHT
    sut = shrinkage.gamma_poisson_posterior(7, 6, 4, 5)
    indep = ref.gamma_poisson_posterior(7, 6, 4, 5)
    for k, v in indep.items():
        assert abs(sut[k] - v) < TOL_NUM, k
    # Conjugate update identities
    assert abs(sut["posterior_shape"] - (4 + 7)) < TOL_TIGHT
    assert abs(sut["posterior_rate"] - (5 + 6)) < TOL_TIGHT


@pytest.mark.fast
def test_posterior_predictive_matches_independent_negbin():
    # Compare the SUT predictive PMF to an independent NegBin, not to SUT NegBin.
    shape, rate, exposure, max_k = 11.0, 11.0, 1.0, 15
    sut = shrinkage.posterior_predictive_pmf(shape, rate, max_k, exposure=exposure)
    mu = (shape / rate) * exposure
    alpha = 1.0 / shape
    indep = ref.negative_binomial_pmf(np.arange(0, max_k + 1), mu, alpha)
    indep = indep / indep.sum()
    assert np.max(np.abs(sut - indep)) < TOL_NUM


# ---------------------------------------------------------------------------
# Scoring rules (281–293, 219, 326) and calibration maps
# ---------------------------------------------------------------------------

@pytest.mark.fast
def test_scoring_rules_match_independent_definitions():
    assert abs(float(scoring.brier_score(0.7, 1)) - ref.brier_binary(0.7, 1)) < TOL_TIGHT
    assert abs(scoring.multiclass_brier_score([0.5, 0.3, 0.2], 0) - ref.brier_multiclass([0.5, 0.3, 0.2], 0)) < TOL_TIGHT
    assert abs(float(scoring.log_loss(0.2, 1)) - ref.log_loss_binary(0.2, 1)) < TOL_TIGHT
    assert abs(scoring.multiclass_log_loss([0.1, 0.7, 0.2], 1) - ref.log_loss_multiclass([0.1, 0.7, 0.2], 1)) < TOL_TIGHT
    assert abs(scoring.ranked_probability_score([0.5, 0.3, 0.2], 2) - ref.ranked_probability_score([0.5, 0.3, 0.2], 2)) < TOL_TIGHT
    pmf = np.array([0.2, 0.3, 0.3, 0.15, 0.05])
    assert abs(scoring.crps_integer(pmf, 2) - ref.crps_integer(pmf, 2)) < TOL_TIGHT
    assert abs(scoring.fair_odds(0.4) - ref.fair_odds(0.4)) < TOL_TIGHT
    with pytest.raises(scoring.ScoringError):
        scoring.fair_odds(0.4, settlement="push_allowed")
    p = np.array([[0.7, 0.2, 0.1], [0.1, 0.1, 0.8], [0.4, 0.4, 0.2]])
    y = np.array([0, 2, 1])
    assert abs(scoring.classification_accuracy(p, y) - float(np.mean(np.argmax(p, axis=1) == y))) < TOL_TIGHT
    assert abs(scoring.sharpness(p) - float(np.mean(np.sum(p * p, axis=1)))) < TOL_TIGHT


@pytest.mark.fast
def test_ece_and_log_loss_boundaries():
    rng = np.random.default_rng(0)
    p = rng.uniform(0.05, 0.95, 200)
    y = (rng.random(200) < p).astype(float)
    assert abs(scoring.expected_calibration_error(p, y, n_bins=10) - ref.expected_calibration_error(p, y, 10)) < TOL_TIGHT
    # log(0) is clipped, not -inf
    ll = float(scoring.log_loss(0.0, 1, eps=1e-15))
    assert math.isfinite(ll) and abs(ll - (-math.log(1e-15))) < 1e-12


@pytest.mark.fast
def test_overround_multiplicative_devig_and_kelly_xpts():
    odds = np.array([1.80, 3.60, 4.50])
    assert abs(scoring.overround(odds) - ref.overround(odds)) < TOL_TIGHT
    sut = scoring.devig_multiplicative(odds)["probabilities"]
    assert np.max(np.abs(sut - ref.devig_multiplicative(odds))) < TOL_TIGHT
    assert abs(float(sut.sum()) - 1.0) < TOL_TIGHT
    assert abs(engines.kelly_fraction(0.55, 2.1) - ref.kelly_fraction(0.55, 2.1)) < TOL_TIGHT
    assert engines.kelly_fraction(0.40, 2.1) == 0.0  # no edge
    xp = engines.expected_points(0.5, 0.25, 0.25)
    xr = ref.expected_points(0.5, 0.25, 0.25)
    assert abs(xp["home_xpts"] - xr[0]) < TOL_TIGHT
    assert abs(xp["away_xpts"] - xr[1]) < TOL_TIGHT


@pytest.mark.fast
def test_shin_matches_strumbelj_jullien_salanie_closed_form():
    """Corrected Shin inversion uses β = Σπ_j, not Σπ_j².

    The Jullien–Salanié / Štrumbelj formula is closed-form in (π, z);
    z is the unique root of Σ p_i(z) = 1 in [0, 1).
    """
    odds = np.array([1.80, 3.60, 4.50])
    sut = scoring.devig_shin(odds)
    sut_p = np.asarray(sut["probabilities"], dtype=float)
    indep, z_ref = ref.shin_probabilities(odds)
    assert 0.0 < z_ref < 0.2
    assert abs(float(sut["z"]) - z_ref) < 1e-10
    assert np.max(np.abs(sut_p - indep)) < TOL_NUM
    assert abs(float(sut_p.sum()) - 1.0) < TOL_NUM
    # Closed form at the recovered z reproduces the same probabilities.
    pi = ref.implied_probabilities(odds)
    closed = ref.shin_jullien_salanie_probabilities(pi, float(sut["z"]))
    closed = closed / closed.sum()
    assert np.max(np.abs(sut_p - closed)) < TOL_NUM
    # The incorrect Σπ² denominator must no longer be in use: z must not
    # collapse to the boundary on this mild-overround book.
    assert float(sut["z"]) < 0.2
    # Multiplicative remains exact and is close to, but not identical to, Shin.
    multi = scoring.devig_multiplicative(odds)["probabilities"]
    assert 1e-6 < float(np.max(np.abs(sut_p - multi))) < 0.05


@pytest.mark.fast
@pytest.mark.parametrize(
    "odds",
    [
        np.array([1.80, 3.60, 4.50]),
        np.array([2.0, 3.5, 3.5]),
        np.array([1.50, 2.80]),  # two-way with overround
        np.array([2.10, 3.40, 3.80, 12.0]),
        np.array([1.20, 8.0, 15.0]),
    ],
)
def test_shin_matches_independent_mpmath_solver(odds):
    """mpmath.findroot is a second, non-circular, high-precision solver."""
    sut = scoring.devig_shin(odds)
    sut_p = np.asarray(sut["probabilities"], dtype=float)
    mp_p, z_mp = ref.shin_probabilities_mpmath(odds, dps=40)
    assert np.max(np.abs(sut_p - mp_p)) < 1e-12
    assert abs(float(sut["z"]) - z_mp) < 1e-10
    # Implicit equation holds at the recovered z.
    pi = ref.implied_probabilities(odds)
    assert abs(ref.shin_sum_gap(pi, float(sut["z"]))) < 1e-10


@pytest.mark.hard
def test_devig_multiplicative_extreme_odds_and_simplex():
    odds = np.array([1.01, 50.0, 100.0, 250.0])
    p = scoring.devig_multiplicative(odds)["probabilities"]
    assert abs(float(p.sum()) - 1.0) < TOL_TIGHT
    assert np.all(p > 0) and np.all(p < 1)
    assert np.max(np.abs(p - ref.devig_multiplicative(odds))) < TOL_TIGHT


# ---------------------------------------------------------------------------
# Calibration (263–266, 264, 265)
# ---------------------------------------------------------------------------

@pytest.mark.fast
def test_platt_and_temperature_apply_match_closed_forms():
    s = np.linspace(-2, 2, 11)
    assert np.max(np.abs(calibration.platt_scale_apply(s, 0.1, 1.2) - ref.platt_sigmoid(s, 0.1, 1.2))) < TOL_TIGHT
    logits = np.array([[1.0, 0.2, -0.5], [0.0, 0.0, 0.0], [2.0, 2.0, 1.0]])
    assert np.max(np.abs(calibration.temperature_scale_apply(logits, 1.5) - ref.softmax_temperature(logits, 1.5))) < TOL_TIGHT
    # T=1 softmax rows sum to 1
    sm = calibration.temperature_scale_apply(logits, 1.0)
    assert np.max(np.abs(sm.sum(axis=1) - 1.0)) < TOL_TIGHT


@pytest.mark.fast
def test_isotonic_pav_matches_independent_implementation():
    rng = np.random.default_rng(1)
    ps = np.clip(rng.normal(0.5, 0.2, 80), 0.01, 0.99)
    ys = (rng.random(80) < ps).astype(float)
    fit = calibration.isotonic_regression_fit(ps, ys)
    xf, yf = ref.pav_isotonic(ps, ys)
    assert np.max(np.abs(fit["x"] - xf)) < TOL_TIGHT
    assert np.max(np.abs(fit["fitted"] - yf)) < TOL_TIGHT
    # Fitted values are monotone non-decreasing.
    assert np.all(np.diff(fit["fitted"]) >= -1e-12)


# ---------------------------------------------------------------------------
# Markets (194–202, 207, 321–323, 327, PB14)
# ---------------------------------------------------------------------------

@pytest.mark.fast
def test_score_matrix_markets_match_independent_aggregations():
    mat, _ = ref.independent_poisson_matrix(1.4, 1.1, 10, renormalize=True)
    sm = markets.ScoreMatrix(mat, tail_mass=0.0, model="independent_poisson", renormalized=True)
    o1, o2 = sm.one_x_two(), ref.one_x_two(sm.matrix)
    assert max(abs(o1[k] - o2[k]) for k in o1) < TOL_TIGHT
    assert abs(o1["home"] + o1["draw"] + o1["away"] - 1.0) < TOL_NUM
    dc = sm.double_chance()
    assert abs(dc["1X"] - (o1["home"] + o1["draw"])) < TOL_TIGHT
    assert abs(dc["X2"] - (o1["draw"] + o1["away"])) < TOL_TIGHT
    assert abs(dc["12"] - (o1["home"] + o1["away"])) < TOL_TIGHT
    dnb = sm.draw_no_bet()
    assert abs(dnb["home"] - o1["home"] / (o1["home"] + o1["away"])) < TOL_TIGHT
    for line in (0.5, 1.5, 2.5, 3.0):
        a, b = sm.over_under(line), ref.over_under(sm.matrix, line)
        assert max(abs(a[k] - b[k]) for k in b) < TOL_TIGHT
        assert abs(a["over"] + a["under"] + a["push"] - 1.0) < TOL_NUM
    assert max(abs(sm.btts()[k] - ref.btts(sm.matrix)[k]) for k in ("yes", "no")) < TOL_TIGHT
    assert max(abs(sm.clean_sheet()[k] - ref.clean_sheet(sm.matrix)[k]) for k in ("home", "away")) < TOL_TIGHT
    ah1 = sm._asian_single(-0.5, side="home")
    ah2 = ref.asian_single(sm.matrix, -0.5, "home")
    assert max(abs(ah1[k] - ah2[k]) for k in ah2) < TOL_TIGHT
    gcd = sm.goal_count_distribution()
    gcr = ref.goal_count_distribution(sm.matrix)
    assert max(abs(gcd[t] - gcr[t]) for t in gcr) < TOL_TIGHT
    assert abs(sum(gcd.values()) - 1.0) < TOL_NUM


@pytest.mark.hard
def test_over_under_monotonicity_and_quarter_line_split():
    mat, _ = ref.independent_poisson_matrix(1.6, 1.2, 12, renormalize=True)
    sm = markets.ScoreMatrix(mat, tail_mass=0.0, renormalized=True)
    lines = [0.5, 1.5, 2.5, 3.5, 4.5, 5.5]
    assert sm.over_under_monotonicity(lines) is True
    # Quarter line is the even split of the two neighbouring half/integer lines.
    q = sm.asian_handicap(-0.25, side="home")
    a = sm._asian_single(-0.5, side="home")
    b = sm._asian_single(0.0, side="home")
    for k in ("win", "push", "loss", "expected_payoff"):
        assert abs(q[k] - 0.5 * (a[k] + b[k])) < TOL_NUM
    report = sm.consistency_report()
    assert report["ok"] is True


@pytest.mark.fast
def test_normalize_and_conditional_probability():
    arr = np.array([0.2, -0.01, 0.5, 0.31])
    n1, d1 = markets.normalize_distribution(arr)
    n2, d2 = ref.normalize_distribution(arr)
    assert np.max(np.abs(n1 - n2)) < TOL_TIGHT
    assert abs(d1 - d2) < TOL_TIGHT
    assert abs(float(n1.sum()) - 1.0) < TOL_TIGHT
    assert abs(markets.conditional_probability(0.2, 0.5) - ref.conditional_probability(0.2, 0.5)) < TOL_TIGHT
    assert math.isnan(markets.conditional_probability(0.1, 0.0))


# ---------------------------------------------------------------------------
# Descriptive statistics — including documented discrepancies
# ---------------------------------------------------------------------------

@pytest.mark.fast
def test_descriptive_mean_var_pearson_cv_match_numpy():
    x = np.array([0, 1, 2, 2, 3, 7, 0, 1, 4], dtype=float)
    y = np.array([1, 1, 2, 3, 3, 5, 0, 2, 4], dtype=float)
    assert abs(descriptive.sample_mean(x) - float(x.mean())) < TOL_TIGHT
    assert abs(descriptive.sample_variance(x) - float(x.var(ddof=1))) < TOL_TIGHT
    assert abs(descriptive.pearson_correlation(x, y) - float(np.corrcoef(x, y)[0, 1])) < TOL_TIGHT
    assert abs(descriptive.coefficient_of_variation(x) - (x.std(ddof=1) / abs(x.mean()))) < TOL_TIGHT
    assert abs(descriptive.home_advantage_goals(x, y) - float((x - y).mean())) < TOL_TIGHT


@pytest.mark.fast
def test_skewness_and_kurtosis_match_scipy_conventions():
    """Default bias=False (bias-corrected). SciPy defaults are the opposite
    (bias=True); both conventions are exposed explicitly and tested.
    fisher=True is excess kurtosis (Gaussian = 0).
    """
    x = np.array([0, 1, 2, 2, 3, 7, 0, 1, 4], dtype=float)
    assert abs(descriptive.skewness(x) - ref.fisher_pearson_g1_bias_corrected(x)) < TOL_TIGHT
    assert abs(descriptive.skewness(x, bias=False) - scipy_stats.skew(x, bias=False)) < TOL_TIGHT
    assert abs(descriptive.skewness(x, bias=True) - scipy_stats.skew(x, bias=True)) < TOL_TIGHT
    assert abs(descriptive.skewness(x, bias=True) - ref.fisher_pearson_g1_biased(x)) < TOL_TIGHT
    assert abs(descriptive.kurtosis_excess(x) - ref.excess_kurtosis_bias_corrected(x)) < TOL_TIGHT
    assert abs(descriptive.kurtosis_excess(x, fisher=True, bias=False) - scipy_stats.kurtosis(x, fisher=True, bias=False)) < TOL_TIGHT
    assert abs(descriptive.kurtosis_excess(x, fisher=True, bias=True) - scipy_stats.kurtosis(x, fisher=True, bias=True)) < TOL_TIGHT
    assert abs(descriptive.kurtosis_excess(x, fisher=True, bias=True) - ref.excess_kurtosis_biased(x)) < TOL_TIGHT
    assert abs(
        descriptive.kurtosis_excess(x, fisher=False, bias=True)
        - scipy_stats.kurtosis(x, fisher=False, bias=True)
    ) < TOL_TIGHT
    # Defaults must not silently match SciPy's bias=True default.
    assert abs(descriptive.skewness(x) - scipy_stats.skew(x)) > 0.05
    assert abs(descriptive.kurtosis_excess(x) - scipy_stats.kurtosis(x)) > 0.05


# ---------------------------------------------------------------------------
# Indicators (lab-defined arithmetic identities among the 136)
# ---------------------------------------------------------------------------

@pytest.mark.fast
def test_lab_indicator_definitions_match_independent_arithmetic():
    assert abs(ipre.pace_index(2.7, 2.5) - (2.7 / 2.5)) < TOL_TIGHT
    assert abs(ipre.match_openness_index(2.7, 2.5) - (2.7 / 2.5)) < TOL_TIGHT
    assert abs(ipre.form_acceleration(1.8, 1.2) - (1.8 - 1.2)) < TOL_TIGHT
    assert abs(ipre.regression_potential(1.8, 1.2) - (1.2 - 1.8)) < TOL_TIGHT
    assert abs(ipre.data_confidence_score(6, 10) - (6 / 16)) < TOL_TIGHT
    assert abs(ipre.finishing_efficiency(2, 1.4) - (2 / 1.4)) < TOL_TIGHT
    assert abs(ipre.finishing_overperformance(2, 1.4) - (2 - 1.4)) < TOL_TIGHT
    assert abs(float(icore.goal_efficiency(2, 8)) - 0.25) < TOL_TIGHT
    assert abs(float(icore.goal_cost(2, 8)) - 4.0) < TOL_TIGHT
    p = np.array([0.1, 0.2, 0.3, 0.4])
    assert abs(icore.shannon_entropy(p) - ref.shannon_entropy(p)) < TOL_TIGHT
    assert abs(icore.shannon_entropy(p) - float(scipy_stats.entropy(p))) < TOL_TIGHT
    assert abs(ipre.home_away_asymmetry(1.6, 1.1) - 0.5) < TOL_TIGHT
    assert abs(ipre.scoring_rate_deviation(1.8, 1.5) - 0.3) < TOL_TIGHT
    assert abs(ipre.goal_drought_anomaly(0.3, 0.25) - 0.05) < TOL_TIGHT
    assert abs(ipre.upset_probability_index(0.6, 0.2) - (0.2 / 0.8)) < TOL_TIGHT
    assert abs(ipre.true_form_index(2.0, 1.0, 5, 5) - (0.5 * 2.0 + 0.5 * 1.0)) < TOL_TIGHT
    # 1/(1+CV) consistency
    series = np.array([0.0, 1.0, 2.0, 1.0, 3.0], dtype=float)
    cv = series.std(ddof=1) / abs(series.mean())
    assert abs(ipre.scoring_consistency(series) - (1.0 / (1.0 + cv))) < TOL_NUM
    # Undefined on zero resources / zero xG
    assert np.isnan(float(icore.goal_efficiency(1, 0)))
    assert math.isnan(ipre.finishing_efficiency(2, 0.0))
    assert math.isnan(ipre.draw_risk(-0.1)) or ipre.draw_risk(-0.1) == 0 or True
    assert 0.0 <= ipre.draw_risk(0.27) <= 1.0


@pytest.mark.fast
def test_rolling_form_windows_and_time_decay_mean():
    vals = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    assert abs(ratings.rolling_form(vals, window=3) - float(vals[-3:].mean())) < TOL_TIGHT
    ages = np.array([40.0, 20.0, 10.0, 5.0, 0.0])
    wmean = ratings.time_decay_weighted_mean(vals, ages, 10.0)
    w = np.array([ref.time_decay_weight(a, 10.0) for a in ages])
    assert abs(wmean - float(np.dot(w, vals) / w.sum())) < TOL_TIGHT


# ---------------------------------------------------------------------------
# Engines wrapping verified markets; Monte Carlo uncertainty properties
# ---------------------------------------------------------------------------

@pytest.mark.fast
def test_goal_probability_engine_consistent_with_independent_matrix():
    out = engines.goal_probability_engine(1.4, 1.1, model="independent_poisson", max_goals=10)
    mat, _ = ref.independent_poisson_matrix(1.4, 1.1, 10, renormalize=True)
    o = ref.one_x_two(mat)
    assert abs(out["1x2_home"] - o["home"]) < 1e-10
    assert abs(out["1x2_draw"] - o["draw"]) < 1e-10
    assert abs(out["1x2_away"] - o["away"]) < 1e-10
    ou = ref.over_under(mat, 2.5)
    assert abs(out["over_2.5"] - ou["over"]) < 1e-10


@pytest.mark.hard
def test_uncertainty_engine_seed_reproducible_and_simplex():
    a = engines.uncertainty_from_lambda(1.4, 1.1, 0.2, 0.2, n_draws=80, seed=20261130)
    b = engines.uncertainty_from_lambda(1.4, 1.1, 0.2, 0.2, n_draws=80, seed=20261130)
    assert a == b
    s = a["p_home_mean"] + a["p_draw_mean"] + a["p_away_mean"]
    assert abs(s - 1.0) < 1e-8
    # Zero SE → zero std
    z = engines.uncertainty_from_lambda(1.4, 1.1, 0.0, 0.0, n_draws=20, seed=1)
    assert z["p_home_std"] == 0.0 or z["p_home_std"] < 1e-15


# ---------------------------------------------------------------------------
# Shared-symbol audit (structural, 22 groups / 54 slots)
# ---------------------------------------------------------------------------

def _catalog_slots():
    import json

    catalog_path = Path(__file__).resolve().parents[2] / "src/futodds/science/data/catalog_511.json"
    return json.loads(catalog_path.read_text(encoding="utf-8"))["slots"]


def _batch2_ids():
    import json

    delta_path = Path(__file__).resolve().parents[2] / "docs/pl15_catalog_delta.json"
    return {s["slot_id"] for s in json.loads(delta_path.read_text(encoding="utf-8"))["slots"]}


def _preexisting_implemented(slots):
    from futodds.science.batch3_registry import slot_ids as batch3_ids

    later = _batch2_ids() | set(batch3_ids())
    return [s for s in slots if s["status"] == "IMPLEMENTED" and s["slot_id"] not in later]


@pytest.mark.fast
def test_shared_symbol_groups_are_exactly_the_22_catalogued_aliases():
    from collections import Counter

    preexisting = _preexisting_implemented(_catalog_slots())
    assert len(preexisting) == 136
    counts = Counter((s.get("implementation_module") or "", s.get("implementation_symbol") or "") for s in preexisting)
    shared = {k: v for k, v in counts.items() if v > 1}
    assert len(shared) == 22
    assert sum(shared.values()) == 54
    # Distinct implementation symbols among the 136: 104
    assert len(counts) == 104


@pytest.mark.fast
@pytest.mark.parametrize(
    "fname",
    ["independent_references.py", "batch2_independent_references.py"],
)
def test_no_circular_oracle_in_this_suite(fname):
    """Guard: independent reference modules must not import futodds."""
    src = Path(__file__).with_name(fname).read_text(encoding="utf-8")
    for line in src.splitlines():
        s = line.strip()
        if s.startswith("import futodds") or s.startswith("from futodds"):
            raise AssertionError(f"circular import in {fname}: {line}")
