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
    """Shin (1993) inversion as operationalised by Štrumbelj (2014) / Jullien–Salanié.

    For implied prices π_i = 1/o_i and booksum β = Σ_j π_j,

        p_i = (sqrt(z² + 4(1-z) π_i² / β) − z) / (2(1-z)),   Σ_i p_i = 1,

    with z ∈ [0, 1) solved so the probabilities sum to one. The denominator
    is the sum of raw implied probabilities β = Σ π_j, not Σ π_j².
    Falls back to multiplicative de-vig when overround ≈ 0.

    References: Shin (1993), Economic Journal 103(418); Jullien & Salanié
    (1994/2000) closed-form characterisation; Štrumbelj (2014), International
    Journal of Forecasting 30(4).
    """
    pi = implied_probabilities(odds)
    total = float(pi.sum())
    ov = total - 1.0
    if ov <= tol:
        return {"probabilities": pi / total, "overround": max(0.0, ov), "method": "shin", "z": 0.0}

    def _p(z: float) -> NDArray[np.floating]:
        if abs(1.0 - z) < 1e-15:
            raise ScoringError("Shin z approached 1 (degenerate book)")
        disc = z * z + 4.0 * (1.0 - z) * (pi ** 2) / total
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



def devig_power(odds: ArrayLike, *, tol: float = 1e-12, max_iter: int = 100) -> dict[str, NDArray[np.floating] | float]:
    """Power/Shin-adjacent de-vig: find n>0 such that p_i ∝ (1/o_i)^{1/n} and Σ p = 1.

    n=1 recovers multiplicative de-vig. n is searched in a wide positive bracket.
    """
    pi = implied_probabilities(odds)
    total = float(pi.sum())
    ov = total - 1.0
    if ov <= tol:
        return {"probabilities": pi / total, "overround": max(0.0, ov), "method": "power", "n": 1.0}

    log_pi = np.log(np.clip(pi, 1e-15, None))

    def _p(n: float) -> NDArray[np.floating]:
        w = np.exp(log_pi / n)
        return w / w.sum()

    # If n=1 already sums to 1 after implicit normalization always... power always
    # can be normalized; the identifying constraint used here is that the
    # implied margin is allocated as in the Shin/power literature by matching
    # the favorite/longshot ratio. We follow the standard: choose n so that
    # the error with proportional margin on the odds scale is minimized, but
    # the classical power method *defines* p_i ∝ π_i^{1/n} and picks n so
    # that a fair-odds condition holds. A widely used numerical target is
    # that the implied power-mean of odds equals 1 after de-vig, which is
    # automatically satisfied by normalization. We therefore report the
    # unique n that equates the average of p_i * o_i to the number of
    # outcomes / (1+overround) inverse... Simpler operational definition
    # used here: n solves Σ π_i^{1/n} * log(π_i) = 0 after? 
    # Practical standard: n such that the most likely outcome is not
    # over-shrunk, solved by making Σ (π_i^{1/n}) / Σ π_i^{1/n}  always 1
    # (always true). To identify n we use the "multiplicative power"
    # convention: n is chosen so p_fav / p_long equals (π_fav / π_long)^{1/n}
    # with n fitted so that the expected favorite probability matches Shin
    # as a fallback... 
    # We implement the widely used "power method" of 'n' solving:
    #   sum( (π_i / max(π))^{1/n} ) = 1 / max(π)   is wrong.
    #
    # Standard (Clarke / power method): find n>0 with sum(π_i^{1/n}) = 1,
    # then p_i = π_i^{1/n}. When overround>0, Σπ>1 so n>1 makes exponents
    # shrink the sum toward 1.
    def _sum(n: float) -> float:
        return float(np.exp(log_pi / n).sum() - 1.0)

    lo, hi = 1e-6, 1.0
    # increase hi until the sum-1 changes sign or we cap
    s_hi = _sum(hi)
    if _sum(lo) * s_hi > 0:
        for _ in range(60):
            hi *= 1.5
            s_hi = _sum(hi)
            if _sum(lo) * s_hi <= 0 or hi > 1e6:
                break
    if _sum(lo) * _sum(hi) > 0:
        # fallback
        return {"probabilities": pi / total, "overround": ov, "method": "power_fallback_multiplicative", "n": 1.0}
    n_hat = hi
    glo = _sum(lo)
    for _ in range(max_iter):
        mid = 0.5 * (lo + hi)
        g = _sum(mid)
        if abs(g) < tol:
            n_hat = mid
            break
        if glo * g <= 0:
            hi = mid
        else:
            lo, glo = mid, g
        n_hat = mid
    raw = np.exp(log_pi / n_hat)
    # If we solved Σ π^{1/n}=1, raw already sums to 1; otherwise normalize.
    s = float(raw.sum())
    return {"probabilities": raw / s, "overround": ov, "method": "power", "n": float(n_hat)}


