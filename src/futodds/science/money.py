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
    return _finite_fraction(sum(
        Fraction(float(a)) * Fraction(float(b)) for a, b in zip(w, mu, strict=True)
    ), "portfolio return")


def _finite_fraction(value, label: str) -> float:
    try:
        return float(value)
    except OverflowError as exc:
        raise ScienceBatch2Error(f"{label} is outside finite float range") from exc


def _portfolio_quadratic(weights, covariance, *, psd_tol: float = 1e-10) -> Fraction:
    """Shared finite symmetric covariance and scale-relative PSD qualification."""
    if (weights.size == 0 or covariance.shape != (weights.size, weights.size)
            or not np.all(np.isfinite(weights)) or not np.all(np.isfinite(covariance))):
        raise ScienceBatch2Error("need finite weights and matching nonempty covariance")
    if not math.isfinite(psd_tol) or not 0 <= psd_tol < 1:
        raise ScienceBatch2Error("psd_tol must be finite and in [0, 1)")
    if np.any(np.diag(covariance) < 0):
        raise ScienceBatch2Error("covariance diagonal must be nonnegative")
    scale = float(np.max(np.abs(covariance)))
    if scale == 0:
        return Fraction(0)
    normalized = covariance / scale
    if np.max(np.abs(normalized - normalized.T)) > 1e-12:
        raise ScienceBatch2Error("covariance must be symmetric within scale-relative tolerance")
    try:
        if np.min(np.linalg.eigvalsh((normalized + normalized.T) * 0.5)) < -psd_tol:
            raise ScienceBatch2Error("covariance must be positive semi-definite within tolerance")
    except np.linalg.LinAlgError as exc:
        raise ScienceBatch2Error("covariance eigenvalues unavailable") from exc
    w = tuple(Fraction(float(x)) for x in weights)
    # Exact on binary float inputs, with one final rounding in the public outputs.
    var = sum(wi * sum(Fraction(float(v)) * wj for v, wj in zip(row, w, strict=True))
              for wi, row in zip(w, covariance, strict=True))
    if var < 0:
        raise ScienceBatch2Error("covariance gives negative variance for supplied weights")
    return var


def portfolio_variance(weights: ArrayLike, covariance: ArrayLike) -> float:
    """Slot 259 — finite quadratic variance on qualified symmetric PSD covariance."""
    return _finite_fraction(_portfolio_quadratic(
        as_float_array(weights).reshape(-1), as_float_array(covariance)
    ), "portfolio variance")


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
    """Slot 257 — target grid (both branches), not a certified long-only frontier."""
    if not isinstance(n_points, (int, np.integer)) or n_points < 2:
        raise ScienceBatch2Error("n_points must be an integer >= 2")
    mu = as_float_array(expected_returns).reshape(-1)
    if mu.size < 2 or not np.all(np.isfinite(mu)):
        raise ScienceBatch2Error("need at least two finite expected returns")
    lo, hi = Fraction(float(mu.min())), Fraction(float(mu.max()))
    if hi <= lo:
        raise ScienceBatch2Error("expected returns must span a non-zero range")
    gaps = int(n_points) - 1
    targets = np.asarray([float(lo + (hi - lo) * i / gaps) for i in range(gaps + 1)])
    solutions = [markowitz_portfolio(mu, covariance, target_return=float(r), allow_short=allow_short)
                 for r in targets]
    return {
        "target_returns": targets,
        "portfolio_returns": np.asarray([s["expected_return"] for s in solutions], dtype=float),
        "portfolio_variances": np.asarray([s["variance"] for s in solutions], dtype=float),
        "weights": np.vstack([s["weights"] for s in solutions]),
        "target_residuals": np.asarray([s["target_residual"] for s in solutions], dtype=float),
        "target_satisfied": np.asarray([s["target_satisfied"] for s in solutions], dtype=bool),
        "methods": np.asarray([s["method"] for s in solutions], dtype=str),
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
    excess = Fraction(float(expected_return)) - Fraction(float(risk_free))
    return _finite_fraction(excess / Fraction(float(volatility)), "Sharpe ratio")


def _exact_correlation_projection(corr, edges):
    """Exact signs and normalized magnitudes within the bounded fallback."""
    n = len(edges)
    rows = [[(Fraction(float(corr[i, j])) + Fraction(float(corr[j, i]))) / 2
             for j in range(n)] + [Fraction(float(edges[i]))] for i in range(n)]
    # SPD qualification implies nonzero positive pivots without row swaps.
    for i, row in enumerate(rows):
        if row[i] <= 0:
            raise ScienceBatch2Error("correlation fails exact positive-pivot qualification")
        for later in rows[i + 1:]:
            factor = later[i] / row[i]
            if factor:
                for j in range(i + 1, n + 1):
                    later[j] -= factor * row[j]
    solution = [Fraction(0)] * n
    for i in reversed(range(n)):
        row = rows[i]
        solution[i] = (row[-1] - sum(row[j] * solution[j] for j in range(i + 1, n))) / row[i]
    positive = [max(value, 0) for value in solution]
    mass = sum(positive)
    if not mass:
        raise ScienceBatch2Error("allocation produced no positive weights")
    return np.asarray([float(value / mass) for value in positive], dtype=float)


def correlation_aware_allocation(
    edges: ArrayLike,
    correlation: ArrayLike,
    *,
    risk_aversion: float = 1.0,
) -> NDArray[np.floating]:
    """Slot 262 — project the SPD correlation solution onto nonnegative weights.

    Positive risk_aversion cancels identically after clipping and normalizing.
    This laboratory heuristic is not a constrained mean-variance optimum.
    """
    mu = as_float_array(edges).reshape(-1)
    corr = as_float_array(correlation)
    if (mu.size == 0 or corr.shape != (mu.size, mu.size)
            or not np.all(np.isfinite(mu)) or not np.all(np.isfinite(corr))):
        raise ScienceBatch2Error("correlation must match finite edges and be finite")
    if not math.isfinite(risk_aversion) or risk_aversion <= 0:
        raise ScienceBatch2Error("risk_aversion must be finite and > 0")
    if np.any(np.abs(np.diag(corr) - 1.0) > 1e-12) or np.any(np.abs(corr) > 1.0 + 1e-12):
        raise ScienceBatch2Error("need unit diagonal and correlation coefficients in [-1, 1]")
    scale = float(np.max(np.abs(mu)))
    if scale == 0:
        raise ScienceBatch2Error("allocation produced no positive weights")
    if mu.size == 1:
        raw = mu / scale
    else:
        normalized, _ = _optimizer_covariance(corr, mu.size)
        if mu.size <= 16:
            return _exact_correlation_projection(corr, mu)
        try:
            raw = np.linalg.solve(normalized, mu / scale)
            # If a sign is not separated from roundoff, decline rather than
            # promoting unresolved numerical noise to a full allocation.
            margin = (32 * mu.size * np.finfo(float).eps * np.linalg.cond(normalized)
                      * max(1.0, float(np.max(np.abs(raw)))))
        except np.linalg.LinAlgError as exc:
            raise ScienceBatch2Error("correlation solution unavailable") from exc
        if not math.isfinite(margin) or np.any(np.abs(raw) <= margin):
            raise ScienceBatch2Error("allocation signs unresolved beyond exact solver limit")
    if not np.all(np.isfinite(raw)):
        raise ScienceBatch2Error("correlation solution is not finite")
    positive = np.maximum(raw, 0)
    maximum = float(positive.max())
    if maximum <= 0:
        raise ScienceBatch2Error("allocation produced no positive weights")
    relative = positive / maximum
    return relative / relative.sum()
