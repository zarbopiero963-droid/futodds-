"""HARD tier for Batch 3C: fail-closed inputs, numerical stress, invariances.

One node per slot. HARD_TESTED is test evidence only; it is not training,
calibration or scientific validation.
"""

from __future__ import annotations

import math

import numpy as np
import pytest

from futodds.science import ai_models as ai
from futodds.science import batch3_registry as reg
from futodds.science import match_state_models as ms
from futodds.science import prematch_indicators_b3 as pi
from futodds.science.b3_common import ScienceBatch3Error
from tests.science.batch3c_fixtures import poisson_matrix, sequence_data, tabular3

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


def _seq_bad(fit):
    S, y = sequence_data(20)
    raises(fit, S[:, :, 0], y)  # not 3-d
    raises(fit, S, y[:-1])
    Sn = S.copy(); Sn[0, 0, 0] = NAN
    raises(fit, Sn, y)
    raises(fit, S, np.full(20, 5))


@hard("AI01")
def _ai01():
    _seq_bad(ai.temporal_transformer_fit)
    X = np.random.default_rng(0).normal(size=(4, 2)) * 1e3  # large scores: masked softmax stays finite
    r = ai.causal_self_attention(X, np.eye(2), np.eye(2), np.eye(2))
    assert np.isfinite(r["weights"]).all() and np.allclose(r["weights"].sum(1), 1)


@hard("AI02")
def _ai02():
    _seq_bad(ai.lstm_classifier_fit)
    W = np.full((3, 4), 50.0)  # saturated gates
    h = ai.lstm_forward(np.ones((30, 2)), {"W": W, "b": np.zeros(4)})["h"]
    assert np.all(np.abs(h) <= 1)


@hard("AI03")
def _ai03():
    _seq_bad(ai.tcn_classifier_fit)
    raises(ai.dilated_causal_conv1d, [1.0, 2.0], [1.0], dilation=0)
    raises(ai.dilated_causal_conv1d, [1.0, NAN], [1.0])
    assert ai.dilated_causal_conv1d([1.0, 2.0], [1.0, 1.0], dilation=10).tolist() == [1.0, 2.0]


@hard("AI04")
def _ai04():
    X = np.random.default_rng(0).normal(size=(40, 2))
    raises(ai.bayesian_nn_laplace_fit, X, np.full(40, 2))
    raises(ai.bayesian_nn_laplace_fit, X, np.zeros(39, int))
    raises(ai.bayesian_nn_laplace_fit, X, (X[:, 0] > 0).astype(int), prior_precision=0)
    m = ai.bayesian_nn_laplace_fit(X, (X[:, 0] > 0).astype(int))  # separable: prior keeps it finite
    assert np.isfinite(m["w_map"]).all()


@hard("AI05")
def _ai05():
    X, y = tabular3(40)
    raises(ai.mixture_of_experts_fit, X, y[:-1])
    raises(ai.mixture_of_experts_fit, X, y, n_experts=0)
    raises(ai.mixture_of_experts_proba, np.zeros(5), X, 3, 2)


@hard("AI06")
def _ai06():
    raises(ai.neural_point_process_loglik, [5.0, 3.0], 90.0, (0.0, 0.0, 1.0))
    raises(ai.neural_point_process_loglik, [5.0, 95.0], 90.0, (0.0, 0.0, 1.0))
    raises(ai.neural_point_process_loglik, [5.0], 90.0, (0.0, 0.0, -1.0))
    raises(ai.neural_point_process_fit, [1.0, 2.0], 90.0)
    assert math.isfinite(ai.neural_point_process_loglik([], 90.0, (0.0, 0.0, 1.0)))


@hard("AI07")
def _ai07():
    raises(ai.neural_ode_forward, [1.0, 0.0], np.eye(3), [0, 0], [0, 1])
    raises(ai.neural_ode_forward, [1.0, 0.0], np.eye(2), [0, 0], [1, 0])
    traj = ai.neural_ode_forward([0.0], [[1e6]], [1e6], [0.0, 1.0])  # |dh/dt| ≤ 1
    assert np.isfinite(traj).all() and abs(traj[-1, 0]) <= 1 + 1e-12


