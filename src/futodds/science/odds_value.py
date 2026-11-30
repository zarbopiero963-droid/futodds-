"""PRE-MATCH odds, value, CLV and market-movement mathematics (PL-15).

Standard betting-math identities and documented laboratory detectors.
Not Futodds vendor formulas. Each slot has a distinct output object.
Slots: 221–232.
"""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

from futodds.science.batch2_common import (
    ScienceBatch2Error,
    as_float_array,
    check_odds,
    clip_simplex,
)

from futodds.science.scoring import devig_multiplicative, implied_probabilities


def _devig_probs(odds: ArrayLike) -> NDArray[np.floating]:
    result = devig_multiplicative(odds)
    return np.asarray(result["probabilities"], dtype=float)

def synthetic_odds_from_probs(probs: ArrayLike, *, max_odds: float = 1000.0) -> NDArray[np.floating]:
    """Slot 221 — Synthetic Odds Generator: fair decimal odds = 1/p, clipped."""
    p = clip_simplex(probs)
    if np.any(np.isnan(p)):
        raise ScienceBatch2Error("probabilities must form a finite simplex")
    if not math.isfinite(max_odds) or max_odds <= 1:
        raise ScienceBatch2Error("max_odds must be finite and > 1")
    with np.errstate(divide="ignore"):
        odds = 1.0 / p
    odds = np.where(p <= 0, np.inf, odds)
    return np.minimum(odds, max_odds)


def closing_line_probabilities(closing_odds: ArrayLike) -> NDArray[np.floating]:
    """Slot 222 — Closing Line Model: multiplicative de-vig of a closing book."""
    odds = check_odds("closing_odds", closing_odds, min_odds=1.0)
    return _devig_probs(odds)


def expected_clv_model(
    bet_odds: float,
    predicted_closing_odds: float,
    *,
    side: str = "back",
) -> float:
    """Slot 223 — CLV *Model*: expected closing-line value from a predicted close.

    For a back bet, E[CLV] = p_close_fair - p_bet_implied with
    p = 1/odds (single binary selection, no overround at this stage).
    Distinct from slot 298 (realised CLV vs the *observed* close) and from
    slot 232 (the close *prediction* itself).
    """
    if side not in {"back", "lay"}:
        raise ScienceBatch2Error("side must be 'back' or 'lay'")
    for name, value in ("bet_odds", bet_odds), ("predicted_closing_odds", predicted_closing_odds):
        if not math.isfinite(value) or value <= 1.0:
            raise ScienceBatch2Error(f"{name} must be finite and > 1")
    p_bet = 1.0 / bet_odds
    p_close = 1.0 / predicted_closing_odds
    ev = p_close - p_bet
    return float(ev if side == "back" else -ev)


def edge_model(model_prob: float, market_odds: float) -> float:
    """Slot 224 — Edge Model: p_model - 1/odds (decimal odds > 1, p in [0,1])."""
    if not math.isfinite(model_prob) or model_prob < 0 or model_prob > 1:
        raise ScienceBatch2Error("model_prob must be in [0, 1]")
    if not math.isfinite(market_odds) or market_odds <= 1:
        raise ScienceBatch2Error("market_odds must be > 1")
    return float(model_prob - 1.0 / market_odds)


def expected_value_model(model_prob: float, market_odds: float) -> float:
    """Slot 225 — Expected Value Model: EV = p * odds - 1 (net fractional return).

    Distinct from slot 224 (edge in probability space). EV = edge * odds.
    """
    edge = edge_model(model_prob, market_odds)
    return float(edge * market_odds)


def market_inefficiency_scanner(books: ArrayLike) -> dict[str, object]:
    """Slot 226 — Market Inefficiency Scanner: disagreement across books.

    ``books`` is (n_books, n_outcomes) decimal odds. Returns the range of
    de-vigged probabilities per outcome, the mid consensus, and the
    maximum absolute deviation from the consensus.

    Acceptance: identical books ⇒ max deviation 0; more than one book is
    required; odds must be > 1.
    """
    arr = as_float_array(books)
    if arr.ndim != 2 or arr.shape[0] < 2 or arr.shape[1] < 2:
        raise ScienceBatch2Error("books must be (n_books>=2, n_outcomes>=2)")
    check_odds("books", arr, min_odds=1.0)
    probs = np.vstack([_devig_probs(row) for row in arr])
    consensus = probs.mean(axis=0)
    deviation = np.max(np.abs(probs - consensus), axis=0)
    return {
        "consensus": consensus,
        "min_prob": probs.min(axis=0),
        "max_prob": probs.max(axis=0),
        "max_abs_deviation": deviation,
        "scanner_score": float(deviation.max()),
    }


