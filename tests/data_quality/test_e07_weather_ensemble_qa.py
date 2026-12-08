"""Independent product and Cartesian atom tests for E07 #135/#176."""
from dataclasses import replace
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from random import Random

import pytest

from futodds.science.weather_ensemble_qa import (
    ConditionalWeatherForecast, ForecastWindow, WeatherInputs,
    marginalize_weather_regimes, weather_rate_impact,
)


WINDOW = ForecastWindow(10, 20, 100, 160)
KW = dict(cutoff_ms=70, kickoff_ms=110)
REF = WeatherInputs(12, 0, 3)


def test_reference_no_change_and_zero_baseline():
    out = weather_rate_impact(2, REF, REF, (1, 0, 0), WINDOW, fit_available_ms=50, **KW)
    assert (out.log_rate_ratio, out.rate_ratio, out.mean) == (0, 1, 2)
    assert weather_rate_impact(0, REF, REF, (1, 0, 0), WINDOW,
                               fit_available_ms=50, **KW).mean == 0


def test_separate_rate_multiplier_decimal_product():
    rng = Random(135)
    with localcontext() as ctx:
        ctx.prec = 48
        for _ in range(160):
            coords = rng.randrange(-18, 30), rng.randrange(0, 25), rng.randrange(0, 25)
            coeffs = tuple(rng.randrange(-70, 71) / 1024 for _ in range(3))
            out = weather_rate_impact(3.125, REF, WeatherInputs(*coords), coeffs, WINDOW,
                                      fit_available_ms=70, **KW)
            ratio = D(1)
            for x, r, b in zip(coords, (12, 0, 3), coeffs):
                ratio *= (D(b) * (D(x) - D(r))).exp()
            assert out.rate_ratio == pytest.approx(float(ratio), rel=5e-15)
            assert out.mean == pytest.approx(float(D("3.125") * ratio), rel=5e-15)


@pytest.mark.parametrize("win, fit, weather, coefficients", [
    (replace(WINDOW, available_ms=71), 50, REF, (0, 0, 0)),
    (replace(WINDOW, issued_ms=21), 50, REF, (0, 0, 0)),
    (replace(WINDOW, valid_to_ms=110), 50, REF, (0, 0, 0)),
    (replace(WINDOW, valid_from_ms=111), 50, REF, (0, 0, 0)),
    (WINDOW, 71, REF, (0, 0, 0)),
    (WINDOW, 50, replace(REF, temp_c=float("nan")), (0, 0, 0)),
    (WINDOW, 50, replace(REF, rain_mm_per_h=-1), (0, 0, 0)),
    (WINDOW, 50, replace(REF, rain_mm_per_h=40), (0, 1, 0)),
    (WINDOW, 50, REF, (0, 0)),
])
def test_weather_rate_fail_closed(win, fit, weather, coefficients):
    with pytest.raises(ValueError):
        weather_rate_impact(2, REF, weather, coefficients, win, fit_available_ms=fit, **KW)


LABELS = ("H", "D", "A")
REGIMES = ("dry", "wet", "windy")
INPUTS = KW | dict(match_id="fixture", event_space_id="1X2", outcomes=LABELS)


def by_regime(regime, masses):
    return ConditionalWeatherForecast(regime, "fixture", "1X2", 70, 60,
                                      tuple(zip(LABELS, masses, strict=True)))


def test_weather_total_probability_independent_joint_atoms():
    rng = Random(176)
    for _ in range(100):
        sample = [rng.choice(REGIMES) for _ in range(30)] + list(REGIMES)
        labels = {k: [rng.choice(LABELS) for _ in range(13)] for k in REGIMES}
        joint = [label for regime in sample for label in labels[regime]]
        mixtures = tuple((k, F(sample.count(k), len(sample))) for k in REGIMES)
        obs = tuple(by_regime(k, (F(labels[k].count(l), 13) for l in LABELS)) for k in REGIMES)
        result = marginalize_weather_regimes(mixtures, tuple(reversed(obs)), WINDOW, **INPUTS)
        assert result == tuple((label, F(joint.count(label), len(joint))) for label in LABELS)
        assert sum(p for _, p in result) == 1


W = (("dry", F(1, 4)), ("wet", F(3, 4)))
A = by_regime("dry", (1, 0, 0))
B = by_regime("wet", (0, F(1, 2), F(1, 2)))


def test_reference_vector_and_output_order():
    assert marginalize_weather_regimes(W, (B, A), WINDOW, **INPUTS) == (
        ("H", F(1, 4)), ("D", F(3, 8)), ("A", F(3, 8)),
    )


@pytest.mark.parametrize("weights,checks", [
    (W, (A,)),
    (W, (A, B, B)),
    (W + (W[0],), (A, B)),
    ((("dry", 0.25), ("wet", F(3, 4))), (A, B)),
    ((("dry", F(1, 4)), ("wet", F(1, 4))), (A, B)),
    (W, (A, replace(B, available_ms=71))),
    (W, (A, replace(B, available_ms=19))),
    (W, (A, replace(B, cutoff_ms=69))),
    (W, (A, replace(B, match_id="other"))),
    (W, (A, replace(B, event_space_id="other"))),
    (W, (A, replace(B, probabilities=(("H", 1), ("H", 0), ("A", 0))))),
    (W, (A, by_regime("wet", (0, F(1, 2), 0)))),
])
def test_bad_event_space_or_mass_rejected(weights, checks):
    with pytest.raises(ValueError):
        marginalize_weather_regimes(weights, checks, WINDOW, **INPUTS)
