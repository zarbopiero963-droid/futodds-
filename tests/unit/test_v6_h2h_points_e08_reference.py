"""Independent rational/Decimal references of pair history and points features."""
from decimal import Decimal, localcontext
from fractions import Fraction
import math

import numpy as np
import pytest

from futodds.science.batch2_common import ScienceBatch2Error
from futodds.science.engines_prematch import expected_points
from futodds.science.indicators_prematch import regression_potential
from futodds.science.strength_models import (
    actual_points_vs_xpts_gap, goal_momentum, h2h_model, luck_index, momentum_model, weighted_h2h,
)


@pytest.mark.parametrize("counts,prior", [
    ((0, 0, 0), 5e-324), ((34, 3, 5), 0.5), ((10**308, 0, 10**307), 1e308),
    ((4, 9, 1), 1e308), ((40, 0, 0), 1e-250),
])
@pytest.mark.hard
def test_dirichlet_h2h_fraction(counts, prior):
    numerator = [Fraction(float(x)) + Fraction(prior) for x in counts]
    expected = [float(a / sum(numerator)) for a in numerator]
    np.testing.assert_allclose(h2h_model(*counts, prior=prior), expected, rtol=3e-15, atol=0)


@pytest.mark.parametrize("outcomes,ages,half,prior", [
    ([0, 0, 1, 2, 1], [1, 4, 3, 27, math.nan], 4, 1),
    ([], [], 1, 1e-320),
    ([0, 0, 1], [1075, 1075, 1076], 1, 5e-324),
    ([2, 2], [1, 4000], 5, 1e308),
])
@pytest.mark.hard
def test_decayed_h2h_decimal(outcomes, ages, half, prior):
    with localcontext() as ctx:
        ctx.prec = 200
        weight = [Decimal(float(prior))] * 3
        for y, age in zip(outcomes, ages, strict=True):
            if math.isfinite(age):
                weight[y] += Decimal(2) ** (-Decimal(age) / half)
        expected = [float(x / sum(weight)) for x in weight]
    np.testing.assert_allclose(weighted_h2h(outcomes, ages, half_life=half, prior=prior),
                               expected, rtol=2e-13, atol=0)


@pytest.mark.parametrize("returns,ages,h,p", [
    ([0.9], [1], 1, 1), ([0], [math.inf], 1, 1),
    ([0], [-1], 1, 1), ([], [], 0, 1), ([], [], 1, -1), ([3], [math.nan], 1, 1),
])
def test_decayed_h2h_rejects_bad_domain(returns, ages, h, p):
    with pytest.raises(ScienceBatch2Error):
        weighted_h2h(returns, ages, half_life=h, prior=p)


def _closed_ewma(vals, span):
    clean = [Fraction(float(x)) for x in vals if math.isfinite(x)]
    if not clean:
        return math.nan
    w = Fraction(2, span + 1)
    n = len(clean) - 1
    return float(clean[0] * (1-w)**n +
                 w * sum(x * (1-w)**j for j, x in enumerate(reversed(clean[1:]))))


@pytest.mark.parametrize("goals,points,span", [
    ([3, 1, 2, math.nan, 0], [3, 1, 3, math.nan, 0], 5),
    ([0, 3], [1, 3], 1), ([1e308, 1e308, 1e308], [0, 0, 3], 1000),
    ([0, 17], [0, 3], 2),
])
@pytest.mark.hard
def test_goals_and_points_ewma_expanded_weights(goals, points, span):
    assert goal_momentum(goals, span=span) == pytest.approx(_closed_ewma(goals, span), rel=5e-15, abs=0)
    assert momentum_model(points, span=span) == pytest.approx(_closed_ewma(points, span), rel=5e-15, abs=0)


def test_ewma_domain_controls():
    with pytest.raises(ScienceBatch2Error):
        goal_momentum([-1], span=2)
    with pytest.raises(ScienceBatch2Error):
        momentum_model([4], span=2)
    for span in (0, 1.1, True, 10**500):
        with pytest.raises(ScienceBatch2Error):
            goal_momentum([1], span=span)
    assert math.isnan(momentum_model([math.nan], span=1))


@pytest.mark.parametrize("actual,baseline", [(3, 7), (7, 3), (2, 2), (0, 7)])
@pytest.mark.fast
def test_two_signed_gaps_not_a_forecast(actual, baseline):
    assert regression_potential(actual, baseline) == baseline - actual
    assert actual_points_vs_xpts_gap(actual, baseline) == actual - baseline


@pytest.mark.parametrize("w,n", [((4, 3, 2), 20), ((1e308, 1e308, 1e308), 10),
                                   ((1, 0, 1e-20), 11), ((0, 3, 5), 1)])
@pytest.mark.hard
def test_luck_against_fraction_second_central_moment(w, n):
    mass = [Fraction(float(value)) for value in w]
    p = [m / sum(mass) for m in mass]
    vals = [3, 1, 0]
    mean = sum(pi*x for pi,x in zip(p, vals))
    var = sum(pi*(x-mean)**2 for pi,x in zip(p, vals))
    assert luck_index(4, 3, n_matches=n, p_win=w[0], p_draw=w[1], p_loss=w[2]) == pytest.approx(
        1/math.sqrt(float(n*var)), rel=4e-15, abs=0)


def test_luck_degenerate_and_fixed_gap_scaling():
    assert math.isnan(luck_index(3, 2, n_matches=1, p_win=1, p_draw=0, p_loss=0))
    assert luck_index(3, 2, n_matches=4, points_variance=1e308) == pytest.approx(5e-155, rel=3e-15, abs=0)
    assert luck_index(3, 2, n_matches=4) * 2 == luck_index(3, 2, n_matches=1)
    with pytest.raises(ScienceBatch2Error):
        luck_index(3, 2, n_matches=True)


@pytest.mark.parametrize("masses", [(3, 2, 1), (1e308, 1e308, 1e308), (0, 1, 0), (0, 0, 5e-324)])
@pytest.mark.hard
def test_expected_points_fraction_enumeration(masses):
    weights = [Fraction(float(m)) for m in masses]
    p = [val/sum(weights) for val in weights]
    observed = expected_points(*masses)
    expected = [sum(w*pts for w,pts in zip(p,scores)) for scores in ([3,1,0],[0,1,3],[0,1,0])]
    np.testing.assert_allclose([observed["home_xpts"], observed["away_xpts"], observed["draw_p"]],
                               list(map(float,expected)), rtol=4e-15, atol=0)
