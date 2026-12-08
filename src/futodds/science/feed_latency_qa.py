"""E07 #248–250: retrospective feed-quality diagnostics only."""
from dataclasses import dataclass
from fractions import Fraction

from .spatial_exposure_qa import _identifier, _int

MAX_TIME = 2**63 - 1


@dataclass(frozen=True)
class Timing:
    emitted_ms: int
    received_ms: int
    clock_error_ms: int  # attested bound on both absolute errors and on their difference


def delay_interval(timing, *, cutoff_ms):
    """Physically possible one-way delay after bounded clock error."""
    cutoff = _int(cutoff_ms, 0, MAX_TIME)
    if type(timing) is not Timing:
        raise ValueError("qualified timing record required")
    emitted = _int(timing.emitted_ms, 0, MAX_TIME)
    received = _int(timing.received_ms, 0, cutoff)
    error = _int(timing.clock_error_ms, 0, 60_000)
    if max(emitted, received) + error > cutoff:
        raise ValueError("timestamp could be after cutoff")
    d = received - emitted
    if d + error < 0:
        raise ValueError("clocks inconsistent with causal delivery")
    return max(0, d-error), d+error


@dataclass(frozen=True)
class TimedReceipt:
    series: str
    sequence: int
    timing: Timing


def late_share_bounds(receipts, *, cutoff_ms, threshold_ms, first, last):
    """Bounds within the fully supplied sequence, exceeding the threshold strictly."""
    threshold = _int(threshold_ms, 0, MAX_TIME)
    start = _int(first, 0, MAX_TIME)
    end = _int(last, start, MAX_TIME)
    if type(receipts) is not tuple or not 1 <= len(receipts) <= 4096 or end-start+1 != len(receipts):
        raise ValueError("complete bounded cohort required")
    sure = possible = 0
    series = None
    for offset, row in enumerate(receipts):
        if type(row) is not TimedReceipt or _int(row.sequence, start, end) != start+offset:
            raise ValueError("non-contiguous receipts")
        name = _identifier(row.series)
        if series is not None and name != series:
            raise ValueError("mixed feed series")
        series = name
        lo, hi = delay_interval(row.timing, cutoff_ms=cutoff_ms)
        sure += lo > threshold
        possible += hi > threshold
    return Fraction(sure, len(receipts)), Fraction(possible, len(receipts))


@dataclass(frozen=True)
class TickSample:
    series: str
    at_ms: int
    available_ms: int
    tick: int


def observed_update_rate(samples, *, begin_ms, end_ms, step_ms, cutoff_ms):
    """Observed change count per second on a complete uniform sample grid."""
    cutoff = _int(cutoff_ms, 0, MAX_TIME)
    begin = _int(begin_ms, 0, cutoff)
    end = _int(end_ms, begin+1, cutoff)
    step = _int(step_ms, 1, end-begin)
    if (type(samples) is not tuple or not 2 <= len(samples) <= 4096
            or (end-begin) != step * (len(samples)-1)):
        raise ValueError("entire uniform grid with both endpoints required")
    series, previous, count = None, None, 0
    for i, row in enumerate(samples):
        if type(row) is not TickSample or _int(row.at_ms, begin, end) != begin+i*step:
            raise ValueError("missing or duplicate grid sample")
        name = _identifier(row.series)
        if series is not None and name != series:
            raise ValueError("mixed grid series")
        series = name
        _int(row.available_ms, row.at_ms, cutoff)
        tick = _int(row.tick, 0, 2**31 - 1)
        if previous is not None and tick != previous:
            count += 1
        previous = tick
    return Fraction(1000*count, end-begin)
