"""Proper scoring rules and bookmaker de-vigging.

Technical implementations only (NOT_VALIDATED / NOT_TRAINED). Fair odds
for binary no-push markets use 1/p; push / Asian half-win markets must
not be priced with 1/p (see issue #4 universal rule).
"""

from __future__ import annotations

import math
from typing import Literal

import numpy as np
from numpy.typing import ArrayLike, NDArray


class ScoringError(ValueError):
    """Invalid probabilities, outcomes or odds."""


_EPS = 1e-15


def _as_float(x: ArrayLike) -> NDArray[np.floating]:
    return np.asarray(x, dtype=float)


def _clip_prob(p: NDArray[np.floating], eps: float = _EPS) -> NDArray[np.floating]:
    return np.clip(p, eps, 1.0)


def brier_score(p: ArrayLike, y: ArrayLike) -> NDArray[np.floating]:
    """Binary Brier score (p − y)² with y ∈ {0, 1}."""
    p_arr = _as_float(p)
    y_arr = _as_float(y)
    if np.any((p_arr < 0) | (p_arr > 1)):
        raise ScoringError("probabilities must be in [0, 1]")
    if np.any(~np.isin(y_arr[np.isfinite(y_arr)], (0.0, 1.0))):
        raise ScoringError("binary outcomes must be 0 or 1")
    return (p_arr - y_arr) ** 2


def multiclass_brier_score(probabilities: ArrayLike, outcome: int | ArrayLike) -> float:
    """Σ_k (p_k − y_k)² for a single categorical forecast."""
    p = _as_float(probabilities)
    if p.ndim != 1:
        raise ScoringError("probabilities must be a 1-d vector")
    if np.any(p < -1e-12):
        raise ScoringError("probabilities cannot be negative")
    y = np.zeros_like(p)
    if np.ndim(outcome) == 0:
        idx = int(outcome)  # type: ignore[arg-type]
        if idx < 0 or idx >= p.size:
            raise ScoringError("outcome index out of range")
        y[idx] = 1.0
    else:
        y = _as_float(outcome)
        if y.shape != p.shape:
            raise ScoringError("one-hot outcome must match probability vector")
        if abs(float(y.sum()) - 1.0) > 1e-8 or np.any((y != 0) & (y != 1)):
            raise ScoringError("outcome must be a one-hot vector")
    return float(np.sum((p - y) ** 2))


def log_loss(p: ArrayLike, y: ArrayLike, *, eps: float = _EPS) -> NDArray[np.floating]:
    """Binary log loss −log(clip(p_true)). y ∈ {0, 1}."""
    if eps <= 0 or eps >= 1:
        raise ScoringError("eps must be in (0, 1)")
    p_arr = _as_float(p)
    y_arr = _as_float(y)
    if np.any((p_arr < 0) | (p_arr > 1)):
        raise ScoringError("probabilities must be in [0, 1]")
    if np.any(~np.isin(y_arr[np.isfinite(y_arr)], (0.0, 1.0))):
        raise ScoringError("binary outcomes must be 0 or 1")
    p_true = np.where(y_arr == 1.0, p_arr, 1.0 - p_arr)
    return -np.log(_clip_prob(p_true, eps))


def multiclass_log_loss(
    probabilities: ArrayLike,
    outcome: int | ArrayLike,
    *,
    eps: float = _EPS,
) -> float:
    """−Σ y_k log(clip(p_k))."""
    if eps <= 0 or eps >= 1:
        raise ScoringError("eps must be in (0, 1)")
    p = _as_float(probabilities)
    if p.ndim != 1:
        raise ScoringError("probabilities must be a 1-d vector")
    if np.ndim(outcome) == 0:
        idx = int(outcome)  # type: ignore[arg-type]
        if idx < 0 or idx >= p.size:
            raise ScoringError("outcome index out of range")
        return float(-math.log(min(1.0, max(eps, float(p[idx])))))
    y = _as_float(outcome)
    if y.shape != p.shape:
        raise ScoringError("one-hot outcome must match probability vector")
    return float(-np.dot(y, np.log(_clip_prob(p, eps))))


