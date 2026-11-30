"""FAST unit tests for Batch 3C slots: one pytest node per slot (synthetic data)."""

from __future__ import annotations

import math

import numpy as np
import pytest

from futodds.science import ai_models as ai
from futodds.science import batch3_registry as reg
from futodds.science import match_state_models as ms
from futodds.science import prematch_indicators_b3 as pi
from futodds.science.b3_common import multiclass_log_loss
from tests.science.batch3_fixtures import simplex_ok
from tests.science.batch3c_fixtures import poisson_matrix, sequence_data, tabular3

pytestmark = pytest.mark.fast
UNIT: dict[str, callable] = {}


def unit(sid):
    def deco(f):
        UNIT[sid] = f
        return f
    return deco


def _baseline(y):
    p = np.bincount(y, minlength=3) / y.size
    return multiclass_log_loss(np.tile(p, (y.size, 1)), y)


def _seq_check(fit, pred):
    S, y = sequence_data()
    m = fit(S[:220], y[:220], max_iter=120)
    P = pred(m, S[220:])
    assert simplex_ok(P) and multiclass_log_loss(P, y[220:]) < _baseline(y[220:])


# ---------------------------------------------------------------- AI
@unit("AI01")
def _ai01():
    _seq_check(ai.temporal_transformer_fit, ai.temporal_transformer_predict_proba)


@unit("AI02")
def _ai02():
    _seq_check(ai.lstm_classifier_fit, ai.lstm_predict_proba)


@unit("AI03")
def _ai03():
    _seq_check(ai.tcn_classifier_fit, ai.tcn_predict_proba)


@unit("AI04")
def _ai04():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(400, 2))
    y = (rng.random(400) < 1 / (1 + np.exp(-2 * X[:, 0]))).astype(int)
    m = ai.bayesian_nn_laplace_fit(X, y)
    pr = ai.bayesian_nn_predictive(m, np.array([[3.0, 0.0], [-3.0, 0.0]]))
    assert pr["p"][0] > 0.8 and pr["p"][1] < 0.2
    assert np.all(np.abs(pr["p"] - 0.5) <= np.abs(pr["p_map"] - 0.5) + 1e-12)  # uncertainty moderates


@unit("AI05")
def _ai05():
    X, y = tabular3()
    m = ai.mixture_of_experts_fit(X[:300], y[:300], n_experts=2)
    P = ai.mixture_of_experts_predict_proba(m, X[300:])
    assert simplex_ok(P) and multiclass_log_loss(P, y[300:]) < _baseline(y[300:])


@unit("AI06")
def _ai06():
    t = np.array([5.0, 20.0, 21.0, 60.0, 61.0, 62.0, 85.0])
    ll0 = ai.neural_point_process_loglik(t, 90.0, (math.log(math.expm1(0.08)), 0.0, 1.0))
    assert ll0 == pytest.approx(7 * math.log(0.08) - 0.08 * 90, rel=1e-9)
    f = ai.neural_point_process_fit(t, 90.0)
    assert f["loglik"] >= ll0 - 1e-9


@unit("AI07")
def _ai07():
    traj = ai.neural_ode_forward([0.5, -0.5], np.zeros((2, 2)), [0.3, -0.2], [0.0, 1.0, 2.0])
    np.testing.assert_allclose(traj[-1], [0.5 + 2 * math.tanh(0.3), -0.5 + 2 * math.tanh(-0.2)], atol=1e-12)
    X, y = tabular3()
    m = ai.neural_ode_classifier_fit(X[:300], y[:300], max_iter=100)
    assert multiclass_log_loss(ai.neural_ode_predict_proba(m, X[300:]), y[300:]) < _baseline(y[300:])


@unit("AI08")
def _ai08():
    Z = np.random.default_rng(0).normal(size=(8, 3))
    perfect = ai.nt_xent_loss(Z, Z, 0.1)
    noisy = ai.nt_xent_loss(Z, np.random.default_rng(1).normal(size=(8, 3)), 0.1)
    assert perfect < noisy
    X, _ = tabular3(120)
    r = ai.contrastive_linear_encoder_fit(X, dim=2, max_iter=60)
    assert r["loss"] <= r["initial_loss"]


@unit("AI09")
def _ai09():
    X, y = tabular3(600)
    w_src = ai.mlogit_weights_fit(X[:500], y[:500])
    big = ai.l2sp_finetune(X[500:], y[500:], w_src, lam=1e8)["weights"]
    np.testing.assert_allclose(big, w_src, atol=1e-5)
    assert simplex_ok(ai.mlogit_weights_predict_proba(w_src, X[:5]))


