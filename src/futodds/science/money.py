"""PRE-MATCH money-management and portfolio mathematics (PL-15).

Standard Kelly / Markowitz identities. Not an authorization to wager.
Slot 251 (full Kelly) is already implemented as kelly_fraction.
Slots: 252 Fractional Kelly (with log-growth), 253 Quarter Kelly
(theoretical growth identities), 254 stake cap, 255–259, 261–262.
Slot 260 (portfolio standard deviation) is *not* claimed: it would be
sqrt(slot 259) and would double-count a shared symbol.
"""

from __future__ import annotations

import math
from fractions import Fraction

import numpy as np
from numpy.typing import ArrayLike, NDArray

from futodds.science.batch2_common import ScienceBatch2Error, as_float_array
from futodds.science.engines_prematch import kelly_fraction


def _small_log1pmx(x: float) -> float:
    # log(1+x)-x for |x| <= 1e-3. Horner retains the quadratic
    # remainder when log1p(x) and x round to the same float.
    tail = -1.0 / 8.0
    for power in range(7, 1, -1):
        tail = (-1.0 if power % 2 == 0 else 1.0) / power + x * tail
    return x * x * tail


def kelly_log_growth(probability: float, decimal_odds: float, stake_fraction: float) -> float:
    """Expected log multiplier; full allocation is finite only at p=1."""
    if not math.isfinite(probability) or not (0.0 <= probability <= 1.0):
        raise ScienceBatch2Error("probability must be in [0, 1]")
    if not math.isfinite(decimal_odds) or decimal_odds <= 1:
        raise ScienceBatch2Error("decimal odds must be > 1")
    if not math.isfinite(stake_fraction) or not 0 <= stake_fraction <= 1:
        raise ScienceBatch2Error("stake_fraction must be in [0, 1]")
    if stake_fraction == 1:
        if probability != 1:
            raise ScienceBatch2Error("full allocation has finite log growth only at p=1")
        return math.log(decimal_odds)
    b = decimal_odds - 1.0
    q = 1.0 - probability
    win = b * stake_fraction
    if max(win, stake_fraction) <= 1e-3:
        slope = probability * decimal_odds - 1.0
        if abs(slope) <= 1e-8:
            slope = float(Fraction(float(probability)) * Fraction(float(decimal_odds)) - 1)
        return math.fsum((stake_fraction * slope,
                          probability * _small_log1pmx(win), q * _small_log1pmx(-stake_fraction)))
    return math.fsum((probability * math.log1p(win), q * math.log1p(-stake_fraction)))


def fractional_kelly(
    probability: float,
    decimal_odds: float,
    *,
    fraction: float = 0.5,
) -> dict[str, float]:
    """Slot 252 — Fractional Kelly: f=κ f* plus expected log-growth g(f).

    Distinct from slot 251 (which returns only the stake f*). This function
    also reports g(f), g(f*) and the growth ratio g(f)/g(f*) when g(f*)>0.
    ``fraction`` κ is in (0, 1].
    """
    full = kelly_fraction(probability, decimal_odds, fraction=1.0)
    stake = kelly_fraction(probability, decimal_odds, fraction=fraction)
    g_full = kelly_log_growth(probability, decimal_odds, full) if full > 0 else 0.0
    g_used = kelly_log_growth(probability, decimal_odds, stake) if stake > 0 else 0.0
    ratio = (g_used / g_full) if g_full > 0 else float("nan")
    return {
        "full_kelly": float(full),
        "fraction": float(fraction),
        "stake": float(stake),
        "log_growth": float(g_used),
        "full_kelly_log_growth": float(g_full),
        "growth_ratio": float(ratio) if math.isfinite(ratio) else float("nan"),
    }


def quarter_kelly(probability: float, decimal_odds: float) -> dict[str, float]:
    """Slot 253 — Quarter Kelly: κ=1/4 with the growth-ratio identity.

    Distinct acceptance: stake must equal full_kelly/4; for a typical edge
    the growth ratio g(f*/4)/g(f*) is in (0, 1) and, in the small-edge
    diffusion approximation, equals 1-(1-κ)^2 = 7/16 = 0.4375 at leading
    order (tested as a soft proximity check, not a hard equality).
    """
    out = fractional_kelly(probability, decimal_odds, fraction=0.25)
    out["quarter_identity_stake"] = out["full_kelly"] * 0.25
    out["small_edge_growth_target"] = 1.0 - (1.0 - 0.25) ** 2  # 7/16
    return out