def mean_log_loss(probabilities: ArrayLike, outcomes: ArrayLike, *, eps: float = _EPS) -> float:
    """Mean multiclass log loss for a batch (rows=events, cols=classes)."""
    p = _as_float(probabilities)
    y = np.asarray(outcomes)
    if p.ndim == 1:
        p = p.reshape(1, -1)
        y = np.reshape(y, (1,))
    if p.ndim != 2:
        raise ScoringError("probabilities must be a 1-d or 2-d array")
    if y.shape[0] != p.shape[0]:
        raise ScoringError("outcomes length must match probability rows")
    y = y.astype(int)
    if np.any((y < 0) | (y >= p.shape[1])):
        raise ScoringError("outcome index out of range")
    row = np.clip(p[np.arange(p.shape[0]), y], eps, 1.0)
    return float(-np.mean(np.log(row)))


def mean_brier(probabilities: ArrayLike, outcomes: ArrayLike) -> float:
    """Mean multiclass Brier score for a batch."""
    p = _as_float(probabilities)
    y = np.asarray(outcomes)
    if p.ndim == 1:
        p = p.reshape(1, -1)
        y = np.reshape(y, (1,))
    y = y.astype(int)
    onehot = np.zeros_like(p)
    onehot[np.arange(p.shape[0]), y] = 1.0
    return float(np.mean(np.sum((p - onehot) ** 2, axis=1)))


def mean_ranked_probability_score(probabilities: ArrayLike, outcomes: ArrayLike) -> float:
    """Mean RPS for ordinal outcomes (rows=events)."""
    p = _as_float(probabilities)
    y = np.asarray(outcomes)
    if p.ndim == 1:
        p = p.reshape(1, -1)
        y = np.reshape(y, (1,))
    y = y.astype(int)
    n = p.shape[1]
    cdf_p = np.cumsum(p, axis=1)
    onehot = np.zeros_like(p)
    onehot[np.arange(p.shape[0]), y] = 1.0
    cdf_y = np.cumsum(onehot, axis=1)
    return float(np.mean(np.sum((cdf_p[:, :-1] - cdf_y[:, :-1]) ** 2, axis=1) / (n - 1)))


def classification_accuracy(probabilities: ArrayLike, outcomes: ArrayLike) -> float:
    """Top-1 accuracy (ties broken by first maximal class)."""
    p = _as_float(probabilities)
    y = np.asarray(outcomes).astype(int)
    if p.ndim == 1:
        p = p.reshape(1, -1)
        y = np.reshape(y, (1,))
    pred = np.argmax(p, axis=1)
    return float(np.mean(pred == y))


def top_k_accuracy(probabilities: ArrayLike, outcomes: ArrayLike, k: int = 3) -> float:
    """Fraction of events whose true class is among the k highest probabilities."""
    p = _as_float(probabilities)
    y = np.asarray(outcomes).astype(int)
    if p.ndim == 1:
        p = p.reshape(1, -1)
        y = np.reshape(y, (1,))
    if k < 1:
        raise ScoringError("k must be >= 1")
    k = min(k, p.shape[1])
    top = np.argpartition(-p, kth=k - 1, axis=1)[:, :k]
    return float(np.mean(np.any(top == y[:, None], axis=1)))


def sharpness(probabilities: ArrayLike) -> float:
    """Mean quadratic sharpness: E[Σ p_k^2] (higher = more concentrated)."""
    p = _as_float(probabilities)
    if p.ndim == 1:
        p = p.reshape(1, -1)
    return float(np.mean(np.sum(p * p, axis=1)))


def crps_integer(probabilities: ArrayLike, outcome: int) -> float:
    """CRPS for a discrete distribution on 0..K (support = vector index)."""
    p = _as_float(probabilities)
    if p.ndim != 1:
        raise ScoringError("CRPS expects a 1-d PMF")
    if outcome < 0 or outcome >= p.size:
        raise ScoringError("outcome outside PMF support")
    cdf = np.cumsum(p)
    # Heaviside 1{x >= y} for x=0..K
    xs = np.arange(p.size)
    h = (xs >= outcome).astype(float)
    return float(np.sum((cdf - h) ** 2))


