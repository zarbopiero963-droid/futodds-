"""Independent Decimal/Fraction references for football Elo and rating decay."""
from decimal import Decimal, localcontext
from fractions import Fraction
import math
import sys

import numpy as np
import pytest

from futodds.science.ratings import (
    RatingError,
    elo_expected,
    elo_update,
    expected_goals,
    time_decay_elo,
    time_decay_weighted_mean,
    time_decay_weights,
    update_dynamic_elo,
)

D = Decimal.from_float
Q = Fraction
MAX = sys.float_info.max
TINY = math.ulp(0.0)


def _decimal_elo(rating, opponent, advantage, scale):
    with localcontext() as ctx:
        # Exact binary-endpoint decimals plus cancellation at the extremes.
        ctx.prec = 1300
        exponent = (D(opponent) - D(rating) - D(advantage)) / D(scale)
        if exponent > 400:
            return Decimal(0)
        if exponent < -400:
            return Decimal(1)
        return 1 / (1 + (Decimal(10) ** exponent))


def _binary_weight(half_lives):
    """Exact dyadic powers for integral half-life ages, no float exponent."""
    return Q(1, 1 << half_lives)


@pytest.mark.hard
@pytest.mark.parametrize("rating,opponent,advantage,scale", [
    (1500., 1500., 0., 400.),
    (1500., 1680., 60., 400.),
    (1680., 1500., -60., 400.),
    (0., 254., 2., 1.),
    (0., 324., 0., 1.),
    (0., 310., 0., 1.),  # Old direct exponent overflowed before reciprocal.
    (0., 1., 0., TINY),
    (MAX, -MAX, 0., MAX),  # Opposite signs overflow before scaling.
    (-MAX, MAX, MAX, MAX),  # Overflow in difference, then cancellation.
    (-MAX, MAX, 0., TINY),  # Exact quotient exceeds binary64.
])
def test_elo_decimal_expectation_rating_and_tail(rating, opponent, advantage, scale):
    expected = float(_decimal_elo(rating, opponent, advantage, scale))
    actual = elo_expected(rating, opponent, advantage, scale)
    assert 0 <= actual <= 1
    assert actual == pytest.approx(expected, rel=3e-15, abs=0)
    if expected == 0:
        assert actual == 0.0
    update, reused = elo_update(rating, opponent, 0.5, 16., home_advantage=advantage, scale=scale)
    with localcontext() as ctx:
        ctx.prec = 1300
        reference = float(D(rating) + Decimal(16) * (Decimal("0.5") - _decimal_elo(
            rating, opponent, advantage, scale)))
    assert reused == actual
    assert update == pytest.approx(reference, rel=2e-15, abs=0)


@pytest.mark.hard
@pytest.mark.parametrize("score,advantage,k", [
    (0.0, 60., 20.), (0.5, 60., 20.), (1.0, 60., 20.),
    (0.125, -17.5, 7.), (0.37, 100., 0.),
])
def test_dynamic_elo_decimal_and_conservation(score, advantage, k):
    home, away, scale = 1561., 1443., 295.
    e = _decimal_elo(home, away, advantage, scale)
    with localcontext() as ctx:
        ctx.prec = 1300
        delta = D(k) * (D(score) - e)
        reference = float(D(home) + delta), float(D(away) - delta)
    got = update_dynamic_elo(home, away, score, home_advantage=advantage, scale=scale, k=k)
    assert got == pytest.approx(reference, rel=0, abs=3e-13)
    assert sum(got) == pytest.approx(home + away, rel=0, abs=6e-13)


@pytest.mark.fast
@pytest.mark.parametrize("kwargs", [
    {"rating":math.inf}, {"opponent":math.nan}, {"home_advantage":math.nan},
    {"scale":0.0}, {"scale":-1.0}, {"scale":math.inf},
])
def test_elo_invalid_inputs_remain_rejected(kwargs):
    with pytest.raises(RatingError):
        elo_expected(**({"rating":1000., "opponent":1200.} | kwargs))


