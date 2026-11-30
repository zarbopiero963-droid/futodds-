"""FAST unit tests for Batch 3B slots: one pytest node per slot (synthetic data)."""

from __future__ import annotations

import math

import numpy as np
import pytest

from futodds.science import analytics_engines as an
from futodds.science import batch3_registry as reg
from futodds.science import odds_pricing_b3 as op
from futodds.science import quant_research as qr
from futodds.science import scientific_discovery as sd
from futodds.science import stat_physics as sp
from tests.science.batch3_fixtures import simplex_ok

pytestmark = pytest.mark.fast
UNIT: dict[str, callable] = {}


def unit(sid):
    def deco(f):
        UNIT[sid] = f
        return f
    return deco


# ---------------------------------------------------------------- QR
@unit("QR01")
def _qr01():
    t = qr.nonhomogeneous_poisson_thinning(lambda s: 0.02 + 0.0004 * s, 0.06, 90.0, seed=1)
    assert np.all(np.diff(t) >= 0) and np.all((t >= 0) & (t <= 90))


@unit("QR02")
def _qr02():
    lam = qr.lyapunov_exponent_1d(lambda x: 0.5 * x + 0.1, lambda x: 0.5, 0.3, n=500)
    assert lam == pytest.approx(math.log(0.5))


@unit("QR03")
def _qr03():
    m = qr.information_measures([0.5, 0.3, 0.2], [0.5, 0.3, 0.2])
    assert m["kl"] == pytest.approx(0, abs=1e-12) and m["js"] == pytest.approx(0, abs=1e-12)
    assert qr.mutual_information(np.outer([0.4, 0.6], [0.3, 0.7])) == pytest.approx(0, abs=1e-12)


@unit("QR04")
def _qr04():
    r = qr.max_entropy_count_distribution(2.5, 15)
    k = np.arange(16)
    assert simplex_ok(r["pmf"]) and float(k @ r["pmf"]) == pytest.approx(2.5, abs=1e-9)
    assert np.all(np.diff(r["pmf"]) < 0)  # mean below midpoint ⇒ θ > 0, decreasing


@unit("QR05")
def _qr05():
    times = [5.0, 12.0, 13.0, 40.0, 41.0, 41.5, 80.0]
    l0 = qr.hawkes_exp_loglik(times, 90.0, 0.05, 0.0, 1.0)
    assert l0 == pytest.approx(7 * math.log(0.05) - 0.05 * 90)  # α=0 ⇒ homogeneous Poisson
    assert qr.hawkes_exp_intensity(41.6, times, 0.05, 0.3, 1.0) > 0.05


@unit("QR06")
def _qr06():
    p = qr.cox_gamma_poisson_pmf(np.arange(60), 3.0, 2.0, 1.0)
    assert p.sum() == pytest.approx(1, abs=1e-10) and float(np.arange(60) @ p) == pytest.approx(1.5, abs=1e-8)


@unit("QR07")
def _qr07():
    pi, A, B = [0.6, 0.4], [[0.9, 0.1], [0.2, 0.8]], [[0.8, 0.2], [0.3, 0.7]]
    r = qr.hmm_forward_backward(pi, A, B, [0, 0, 1, 1, 1])
    assert simplex_ok(r["posterior"]) and r["loglik"] < 0
    assert len(qr.hmm_viterbi(pi, A, B, [0, 0, 1, 1, 1])["path"]) == 5


@unit("QR08")
def _qr08():
    y = np.array([0.1, 0.4, 0.2, -0.3, 0.0])
    r = qr.bootstrap_particle_filter(y, a=0.9, q=0.1, r=0.2, m0=0.0, p0=1.0, n_particles=500, seed=2)
    assert r["mean"].shape == (5,) and np.all(r["var"] > 0) and math.isfinite(r["loglik"])


@unit("QR09")
def _qr09():
    r = qr.smc_tempered_poisson_rate([1, 2, 0, 3, 1], n_particles=1000, n_temps=10, seed=0)
    assert 0.5 < r["posterior_mean"] < 3 and r["posterior_sd"] > 0


@unit("QR10")
def _qr10():
    r = qr.metropolis_poisson_rate([1, 2, 0, 3, 1], n_iter=4000, burn=500, seed=0)
    assert 0.1 < r["acceptance"] < 0.95 and np.all(r["draws"] > 0)


@unit("QR11")
def _qr11():
    x = np.random.default_rng(3).normal(1.0, 0.5, 200)
    r = qr.cavi_normal_gamma(x)
    assert r["mu_mean"] == pytest.approx(x.mean(), abs=0.02) and r["tau_mean"] == pytest.approx(1 / x.var(), rel=0.15)


