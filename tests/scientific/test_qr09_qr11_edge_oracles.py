"""Independent synthetic reference checks for E08 QR09–QR11."""
from decimal import Decimal, localcontext
from fractions import Fraction
import math
from unittest.mock import patch

import numpy as np
import pytest

from futodds.science import quant_research as qr
from futodds.science.b3_common import ScienceBatch3Error


def _gamma_reference(counts, prior_shape, prior_rate):
    """Integer-shape unit-exposure conjugacy and Gamma integral using factorials."""
    total, n = sum(counts), len(counts)
    shape, rate = prior_shape + total, prior_rate + n
    exact_evidence = Fraction(math.factorial(shape - 1), math.factorial(prior_shape - 1))
    exact_evidence *= Fraction(prior_rate ** prior_shape, rate ** shape)
    return float(Fraction(shape, rate)), math.sqrt(shape) / rate, math.log(float(exact_evidence))


@pytest.mark.parametrize("counts,a0,b0,seed", [([0] * 5, 3, 2, 17), ([2, 0, 3, 1, 4], 2, 3, 19)])
def test_qr09_gamma_moments_and_relative_evidence(counts, a0, b0, seed):
    mean, sd, log_rel = _gamma_reference(counts, a0, b0)
    actual = qr.smc_tempered_poisson_rate(counts, a0=a0, b0=b0, n_particles=12_000,
                                         n_temps=24, seed=seed)
    assert actual["posterior_mean"] == pytest.approx(mean, rel=.05)
    assert actual["posterior_sd"] == pytest.approx(sd, rel=.09)
    assert actual["log_evidence_rel"] == pytest.approx(log_rel, abs=.08)
    if any(n > 1 for n in counts):
        full = log_rel - sum(math.log(math.factorial(n)) for n in counts)
        assert abs(actual["log_evidence_rel"] - full) > 1.0


def test_qr09_tiny_rate_sd_is_not_lost_by_squaring():
    fit = qr.smc_tempered_poisson_rate([0], a0=2, b0=1e200,
                                      n_particles=20_000, n_temps=8, seed=8)
    mean, sd = 2e-200, math.sqrt(2) * 1e-200
    assert fit["posterior_mean"] == pytest.approx(mean, rel=.05, abs=0)
    assert fit["posterior_sd"] == pytest.approx(sd, rel=.07, abs=0)


def test_qr09_seed_repeatability_and_unrepresentable_prior():
    opts = dict(n_particles=1500, n_temps=12, seed=42)
    a = qr.smc_tempered_poisson_rate([0, 1, 3], **opts)
    assert a == qr.smc_tempered_poisson_rate([0, 1, 3], **opts)
    assert a != qr.smc_tempered_poisson_rate([0, 1, 3], **(opts | {"seed": 43}))
    with pytest.raises(ScienceBatch3Error, match="prior scale"):
        qr.smc_tempered_poisson_rate([0], b0=5e-324)
    with pytest.raises(ScienceBatch3Error, match="n_particles"):
        qr.smc_tempered_poisson_rate([0], n_particles=1)
    with pytest.raises(ScienceBatch3Error, match="counts must be real"):
        qr.smc_tempered_poisson_rate(np.array([1 + 1j], dtype=object))


@pytest.mark.parametrize("counts,a0,b0,seed", [([0] * 5, 3, 2, 5), ([2, 0, 3, 1, 4], 2, 3, 23)])
def test_qr10_gamma_moments_require_log_rate_jacobian(counts, a0, b0, seed):
    mean, sd, _ = _gamma_reference(counts, a0, b0)
    actual = qr.metropolis_poisson_rate(counts, a0=a0, b0=b0, n_iter=24_000,
                                       burn=4_000, step=.55, seed=seed)
    assert actual["draws"].shape == (20_000,)
    assert 0 < actual["acceptance"] < 1 and np.all(actual["draws"] > 0)
    assert actual["posterior_mean"] == pytest.approx(mean, rel=.05)
    assert actual["posterior_sd"] == pytest.approx(sd, rel=.1)


def test_qr10_seed_repeatability_and_overflow_proposals_rejected():
    opts = dict(n_iter=1200, burn=200, step=.5, seed=8)
    a = qr.metropolis_poisson_rate([0, 2, 1], **opts)
    b = qr.metropolis_poisson_rate([0, 2, 1], **opts)
    np.testing.assert_array_equal(a["draws"], b["draws"])
    assert a["acceptance"] == b["acceptance"]
    c = qr.metropolis_poisson_rate([0, 2, 1], **(opts | {"seed": 9}))
    assert not np.array_equal(a["draws"], c["draws"])

    class FixedProposals:
        def __init__(self):
            self.shifts = iter((1e308, -1e308, 0.0, 0.0))

        def normal(self, *args):
            return next(self.shifts)

        def random(self):
            return .5

    with patch.object(qr.np.random, "default_rng", return_value=FixedProposals()):
        actual = qr.metropolis_poisson_rate([1], n_iter=4, burn=0)
    assert actual["acceptance"] == .5
    np.testing.assert_array_equal(actual["draws"], np.ones(4))


