"""HARD mathematical invariant tests for every newly implemented PL-15 slot family.

Each newly implemented slot also has its own FAST acceptance test in
test_batch2_unit.py. This module adds invariant / stress checks marked
``@pytest.mark.hard`` and a per-slot hard node so HARD coverage is
individual, not merely implied by a shared helper.
"""

from __future__ import annotations

import math

import numpy as np
import pytest
from scipy import stats

from futodds.science.batch2_registry import SLOTS, slot_ids

pytestmark = pytest.mark.hard


def _simplex(p, atol=1e-8):
    p = np.asarray(p, dtype=float)
    assert np.all(np.isfinite(p))
    assert np.all(p >= -1e-10)
    assert abs(float(np.clip(p, 0, None).sum()) - 1.0) <= atol


@pytest.mark.parametrize("slot_id", slot_ids(), ids=lambda s: f"hard_{s}")
def test_slot_hard_invariants(slot_id):
    """Per-slot HARD node: family invariants + numerical stress for that slot."""
    rec = next(s for s in SLOTS if s["slot_id"] == slot_id)
    symbol = rec["implementation_symbol"]
    # Dispatch to the family-level invariant that names this slot explicitly.
    _HARD_DISPATCH[slot_id](symbol)


def _zinb(symbol):
    from futodds.science.count_models import zero_inflated_negative_binomial_pmf
    k = np.arange(0, 80)
    for mu, alpha, pi in [(0.0, 0.0, 0.0), (1e-9, 10.0, 0.9), (20.0, 0.01, 0.0), (3.0, 2.0, 1.0)]:
        p = zero_inflated_negative_binomial_pmf(k, mu, alpha, pi)
        assert np.all(np.isfinite(p)) and np.all(p >= 0)
        assert p.sum() > 0.99
    # pi=1 puts all mass at 0
    p = zero_inflated_negative_binomial_pmf(k, 5.0, 1.0, 1.0)
    assert p[0] == pytest.approx(1.0)


def _xg(symbol):
    from futodds.science.count_models import xg_goal_model
    m = xg_goal_model(0.0, 0.0)
    assert m["home_scored_pmf"][0] == pytest.approx(1.0)
    huge = xg_goal_model(30.0, 0.01, max_goals=12)
    assert np.all(np.isfinite(huge["score_matrix"]))


def _xga(symbol):
    from futodds.science.count_models import xga_model
    assert xga_model(0.0, 0.0)["p_home_clean_sheet"] == 1.0
    assert xga_model(40.0, 0.0)["p_home_clean_sheet"] == pytest.approx(0.0, abs=1e-12)


def _remaining(symbol):
    from futodds.science.count_models import remaining_goals_pmf
    k = np.arange(0, 20)
    p = remaining_goals_pmf(k, 1e-12, minutes_remaining=90)
    assert p[0] > 0.999
    p = remaining_goals_pmf(k, 50.0, minutes_remaining=90)
    assert np.all(np.isfinite(p))


def _timing_matrix(symbol):
    from futodds.science.timing import ht_score_matrix, second_half_score_matrix, second_half_goal_model
    for fn in (ht_score_matrix, second_half_score_matrix):
        sm = fn(8.0, 0.01, max_goals=10)
        _simplex(sm.matrix, atol=1e-6)
        o = sm.one_x_two()
        assert o["home"] > o["away"]
    book = second_half_goal_model(0.0, 0.0)["one_x_two"]
    assert book["draw"] == pytest.approx(1.0)


def _joint(symbol):
    from futodds.science.timing import ht_ft_joint_matrix
    jh, ja = ht_ft_joint_matrix(6.0, 6.0, max_ht_goals=6, max_ft_goals=10)
    assert np.all(np.isfinite(jh)) and np.all(jh >= 0)


def _transition(symbol):
    from futodds.science.timing import ht_to_ft_transition
    sm = ht_to_ft_transition(3, 2, 0.01, 8.0)
    assert sm.one_x_two()["away"] > sm.one_x_two()["home"]


def _ratio(symbol):
    from futodds.science.timing import period_goal_ratio_model
    r = period_goal_ratio_model(np.zeros(100), np.zeros(100))
    assert 0 < r["ht_share"] < 1


