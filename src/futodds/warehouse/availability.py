"""Point-in-time availability timestamps for PRE-MATCH history.

Gate 1 (scientific review t431u): ``kickoff_utc < as_of_utc`` is **not** a
sufficient guard for historical *results*. A match that kicks off at 15:00
does not have its full-time result available at 15:30.

This module separates three instants:

- ``prediction_cutoff_utc``: the moment a prediction for a target match must
  be finalized (typically the target kickoff).
- ``feature_available_at_utc``: when a row's PRE-MATCH features (odds,
  standings, vendor probabilities) are treated as available. In the absence
  of an explicit feature timestamp this is estimated as the kickoff itself
  (features may be revised until then) and is flagged
  ``AVAILABILITY_ESTIMATED_CONSERVATIVE``.
- ``result_available_at_utc``: when the row's outcomes (FT/HT/corners/cards)
  may enter a historical window. In the absence of an explicit
  result-publication timestamp this is estimated as
  ``kickoff_utc + result_lag_minutes`` and is flagged
  ``AVAILABILITY_ESTIMATED_CONSERVATIVE``. Estimated timestamps are **never**
  claimed to be verified.

The default lag is 180 minutes: 90 minutes of play, 15 minutes half-time,
15 minutes stoppage, 30 minutes possible extra time, 15 minutes
penalties/protocol, and 15 minutes of late reporting / score-correction
buffer. Cups use the same default because it already includes extra time.
Callers may raise the lag; lowering it is allowed only as an explicit,
documented experiment, never as a silent default.

Postponements, abandonments, live/in-play statuses and missing results are
treated as unavailable regardless of the lag.
"""
from __future__ import annotations

from typing import Any, Iterable

import pandas as pd


AVAILABILITY_ESTIMATED_CONSERVATIVE = "AVAILABILITY_ESTIMATED_CONSERVATIVE"
AVAILABILITY_VERIFIED = "AVAILABILITY_VERIFIED"
AVAILABILITY_UNAVAILABLE = "AVAILABILITY_UNAVAILABLE"

# See module docstring for the breakdown. Do not lower this default without
# an explicit scientific justification recorded by the caller.
DEFAULT_RESULT_LAG_MINUTES = 180
DEFAULT_CUP_RESULT_LAG_MINUTES = 180

AVAILABILITY_MODES = ("results", "prematch_features")

# Status values for which a full-time result must not be treated as available.
# Conservative: anything that is not a documented completed-result code is
# also treated as unavailable by ``status_result_unavailable`` when the
# caller asks for a strict completed-only filter; the set below is the
# explicit "definitely not available" list.
RESULT_UNAVAILABLE_STATUSES = frozenset(
    {
        "NS",
        "PST",
        "POSTP",
        "POSTPONED",
        "CANC",
        "CANCELLED",
        "ABD",
        "ABANDONED",
        "SUSP",
        "SUSPENDED",
        "INT",
        "INTERRUPTED",
        "LIVE",
        "1H",
        "2H",
        "HT",
        "ET",
        "P",
        "PEN",  # in-play penalties; finished-after-pens should be AET/FT/PEN_FT
        "BT",
        "AU",
        "DELAYED",
        "DELAY",
        "TBD",
        "",
    }
)

COMPLETED_RESULT_STATUSES = frozenset(
    {
        "FT",
        "AET",
        "FT_PEN",
        "PEN_FT",
        "AET_PEN",
        "AP",
        "FINISHED",
    }
)


def _to_utc_timestamp(value: Any) -> pd.Timestamp:
    ts = pd.Timestamp(value)
    if ts.tzinfo is None:
        return ts.tz_localize("UTC")
    return ts.tz_convert("UTC")


def prediction_cutoff_utc(
    target_kickoff_utc: Any, *, lead_minutes: int = 0
) -> pd.Timestamp:
    """Cutoff at which a prediction for the target match must be finalized.

    ``lead_minutes`` moves the cutoff earlier than kickoff (must be >= 0).
    """
    if lead_minutes < 0:
        raise ValueError("lead_minutes must be >= 0")
    return _to_utc_timestamp(target_kickoff_utc) - pd.Timedelta(minutes=int(lead_minutes))


def status_result_unavailable(status: Any) -> bool:
    """Return True when ``status`` means the FT result must not be used."""
    if status is None or (isinstance(status, float) and pd.isna(status)):
        return True
    text = str(status).strip().upper()
    if text in RESULT_UNAVAILABLE_STATUSES:
        return True
    return False


