import math

import numpy as np
import pytest

from futodds.science.indicators_core import (
    IndicatorError,
    coefficient_of_variation,
    goal_cost,
    goal_efficiency,
    roma_stability,
    shannon_entropy,
)
from futodds.science.ratings import (
    RatingError,
    elo_expected,
    expected_goals,
    fit_attack_defence,
    rolling_form,
    time_decay_elo,
    time_decay_weighted_mean,
    update_dynamic_elo,
)


def test_time_decay_weights_and_mean():
    # Equal ages → ordinary mean
    values = np.array([1.0, 2.0, 3.0])
    ages = np.array([0.0, 0.0, 0.0])
    assert time_decay_weighted_mean(values, ages, half_life=7.0) == pytest.approx(2.0)
    # Older observations weigh less
    aged = time_decay_weighted_mean(values, np.array([0.0, 7.0, 70.0]), half_life=7.0)
    assert aged == pytest.approx((1*1 + 2*0.5 + 3*0.0009765625) / (1 + 0.5 + 0.0009765625), rel=1e-6)


def test_no_leakage_rejects_negative_ages():
    with pytest.raises(RatingError, match="leakage"):
        time_decay_weighted_mean([1.0, 2.0], [0.0, -1.0], half_life=10.0)
    with pytest.raises(RatingError, match="leakage"):
        time_decay_elo(1600.0, days_idle=-1, half_life=30.0)


def test_nan_handling_in_form():
    assert math.isnan(time_decay_weighted_mean([np.nan, np.nan], [1.0, 2.0], 10.0))
    assert rolling_form([1.0, np.nan, 3.0, 5.0], window=2) == pytest.approx(4.0)
    assert math.isnan(rolling_form([np.nan, np.nan], window=3))


def test_rolling_form_windows():
    vals = [0, 1, 2, 3, 4, 5]
    assert rolling_form(vals, window=3) == pytest.approx(4.0)
    assert rolling_form(vals, window=5) == pytest.approx(3.0)
    assert rolling_form(vals, window=10) == pytest.approx(sum(vals) / 6)


def test_elo_update_direction_and_draw():
    home, away = update_dynamic_elo(1500.0, 1500.0, 1.0, k=20.0, home_advantage=0.0)
    assert home > 1500.0
    assert away < 1500.0
    # Draw with HA=0 leaves equals almost unchanged (exactly unchanged)
    h2, a2 = update_dynamic_elo(1500.0, 1500.0, 0.5, k=20.0, home_advantage=0.0)
    assert h2 == pytest.approx(1500.0)
    assert a2 == pytest.approx(1500.0)
    # Home advantage makes the favourite less rewarded for a home win than the raw 1500-1500 case
    assert elo_expected(1500, 1500, home_advantage=60) > 0.5


def test_time_decay_elo_regresses_to_mean():
    decayed = time_decay_elo(1700.0, days_idle=30.0, half_life=30.0, mean=1500.0)
    assert decayed == pytest.approx(1500 + 200 * 0.5)
    assert time_decay_elo(1700.0, days_idle=0.0, half_life=30.0, mean=1500.0) == pytest.approx(1700.0)


def test_attack_defence_and_expected_goals():
    # Three-team schedule: A is the strongest attack, C the weakest.
    homes = ["A", "A", "B", "B", "C", "C"]
    aways = ["B", "C", "A", "C", "A", "B"]
    hg = [3, 4, 1, 2, 0, 1]
    ag = [0, 1, 2, 0, 3, 2]
    fit = fit_attack_defence(homes, aways, hg, ag)
    assert fit.home_advantage > 1.0
    assert fit.attack["A"] > fit.attack["B"]
    assert set(fit.defence) == {"A", "B", "C"}
    lam_h, lam_a = expected_goals(
        fit.attack["A"], fit.defence["B"], fit.attack["B"], fit.defence["A"], fit.home_advantage
    )
    assert lam_h > lam_a


def test_coefficient_of_variation_guards():
    assert coefficient_of_variation([2.0, 2.0, 2.0], ddof=1) == pytest.approx(0.0)
    assert math.isnan(coefficient_of_variation([1.0], ddof=1))
    assert math.isnan(coefficient_of_variation([-0.000000000001, 0.0, 0.000000000001]))
    assert math.isnan(coefficient_of_variation([np.nan, np.nan]))


def test_goal_cost_and_efficiency_div_by_zero():
    np.testing.assert_allclose(goal_efficiency([2, 0], [4, 5]), [0.5, 0.0])
    # zero resources / zero goals → NaN
    eff = goal_efficiency([2, 1], [0, np.nan])
    assert math.isnan(eff[0]) and math.isnan(eff[1])
    cost = goal_cost([0, 2], [5, 10])
    assert math.isnan(cost[0])
    assert cost[1] == pytest.approx(5.0)
    with pytest.raises(IndicatorError):
        goal_efficiency([-1], [2])


def test_shannon_entropy_uniform_and_degenerate():
    # log2 bits: two-outcome uniform → 1 bit
    assert shannon_entropy([0.5, 0.5], base=2) == pytest.approx(1.0)
    assert shannon_entropy([1.0, 0.0], base=2) == pytest.approx(0.0)
    assert math.isnan(shannon_entropy([0.0, 0.0]))
    with pytest.raises(IndicatorError):
        shannon_entropy([-0.1, 1.1])


def test_roma_stability_is_labelled_proprietary_and_handles_edges():
    series = np.array([1.0, 1.0, 1.0, 1.0])
    ages = np.array([0.0, 3.0, 6.0, 9.0])
    out = roma_stability(series, ages, half_life=9.0)
    assert out["metric"] == "PROPRIETARY_FUTODDS_ROMA_STABILITY"
    assert out["cv"] == pytest.approx(0.0)
    assert out["stability"] == pytest.approx(1.0)
    # leakage guard inherited
    with pytest.raises(RatingError):
        roma_stability([1.0, 2.0], [0.0, -2.0], half_life=5.0)
    empty = roma_stability([np.nan], [1.0], half_life=5.0)
    assert math.isnan(empty["stability"])