@unit("AI10")
def _ai10():
    X, y = tabular3(600)
    tasks = [(X[:200], y[:200]), (X[200:400], y[200:400]), (X[400:], y[400:])]
    r1 = ai.reptile_meta_learn(tasks, meta_iters=30, seed=2)
    r2 = ai.reptile_meta_learn(tasks, meta_iters=30, seed=2)
    np.testing.assert_array_equal(r1["init"], r2["init"])
    w0 = np.zeros_like(r1["init"])
    few_X, few_y = X[:20], y[:20]
    a_meta = ai.adapt_from_init(r1["init"], few_X, few_y, steps=2)
    a_zero = ai.adapt_from_init(w0, few_X, few_y, steps=2)
    lm = multiclass_log_loss(ai.mlogit_weights_predict_proba(a_meta, X[400:]), y[400:])
    lz = multiclass_log_loss(ai.mlogit_weights_predict_proba(a_zero, X[400:]), y[400:])
    assert lm < lz


# ---------------------------------------------------------------- indicators
@unit("I01")
def _i01():
    mu, sd = np.array([1.4, 5.0]), np.array([1.0, 2.0])
    assert pi.pressure_index(np.tile(mu, (6, 1)), mu, sd) == pytest.approx(0, abs=1e-12)
    assert pi.pressure_index(np.tile(mu + sd, (6, 1)), mu, sd) == pytest.approx(1.0)


@unit("I02")
def _i02():
    assert pi.goal_pressure(2.7, 90) == pytest.approx(1 - math.exp(-2.7))
    assert pi.goal_pressure(2.7, 45, first_half_share=0.45) == pytest.approx(1 - math.exp(-2.7 * 0.45))


@unit("I05")
def _i05():
    assert pi.vulnerable_score([0.2, 0.5]) == pytest.approx(1 - 0.8 * 0.5)
    assert pi.vulnerable_score([0.2, 0.5], [1.0, 0.0]) == pytest.approx(0.2)


@unit("I07")
def _i07():
    assert pi.territorial_dominance([5, 6], [5, 6]) == pytest.approx(0)
    assert pi.territorial_dominance([8, 9], [2, 3]) == pytest.approx(-pi.territorial_dominance([2, 3], [8, 9]))


@unit("I10")
def _i10():
    assert pi.defensive_stress_index([1.3] * 5, [5.0] * 5, 1.3, 5.0) == pytest.approx(1)
    assert pi.defensive_stress_index([2.6] * 5, [5.0] * 5, 1.3, 5.0) > 1


@unit("I11")
def _i11():
    r = pi.comeback_pressure(1, 0.8, 0.6)
    assert r["p_avoid_defeat"] == pytest.approx(r["p_win"] + r["p_draw"])
    assert pi.comeback_pressure(2, 0.8, 0.6)["p_avoid_defeat"] < r["p_avoid_defeat"]


@unit("I12")
def _i12():
    assert pi.lead_protection_index(1, 0.0, 0.0)["p_win"] == pytest.approx(1)
    assert pi.lead_protection_index(2, 0.6, 0.8)["p_win"] > pi.lead_protection_index(1, 0.6, 0.8)["p_win"]


@unit("I13")
def _i13():
    assert pi.equalizer_risk(1, 1.2, 1.0, 0.0) == pytest.approx(0, abs=1e-12)
    assert pi.equalizer_risk(1, 0.0, 1.0, 45) == pytest.approx(0, abs=1e-12)
    assert pi.equalizer_risk(1, 1.4, 1.0, 45) > pi.equalizer_risk(2, 1.4, 1.0, 45)


@unit("I14")
def _i14():
    r = pi.next_goal_bias(1.5, 1.0)
    assert r["p_home_next"] + r["p_away_next"] + r["p_no_goal"] == pytest.approx(1) and r["bias"] == pytest.approx(0.2)


@unit("I27")
def _i27():
    assert pi.red_card_impact_index(0.1, 0.1, own_attack_factor=1.0, opp_attack_factor=1.0) == 0
    assert pi.red_card_impact_index(0.1, 0.0, own_attack_factor=0.7, opp_attack_factor=1.3) == pytest.approx(-0.015)


@unit("I28")
def _i28():
    r = pi.corner_pressure_index([], [], 5.0)
    assert r["cpi"] == pytest.approx(1) and r["expected_corners"] == pytest.approx(5.0)
    assert pi.corner_pressure_index([8] * 10, [7] * 10, 5.0)["cpi"] > 1


@unit("I29")
def _i29():
    r = pi.card_pressure_index([], 2.0)
    assert r["cpi"] == pytest.approx(1)
    assert pi.card_pressure_index([4] * 10, 2.0)["cpi"] > 1


@unit("I30")
def _i30():
    r = pi.game_state_volatility(poisson_matrix(1.4, 1.1, 25))
    assert r["sd_goal_difference"] == pytest.approx(math.sqrt(2.5), rel=1e-6)


@unit("I32")
def _i32():
    assert pi.chaos_index(np.full((4, 4), 1 / 16)) == pytest.approx(1)
    M = np.zeros((4, 4)); M[0, 0] = 1
    assert pi.chaos_index(M) == pytest.approx(0)


