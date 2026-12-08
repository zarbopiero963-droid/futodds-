"""E07 #240: descriptive signed-volume slope, not causal market impact."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from fractions import Fraction


@dataclass(frozen=True)
class ImpactWindow:
    series: str
    start: datetime
    end: datetime
    available_at: datetime
    buy_units: int
    sell_units: int
    open_ticks: int
    close_ticks: int
    complete: bool


@dataclass(frozen=True)
class ImpactFit:
    count: int
    slope_ticks_per_unit: Fraction
    intercept_ticks: Fraction


def _utc(value: datetime) -> bool:
    return isinstance(value, datetime) and value.utcoffset() == timedelta(0)


def descriptive_impact(
    windows: tuple[ImpactWindow, ...], cutoff: datetime
) -> ImpactFit:
    """OLS with intercept on complete equally spaced windows available by cutoff."""
    if not _utc(cutoff) or not 3 <= len(windows) <= 4096:
        raise ValueError("UTC cutoff and 3–4096 windows required")
    if not isinstance(windows[0], ImpactWindow):
        raise ValueError("invalid window")
    series = windows[0].series
    if not isinstance(series, str) or not series.strip():
        raise ValueError("missing series identity")
    width = None
    prior = None
    x = []
    y = []
    for w in windows:
        if (
            not isinstance(w, ImpactWindow)
            or w.series != series
            or w.complete is not True
            or not all(type(v) is int and 0 <= v < 2**64 for v in (
                w.buy_units, w.sell_units, w.open_ticks, w.close_ticks
            ))
            or not all(_utc(t) for t in (w.start, w.end, w.available_at))
            or not w.start < w.end <= w.available_at <= cutoff
        ):
            raise ValueError("ineligible impact window")
        window_width = w.end - w.start
        if width is None:
            width = window_width
        if width != window_width or (
            prior is not None
            and (w.start != prior.end or w.open_ticks != prior.close_ticks)
        ):
            raise ValueError("discontinuous time or boundary price")
        x.append(w.buy_units - w.sell_units)
        y.append(w.close_ticks - w.open_ticks)
        prior = w

    n = len(x)
    sx, sy = sum(x), sum(y)
    d = n * sum(a * a for a in x) - sx * sx
    if not d:
        raise ValueError("signed volume lacks variation")
    slope = Fraction(n * sum(a * b for a, b in zip(x, y, strict=True)) - sx * sy, d)
    return ImpactFit(n, slope, (sy - slope * sx) / n)
