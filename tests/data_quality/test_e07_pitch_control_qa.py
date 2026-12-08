"""Independent Decimal geometry and contract tests for E07 #130."""
from dataclasses import replace
from decimal import Decimal as D, localcontext
from random import Random

import pytest

from futodds.science.pitch_control_qa import TrackingPlayer, pitch_control_margin
from futodds.science.spatial_exposure_qa import Pitch


PITCH = Pitch(10_500, 6_800)
HOME = TrackingPlayer("home", 4_000, 3_400, 200, 0)
AWAY = TrackingPlayer("away", 6_000, 3_400, 0, 0)
OPTS = dict(
    observed_ms=1000, available_ms=1100, cutoff_ms=1200,
    maximum_age_ms=200, reaction_ms=500, run_speed_cm_s=500,
)


def test_axis_and_sign():
    value = pitch_control_margin(PITCH, (5_000, 3_400), (HOME,), (AWAY,), **OPTS)
    assert (value.home_seconds, value.away_seconds) == (2.3, 2.5)
    assert value.home_margin_seconds == pytest.approx(0.2)
    swapped = pitch_control_margin(PITCH, (5_000, 3_400), (AWAY,), (HOME,), **OPTS)
    assert swapped.home_margin_seconds == -value.home_margin_seconds
    tied = pitch_control_margin(
        PITCH, (5_000, 3_400), (replace(HOME, vx_cm_s=0),), (AWAY,), **OPTS,
    )
    assert tied.home_margin_seconds == 0


def test_two_hundred_independent_decimal_races():
    rng = Random(130)
    with localcontext() as ctx:
        ctx.prec = 48
        for _ in range(200):
            target = rng.randrange(10_501), rng.randrange(6_801)
            reaction = rng.randrange(2001)
            speed = rng.randrange(1, 1501)
            players = tuple(
                TrackingPlayer(str(i), rng.randrange(10_501), rng.randrange(6_801),
                               rng.randrange(-600, 601), rng.randrange(-600, 601))
                for i in range(8)
            )
            out = pitch_control_margin(
                PITCH, target, players[:4], players[4:],
                **(OPTS | dict(reaction_ms=reaction, run_speed_cm_s=speed)),
            )
            delay = D(reaction) / 1000

            def oracle(side):
                distances = []
                for p in side:
                    future_x = D(p.x_cm) + D(p.vx_cm_s) * delay
                    future_y = D(p.y_cm) + D(p.vy_cm_s) * delay
                    distances.append((D(target[0]) - future_x)**2 + (D(target[1]) - future_y)**2)
                return delay + min(distances).sqrt() / D(speed)

            left, right = oracle(players[:4]), oracle(players[4:])
            assert out.home_seconds == pytest.approx(float(left), rel=5e-15)
            assert out.away_seconds == pytest.approx(float(right), rel=5e-15)
            assert out.home_margin_seconds == pytest.approx(float(right - left), abs=3e-12)


@pytest.mark.parametrize("opts", [
    {"available_ms": 999}, {"available_ms": 1201}, {"maximum_age_ms": 199},
    {"cutoff_ms": True}, {"reaction_ms": -1}, {"run_speed_cm_s": 0},
])
def test_bad_provenance_or_units_rejected(opts):
    with pytest.raises(ValueError):
        pitch_control_margin(PITCH, (0, 0), (HOME,), (AWAY,), **(OPTS | opts))


@pytest.mark.parametrize("target, home, away", [
    ((-1, 0), (HOME,), (AWAY,)),
    ((0, 0), (), (AWAY,)),
    ((0, 0), (HOME,), (HOME,)),
    ((0, 0), (HOME,) * 12, (AWAY,)),
    ((0, 0), (replace(HOME, vx_cm_s=1200, vy_cm_s=1200),), (AWAY,)),
    ((0, 0), (replace(HOME, x_cm=True),), (AWAY,)),
])
def test_bad_geometry_or_side_rejected(target, home, away):
    with pytest.raises(ValueError):
        pitch_control_margin(PITCH, target, home, away, **OPTS)
