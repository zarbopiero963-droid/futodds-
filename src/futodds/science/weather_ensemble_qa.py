"""E07 #135 and #176: weather-conditioned rate adjustment and marginalization."""
from dataclasses import dataclass
from fractions import Fraction
from math import exp, fsum, isfinite

from .spatial_exposure_qa import _identifier, _int


def _scalar(value: float, lower: float, upper: float) -> float:
    if type(value) not in (int, float) or not lower <= value <= upper:
        raise ValueError("invalid scalar or unit range")
    return float(value)


@dataclass(frozen=True)
class ForecastWindow:
    issued_ms: int
    available_ms: int
    valid_from_ms: int
    valid_to_ms: int

    def validate(self, *, cutoff_ms: int, kickoff_ms: int) -> None:
        cutoff = _int(cutoff_ms, 0, 2**63 - 1)
        kickoff = _int(kickoff_ms, cutoff + 1, 2**63 - 1)
        issued = _int(self.issued_ms, 0, cutoff)
        _int(self.available_ms, issued, cutoff)
        _int(self.valid_from_ms, issued, kickoff)
        _int(self.valid_to_ms, kickoff + 1, 2**63 - 1)


@dataclass(frozen=True)
class WeatherInputs:
    temp_c: float
    rain_mm_per_h: float
    wind_m_per_s: float

    def vector(self) -> tuple[float, float, float]:
        return (_scalar(self.temp_c, -60, 65), _scalar(self.rain_mm_per_h, 0, 500),
                _scalar(self.wind_m_per_s, 0, 120))


@dataclass(frozen=True)
class WeatherRateImpact:
    log_rate_ratio: float
    rate_ratio: float
    mean: float


def weather_rate_impact(
    baseline: float, reference: WeatherInputs, weather: WeatherInputs,
    coefficients: tuple[float, float, float], forecast: ForecastWindow, *,
    fit_available_ms: int, cutoff_ms: int, kickoff_ms: int,
) -> WeatherRateImpact:
    """Apply externally fitted log-link coefficients for a matched fixture.

    Baseline is the expected count under the supplied reference weather.
    No coefficient, causal weather effect, prediction distribution or
    meaningful extrapolation beyond the fitted domain is inferred.
    """
    forecast.validate(cutoff_ms=cutoff_ms, kickoff_ms=kickoff_ms)
    _int(fit_available_ms, 0, cutoff_ms)
    prior = _scalar(baseline, 0, 10_000)
    if type(coefficients) is not tuple or len(coefficients) != 3:
        raise ValueError("three coefficients required in weather vector order")
    beta = tuple(_scalar(b, -10, 10) for b in coefficients)
    delta = fsum(b * (x - r) for b, x, r in zip(beta, weather.vector(), reference.vector()))
    if not isfinite(delta) or abs(delta) > 10:
        raise ValueError("outside supported log-rate adjustment")
    ratio = exp(delta)
    return WeatherRateImpact(delta, ratio, prior * ratio)


def _mass(value: int | Fraction) -> Fraction:
    if type(value) not in (int, Fraction) or not 0 <= value <= 1:
        raise ValueError("probability mass must be an exact fraction in [0,1]")
    return Fraction(value)


@dataclass(frozen=True)
class ConditionalWeatherForecast:
    regime_id: str
    match_id: str
    event_space_id: str
    cutoff_ms: int
    available_ms: int
    probabilities: tuple[tuple[str, int | Fraction], ...]


def marginalize_weather_regimes(
    regime_weights: tuple[tuple[str, int | Fraction], ...],
    forecasts: tuple[ConditionalWeatherForecast, ...],
    window: ForecastWindow, *, match_id: str, event_space_id: str,
    outcomes: tuple[str, ...], cutoff_ms: int, kickoff_ms: int,
) -> tuple[tuple[str, Fraction], ...]:
    """Law of total probability with externally qualified weather regimes."""
    window.validate(cutoff_ms=cutoff_ms, kickoff_ms=kickoff_ms)
    _identifier(match_id)
    _identifier(event_space_id)
    if type(outcomes) is not tuple or len(outcomes) < 2:
        raise ValueError("explicit common outcome space required")
    labels = {_identifier(k) for k in outcomes}
    if len(labels) != len(outcomes):
        raise ValueError("outcome labels must be unique")
    weights: dict[str, Fraction] = {}
    for regime, mass in regime_weights:
        if _identifier(regime) in weights:
            raise ValueError("duplicate regime weight")
        weights[regime] = _mass(mass)
    if sum(weights.values()) != 1:
        raise ValueError("regime probabilities must sum exactly to one")
    total = dict.fromkeys(outcomes, Fraction())
    seen: set[str] = set()
    for fx in forecasts:
        k = _identifier(fx.regime_id)
        if k not in weights or k in seen:
            raise ValueError("unknown or duplicate forecast regime")
        seen.add(k)
        if fx.match_id != match_id or fx.event_space_id != event_space_id:
            raise ValueError("mismatched fixture or event space")
        _int(fx.cutoff_ms, cutoff_ms, cutoff_ms)
        _int(fx.available_ms, window.available_ms, cutoff_ms)
        vector: dict[str, Fraction] = {}
        for label, mass in fx.probabilities:
            if _identifier(label) not in labels or label in vector:
                raise ValueError("mismatched or duplicate outcome")
            vector[label] = _mass(mass)
        if vector.keys() != labels or sum(vector.values()) != 1:
            raise ValueError("incomplete or non-normalized conditional")
        for label, mass in vector.items():
            total[label] += weights[k] * mass
    if seen != weights.keys():
        raise ValueError("missing conditional for a declared regime")
    return tuple(total.items())
