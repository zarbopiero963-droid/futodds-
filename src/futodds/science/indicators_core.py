"""Proprietary PRE-MATCH indicator foundations.

These are FUTODDS implementations. They are not Futodds vendor formulas.
I44 uses the Shannon-entropy candidate quoted in issue #3, still
NOT_VALIDATED. ROMA-style stability is a labelled proprietary metric and
is not claimed to be catalog I23/I42/I57.
"""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

from futodds.science.ratings import time_decay_weighted_mean, time_decay_weights


class IndicatorError(ValueError):
    """Invalid indicator inputs."""


_EPS = 1e-12


def _as_float(x: ArrayLike) -> NDArray[np.floating]:
    return np.asarray(x, dtype=float)


def coefficient_of_variation(
    values: ArrayLike,
    *,
    ddof: int = 1,
    min_abs_mean: float = _EPS,
) -> float:
    """CV = std(x) / |mean(x)|. NaN if n-ddof < 1 or |mean| < min_abs_mean."""
    if ddof < 0:
        raise IndicatorError("ddof must be >= 0")
    if min_abs_mean < 0:
        raise IndicatorError("min_abs_mean must be >= 0")
    arr = _as_float(values)
    arr = arr[np.isfinite(arr)]
    if arr.size - ddof < 1:
        return float("nan")
    mean = float(arr.mean())
    if abs(mean) < min_abs_mean:
        return float("nan")
    std = float(arr.std(ddof=ddof))
    return std / abs(mean)


def goal_efficiency(goals: ArrayLike, resources: ArrayLike) -> NDArray[np.floating]:
    """goals / resources. Zero or NaN resources → NaN (no silent zero)."""
    g = _as_float(goals)
    r = _as_float(resources)
    g, r = np.broadcast_arrays(g, r)
    if np.any(g < 0) or np.any(r < 0):
        raise IndicatorError("goals and resources cannot be negative")
    out = np.full(g.shape, np.nan, dtype=float)
    ok = np.isfinite(g) & np.isfinite(r) & (r > 0)
    out[ok] = g[ok] / r[ok]
    return out


def goal_cost(goals: ArrayLike, resources: ArrayLike) -> NDArray[np.floating]:
    """resources / goals (attacking cost per goal). Zero goals → NaN."""
    g = _as_float(goals)
    r = _as_float(resources)
    g, r = np.broadcast_arrays(g, r)
    if np.any(g < 0) or np.any(r < 0):
        raise IndicatorError("goals and resources cannot be negative")
    out = np.full(g.shape, np.nan, dtype=float)
    ok = np.isfinite(g) & np.isfinite(r) & (g > 0)
    out[ok] = r[ok] / g[ok]
    return out


def shannon_entropy(probabilities: ArrayLike, *, base: float = math.e) -> float:
    """H = -Σ p log_b p over p>0. Input must be a finite non-negative vector.

    A candidate expression quoted in issue #3 for I44 (not a certified
    Futodds formula). Empty or zero-sum input returns NaN. Values are
    normalised if they sum to a positive number not equal to 1, so that
    entropy is well-defined; a warning is not raised here (callers should
    prefer already-normalised distributions).
    """
    if not math.isfinite(base) or base <= 0 or base == 1:
        raise IndicatorError("log base must be finite, > 0 and ≠ 1")
    p = _as_float(probabilities)
    if p.ndim != 1:
        raise IndicatorError("probabilities must be a 1-d vector")
    if np.any(p < -1e-12):
        raise IndicatorError("probabilities cannot be negative")
    p = np.clip(p, 0.0, None)
    finite = p[np.isfinite(p)]
    total = float(finite.sum())
    if total <= 0:
        return float("nan")
    q = finite / total
    q = q[q > 0]
    log_p = np.log(q) / math.log(base)
    return float(-np.dot(q, log_p))


def roma_stability(
    values: ArrayLike,
    ages: ArrayLike,
    half_life: float,
    *,
    ddof: int = 1,
    min_abs_mean: float = _EPS,
) -> dict[str, float]:
    """PROPRIETARY_FUTODDS Rolling Observed Match Adjustment stability.

    Time-decayed rolling mean, standard deviation and CV of a PRE-MATCH
    performance series (ages must be >= 0). Stability = 1 / (1 + CV) when
    CV is defined, else NaN.

    This is a labelled proprietary metric. It is not a Futodds vendor
    formula and is not claimed to implement catalog I23, I42 or I57.
    """
    val = _as_float(values)
    age = _as_float(ages)
    if val.shape != age.shape:
        raise IndicatorError("values and ages must have the same shape")
    weights = time_decay_weights(age, half_life)
    mask = np.isfinite(val) & np.isfinite(age) & np.isfinite(weights)
    mean = time_decay_weighted_mean(val, age, half_life)
    if int(mask.sum()) - ddof < 1 or not math.isfinite(mean):
        std = float("nan")
        cv = float("nan")
        stability = float("nan")
    else:
        w = weights[mask]
        x = val[mask]
        # Weighted variance with reliability weights (not frequency weights).
        w_sum = float(w.sum())
        if w_sum <= 0:
            std = float("nan")
        else:
            var = float(np.dot(w, (x - mean) ** 2) / w_sum)
            # Small-sample correction analogous to ddof when weights are equal
            n = int(mask.sum())
            if ddof and n > ddof:
                var *= n / (n - ddof)
            std = math.sqrt(max(var, 0.0))
        if not math.isfinite(std) or abs(mean) < min_abs_mean:
            cv = float("nan")
        else:
            cv = std / abs(mean)
        stability = 1.0 / (1.0 + cv) if math.isfinite(cv) else float("nan")
    return {
        "mean": float(mean) if mean is not None else float("nan"),
        "std": std,
        "cv": cv,
        "stability": stability,
        "n": int(mask.sum()),
        "metric": "PROPRIETARY_FUTODDS_ROMA_STABILITY",
    }
