"""FAST unit tests: one distinct pytest node per newly implemented PL-15 slot."""

from __future__ import annotations

import math

import numpy as np
import pytest
from scipy import stats

from futodds.science.batch2_registry import slot_ids

pytestmark = pytest.mark.fast


def _simplex(p, atol=1e-8):
    p = np.asarray(p, dtype=float)
    assert np.all(np.isfinite(p))
    assert np.all(p >= -atol)
    assert abs(float(p.sum()) - 1.0) <= atol


def run_7():
    from futodds.science.count_models import zero_inflated_negative_binomial_pmf
    from futodds.science.distributions import negative_binomial_pmf, zero_inflated_poisson_pmf
    k = np.arange(0, 30)
    p = zero_inflated_negative_binomial_pmf(k, 1.5, 0.4, 0.2)
    assert np.all((p >= 0) & (p <= 1) & np.isfinite(p))
    assert p.sum() > 0.999
    nb = negative_binomial_pmf(k, 1.5, 0.4)
    np.testing.assert_allclose(zero_inflated_negative_binomial_pmf(k, 1.5, 0.4, 0.0), nb, atol=1e-12)
    zip_ = zero_inflated_poisson_pmf(k, 1.5, 0.2)
    np.testing.assert_allclose(zero_inflated_negative_binomial_pmf(k, 1.5, 0.0, 0.2), zip_, atol=1e-12)
    assert np.isnan(zero_inflated_negative_binomial_pmf(0, np.nan, 0.2, 0.1))


def run_9():
    from futodds.science.count_models import xg_goal_model
    a = xg_goal_model(1.6, 1.1, max_goals=10)
    b = xg_goal_model(2.4, 1.1, max_goals=10)
    def p_home(m):
        g = m["score_matrix"]
        return float(sum(g[i, j] for i in range(g.shape[0]) for j in range(g.shape[1]) if i > j))
    assert p_home(b) > p_home(a)
    np.testing.assert_allclose(a["away_scored_pmf"], b["away_scored_pmf"], atol=1e-12)


def run_10():
    from futodds.science.count_models import xga_model
    lo, hi = xga_model(0.8, 1.2), xga_model(1.5, 1.2)
    assert abs(lo["p_home_clean_sheet"] - math.exp(-0.8)) < 1e-12
    assert hi["p_home_clean_sheet"] < lo["p_home_clean_sheet"]


def run_24():
    from futodds.science.count_models import remaining_goals_pmf
    from futodds.science.distributions import poisson_pmf
    k = np.arange(0, 15)
    np.testing.assert_allclose(remaining_goals_pmf(k, 2.0, minutes_remaining=90.0), poisson_pmf(k, 2.0), atol=1e-12)
    zero = remaining_goals_pmf(k, 2.0, minutes_remaining=0.0)
    assert zero[0] == 1.0 and np.all(zero[1:] == 0.0)


def run_27():
    from futodds.science.timing import second_half_goal_model
    out = second_half_goal_model(1.8, 1.2, ht_share=0.45)
    _simplex(list(out["one_x_two"].values()))
    with pytest.raises(Exception):
        second_half_goal_model(1.0, 1.0, ht_share=0.0)


def run_29():
    from futodds.science.timing import ht_score_matrix
    sm = ht_score_matrix(1.8, 1.2)
    _simplex(sm.matrix)
    np.testing.assert_allclose(sm.matrix, ht_score_matrix(1.2, 1.8).matrix.T, atol=1e-12)


def run_30():
    from futodds.science.timing import second_half_score_matrix
    sm = second_half_score_matrix(1.8, 1.2)
    _simplex(sm.matrix)
    np.testing.assert_allclose(sm.matrix, second_half_score_matrix(1.2, 1.8).matrix.T, atol=1e-12)


def run_32():
    from futodds.science.timing import ht_ft_joint_matrix
    jh, ja = ht_ft_joint_matrix(1.5, 1.0, max_ht_goals=5, max_ft_goals=8)
    for h in range(jh.shape[0]):
        assert np.all(jh[h, :h] == 0.0)
    assert 0.9 < jh.sum() <= 1.0 + 1e-9


def run_33():
    from futodds.science.timing import ht_to_ft_transition, second_half_score_matrix
    ft = ht_to_ft_transition(0, 0, 1.6, 1.1)
    sh = second_half_score_matrix(1.6, 1.1)
    np.testing.assert_allclose(ft.one_x_two()["home"], sh.one_x_two()["home"], atol=1e-9)
    ft2 = ht_to_ft_transition(2, 0, 1.6, 1.1)
    assert float(ft2.matrix[:2, :].sum()) == 0.0


def run_34():
    from futodds.science.timing import period_goal_ratio_model, DEFAULT_HT_SHARE
    z = period_goal_ratio_model([0, 0, 0], [0, 0, 0], prior_ht_share=DEFAULT_HT_SHARE)
    assert abs(z["ht_share"] - DEFAULT_HT_SHARE) < 1e-12
    a = period_goal_ratio_model([1, 0], [0, 0])
    b = period_goal_ratio_model([2, 0], [0, 0])
    assert 0 < a["ht_share"] < b["ht_share"] < 1


def run_35():
    from futodds.science.timing import goal_timing_model
    t0 = goal_timing_model(1.5, 1.0, 0.0)
    assert t0["p_any_goal"] == 0.0
    t = goal_timing_model(1.5, 1.0, 45.0)
    assert abs(t["p_home_scores_first"] + t["p_away_scores_first"] + t["p_still_scoreless"] - 1.0) < 1e-12
    assert goal_timing_model(2.5, 1.0, 45.0)["p_home_scores_first"] > t["p_home_scores_first"]



def run_41():
    from futodds.science.strength_models import state_space_team_strength
    y = 0.3 * np.arange(40, dtype=float)
    out = state_space_team_strength(y, observation_variance=0.05)
    assert out["filtered_slope"][-1] > 0
    assert np.all(np.isfinite(out["filtered_level"])) and np.all(out["level_variance"] >= 0)
    y2 = y.copy(); y2[10] = np.nan
    assert np.isfinite(state_space_team_strength(y2)["filtered_level"][10])


def run_42():
    from futodds.science.strength_models import kalman_filter_team_strength
    out = kalman_filter_team_strength(np.full(30, 1.7), process_variance=0.01, observation_variance=0.2)
    assert abs(out["filtered_mean"][-1] - 1.7) < 0.05
    assert np.all(out["filtered_variance"] > 0)


def run_46():
    from futodds.science.strength_models import plackett_luce_pairwise_probs
    p = plackett_luce_pairwise_probs([1.0, 2.0, 1.0])
    assert abs(p[0, 1] + p[1, 0] - 1.0) < 1e-12
    assert abs(p[0, 2] - 0.5) < 1e-12
    with pytest.raises(Exception):
        plackett_luce_pairwise_probs([1.0, 0.0])