@hard("AI08")
def _ai08():
    raises(ai.nt_xent_loss, np.ones((3, 2)), np.ones((2, 2)))
    raises(ai.nt_xent_loss, np.ones((1, 2)), np.ones((1, 2)))
    raises(ai.nt_xent_loss, np.zeros((3, 2)), np.ones((3, 2)))
    raises(ai.nt_xent_loss, np.ones((3, 2)), np.ones((3, 2)), temperature=0)
    Z = np.random.default_rng(0).normal(size=(5, 3))
    assert math.isfinite(ai.nt_xent_loss(Z, Z, 1e-3))  # log-sum-exp stable at tiny τ


@hard("AI09")
def _ai09():
    X, y = tabular3(50)
    raises(ai.l2sp_finetune, X, y, np.zeros(5))
    raises(ai.l2sp_finetune, X, y, np.zeros(12), lam=-1)
    raises(ai.l2sp_finetune, X, np.full(50, 7), np.zeros(12))


@hard("AI10")
def _ai10():
    X, y = tabular3(60)
    raises(ai.reptile_meta_learn, [(X, y)])
    raises(ai.reptile_meta_learn, [(X, y), (X[:, :2], y)])
    raises(ai.reptile_meta_learn, [(X, y), (X, y[:-1])])


@hard("I01")
def _i01():
    raises(pi.pressure_index, np.ones((3, 2)), [0, 0], [1, 0])
    raises(pi.pressure_index, np.ones((3, 2)), [0, 0], [1, 1], weights=[0, 0])
    raises(pi.pressure_index, np.ones((3, 2)), [0, 0], [1, 1], half_life=0)
    raises(pi.pressure_index, [[NAN, 1.0]], [0, 0], [1, 1])


@hard("I02")
def _i02():
    raises(pi.goal_pressure, -1.0, 10)
    raises(pi.goal_pressure, 2.0, 0)
    raises(pi.goal_pressure, 2.0, 20, start_minute=80)
    raises(pi.goal_pressure, 2.0, 20, first_half_share=1.2)
    assert pi.goal_pressure(0.0, 90) == 0.0 and pi.goal_pressure(1e6, 90) == pytest.approx(1)


@hard("I05")
def _i05():
    raises(pi.vulnerable_score, [0.2, 1.2])
    raises(pi.vulnerable_score, [0.2, 0.3], [1.0])
    assert pi.vulnerable_score([1.0, 0.0]) == 1.0 and pi.vulnerable_score([0.0] * 5) == 0.0


@hard("I07")
def _i07():
    raises(pi.territorial_dominance, [1, 2], [1])
    raises(pi.territorial_dominance, [-1, 2], [1, 1])
    raises(pi.territorial_dominance, [0, 0], [0, 0], prior=0)
    assert -1 < pi.territorial_dominance([1e9], [0]) < 1


@hard("I10")
def _i10():
    raises(pi.defensive_stress_index, [1, 2], [1], 1.3, 5.0)
    raises(pi.defensive_stress_index, [1, 2], [1, 2], 0.0, 5.0)
    raises(pi.defensive_stress_index, [1, 2], [1, 2], 1.3, 5.0, weights=(0, 0))


@hard("I11")
def _i11():
    raises(pi.comeback_pressure, 0, 1.0, 1.0)
    raises(pi.comeback_pressure, 1, -1.0, 1.0)
    r = pi.comeback_pressure(1, 0.0, 0.0)
    assert r["p_avoid_defeat"] == 0.0


@hard("I12")
def _i12():
    raises(pi.lead_protection_index, 0, 1.0, 1.0)
    raises(pi.lead_protection_index, 1, 1.0, NAN)
    assert 0 <= pi.lead_protection_index(1, 8.0, 8.0)["p_win"] <= 1


