"""HARD tier for Batch 3D (LIVE_ONLY): fail-closed inputs, numerical stress, invariances.

One node per slot. HARD_TESTED is test evidence only; it is not training,
calibration or scientific validation.
"""

from __future__ import annotations

import math

import numpy as np
import pytest

from futodds.science import batch3_registry as reg
from futodds.science.b3_common import ScienceBatch3Error
from futodds.science.live_only import goal_events as ge
from futodds.science.live_only import indicators as li
from futodds.science.live_only import state_models as sm

pytestmark = pytest.mark.hard
HARD: dict[str, callable] = {}
E = ScienceBatch3Error
NAN = float("nan")
Q3 = np.array([[-0.2, 0.15, 0.05], [0.1, -0.3, 0.2], [0.05, 0.25, -0.3]])
P_ABS = np.array([[0.5, 0.3, 0.15, 0.05], [0.2, 0.5, 0.2, 0.1], [0, 0, 1, 0], [0, 0, 0, 1.0]])


def hard(sid):
    def deco(f):
        HARD[sid] = f
        return f
    return deco


def raises(fn, *a, **k):
    with pytest.raises((E, ValueError)):
        fn(*a, **k)


def _minute_guards(fn, *pre):
    raises(fn, *pre, -1)
    raises(fn, *pre, 91)
    raises(fn, *pre, NAN)


@hard("69")
def _69():
    raises(ge.bayesian_live_update, [0.6, 0.6], [1, 1])
    raises(ge.bayesian_live_update, [0.5, 0.5], [0, 0])
    raises(ge.bayesian_live_update, [0.5, 0.5], [1, 1, 1])
    r = ge.bayesian_live_update([1.0, 0.0], [1e-300, 1.0])
    assert r["posterior"][0] == 1.0  # zero prior stays zero


@hard("78")
def _78():
    _minute_guards(ge.time_to_next_goal, 1.0, 1.0)
    raises(ge.time_to_next_goal, -1.0, 1.0, 10)
    r = ge.time_to_next_goal(0.0, 0.0, 10)
    assert r["p_no_further_goal"] == 1.0 and math.isnan(r["median_minutes"])


@hard("79")
def _79():
    _minute_guards(ge.next_goal_home_probability, 1.0, 1.0)
    raises(ge.next_goal_home_probability, 1.0, 1.0, 10, kappa=1.0)
    assert ge.next_goal_home_probability(0.0, 0.0, 10) == 0.0
    assert ge.next_goal_home_probability(1e6, 1.0, 10) == pytest.approx(1.0, abs=1e-5)


@hard("80")
def _80():
    raises(ge.next_goal_away_probability, 1.0, NAN, 10)
    assert ge.next_goal_away_probability(1.0, 1.0, 90) == 0.0


@hard("81")
def _81():
    _minute_guards(ge.no_more_goals_probability, 1.0, 1.0)
    assert 0 <= ge.no_more_goals_probability(1e4, 1e4, 0) < 1e-100


@hard("82")
def _82():
    _minute_guards(ge.goal_next_5_minutes, 1.0, 1.0)
    assert ge.goal_next_5_minutes(1.0, 1.0, 90) == 0.0


@hard("83")
def _83():
    raises(ge.goal_next_10_minutes, -1.0, 1.0, 10)
    assert 0 <= ge.goal_next_10_minutes(50, 50, 10) <= 1


@hard("84")
def _84():
    raises(ge.goal_next_15_minutes, 1.0, 1.0, 10, kappa=-1.5)
    assert ge.goal_next_15_minutes(1.0, 1.0, 10, kappa=0.99) > 0


@hard("85")
def _85():
    _minute_guards(ge.goal_before_half_time, 1.0, 1.0)
    assert ge.goal_before_half_time(1.0, 1.0, 45) == 0.0


@hard("86")
def _86():
    _minute_guards(ge.goal_before_full_time, 1.0, 1.0)
    assert ge.goal_before_full_time(0, 0, 0) == 0.0


@hard("88")
def _88():
    raises(sm.live_markov_model, -1, 0, 10, 1.0, 1.0)
    raises(sm.live_markov_model, 0, 0, 100, 1.0, 1.0)
    raises(sm.live_markov_model, 0, 0, 10, 1.0, 1.0, max_goals=0)
    r = sm.live_markov_model(0, 3, 90, 1.0, 1.0)
    assert r["p_away"] == pytest.approx(1.0)