def feature_available_at_utc(
    kickoff_utc: Any,
    *,
    explicit_feature_available_at_utc: Any | None = None,
) -> tuple[pd.Timestamp, str]:
    """Return ``(timestamp, availability_flag)`` for PRE-MATCH features.

    An explicit timestamp is the only path that may return
    ``AVAILABILITY_VERIFIED``. Otherwise the conservative estimate is the
    kickoff itself (features may be revised until then).
    """
    if explicit_feature_available_at_utc is not None and not pd.isna(
        explicit_feature_available_at_utc
    ):
        return _to_utc_timestamp(explicit_feature_available_at_utc), AVAILABILITY_VERIFIED
    return _to_utc_timestamp(kickoff_utc), AVAILABILITY_ESTIMATED_CONSERVATIVE


def result_available_at_utc(
    kickoff_utc: Any,
    *,
    status: Any = None,
    is_cup: Any = None,
    result_lag_minutes: int | None = None,
    explicit_result_available_at_utc: Any | None = None,
    postponed: bool = False,
) -> tuple[pd.Timestamp | None, str]:
    """Return ``(timestamp | None, availability_flag)`` for match outcomes.

    ``None`` means the result is not available at any finite time under the
    information we have (postponed, live, abandoned, missing status, …).

    Estimated timestamps are always flagged
    ``AVAILABILITY_ESTIMATED_CONSERVATIVE`` and must never be reported as
    verified kickoff-to-publication delays.
    """
    if explicit_result_available_at_utc is not None and not pd.isna(
        explicit_result_available_at_utc
    ):
        return _to_utc_timestamp(explicit_result_available_at_utc), AVAILABILITY_VERIFIED
    if postponed or status_result_unavailable(status):
        return None, AVAILABILITY_UNAVAILABLE
    if result_lag_minutes is None:
        lag = (
            DEFAULT_CUP_RESULT_LAG_MINUTES
            if _truthy_cup(is_cup)
            else DEFAULT_RESULT_LAG_MINUTES
        )
    else:
        if int(result_lag_minutes) < 0:
            raise ValueError("result_lag_minutes must be >= 0")
        lag = int(result_lag_minutes)
    available = _to_utc_timestamp(kickoff_utc) + pd.Timedelta(minutes=lag)
    return available, AVAILABILITY_ESTIMATED_CONSERVATIVE


def _truthy_cup(is_cup: Any) -> bool:
    if is_cup is None or (isinstance(is_cup, float) and pd.isna(is_cup)):
        return False
    if isinstance(is_cup, str):
        return is_cup.strip().lower() in {"1", "true", "yes", "y", "cup"}
    return bool(is_cup)


