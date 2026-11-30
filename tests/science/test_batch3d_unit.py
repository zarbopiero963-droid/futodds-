"""FAST unit tests for Batch 3D (LIVE_ONLY) slots: one pytest node per slot (synthetic data)."""

from __future__ import annotations

import math

import numpy as np
import pytest

from futodds.science import batch3_registry as reg
from futodds.science.live_only import goal_events as ge
from futodds.science.live_only import indicators as li
from futodds.science.live_only import state_models as sm
from tests.science.batch3_fixtures import simplex_ok

pytestmark = pytest.mark.fast
UNIT: dict[str, callable] = {}
Q3 = np.array([[-0.2, 0.15, 0.05], [0.1, -0.3, 0.2], [0.05, 0.25, -0.3]])
P_ABS = np.array([[0.5, 0.3, 0.15, 0.05], [0.2, 0.5, 0.2, 0.1], [0, 0, 1, 0], [0, 0, 0, 1.0]])


def unit(sid):
    def deco(f):
        UNIT[sid] = f
        return f
    return deco


@unit("69")
def _69():
    r = ge.bayesian_live_update([0.5, 0.5], [[0.8, 0.2], [0.8, 0.2]])
    assert r["posterior"] == pytest.approx([16 / 17, 1 / 17]) and r["path"].shape == (3, 2)


@unit("78")
def _78():
    r = ge.time_to_next_goal(1.5, 1.0, 0.0)
    assert r["p_no_further_goal"] == pytest.approx(math.exp(-2.5))
    assert r["median_minutes"] == pytest.approx(90 * math.log(2) / 2.5, rel=1e-3)


@unit("79")
def _79():
    assert ge.next_goal_home_probability(1.5, 1.0, 0.0) == pytest.approx(0.6 * (1 - math.exp(-2.5)))


@unit("80")
def _80():
    s = ge.next_goal_home_probability(1.5, 1.0, 30) + ge.next_goal_away_probability(1.5, 1.0, 30) + ge.no_more_goals_probability(1.5, 1.0, 30)
    assert s == pytest.approx(1.0)


@unit("81")
def _81():
    assert ge.no_more_goals_probability(1.2, 1.2, 45) == pytest.approx(math.exp(-1.2))
    assert ge.no_more_goals_probability(1.2, 1.2, 90) == 1.0


@unit("82")
def _82():
    assert ge.goal_next_5_minutes(1.8, 0.9, 10) == pytest.approx(1 - math.exp(-2.7 * 5 / 90))


@unit("83")
def _83():
    assert ge.goal_next_10_minutes(1.8, 0.9, 85) == pytest.approx(1 - math.exp(-2.7 * 5 / 90))  # truncated at FT


@unit("84")
def _84():
    assert ge.goal_next_15_minutes(1.8, 0.9, 30, kappa=0.4) > ge.goal_next_15_minutes(1.8, 0.9, 30, kappa=0.0) * 0.8


@unit("85")
def _85():
    assert ge.goal_before_half_time(1.5, 1.5, 0) == pytest.approx(1 - math.exp(-1.5))
    assert ge.goal_before_half_time(1.5, 1.5, 50) == 0.0


@unit("86")
def _86():
    assert ge.goal_before_full_time(1.5, 1.5, 45) == pytest.approx(1 - math.exp(-1.5))


@unit("88")
def _88():
    r = sm.live_markov_model(2, 0, 80, 1.3, 1.1)
    assert r["p_home"] + r["p_draw"] + r["p_away"] == pytest.approx(1.0) and r["p_home"] > 0.9


@unit("92")
def _92():
    r = sm.pressure_state_model(Q3, [1, 0, 0], 10.0, [0.01, 0.02, 0.05])
    assert simplex_ok(r["pi"]) and 0.1 < r["expected_goals"] < 0.5


@unit("94")
def _94():
    r = li.live_pressure_model(2.7, 0.0, 30, 10)
    assert r["p_goal_window"] == pytest.approx(1 - math.exp(-0.3))


@unit("95")
def _95():
    assert li.pressure_home_index([10, 20], None, [], None, 30) == 1.0
    assert li.pressure_home_index([], None, [], None, 30) == 0.5


@unit("96")
def _96():
    assert li.pressure_away_index([10], None, [10], None, 30) == pytest.approx(0.5)