@hard("92")
def _92():
    raises(sm.pressure_state_model, -Q3, [1, 0, 0], 1.0, [0.1] * 3)
    raises(sm.pressure_state_model, Q3, [0.5, 0, 0], 1.0, [0.1] * 3)
    raises(sm.pressure_state_model, Q3, [1, 0, 0], 0.0, [0.1] * 3)
    raises(sm.pressure_state_model, Q3, [1, 0, 0], 1.0, [-0.1] * 3)
    r = sm.pressure_state_model(Q3 * 0, [0, 1, 0], 10.0, [0.1, 0.2, 0.3])
    assert r["expected_goals"] == pytest.approx(2.0)


@hard("94")
def _94():
    raises(li.live_pressure_model, 2.7, 200.0, 30, 10)
    raises(li.live_pressure_model, 2.7, NAN, 30, 10)
    raises(li.live_pressure_model, 2.7, 1.0, 30, 0)
    assert li.live_pressure_model(2.7, 1.0, 90, 10)["p_goal_window"] == 0.0


@hard("95")
def _95():
    raises(li.pressure_home_index, [40], None, [], None, 30)  # future event
    raises(li.pressure_home_index, [10], [-1], [], None, 30)
    raises(li.pressure_home_index, [10], None, [], None, 30, tau=0)


@hard("96")
def _96():
    raises(li.pressure_away_index, [10], [1, 2], [], None, 30)
    assert li.pressure_away_index([], None, [5], [0.0], 30) == 0.5


@hard("97")
def _97():
    raises(sm.dynamic_lambda_home, 0.0, 0, 0, 0)
    raises(sm.dynamic_lambda_home, 1.0, 1000, 0, 0, beta=1.0)
    raises(sm.dynamic_lambda_home, 1.0, NAN, 0, 0)


@hard("98")
def _98():
    raises(sm.dynamic_lambda_away, -1.0, 0, 0, 0)
    assert sm.dynamic_lambda_away(1.0, 0, 0, 1e-300) == 1.0


@hard("101")
def _101():
    raises(li.dangerous_attack_proxy, [0.1, 0.2], [1.0])
    raises(li.dangerous_attack_proxy, [[1.2]], [1.0])
    raises(li.dangerous_attack_proxy, [[0.2], [0.3]], [0.6, 0.6])
    assert li.dangerous_attack_proxy([[np.nan, np.nan]], [1.0]) == 0.0


@hard("102")
def _102():
    raises(sm.possession_pressure_model, P_ABS[:3, :3], 1)
    raises(sm.possession_pressure_model, P_ABS, 4)
    bad = P_ABS.copy(); bad[2] = [0.5, 0, 0.5, 0]
    raises(sm.possession_pressure_model, bad, 2)
    trap = np.array([[1.0, 0, 0], [0, 0, 1.0], [0, 0, 1.0]])  # state 0 never absorbs
    raises(sm.possession_pressure_model, trap, 1)


@hard("103")
def _103():
    raises(sm.corner_pressure_model, P_ABS, 2, 0)
    assert np.all(np.diff([sm.corner_pressure_model(P_ABS, 2, n)["within_steps"].sum() for n in range(1, 8)]) >= 0)


@hard("105")
def _105():
    raises(sm.substitution_impact_model, 1.4, 60, [70], [70, 71])
    raises(sm.substitution_impact_model, 1.4, 60, [70], [71], elasticity=NAN)
    r = sm.substitution_impact_model(1.4, 60, [0], [1e6])
    assert math.isfinite(r["multiplier"])  # clipped exponent


@hard("106")
def _106():
    raises(sm.live_momentum_model, Q3, [1, 0, 0], [-1])
    raises(sm.live_momentum_model, Q3[:2], [1, 0], [1])


@hard("210")
def _210():
    raises(ge.next_goal_market_engine, 1.0, 1.0, 10, margin=-0.1)
    r = ge.next_goal_market_engine(1.0, 1.0, 90)
    assert r["decimal_odds"][0] == math.inf and r["probs"][2] == 1.0


@hard("211")
def _211():
    raises(ge.no_more_goals_market, -1, 0, 1.0, 1.0, 10)
    raises(ge.no_more_goals_market, 1.5, 0, 1.0, 1.0, 10)
    assert ge.no_more_goals_market(0, 0, 1.0, 1.0, 90)["fair_more"] == math.inf