def run_47():
    from futodds.science.strength_models import ordinal_thurstone_probs
    p = ordinal_thurstone_probs([0.0, 0.0, 1.0], scale=1.0)
    assert abs(p[0, 1] - 0.5) < 1e-12
    assert abs(p[2, 0] + p[0, 2] - 1.0) < 1e-12
    tight = ordinal_thurstone_probs([0.0, 1.0], scale=0.5)
    wide = ordinal_thurstone_probs([0.0, 1.0], scale=2.0)
    assert abs(tight[0, 1] - 0.5) > abs(wide[0, 1] - 0.5)


def run_57():
    from futodds.science.strength_models import h2h_model
    u = h2h_model(0, 0, 0, prior=1.0)
    np.testing.assert_allclose(u, [1 / 3, 1 / 3, 1 / 3], atol=1e-12)
    _simplex(u)
    assert h2h_model(5, 0, 0, prior=1.0)[0] > 0.5


def run_58():
    from futodds.science.strength_models import weighted_h2h
    np.testing.assert_allclose(weighted_h2h([], [], prior=1.0), [1 / 3] * 3, atol=1e-12)
    assert weighted_h2h([0], [1.0], half_life=30.0)[0] > weighted_h2h([0], [400.0], half_life=30.0)[0]


def run_59():
    from futodds.science.strength_models import goal_momentum
    assert abs(goal_momentum([2, 2, 2, 2], span=3) - 2.0) < 1e-12
    with pytest.raises(Exception):
        goal_momentum([-1, 2])
    assert math.isnan(goal_momentum([np.nan, np.nan]))


def run_60():
    from futodds.science.strength_models import momentum_model
    assert abs(momentum_model([3, 3, 3], span=2) - 3.0) < 1e-12


def run_62():
    from futodds.science.strength_models import luck_index, actual_points_vs_xpts_gap
    a = luck_index(20, 16, n_matches=8, points_variance=2.0)
    b = luck_index(40, 32, n_matches=16, points_variance=2.0)
    assert a > 0 and abs(b - a * math.sqrt(2.0)) < 1e-12
    assert math.copysign(1, a) == math.copysign(1, actual_points_vs_xpts_gap(20, 16))


def run_64():
    from futodds.science.strength_models import actual_points_vs_xpts_gap
    assert actual_points_vs_xpts_gap(5, 5) == 0.0
    assert actual_points_vs_xpts_gap(7, 5) == 2.0
    assert math.isnan(actual_points_vs_xpts_gap(float("nan"), 5))


def run_67():
    from futodds.science.survival import dynamic_bayesian_update
    out = dynamic_bayesian_update([2, 1, 3], [1, 1, 1], prior_shape=2.0, prior_rate=2.0)
    assert abs(out["posterior_mean"][-1] - (2 + 2 + 1 + 3) / (2 + 1 + 1 + 1)) < 1e-12
    assert np.all(out["posterior_mean"] > 0)


def run_70():
    from futodds.science.survival import market_aware_bayesian_update
    prior = np.array([0.5, 0.3, 0.2])
    market = np.array([0.4, 0.4, 0.2])
    np.testing.assert_allclose(market_aware_bayesian_update(prior, prior, market_strength=3.0), prior, atol=1e-12)
    np.testing.assert_allclose(market_aware_bayesian_update(prior, market, market_strength=0.0), prior, atol=1e-12)
    _simplex(market_aware_bayesian_update(prior, market, market_strength=2.0))


def run_74():
    from futodds.science.survival import exponential_hazard_model
    t = np.array([0.0, 1.0, 2.0])
    out = exponential_hazard_model(t, 0.5)
    np.testing.assert_allclose(out["survival"], stats.expon.sf(t, scale=2.0), atol=1e-12)
    assert out["survival"][0] == 1.0 and out["hazard"][1] == 0.5
    assert out["survival"][2] < out["survival"][1]


def run_75():
    from futodds.science.survival import weibull_hazard_model, exponential_hazard_model
    t = np.array([0.0, 0.5, 1.5])
    w = weibull_hazard_model(t, shape=1.0, scale=2.0)
    np.testing.assert_allclose(w["survival"], exponential_hazard_model(t, 0.5)["survival"], atol=1e-12)
    np.testing.assert_allclose(weibull_hazard_model(t, shape=2.0, scale=1.5)["survival"], stats.weibull_min.sf(t, c=2.0, scale=1.5), atol=1e-12)


def run_76():
    from futodds.science.survival import survival_analysis
    e = survival_analysis([1.0], family="exponential", rate=0.5)
    assert abs(e["median_lifetime"] - math.log(2) / 0.5) < 1e-12
    w = survival_analysis([1.0], family="weibull", shape=2.0, scale=3.0)
    assert abs(w["median_lifetime"] - 3.0 * math.log(2) ** 0.5) < 1e-12


def run_77():
    from futodds.science.survival import competing_risks_cif
    t = np.array([0.0, 1.0, 2.0])
    out = competing_risks_cif(t, [0.4, 0.6])
    np.testing.assert_allclose(out["cif"].sum(axis=0), out["event_cdf"], atol=1e-12)
    assert np.all(out["cif"][:, 2] >= out["cif"][:, 1] - 1e-12)
    assert np.all(competing_risks_cif(t, [0.0, 0.0])["cif"] == 0.0)


def run_107():
    from futodds.science.schedule import rest_engine
    eq = rest_engine(5, 5)
    assert abs(eq["rest_advantage"]) < 1e-12
    more = rest_engine(6, 5)
    less = rest_engine(3, 5)
    assert more["rest_advantage"] > 0 > less["rest_advantage"]
    with pytest.raises(Exception):
        rest_engine(-1, 2)


def run_109():
    from futodds.science.schedule import fixture_congestion_model
    empty = fixture_congestion_model([], window_days=7)
    assert empty["n_in_window"] == 0
    win = fixture_congestion_model([0, 3, 7, 10], window_days=7)
    assert win["n_in_window"] == 3
    with pytest.raises(Exception):
        fixture_congestion_model([-1])


def run_113():
    from futodds.science.schedule import schedule_strength_model
    assert abs(schedule_strength_model([1.0, 3.0, 5.0])["schedule_strength"] - 3.0) < 1e-12
    assert math.isnan(schedule_strength_model([])["schedule_strength"])
    w = schedule_strength_model([1.0, 3.0], weights=[1.0, 3.0])
    assert abs(w["schedule_strength"] - 2.5) < 1e-12


def run_115():
    from futodds.science.schedule import standings_engine
    table = standings_engine([("A", "B", 2, 1), ("B", "A", 1, 1)])
    by = {r["team"]: r for r in table}
    assert by["A"]["points"] == 4 and by["B"]["points"] == 1
    assert by["A"]["goal_difference"] == 1
    assert table[0]["team"] == "A"


