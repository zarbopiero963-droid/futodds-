"""HARD tier for Batch 3B: fail-closed inputs, numerical stress, invariances.

One node per slot. HARD_TESTED is test evidence only; it is not training,
calibration or scientific validation.
"""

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
from futodds.science.b3_common import ScienceBatch3Error

pytestmark = pytest.mark.hard
HARD: dict[str, callable] = {}
E = ScienceBatch3Error
NAN = float("nan")


def hard(sid):
    def deco(f):
        HARD[sid] = f
        return f
    return deco


def raises(fn, *a, **k):
    with pytest.raises((E, ValueError)):
        fn(*a, **k)


@hard("QR01")
def _qr01():
    raises(qr.nonhomogeneous_poisson_thinning, lambda s: 0.1 + 0 * s, 0.0, 90.0)
    raises(qr.nonhomogeneous_poisson_thinning, lambda s: 0.1 + 0 * s, 0.1, -1.0)
    raises(qr.nonhomogeneous_poisson_thinning, lambda s: 0.5 + 0 * s, 0.1, 90.0)  # bound violated
    assert qr.nonhomogeneous_poisson_thinning(lambda s: 0 * s, 0.1, 90.0, seed=3).size == 0


@hard("QR02")
def _qr02():
    raises(qr.lyapunov_exponent_1d, lambda x: x, lambda x: 1.0, NAN)
    raises(qr.lyapunov_exponent_1d, lambda x: x, lambda x: 1.0, 0.1, n=0)
    assert qr.lyapunov_exponent_1d(lambda x: 0.0, lambda x: 0.0, 0.3, n=10) <= -700  # superstable: floored log


@hard("QR03")
def _qr03():
    raises(qr.information_measures, [0.5, 0.5], [0.3, 0.3, 0.4])
    raises(qr.information_measures, [0.5, 0.6], [0.5, 0.5])
    raises(qr.information_measures, [-0.1, 1.1], [0.5, 0.5])
    assert qr.information_measures([1.0, 0.0], [0.0, 1.0])["kl"] == math.inf
    assert qr.information_measures([1.0, 0.0], [0.0, 1.0])["js"] == pytest.approx(math.log(2))
    raises(qr.mutual_information, [[0.5, 0.6]])


@hard("QR04")
def _qr04():
    raises(qr.max_entropy_count_distribution, -0.1, 10)
    raises(qr.max_entropy_count_distribution, 11.0, 10)
    r = qr.max_entropy_count_distribution(5.0, 10)  # midpoint ⇒ uniform
    np.testing.assert_allclose(r["pmf"], 1 / 11, atol=1e-9)


@hard("QR05")
def _qr05():
    raises(qr.hawkes_exp_loglik, [1.0, 0.5], 10.0, 0.1, 0.1, 1.0)  # unsorted
    raises(qr.hawkes_exp_loglik, [1.0, 20.0], 10.0, 0.1, 0.1, 1.0)  # beyond horizon
    raises(qr.hawkes_exp_loglik, [1.0], 10.0, -0.1, 0.1, 1.0)
    raises(qr.hawkes_exp_fit, [1.0], 10.0)
    big = np.cumsum(np.random.default_rng(0).exponential(0.1, 2000))
    assert math.isfinite(qr.hawkes_exp_loglik(big, big[-1] + 1, 5.0, 2.0, 3.0))


@hard("QR06")
def _qr06():
    raises(qr.cox_gamma_poisson_pmf, [1], 0.0, 1.0)
    raises(qr.cox_gamma_poisson_pmf, [-1], 1.0, 1.0)
    raises(qr.cox_gamma_poisson_pmf, [1.5], 1.0, 1.0)
    p = qr.cox_gamma_poisson_pmf(np.arange(400), 1e6, 1e6 / 2.0)  # → Poisson(2)
    assert p.sum() == pytest.approx(1, abs=1e-9) and np.isfinite(p).all()