@hard("212")
def _212():
    raises(ge.goal_in_next_x_minutes, 1.0, 1.0, 10, 0)
    raises(ge.goal_in_next_x_minutes, 1.0, 1.0, 10, -5)
    assert ge.goal_in_next_x_minutes(1.0, 1.0, 10, 1e9) == ge.goal_before_full_time(1.0, 1.0, 10)


@hard("217")
def _217():
    raises(ge.next_goal_home_given_state, 0, 0, 1.0, 1.0, 10, lead_factor=0)
    raises(ge.next_goal_home_given_state, 0, -1, 1.0, 1.0, 10)
    # symmetry: swapping teams and scores swaps the answer
    a = ge.next_goal_home_given_state(2, 1, 1.4, 1.1, 50)
    b = ge.next_goal_away_probability(1.1 * 1.15, 1.4 * 0.9, 50)
    assert a == pytest.approx(b)


@hard("218")
def _218():
    raises(ge.no_more_goals_given_state, 0, 0, 1.0, 1.0, 10, trail_factor=-1)
    assert ge.no_more_goals_given_state(3, 0, 1.0, 1.0, 90) == 1.0


@hard("271")
def _271():
    raises(ge.time_to_event_calibration, [0.5, 1.5], [1, 2], [1, 0], 1.0)
    raises(ge.time_to_event_calibration, [0.5], [1, 2], [1, 0], 1.0)
    raises(ge.kaplan_meier, [1, 2], [1, 2])
    raises(ge.kaplan_meier, [-1, 2], [1, 0])
    km = ge.kaplan_meier([5, 5, 5], [0, 0, 0])
    assert km["times"].size == 0  # all censored ⇒ no drops


@hard("I68")
def _I68():
    raises(li.pressure_acceleration, [1, 2], [0, 1])
    raises(li.pressure_acceleration, [1, 2, 3], [0, 1, 1])


@hard("I69")
def _I69():
    raises(li.pressure_persistence, [1, 1, 1, 1], 1)
    raises(li.pressure_persistence, [1, 2, 3], 2)
    raises(li.pressure_persistence, [1, 2, 3, 4], 0)


@hard("I70")
def _I70():
    raises(li.threat_accumulation, [10], [0.2], 5)
    assert li.threat_accumulation([], [], 50) == 0.0


@hard("I71")
def _I71():
    raises(li.goal_hazard_acceleration, [10.0], 10.0, bandwidth=0)
    r = li.goal_hazard_acceleration([], 10.0)
    assert r == {"hazard": 0.0, "d1": 0.0, "d2": 0.0}


@hard("I72")
def _I72():
    raises(li.offensive_burst_detector, [10], 20, 5, 0.0)
    r = li.offensive_burst_detector([], 20, 5, 9.0)
    assert r["count"] == 0 and r["p_value"] == 1.0 and not r["burst"]


@hard("I73")
def _I73():
    raises(li.defensive_breakdown_risk, 1, 0, 5, 5)
    raises(li.defensive_breakdown_risk, 1, 1, 0, 5)
    assert li.defensive_breakdown_risk(0, 1, 5, 5) == -1.0


@hard("I74")
def _I74():
    raises(sm.match_regime_detector, [1.0], [[0.0]], [[0.0]], [1.0])
    raises(sm.match_regime_detector, [1.0, 2.0], [[0.0]], [[1.0]], [1.0])
    r = sm.match_regime_detector([1e3], [[0.0], [1.0]], [[1.0], [1.0]], [1.0, 0.0])
    assert r["regime"] == 0  # zero prior excludes regime 1 even with extreme evidence


@hard("I75")
def _I75():
    raises(sm.regime_transition_index, [1])
    assert sm.regime_transition_index(["a", "a"]) == 0.0


@hard("I76")
def _I76():
    raises(li.momentum_reversal, [1.0])
    raises(li.momentum_reversal, [1, -1], threshold=-1)
    assert li.momentum_reversal([1, -1], threshold=5).size == 0


@hard("I77")
def _I77():
    raises(li.pressure_asymmetry, -1, 1)
    assert li.pressure_asymmetry(1, 3) == -li.pressure_asymmetry(3, 1)


@hard("I78")
def _I78():
    raises(li.counterattack_vulnerability, [1, 2], [1])
    assert li.counterattack_vulnerability([1e6], [1.0]) == pytest.approx(1.0)


@hard("I79")
def _I79():
    raises(li.sustained_dominance, [1, 2], 3)
    raises(li.sustained_dominance, [1, 2, 3], 1)
    assert np.allclose(li.sustained_dominance([2, 2, 2], 2), 2.0)