def run_139():
    from futodds.science.schedule import referee_match_adjustment
    z = referee_match_adjustment(5.0, 4.0, n_referee_matches=0, prior_strength=10.0)
    assert abs(z["posterior_rate"] - 4.0) < 1e-12 and abs(z["adjustment"]) < 1e-12
    large = referee_match_adjustment(5.0, 4.0, n_referee_matches=10_000, prior_strength=10.0)
    assert abs(large["posterior_rate"] - 5.0) < 0.01


def run_140():
    from futodds.science.schedule import referee_strictness
    assert referee_strictness(4.0, 4.0) == 1.0
    assert referee_strictness(6.0, 4.0) == 1.5
    with pytest.raises(Exception):
        referee_strictness(1.0, 0.0)


def run_141():
    from futodds.science.schedule import referee_home_bias
    assert referee_home_bias(0.45, 0.45) == 0.0
    assert referee_home_bias(0.50, 0.45) == pytest.approx(0.05)
    with pytest.raises(Exception):
        referee_home_bias(1.2, 0.4)


def run_142():
    from futodds.science.schedule import referee_card_rate_model
    z = referee_card_rate_model(0.0)
    assert z["pmf"][0] == 1.0
    assert referee_card_rate_model(6.0)["p_over_3_5"] > referee_card_rate_model(2.0)["p_over_3_5"]


def run_143():
    from futodds.science.schedule import referee_penalty_model
    z = referee_penalty_model(0.0)
    assert z["p_at_least_one"] == 0.0
    assert referee_penalty_model(0.4)["p_at_least_one"] == pytest.approx(1 - math.exp(-0.4))


def run_144():
    from futodds.science.schedule import match_aggression_model
    a = match_aggression_model(10.0, 8.0, referee_strictness_factor=1.0)
    assert a["expected_fouls"] == 18.0
    assert match_aggression_model(10.0, 8.0, referee_strictness_factor=0.0)["expected_fouls"] == 0.0


def run_167():
    from futodds.science.ensemble import ensemble_inverse_error_weights, simple_probability_average
    members = np.array([[0.6, 0.2, 0.2], [0.2, 0.6, 0.2]])
    eq = ensemble_inverse_error_weights(members, [0.5, 0.5])
    np.testing.assert_allclose(eq["weights"], [0.5, 0.5])
    np.testing.assert_allclose(eq["pooled"], simple_probability_average(members), atol=1e-12)
    half = ensemble_inverse_error_weights(members, [0.5, 1.0])
    assert abs(half["weights"][0] / half["weights"][1] - 2.0) < 1e-12


def run_168():
    from futodds.science.ensemble import simple_probability_average
    p = np.array([0.5, 0.3, 0.2])
    np.testing.assert_allclose(simple_probability_average(np.vstack([p, p])), p, atol=1e-12)
    _simplex(simple_probability_average([[0.7, 0.2, 0.1], [0.1, 0.2, 0.7]]))


def run_169():
    from futodds.science.ensemble import linear_probability_pool
    p = np.array([[0.7, 0.2, 0.1], [0.1, 0.2, 0.7]])
    np.testing.assert_allclose(linear_probability_pool(p, [1, 0]), p[0], atol=1e-12)
    _simplex(linear_probability_pool(p, [0.25, 0.75]))


def run_170():
    from futodds.science.ensemble import logarithmic_probability_pool
    p = np.array([[0.5, 0.3, 0.2], [0.5, 0.3, 0.2]])
    np.testing.assert_allclose(logarithmic_probability_pool(p, [0.5, 0.5]), p[0], atol=1e-10)
    _simplex(logarithmic_probability_pool([[0.6, 0.3, 0.1], [0.2, 0.2, 0.6]], [1, 1]))


def run_173():
    from futodds.science.ensemble import distributional_ensemble
    a = np.array([[0.5, 0.5], [0.0, 0.0]])  # will be renormalised? row0 sums 1, row1 0 - invalid
    m1 = np.array([[0.4, 0.1], [0.1, 0.4]])
    m2 = np.array([[0.4, 0.1], [0.1, 0.4]])
    out = distributional_ensemble(np.stack([m1, m2]))
    np.testing.assert_allclose(out, m1 / m1.sum(), atol=1e-12)
    _simplex(out.ravel())


def run_174():
    from futodds.science.ensemble import dynamic_ensemble_weights
    losses = np.array([[1.0, 1.0], [1.0, 1.0], [1.0, 1.0]])
    w = dynamic_ensemble_weights(losses, half_life=2.0)
    np.testing.assert_allclose(w, [0.5, 0.5], atol=1e-12)
    losses2 = np.array([[2.0, 1.0], [2.0, 1.0], [0.2, 1.0]])
    w2 = dynamic_ensemble_weights(losses2, half_life=1.0)
    assert w2[0] > w2[1]


def run_177():
    from futodds.science.ensemble import performance_boltzmann_ensemble, simple_probability_average
    members = np.array([[0.6, 0.2, 0.2], [0.2, 0.6, 0.2]])
    hot = performance_boltzmann_ensemble(members, [0.1, 1.0], temperature=0.05)
    assert hot["weights"][0] > 0.9
    cold = performance_boltzmann_ensemble(members, [0.1, 1.0], temperature=1000.0)
    np.testing.assert_allclose(cold["weights"], [0.5, 0.5], atol=1e-3)


def run_181():
    from futodds.science.simulation import monte_carlo_poisson_matches
    a = monte_carlo_poisson_matches(1.6, 1.1, n_sims=8000, seed=1)
    b = monte_carlo_poisson_matches(1.6, 1.1, n_sims=8000, seed=1)
    assert a == b
    _simplex([a["p_home"], a["p_draw"], a["p_away"]], atol=1e-12)
    assert abs(a["mean_home"] - 1.6) < 0.08


def run_184():
    from futodds.science.simulation import antithetic_monte_carlo
    a = antithetic_monte_carlo(1.6, 1.1, n_pairs=4000, seed=2)
    _simplex([a["p_home"], a["p_draw"], a["p_away"]], atol=1e-12)
    assert a["n_sims"] == 8000
    assert antithetic_monte_carlo(1.6, 1.1, n_pairs=4000, seed=2) == a


def run_185():
    from futodds.science.simulation import bivariate_poisson_monte_carlo, monte_carlo_poisson_matches
    ind = bivariate_poisson_monte_carlo(1.4, 1.4, covariance=0.0, n_sims=12000, seed=3)
    dep = bivariate_poisson_monte_carlo(1.4, 1.4, covariance=0.6, n_sims=12000, seed=3)
    _simplex([dep["p_home"], dep["p_draw"], dep["p_away"]])
    assert dep["p_draw"] > ind["p_draw"]
    with pytest.raises(Exception):
        bivariate_poisson_monte_carlo(1.0, 0.2, covariance=0.5)


def run_187():
    from futodds.science.copulas import copula_score_model
    from futodds.science.distributions import independent_poisson_score_matrix
    m = copula_score_model(1.2, 1.0, family="gaussian", parameter=0.0, max_goals=6)
    _simplex(m)
    ref, _ = independent_poisson_score_matrix(1.2, 1.0, 6, renormalize=True)
    # truncated / renormalised: close in total variation
    assert 0.5 * np.abs(m - ref).sum() < 0.05