@hard("QR07")
def _qr07():
    pi, A, B = [0.5, 0.5], [[0.9, 0.1], [0.2, 0.8]], [[0.7, 0.3], [0.1, 0.9]]
    raises(qr.hmm_forward_backward, pi, [[0.9, 0.2], [0.2, 0.8]], B, [0, 1])
    raises(qr.hmm_forward_backward, pi, A, B, [0, 2])
    raises(qr.hmm_forward_backward, [0.6, 0.6], A, B, [0])
    r = qr.hmm_forward_backward(pi, A, B, [1] * 3000)  # scaling prevents underflow
    assert math.isfinite(r["loglik"]) and np.isfinite(r["posterior"]).all()


@hard("QR08")
def _qr08():
    raises(qr.bootstrap_particle_filter, [0.1], a=0.9, q=-1, r=0.1, m0=0, p0=1)
    raises(qr.bootstrap_particle_filter, [NAN], a=0.9, q=0.1, r=0.1, m0=0, p0=1)
    r = qr.bootstrap_particle_filter([50.0, 0.0], a=0.9, q=0.01, r=0.01, m0=0, p0=0.01, n_particles=200)  # extreme outlier
    assert np.isfinite(r["mean"]).all()


@hard("QR09")
def _qr09():
    raises(qr.smc_tempered_poisson_rate, [1, -1])
    raises(qr.smc_tempered_poisson_rate, [])
    raises(qr.smc_tempered_poisson_rate, [1, 2], a0=0)
    r = qr.smc_tempered_poisson_rate([0] * 50, n_particles=500, n_temps=5)
    assert 0 < r["posterior_mean"] < 0.2


@hard("QR10")
def _qr10():
    raises(qr.metropolis_poisson_rate, [1.5])
    raises(qr.metropolis_poisson_rate, [1], n_iter=10, burn=20)
    raises(qr.metropolis_poisson_rate, [1], step=0)


@hard("QR11")
def _qr11():
    raises(qr.cavi_normal_gamma, [1.0])
    raises(qr.cavi_normal_gamma, [1.0, NAN])
    raises(qr.cavi_normal_gamma, [1.0, 2.0], a0=0)
    r = qr.cavi_normal_gamma(np.full(100, 3.0) + 1e-9 * np.arange(100))  # near-zero variance
    assert math.isfinite(r["tau_mean"]) and r["tau_mean"] > 0


@hard("QR12")
def _qr12():
    raises(qr.gp_fit_hyperparameters, [1.0, 2.0], [1.0, 2.0])
    raises(qr.gp_fit_hyperparameters, [1.0, 2.0, 3.0], [1.0, 2.0])
    raises(qr.gp_fit_hyperparameters, [1.0, 2.0, 3.0], [1.0, 2.0, 3.0], init=(1.0, -1.0, 0.1))
    r = qr.gp_fit_hyperparameters(np.arange(10.0), np.sin(np.arange(10.0)))  # used to overflow
    assert all(math.isfinite(v) for v in r.values())


@hard("QR13")
def _qr13():
    raises(qr.gpd_peaks_over_threshold_fit, np.arange(5.0), 0.0)
    raises(qr.gpd_peaks_over_threshold_fit, [NAN] * 20, 0.0)
    x = np.r_[np.random.default_rng(0).pareto(1.5, 500)]  # heavy tail ⇒ ξ > 0
    assert qr.gpd_peaks_over_threshold_fit(x, np.quantile(x, 0.8))["xi"] > 0.2


@hard("QR14")
def _qr14():
    raises(qr.ipw_average_treatment_effect, [1, 2], [1, 2], [0.5, 0.5])
    raises(qr.ipw_average_treatment_effect, [1, 2], [1, 1], [0.5, 0.5])  # no controls
    raises(qr.ipw_average_treatment_effect, [1, 2], [1, 0], [1.5, 0.5])
    raises(qr.ipw_average_treatment_effect, [1.0, 0.0], [1, 0], [1.0, 0.0])  # no overlap: fail closed
    r = qr.ipw_average_treatment_effect([1.0, 0.0], [1, 0], [1 - 1e-9, 1e-9])  # clipped, finite
    assert math.isfinite(r["ate_ipw"])