def ranked_probability_score(probabilities: ArrayLike, outcome: int) -> float:
    """RPS for an ordered categorical forecast.

    RPS = 1/(K-1) Σ_{k=1}^{K-1} (F^p_k − F^y_k)².
    ``outcome`` is the index of the realised category in the given order.
    """
    p = _as_float(probabilities)
    if p.ndim != 1 or p.size < 2:
        raise ScoringError("RPS requires at least two ordered categories")
    if np.any(p < -1e-12):
        raise ScoringError("probabilities cannot be negative")
    idx = int(outcome)
    if idx < 0 or idx >= p.size:
        raise ScoringError("outcome index out of range")
    # Do not silently renormalize zeros; if sum is 0 the score is undefined
    total = float(p.sum())
    if total <= 0:
        return float("nan")
    q = p / total
    y = np.zeros_like(q)
    y[idx] = 1.0
    fp = np.cumsum(q)[:-1]
    fy = np.cumsum(y)[:-1]
    return float(np.sum((fp - fy) ** 2) / (q.size - 1))


def expected_calibration_error(
    probabilities: ArrayLike,
    outcomes: ArrayLike,
    *,
    n_bins: int = 10,
    strategy: Literal["uniform", "quantile"] = "uniform",
) -> float:
    """ECE = Σ_b (n_b / N) |acc_b − conf_b|. Empty bins are skipped."""
    if n_bins < 2:
        raise ScoringError("n_bins must be >= 2")
    p = _as_float(probabilities).ravel()
    y = _as_float(outcomes).ravel()
    if p.shape != y.shape:
        raise ScoringError("probabilities and outcomes must have the same shape")
    if np.any((p < 0) | (p > 1)):
        raise ScoringError("probabilities must be in [0, 1]")
    if np.any(~np.isin(y[np.isfinite(y)], (0.0, 1.0))):
        raise ScoringError("outcomes must be 0 or 1")
    mask = np.isfinite(p) & np.isfinite(y)
    p, y = p[mask], y[mask]
    n = p.size
    if n == 0:
        return float("nan")

    if strategy == "uniform":
        edges = np.linspace(0.0, 1.0, n_bins + 1)
    elif strategy == "quantile":
        edges = np.quantile(p, np.linspace(0.0, 1.0, n_bins + 1))
        edges[0], edges[-1] = 0.0, 1.0
        # Degenerate forecasts (all p equal) collapse to one bin
        edges = np.unique(edges)
        if edges.size < 2:
            return abs(float(y.mean()) - float(p.mean()))
    else:
        raise ScoringError(f"unknown binning strategy {strategy!r}")

    ece = 0.0
    # right-inclusive on the last bin so p=1 is captured
    for i in range(edges.size - 1):
        left, right = edges[i], edges[i + 1]
        if i == edges.size - 2:
            sel = (p >= left) & (p <= right)
        else:
            sel = (p >= left) & (p < right)
        if not np.any(sel):
            continue
        conf = float(p[sel].mean())
        acc = float(y[sel].mean())
        ece += (int(sel.sum()) / n) * abs(acc - conf)
    return float(ece)


def overround(odds: ArrayLike) -> float:
    """Σ (1/odds) − 1. Odds must be > 1 (or ≥ 1 for a lock)."""
    o = _as_float(odds)
    if o.ndim != 1 or o.size < 2:
        raise ScoringError("odds must be a vector of at least two decimal prices")
    if np.any(~np.isfinite(o)) or np.any(o <= 1.0 - 1e-15):
        # Allow odds == 1 (certain outcome) but not <= 0
        if np.any(~np.isfinite(o)) or np.any(o <= 0):
            raise ScoringError("decimal odds must be finite and > 0")
    implied = 1.0 / o
    return float(implied.sum() - 1.0)


