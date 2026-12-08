"""E07 candidate pre-match meteorological exposures, not fitted adjustments."""
from dataclasses import dataclass
from datetime import datetime, timezone
from math import cos, isfinite, radians, sin


def _instant(value: datetime) -> datetime:
    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise ValueError("timezone-aware timestamp required")
    utc = value.astimezone(timezone.utc)
    if utc.astimezone(value.tzinfo).replace(tzinfo=None) != value.replace(tzinfo=None):
        raise ValueError("nonexistent local timestamp")
    return utc


def _measurement(value: float, lower: float, upper: float) -> float:
    if type(value) not in (int, float) or not lower <= value <= upper or not isfinite(value):
        raise ValueError("measurement outside supported domain")
    return float(value)


@dataclass(frozen=True)
class ForecastRun:
    """Caller-qualified archived forecasts for exactly one venue and run."""
    venue: str
    run: str
    issued_at: datetime
    available_at: datetime

    def before(self, cutoff: datetime) -> datetime:
        if any(type(x) is not str or not x.strip() for x in (self.venue, self.run)):
            raise ValueError("venue and run required")
        issue, seen, cut = map(_instant, (self.issued_at, self.available_at, cutoff))
        if not issue <= seen <= cut:
            raise ValueError("forecast not available at cutoff")
        return cut


def _point(run: ForecastRun, valid_at: datetime, kickoff: datetime, cutoff: datetime) -> None:
    if not run.before(cutoff) < _instant(kickoff) == _instant(valid_at):
        raise ValueError("forecast point must be the kickoff, strictly after cutoff")


def kickoff_wind(
    run: ForecastRun, *, valid_at: datetime, kickoff: datetime, cutoff: datetime,
    speed_mps: float, from_deg: float, pitch_deg: float,
) -> tuple[float, float]:
    """Wind velocity along the oriented pitch and to its right, m/s."""
    _point(run, valid_at, kickoff, cutoff)
    speed = _measurement(speed_mps, 0, 150)
    relative = radians(_measurement(from_deg, 0, 360) - _measurement(pitch_deg, 0, 360))
    return -speed * cos(relative), -speed * sin(relative)


@dataclass(frozen=True)
class RainInterval:
    run: ForecastRun
    start: datetime
    end: datetime
    depth_um: int  # Increment, not accumulation since forecast initialization.


def accumulated_rain_um(
    run: ForecastRun, intervals: tuple[RainInterval, ...], *,
    start: datetime, end: datetime, cutoff: datetime, kickoff: datetime,
) -> int:
    """Sum a complete, supplied partition of the forecast window in μm."""
    cut = run.before(cutoff)
    expected, stop, kick = map(_instant, (start, end, kickoff))
    if (not cut < kick or not expected < stop or not expected <= kick <= stop
            or expected < _instant(run.issued_at)):
        raise ValueError("invalid forecast window")
    total = 0
    for part in intervals:
        right = _instant(part.end)
        if (part.run.venue != run.venue or part.run.run != run.run
                or _instant(part.run.issued_at) != _instant(run.issued_at)
                or _instant(part.run.available_at) != _instant(run.available_at)
                or _instant(part.start) != expected or not expected < right <= stop
                or type(part.depth_um) is not int or not 0 <= part.depth_um <= 1_000_000_000):
            raise ValueError("foreign, overlapping, missing or invalid interval")
        expected = right
        total += part.depth_um
    if expected != stop:
        raise ValueError("forecast window not completely covered")
    return total


def kickoff_temperature_anomaly(
    run: ForecastRun, *, valid_at: datetime, kickoff: datetime, cutoff: datetime,
    forecast_c: float, normal_c: float, normal_venue: str, normal_available_at: datetime,
) -> float:
    """Difference in °C vs a supplied, point-in-time-compatible local normal."""
    _point(run, valid_at, kickoff, cutoff)
    if normal_venue != run.venue or _instant(normal_available_at) > _instant(cutoff):
        raise ValueError("normal unavailable or not local")
    return _measurement(forecast_c, -100, 65) - _measurement(normal_c, -100, 65)