@hard("QR15")
def _qr15():
    raises(qr.project_to_simplex, [NAN, 1.0])
    raises(qr.project_to_simplex, [0.2, 0.3], z=0)
    w = qr.project_to_simplex([1e12, -1e12, 0.0])
    np.testing.assert_allclose(w, [1, 0, 0])


@hard("OP02")
def _op02():
    raises(op.apply_margin, [0.5, 0.6], 0.05)
    raises(op.apply_margin, [0.5, 0.5], -0.5)
    raises(op.apply_margin, [0.5, 0.5], 0.05, method="shin")
    raises(op.apply_margin, [0.99, 0.01], 0.9, method="proportional")  # implied > 1
    b = op.apply_margin([0.5, 0.5], 0.0, method="power")
    np.testing.assert_allclose(b["implied"], [0.5, 0.5])


@hard("OP05")
def _op05():
    raises(op.piecewise_constant_intensity, [10.0], [0.0, 1.0], [0, 45, 90])
    raises(op.piecewise_constant_intensity, [10.0], [1.0], [0, 45, 90])
    raises(op.piecewise_constant_intensity, [100.0], [1.0, 1.0], [0, 45, 90])
    r = op.piecewise_constant_intensity([], [10.0, 10.0], [0, 45, 90])
    assert np.all(r["ci_low"] == 0) and np.all(r["ci_high"] > 0)


@hard("OP06")
def _op06():
    raises(op.stochastic_intensity_total_goals, -1.0, 0.1, 2.5)
    raises(op.stochastic_intensity_total_goals, 2.5, -0.1, 2.5)
    raises(op.stochastic_intensity_total_goals, 2.5, 0.1, 2.0)  # integer line has a push
    r = op.stochastic_intensity_total_goals(2.5, 1e-12, 2.5)
    assert r["p_over"] == pytest.approx(op.stochastic_intensity_total_goals(2.5, 0.0, 2.5)["p_over"], abs=1e-9)


@hard("OP09")
def _op09():
    raises(op.poisson_over_sensitivity, 0.0, 2.5)
    raises(op.poisson_over_sensitivity, 2.0, -0.5)
    raises(op.market_sensitivities, -1.0, 1.0)
    assert math.isfinite(op.poisson_over_sensitivity(1e-3, 9.5)["dodds_dlambda"])


@hard("OP10")
def _op10():
    raises(op.cross_market_consistency, [0.5, 0.3, 0.3], 0.5)
    raises(op.cross_market_consistency, [0.5, 0.3, 0.2], 1.2)
    r = op.cross_market_consistency([0.6, 0.3, 0.1], 0.05)  # incoherent book: large residual, still finite
    assert r["rmse"] > 0.01 and math.isfinite(r["lambda_home"])


@hard("OP11")
def _op11():
    raises(op.market_implied_correlation, [0.5, 0.3, 0.2], 0.5, 1.5)
    raises(op.market_implied_correlation, [0.5, 0.3, NAN], 0.5, 0.5)
    r = op.market_implied_correlation([0.7, 0.2, 0.1], 0.9, 0.05)
    assert all(math.isfinite(r[k]) for k in ("lambda_home", "lambda_away", "rho"))


@hard("OP12")
def _op12():
    raises(op.fair_odds_uncertainty, 1.5, 1.1, np.array([[1.0, 2.0], [2.0, 1.0]]))  # not PSD
    raises(op.fair_odds_uncertainty, 1.5, 1.1, np.eye(3))
    raises(op.fair_odds_uncertainty, 1.5, 1.1, np.array([[0.01, 0.0], [0.001, 0.01]]))  # asymmetric


@hard("SP01")
def _sp01():
    raises(sp.hurst_rescaled_range, np.arange(10.0))
    raises(sp.hurst_rescaled_range, np.ones(100))
    raises(sp.hurst_rescaled_range, np.r_[np.zeros(99), NAN])