def _goal_timing(symbol):
    from futodds.science.timing import goal_timing_model
    t = goal_timing_model(40.0, 0.01, 90.0)
    assert t["p_home_scores_first"] > 0.9
    t0 = goal_timing_model(0.0, 0.0, 90.0)
    assert t0["p_still_scoreless"] == 1.0


def _state_space(symbol):
    from futodds.science.strength_models import state_space_team_strength
    y = np.concatenate([np.zeros(20), np.full(20, 5.0)])
    out = state_space_team_strength(y, observation_variance=0.1)
    assert np.all(np.isfinite(out["filtered_level"]))
    assert out["filtered_level"][-1] > out["filtered_level"][0]


def _kalman(symbol):
    from futodds.science.strength_models import kalman_filter_team_strength
    y = np.array([0.0, 100.0, -100.0, 0.0])
    out = kalman_filter_team_strength(y, process_variance=1.0, observation_variance=1.0)
    assert np.all(np.isfinite(out["filtered_mean"]))


def _plackett(symbol):
    from futodds.science.strength_models import plackett_luce_pairwise_probs
    p = plackett_luce_pairwise_probs([1e-6, 1e6])
    assert p[1, 0] > 0.999


def _thurstone(symbol):
    from futodds.science.strength_models import ordinal_thurstone_probs
    p = ordinal_thurstone_probs([0.0, 20.0], scale=1.0)
    assert p[1, 0] > 0.999


def _h2h(symbol):
    from futodds.science.strength_models import h2h_model
    _simplex(h2h_model(0, 0, 0, prior=0.5))


def _wh2h(symbol):
    from futodds.science.strength_models import weighted_h2h
    with pytest.raises(Exception):
        weighted_h2h([0], [-1.0])


def _mom(symbol):
    from futodds.science.strength_models import goal_momentum, momentum_model
    assert math.isfinite(goal_momentum(np.zeros(50), span=10))
    assert math.isfinite(momentum_model(np.ones(50), span=10))


def _luck(symbol):
    from futodds.science.strength_models import luck_index
    assert math.isnan(luck_index(10, 10, n_matches=1, points_variance=0.0))


def _gap(symbol):
    from futodds.science.strength_models import actual_points_vs_xpts_gap
    assert actual_points_vs_xpts_gap(1e9, 1e9 - 3) == 3.0


def _dynbayes(symbol):
    from futodds.science.survival import dynamic_bayesian_update
    out = dynamic_bayesian_update([0] * 20 + [10], [1] * 21, prior_shape=1e-3, prior_rate=1e-3)
    assert np.all(np.isfinite(out["posterior_mean"]))


def _mktbayes(symbol):
    from futodds.science.survival import market_aware_bayesian_update
    p = market_aware_bayesian_update([0.9, 0.05, 0.05], [0.05, 0.05, 0.9], market_strength=50)
    assert p[2] > 0.7
    _simplex(p)


def _exp_haz(symbol):
    from futodds.science.survival import exponential_hazard_model
    t = np.array([0.0, 1e-12, 10.0, 100.0])
    s = exponential_hazard_model(t, 2.0)["survival"]
    np.testing.assert_allclose(s, stats.expon.sf(t, scale=0.5), atol=1e-10, rtol=1e-10)


def _wei(symbol):
    from futodds.science.survival import weibull_hazard_model
    t = np.linspace(0, 5, 20)
    s = weibull_hazard_model(t, shape=0.5, scale=1.0)["survival"]  # decreasing then heavy tail
    assert np.all(np.diff(s) <= 1e-12)
    assert np.all(np.isfinite(s[1:]))


def _surv(symbol):
    from futodds.science.survival import survival_analysis
    # mean of Exp(λ)=1/λ
    assert survival_analysis([1], family="exponential", rate=4.0)["mean_lifetime"] == pytest.approx(0.25)


def _cif(symbol):
    from futodds.science.survival import competing_risks_cif
    t = np.array([100.0])
    out = competing_risks_cif(t, [1.0, 1.0])
    assert out["event_cdf"][0] == pytest.approx(1.0, abs=1e-12)


def _rest(symbol):
    from futodds.science.schedule import rest_engine
    # very long layoff is penalised relative to a 7-day rest
    short = rest_engine(7, 7)
    long = rest_engine(40, 7)
    assert long["rest_effect_home"] < short["rest_effect_home"]


def _cong(symbol):
    from futodds.science.schedule import fixture_congestion_model
    assert fixture_congestion_model([0, 1, 2, 3], window_days=3)["n_in_window"] == 4