@pytest.mark.hard
@pytest.mark.parametrize("age,rating,mean,half_life", [
    (0, 1700., 1500., 30.),
    (1, 1700., 1500., 30.),
    (8, 1200., 1500., 30.),
    (1, MAX, -MAX, 1.),
    (0, MAX, -MAX, 1.),
    (1074, MAX, 0., 1.),
    (1075, MAX, 0., 1.),
    (1400, MAX, 0., 1.),
])
def test_decay_elo_exact_dyadic_reference(age, rating, mean, half_life):
    w = _binary_weight(age)
    expected = float(Q(mean) + (Q(rating) - Q(mean)) * w)
    abs_weight = time_decay_weights([age * half_life], half_life)[0]
    assert abs_weight == float(w)
    assert time_decay_elo(rating, age * half_life, half_life, mean) == pytest.approx(
        expected, rel=3e-15, abs=0.0
    )


@pytest.mark.hard
@pytest.mark.parametrize("rating,mean,age,half_life", [
    (0.0, 1e308, 2.0**-54, 1.0),
    (0.0, 1e308, TINY, 1e308),
    (0.0, -1e308, TINY, 1.0),
    (MAX, -MAX, 0.25, 1.0),
    (MAX, -MAX, 1.0, 1.0),
])
def test_decay_elo_preserves_small_complement(rating, mean, age, half_life):
    with localcontext() as ctx:
        ctx.prec = 800
        r, m, d, h = map(Decimal.from_float, (rating, mean, age, half_life))
        w = Decimal(2) ** (-d / h)
        expected = float(w * r + (1 - w) * m)
    actual = time_decay_elo(rating, age, half_life, mean)
    assert actual == pytest.approx(expected, rel=3e-15, abs=0.0)


@pytest.mark.hard
@pytest.mark.parametrize("values,ages,half_life", [
    ([3., 5., 30.], [0, 2, 4], 20.),
    ([1., 9.], [2000, 2001], 1.),
    ([9., 1., -7.], [1210, 1206, 1210], 5.),
    ([MAX, MAX, MAX], [2002, 2002, 2002], 1.),
    ([MAX, -MAX, 24.], [2100, 2100, 2101], 1.),
    ([0., MAX], [2000, 3400], 1.),
    ([math.nan, 3., 9.], [0, 2550, 2552], 7.),
    ([3., 9., 1.], [math.nan, 2550, 2552], 7.),
])
def test_team_strength_relative_weights_exact_rational(values, ages, half_life):
    valid = [(Q(v), _binary_weight(a)) for v, a in zip(values, ages)
             if math.isfinite(v) and math.isfinite(a)]
    expected = float(sum(v * w for v, w in valid) / sum(w for _, w in valid))
    scaled_ages = np.array(ages, dtype=float) * half_life
    actual = time_decay_weighted_mean(values, scaled_ages, half_life)
    assert actual == pytest.approx(expected, rel=3e-15, abs=0.0)
    translated = time_decay_weighted_mean(values, scaled_ages + (4096 * half_life), half_life)
    assert translated == actual


@pytest.mark.fast
@pytest.mark.parametrize("age,half_life", [(-1.,1.), (math.inf,1.), (0.,0.), (0.,math.nan)])
def test_age_and_half_life_no_leakage_contract(age, half_life):
    with pytest.raises(RatingError):
        time_decay_weighted_mean([math.nan, 7.], [age, 0.], half_life)
    with pytest.raises(RatingError):
        time_decay_weights([age], half_life)


@pytest.mark.fast
def test_decay_nan_no_valid_sample_and_absolute_underflow_contract():
    assert math.isnan(time_decay_weighted_mean([math.nan], [0.], 1.))
    assert math.isnan(time_decay_elo(1500., math.nan, 1.))
    with np.errstate(all="raise"):
        assert time_decay_weights([MAX], TINY)[0] == 0.0
    assert np.isnan(time_decay_weights([math.nan], 1.)[0])


@pytest.mark.hard
@pytest.mark.parametrize("att_h,def_a,att_a,def_h,ha,base", [
    (1.2, 0.9, 0.8, 1.1, 1.15, 1.0),
    (2.0, 0.5, 1.5, 0.5, 1.125, 0.75),
    (1e300, 1e-300, 1e200, 1e-200, 1.25, 2.0),
    (1e-280, 1e280, 1e280, 1e-280, 0.50, 1e-120),
])
def test_team_strength_expected_goals_exact_factors(att_h, def_a, att_a, def_h, ha, base):
    home = Q(base) * Q(att_h) * Q(def_a) * Q(ha)
    away = Q(base) * Q(att_a) * Q(def_h)
    assert expected_goals(att_h, def_a, att_a, def_h, ha, base_rate=base) == pytest.approx(
        (float(home),float(away)), rel=3e-15, abs=0.0
    )