@unit("97")
def _97():
    assert sm.dynamic_lambda_home(1.4, 0, 0, 0) == 1.4
    assert sm.dynamic_lambda_home(1.4, 1, 0, 0, beta=-0.2) == pytest.approx(1.4 * math.exp(-0.2))


@unit("98")
def _98():
    assert sm.dynamic_lambda_away(1.1, 0, 1.0, 0, gamma=0.3) == pytest.approx(1.1 * math.exp(0.3))


@unit("101")
def _101():
    assert li.dangerous_attack_proxy([[0.1, 0.2], [0.5, np.nan]], [0.5, 0.5]) == pytest.approx(0.5 * 0.28 + 0.5 * 0.5)


@unit("102")
def _102():
    r = sm.possession_pressure_model(P_ABS, 2)
    assert simplex_ok(r["absorption"]) and np.all(r["expected_steps"] >= 1)


@unit("103")
def _103():
    r = sm.corner_pressure_model(P_ABS, 2, 200)
    assert np.allclose(r["within_steps"], r["limit"], atol=1e-10)
    assert np.all(sm.corner_pressure_model(P_ABS, 2, 1)["within_steps"] == P_ABS[:2, 2:])


@unit("105")
def _105():
    assert sm.substitution_impact_model(1.4, 60, [70, 72], [72, 70])["delta_expected_goals"] == pytest.approx(0.0)


@unit("106")
def _106():
    r = sm.live_momentum_model(Q3, [1, 0, 0], [0, 1000])
    assert np.allclose(r["pi_t"][0], [1, 0, 0]) and np.allclose(r["pi_t"][1], r["stationary"], atol=1e-8)


@unit("210")
def _210():
    r = ge.next_goal_market_engine(1.5, 1.0, 60, margin=0.05)
    assert simplex_ok(r["probs"]) and np.sum(1 / r["decimal_odds"]) == pytest.approx(1.05)


@unit("211")
def _211():
    r = ge.no_more_goals_market(1, 1, 1.2, 1.2, 80)
    assert r["p_no_more"] + r["p_more"] == pytest.approx(1) and r["final_score_if_no_goal"] == (1, 1)


@unit("212")
def _212():
    assert ge.goal_in_next_x_minutes(1.5, 1.5, 0, 90) == pytest.approx(1 - math.exp(-3))


@unit("217")
def _217():
    base = ge.next_goal_home_probability(1.4, 1.2, 60)
    assert ge.next_goal_home_given_state(0, 1, 1.4, 1.2, 60) > base  # trailing home pushes
    assert ge.next_goal_home_given_state(1, 1, 1.4, 1.2, 60) == pytest.approx(base)


@unit("218")
def _218():
    assert ge.no_more_goals_given_state(0, 0, 1.4, 1.2, 60) == pytest.approx(ge.no_more_goals_probability(1.4, 1.2, 60))


@unit("271")
def _271():
    rng = np.random.default_rng(0)
    t = rng.exponential(30, 4000)
    p = np.full(t.size, 1 - math.exp(-20 / 30))
    r = ge.time_to_event_calibration(p, t, np.ones(t.size), 20.0, n_bins=1)
    assert r["calibration_error"] < 0.03


@unit("I68")
def _I68():
    t = np.linspace(0, 10, 11)
    assert np.allclose(li.pressure_acceleration(2 * t, t), 2)


@unit("I69")
def _I69():
    x = np.sin(np.linspace(0, 20, 400))
    assert li.pressure_persistence(x, 1) > 0.9


@unit("I70")
def _I70():
    assert li.threat_accumulation([10], [0.2], 20, tau=10) == pytest.approx(0.2 * math.exp(-1))


@unit("I71")
def _I71():
    r = li.goal_hazard_acceleration([30.0], 30.0, bandwidth=5)
    assert r["d1"] == pytest.approx(0) and r["d2"] < 0


@unit("I72")
def _I72():
    r = li.offensive_burst_detector([80, 81, 82, 83, 84, 85], 85, 6, 9.0)
    assert r["count"] == 6 and r["burst"]


@unit("I73")
def _I73():
    assert li.defensive_breakdown_risk(1, 1, 5, 5) == 0.0 and li.defensive_breakdown_risk(2, 1, 5, 5) == 1.0


@unit("I74")
def _I74():
    r = sm.match_regime_detector([2.0], [[0.0], [2.0]], [[1.0], [1.0]], [0.5, 0.5])
    assert r["regime"] == 1 and simplex_ok(r["posterior"])


@unit("I75")
def _I75():
    assert sm.regime_transition_index([0, 0, 1, 1, 0]) == 0.5


