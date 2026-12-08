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


def _optimizer_covariance(covariance: ArrayLike, n: int | None = None):
    sigma = as_float_array(covariance)
    if (sigma.ndim != 2 or sigma.shape[0] != sigma.shape[1] or sigma.shape[0] < 2
            or (n is not None and sigma.shape != (n, n))):
        raise ScienceBatch2Error("need a matching covariance with at least two assets")
    if not np.all(np.isfinite(sigma)):
        raise ScienceBatch2Error("covariance must be finite")
    scale = float(np.max(np.abs(sigma)))
    if scale == 0:
        raise ScienceBatch2Error("covariance must be positive definite")
    normalized = sigma / scale
    if np.max(np.abs(normalized - normalized.T)) > 1e-12:
        raise ScienceBatch2Error("covariance must be symmetric")
    normalized = (normalized + normalized.T) * 0.5
    try:
        np.linalg.cholesky(normalized)
        if np.linalg.cond(normalized) > 1e12:
            raise ScienceBatch2Error("covariance is too ill-conditioned")
    except np.linalg.LinAlgError as exc:
        raise ScienceBatch2Error("covariance must be positive definite") from exc
    return normalized, scale


def _positive_weight_projection(w, allow_short, method):
    if not np.all(np.isfinite(w)) or abs(float(w.sum()) - 1.0) > 2e-10:
        raise ScienceBatch2Error("unit-sum optimizer constraint not met")
    if not allow_short and np.any(w < 0):
        w = np.maximum(0.0, w)
        w = w / w.sum()
        method = "long_only_projection_heuristic"
    return w, method


def _optimizer_variance(w, normalized, scale):
    var = float(w @ normalized @ w) * scale
    if not math.isfinite(var) or var < 0:
        raise ScienceBatch2Error("optimized variance is nonfinite or negative")
    return var


def markowitz_portfolio(
    expected_returns: ArrayLike,
    covariance: ArrayLike,
    *,
    target_return: float,
    allow_short: bool = True,
) -> dict[str, object]:
    """Slot 255 — min w'Σw subject to w·μ=r and 1'w=1, on a qualified SPD domain.

    When shorts are forbidden, clipping is a documented heuristic and may
    not preserve the requested return; report the actual constraint residual.
    """
    mu = as_float_array(expected_returns).reshape(-1)
    if not np.all(np.isfinite(mu)) or not math.isfinite(target_return):
        raise ScienceBatch2Error("returns and target must be finite")
    cov, cov_scale = _optimizer_covariance(covariance, mu.size)
    ret_scale = float(np.max(np.abs(mu)))
    if ret_scale == 0:
        raise ScienceBatch2Error("target constraints are not independent")
    row = mu / ret_scale
    target = target_return / ret_scale
    center = float(row.mean())
    dev = float(np.max(np.abs(row - center)))
    if dev == 0 or not math.isfinite(target):
        raise ScienceBatch2Error("target constraints are not independent or representable")
    a = np.column_stack((np.ones(mu.size), (row - center) / dev))
    goal = np.asarray([1.0, (target - center) / dev])
    if not np.all(np.isfinite(goal)):
        raise ScienceBatch2Error("target constraints are not representable")
    try:
        solved = np.linalg.solve(cov, a)
        gram = a.T @ solved
        if not np.all(np.isfinite(gram)) or np.linalg.cond(gram) > 1e12:
            raise ScienceBatch2Error("target constraints are too ill-conditioned")
        w = solved @ np.linalg.solve(gram, goal)
    except np.linalg.LinAlgError as exc:
        raise ScienceBatch2Error("target constraints are singular") from exc
    constraint = a[:, 1]
    tol = 2e-10 * max(1.0, abs(float(goal[1])))
    if not np.all(np.isfinite(w)) or abs(float(w @ constraint) - goal[1]) > tol:
        raise ScienceBatch2Error("target optimizer constraint not met")
    w, method = _positive_weight_projection(w, allow_short, "closed_form_shorts_allowed")
    actual_scaled = float(w @ row)
    actual = actual_scaled * ret_scale
    residual = actual - target_return
    target_feasible = allow_short or float(mu.min()) <= target_return <= float(mu.max())
    target_satisfied = target_feasible and abs(float(w @ constraint) - goal[1]) <= tol
    if not math.isfinite(actual) or not math.isfinite(residual):
        raise ScienceBatch2Error("achieved return or residual is nonfinite")
    return {
        "weights": w,
        "expected_return": actual,
        "variance": _optimizer_variance(w, cov, cov_scale),
        "method": method,
        "target_return": float(target_return),
        "target_residual": residual,
        "target_satisfied": bool(target_satisfied),
    }


def minimum_variance_portfolio(covariance: ArrayLike, *, allow_short: bool = True) -> dict[str, object]:
    """Slot 256 — Global minimum variance with unit-sum on qualified SPD input."""
    cov, scale = _optimizer_covariance(covariance)
    try:
        raw = np.linalg.solve(cov, np.ones(cov.shape[0]))
    except np.linalg.LinAlgError as exc:
        raise ScienceBatch2Error("covariance solve failed") from exc
    norm = float(raw.sum())
    if not math.isfinite(norm) or norm <= 0:
        raise ScienceBatch2Error("optimizer normalization is invalid")
    w, method = _positive_weight_projection(raw / norm, allow_short, "closed_form")
    return {"weights": w, "variance": _optimizer_variance(w, cov, scale), "method": method}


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