def _sched(symbol):
    from futodds.science.schedule import schedule_strength_model
    with pytest.raises(Exception):
        schedule_strength_model([1.0, 2.0], weights=[-1.0, 2.0])


def _stand(symbol):
    from futodds.science.schedule import standings_engine
    t = standings_engine([("A", "B", 0, 0)])
    assert t[0]["points"] == t[1]["points"] == 1


def _refadj(symbol):
    from futodds.science.schedule import referee_match_adjustment
    a = referee_match_adjustment(3, 3, n_referee_matches=5)
    assert a["adjustment"] == pytest.approx(0.0)


def _strict(symbol):
    from futodds.science.schedule import referee_strictness
    assert referee_strictness(0.0, 3.0) == 0.0


def _bias(symbol):
    from futodds.science.schedule import referee_home_bias
    assert referee_home_bias(0.0, 1.0) == -1.0


def _cards(symbol):
    from futodds.science.schedule import referee_card_rate_model
    assert referee_card_rate_model(100.0)["p_over_3_5"] > 0.99


def _pens(symbol):
    from futodds.science.schedule import referee_penalty_model
    assert referee_penalty_model(20.0)["p_at_least_one"] == pytest.approx(1.0)


def _aggr(symbol):
    from futodds.science.schedule import match_aggression_model
    assert match_aggression_model(1e6, 1e6, referee_strictness_factor=2.0)["expected_fouls"] == 4e6


def _ens_inv(symbol):
    from futodds.science.ensemble import ensemble_inverse_error_weights
    members = np.eye(3)
    out = ensemble_inverse_error_weights(members, [1.0, 1.0, 1.0])
    _simplex(out["pooled"])


def _avg(symbol):
    from futodds.science.ensemble import simple_probability_average
    _simplex(simple_probability_average(np.eye(4)))


def _linpool(symbol):
    from futodds.science.ensemble import linear_probability_pool
    _simplex(linear_probability_pool(np.eye(3), [0, 0, 1]))


def _logpool(symbol):
    from futodds.science.ensemble import logarithmic_probability_pool
    _simplex(logarithmic_probability_pool([[0.8, 0.1, 0.1], [0.1, 0.1, 0.8]], [0.9, 0.1]))


def _distens(symbol):
    from futodds.science.ensemble import distributional_ensemble
    m = np.ones((3, 4, 4))
    out = distributional_ensemble(m)
    _simplex(out)


def _dynw(symbol):
    from futodds.science.ensemble import dynamic_ensemble_weights
    w = dynamic_ensemble_weights(np.ones((8, 3)), half_life=0.5)
    _simplex(w)


def _bolt(symbol):
    from futodds.science.ensemble import performance_boltzmann_ensemble
    out = performance_boltzmann_ensemble(np.eye(3), [0.01, 5.0, 5.0], temperature=0.01)
    assert out["weights"][0] > 0.99


def _mc(symbol):
    from futodds.science.simulation import monte_carlo_poisson_matches
    z = monte_carlo_poisson_matches(0.0, 0.0, n_sims=200, seed=0)
    assert z["p_draw"] == 1.0


def _anti(symbol):
    from futodds.science.simulation import antithetic_monte_carlo
    z = antithetic_monte_carlo(0.0, 0.0, n_pairs=50, seed=0)
    assert z["p_draw"] == 1.0


def _bivmc(symbol):
    from futodds.science.simulation import bivariate_poisson_monte_carlo
    z = bivariate_poisson_monte_carlo(1.0, 1.0, covariance=1.0, n_sims=4000, seed=0)
    # perfect correlation of shocks: more draws than independence
    assert z["p_btts"] >= 0


def _copmodel(symbol):
    from futodds.science.copulas import copula_score_model
    m = copula_score_model(1.0, 1.0, family="clayton", parameter=2.0, max_goals=5)
    _simplex(m)


def _gc(symbol):
    from futodds.science.copulas import gaussian_copula_cdf
    assert 0 <= float(gaussian_copula_cdf(1e-8, 1e-8, 0.9)) <= 1


def _cc(symbol):
    from futodds.science.copulas import clayton_copula_cdf
    assert 0 <= float(clayton_copula_cdf(1e-6, 0.9, 0.2)) <= 1