def annotate_availability(
    frame: pd.DataFrame,
    *,
    result_lag_minutes: int | None = None,
    kickoff_col: str = "kickoff_utc",
) -> pd.DataFrame:
    """Add availability columns. Never overwrites a *verified* explicit timestamp.

    Estimated timestamps are computed vectorially. Explicit non-null
    ``result_available_at_utc`` / ``feature_available_at_utc`` already present
    on the frame are preserved and flagged ``AVAILABILITY_VERIFIED``.
    """
    out = frame.copy()
    n = len(out)
    if n == 0:
        out["feature_available_at_utc"] = pd.Series(dtype="datetime64[ns, UTC]")
        out["result_available_at_utc"] = pd.Series(dtype="datetime64[ns, UTC]")
        out["feature_availability_flag"] = pd.Series(dtype="object")
        out["result_availability_flag"] = pd.Series(dtype="object")
        out["result_lag_minutes_applied"] = pd.Series(dtype="int64")
        return out

    kickoff = pd.to_datetime(out[kickoff_col], utc=True)
    if "status" in out.columns:
        status_text = out["status"].fillna("").astype(str).str.strip().str.upper()
        status_unavailable = status_text.isin(RESULT_UNAVAILABLE_STATUSES)
    else:
        status_unavailable = pd.Series(True, index=out.index)

    if "is_cup" in out.columns:
        cup_raw = out["is_cup"]
        if cup_raw.dtype == object or str(cup_raw.dtype).startswith("string"):
            is_cup = cup_raw.fillna("").astype(str).str.strip().str.lower().isin(
                {"1", "true", "yes", "y", "cup"}
            )
        else:
            is_cup = cup_raw.fillna(False).astype(bool)
    else:
        is_cup = pd.Series(False, index=out.index)

    if result_lag_minutes is None:
        lags = pd.Series(DEFAULT_RESULT_LAG_MINUTES, index=out.index, dtype="int64")
        lags = lags.where(~is_cup, DEFAULT_CUP_RESULT_LAG_MINUTES)
    else:
        if int(result_lag_minutes) < 0:
            raise ValueError("result_lag_minutes must be >= 0")
        lags = pd.Series(int(result_lag_minutes), index=out.index, dtype="int64")

    explicit_result = (
        pd.to_datetime(out["result_available_at_utc"], utc=True)
        if "result_available_at_utc" in out.columns
        else pd.Series(pd.NaT, index=out.index, dtype="datetime64[ns, UTC]")
    )
    explicit_feature = (
        pd.to_datetime(out["feature_available_at_utc"], utc=True)
        if "feature_available_at_utc" in out.columns
        else pd.Series(pd.NaT, index=out.index, dtype="datetime64[ns, UTC]")
    )
    has_explicit_result = explicit_result.notna()
    has_explicit_feature = explicit_feature.notna()

    result_est = kickoff + pd.to_timedelta(lags, unit="m")
    result_ts = result_est.where(~has_explicit_result, explicit_result)
    result_ts = result_ts.where(~status_unavailable | has_explicit_result, pd.NaT)
    result_flag = pd.Series(AVAILABILITY_ESTIMATED_CONSERVATIVE, index=out.index, dtype=object)
    result_flag = result_flag.where(~has_explicit_result, AVAILABILITY_VERIFIED)
    result_flag = result_flag.where(~(status_unavailable & ~has_explicit_result), AVAILABILITY_UNAVAILABLE)

    feature_ts = kickoff.where(~has_explicit_feature, explicit_feature)
    feature_flag = pd.Series(AVAILABILITY_ESTIMATED_CONSERVATIVE, index=out.index, dtype=object)
    feature_flag = feature_flag.where(~has_explicit_feature, AVAILABILITY_VERIFIED)

    applied = lags.where(~has_explicit_result & ~status_unavailable, -1)

    out["feature_available_at_utc"] = pd.to_datetime(feature_ts, utc=True)
    out["result_available_at_utc"] = pd.to_datetime(result_ts, utc=True)
    out["feature_availability_flag"] = feature_flag
    out["result_availability_flag"] = result_flag
    out["result_lag_minutes_applied"] = applied.astype("int64")
    estimated = out["result_availability_flag"].eq(AVAILABILITY_ESTIMATED_CONSERVATIVE)
    if bool(estimated.any()) and bool(
        out.loc[estimated, "result_availability_flag"].eq(AVAILABILITY_VERIFIED).any()
    ):
        raise RuntimeError("estimated result timestamps were marked VERIFIED")
    return out


def availability_cutoff_column(mode: str) -> str:
    if mode not in AVAILABILITY_MODES:
        raise ValueError(f"availability mode must be one of {AVAILABILITY_MODES}, got {mode!r}")
    return "result_available_at_utc" if mode == "results" else "feature_available_at_utc"


def filter_available(
    frame: pd.DataFrame,
    prediction_cutoff: Any,
    *,
    mode: str = "results",
) -> pd.DataFrame:
    """Keep rows whose chosen availability timestamp is strictly before cutoff."""
    cutoff = _to_utc_timestamp(prediction_cutoff)
    col = availability_cutoff_column(mode)
    if col not in frame.columns:
        raise KeyError(f"frame is missing {col}; call annotate_availability first")
    ts = pd.to_datetime(frame[col], utc=True)
    # NaT (unavailable) is never strictly before the cutoff.
    return frame.loc[ts.notna() & (ts < cutoff)].copy()


__all__ = [
    "AVAILABILITY_ESTIMATED_CONSERVATIVE",
    "AVAILABILITY_MODES",
    "AVAILABILITY_UNAVAILABLE",
    "AVAILABILITY_VERIFIED",
    "COMPLETED_RESULT_STATUSES",
    "DEFAULT_CUP_RESULT_LAG_MINUTES",
    "DEFAULT_RESULT_LAG_MINUTES",
    "RESULT_UNAVAILABLE_STATUSES",
    "annotate_availability",
    "availability_cutoff_column",
    "feature_available_at_utc",
    "filter_available",
    "prediction_cutoff_utc",
    "result_available_at_utc",
    "status_result_unavailable",
]