@unit("QR12")
def _qr12():
    t = np.arange(20.0)
    y = np.sin(t / 3) + np.random.default_rng(0).normal(0, 0.1, 20)
    r = qr.gp_fit_hyperparameters(t, y, init=(1.0, 3.0, 0.1))
    assert all(r[k] > 0 for k in ("variance", "length_scale", "noise")) and math.isfinite(r["log_marginal_likelihood"])


@unit("QR13")
def _qr13():
    x = np.random.default_rng(1).exponential(1.0, 3000)
    r = qr.gpd_peaks_over_threshold_fit(x, 1.0)
    assert abs(r["xi"]) < 0.1 and r["sigma"] == pytest.approx(1.0, rel=0.1)  # exponential ⇒ ξ=0, σ=1


@unit("QR14")
def _qr14():
    y, t = np.array([3.0, 1, 3, 1]), np.array([1, 0, 1, 0])
    r = qr.ipw_average_treatment_effect(y, t, [0.5] * 4)
    assert r["ate_ipw"] == pytest.approx(2.0)


@unit("QR15")
def _qr15():
    w = qr.project_to_simplex([0.5, 1.2, -0.3])
    assert simplex_ok(w) and np.allclose(qr.project_to_simplex([0.2, 0.3, 0.5]), [0.2, 0.3, 0.5])
    target = np.array([0.1, 0.6, 0.3])
    x = qr.projected_gradient_simplex(lambda v: 2 * (v - target), [1 / 3] * 3)
    np.testing.assert_allclose(x, target, atol=1e-8)


# ---------------------------------------------------------------- OP
@unit("OP02")
def _op02():
    p = np.array([0.5, 0.3, 0.2])
    for m in ("proportional", "additive", "power"):
        b = op.apply_margin(p, 0.06, method=m)
        assert b["implied"].sum() == pytest.approx(1.06, abs=1e-9)
        np.testing.assert_allclose(b["decimal_odds"], 1 / b["implied"])


@unit("OP05")
def _op05():
    r = op.piecewise_constant_intensity([3, 10, 50, 60, 88], [10.0, 20.0], [0, 45, 90])
    np.testing.assert_allclose(r["rate"], [0.2, 0.15])
    assert np.all(r["ci_low"] < r["rate"]) and np.all(r["rate"] < r["ci_high"])


@unit("OP06")
def _op06():
    r = op.stochastic_intensity_total_goals(2.6, 0.2, 2.5)
    r0 = op.stochastic_intensity_total_goals(2.6, 0.0, 2.5)
    assert r["p_over"] + r["p_under"] == pytest.approx(1) and r["variance"] > r0["variance"] == pytest.approx(2.6)


@unit("OP09")
def _op09():
    r = op.poisson_over_sensitivity(2.6, 2.5)
    assert r["dp_dlambda"] > 0 and r["dodds_dlambda"] < 0
    J = op.market_sensitivities(1.5, 1.1)["jacobian"]
    assert J.shape == (5, 2) and J[0, 0] > 0 and J[2, 0] < 0
    np.testing.assert_allclose(J[:3].sum(axis=0), 0, atol=1e-7)


@unit("OP10")
def _op10():
    r = op.cross_market_consistency([0.46424418578271265, 0.2576672147780493, 0.2780885994392378], 0.481570424059928)
    assert r["lambda_home"] == pytest.approx(1.5, abs=1e-6) and r["rmse"] < 1e-8


@unit("OP11")
def _op11():
    r = op.market_implied_correlation([0.45, 0.27, 0.28], 0.52, 0.5)
    assert r["lambda_home"] > 0 and r["lambda_away"] > 0 and -1 <= r["goal_correlation"] <= 1


@unit("OP12")
def _op12():
    r0 = op.fair_odds_uncertainty(1.5, 1.1, np.zeros((2, 2)))
    r1 = op.fair_odds_uncertainty(1.5, 1.1, np.eye(2) * 0.01)
    assert np.allclose(r0["se_prob"], 0) and np.all(r1["se_prob"] > 0) and np.all(r1["se_fair_odds"] > 0)


# ---------------------------------------------------------------- SP
@unit("SP01")
def _sp01():
    r = sp.hurst_rescaled_range(np.random.default_rng(0).normal(size=2048))
    assert 0.4 < r["hurst"] < 0.7