@hard("SP02")
def _sp02():
    raises(sp.linear_system_stability, np.ones((2, 3)))
    raises(sp.linear_system_stability, [[NAN, 0], [0, 1]])
    assert not sp.linear_system_stability(np.eye(2))["stable"]  # boundary is not stable


@hard("SP03")
def _sp03():
    raises(sp.bocpd_poisson, [1, -1])
    raises(sp.bocpd_poisson, [1, 2], hazard=0)
    raises(sp.bocpd_poisson, [1, 2], hazard=1.5)
    r = sp.bocpd_poisson(np.random.default_rng(0).poisson(3, 1500))
    assert np.isfinite(r["run_length_posterior"][-1]).sum() > 0


@hard("SP04")
def _sp04():
    raises(sp.rolling_outcome_entropy, [0, 3], 3)
    raises(sp.rolling_outcome_entropy, [0, 1], 3, window=0)
    raises(sp.rolling_outcome_entropy, [0.5, 1], 3)
    h = sp.rolling_outcome_entropy([0, 1, 2, 0], 3, window=10)
    assert np.all(np.isnan(h))


@hard("SP05")
def _sp05():
    raises(sp.boltzmann_distribution, [1.0, 2.0], 0.0)
    raises(sp.boltzmann_distribution, [1.0, NAN], 1.0)
    r = sp.boltzmann_distribution([1e6, 0.0, 1e6 + 1], 1e-3)
    assert np.isfinite(r["p"]).all() and r["p"][1] == pytest.approx(1)
    raises(sp.fit_temperature, np.zeros((3, 2)), [0, 1, 2])


@hard("SP06")
def _sp06():
    raises(sp.pagerank, np.ones((2, 3)))
    raises(sp.pagerank, [[0, -1], [1, 0]])
    raises(sp.pagerank, [[0, 1], [1, 0]], damping=1.0)
    np.testing.assert_allclose(sp.pagerank(np.zeros((4, 4))), 0.25)  # all dangling


@hard("SP07")
def _sp07():
    raises(sp.detrended_fluctuation_analysis, np.arange(10.0))
    raises(sp.detrended_fluctuation_analysis, np.r_[np.zeros(200), NAN])
    raises(sp.detrended_fluctuation_analysis, np.random.default_rng(0).normal(size=200), scales=[2])


@hard("SP08")
def _sp08():
    raises(sp.brownian_goal_difference, 0.1, 0.0)
    raises(sp.brownian_goal_difference, 0.1, 1.0, t=0.0)
    assert sp.brownian_goal_difference(0.0, 1.0, t=1e-12, current_lead=1.0)["p_home_ahead"] == pytest.approx(1)


@hard("SP09")
def _sp09():
    raises(sp.ou_ar1_fit, [1.0, 2.0])
    raises(sp.ou_ar1_fit, np.ones(50))
    raises(sp.ou_ar1_fit, np.random.default_rng(0).normal(size=50), dt=0)
    rw = np.cumsum(np.random.default_rng(1).normal(size=500))
    r = sp.ou_ar1_fit(np.cumsum(rw))  # explosive / non-mean-reverting
    assert not r["mean_reverting"] or r["phi"] < 1


@hard("SP10")
def _sp10():
    raises(sp.haar_wavelet_decomposition, np.ones(10), 2)
    raises(sp.haar_wavelet_decomposition, np.ones(8), 0)
    raises(sp.haar_wavelet_decomposition, np.r_[np.ones(7), NAN], 1)
    x = np.full(16, 1e150)  # energy ~1e301 still representable
    r = sp.haar_wavelet_decomposition(x, 4)
    assert np.isfinite(r["approximation"]).all() and np.isfinite(r["energy_approx"])


@hard("SD01")
def _sd01():
    raises(sd.symbolic_regression_search, [1.0, 2.0], [1.0])
    raises(sd.symbolic_regression_search, [1.0, 2.0, 3.0], [1.0, 2.0, NAN])
    raises(sd.symbolic_regression_search, np.linspace(1, 2, 20), np.linspace(1, 2, 20), max_terms=-1)