@hard("I13")
def _i13():
    raises(pi.equalizer_risk, 0, 1.0, 1.0, 45)
    raises(pi.equalizer_risk, 1, 1.0, 1.0, -5)
    p = pi.equalizer_risk(1, 3.0, 3.0, 90, buffer=40)
    assert 0 < p < 1


@hard("I14")
def _i14():
    raises(pi.next_goal_bias, -1.0, 1.0)
    raises(pi.next_goal_bias, 1.0, 1.0, minutes_left=-1)
    assert pi.next_goal_bias(0.0, 0.0)["p_no_goal"] == 1.0


@hard("I27")
def _i27():
    raises(pi.red_card_impact_index, 1.2, 0.1, own_attack_factor=0.7, opp_attack_factor=1.3)
    raises(pi.red_card_impact_index, 0.1, 0.1, own_attack_factor=-0.7, opp_attack_factor=1.3)


@hard("I28")
def _i28():
    raises(pi.corner_pressure_index, [-1], [1], 5.0)
    raises(pi.corner_pressure_index, [1], [1], 0.0)
    raises(pi.corner_pressure_index, [1], [1], 5.0, line=4.0)


@hard("I29")
def _i29():
    raises(pi.card_pressure_index, [1.5], 2.0)
    raises(pi.card_pressure_index, [1], 0.0)
    raises(pi.card_pressure_index, [1], 2.0, line=3.0)
    assert 0 <= pi.card_pressure_index([100] * 50, 2.0)["p_over"] <= 1


@hard("I30")
def _i30():
    raises(pi.game_state_volatility, np.full((3, 3), 0.2))
    raises(pi.game_state_volatility, [[1.2, -0.2]])
    M = np.zeros((3, 3)); M[1, 1] = 1
    assert pi.game_state_volatility(M)["sd_goal_difference"] == 0.0


@hard("I32")
def _i32():
    raises(pi.chaos_index, np.full((2, 2), 0.3))
    assert pi.chaos_index([[1.0]]) == 0.0


@hard("I33")
def _i33():
    raises(pi.dead_match_index, poisson_matrix(1, 1, 5), max_total=-1)
    raises(pi.dead_match_index, np.full((2, 2), 0.5))
    assert pi.dead_match_index(poisson_matrix(1, 1, 5), max_total=100) == pytest.approx(1)


@hard("I34")
def _i34():
    raises(pi.false_pressure_index, [1, 2], [1], 4.0)
    raises(pi.false_pressure_index, [1], [1], 0.0)
    raises(pi.false_pressure_index, [1], [-1], 4.0)


@hard("I48")
def _i48():
    raises(pi.comeback_ability_rating, [-1, 0], [0])
    raises(pi.comeback_ability_rating, [-1], [0], prior_a=0)
    r = pi.comeback_ability_rating([], [])
    assert r["n"] == 0 and r["rating"] == pytest.approx(2 / 8)


@hard("I49")
def _i49():
    raises(pi.lead_retention_rating, [1, 0], [0])
    raises(pi.lead_retention_rating, [1], [NAN])
    assert pi.lead_retention_rating([], [])["rating"] == pytest.approx(0.7)


@hard("I50")
def _i50():
    raises(pi.tactical_compatibility, [1, 2], [1, 2, 3])
    raises(pi.tactical_compatibility, [0, 0], [1, 2])
    raises(pi.tactical_compatibility, [1, 2], [1, 2], scale=[1, 0])
    assert pi.tactical_compatibility([1e200, 1e200], [1e200, 1e200]) == pytest.approx(1)


@hard("I62")
def _i62():
    raises(pi.goal_timing_profile, [2], [1])
    raises(pi.goal_timing_profile, [1, 1], [1])
    r = pi.goal_timing_profile([], [])
    assert r["first_half_share"] == pytest.approx(0.45) and math.isnan(r["rate_first_half_per45"])


