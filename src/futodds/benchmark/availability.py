"""Conservative result-availability timestamps (GATE 1).

A finished match kicking off at 15:00 UTC cannot contribute its full-time
result to a prediction issued at 15:30 UTC. V1 updated team/league/Elo/
Poisson/Dixon-Coles/Gamma-Poisson state after each identical-kickoff
group, which is not a data-availability rule.

When a *verified* result-publication timestamp is absent (the CSV_MASTER
and Feature Store used here have none), V2 uses explicitly documented
**conservative estimates** tagged ``AVAILABILITY_ESTIMATED_CONSERVATIVE``.
Estimated timestamps are NEVER claimed to be verified.

Default baseline (regular FT): ``result_available_at_utc = kickoff_utc + 150 minutes``
(90 minutes of play + 15 minutes half-time + 45 minutes of stoppage /
publication buffer). Longer lags are used for AET / penalties / delayed
or interrupted fixtures. Sensitivity analysis must be reported at
+120 / +150 / +180 / +240 minutes and next-day UTC.
"""

from __future__ import annotations

from typing import Any, Mapping

import pandas as pd


AVAILABILITY_TAG_ESTIMATED = "AVAILABILITY_ESTIMATED_CONSERVATIVE"
AVAILABILITY_TAG_VERIFIED = "AVAILABILITY_VERIFIED"
DEFAULT_FT_LAG_MINUTES = 150
SENSITIVITY_LAGS_MINUTES: tuple[int, ...] = (120, 150, 180, 240)
NEXT_DAY_UTC_LABEL = "next_day_utc"

# Status-specific additive buffers on top of a chosen baseline lag.
# These remain estimates.
STATUS_EXTRA_MINUTES: dict[str, int] = {
    "FT": 0,
    "AET": 60,          # 2 x 15 min extra time + buffers -> 150+60 = 210
    "FT_PEN": 90,       # extra time + penalty shoot-out -> 150+90 = 240
    "PEN_BREAK": 90,
    "DELAYED": 90,      # no actual kickoff shift known; more conservative
    "INTERRUPTED": 90,
    "SUSPENDED": 90,
    "ABANDONED": 90,
    "AWARDED": 90,
    "AWAITING_UPDATES": 90,
}

# Statuses that never contribute a historical FT observation (no ingest).
NON_INGEST_STATUSES = frozenset(
    {
        "NS",
        "POSTPONED",
        "POSTP",
        "CANCELLED",
        "CANCELED",
        "CANCL",
        "TBA",
        "HT",
        "LIVE",
        "Deleted",
    }
)


def _as_utc(ts: Any) -> pd.Timestamp:
    t = pd.Timestamp(ts)
    if t.tzinfo is None:
        t = t.tz_localize("UTC")
    else:
        t = t.tz_convert("UTC")
    return t


def lag_minutes_for_status(status: Any, *, baseline_minutes: int = DEFAULT_FT_LAG_MINUTES) -> int:
    """Return the conservative estimated lag in minutes for a fixture status."""
    st = "" if status is None else str(status).strip()
    extra = STATUS_EXTRA_MINUTES.get(st, 0)
    return int(baseline_minutes) + int(extra)


def next_day_utc_available(kickoff_utc: Any, *, min_lag_minutes: int = DEFAULT_FT_LAG_MINUTES) -> pd.Timestamp:
    """Result available at 00:00 UTC the calendar day after kickoff + min_lag.

    Always at least ``min_lag_minutes`` after kickoff (late kickoffs never
    become 'available' sooner than the baseline lag).
    """
    kick = _as_utc(kickoff_utc)
    floor = kick + pd.Timedelta(minutes=int(min_lag_minutes))
    next_midnight = floor.normalize() + pd.Timedelta(days=1)
    return max(floor, next_midnight)