def run_188():
    from futodds.science.copulas import gaussian_copula_cdf
    assert gaussian_copula_cdf(0.3, 0.0, 0.4) == 0.0
    assert abs(float(gaussian_copula_cdf(0.3, 1.0, 0.4)) - 0.3) < 1e-10
    lo = float(gaussian_copula_cdf(0.5, 0.5, -0.5))
    hi = float(gaussian_copula_cdf(0.5, 0.5, 0.5))
    assert 0 <= lo < hi <= 1


def run_189():
    from futodds.science.copulas import clayton_copula_cdf
    assert float(clayton_copula_cdf(0.4, 0.0, 2.0)) == 0.0
    assert abs(float(clayton_copula_cdf(0.4, 1.0, 2.0)) - 0.4) < 1e-12
    v = float(clayton_copula_cdf(0.3, 0.6, 1.5))
    assert 0 <= v <= min(0.3, 0.6) + 1e-12


def run_190():
    from futodds.science.copulas import gumbel_copula_cdf
    # theta=1 is independence
    assert abs(float(gumbel_copula_cdf(0.3, 0.4, 1.0)) - 0.12) < 1e-12
    assert abs(float(gumbel_copula_cdf(0.3, 1.0, 2.0)) - 0.3) < 1e-12
    assert 0 <= float(gumbel_copula_cdf(0.2, 0.5, 2.0)) <= 1


def run_191():
    from futodds.science.copulas import tail_dependence_coefficients
    g = tail_dependence_coefficients("gaussian", 0.8)
    assert g["lambda_lower"] == 0 and g["lambda_upper"] == 0
    c = tail_dependence_coefficients("clayton", 2.0)
    assert abs(c["lambda_lower"] - 2 ** (-0.5)) < 1e-12 and c["lambda_upper"] == 0
    assert tail_dependence_coefficients("clayton", 4.0)["lambda_lower"] > c["lambda_lower"]
    gu = tail_dependence_coefficients("gumbel", 2.0)
    assert gu["lambda_lower"] == 0 and abs(gu["lambda_upper"] - (2 - 2 ** 0.5)) < 1e-12
    assert tail_dependence_coefficients("gumbel", 3.0)["lambda_upper"] > gu["lambda_upper"]


def run_195():
    from futodds.science.markets_extended import one_x_two_ht
    a = one_x_two_ht(1.8, 1.0)
    b = one_x_two_ht(1.0, 1.8)
    _simplex([a["home"], a["draw"], a["away"]])
    assert abs(a["home"] - b["away"]) < 1e-12
    assert one_x_two_ht(2.5, 1.0)["home"] > a["home"]


def run_197():
    from futodds.science.markets_extended import asian_totals
    lo = asian_totals(1.5, 1.2, 1.5)
    hi = asian_totals(1.5, 1.2, 3.5)
    assert lo["over"] > hi["over"]
    q = asian_totals(1.5, 1.2, 2.25)
    a = asian_totals(1.5, 1.2, 2.0)
    b = asian_totals(1.5, 1.2, 2.5)
    assert abs(q["over"] - 0.5 * (a["over"] + b["over"])) < 1e-12
    _in01 = lambda v: 0 <= v <= 1
    assert _in01(lo["over"]) and _in01(lo["under"])


def run_203():
    from futodds.science.markets_extended import winning_margin
    a = winning_margin(1.8, 1.0, max_margin=3)
    b = winning_margin(1.0, 1.8, max_margin=3)
    keys = [k for k in a if k != "max_margin"]
    _simplex(list(a.values()), atol=1e-8)
    assert abs(a["home_by_1"] - b["away_by_1"]) < 1e-12
    assert abs(a["home_by_3_plus"] - b["away_by_3_plus"]) < 1e-12


def run_206():
    from futodds.science.markets_extended import team_to_score
    a = team_to_score(1.2, 0.8, min_goals=1)
    assert abs(a["p_home_scores_at_least"] - (1 - math.exp(-1.2))) < 1e-12
    b = team_to_score(1.2, 0.8, min_goals=2)
    assert b["p_home_scores_at_least"] < a["p_home_scores_at_least"]
    with pytest.raises(Exception):
        team_to_score(1.2, 0.8, min_goals=0)


def run_208():
    from futodds.science.markets_extended import ht_ft_engine, one_x_two_ht
    book = ht_ft_engine(1.5, 1.1)
    _simplex(list(book.values()), atol=1e-6)
    ht = one_x_two_ht(1.5, 1.1)
    p_ht_home = book["HH"] + book["HD"] + book["HA"]
    assert abs(p_ht_home - ht["home"]) < 5e-3


def run_214():
    from futodds.science.markets_extended import p_over25_given_ht_00
    lo = p_over25_given_ht_00(0.8, 0.6)
    hi = p_over25_given_ht_00(2.5, 2.0)
    assert 0 <= lo["p_over_2_5_given_ht_00"] < hi["p_over_2_5_given_ht_00"] <= 1


def run_215():
    from futodds.science.markets_extended import p_btts_given_first_goal_home
    assert p_btts_given_first_goal_home(1.5, 0.0)["p_btts_given_home_first"] == 0.0
    mid = p_btts_given_first_goal_home(1.2, 1.2)["p_btts_given_home_first"]
    hi = p_btts_given_first_goal_home(1.2, 3.0)["p_btts_given_home_first"]
    assert 0 <= mid < hi <= 1


def run_216():
    from futodds.science.markets_extended import p_home_win_given_away_red
    from futodds.science.distributions import independent_poisson_score_matrix
    from futodds.science.markets import ScoreMatrix
    base_mat, _ = independent_poisson_score_matrix(1.4, 1.2, 10, renormalize=True)
    base = ScoreMatrix(base_mat).one_x_two()
    adj = p_home_win_given_away_red(1.4, 1.2)
    _simplex([adj["home"], adj["draw"], adj["away"]])
    assert adj["home"] > base["home"]


def run_221():
    from futodds.science.odds_value import synthetic_odds_from_probs
    o = synthetic_odds_from_probs([0.5, 0.3, 0.2])
    assert abs(o[0] - 2.0) < 1e-12
    assert np.all(o > 1.0)


def run_222():
    from futodds.science.odds_value import closing_line_probabilities
    p = closing_line_probabilities([2.0, 3.5, 3.5])  # not fair
    _simplex(p)
    fair = closing_line_probabilities([2.0, 4.0, 4.0])  # 0.5+0.25+0.25=1
    np.testing.assert_allclose(fair, [0.5, 0.25, 0.25], atol=1e-12)


def run_223():
    from futodds.science.odds_value import expected_clv_model
    assert expected_clv_model(2.0, 2.0) == 0.0
    assert expected_clv_model(2.2, 2.0) > 0  # predicted close shorter than bet
    assert expected_clv_model(2.2, 2.0, side="lay") < 0