def stake_cap_model(
    raw_stake: float,
    *,
    max_stake: float,
    min_stake: float = 0.0,
) -> dict[str, float]:
    """Slot 254 — Stake Cap Model: clip a raw stake into [min_stake, max_stake]."""
    for name, value in ("raw_stake", raw_stake), ("max_stake", max_stake), ("min_stake", min_stake):
        if not math.isfinite(value):
            raise ScienceBatch2Error(f"{name} must be finite")
    if max_stake < min_stake:
        raise ScienceBatch2Error("max_stake must be >= min_stake")
    if min_stake < 0:
        raise ScienceBatch2Error("min_stake must be >= 0")
    capped = min(max(raw_stake, min_stake), max_stake)
    return {"raw_stake": float(raw_stake), "capped_stake": float(capped), "capped": bool(capped != raw_stake)}


def expected_portfolio_return(weights: ArrayLike, expected_returns: ArrayLike) -> float:
    """Slot 258 — Expected Portfolio Return: μ_p = w·μ."""
    w = as_float_array(weights).reshape(-1)
    mu = as_float_array(expected_returns).reshape(-1)
    if w.size != mu.size or w.size == 0:
        raise ScienceBatch2Error("weights and expected_returns must be aligned and non-empty")
    if not np.all(np.isfinite(w)) or not np.all(np.isfinite(mu)):
        raise ScienceBatch2Error("weights and returns must be finite")
    return float(w @ mu)


def portfolio_variance(weights: ArrayLike, covariance: ArrayLike) -> float:
    """Slot 259 — Portfolio Variance: σ² = w' Σ w. Σ must be square and finite."""
    w = as_float_array(weights).reshape(-1)
    sigma = as_float_array(covariance)
    if sigma.ndim != 2 or sigma.shape[0] != sigma.shape[1] or sigma.shape[0] != w.size:
        raise ScienceBatch2Error("covariance must be a square matrix matching weights")
    if not np.all(np.isfinite(sigma)) or not np.all(np.isfinite(w)):
        raise ScienceBatch2Error("weights and covariance must be finite")
    var = float(w @ sigma @ w)
    return var


def markowitz_portfolio(
    expected_returns: ArrayLike,
    covariance: ArrayLike,
    *,
    target_return: float,
    allow_short: bool = True,
) -> dict[str, object]:
    """Slot 255 — Markowitz mean-variance: min w'Σw s.t. w·μ = r, 1'w = 1.

    Closed form via two-constraint Lagrange (shorts allowed). If
    ``allow_short`` is False, a projected long-only fallback is used:
    clip negative weights to 0 and renormalise, which is a documented
    heuristic (not a QP solver) and is flagged as such.
    """
    mu = as_float_array(expected_returns).reshape(-1)
    sigma = as_float_array(covariance)
    n = mu.size
    if sigma.shape != (n, n) or n < 2:
        raise ScienceBatch2Error("need at least two assets and a matching covariance")
    if not math.isfinite(target_return):
        raise ScienceBatch2Error("target_return must be finite")
    ones = np.ones(n)
    try:
        inv = np.linalg.inv(sigma)
    except np.linalg.LinAlgError as exc:
        raise ScienceBatch2Error("covariance must be invertible") from exc
    a = float(ones @ inv @ ones)
    b = float(ones @ inv @ mu)
    c = float(mu @ inv @ mu)
    det = a * c - b * b
    if abs(det) < 1e-15:
        raise ScienceBatch2Error("Markowitz system is singular for this target")
    # w = Σ^{-1} [λ 1 + γ μ], with λ, γ from the two constraints.
    gamma = (a * target_return - b) / det
    lam = (c - b * target_return) / det
    w = inv @ (lam * ones + gamma * mu)
    method = "closed_form_shorts_allowed"
    if not allow_short and np.any(w < -1e-12):
        w = np.clip(w, 0.0, None)
        if float(w.sum()) <= 0:
            raise ScienceBatch2Error("long-only projection produced a zero portfolio")
        w = w / w.sum()
        method = "long_only_projection_heuristic"
    return {
        "weights": w,
        "expected_return": expected_portfolio_return(w, mu),
        "variance": portfolio_variance(w, sigma),
        "method": method,
        "target_return": float(target_return),
    }