@unit("SP02")
def _sp02():
    assert sp.linear_system_stability([[0.5, 0.1], [0, 0.3]])["stable"]
    assert not sp.linear_system_stability([[1.1, 0], [0, 0.2]])["stable"]
    assert sp.linear_system_stability([[-1, 0], [0, -2]], discrete=False)["stable"]


@unit("SP03")
def _sp03():
    x = np.r_[np.random.default_rng(0).poisson(1, 60), np.random.default_rng(1).poisson(6, 40)]
    r = sp.bocpd_poisson(x, hazard=1 / 100)
    R = r["run_length_posterior"]
    assert np.allclose(np.nansum(R, axis=1), 1) and r["map_run_length"][-1] < 45


@unit("SP04")
def _sp04():
    h = sp.rolling_outcome_entropy([0, 1, 2] * 10, 3, window=3)
    assert np.all(np.isnan(h[:3])) and np.allclose(h[3:], math.log(3))
    h1 = sp.rolling_outcome_entropy([0] * 10, 3, window=4)
    assert np.allclose(h1[4:], 0)


@unit("SP05")
def _sp05():
    r = sp.boltzmann_distribution([0.0, 1.0, 2.0], 1e6)
    np.testing.assert_allclose(r["p"], 1 / 3, atol=1e-6)
    assert sp.boltzmann_distribution([0.0, 1.0], 1e-3)["p"][0] == pytest.approx(1)


@unit("SP06")
def _sp06():
    W = np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0.0]])
    np.testing.assert_allclose(sp.pagerank(W), 1 / 3)


@unit("SP07")
def _sp07():
    r = sp.detrended_fluctuation_analysis(np.random.default_rng(0).normal(size=4096))
    assert 0.4 < r["alpha"] < 0.6


@unit("SP08")
def _sp08():
    assert sp.brownian_goal_difference(0.0, 1.5)["p_home_ahead"] == pytest.approx(0.5)
    assert sp.brownian_goal_difference(0.3, 1.5)["p_home_ahead"] > 0.5


@unit("SP09")
def _sp09():
    rng = np.random.default_rng(0)
    x = np.zeros(3000)
    for i in range(1, 3000):
        x[i] = 0.2 + 0.8 * x[i - 1] + rng.normal(0, 0.1)
    r = sp.ou_ar1_fit(x)
    assert r["phi"] == pytest.approx(0.8, abs=0.03) and r["mu"] == pytest.approx(1.0, abs=0.05) and r["mean_reverting"]


@unit("SP10")
def _sp10():
    x = np.random.default_rng(0).normal(size=64)
    r = sp.haar_wavelet_decomposition(x, 3)
    np.testing.assert_allclose(sp.haar_wavelet_reconstruct(r["approximation"], r["details"]), x, atol=1e-12)


# ---------------------------------------------------------------- SD
@unit("SD01")
def _sd01():
    x = np.linspace(0.5, 3, 80)
    y = 2 * x**2 + np.random.default_rng(0).normal(0, 0.05, 80)
    r = sd.symbolic_regression_search(x, y, max_terms=2)
    assert "x^2" in r["best"]["terms"]


@unit("SD02")
def _sd02():
    x = np.linspace(-1, 1, 40)
    y = x * x + x
    r = sd.genetic_programming_regression(x, y, population=60, generations=10, seed=1)
    r2 = sd.genetic_programming_regression(x, y, population=60, generations=10, seed=1)
    assert r["fitness"] < np.var(y) and r["fitness"] == r2["fitness"]
    assert np.all(np.isfinite(r["predict"](x)))


@unit("SD03")
def _sd03():
    r = sd.benjamini_hochberg([0.001, 0.008, 0.039, 0.041, 0.042, 0.06, 0.074, 0.205], q=0.05)
    assert r["reject"].tolist() == [True, True, False, False, False, False, False, False]


@unit("SD04")
def _sd04():
    out = sd.run_experiment_grid(lambda a, b, seed: {"v": a * b + seed % 7}, {"a": [1, 2], "b": [3]})
    assert len(out) == 2 and out[0]["config_sha256"] != out[1]["config_sha256"]


@unit("SD05")
def _sd05():
    r = sd.local_elasticities(lambda z: 3 * z[0] ** 2 / z[1], [1.5, 2.0])
    np.testing.assert_allclose(r["elasticity"], [2, -1], atol=1e-6)


@unit("SD06")
def _sd06():
    r = sd.sobol_indices(lambda X: X[:, 0] + 0 * X[:, 1], [[0, 1], [0, 1]], n=20000)
    assert r["first_order"][0] == pytest.approx(1, abs=0.03) and abs(r["total"][1]) < 1e-9