def run_224():
    from futodds.science.odds_value import edge_model
    assert abs(edge_model(0.5, 2.0)) < 1e-12
    assert edge_model(0.6, 2.0) > 0
    with pytest.raises(Exception):
        edge_model(0.5, 1.0)


def run_225():
    from futodds.science.odds_value import expected_value_model, edge_model
    ev = expected_value_model(0.6, 2.0)
    assert ev == pytest.approx(edge_model(0.6, 2.0) * 2.0)
    assert expected_value_model(0.5, 2.0) == 0.0


def run_226():
    from futodds.science.odds_value import market_inefficiency_scanner
    books = np.array([[2.0, 3.6, 3.6], [2.0, 3.6, 3.6]])
    assert market_inefficiency_scanner(books)["scanner_score"] == pytest.approx(0.0)
    books2 = np.array([[1.8, 4.0, 4.5], [2.2, 3.4, 3.6]])
    assert market_inefficiency_scanner(books2)["scanner_score"] > 0


def run_227():
    from futodds.science.odds_value import market_consensus_probabilities, closing_line_probabilities
    books = np.array([[2.0, 4.0, 4.0], [2.0, 4.0, 4.0]])
    p = market_consensus_probabilities(books)
    np.testing.assert_allclose(p, closing_line_probabilities([2.0, 4.0, 4.0]), atol=1e-12)
    _simplex(p)


def run_228():
    from futodds.science.odds_value import opening_vs_closing_move
    z = opening_vs_closing_move(2.0, 2.0)
    assert z["delta_odds"] == 0 and z["delta_implied_prob"] == 0
    shorter = opening_vs_closing_move(2.2, 2.0)
    assert shorter["delta_implied_prob"] > 0


def run_229():
    from futodds.science.odds_value import odds_movement_model
    flat = odds_movement_model([2.0, 2.0, 2.0])
    assert flat["total_log_return"] == 0 and flat["mean_abs_speed"] == 0
    move = odds_movement_model([2.2, 2.0])
    assert move["total_log_return"] < 0


def run_230():
    from futodds.science.odds_value import steam_detection
    assert steam_detection([2.0, 2.0, 2.0, 2.0], window=2, threshold_log_return=0.05)["steam_flag"] is False
    flag = steam_detection([2.5, 2.4, 2.3, 1.8], window=3, threshold_log_return=0.05)
    assert flag["steam_flag"] is True


def run_231():
    from futodds.science.odds_value import sharp_vs_soft_divergence
    z = sharp_vs_soft_divergence([2.0, 4.0, 4.0], [2.0, 4.0, 4.0])
    assert z["l1"] == pytest.approx(0.0) and z["total_variation"] == pytest.approx(0.0)
    d = sharp_vs_soft_divergence([1.8, 4.5, 4.5], [2.2, 3.6, 3.8])
    assert 0 < d["total_variation"] <= 1
    assert d["total_variation"] == pytest.approx(d["l1"] / 2)


def run_232():
    from futodds.science.odds_value import closing_line_prediction, synthetic_odds_from_probs, closing_line_probabilities
    open_ = np.array([2.0, 3.5, 4.0])
    zero = closing_line_prediction(open_, shrinkage=0.0)
    np.testing.assert_allclose(zero, synthetic_odds_from_probs(closing_line_probabilities(open_)), atol=1e-12)
    one = closing_line_prediction(open_, shrinkage=1.0, consensus_odds=None)
    # target is uniform, 3-way => odds 3
    np.testing.assert_allclose(one, np.full(3, 3.0), atol=1e-12)


def run_298():
    from futodds.science.odds_value import realized_clv
    assert realized_clv(2.0, 2.0) == 0.0
    assert realized_clv(2.2, 2.0) > 0
    assert realized_clv(2.2, 2.0, side="lay") < 0


def run_252():
    from futodds.science.money import fractional_kelly
    z = fractional_kelly(0.55, 2.2, fraction=1.0)
    half = fractional_kelly(0.55, 2.2, fraction=0.5)
    assert abs(half["stake"] - 0.5 * z["full_kelly"]) < 1e-12
    none = fractional_kelly(0.4, 2.0, fraction=0.5)
    assert none["stake"] == 0.0 and none["log_growth"] == 0.0
    assert 0 <= half["growth_ratio"] <= 1


def run_253():
    from futodds.science.money import quarter_kelly
    q = quarter_kelly(0.55, 2.2)
    assert abs(q["stake"] - q["full_kelly"] / 4) < 1e-12
    assert 0 < q["growth_ratio"] < 1
    assert q["small_edge_growth_target"] == pytest.approx(7 / 16)


def run_254():
    from futodds.science.money import stake_cap_model
    assert stake_cap_model(0.05, max_stake=0.1, min_stake=0.01)["capped_stake"] == 0.05
    assert stake_cap_model(0.5, max_stake=0.1)["capped_stake"] == 0.1
    assert stake_cap_model(0.001, max_stake=0.1, min_stake=0.01)["capped_stake"] == 0.01


def run_255():
    from futodds.science.money import markowitz_portfolio
    mu = np.array([0.04, 0.08])
    cov = np.array([[0.02, 0.0], [0.0, 0.08]])
    sol = markowitz_portfolio(mu, cov, target_return=0.06, allow_short=True)
    assert abs(sol["weights"].sum() - 1) < 1e-10
    assert abs(sol["expected_return"] - 0.06) < 1e-10


def run_256():
    from futodds.science.money import minimum_variance_portfolio, markowitz_portfolio
    mu = np.array([0.04, 0.08])
    cov = np.array([[0.02, 0.0], [0.0, 0.08]])
    mv = minimum_variance_portfolio(cov)
    assert abs(mv["weights"].sum() - 1) < 1e-10
    mk = markowitz_portfolio(mu, cov, target_return=0.07)
    assert mv["variance"] <= mk["variance"] + 1e-12


def run_257():
    from futodds.science.money import efficient_frontier
    mu = np.array([0.03, 0.09])
    cov = np.array([[0.02, 0.0], [0.0, 0.09]])
    fr = efficient_frontier(mu, cov, n_points=5, allow_short=True)
    assert fr["portfolio_returns"].size == 5
    assert np.all(np.isfinite(fr["portfolio_variances"]))
    assert fr["portfolio_returns"][-1] > fr["portfolio_returns"][0]


def run_258():
    from futodds.science.money import expected_portfolio_return
    assert expected_portfolio_return([0.5, 0.5], [0.02, 0.08]) == pytest.approx(0.05)


def run_259():
    from futodds.science.money import portfolio_variance
    cov = np.array([[0.04, 0.0], [0.0, 0.09]])
    assert portfolio_variance([1, 0], cov) == pytest.approx(0.04)
    assert portfolio_variance([0, 1], cov) == pytest.approx(0.09)