def implied_probabilities(odds: ArrayLike) -> NDArray[np.floating]:
    o = _as_float(odds)
    if np.any(~np.isfinite(o)) or np.any(o <= 0):
        raise ScoringError("decimal odds must be finite and > 0")
    return 1.0 / o


def devig_multiplicative(odds: ArrayLike) -> dict[str, NDArray[np.floating] | float]:
    """p_i = (1/o_i) / Σ_j (1/o_j)."""
    raw = implied_probabilities(odds)
    total = float(raw.sum())
    if total <= 0:
        raise ScoringError("implied probabilities have non-positive mass")
    return {"probabilities": raw / total, "overround": total - 1.0, "method": "multiplicative"}


def devig_shin(odds: ArrayLike, *, tol: float = 1e-12, max_iter: int = 100) -> dict[str, NDArray[np.floating] | float]:
    """Shin (1993) de-vig, solving for the insider/overround parameter z.

    p_i = (sqrt(z² + 4(1-z) π_i² / Σπ²) − z) / (2(1-z)) with Σ p_i = 1,
    where π_i = 1/o_i. Falls back to multiplicative when overround ≈ 0.
    """
    pi = implied_probabilities(odds)
    total = float(pi.sum())
    ov = total - 1.0
    if ov <= tol:
        return {"probabilities": pi / total, "overround": max(0.0, ov), "method": "shin", "z": 0.0}

    pi2 = float(np.sum(pi ** 2))

    def _p(z: float) -> NDArray[np.floating]:
        if abs(1.0 - z) < 1e-15:
            raise ScoringError("Shin z approached 1 (degenerate book)")
        disc = z * z + 4.0 * (1.0 - z) * (pi ** 2) / pi2
        return (np.sqrt(np.maximum(disc, 0.0)) - z) / (2.0 * (1.0 - z))

    def _gap(z: float) -> float:
        return float(_p(z).sum() - 1.0)

    # z in [0, 1). Use bisection (gap is typically monotone).
    lo, hi = 0.0, 1.0 - 1e-12
    glo, ghi = _gap(lo), _gap(hi)
    if glo == 0:
        z = lo
    elif glo * ghi > 0:
        # Rare numerical case: fall back to multiplicative
        return {"probabilities": pi / total, "overround": ov, "method": "shin_fallback_multiplicative", "z": float("nan")}
    else:
        z = lo
        for _ in range(max_iter):
            mid = 0.5 * (lo + hi)
            gmid = _gap(mid)
            if abs(gmid) < tol:
                z = mid
                break
            if glo * gmid <= 0:
                hi, ghi = mid, gmid
            else:
                lo, glo = mid, gmid
            z = mid
    probs = _p(z)
    # Tiny renormalization for residual numerical error
    s = float(probs.sum())
    if s <= 0:
        raise ScoringError("Shin probabilities have non-positive mass")
    return {"probabilities": probs / s, "overround": ov, "method": "shin", "z": z}


def fair_odds(
    probability: float,
    *,
    settlement: Literal["binary_no_push", "push_allowed"] = "binary_no_push",
) -> float:
    """Fair decimal odds.

    For a binary selection with no push, odds = 1/p (p in (0, 1]).
    Markets with push or half-win/half-loss must not use 1/p; this function
    raises if ``settlement='push_allowed'`` so callers use expected payoff
    inversion instead (see ``futodds.science.markets``).
    """
    if settlement == "push_allowed":
        raise ScoringError(
            "markets with push or half-win must not be priced as 1/p; "
            "invert expected payoff with declared settlement rules"
        )
    if settlement != "binary_no_push":
        raise ScoringError(f"unknown settlement {settlement!r}")
    if not math.isfinite(probability) or probability <= 0 or probability > 1:
        raise ScoringError("probability must be in (0, 1] for fair odds 1/p")
    return 1.0 / probability