@unit("I76")
def _I76():
    assert list(li.momentum_reversal([1, 2, -1, -2, 3])) == [2, 4]


@unit("I77")
def _I77():
    assert li.pressure_asymmetry(3, 1) == 0.5 and li.pressure_asymmetry(0, 0) == 0.0


@unit("I78")
def _I78():
    assert li.counterattack_vulnerability([0, 0], [1, 1]) == 0.5


@unit("I79")
def _I79():
    assert np.allclose(li.sustained_dominance([1, 2, 3, 4], 2, kappa=0), [1.5, 2.5, 3.5])


@unit("I80")
def _I80():
    assert li.sterile_possession_detector(0.7, 0.02, 0.1)["sterile"]
    assert not li.sterile_possession_detector(0.4, 0.02, 0.1)["sterile"]


@unit("I81")
def _I81():
    assert li.shot_quality_acceleration([10, 20, 30], [0.1, 0.2, 0.3]) == pytest.approx(0.01)


@unit("I84")
def _I84():
    r = li.prematch_expectation_deviation(1, 2.7, 45)
    assert r["expected"] == pytest.approx(1.35) and r["z"] < 0


@unit("I85")
def _I85():
    assert sm.bayesian_belief_shift([0.5, 0.5], [0.5, 0.5]) == 0.0
    assert sm.bayesian_belief_shift([1, 0], [0.5, 0.5]) == math.inf


@unit("I86")
def _I86():
    assert ge.remaining_goal_entropy(1.5, 1.2, 90) == pytest.approx(0.0, abs=1e-12)
    assert ge.remaining_goal_entropy(1.5, 1.2, 0) > ge.remaining_goal_entropy(1.5, 1.2, 60)


@unit("I87")
def _I87():
    r = ge.scoreline_transition_risk(1.5, 1.5, 0, 90)
    assert r["p_change"] == pytest.approx(1 - math.exp(-3)) and r["p_home_first"] == pytest.approx(r["p_change"] / 2)


@unit("I88")
def _I88():
    assert li.time_decay_pressure([30, 30], [1, 2], 30) == 3.0


@unit("I89")
def _I89():
    r = li.multi_window_consensus([0.2, 0.2], [0.3, 0.7])
    assert r["consensus"] == pytest.approx(0.2) and r["agreement"] == 1.0


@unit("I90")
def _I90():
    assert ge.goal_chain_probability(1.5, 1.5, 0, 90, 1) == pytest.approx(1 - math.exp(-3))


@unit("I91")
def _I91():
    p0 = ge.corner_burst_probability(10, 18, 3)
    assert p0 == pytest.approx(1 - math.exp(-2) * (1 + 2 + 2))
    assert ge.corner_burst_probability(10, 18, 3, excitation=0.4) > p0 * 0.5


@unit("I92")
def _I92():
    assert li.disciplinary_escalation([60], [2.5], 75, tau=15) == pytest.approx(2.5 * math.exp(-1))


@unit("I93")
def _I93():
    out = li.liquidity_stress_index([1, 1.1, 0.9, 1, 1.05, 3.0], [10, 11, 9, 10, 10.5, 2.0])
    assert np.all(np.isnan(out[:5])) and out[5] > 3


@unit("I94")
def _I94():
    assert np.allclose(li.order_book_instability([3, 1], [1, 3]), [0.5, -0.5])


@unit("I95")
def _I95():
    rng = np.random.default_rng(1)
    e = rng.normal(size=300)
    p = np.r_[np.zeros(3), e[:-3]] + 0.1 * rng.normal(size=300)
    assert li.market_repricing_lag(e, p, 6)["lag"] == 3


@unit("I96")
def _I96():
    p = np.r_[np.linspace(2.0, 2.1, 11), 1.6]
    assert li.event_impact_score(p, 10) < -10


@unit("I97")
def _I97():
    r = li.live_prediction_reliability([0.25, 0.25, 0.25, 0.25], [1, 0, 0, 0], n_bins=4)
    assert r["ece"] == pytest.approx(0.0) and r["brier"] == pytest.approx(0.1875)


def test_every_batch3d_slot_has_a_unit_test():
    assert set(UNIT) == {s["slot_id"] for s in reg.SLOTS if s["batch"] == "3D"}


@pytest.mark.parametrize("sid", sorted(UNIT))
def test_slot_unit(sid):
    UNIT[sid]()