def run_261():
    from futodds.science.money import sharpe_ratio
    assert sharpe_ratio(0.05, 0.10, risk_free=0.05) == 0.0
    assert sharpe_ratio(0.10, 0.20, risk_free=0.0) == 0.5
    with pytest.raises(Exception):
        sharpe_ratio(0.1, 0.0)


def run_262():
    from futodds.science.money import correlation_aware_allocation
    w = correlation_aware_allocation([0.1], np.array([[1.0]]))
    np.testing.assert_allclose(w, [1.0])
    w2 = correlation_aware_allocation([0.2, 0.1], np.eye(2))
    assert w2.sum() == pytest.approx(1.0) and np.all(w2 >= 0) and w2[0] > w2[1]


def run_267():
    from futodds.science.calibration_ext import reliability_calibration
    p = np.array([0.1, 0.1, 0.9, 0.9])
    y = np.array([0.0, 0.0, 1.0, 1.0])
    rep = reliability_calibration(p, y, n_bins=4)
    assert abs(rep["ece"] - 0.1) < 1e-12  # equal-width ECE is exactly 0.1 for this fixture
    assert int(np.sum(rep["diagram"]["bin_count"])) == 4


def run_268():
    from futodds.science.calibration_ext import calibration_by_league
    rng = np.random.default_rng(0)
    p = np.clip(rng.random(40), 0.05, 0.95)
    y = (rng.random(40) < p).astype(float)
    leagues = np.array(["A"] * 20 + ["B"] * 20)
    out = calibration_by_league(p, y, leagues, min_group_size=5)
    assert out["grouping"] == "league_id"
    assert out["by_group"]["A"]["status"] == "OK"
    tiny = calibration_by_league(p, y, ["A"] * 39 + ["Z"], min_group_size=5)
    assert tiny["by_group"]["Z"]["status"] == "INSUFFICIENT_N"


def run_269():
    from futodds.science.calibration_ext import calibration_by_market
    p = np.array([0.2] * 10 + [0.8] * 10)
    y = np.array([0.0] * 10 + [1.0] * 10)
    out = calibration_by_market(p, y, ["1X2"] * 10 + ["OU"] * 10, min_group_size=5)
    assert out["grouping"] == "market_id"
    assert out["by_group"]["1X2"]["status"] == "OK"


def run_270():
    from futodds.science.calibration_ext import calibration_by_time_to_kickoff
    p = np.linspace(0.2, 0.8, 30)
    y = (p > 0.5).astype(float)
    hours = np.array([0.5] * 10 + [3.0] * 10 + [48.0] * 10)
    out = calibration_by_time_to_kickoff(p, y, hours, min_group_size=5)
    assert out["grouping"] == "hours_to_kickoff"
    with pytest.raises(Exception):
        calibration_by_time_to_kickoff(p, y, hours * -1)


def run_272():
    from futodds.science.calibration_ext import calibration_drift_detection
    p = np.array([0.2, 0.2, 0.8, 0.8] * 5)
    y = np.array([0.0, 0.0, 1.0, 1.0] * 5)
    z = calibration_drift_detection(p, y, p, y, threshold=0.02)
    assert z["drift"] == pytest.approx(0.0) and z["flag"] is False
    y2 = 1 - y
    d = calibration_drift_detection(p, y, p, y2, threshold=0.0)
    assert d["flag"] is True


def run_275():
    from futodds.science.uncertainty_ext import bayesian_credible_interval
    a = bayesian_credible_interval("gamma", shape=4.0, rate=2.0, level=0.95)
    assert a["low"] < a["centre"] < a["high"]
    b = bayesian_credible_interval("gamma", shape=4.0, rate=2.0, level=0.5)
    assert (b["high"] - b["low"]) < (a["high"] - a["low"])
    n = bayesian_credible_interval("normal", mean=0.0, std=1.0, level=0.95)
    assert abs(n["high"] - 1.95996398454) < 1e-8


def run_276():
    from futodds.science.uncertainty_ext import posterior_uncertainty
    g = posterior_uncertainty("gamma", shape=4.0, rate=2.0)
    assert g["variance"] == pytest.approx(4.0 / 4.0)  # 4 / 2^2 = 1
    assert g["cv"] == pytest.approx(g["std"] / g["mean"])
    assert g["std"] >= 0


def run_277():
    from futodds.science.uncertainty_ext import lambda_uncertainty
    z = lambda_uncertainty(4.0, 2.0, level=0.95)
    assert z["lambda_mean"] == pytest.approx(2.0)
    assert z["low"] < z["lambda_mean"] < z["high"]


def run_278():
    from futodds.science.uncertainty_ext import team_strength_uncertainty
    z = team_strength_uncertainty(1500.0, 0.0)
    assert z["low"] == z["high"] == 1500.0
    i = team_strength_uncertainty(0.0, 1.0, level=0.95)
    assert abs(i["high"] - 1.95996398454) < 1e-8


def run_279():
    from futodds.science.uncertainty_ext import market_probability_uncertainty
    p = np.array([0.5, 0.3, 0.2])
    a = market_probability_uncertainty(p, concentration=10.0)
    b = market_probability_uncertainty(p, concentration=50.0)
    assert np.all(a["variance"] >= 0) and np.all(b["variance"][p < 1] < a["variance"][p < 1] + 1e-15)
    assert abs(a["mean"].sum() - 1) < 1e-12


def run_294():
    from futodds.science.performance import roi_on_bankroll
    assert roi_on_bankroll(0.0, 100.0) == 0.0
    assert roi_on_bankroll(25.0, 100.0) == 0.25


def run_295():
    from futodds.science.performance import yield_on_stakes
    assert yield_on_stakes(0.0, 40.0) == 0.0
    assert yield_on_stakes(10.0, 40.0) == 0.25
    # same profit, different normaliser vs 294 when bankroll != stakes


def run_296():
    from futodds.science.performance import profit_factor
    assert profit_factor(10.0, 10.0) == 1.0
    assert profit_factor(10.0, 0.0) == math.inf
    assert math.isnan(profit_factor(0.0, 0.0))
    with pytest.raises(Exception):
        profit_factor(-1, 1)


def run_297():
    from futodds.science.performance import maximum_drawdown
    assert maximum_drawdown([100, 110, 120])["max_drawdown_abs"] == 0
    d = maximum_drawdown([100, 120, 96])
    assert d["max_drawdown_rel"] == pytest.approx(0.2)
    assert d["max_drawdown_abs"] == pytest.approx(24)


def run_302():
    from futodds.science.performance import mutual_information
    x = np.array([0.0, 0.0, 1.0, 1.0, 2.0, 2.0] * 20)
    assert mutual_information(x, x, n_bins=3) > 0
    rng = np.random.default_rng(0)
    y = rng.normal(size=x.size)
    assert mutual_information(x, y, n_bins=3) < mutual_information(x, x, n_bins=3)
    assert mutual_information(x, y, n_bins=3) >= -1e-12
    assert abs(mutual_information(x, y, n_bins=3) - mutual_information(y, x, n_bins=3)) < 1e-12


