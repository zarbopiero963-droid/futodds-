"""E07 #239: time-weighted bounds for displayed quote coverage."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from fractions import Fraction


@dataclass(frozen=True)
class QuoteInterval:
    series: str
    start: datetime
    end: datetime
    available_at: datetime
    bid_ticks: int
    ask_ticks: int
    bid_units: int
    ask_units: int


@dataclass(frozen=True)
class QuoteCoverage:
    covered_share: Fraction
    qualifying_lower: Fraction
    qualifying_upper: Fraction


def _utc(value: datetime) -> bool:
    return isinstance(value, datetime) and value.utcoffset() == timedelta(0)


def quote_coverage(
    intervals: tuple[QuoteInterval, ...],
    *,
    series: str,
    start: datetime,
    end: datetime,
    cutoff: datetime,
    max_spread_ticks: int,
    min_side_units: int,
) -> QuoteCoverage:
    """Bound elapsed time meeting both thresholds without filling unobserved gaps."""
    if (
        not isinstance(series, str) or not series.strip()
        or not all(_utc(t) for t in (start, end, cutoff))
        or not start < end <= cutoff
        or type(max_spread_ticks) is not int or not 0 <= max_spread_ticks < 2**64
        or type(min_side_units) is not int or not 1 <= min_side_units < 2**64
        or len(intervals) > 65536
    ):
        raise ValueError("invalid exposure domain")
    us = timedelta(microseconds=1)
    total = (end - start) // us
    covered = qualifying = 0
    previous_end = start
    for q in intervals:
        if (
            not isinstance(q, QuoteInterval)
            or q.series != series
            or not all(_utc(t) for t in (q.start, q.end, q.available_at))
            or not previous_end <= q.start < q.end <= end
            or not q.end <= q.available_at <= cutoff
            or not all(type(v) is int and 0 <= v < 2**64 for v in (
                q.bid_ticks, q.ask_ticks, q.bid_units, q.ask_units
            ))
            or not q.bid_ticks <= q.ask_ticks
        ):
            raise ValueError("invalid, overlapping, or crossed quote interval")
        duration = (q.end - q.start) // us
        covered += duration
        if q.ask_ticks - q.bid_ticks <= max_spread_ticks and min(q.bid_units, q.ask_units) >= min_side_units:
            qualifying += duration
        previous_end = q.end
    missing = total - covered
    return QuoteCoverage(
        Fraction(covered, total), Fraction(qualifying, total),
        Fraction(qualifying + missing, total),
    )
