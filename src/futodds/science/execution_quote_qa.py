"""E07 #233/#241: bounded executed flow and descriptive weighted midpoint."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from fractions import Fraction


@dataclass(frozen=True)
class TradePrint:
    series: str
    event_key: str
    occurred_at: datetime
    available_at: datetime
    units: int
    aggressor: str


@dataclass(frozen=True)
class FlowBounds:
    total_units: int
    unknown_units: int
    lower: Fraction
    upper: Fraction


def _utc(value: datetime) -> bool:
    return isinstance(value, datetime) and value.utcoffset() == timedelta(0)


def _amount(value: int) -> bool:
    return type(value) is int and 0 <= value < 2**64


def signed_execution_bounds(
    prints: tuple[TradePrint, ...], *, series: str, start: datetime,
    end: datetime, cutoff: datetime, complete: bool
) -> FlowBounds:
    """Bound normalized signed execution volume without guessing missing sides."""
    if (
        complete is not True
        or not isinstance(series, str) or not series.strip()
        or not all(_utc(t) for t in (start, end, cutoff))
        or not start < end <= cutoff
        or not 1 <= len(prints) <= 65536
    ):
        raise ValueError("nonempty complete execution window required")
    totals = {"BUY": 0, "SELL": 0, "UNKNOWN": 0}
    keys = set()
    for p in prints:
        if (
            not isinstance(p, TradePrint)
            or p.series != series
            or not isinstance(p.event_key, str) or not p.event_key.strip()
            or p.event_key in keys
            or not _amount(p.units) or p.units == 0
            or not isinstance(p.aggressor, str) or p.aggressor not in totals
            or not all(_utc(t) for t in (p.occurred_at, p.available_at))
            or not start <= p.occurred_at < end
            or not p.occurred_at <= p.available_at <= cutoff
        ):
            raise ValueError("invalid, duplicate or unavailable trade print")
        keys.add(p.event_key)
        totals[p.aggressor] += p.units
    volume = sum(totals.values())
    unknown = totals["UNKNOWN"]
    signed = totals["BUY"] - totals["SELL"]
    return FlowBounds(volume, unknown, Fraction(signed - unknown, volume),
                      Fraction(signed + unknown, volume))


def weighted_midpoint(
    *, bid_ticks: int, ask_ticks: int, bid_units: int, ask_units: int,
    observed_at: datetime, available_at: datetime, cutoff: datetime,
    max_age: timedelta,
) -> Fraction:
    """Return descriptive weighted midpoint of a synchronized quote pair."""
    if (
        not all(_amount(v) for v in (bid_ticks, ask_ticks, bid_units, ask_units))
        or bid_ticks > ask_ticks
        or not bid_units or not ask_units
        or not all(_utc(t) for t in (observed_at, available_at, cutoff))
        or not observed_at <= available_at <= cutoff
        or not isinstance(max_age, timedelta) or not timedelta(0) <= max_age <= timedelta(days=1)
        or cutoff - observed_at > max_age
    ):
        raise ValueError("invalid, crossed, stale, or unavailable quote pair")
    return Fraction(ask_ticks * bid_units + bid_ticks * ask_units, bid_units + ask_units)