@unit("I33")
def _i33():
    assert pi.dead_match_index(poisson_matrix(1.2, 1.0, 20)) == pytest.approx(math.exp(-2.2) * 3.2, rel=1e-6)


@unit("I34")
def _i34():
    assert pi.false_pressure_index([], [], 4.0) == pytest.approx(0)
    assert pi.false_pressure_index([10] * 10, [0] * 10, 4.0) > 0


@unit("I48")
def _i48():
    r = pi.comeback_ability_rating([-1, -1, 0, 1, -2], [0, -1, 1, 2, 1], prior_a=1, prior_b=1)
    assert r["n"] == 3 and r["rating"] == pytest.approx((1 + 2) / (2 + 3))


@unit("I49")
def _i49():
    r = pi.lead_retention_rating([1, 2, 0, 1], [1, 0, 0, 2], prior_a=1, prior_b=1)
    assert r["n"] == 3 and r["rating"] == pytest.approx((1 + 2) / (2 + 3))


@unit("I50")
def _i50():
    assert pi.tactical_compatibility([1, 2, 3], [2, 4, 6]) == pytest.approx(1)
    assert pi.tactical_compatibility([1, 0], [0, 1]) == pytest.approx(0)


@unit("I62")
def _i62():
    r = pi.goal_timing_profile([1, 0, 2], [2, 1, 3], prior_a=1, prior_b=1)
    assert r["first_half_share"] == pytest.approx(4 / 8) and r["ci_low"] < 0.5 < r["ci_high"]


@unit("I66")
def _i66():
    H = np.array([[0.0, 0.0], [10.0, 10.0], [0.1, 0.0]])
    r = pi.historical_similarity_score(H, [0, 2, 0], [0.05, 0.0], bandwidth=0.3)
    assert r["probs"][0] > 0.99 and simplex_ok(r["probs"])


# ---------------------------------------------------------------- match-state
@unit("87")
def _87():
    T = np.array([[0.9, 0.1], [0.3, 0.7]])
    r = ms.markov_chain_match_state([1, 0], T, 200)
    np.testing.assert_allclose(r["stationary"], [0.75, 0.25], atol=1e-12)
    np.testing.assert_allclose(r["distribution"], [0.75, 0.25], atol=1e-9)


@unit("89")
def _89():
    r = ms.score_state_ctmc(1.5, 1.1, max_goals=12)
    assert r["home"] + r["draw"] + r["away"] == pytest.approx(1) and r["edge_mass"] < 1e-5


@unit("90")
def _90():
    a = ms.red_card_state_model(1.5, 1.1, 0.0, 0.0)
    b = ms.score_state_ctmc(1.5, 1.1, max_goals=8)
    np.testing.assert_allclose(a["score_matrix"], b["score_matrix"], atol=1e-12)
    c = ms.red_card_state_model(1.5, 1.1, 0.3, 0.0)
    assert c["home"] < a["home"] and c["p_home_red"] == pytest.approx(1 - math.exp(-0.3), rel=1e-9)


@unit("91")
def _91():
    r = ms.possession_state_model(2.0, 2.0, 3.0, 3.0)
    assert r["expected_home_possession_time"] == pytest.approx(0.5) and r["expected_home_goals"] == pytest.approx(1.5)


@unit("93")
def _93():
    r = ms.conditional_match_state(0.6, 0.5, 0.8, 0.6)
    assert r["ht_ft"].sum() == pytest.approx(1)
    np.testing.assert_allclose(r["ft_given_ht"][(0, 0)], r["ft_given_ht"][(1, 1)])


@unit("99")
def _99():
    r = ms.shot_intensity_model(13.0, 10.0, 0.11, 0.1)
    assert r["expected_goals_home"] == pytest.approx(1.43) and simplex_ok(r["score_matrix"].ravel())


@unit("100")
def _100():
    r = ms.shots_on_target_intensity(12.0, 0.35, 0.3)
    assert r["goal_rate"] + r["saved_rate"] == pytest.approx(r["sot_rate"])


@unit("104")
def _104():
    r = ms.card_impact_model(1.5, 1.1, 0.0, 0.0)
    assert all(abs(v) < 1e-12 for v in r["delta"].values())
    r2 = ms.card_impact_model(1.5, 1.1, 0.2, 0.0)
    d = r2["delta"]
    assert d["home"] < 0 < d["away"] and d["home"] + d["draw"] + d["away"] == pytest.approx(0, abs=1e-12)


def test_every_batch3c_slot_has_a_unit_test():
    assert set(UNIT) == {s["slot_id"] for s in reg.SLOTS if s["batch"] == "3C"}


@pytest.mark.parametrize("sid", sorted(UNIT))
def test_slot_unit(sid):
    UNIT[sid]()