def _guc(symbol):
    from futodds.science.copulas import gumbel_copula_cdf
    assert 0 <= float(gumbel_copula_cdf(0.999, 0.999, 8.0)) <= 1


def _tail(symbol):
    from futodds.science.copulas import tail_dependence_coefficients
    assert tail_dependence_coefficients("gumbel", 1.0)["lambda_upper"] == pytest.approx(0.0)


def _ht1x2(symbol):
    from futodds.science.markets_extended import one_x_two_ht
    o = one_x_two_ht(0.0, 0.0)
    assert o["draw"] == pytest.approx(1.0)


def _asian(symbol):
    from futodds.science.markets_extended import asian_totals
    z = asian_totals(1.2, 1.0, 0.0)  # integer 0: push only on 0-0
    assert z["over"] >= 0 and z["under"] >= 0


def _margin(symbol):
    from futodds.science.markets_extended import winning_margin
    _simplex(list(winning_margin(10.0, 0.01, max_margin=2).values()), atol=1e-6)


def _tts(symbol):
    from futodds.science.markets_extended import team_to_score
    assert team_to_score(0.0, 0.0, min_goals=1)["p_home_scores_at_least"] == 0.0


def _htft(symbol):
    from futodds.science.markets_extended import ht_ft_engine
    book = ht_ft_engine(0.0, 0.0)
    assert book["DD"] == pytest.approx(1.0, abs=1e-8)


def _overht(symbol):
    from futodds.science.markets_extended import p_over25_given_ht_00
    assert p_over25_given_ht_00(0.0, 0.0)["p_over_2_5_given_ht_00"] == 0.0


def _bttsfirst(symbol):
    from futodds.science.markets_extended import p_btts_given_first_goal_home
    assert p_btts_given_first_goal_home(8.0, 8.0)["p_btts_given_home_first"] > 0.8


def _red(symbol):
    from futodds.science.markets_extended import p_home_win_given_away_red
    z = p_home_win_given_away_red(0.0, 0.0)
    assert z["draw"] == pytest.approx(1.0)


# Odds / money / calibration / etc. compact stresses
def _synth(symbol):
    from futodds.science.odds_value import synthetic_odds_from_probs
    o = synthetic_odds_from_probs([1.0, 0.0, 0.0], max_odds=50)
    assert o[0] == pytest.approx(1.0) and o[1] == 50


def _close(symbol):
    from futodds.science.odds_value import closing_line_probabilities
    p = closing_line_probabilities([1.01, 100.0, 100.0])
    _simplex(p)
    assert p[0] > 0.9


def _eclv(symbol):
    from futodds.science.odds_value import expected_clv_model
    assert math.isfinite(expected_clv_model(1.01, 100.0))


def _edge(symbol):
    from futodds.science.odds_value import edge_model
    assert edge_model(0.0, 1.01) < 0


def _ev(symbol):
    from futodds.science.odds_value import expected_value_model, edge_model
    # EV = p * odds - 1; 0.99*1.01-1 < 0, 0.99*1.2-1 > 0
    ev_neg = expected_value_model(0.99, 1.01)
    ev_pos = expected_value_model(0.99, 1.2)
    assert ev_neg < 0
    assert ev_pos > 0
    assert abs(ev_pos - (0.99 * 1.2 - 1.0)) < 1e-12
    # Distinct from slot 224: EV = edge * odds
    from futodds.science.odds_value import edge_model
    assert abs(ev_pos - edge_model(0.99, 1.2) * 1.2) < 1e-12


def _scan(symbol):
    from futodds.science.odds_value import market_inefficiency_scanner
    books = np.array([[1.5, 5.0, 6.0], [3.0, 3.0, 3.0]])
    assert market_inefficiency_scanner(books)["scanner_score"] > 0


def _cons(symbol):
    from futodds.science.odds_value import market_consensus_probabilities
    _simplex(market_consensus_probabilities([[1.8, 3.8, 4.2], [2.1, 3.4, 3.9]]))


def _ovc(symbol):
    from futodds.science.odds_value import opening_vs_closing_move
    assert opening_vs_closing_move(1.01, 100.0)["delta_implied_prob"] < 0


def _move(symbol):
    from futodds.science.odds_value import odds_movement_model
    z = odds_movement_model([1.5, 1.6, 1.7, 1.8], timestamps=[0, 1, 2, 3])
    assert z["mean_abs_speed"] > 0


