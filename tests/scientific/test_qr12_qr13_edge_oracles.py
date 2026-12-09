"""Independent dense-GP and GPD numerical references (synthetic only)."""
import math
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import pytest
from scipy import stats

from futodds.science import quant_research as qr
from futodds.science.b3_common import ScienceBatch3Error


def _dense_gp_reference(times, values, variance, length, noise):
    """Construct covariance elementwise; score with determinant and dense solve."""
    k = np.array([[variance * math.exp(-((float(a) - float(b)) / length) ** 2 / 2)
                   + (noise ** 2 if i == j else 0)
                   for j, b in enumerate(times)] for i, a in enumerate(times)])
    centered = np.asarray(values) - math.fsum(values) / len(values)
    sign, logdet = np.linalg.slogdet(k)
    assert sign > 0
    return -.5 * (centered @ np.linalg.solve(k, centered) + logdet + len(values) * math.log(2 * math.pi))


def test_qr12_actual_fit_rechecked_against_dense_covariance():
    t = np.linspace(0, 4, 9)
    y = np.sin(t) + np.array([.03, -.02, .01, 0., -.01, .02, -.03, .01, 0.])
    initial = (.8, 1.2, .15)
    got = qr.gp_fit_hyperparameters(t, y, init=initial)
    params = [got[k] for k in ("variance", "length_scale", "noise")]
    assert got["log_marginal_likelihood"] == pytest.approx(
        _dense_gp_reference(t, y, *params), rel=2e-10, abs=1e-10)
    assert got["log_marginal_likelihood"] >= _dense_gp_reference(t, y, *initial)


def test_qr12_repeated_times_rank_one_analytic_and_reported_loss_is_not_trusted():
    # K = v 11' + s²I. Centered observations live in the s² eigenspace.
    n, v, s = 4, .75, .3
    y = [-1., 1., 2., -2.]
    logpar = np.log([v, 3., s])
    with patch.object(qr.optimize, "minimize", return_value=SimpleNamespace(
        success=True, x=logpar, fun=-99_999.
    )):
        got = qr.gp_fit_hyperparameters([4.] * n, y, init=(v, 3., s))
    analytic = -.5 * (sum(i*i for i in y) / (s*s) + (n-1) * math.log(s*s)
                       + math.log(s*s + n*v) + n * math.log(2*math.pi))
    assert got["log_marginal_likelihood"] == pytest.approx(analytic, rel=2e-14)


def test_qr12_rejects_unsuccessful_ill_conditioned_and_invalid_fit():
    for candidate in (SimpleNamespace(success=False, x=np.zeros(3), fun=0.),
                      SimpleNamespace(success=True, x=np.array([12., 12., -12.]), fun=0.)):
        with patch.object(qr.optimize, "minimize", return_value=candidate):
            with pytest.raises(ScienceBatch3Error, match="successful numerically stable"):
                qr.gp_fit_hyperparameters([0.] * 4, [1.] * 4, init=(1., 1., 1.))
    with pytest.raises(ScienceBatch3Error, match="must be real"):
        qr.gp_fit_hyperparameters([1j, 2, 3], [1., 2., 3.])
    with pytest.raises(ScienceBatch3Error, match="not numerically representable"):
        qr.gp_fit_hyperparameters([0., 1., 2.], [1e308, -1e308, 0.])


@pytest.mark.parametrize("shape", [0., .3, -.25])
def test_qr13_actual_fit_strict_threshold_and_scipy_likelihood(shape):
    u = 2.
    excess = stats.genpareto.ppf(np.linspace(.005, .995, 100), shape, scale=1.5)
    sample = np.r_[u-3, u, u, u+excess]
    fit = qr.gpd_peaks_over_threshold_fit(sample, u)
    assert fit["n_exceed"] == 100
    assert fit["exceedance_rate"] == pytest.approx(100/103)
    actual_excess = sample[sample > u] - u
    ref_shape, _, ref_scale = stats.genpareto.fit(actual_excess, floc=0)
    oracle = stats.genpareto.logpdf(actual_excess, fit["xi"], scale=fit["sigma"]).sum()
    assert fit["xi"] == pytest.approx(ref_shape, abs=1e-4)
    assert fit["sigma"] == pytest.approx(ref_scale, rel=2e-4)
    assert fit["loglik"] == pytest.approx(oracle, abs=2e-10)


@pytest.mark.parametrize("shape", [-1e-14, 0., 1e-14])
def test_qr13_log1p_near_exponential_uses_actual_likelihood(shape):
    unit = np.array([1e-20, .1, .6, 1.])
    sigma = 1.5
    computed = qr._qr_gpd_negative_loglik(unit, shape, math.log(sigma))
    independent = -stats.genpareto.logpdf(unit, shape, scale=sigma).sum()
    assert computed == pytest.approx(independent, rel=2e-14, abs=1e-14)


def test_qr13_scale_equivariance_with_tail_likelihood_recomputed():
    sample = stats.genpareto.ppf(np.linspace(.005, .995, 100), .2, scale=1.2)
    base = qr.gpd_peaks_over_threshold_fit(sample, 0.)
    groot = 1e200
    fit = qr.gpd_peaks_over_threshold_fit(sample * groot, 0.)
    assert fit["xi"] == pytest.approx(base["xi"], abs=2e-7)
    assert fit["sigma"] / groot == pytest.approx(base["sigma"], rel=2e-7)
    assert fit["loglik"] == pytest.approx(base["loglik"] - sample.size * math.log(groot),
                                        rel=0, abs=1e-8)


def test_qr13_rejects_bad_threshold_support_and_failed_fit():
    sample = np.arange(20., dtype=float)
    for u in (-np.inf, np.nan, np.inf, np.complex128(0)):
        with pytest.raises(ScienceBatch3Error, match="threshold"):
            qr.gpd_peaks_over_threshold_fit(sample, u)
    with pytest.raises(ScienceBatch3Error, match="nonconstant"):
        qr.gpd_peaks_over_threshold_fit(np.ones(20), 0.)
    with pytest.raises(ScienceBatch3Error, match="representable"):
        qr.gpd_peaks_over_threshold_fit(np.arange(20.) * 1e306 + 1e308, -1e308)
    assert qr._qr_gpd_negative_loglik(np.array([1.]), -.5, math.log(.5)) == math.inf
    with patch.object(qr.optimize, "minimize", return_value=SimpleNamespace(
        success=False, x=np.zeros(2), fun=0.
    )):
        with pytest.raises(ScienceBatch3Error, match="successful finite"):
            qr.gpd_peaks_over_threshold_fit(sample, 0.)