@hard("I66")
def _i66():
    H = np.random.default_rng(0).normal(size=(10, 2))
    raises(pi.historical_similarity_score, H, [0] * 9, [0, 0])
    raises(pi.historical_similarity_score, H, [0] * 10, [0, 0, 0])
    raises(pi.historical_similarity_score, H, [0] * 10, [0, 0], bandwidth=0)
    r = pi.historical_similarity_score(H, [0] * 5 + [1] * 5, [1e6, 1e6], bandwidth=1e-3)  # far query: no underflow
    assert np.isfinite(r["probs"]).all() and r["probs"].sum() == pytest.approx(1)


@hard("87")
def _87():
    raises(ms.markov_chain_match_state, [1, 0], [[0.5, 0.6], [0.5, 0.5]], 3)
    raises(ms.markov_chain_match_state, [0.5, 0.6], [[0.5, 0.5], [0.5, 0.5]], 3)
    raises(ms.markov_chain_match_state, [1, 0], np.eye(3), 3)
    assert ms.markov_chain_match_state([1, 0], np.eye(2), 0)["distribution"].tolist() == [1, 0]


@hard("89")
def _89():
    raises(ms.score_state_ctmc, -1.0, 1.0)
    raises(ms.score_state_ctmc, 1.0, 1.0, initial_score=(20, 0))
    r = ms.score_state_ctmc(6.0, 6.0, max_goals=6)  # heavy truncation: mass conserved at the edge
    assert r["score_matrix"].sum() == pytest.approx(1) and r["edge_mass"] > 0.1


@hard("90")
def _90():
    raises(ms.red_card_state_model, 1.5, 1.1, -0.1, 0.1)
    raises(ms.red_card_state_model, 1.5, 1.1, 0.1, 0.1, short_attack_factor=-1)
    r = ms.red_card_state_model(1.5, 1.1, 50.0, 50.0)
    assert r["p_home_red"] + r["p_away_red"] == pytest.approx(1, abs=1e-9)


@hard("91")
def _91():
    raises(ms.possession_state_model, 0.0, 1.0, 1.0, 1.0)
    raises(ms.possession_state_model, 1.0, 1.0, 1.0, 1.0, p_home_start=1.5)
    r = ms.possession_state_model(1e6, 1e6, 2.0, 2.0)
    assert r["expected_home_possession_time"] == pytest.approx(0.5, abs=1e-6)


@hard("93")
def _93():
    raises(ms.conditional_match_state, -0.1, 0.5, 0.8, 0.6)
    raises(ms.conditional_match_state, 0.6, 0.5, 0.8, 0.6, max_goals=1)
    r = ms.conditional_match_state(0.0, 0.0, 0.0, 0.0)
    assert r["ht_ft"][1, 1] == pytest.approx(1)


@hard("99")
def _99():
    raises(ms.shot_intensity_model, 13.0, 10.0, 1.2, 0.1)
    raises(ms.shot_intensity_model, -13.0, 10.0, 0.1, 0.1)
    raises(ms.shot_intensity_model, 13.0, 10.0, 0.1, 0.1, shot_dispersion=-1)


@hard("100")
def _100():
    raises(ms.shots_on_target_intensity, 12.0, 1.5, 0.3)
    raises(ms.shots_on_target_intensity, -1.0, 0.3, 0.3)
    assert ms.shots_on_target_intensity(0.0, 0.3, 0.3)["p_at_least_one_goal"] == 0.0


@hard("104")
def _104():
    raises(ms.card_impact_model, 1.5, 1.1, -0.2, 0.0)
    raises(ms.card_impact_model, 1.5, 1.1, 0.2, 0.0, opp_attack_factor=-1)


def test_every_batch3c_slot_has_a_hard_test():
    assert set(HARD) == {s["slot_id"] for s in reg.SLOTS if s["batch"] == "3C"}


@pytest.mark.parametrize("sid", sorted(HARD))
def test_slot_hard(sid):
    HARD[sid]()