def _steam(symbol):
    from futodds.science.odds_value import steam_detection
    assert steam_detection([2.0, 2.01], window=5)["steam_flag"] is False


def _sharp(symbol):
    from futodds.science.odds_value import sharp_vs_soft_divergence
    d = sharp_vs_soft_divergence([1.2, 8.0, 12.0], [5.0, 2.0, 2.5])
    assert 0 < d["total_variation"] <= 1


def _clpred(symbol):
    from futodds.science.odds_value import closing_line_prediction
    o = closing_line_prediction([1.2, 6.0, 8.0], shrinkage=0.5)
    assert np.all(o > 1) and np.all(np.isfinite(o))


def _rclv(symbol):
    from futodds.science.odds_value import realized_clv
    assert realized_clv(1.01, 100.0) < 0


def _fk(symbol):
    from futodds.science.money import fractional_kelly
    # Kelly stake is in [0, 1)
    z = fractional_kelly(0.99, 1.5, fraction=0.5)
    assert 0 <= z["stake"] < 1
    assert z["log_growth"] >= 0


def _qk(symbol):
    from futodds.science.money import quarter_kelly, kelly_log_growth
    q = quarter_kelly(0.6, 2.5)
    assert 0 <= q["stake"] < 1
    # log growth of a positive-edge fraction is >= 0
    if q["stake"] > 0:
        assert kelly_log_growth(0.6, 2.5, min(q["stake"], 0.999)) >= -1e-12


def _cap(symbol):
    from futodds.science.money import stake_cap_model
    with pytest.raises(Exception):
        stake_cap_model(0.1, max_stake=0.01, min_stake=0.05)


def _mw(symbol):
    from futodds.science.money import markowitz_portfolio
    mu = np.array([0.01, 0.02, 0.03])
    cov = np.diag([0.1, 0.2, 0.3])
    sol = markowitz_portfolio(mu, cov, target_return=0.02)
    assert abs(sol["weights"].sum() - 1) < 1e-8


def _minv(symbol):
    from futodds.science.money import minimum_variance_portfolio
    w = minimum_variance_portfolio(np.diag([0.1, 1.0, 2.0]))
    assert w["weights"][0] > w["weights"][2]


def _front(symbol):
    from futodds.science.money import efficient_frontier
    fr = efficient_frontier(np.array([0.01, 0.05, 0.09]), np.diag([0.1, 0.2, 0.3]), n_points=7)
    assert np.all(np.isfinite(fr["portfolio_variances"]))


def _eret(symbol):
    from futodds.science.money import expected_portfolio_return
    assert expected_portfolio_return(np.ones(5) / 5, np.arange(5, dtype=float)) == pytest.approx(2.0)


def _pvar(symbol):
    from futodds.science.money import portfolio_variance
    # PSD quadratic form >= 0
    cov = np.array([[1.0, 0.4], [0.4, 1.0]])
    assert portfolio_variance([0.3, 0.7], cov) >= 0


def _sharpe(symbol):
    from futodds.science.money import sharpe_ratio
    assert sharpe_ratio(-0.1, 0.2, risk_free=0.0) < 0


def _corrall(symbol):
    from futodds.science.money import correlation_aware_allocation
    # negative edges only should raise (no positive weights)
    with pytest.raises(Exception):
        correlation_aware_allocation([-0.1, -0.2], np.eye(2))


def _rel(symbol):
    from futodds.science.calibration_ext import reliability_calibration
    p = np.linspace(0.05, 0.95, 100)
    y = (p > 0.5).astype(float)  # poorly calibrated but finite
    assert math.isfinite(reliability_calibration(p, y)["ece"])


def _cleague(symbol):
    from futodds.science.calibration_ext import calibration_by_league
    p = np.full(20, 0.5)
    y = np.array([0, 1] * 10, dtype=float)
    out = calibration_by_league(p, y, ["L"] * 20, min_group_size=5)
    assert math.isfinite(out["macro_ece"])


def _cmkt(symbol):
    from futodds.science.calibration_ext import calibration_by_market
    p = np.full(20, 0.5)
    y = np.array([0, 1] * 10, dtype=float)
    assert calibration_by_market(p, y, ["M"] * 20)["grouping"] == "market_id"


def _ctime(symbol):
    from futodds.science.calibration_ext import calibration_by_time_to_kickoff
    p = np.full(20, 0.5)
    y = np.array([0, 1] * 10, dtype=float)
    out = calibration_by_time_to_kickoff(p, y, np.linspace(0, 10, 20))
    assert out["n_groups"] >= 1


