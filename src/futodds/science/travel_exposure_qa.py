"""E07 candidate travel exposures. These are inputs, not performance estimates."""
from datetime import datetime, timedelta, timezone
from math import atan2, cos, hypot, isfinite, pi, radians, remainder, sin
from zoneinfo import ZoneInfo


def _utc(value: datetime) -> datetime:
    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise ValueError("timezone-aware timestamp required")
    utc = value.astimezone(timezone.utc)
    if utc.astimezone(value.tzinfo).replace(tzinfo=None) != value.replace(tzinfo=None):
        raise ValueError("nonexistent local timestamp")
    return utc


def itinerary_exposure(
    depart: datetime, arrive: datetime, kickoff: datetime, *, known_at: datetime, cutoff: datetime
) -> tuple[timedelta, timedelta]:
    """Elapsed travel and arrival-to-match time from the supplied itinerary."""
    d, a, k, known, cut = map(_utc, (depart, arrive, kickoff, known_at, cutoff))
    if not d < a <= k or not known <= cut < k:
        raise ValueError("inconsistent itinerary or cutoff")
    return a - d, k - a


def destination_clock_shift(
    origin_zone: str, venue_zone: str, arrive: datetime
) -> timedelta:
    """Shortest signed wall-clock change at the same instant, not symptoms."""
    when = _utc(arrive)
    if any(type(zone) is not str or not zone for zone in (origin_zone, venue_zone)):
        raise ValueError("IANA zone key required")
    origin = when.astimezone(ZoneInfo(origin_zone)).utcoffset()
    venue = when.astimezone(ZoneInfo(venue_zone)).utcoffset()
    day = timedelta(days=1)
    half = day / 2
    shift = (venue - origin + half) % day - half
    if shift == -half:
        raise ValueError("ambiguous twelve-hour clock shift")
    return shift


def _number(value: float, lower: float, upper: float) -> float:
    if type(value) not in (int, float) or not lower <= value <= upper or not isfinite(value):
        raise ValueError("value outside supported physical interval")
    return float(value)


def standard_pressure_ratio(origin_m: float, venue_m: float) -> float:
    """Standard atmosphere venue-to-origin pressure, geopotential metres."""
    def temp_ratio(h: float) -> float:
        return 1.0 - 0.0065 * _number(h, 0.0, 11000.0) / 288.15
    return (temp_ratio(venue_m) / temp_ratio(origin_m)) ** (9.80665 / ((8314.32 / 28.9644) * 0.0065))


def spherical_distance_km(
    origin_lat: float, origin_lon: float, venue_lat: float, venue_lon: float
) -> float:
    """Great-circle arc on a sphere with stated radius; not itinerary length."""
    lat_a, lat_b = (radians(_number(x, -90.0, 90.0)) for x in (origin_lat, venue_lat))
    lon_a = _number(origin_lon, -180.0, 180.0)
    lon_b = _number(venue_lon, -180.0, 180.0)
    delta = radians(remainder(lon_b - lon_a, 360.0))
    if lat_a == lat_b and (delta == 0.0 or abs(lat_a) == pi / 2):
        return 0.0
    cross = hypot(cos(lat_b) * sin(delta),
                  cos(lat_a) * sin(lat_b) - sin(lat_a) * cos(lat_b) * cos(delta))
    dot = sin(lat_a) * sin(lat_b) + cos(lat_a) * cos(lat_b) * cos(delta)
    return 6371.0088 * atan2(cross, dot)
