"""Shared numeric guards for the PL-15 PRE-MATCH science expansion.

These helpers are laboratory utilities. They are not Futodds vendor formulas.
"""

from __future__ import annotations

import math
from typing import Iterable

import numpy as np
from numpy.typing import ArrayLike, NDArray

_EPS = 1e-15


class ScienceBatch2Error(ValueError):
    """Invalid input to a PL-15 laboratory formula."""


def as_float_array(x: ArrayLike) -> NDArray[np.floating]:
    return np.asarray(x, dtype=float)


def require_finite_non_negative(name: str, values: NDArray[np.floating]) -> None:
    if np.any(~np.isfinite(values) & ~np.isnan(values)):
        raise ScienceBatch2Error(f"{name} must be finite or NaN")
    if np.any(values < 0):
        raise ScienceBatch2Error(f"{name} must be >= 0")


def require_probability(name: str, value: float) -> float:
    if not math.isfinite(value) or value < 0.0 or value > 1.0:
        raise ScienceBatch2Error(f"{name} must be a finite probability in [0, 1]")
    return float(value)


def require_positive(name: str, value: float, *, strict: bool = True) -> float:
    if not math.isfinite(value):
        raise ScienceBatch2Error(f"{name} must be finite")
    if strict and value <= 0.0:
        raise ScienceBatch2Error(f"{name} must be > 0")
    if not strict and value < 0.0:
        raise ScienceBatch2Error(f"{name} must be >= 0")
    return float(value)


def clip_simplex(probs: ArrayLike, *, eps: float = _EPS) -> NDArray[np.floating]:
    """Clip tiny negatives and renormalize a non-negative vector to sum to 1.

    All-NaN or non-positive total mass returns an all-NaN vector of the same
    shape (no silent uniform fill).
    """
    arr = as_float_array(probs)
    if arr.ndim != 1:
        raise ScienceBatch2Error("probabilities must be a 1-d vector")
    if arr.size == 0:
        raise ScienceBatch2Error("probabilities must be non-empty")
    if np.any(arr < -1e-8):
        raise ScienceBatch2Error("probabilities cannot be materially negative")
    out = np.where(np.isnan(arr), np.nan, np.clip(arr, 0.0, None))
    if np.any(np.isnan(out)):
        return np.full(arr.shape, np.nan, dtype=float)
    total = float(out.sum())
    if total <= eps:
        return np.full(arr.shape, np.nan, dtype=float)
    return out / total


def log_sum_exp(values: ArrayLike) -> float:
    arr = as_float_array(values)
    arr = arr[np.isfinite(arr)]
    if arr.size == 0:
        return float("nan")
    m = float(np.max(arr))
    return m + math.log(float(np.sum(np.exp(arr - m))))


def safe_log(x: ArrayLike, *, eps: float = _EPS) -> NDArray[np.floating]:
    arr = as_float_array(x)
    return np.log(np.clip(arr, eps, None))


def is_integer_count(k: ArrayLike) -> NDArray[np.bool_]:
    arr = as_float_array(k)
    return np.isfinite(arr) & (arr == np.floor(arr))


def normalize_rows(matrix: ArrayLike, *, eps: float = _EPS) -> NDArray[np.floating]:
    arr = as_float_array(matrix)
    if arr.ndim != 2:
        raise ScienceBatch2Error("expected a 2-d matrix")
    totals = arr.sum(axis=1, keepdims=True)
    out = np.full(arr.shape, np.nan, dtype=float)
    ok = np.isfinite(totals) & (totals > eps)
    out = np.divide(arr, totals, out=out, where=ok)
    return out


def mean_or_nan(values: ArrayLike) -> float:
    arr = as_float_array(values)
    arr = arr[np.isfinite(arr)]
    if arr.size == 0:
        return float("nan")
    return float(arr.mean())


def check_odds(name: str, odds: ArrayLike, *, min_odds: float = 1.0) -> NDArray[np.floating]:
    arr = as_float_array(odds)
    if np.any(~np.isfinite(arr) & ~np.isnan(arr)):
        raise ScienceBatch2Error(f"{name} must be finite or NaN")
    if np.any(arr <= min_odds):
        # allow NaN, reject non-positive edge odds
        bad = np.isfinite(arr) & (arr <= min_odds)
        if np.any(bad):
            raise ScienceBatch2Error(f"{name} must be > {min_odds}")
    return arr


def as_tuple(values: Iterable[float]) -> tuple[float, ...]:
    return tuple(float(v) for v in values)