def run_305():
    from futodds.science.performance import league_predictability
    uni = league_predictability(np.full((5, 3), 1 / 3))
    assert uni["predictability"] == pytest.approx(0.0, abs=1e-12)
    deg = league_predictability(np.array([[1.0, 0.0, 0.0]] * 5))
    assert deg["predictability"] == pytest.approx(1.0, abs=1e-12)


def run_314():
    from futodds.science.validation_ext import k_fold_splits
    folds = k_fold_splits(20, 5, seed=0)
    tests = [set(f["test"].tolist()) for f in folds]
    assert len(folds) == 5
    assert set.union(*tests) == set(range(20))
    for i in range(5):
        for j in range(i + 1, 5):
            assert tests[i].isdisjoint(tests[j])


def run_315():
    from futodds.science.validation_ext import stratified_k_fold_splits
    labels = np.array([0] * 10 + [1] * 10)
    folds = stratified_k_fold_splits(labels, 5, seed=1)
    for f in folds:
        y = labels[f["test"]]
        assert 0 in y and 1 in y


def run_316():
    from futodds.science.validation_ext import time_series_splits
    folds = time_series_splits(40, 4, test_size=5, min_train_size=10)
    for f in folds:
        assert f["train"].max() < f["test"].min()
        assert f["test"].size == 5


def run_324():
    from futodds.science.validation_ext import ht_2h_ft_consistency
    out = ht_2h_ft_consistency(1.6, 1.2, max_goals=10)
    assert out["abs_mean_discrepancy"] < 0.15
    assert out["consistent"] is True


def run_325():
    from futodds.science.validation_ext import complementary_market_consistency
    z = complementary_market_consistency(0.5, 0.3, 0.2)
    assert z["simplex_ok"] and z["dc_sum_identity_ok"]
    assert z["dc_1x"] == pytest.approx(0.8)


def run_I08():
    from futodds.science.indicators_lab import shot_quality_index
    assert shot_quality_index(1.0, 10.0) == 0.1
    assert math.isnan(shot_quality_index(1.0, 0.0))
    with pytest.raises(Exception):
        shot_quality_index(-1, 10)


def run_I09():
    from futodds.science.indicators_lab import conversion_pressure
    assert conversion_pressure(1.0, 1.0, 10.0) == 0.0
    assert conversion_pressure(2.0, 1.0, 10.0) > 0
    assert math.isnan(conversion_pressure(1.0, 1.0, 0.0))


def run_I15():
    from futodds.science.indicators_lab import goal_imminence_score
    assert goal_imminence_score(1.5, 0.0) == 0.0
    assert goal_imminence_score(0.0, 15.0) == 0.0
    assert 0 <= goal_imminence_score(1.5, 15.0) < goal_imminence_score(2.5, 15.0) < 1


def run_I16():
    from futodds.science.indicators_lab import market_pressure_divergence
    p = np.array([0.5, 0.3, 0.2])
    assert market_pressure_divergence(p, p) == 0.0
    d = market_pressure_divergence(p, [0.2, 0.3, 0.5])
    assert 0 < d <= 1


def run_I17():
    from futodds.science.indicators_lab import odds_momentum
    assert odds_momentum(2.0, 2.0) == 0.0
    assert odds_momentum(1.8, 2.0) < 0
    with pytest.raises(Exception):
        odds_momentum(1.0, 2.0)


def run_I18():
    from futodds.science.indicators_lab import market_shock_index
    assert market_shock_index(0.45, 0.45) == 0.0
    assert 0 <= market_shock_index(0.6, 0.4) <= 1


def run_I19():
    from futodds.science.indicators_lab import fair_price_gap
    assert fair_price_gap(0.5, 2.0) == 0.0
    assert fair_price_gap(0.6, 2.0) < 0


def run_I20():
    from futodds.science.indicators_lab import lay_value_index, back_value_index
    assert lay_value_index(0.5, 2.0) == 0.0
    assert lay_value_index(0.4, 2.0) == pytest.approx(-back_value_index(0.4, 2.0))


def run_I21():
    from futodds.science.indicators_lab import back_value_index
    assert back_value_index(0.5, 2.0) == 0.0
    assert back_value_index(0.6, 2.0) > 0


def run_I22():
    from futodds.science.indicators_lab import dutching_opportunity_score
    fair = dutching_opportunity_score([2.0, 4.0, 4.0])
    assert fair["opportunity"] == pytest.approx(0.0)
    arb = dutching_opportunity_score([2.2, 4.4, 4.4])
    assert arb["opportunity"] > 0


def run_I24():
    from futodds.science.indicators_lab import late_goal_index
    assert late_goal_index(2.0, late_minutes=0.0) == 0.0
    assert late_goal_index(0.0) == 0.0
    assert 0 <= late_goal_index(1.0) < late_goal_index(3.0) < 1


def run_I25():
    from futodds.science.indicators_lab import first_goal_risk
    z = first_goal_risk(1.2, 0.8)
    assert abs(z["p_home_opens"] + z["p_away_opens"] + z["p_scoreless"] - 1) < 1e-12
    assert first_goal_risk(0, 0)["p_scoreless"] == 1.0


def run_I26():
    from futodds.science.indicators_lab import second_goal_risk
    assert second_goal_risk(0, 0) == 0.0
    assert 0 <= second_goal_risk(0.8, 0.6) < second_goal_risk(1.8, 1.6) < 1


def run_I41():
    from futodds.science.indicators_lab import expected_dominance_index
    assert expected_dominance_index(1.5, 1.5) == 0.0
    assert expected_dominance_index(2.0, 0.0) == 1.0
    assert expected_dominance_index(1.2, 1.8) == pytest.approx(-expected_dominance_index(1.8, 1.2))


def run_I45():
    from futodds.science.indicators_lab import first_half_explosiveness
    lo = first_half_explosiveness(1.0, 0.8, ht_share=0.4)
    hi = first_half_explosiveness(2.5, 2.0, ht_share=0.5)
    assert 0 <= lo < hi < 1


def run_I46():
    from futodds.science.indicators_lab import second_half_acceleration
    assert second_half_acceleration(1.5, 1.2, ht_share=0.5) == pytest.approx(0.0)
    assert second_half_acceleration(1.5, 1.2, ht_share=0.4) > 0


def run_I47():
    from futodds.science.indicators_lab import late_goal_susceptibility, late_goal_index
    # distinct formula uses one-side lambda, so I47(1.0) != I24(1.0+something) necessarily
    assert late_goal_susceptibility(0.0) == 0.0
    assert late_goal_susceptibility(1.0) == late_goal_index(1.0)  # same math when lambda is the only input
    assert late_goal_susceptibility(2.0) > late_goal_susceptibility(1.0)


def run_I60():
    from futodds.science.indicators_lab import rest_advantage_index
    assert rest_advantage_index(5, 5) == 0.0
    assert rest_advantage_index(7, 3) > 0