def market_consensus_probabilities(books: ArrayLike, weights: ArrayLike | None = None) -> NDArray[np.floating]:
    """Slot 227 — Market Consensus Model: weighted linear pool of de-vigged books."""
    arr = as_float_array(books)
    if arr.ndim != 2 or arr.shape[0] < 1:
        raise ScienceBatch2Error("books must be (n_books, n_outcomes)")
    check_odds("books", arr, min_odds=1.0)
    probs = np.vstack([_devig_probs(row) for row in arr])
    if weights is None:
        w = np.full(arr.shape[0], 1.0 / arr.shape[0])
    else:
        w = as_float_array(weights).reshape(-1)
        if w.size != arr.shape[0] or np.any(w < 0) or float(w.sum()) <= 0:
            raise ScienceBatch2Error("invalid consensus weights")
        w = w / w.sum()
    return clip_simplex(w @ probs)


def opening_vs_closing_move(opening_odds: float, closing_odds: float) -> dict[str, float]:
    """Slot 228 — Opening-vs-Closing Model: odds and implied-probability moves."""
    for name, value in ("opening_odds", opening_odds), ("closing_odds", closing_odds):
        if not math.isfinite(value) or value <= 1.0:
            raise ScienceBatch2Error(f"{name} must be finite and > 1")
    p0, p1 = 1.0 / opening_odds, 1.0 / closing_odds
    return {
        "delta_odds": float(closing_odds - opening_odds),
        "log_odds_return": float(math.log(closing_odds / opening_odds)),
        "delta_implied_prob": float(p1 - p0),
        "opening_implied": float(p0),
        "closing_implied": float(p1),
    }


def odds_movement_model(odds_series: ArrayLike, *, timestamps: ArrayLike | None = None) -> dict[str, float]:
    """Slot 229 — Odds Movement Model: total log-return and mean speed of a series.

    Distinct from slot 228 (a single open/close pair). ``odds_series`` is
    chronological, values > 1. If timestamps (hours) are given, speed is
    |Δ log odds| / Δt; otherwise it is per step.
    """
    o = as_float_array(odds_series).reshape(-1)
    if o.size < 2:
        raise ScienceBatch2Error("odds_series must contain at least two points")
    check_odds("odds_series", o, min_odds=1.0)
    log_ret = np.diff(np.log(o))
    total = float(np.sum(log_ret))
    if timestamps is None:
        speed = float(np.mean(np.abs(log_ret)))
    else:
        ts = as_float_array(timestamps).reshape(-1)
        if ts.size != o.size:
            raise ScienceBatch2Error("timestamps must align with odds_series")
        dt = np.diff(ts)
        if np.any(dt <= 0):
            raise ScienceBatch2Error("timestamps must be strictly increasing")
        speed = float(np.mean(np.abs(log_ret) / dt))
    return {
        "total_log_return": total,
        "mean_abs_speed": speed,
        "n_steps": int(o.size - 1),
        "end_implied": float(1.0 / o[-1]),
        "start_implied": float(1.0 / o[0]),
    }