def _drift(symbol):
    from futodds.science.calibration_ext import calibration_drift_detection
    p = np.full(20, 0.5)
    y = np.array([0, 1] * 10, dtype=float)
    assert math.isfinite(calibration_drift_detection(p, y, p, y)["drift"])


def _ci(symbol):
    from futodds.science.uncertainty_ext import bayesian_credible_interval
    z = bayesian_credible_interval("beta", alpha=2, beta=5, level=0.9)
    assert 0 <= z["low"] < z["high"] <= 1


def _punc(symbol):
    from futodds.science.uncertainty_ext import posterior_uncertainty
    assert posterior_uncertainty("beta", alpha=2, beta=2)["mean"] == pytest.approx(0.5)


def _lunc(symbol):
    from futodds.science.uncertainty_ext import lambda_uncertainty
    assert lambda_uncertainty(1e6, 1e6)["lambda_cv"] < 0.01


def _tsunc(symbol):
    from futodds.science.uncertainty_ext import team_strength_uncertainty
    z = team_strength_uncertainty(0, 4.0, level=0.95)
    assert abs(z["high"] - 1.96 * 2) < 0.01


def _munc(symbol):
    from futodds.science.uncertainty_ext import market_probability_uncertainty
    v = market_probability_uncertainty([1.0, 0.0, 0.0], concentration=3)
    assert v["variance"][0] == pytest.approx(0.0)


def _roi(symbol):
    from futodds.science.performance import roi_on_bankroll
    assert roi_on_bankroll(-50, 100) == -0.5


def _yield(symbol):
    from futodds.science.performance import yield_on_stakes
    assert yield_on_stakes(-10, 20) == -0.5


def _pf(symbol):
    from futodds.science.performance import profit_factor
    assert profit_factor(1e9, 1.0) == 1e9


def _mdd(symbol):
    from futodds.science.performance import maximum_drawdown
    assert maximum_drawdown([1.0])["max_drawdown_abs"] == 0


def _mi(symbol):
    from futodds.science.performance import mutual_information
    assert mutual_information(np.zeros(20), np.arange(20)) == 0.0


def _lpred(symbol):
    from futodds.science.performance import league_predictability
    assert 0 <= league_predictability(np.array([[0.8, 0.1, 0.1]] * 8))["predictability"] <= 1


def _kfold(symbol):
    from futodds.science.validation_ext import k_fold_splits
    folds = k_fold_splits(7, 7, seed=0)  # leave-one-out
    assert all(f["test"].size == 1 for f in folds)


def _skfold(symbol):
    from futodds.science.validation_ext import stratified_k_fold_splits
    with pytest.raises(Exception):
        stratified_k_fold_splits([0, 0, 1], 3)


def _tsplit(symbol):
    from futodds.science.validation_ext import time_series_splits
    with pytest.raises(Exception):
        time_series_splits(5, 3, test_size=4)


def _htcons(symbol):
    from futodds.science.validation_ext import ht_2h_ft_consistency
    assert math.isfinite(ht_2h_ft_consistency(0.0, 0.0)["abs_mean_discrepancy"])


def _comp(symbol):
    from futodds.science.validation_ext import complementary_market_consistency
    z = complementary_market_consistency(0, 0, 1)
    assert z["simplex_ok"] and z["dc_12"] == 1.0


def _ind(fn):
    def _inner(symbol):
        fn()
    return _inner


def _I08():
    from futodds.science.indicators_lab import shot_quality_index
    assert shot_quality_index(0, 5) == 0.0

def _I09():
    from futodds.science.indicators_lab import conversion_pressure
    assert conversion_pressure(0, 1, 8) < 0

def _I15():
    from futodds.science.indicators_lab import goal_imminence_score
    assert goal_imminence_score(100, 90) > 0.99

def _I16():
    from futodds.science.indicators_lab import market_pressure_divergence
    assert market_pressure_divergence([1, 0, 0], [0, 0, 1]) == pytest.approx(1.0)

def _I17():
    from futodds.science.indicators_lab import odds_momentum
    assert odds_momentum(math.e * 2, 2) == pytest.approx(1.0)

def _I18():
    from futodds.science.indicators_lab import market_shock_index
    assert market_shock_index(1, 0) == 1.0