def minimum_variance_portfolio(covariance: ArrayLike, *, allow_short: bool = True) -> dict[str, object]:
    """Slot 256 — Global minimum-variance portfolio: w ∝ Σ^{-1} 1, then 1'w=1."""
    sigma = as_float_array(covariance)
    if sigma.ndim != 2 or sigma.shape[0] != sigma.shape[1] or sigma.shape[0] < 2:
        raise ScienceBatch2Error("covariance must be a square matrix of size >= 2")
    ones = np.ones(sigma.shape[0])
    try:
        inv = np.linalg.inv(sigma)
    except np.linalg.LinAlgError as exc:
        raise ScienceBatch2Error("covariance must be invertible") from exc
    raw = inv @ ones
    w = raw / raw.sum()
    method = "closed_form"
    if not allow_short and np.any(w < -1e-12):
        w = np.clip(w, 0.0, None)
        w = w / w.sum()
        method = "long_only_projection_heuristic"
    return {"weights": w, "variance": portfolio_variance(w, sigma), "method": method}


def efficient_frontier(
    expected_returns: ArrayLike,
    covariance: ArrayLike,
    *,
    n_points: int = 11,
    allow_short: bool = True,
) -> dict[str, NDArray[np.floating]]:
    """Slot 257 — Efficient Frontier: Markowitz portfolios on a return grid."""
    if not isinstance(n_points, (int, np.integer)) or n_points < 2:
        raise ScienceBatch2Error("n_points must be an integer >= 2")
    mu = as_float_array(expected_returns).reshape(-1)
    lo, hi = float(np.min(mu)), float(np.max(mu))
    if hi <= lo:
        raise ScienceBatch2Error("expected returns must span a non-zero range")
    targets = np.linspace(lo, hi, int(n_points))
    rets = []
    vars_ = []
    weights = []
    for r in targets:
        sol = markowitz_portfolio(mu, covariance, target_return=float(r), allow_short=allow_short)
        rets.append(sol["expected_return"])
        vars_.append(sol["variance"])
        weights.append(sol["weights"])
    return {
        "target_returns": targets,
        "portfolio_returns": np.asarray(rets, dtype=float),
        "portfolio_variances": np.asarray(vars_, dtype=float),
        "weights": np.vstack(weights),
    }


def sharpe_ratio(
    expected_return: float,
    volatility: float,
    *,
    risk_free: float = 0.0,
) -> float:
    """Slot 261 — Sharpe Ratio: (μ - r_f) / σ, σ>0."""
    if not math.isfinite(expected_return) or not math.isfinite(risk_free):
        raise ScienceBatch2Error("expected_return and risk_free must be finite")
    if not math.isfinite(volatility) or volatility <= 0:
        raise ScienceBatch2Error("volatility must be finite and > 0")
    return float((expected_return - risk_free) / volatility)


def correlation_aware_allocation(
    edges: ArrayLike,
    correlation: ArrayLike,
    *,
    risk_aversion: float = 1.0,
) -> NDArray[np.floating]:
    """Slot 262 — Correlation-Aware Bet Allocation: w ∝ Σ^{-1} edge, then clip to ≥0 and renormalise.

    A documented laboratory mean-variance allocation over bet *edges*,
    not a vendor formula. ``risk_aversion`` scales the raw solution but
    cancels after renormalisation when all raw weights stay non-negative.
    """
    mu = as_float_array(edges).reshape(-1)
    corr = as_float_array(correlation)
    if corr.shape != (mu.size, mu.size) or mu.size < 1:
        raise ScienceBatch2Error("correlation must match the edge vector")
    if not math.isfinite(risk_aversion) or risk_aversion <= 0:
        raise ScienceBatch2Error("risk_aversion must be finite and > 0")
    try:
        inv = np.linalg.inv(corr)
    except np.linalg.LinAlgError as exc:
        raise ScienceBatch2Error("correlation must be invertible") from exc
    raw = (inv @ mu) / risk_aversion
    w = np.clip(raw, 0.0, None)
    if float(w.sum()) <= 0:
        raise ScienceBatch2Error("allocation produced no positive weights")
    return w / w.sum()