@hard("SD02")
def _sd02():
    raises(sd.genetic_programming_regression, [1.0, 2.0], [1.0])
    raises(sd.genetic_programming_regression, [1.0, 2.0], [1.0, 2.0], population=1)
    x = np.linspace(-1, 1, 30)
    r = sd.genetic_programming_regression(x, np.zeros(30), population=30, generations=3)  # protected ops
    assert np.isfinite(r["predict"](np.r_[x, 0.0])).all()


@hard("SD03")
def _sd03():
    raises(sd.benjamini_hochberg, [0.1, 1.2])
    raises(sd.benjamini_hochberg, [])
    raises(sd.benjamini_hochberg, [0.1], q=0)
    r = sd.benjamini_hochberg([1.0] * 5)
    assert not r["reject"].any() and np.all(r["p_adjusted"] <= 1)


@hard("SD04")
def _sd04():
    raises(sd.run_experiment_grid, lambda **k: {}, {})
    raises(sd.run_experiment_grid, lambda **k: {}, {"a": []})
    out1 = sd.run_experiment_grid(lambda a, seed: {"s": seed}, {"a": [1, 2]}, seed=5)
    out2 = sd.run_experiment_grid(lambda a, seed: {"s": seed}, {"a": [1, 2]}, seed=5)
    assert out1 == out2


@hard("SD05")
def _sd05():
    raises(sd.local_elasticities, lambda z: float(z[0]), [NAN])
    raises(sd.local_elasticities, lambda z: float(z[0]), [1.0], rel_step=0)
    r = sd.local_elasticities(lambda z: float(z[0] - 1.0), [1.0])  # f = 0 ⇒ elasticity undefined (nan/inf), no crash
    assert not np.isfinite(r["elasticity"][0]) or r["f"] == 0


@hard("SD06")
def _sd06():
    raises(sd.sobol_indices, lambda X: X[:, 0], [[1, 0]])
    raises(sd.sobol_indices, lambda X: X[:, 0], [[0, 1]], n=2)
    raises(sd.sobol_indices, lambda X: 0 * X[:, 0], [[0, 1]])  # zero variance


@hard("SD07")
def _sd07():
    raises(sd.expected_improvement, [0.0, 1.0], [1.0], 0.0)
    raises(sd.expected_improvement, [0.0], [-1.0], 0.0)
    assert np.all(sd.expected_improvement(np.linspace(-50, 50, 11), np.full(11, 1e-3), 0.0) >= 0)
    raises(sd.bayesian_optimization_1d, lambda z: z, 1.0, 0.0)


@hard("SD08")
def _sd08():
    raises(sd.poisson_glm_identifiability, np.ones((3, 2)), [0.1])
    raises(sd.poisson_glm_identifiability, [[NAN, 1.0]], [0.1, 0.1])
    r = sd.poisson_glm_identifiability(np.c_[np.ones(4), np.ones(4)], [0.0, 0.0])
    assert not r["identifiable"] and r["rank"] == 1


@hard("SD09")
def _sd09():
    pred = lambda Z: np.c_[np.full(len(Z), 0.5), np.full(len(Z), 0.5)]  # noqa: E731
    raises(sd.robustness_lab, pred, np.ones((5, 1)), [0, 1, 0])
    raises(sd.robustness_lab, pred, np.ones((3, 1)), [0, 1, 0], noise_levels=(-0.1,))
    r = sd.robustness_lab(pred, np.random.default_rng(0).normal(size=(20, 1)), np.r_[np.zeros(10, int), np.ones(10, int)])
    assert all(abs(v) < 1e-12 for v in r["degradation"].values())  # uninformative model is noise-invariant


@hard("SD10")
def _sd10():
    raises(sd.score_distribution_gof, [10, 20], [0.5, 0.6])
    raises(sd.score_distribution_gof, [10, -1], [0.5, 0.5])
    raises(sd.score_distribution_gof, [1, 1], [0.5, 0.5])  # no cell reaches min_expected
    raises(sd.score_distribution_gof, [50, 50], [0.5, 0.5], n_fitted_params=1)  # df < 1