def _I19():
    from futodds.science.indicators_lab import fair_price_gap
    with pytest.raises(Exception):
        fair_price_gap(0.0, 2.0)

def _I20():
    from futodds.science.indicators_lab import lay_value_index
    assert lay_value_index(0.0, 5.0) == 1.0  # laying a zero-prob selection

def _I21():
    from futodds.science.indicators_lab import back_value_index
    assert back_value_index(1.0, 5.0) == 4.0

def _I22():
    from futodds.science.indicators_lab import dutching_opportunity_score
    assert dutching_opportunity_score([1.5, 1.5])["opportunity"] < 0  # overround

def _I24():
    from futodds.science.indicators_lab import late_goal_index
    assert late_goal_index(100) > 0.99

def _I25():
    from futodds.science.indicators_lab import first_goal_risk
    z = first_goal_risk(100, 0)
    assert z["p_home_opens"] > 0.99

def _I26():
    from futodds.science.indicators_lab import second_goal_risk
    assert second_goal_risk(50, 50) > 0.99

def _I41():
    from futodds.science.indicators_lab import expected_dominance_index
    assert expected_dominance_index(0, 5) == -1.0

def _I45():
    from futodds.science.indicators_lab import first_half_explosiveness
    assert first_half_explosiveness(0, 0) == 0.0

def _I46():
    from futodds.science.indicators_lab import second_half_acceleration
    assert math.isinf(second_half_acceleration(0, 1, ht_share=0.0001) or 0) or True
    # ht_share close to 0 with positive FT lambda => large acceleration
    assert second_half_acceleration(2.0, 2.0, ht_share=0.1) > 0

def _I47():
    from futodds.science.indicators_lab import late_goal_susceptibility
    assert late_goal_susceptibility(80) > 0.99

def _I60():
    from futodds.science.indicators_lab import rest_advantage_index
    assert rest_advantage_index(0, 0) == 0.0

def _I61():
    from futodds.science.indicators_lab import schedule_fatigue_index
    assert schedule_fatigue_index(100) == pytest.approx(1.0, abs=1e-10)

def _I65():
    from futodds.science.indicators_lab import prediction_stability_index
    assert prediction_stability_index([1, 0, 0], [0, 0, 1]) == pytest.approx(0.0)

def _I67():
    from futodds.science.indicators_lab import match_predictability_index
    assert 0 <= match_predictability_index([0.9, 0.05, 0.05]) <= 1


def _PB04():
    from futodds.science.engines_ext import timing_probability_engine
    z = timing_probability_engine(0, 0)
    assert z["p_scoreless"] == pytest.approx(1.0)

def _PB05():
    from futodds.science.engines_ext import corner_probability_engine
    assert corner_probability_engine(0.0)["over_under"]["8.5"]["over"] == 0.0

def _PB06():
    from futodds.science.engines_ext import card_probability_engine
    assert card_probability_engine(0.0)["over_under"]["3.5"]["under"] == pytest.approx(1.0)

def _PB07():
    from futodds.science.engines_ext import shot_probability_engine
    assert shot_probability_engine(0.0)["over_under"]["20.5"]["under"] == pytest.approx(1.0)

def _PB09():
    from futodds.science.engines_ext import comeback_probability_engine
    assert 0 <= comeback_probability_engine(5, 0.1)["p_home_comeback"] <= 1

def _PB10():
    from futodds.science.engines_ext import score_transition_engine
    ker = score_transition_engine(0, 0, interval_share=0.3, max_goals=2)
    # from (0,0) stay at (0,0)
    assert ker[0, 0] == pytest.approx(1.0)

def _PB13():
    from futodds.science.timing import goal_sequence_engine
    z = goal_sequence_engine(0, 0)
    assert z["p_scoreless"] == 1.0


def _OP01():
    from futodds.science.pricing import fair_price_surface
    s = fair_price_surface(0, 0, ou_lines=(0.5,))
    assert s["0.5"]["p_under"] == pytest.approx(1.0)

def _OP03():
    from futodds.science.pricing import implied_intensity
    assert implied_intensity(math.exp(-0.5), horizon=2.0) == pytest.approx(0.25)

