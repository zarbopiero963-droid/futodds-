"""E07 #238: descriptive first-cancellation share; no intent inference."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from fractions import Fraction


@dataclass(frozen=True)
class QuoteLife:
    series: str
    event_key: str
    added: datetime
    observed_through: datetime
    available_at: datetime
    first_event: str | None = None
    first_event_time: datetime | None = None


def _utc(value: datetime) -> bool:
    return isinstance(value, datetime) and value.utcoffset() == timedelta(0)


def early_cancellation_share(
    records: tuple[QuoteLife, ...],
    *,
    series: str,
    horizon: timedelta,
    cutoff: datetime,
) -> Fraction:
    """Share with first event CANCEL within a common, fully observed horizon."""
    if (
        not isinstance(series, str) or not series.strip()
        or not _utc(cutoff)
        or not isinstance(horizon, timedelta)
        or not timedelta(0) < horizon <= timedelta(days=1)
        or not 1 <= len(records) <= 65536
    ):
        raise ValueError("invalid cohort or horizon")
    keys = set()
    cancelled = 0
    for q in records:
        if (
            not isinstance(q, QuoteLife)
            or q.series != series
            or not isinstance(q.event_key, str) or not q.event_key.strip()
            or q.event_key in keys
            or not all(_utc(t) for t in (q.added, q.observed_through, q.available_at))
            or not q.added < q.observed_through <= q.available_at <= cutoff
            or q.observed_through - q.added < horizon
        ):
            raise ValueError("duplicate or insufficiently observed record")
        keys.add(q.event_key)
        if q.first_event is None and q.first_event_time is None:
            continue
        if (
            q.first_event not in ("CANCEL", "FILL", "CHANGE", "EXPIRE")
            or not _utc(q.first_event_time)
            or not q.added <= q.first_event_time <= q.observed_through
        ):
            raise ValueError("ineligible first event")
        if q.first_event == "CANCEL" and q.first_event_time - q.added <= horizon:
            cancelled += 1
    return Fraction(cancelled, len(records))