def steam_detection(
    odds_series: ArrayLike,
    *,
    timestamps: ArrayLike | None = None,
    threshold_log_return: float = 0.05,
    window: int = 3,
) -> dict[str, object]:
    """Slot 230 — Steam Detection: a documented laboratory threshold detector.

    A steam event is flagged when the absolute log-return over a rolling
    ``window`` of consecutive ticks exceeds ``threshold_log_return``.
    PROPRIETARY_LAB_DEFINITION for the threshold; the log-return is standard.

    Distinct from slot 229 (descriptive movement, no event flag).
    """
    if not isinstance(window, (int, np.integer)) or window < 1:
        raise ScienceBatch2Error("window must be an integer >= 1")
    if not math.isfinite(threshold_log_return) or threshold_log_return <= 0:
        raise ScienceBatch2Error("threshold_log_return must be finite and > 0")
    o = as_float_array(odds_series).reshape(-1)
    if o.size < window + 1:
        return {"steam_flag": False, "max_abs_window_return": float("nan"), "n_events": 0}
    check_odds("odds_series", o, min_odds=1.0)
    log_o = np.log(o)
    window_ret = log_o[window:] - log_o[:-window]
    abs_ret = np.abs(window_ret)
    events = abs_ret >= threshold_log_return
    return {
        "steam_flag": bool(np.any(events)),
        "n_events": int(np.sum(events)),
        "max_abs_window_return": float(np.max(abs_ret)),
        "threshold": float(threshold_log_return),
        "window": int(window),
    }


def sharp_vs_soft_divergence(sharp_odds: ArrayLike, soft_odds: ArrayLike) -> dict[str, object]:
    """Slot 231 — Sharp-vs-Soft Model: L1 / TV divergence of de-vigged books."""
    s = as_float_array(sharp_odds).reshape(-1)
    f = as_float_array(soft_odds).reshape(-1)
    if s.size != f.size or s.size < 2:
        raise ScienceBatch2Error("sharp and soft books must be aligned and have >= 2 outcomes")
    check_odds("sharp_odds", s, min_odds=1.0)
    check_odds("soft_odds", f, min_odds=1.0)
    ps, pf = _devig_probs(s), _devig_probs(f)
    l1 = float(np.abs(ps - pf).sum())
    return {
        "sharp_probs": ps,
        "soft_probs": pf,
        "l1": l1,
        "total_variation": 0.5 * l1,
        "max_abs": float(np.max(np.abs(ps - pf))),
    }


def closing_line_prediction(
    opening_odds: ArrayLike,
    *,
    consensus_odds: ArrayLike | None = None,
    shrinkage: float = 0.3,
) -> NDArray[np.floating]:
    """Slot 232 — Closing-Line Prediction: shrink opening implied probs toward a target.

    p_pred = (1-α) p_open + α p_target, then convert back to fair odds via
    1/p. ``p_target`` is the de-vigged consensus if supplied, otherwise the
    uniform distribution. α=``shrinkage`` ∈ [0,1].

    Distinct from slot 222 (uses the *observed* close) and from 223 (CLV
    given a predicted close).
    PROPRIETARY_LAB_DEFINITION for the shrinkage blending rule.
    """
    if not math.isfinite(shrinkage) or not (0.0 <= shrinkage <= 1.0):
        raise ScienceBatch2Error("shrinkage must be in [0, 1]")
    o = as_float_array(opening_odds).reshape(-1)
    check_odds("opening_odds", o, min_odds=1.0)
    p_open = _devig_probs(o)
    if consensus_odds is None:
        p_target = np.full(o.size, 1.0 / o.size)
    else:
        c = as_float_array(consensus_odds).reshape(-1)
        if c.size != o.size:
            raise ScienceBatch2Error("consensus_odds must align with opening_odds")
        check_odds("consensus_odds", c, min_odds=1.0)
        p_target = _devig_probs(c)
    p_pred = clip_simplex((1.0 - shrinkage) * p_open + shrinkage * p_target)
    return synthetic_odds_from_probs(p_pred)


def realized_clv(bet_odds: float, closing_odds: float, *, side: str = "back") -> float:
    """Slot 298 — realised CLV vs the observed close: (1/odds_close) - (1/odds_bet).

    Distinct from slot 223, which uses a *predicted* close.
    """
    if side not in {"back", "lay"}:
        raise ScienceBatch2Error("side must be 'back' or 'lay'")
    for name, value in ("bet_odds", bet_odds), ("closing_odds", closing_odds):
        if not math.isfinite(value) or value <= 1.0:
            raise ScienceBatch2Error(f"{name} must be finite and > 1")
    value = (1.0 / closing_odds) - (1.0 / bet_odds)
    return float(value if side == "back" else -value)