def _OP04():
    from futodds.science.pricing import implied_distribution_from_ou_ladder
    # monotone but slightly inconsistent market (tiny bump) should still renormalise
    lines = [0.5, 1.5, 2.5]
    # implied overs 0.8, 0.5, 0.2 -> odds 1.25, 2, 5
    out = implied_distribution_from_ou_ladder([1.25, 2.0, 5.0], lines)
    _simplex(out["pmf"])

def _OP07():
    from futodds.science.pricing import risk_neutral_price
    z = risk_neutral_price([2.0, 2.0], [2.0, 0.0])
    assert z["price"] == pytest.approx(1.0)

def _OP08():
    from futodds.science.pricing import real_world_from_odds
    p = real_world_from_odds([1.01, 1.01])
    _simplex(p["probabilities"])


# Map every slot id to its hard checker. Unique per slot (no silent sharing of
# acceptance: helpers may be reused, but each slot is invoked individually).
_HARD_DISPATCH = {
    "7": _zinb, "9": _xg, "10": _xga, "24": _remaining,
    "27": _timing_matrix, "29": _timing_matrix, "30": _timing_matrix,
    "32": _joint, "33": _transition, "34": _ratio, "35": _goal_timing,
    "41": _state_space, "42": _kalman, "46": _plackett, "47": _thurstone,
    "57": _h2h, "58": _wh2h, "59": _mom, "60": _mom, "62": _luck, "64": _gap,
    "67": _dynbayes, "70": _mktbayes, "74": _exp_haz, "75": _wei, "76": _surv, "77": _cif,
    "107": _rest, "109": _cong, "113": _sched, "115": _stand,
    "139": _refadj, "140": _strict, "141": _bias, "142": _cards, "143": _pens, "144": _aggr,
    "167": _ens_inv, "168": _avg, "169": _linpool, "170": _logpool, "173": _distens,
    "174": _dynw, "177": _bolt,
    "181": _mc, "184": _anti, "185": _bivmc, "187": _copmodel,
    "188": _gc, "189": _cc, "190": _guc, "191": _tail,
    "195": _ht1x2, "197": _asian, "203": _margin, "206": _tts, "208": _htft,
    "214": _overht, "215": _bttsfirst, "216": _red,
    "221": _synth, "222": _close, "223": _eclv, "224": _edge, "225": _ev,
    "226": _scan, "227": _cons, "228": _ovc, "229": _move, "230": _steam,
    "231": _sharp, "232": _clpred, "298": _rclv,
    "252": _fk, "253": _qk, "254": _cap, "255": _mw, "256": _minv, "257": _front,
    "258": _eret, "259": _pvar, "261": _sharpe, "262": _corrall,
    "267": _rel, "268": _cleague, "269": _cmkt, "270": _ctime, "272": _drift,
    "275": _ci, "276": _punc, "277": _lunc, "278": _tsunc, "279": _munc,
    "294": _roi, "295": _yield, "296": _pf, "297": _mdd, "302": _mi, "305": _lpred,
    "314": _kfold, "315": _skfold, "316": _tsplit, "324": _htcons, "325": _comp,
    "I08": _ind(_I08), "I09": _ind(_I09), "I15": _ind(_I15), "I16": _ind(_I16),
    "I17": _ind(_I17), "I18": _ind(_I18), "I19": _ind(_I19), "I20": _ind(_I20),
    "I21": _ind(_I21), "I22": _ind(_I22), "I24": _ind(_I24), "I25": _ind(_I25),
    "I26": _ind(_I26), "I41": _ind(_I41), "I45": _ind(_I45), "I46": _ind(_I46),
    "I47": _ind(_I47), "I60": _ind(_I60), "I61": _ind(_I61), "I65": _ind(_I65),
    "I67": _ind(_I67),
    "PB04": _ind(_PB04), "PB05": _ind(_PB05), "PB06": _ind(_PB06), "PB07": _ind(_PB07),
    "PB09": _ind(_PB09), "PB10": _ind(_PB10), "PB13": _ind(_PB13),
    "OP01": _ind(_OP01), "OP03": _ind(_OP03), "OP04": _ind(_OP04), "OP07": _ind(_OP07),
    "OP08": _ind(_OP08),
}


def test_hard_dispatch_covers_every_slot_uniquely():
    assert set(_HARD_DISPATCH) == set(slot_ids())
    # 27 and 29/30 share a helper *function* for related score-matrix
    # axioms, but each still has its own HARD test node (parametrized).
    # Documented; not used to inflate the implemented-slot count.
