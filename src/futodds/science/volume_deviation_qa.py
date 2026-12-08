"""E07 #234: historical volume diagnostic, not a trading signal."""
from bisect import bisect_left
from dataclasses import dataclass
from datetime import datetime, timedelta
from fractions import Fraction


@dataclass(frozen=True)
class VolumeWindow:
    series: str
    start: datetime
    end: datetime
    available_at: datetime
    matched_units: int
    complete: bool


@dataclass(frozen=True)
class VolumeDeviation:
    reference_count: int
    inclusive_upper_tail: Fraction


def _utc(value: datetime) -> bool:
    return isinstance(value, datetime) and value.utcoffset() == timedelta(0)


def volume_deviation(
    reference: tuple[VolumeWindow, ...], current: VolumeWindow, cutoff: datetime
) -> VolumeDeviation:
    """Return the empirical inclusive upper tail, not a significance test."""
    if not _utc(cutoff) or not 5 <= len(reference) <= 4096:
        raise ValueError("UTC cutoff and 5–4096 reference windows required")
    if not isinstance(current, VolumeWindow):
        raise ValueError("invalid current window")
    series = current.series
    if not isinstance(series, str) or not series.strip():
        raise ValueError("missing series identity")
    width = None
    previous_end = None
    for w in (*reference, current):
        if (
            not isinstance(w, VolumeWindow)
            or w.series != series
            or w.complete is not True
            or type(w.matched_units) is not int
            or not 0 <= w.matched_units < 2**64
            or not all(_utc(t) for t in (w.start, w.end, w.available_at))
            or not w.start < w.end <= w.available_at <= cutoff
        ):
            raise ValueError("ineligible volume window")
        window_width = w.end - w.start
        if width is None:
            width = window_width
        if width != window_width or (previous_end is not None and w.start != previous_end):
            raise ValueError("windows must have identical duration and be contiguous")
        previous_end = w.end

    values = sorted(w.matched_units for w in reference)
    n = len(values)
    return VolumeDeviation(n, Fraction(n - bisect_left(values, current.matched_units), n))