def run_I61():
    from futodds.science.indicators_lab import schedule_fatigue_index
    assert schedule_fatigue_index(0) == 0.0
    assert 0 < schedule_fatigue_index(1) < schedule_fatigue_index(3) < 1


def run_I65():
    from futodds.science.indicators_lab import prediction_stability_index, market_pressure_divergence
    p = np.array([0.5, 0.3, 0.2])
    q = np.array([0.2, 0.3, 0.5])
    assert prediction_stability_index(p, p) == 1.0
    assert prediction_stability_index(p, q) == pytest.approx(1 - market_pressure_divergence(p, q))


def run_I67():
    from futodds.science.indicators_lab import match_predictability_index
    assert match_predictability_index([1 / 3, 1 / 3, 1 / 3]) == pytest.approx(0.0, abs=1e-12)
    assert match_predictability_index([1.0, 0.0, 0.0]) == pytest.approx(1.0, abs=1e-12)


def run_PB04():
    from futodds.science.engines_ext import timing_probability_engine
    book = timing_probability_engine(1.4, 1.1)
    total = book["p_scoreless"] + sum(v["p_any_first"] for v in book["intervals"].values())
    assert abs(total - 1.0) < 1e-12
    assert all(v["p_any_first"] >= -1e-12 for v in book["intervals"].values())


def run_PB05():
    from futodds.science.engines_ext import corner_probability_engine
    out = corner_probability_engine(10.0, lines=(8.5, 11.5))
    assert out["over_under"]["8.5"]["over"] > out["over_under"]["11.5"]["over"]
    for rec in out["over_under"].values():
        assert abs(rec["over"] + rec["under"] + rec["push"] - 1) < 1e-8


def run_PB06():
    from futodds.science.engines_ext import card_probability_engine
    out = card_probability_engine(3.8, lines=(2.5, 4.5))
    assert out["over_under"]["2.5"]["over"] > out["over_under"]["4.5"]["over"]


def run_PB07():
    from futodds.science.engines_ext import shot_probability_engine
    out = shot_probability_engine(24.0, lines=(20.5, 28.5))
    assert out["over_under"]["20.5"]["over"] > out["over_under"]["28.5"]["over"]


def run_PB09():
    from futodds.science.engines_ext import comeback_probability_engine
    z = comeback_probability_engine(0.0, 1.2)
    assert z["p_home_comeback"] == 0.0 or z["p_home_comeback"] < 1e-12
    lo = comeback_probability_engine(0.8, 1.2)["p_home_comeback"]
    hi = comeback_probability_engine(2.0, 1.2)["p_home_comeback"]
    assert 0 <= lo < hi <= 1


def run_PB10():
    from futodds.science.engines_ext import score_transition_engine
    ker = score_transition_engine(1.3, 1.0, interval_share=0.5, max_goals=4)
    assert ker.shape[0] == ker.shape[1] == 25
    np.testing.assert_allclose(ker.sum(axis=1), 1.0, atol=1e-10)


def run_PB13():
    from futodds.science.timing import goal_sequence_engine
    z = goal_sequence_engine(1.5, 1.0)
    assert abs(z["p_home_first_conditional"] + z["p_away_first_conditional"] - 1) < 1e-12
    paths = z["p_HH_opens"] + z["p_HA_opens"] + z["p_AH_opens"] + z["p_AA_opens"]
    assert abs(paths - z["p_at_least_two_goals"]) < 1e-12


def run_OP01():
    from futodds.science.pricing import fair_price_surface
    s = fair_price_surface(1.5, 1.2, ou_lines=(1.5, 2.5, 3.5))
    assert s["1.5"]["p_over"] > s["3.5"]["p_over"]
    assert s["3.5"]["fair_odds_over"] > s["1.5"]["fair_odds_over"]
    assert 0 <= s["2.5"]["p_over"] <= 1


def run_OP03():
    from futodds.science.pricing import implied_intensity
    assert implied_intensity(1.0) == 0.0
    assert implied_intensity(math.exp(-2.0), horizon=1.0) == pytest.approx(2.0)
    with pytest.raises(Exception):
        implied_intensity(0.0)


def run_OP04():
    from futodds.science.pricing import implied_distribution_from_ou_ladder
    from futodds.science.distributions import poisson_pmf_range
    # Build a consistent Over ladder from a Poisson(2.0)
    lam = 2.0
    lines = np.array([0.5, 1.5, 2.5, 3.5, 4.5])
    # P(N > line) = 1 - F(floor(line))
    pmf = poisson_pmf_range(lam, 12)
    cdf = np.cumsum(pmf)
    overs = []
    for ln in lines:
        k = int(math.floor(ln))  # 0.5 -> 0, P(N>0.5)=1-F(0)
        p_over = 1.0 - float(cdf[k])
        overs.append(1.0 / p_over)
    out = implied_distribution_from_ou_ladder(overs, lines)
    _simplex(out["pmf"])
    assert out["monotone"] is True


def run_OP07():
    from futodds.science.pricing import risk_neutral_price
    odds = np.array([2.0, 4.0, 4.0])
    sure = risk_neutral_price(odds, [1.0, 1.0, 1.0])
    assert sure["price"] == pytest.approx(1.0)
    a = risk_neutral_price(odds, [1.0, 0.0, 0.0])
    b = risk_neutral_price(odds, [0.0, 1.0, 0.0])
    ab = risk_neutral_price(odds, [1.0, 1.0, 0.0])
    assert ab["price"] == pytest.approx(a["price"] + b["price"])
    _simplex(sure["probabilities"])


def run_OP08():
    from futodds.science.pricing import real_world_from_odds
    fair = real_world_from_odds([2.0, 4.0, 4.0])
    np.testing.assert_allclose(fair["probabilities"], [0.5, 0.25, 0.25], atol=1e-10)
    _simplex(fair["probabilities"])
    vig = real_world_from_odds([1.8, 3.6, 3.6])
    _simplex(vig["probabilities"])


# Collect every run_* callable defined in this module.
def _runners():
    g = globals()
    out = {}
    for name, fn in g.items():
        if not name.startswith("run_") or not callable(fn):
            continue
        slot = name[len("run_"):]
        out[slot] = fn
    return out


RUNNERS = _runners()


@pytest.mark.parametrize("slot_id", sorted(RUNNERS, key=lambda s: (s[0].isdigit(), int(s) if s.isdigit() else s)), ids=lambda s: f"slot_{s}")
def test_slot_unit_acceptance(slot_id):
    """Individual FAST unit test for one newly implemented slot's acceptance criteria."""
    RUNNERS[slot_id]()


def test_every_registered_slot_has_a_unit_runner():
    missing = set(slot_ids()) - set(RUNNERS)
    extra = set(RUNNERS) - set(slot_ids())
    assert missing == set(), f"slots without a unit runner: {sorted(missing)}"
    assert extra == set(), f"runners without a registry slot: {sorted(extra)}"