@unit("SD07")
def _sd07():
    ei = sd.expected_improvement([0.0, 1.0], [1e-12, 1e-12], 0.5)
    np.testing.assert_allclose(ei, [0.5, 0.0], atol=1e-9)
    bo = sd.bayesian_optimization_1d(lambda z: (z - 0.7) ** 2, 0, 1, n_iter=10, seed=0)
    assert bo["x_best"] == pytest.approx(0.7, abs=0.05)


@unit("SD08")
def _sd08():
    X = np.c_[np.ones(6), np.arange(6.0)]
    assert sd.poisson_glm_identifiability(X, [0.1, 0.2])["identifiable"]
    assert not sd.poisson_glm_identifiability(np.c_[X, 2 * X[:, 1]], [0.1, 0.2, 0.0])["identifiable"]


@unit("SD09")
def _sd09():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(400, 1))
    y = (rng.random(400) < 1 / (1 + np.exp(-3 * X[:, 0]))).astype(int)

    def pred(Z):
        p = 1 / (1 + np.exp(-3 * Z[:, 0]))
        return np.c_[1 - p, p]
    r = sd.robustness_lab(pred, X, y, noise_levels=(0.0, 0.5, 1.0))
    d = r["degradation"]
    assert d[0.0] == pytest.approx(0, abs=1e-12) and d[1.0] > d[0.5] > 0


@unit("SD10")
def _sd10():
    r = sd.score_distribution_gof([30, 40, 20, 10], [0.3, 0.4, 0.2, 0.1])
    assert r["chi2"] == pytest.approx(0) and r["p_value"] == pytest.approx(1)


# ---------------------------------------------------------------- AN
@unit("AN03")
def _an03():
    H = np.random.default_rng(0).normal(size=(50, 3))
    r = an.match_similarity_knn(H, H[7], k=3)
    assert r["indices"][0] == 7 and r["distances"][0] == pytest.approx(0, abs=1e-8)


@unit("AN04")
def _an04():
    rows = an.scenario_simulation(1.5, 1.1, [0.8, 1.0, 1.2], [1.0])
    assert [r["home"] for r in rows] == sorted(r["home"] for r in rows)
    assert all(r["home"] + r["draw"] + r["away"] == pytest.approx(1, abs=1e-6) for r in rows)


@unit("AN05")
def _an05():
    r = an.frequent_patterns([["a", "b"], ["a"], ["b", "c"]], min_support=0.3)
    assert r["itemsets"][("a",)] == pytest.approx(2 / 3)
    rule = [x for x in r["rules"] if x["antecedent"] == ("c",)][0]
    assert rule["confidence"] == pytest.approx(1.0) and rule["lift"] == pytest.approx(1.5)


@unit("AN06")
def _an06():
    r = an.robust_anomaly_scores([1.0, 1.1, 0.9, 1.05, 0.95, 10.0])
    assert r["anomaly"].tolist() == [False] * 5 + [True]


@unit("AN07")
def _an07():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(2000, 2))
    y = (X[:, 1] > 0).astype(int)
    r = an.mutual_information_ranking(X, y)
    assert r["ranking"][0] == 1 and r["mutual_information"][1] > 0.4


@unit("AN08")
def _an08():
    rng = np.random.default_rng(0)
    p = rng.uniform(0.05, 0.95, 5000)
    y = (rng.random(5000) < p).astype(int)
    r = an.calibration_slope_intercept(p, y)
    assert abs(r["intercept"]) < 4 * r["se_intercept"] and abs(r["slope"] - 1) < 4 * r["se_slope"]


@unit("AN09")
def _an09():
    x = np.r_[np.zeros(30), np.full(20, 2.0)]
    r = an.cusum_regime_detector(x, target_mean=0.0, sd=1.0)
    assert 30 <= r["first_alarm"] <= 35 and np.all(r["s_plus"][:30] == 0)


@unit("AN12")
def _an12():
    r = an.counterfactual_market_delta(1.5, 1.1, 1.5, 1.1)
    assert all(v == pytest.approx(0, abs=1e-15) for v in r["delta"].values())
    r2 = an.counterfactual_market_delta(1.5, 1.1, 1.8, 1.1)
    assert r2["delta"]["home"] > 0 and r2["delta"]["away"] < 0


def test_every_batch3b_slot_has_a_unit_test():
    assert set(UNIT) == {s["slot_id"] for s in reg.SLOTS if s["batch"] == "3B"}


@pytest.mark.parametrize("sid", sorted(UNIT))
def test_slot_unit(sid):
    UNIT[sid]()