@hard("I80")
def _I80():
    raises(li.sterile_possession_detector, 1.2, 0.1, 0.1)
    raises(li.sterile_possession_detector, 0.5, 0.1, 0.0)


@hard("I81")
def _I81():
    raises(li.shot_quality_acceleration, [10, 10], [0.1, 0.2])
    raises(li.shot_quality_acceleration, [10, 20], [0.1, 1.2])
    assert li.shot_quality_acceleration([1, 2, 3], [0.2] * 3) == 0.0


@hard("I84")
def _I84():
    raises(li.prematch_expectation_deviation, 1, 2.7, 0)
    raises(li.prematch_expectation_deviation, -1, 2.7, 45)
    raises(li.prematch_expectation_deviation, 1, 0, 45)


@hard("I85")
def _I85():
    raises(sm.bayesian_belief_shift, [0.5, 0.5], [0.5, 0.6])
    raises(sm.bayesian_belief_shift, [1.0], [0.5, 0.5])
    assert sm.bayesian_belief_shift([0.5, 0.5], [1.0, 0.0]) == pytest.approx(math.log(2))


@hard("I86")
def _I86():
    raises(ge.remaining_goal_entropy, 1.0, 1.0, 10, max_goals=1)
    assert ge.remaining_goal_entropy(0.0, 0.0, 0) == pytest.approx(0.0, abs=1e-12)


@hard("I87")
def _I87():
    raises(ge.scoreline_transition_risk, 1.0, 1.0, 50, 40)
    assert ge.scoreline_transition_risk(0, 0, 0, 90)["p_change"] == 0.0


@hard("I88")
def _I88():
    raises(li.time_decay_pressure, [10, 20], [1], 30)
    raises(li.time_decay_pressure, [-1], None, 30)
    assert li.time_decay_pressure([0], None, 90, tau=1e-3) == 0.0  # underflow to 0, not NaN


@hard("I89")
def _I89():
    raises(li.multi_window_consensus, [1, 2], [0.5, 0.6])
    raises(li.multi_window_consensus, [1], [0.5, 0.5])


@hard("I90")
def _I90():
    raises(ge.goal_chain_probability, 1.0, 1.0, 10, 5, -1)
    raises(ge.goal_chain_probability, 1.0, 1.0, 10, 5, 0)  # k >= 1 required


@hard("I91")
def _I91():
    raises(ge.corner_burst_probability, 10, 10, 3, excitation=1.0)
    raises(ge.corner_burst_probability, -1, 10, 3)
    raises(ge.corner_burst_probability, 10, 10, 0)
    assert 0 <= ge.corner_burst_probability(10, 10, 3, excitation=0.999) <= 1


@hard("I92")
def _I92():
    raises(li.disciplinary_escalation, [100], [1], 90)
    assert li.disciplinary_escalation([], None, 45) == 0.0


@hard("I93")
def _I93():
    raises(li.liquidity_stress_index, [1, 2], [1, 0])
    s, d = np.r_[np.ones(6), 9.0, 1.0], np.r_[np.ones(6), 1.0, 1.0]
    a = li.liquidity_stress_index(s[:7], d[:7])
    b = li.liquidity_stress_index(s, d)
    assert np.allclose(a[5:], b[5:7], equal_nan=True)  # prefix invariance: no look-ahead


@hard("I94")
def _I94():
    raises(li.order_book_instability, [0], [0])
    raises(li.order_book_instability, [1, 2], [1])


@hard("I95")
def _I95():
    raises(li.market_repricing_lag, [1, 2, 3], [1, 2, 3], 2)
    r = li.market_repricing_lag(np.zeros(10), np.arange(10.0), 2)
    assert np.all(r["correlations"] == 0)


@hard("I96")
def _I96():
    raises(li.event_impact_score, [1.0] * 12, 10)
    raises(li.event_impact_score, [1.0, 2.0, 3.0], 2)


@hard("I97")
def _I97():
    raises(li.live_prediction_reliability, [0.5, 1.2], [1, 0])
    raises(li.live_prediction_reliability, [0.5, 0.5], [1, 2])
    assert li.live_prediction_reliability([1.0, 0.0], [1, 0])["brier"] == 0.0


def test_every_batch3d_slot_has_a_hard_test():
    assert set(HARD) == {s["slot_id"] for s in reg.SLOTS if s["batch"] == "3D"}


@pytest.mark.parametrize("sid", sorted(HARD))
def test_slot_hard(sid):
    HARD[sid]()