def test_qr10_tiny_draw_sd_matches_decimal_moment():
    class FixedProposals:
        def __init__(self):
            self.shifts = iter((-458., .10, -.15, .20))

        def normal(self, *args):
            return next(self.shifts)

        def random(self):
            return .5

    with patch.object(qr.np.random, "default_rng", return_value=FixedProposals()):
        actual = qr.metropolis_poisson_rate([0], a0=2, b0=1e200, n_iter=4, burn=0)
    # Verify the realized chain and evaluate its SD independently in Decimal.
    assert actual["acceptance"] == 1
    with localcontext() as ctx:
        ctx.prec = 100
        ln_start = Decimal(float(.1)).ln()
        loc = ln_start
        expected = []
        for step in (-458., .10, -.15, .20):
            loc += Decimal(step)
            expected.append(loc.exp())
        mean = sum(expected) / 4
        sd = (sum((item - mean) ** 2 for item in expected) / 3).sqrt()
    np.testing.assert_allclose(actual["draws"], list(map(float, expected)), rtol=8e-14, atol=0)
    assert actual["posterior_mean"] == pytest.approx(float(mean), rel=8e-14, abs=0)
    assert actual["posterior_sd"] == pytest.approx(float(sd), rel=8e-13, abs=0)


def _normal_gamma_fraction_reference(data, mu0, lambda0, a0, b0):
    """Solve exact rational joint quadratic and mean-field first moments."""
    x = [Fraction(t) for t in data]
    m, l, a, b = map(Fraction, (mu0, lambda0, a0, b0))
    k = l + len(x)
    h = sum(x) + l * m
    quadratic = sum(t * t for t in x) + l * m * m - h * h / k
    alpha = a + Fraction(len(x) + 1, 2)
    beta_const = b + quadratic / 2
    expected_tau = (alpha - Fraction(1, 2)) / beta_const
    return dict(mu_mean=float(h / k), mu_precision=float(k * expected_tau),
                tau_shape=float(alpha), tau_rate=float(alpha / expected_tau),
                tau_mean=float(expected_tau))


@pytest.mark.parametrize("shift", [0, 10**9, -(10**9)])
def test_qr11_fraction_oracle_at_centered_and_translated_origins(shift):
    data = [shift - 3, shift, shift + 1, shift + 7]
    params = dict(mu0=shift + 2, lambda0=1.5, a0=2.25, b0=.875)
    expected = _normal_gamma_fraction_reference(data, **params)
    actual = qr.cavi_normal_gamma(data, **params)
    assert actual["mu_mean"] == pytest.approx(expected["mu_mean"], rel=0,
                                             abs=max(1e-14, math.ulp(float(shift))))
    for field in ("mu_precision", "tau_shape", "tau_rate", "tau_mean"):
        assert actual[field] == pytest.approx(expected[field], rel=2e-14)
    assert actual["tau_mean"] == pytest.approx(actual["tau_shape"] / actual["tau_rate"], rel=1e-14)


def test_qr11_subnormal_prior_weight_retains_large_offset_contribution():
    data = [1e150, 1e150]
    params = dict(mu0=0, lambda0=5e-324, a0=1, b0=1e-30)
    expect = _normal_gamma_fraction_reference(data, **params)
    got = qr.cavi_normal_gamma(data, **params)
    for field in expect:
        assert got[field] == pytest.approx(expect[field], rel=2e-14)


@pytest.mark.parametrize("data,mu0,lambda0", [
    ([0, 1], 1e150, 5e-324),
    ([0, 0], 1e150, 5e-324),
    ([-1e154, 1e154], .25, 1.0),
])
def test_qr11_prior_offset_does_not_replace_data_location_or_dispersion(data, mu0, lambda0):
    params = dict(mu0=mu0, lambda0=lambda0, a0=1, b0=1)
    expected = _normal_gamma_fraction_reference(data, **params)
    actual = qr.cavi_normal_gamma(data, **params)
    for field in expected:
        assert actual[field] == pytest.approx(expected[field], rel=2e-14, abs=0)


def test_qr11_nonconvergence_invalid_prior_or_overflow_is_not_a_posterior():
    with pytest.raises(ScienceBatch3Error, match="did not converge"):
        qr.cavi_normal_gamma([-3, 0, 2, 9], max_iter=1)
    with pytest.raises(ScienceBatch3Error, match="mu0 must be finite"):
        qr.cavi_normal_gamma([0, 1], mu0=math.inf)
    with pytest.raises(ScienceBatch3Error, match="tol"):
        qr.cavi_normal_gamma([0, 1], tol=0)
    with pytest.raises(ScienceBatch3Error, match="must be real"):
        qr.cavi_normal_gamma(np.array([1 + 1j, .5], dtype=object))
    with pytest.raises(ScienceBatch3Error, match="not representable"):
        qr.cavi_normal_gamma([-1e308, 1e308])