@hard("AN03")
def _an03():
    H = np.random.default_rng(0).normal(size=(20, 2))
    raises(an.match_similarity_knn, H, [0.0, 0.0, 0.0])
    raises(an.match_similarity_knn, H, [0.0, 0.0], k=0)
    raises(an.match_similarity_knn, H, [0.0, 0.0], k=21)
    Hc = np.c_[H[:, 0], 2 * H[:, 0]]  # singular covariance → ridge keeps it finite
    assert np.isfinite(an.match_similarity_knn(Hc, [0.0, 0.0], k=3)["distances"]).all()


@hard("AN04")
def _an04():
    raises(an.scenario_simulation, 1.5, 1.1, [-1.0], [1.0])
    raises(an.scenario_simulation, 1.5, 1.1, [1.0], [1.0], model="bivariate")
    raises(an.scenario_simulation, 1.5, 1.1, [], [1.0])


@hard("AN05")
def _an05():
    raises(an.frequent_patterns, [], min_support=0.1)
    raises(an.frequent_patterns, [["a"]], min_support=0.0)
    raises(an.frequent_patterns, [["a"]], max_len=0)
    r = an.frequent_patterns([["a", "a", "b"], ["a"]], min_support=0.5)  # duplicates counted once
    assert r["itemsets"][("a",)] == pytest.approx(1.0)


@hard("AN06")
def _an06():
    raises(an.robust_anomaly_scores, [1.0, 1.0, 1.0])  # MAD = 0
    raises(an.robust_anomaly_scores, [1.0, NAN, 2.0])
    raises(an.robust_anomaly_scores, [1.0, 2.0, 3.0], threshold=0)


@hard("AN07")
def _an07():
    raises(an.mutual_information_ranking, np.ones((10, 2)), np.zeros(9))
    raises(an.mutual_information_ranking, np.ones((10, 2)), np.zeros(10), n_bins=1)
    r = an.mutual_information_ranking(np.random.default_rng(0).normal(size=(500, 3)), np.random.default_rng(1).integers(0, 3, 500))
    assert np.all(r["mutual_information"] >= 0)  # floored at 0 after bias correction


@hard("AN08")
def _an08():
    raises(an.calibration_slope_intercept, [0.0, 0.5, 0.5], [0, 1, 1])
    raises(an.calibration_slope_intercept, [0.3, 0.5, 0.6], [0, 1, 2])
    raises(an.calibration_slope_intercept, [0.3, 0.5, 0.6], [1, 1, 1])
    raises(an.calibration_slope_intercept, [0.2, 0.3, 0.7, 0.8], [0, 0, 1, 1])  # separation


@hard("AN09")
def _an09():
    raises(an.cusum_regime_detector, [0.0, 1.0], target_mean=0.0, sd=0.0)
    raises(an.cusum_regime_detector, [0.0, NAN], target_mean=0.0, sd=1.0)
    raises(an.cusum_regime_detector, [0.0, 1.0], target_mean=0.0, sd=1.0, h=0)
    assert an.cusum_regime_detector(np.zeros(100), target_mean=0.0, sd=1.0)["first_alarm"] == -1


@hard("AN12")
def _an12():
    raises(an.counterfactual_market_delta, 1.5, 1.1, -1.0, 1.1)
    raises(an.counterfactual_market_delta, 1.5, 1.1, 1.5, 1.1, model="unknown")
    r = an.counterfactual_market_delta(1.5, 1.1, 1.5, 1.1, model="dixon_coles", rho=-0.1)
    assert all(abs(v) < 1e-15 for v in r["delta"].values())


def test_every_batch3b_slot_has_a_hard_test():
    assert set(HARD) == {s["slot_id"] for s in reg.SLOTS if s["batch"] == "3B"}


@pytest.mark.parametrize("sid", sorted(HARD))
def test_slot_hard(sid):
    HARD[sid]()
