"""Batch 3 PRE-MATCH market engines (slots 204, 205, 209, 213, 260).

These are standalone engines with their own symbols. They are related to,
but do not alias, the Batch 1/2 ScoreMatrix helpers (PB11 clean sheet,
PB01/28 goal probability, PB14 conditional probability, slot 259 portfolio
variance): each returns both sides of the market plus fair odds and is
independently checked against closed forms. Not vendor formulas.
"""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any, Callable

import numpy as np
from numpy.typing import ArrayLike

from futodds.science.b3_common import ScienceBatch3Error, as_matrix, as_vector, fair_odds, require_int
from futodds.science.distributions import score_matrix_from_lambdas
from futodds.science.batch2_common import ScienceBatch2Error
from futodds.science.money import _portfolio_quadratic


def _matrix(lambda_home: float, lambda_away: float, model: str, rho: float, max_goals: int) -> np.ndarray:
    M, _ = score_matrix_from_lambdas(lambda_home, lambda_away, model=model, rho=rho, max_goals=max_goals)
    return np.asarray(M, float)


def _check_matrix(M: ArrayLike) -> np.ndarray:
    A = np.asarray(M, float)
    if A.ndim != 2 or A.shape[0] != A.shape[1] or np.any(A < 0) or not np.all(np.isfinite(A)) or A.sum() <= 0:
        raise ScienceBatch3Error("score matrix must be finite, non-negative and square")
    return A / A.sum()


def _odds(p: float) -> float:
    return float(fair_odds(np.array([p]))[0])


# --------------------------------------------------------------------------- 204
def clean_sheet_engine(lambda_home: float, lambda_away: float, *, model: str = "dixon_coles", rho: float = 0.0,
                       max_goals: int = 10) -> dict[str, float]:
    """P(home keeps a clean sheet)=P(A=0), P(away clean sheet)=P(H=0), P(both)=P(0,0), with fair odds."""
    M = _check_matrix(_matrix(lambda_home, lambda_away, model, rho, max_goals))
    ph, pa, pb = float(M[:, 0].sum()), float(M[0, :].sum()), float(M[0, 0])
    return {"p_home_clean_sheet": ph, "p_away_clean_sheet": pa, "p_both_clean_sheet": pb,
            "fair_odds_home_clean_sheet": _odds(ph), "fair_odds_away_clean_sheet": _odds(pa)}


# --------------------------------------------------------------------------- 205
def win_to_nil_engine(lambda_home: float, lambda_away: float, *, model: str = "dixon_coles", rho: float = 0.0,
                      max_goals: int = 10) -> dict[str, float]:
    """P(home wins to nil)=Σ_{i≥1} P(i,0); P(away wins to nil)=Σ_{j≥1} P(0,j); fair odds."""
    M = _check_matrix(_matrix(lambda_home, lambda_away, model, rho, max_goals))
    ph, pa = float(M[1:, 0].sum()), float(M[0, 1:].sum())
    return {"p_home_win_to_nil": ph, "p_away_win_to_nil": pa,
            "fair_odds_home_win_to_nil": _odds(ph), "fair_odds_away_win_to_nil": _odds(pa)}


# --------------------------------------------------------------------------- 209
def goal_threshold_engine(score_matrix: ArrayLike, *, max_threshold: int = 5) -> dict[str, Any]:
    """P(X ≥ k) for X ∈ {home, away, total} and k = 1..max_threshold, with fair odds."""
    M = _check_matrix(score_matrix)
    K = require_int("max_threshold", max_threshold)
    g = np.arange(M.shape[0])
    ph = M.sum(axis=1)
    pa = M.sum(axis=0)
    tot = np.bincount((g[:, None] + g[None, :]).ravel(), weights=M.ravel())
    def tail(pmf, k):
        return float(pmf[k:].sum()) if k < pmf.size else 0.0
    out: dict[str, Any] = {}
    for name, pmf in (("home", ph), ("away", pa), ("total", tot)):
        out[name] = {k: {"p": tail(pmf, k), "fair_odds": _odds(tail(pmf, k))} for k in range(1, K + 1)}
    return out


# --------------------------------------------------------------------------- 213
EVENTS: dict[str, Callable[[np.ndarray, np.ndarray], np.ndarray]] = {
    "home_win": lambda h, a: h > a,
    "draw": lambda h, a: h == a,
    "away_win": lambda h, a: h < a,
    "btts": lambda h, a: (h > 0) & (a > 0),
    "over_0_5": lambda h, a: h + a > 0.5,
    "over_1_5": lambda h, a: h + a > 1.5,
    "over_2_5": lambda h, a: h + a > 2.5,
    "over_3_5": lambda h, a: h + a > 3.5,
    "home_scores": lambda h, a: h > 0,
    "away_scores": lambda h, a: a > 0,
}


def conditional_event_engine(score_matrix: ArrayLike, event_a: str, event_b: str) -> dict[str, float]:
    """Event algebra on a score matrix: P(A), P(B), P(A∩B), P(A|B)=P(A∩B)/P(B) and lift P(A|B)/P(A).
    P(A|B) is NaN when P(B)=0 (never silently filled)."""
    M = _check_matrix(score_matrix)
    if event_a not in EVENTS or event_b not in EVENTS:
        raise ScienceBatch3Error(f"unknown event; choose from {sorted(EVENTS)}")
    g = np.arange(M.shape[0])
    H, A = np.meshgrid(g, g, indexing="ij")
    ma, mb = EVENTS[event_a](H, A), EVENTS[event_b](H, A)
    pa, pb, pab = float(M[ma].sum()), float(M[mb].sum()), float(M[ma & mb].sum())
    cond = pab / pb if pb > 0 else float("nan")
    return {"p_a": pa, "p_b": pb, "p_a_and_b": pab, "p_a_given_b": cond,
            "lift": cond / pa if pa > 0 and pb > 0 else float("nan")}


# --------------------------------------------------------------------------- 260
def portfolio_standard_deviation(weights: ArrayLike, covariance: ArrayLike, *, psd_tol: float = 1e-10) -> float:
    """Slot 260 — square root of the qualified exact quadratic (relative psd_tol)."""
    try:
        var = _portfolio_quadratic(as_vector(weights, "weights"), as_matrix(covariance, "covariance"),
                                   psd_tol=psd_tol)
        if not var:
            return 0.0
        # Square-root before rounding or overflow in the variance itself.
        exponent = (var.numerator.bit_length() - var.denominator.bit_length()) // 2
        scaled = var * (2 ** (-2 * exponent) if exponent <= 0 else
                        Fraction(1, 2 ** (2 * exponent)))
        return math.ldexp(math.sqrt(float(scaled)), exponent)
    except (ScienceBatch2Error, OverflowError) as exc:
        raise ScienceBatch3Error(str(exc)) from exc