def calibration_slope_intercept(p: ArrayLike, y: ArrayLike) -> dict[str, float]:
    """Logistic calibration slope/intercept: logit(y) ~ a + b logit(p).

    Slope close to 1 and intercept close to 0 indicate good calibration.
    """
    p_arr = np.clip(_as_float(p), 1e-8, 1 - 1e-8)
    y_arr = _as_float(y)
    if p_arr.shape != y_arr.shape:
        raise ScoringError("p and y must have the same shape")
    mask = np.isfinite(p_arr) & np.isfinite(y_arr)
    p_arr, y_arr = p_arr[mask], y_arr[mask]
    if p_arr.size < 10:
        return {"slope": float("nan"), "intercept": float("nan"), "n": int(p_arr.size)}
    x = np.log(p_arr / (1.0 - p_arr))
    # Newton-Raphson for logistic regression with intercept
    beta = np.array([0.0, 1.0], dtype=float)  # intercept, slope
    X = np.column_stack([np.ones(p_arr.size), x])
    for _ in range(25):
        eta = X @ beta
        pr = 1.0 / (1.0 + np.exp(-np.clip(eta, -30, 30)))
        w = pr * (1.0 - pr)
        w = np.clip(w, 1e-8, None)
        z = eta + (y_arr - pr) / w
        # weighted least squares
        XT_W = X.T * w
        try:
            beta = np.linalg.solve(XT_W @ X, XT_W @ z)
        except np.linalg.LinAlgError:
            break
    return {"intercept": float(beta[0]), "slope": float(beta[1]), "n": int(p_arr.size)}


def reliability_diagram_bins(
    p: ArrayLike, y: ArrayLike, *, n_bins: int = 10
) -> dict[str, NDArray[np.floating] | int]:
    """Equal-width reliability bins for a binary forecast."""
    p_arr = _as_float(p)
    y_arr = _as_float(y)
    mask = np.isfinite(p_arr) & np.isfinite(y_arr)
    p_arr, y_arr = p_arr[mask], y_arr[mask]
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    conf = np.full(n_bins, np.nan)
    acc = np.full(n_bins, np.nan)
    cnt = np.zeros(n_bins, dtype=int)
    for i in range(n_bins):
        if i == n_bins - 1:
            sel = (p_arr >= edges[i]) & (p_arr <= edges[i + 1])
        else:
            sel = (p_arr >= edges[i]) & (p_arr < edges[i + 1])
        cnt[i] = int(sel.sum())
        if cnt[i]:
            conf[i] = float(p_arr[sel].mean())
            acc[i] = float(y_arr[sel].mean())
    return {"bin_confidence": conf, "bin_accuracy": acc, "bin_count": cnt, "n": int(p_arr.size)}


def bootstrap_metric_ci(
    values: ArrayLike,
    *,
    statistic: str | None = "mean",
    n_boot: int = 1000,
    alpha: float = 0.05,
    seed: int = 20261130,
) -> dict[str, float]:
    """Percentile bootstrap CI for the mean (or a pre-aggregated vector)."""
    x = _as_float(values)
    x = x[np.isfinite(x)]
    if x.size == 0:
        return {"estimate": float("nan"), "low": float("nan"), "high": float("nan"), "n": 0, "n_boot": n_boot}
    rng = np.random.default_rng(seed)
    n = x.size
    boots = np.empty(n_boot, dtype=float)
    # One 1-d index vector per replicate: avoids a huge (n_boot, n) allocation
    # and is substantially faster for n ~ 1e5.
    for i in range(n_boot):
        boots[i] = float(x[rng.integers(0, n, size=n)].mean())
    if statistic not in (None, "mean"):
        raise ScoringError("only statistic='mean' is supported")
    estimate = float(x.mean())
    low = float(np.quantile(boots, alpha / 2.0))
    high = float(np.quantile(boots, 1.0 - alpha / 2.0))
    return {"estimate": estimate, "low": low, "high": high, "n": int(n), "n_boot": int(n_boot), "alpha": float(alpha)}


def bootstrap_delta_ci(
    values_a: ArrayLike,
    values_b: ArrayLike,
    *,
    n_boot: int = 1000,
    alpha: float = 0.05,
    seed: int = 20261130,
) -> dict[str, float]:
    """Percentile CI for mean(values_a - values_b) (paired, same events)."""
    a = _as_float(values_a)
    b = _as_float(values_b)
    if a.shape != b.shape:
        raise ScoringError("paired delta requires identical shapes")
    return bootstrap_metric_ci(a - b, n_boot=n_boot, alpha=alpha, seed=seed)