def result_available_at_utc(
    kickoff_utc: Any,
    *,
    status: Any = "FT",
    baseline_minutes: int = DEFAULT_FT_LAG_MINUTES,
    policy: str = "lag",
    verified_available_at: Any | None = None,
) -> tuple[pd.Timestamp, str]:
    """Return ``(available_at, tag)``.

    If ``verified_available_at`` is provided it is used and tagged
    ``AVAILABILITY_VERIFIED``. Otherwise the conservative estimate is
    used and tagged ``AVAILABILITY_ESTIMATED_CONSERVATIVE``.
    """
    if verified_available_at is not None and not pd.isna(verified_available_at):
        return _as_utc(verified_available_at), AVAILABILITY_TAG_VERIFIED
    kick = _as_utc(kickoff_utc)
    if policy == "next_day_utc":
        return next_day_utc_available(kick, min_lag_minutes=baseline_minutes), AVAILABILITY_TAG_ESTIMATED
    lag = lag_minutes_for_status(status, baseline_minutes=baseline_minutes)
    return kick + pd.Timedelta(minutes=lag), AVAILABILITY_TAG_ESTIMATED


def prediction_cutoff_utc(kickoff_utc: Any) -> pd.Timestamp:
    """Pre-match prediction cutoff is the kickoff instant (UTC)."""
    return _as_utc(kickoff_utc)


def feature_available_at_utc(
    kickoff_utc: Any,
    *,
    status: Any = "FT",
    baseline_minutes: int = DEFAULT_FT_LAG_MINUTES,
    policy: str = "lag",
    verified_available_at: Any | None = None,
) -> tuple[pd.Timestamp, str]:
    """Match-derived features become available with the FT result.

    Vendor / Futodds probability columns still have
    ``TEMPORAL_STATUS_UNVERIFIED_CAVEAT`` and are not treated as
    point-in-time features here.
    """
    return result_available_at_utc(
        kickoff_utc,
        status=status,
        baseline_minutes=baseline_minutes,
        policy=policy,
        verified_available_at=verified_available_at,
    )


def is_ingestible_status(status: Any) -> bool:
    st = "" if status is None else str(status).strip()
    return st not in NON_INGEST_STATUSES


def attach_availability(
    row: Mapping[str, Any],
    *,
    baseline_minutes: int = DEFAULT_FT_LAG_MINUTES,
    policy: str = "lag",
) -> dict[str, Any]:
    """Shallow copy with cutoff / availability timestamps and tags."""
    out = dict(row)
    kick = out.get("kickoff_utc", out.get("kickoff"))
    status = out.get("status", "FT")
    verified = out.get("verified_result_available_at_utc")
    cutoff = prediction_cutoff_utc(kick)
    avail, tag = result_available_at_utc(
        kick,
        status=status,
        baseline_minutes=baseline_minutes,
        policy=policy,
        verified_available_at=verified,
    )
    feat, feat_tag = feature_available_at_utc(
        kick,
        status=status,
        baseline_minutes=baseline_minutes,
        policy=policy,
        verified_available_at=verified,
    )
    out["prediction_cutoff_utc"] = cutoff
    out["result_available_at_utc"] = avail
    out["feature_available_at_utc"] = feat
    out["availability_tag"] = tag
    out["feature_availability_tag"] = feat_tag
    out["availability_policy"] = policy
    out["availability_baseline_minutes"] = int(baseline_minutes)
    out["availability_is_verified"] = tag == AVAILABILITY_TAG_VERIFIED
    return out


AVAILABILITY_DOCUMENTATION = {
    "default_ft_lag_minutes": DEFAULT_FT_LAG_MINUTES,
    "sensitivity_lags_minutes": list(SENSITIVITY_LAGS_MINUTES),
    "next_day_utc": (
        "00:00 UTC of the calendar day after (kickoff_utc + 150 minutes), "
        "and never earlier than kickoff_utc + 150 minutes"
    ),
    "status_extra_minutes": dict(STATUS_EXTRA_MINUTES),
    "tag": AVAILABILITY_TAG_ESTIMATED,
    "verified_claim": False,
    "note": (
        "CSV_MASTER / DW used for Benchmark V2 do not contain a verified "
        "result-publication timestamp. All availability instants are "
        "conservative estimates unless a verified_result_available_at_utc "
        "value is supplied. Estimated timestamps are not certified as real "
        "publication times. A match kicking off at 15:00 UTC is not "
        "available, under the default +150m policy, until 17:30 UTC, and "
        "therefore cannot inform a 15:30 UTC prediction."
    ),
}
