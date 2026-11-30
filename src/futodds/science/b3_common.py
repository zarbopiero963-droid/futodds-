"""Shared guards for the Batch 3 (t460u) science expansion.

Laboratory utilities only. Not Futodds vendor formulas. Nothing here marks a
slot TRAINED, CALIBRATED, INTEGRATION_TESTED or SCIENTIFICALLY_VALIDATED.
"""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

EPS = 1e-15


class ScienceBatch3Error(ValueError):
    """Invalid input to a Batch 3 laboratory routine."""


def as_matrix(X: ArrayLike, name: str = "X") -> NDArray[np.floating]:
    arr = np.asarray(X, dtype=float)
    if arr.ndim == 1:
        arr = arr[:, None]
    if arr.ndim != 2 or arr.shape[0] == 0:
        raise ScienceBatch3Error(f"{name} must be a non-empty 2-d array")
    if not np.all(np.isfinite(arr)):
        raise ScienceBatch3Error(f"{name} must be finite")
    return arr


def as_vector(x: ArrayLike, name: str = "x", *, allow_empty: bool = False) -> NDArray[np.floating]:
    arr = np.asarray(x, dtype=float).reshape(-1)
    if arr.size == 0 and not allow_empty:
        raise ScienceBatch3Error(f"{name} must be non-empty")
    if not np.all(np.isfinite(arr)):
        raise ScienceBatch3Error(f"{name} must be finite")
    return arr


def as_labels(y: ArrayLike, n_classes: int | None = None, name: str = "y") -> NDArray[np.integer]:
    arr = np.asarray(y)
    if arr.ndim != 1 or arr.size == 0:
        raise ScienceBatch3Error(f"{name} must be a non-empty 1-d label vector")
    if not np.issubdtype(arr.dtype, np.integer):
        if not np.all(np.isfinite(arr.astype(float))) or np.any(arr.astype(float) != np.round(arr.astype(float))):
            raise ScienceBatch3Error(f"{name} must contain integer class labels")
        arr = arr.astype(int)
    if np.any(arr < 0):
        raise ScienceBatch3Error(f"{name} labels must be >= 0")
    if n_classes is not None and np.any(arr >= n_classes):
        raise ScienceBatch3Error(f"{name} labels must be < n_classes={n_classes}")
    return arr.astype(int)


def as_prob_matrix(P: ArrayLike, name: str = "P", atol: float = 1e-6) -> NDArray[np.floating]:
    arr = np.asarray(P, dtype=float)
    if arr.ndim != 2 or arr.shape[0] == 0 or arr.shape[1] < 2:
        raise ScienceBatch3Error(f"{name} must be an (n, K>=2) probability matrix")
    if not np.all(np.isfinite(arr)) or np.any(arr < -atol):
        raise ScienceBatch3Error(f"{name} must be finite and non-negative")
    if np.any(np.abs(arr.sum(axis=1) - 1.0) > atol):
        raise ScienceBatch3Error(f"{name} rows must sum to 1")
    return np.clip(arr, 0.0, 1.0)


def require_positive(name: str, value: float, *, strict: bool = True) -> float:
    v = float(value)
    if not math.isfinite(v) or (v <= 0 if strict else v < 0):
        raise ScienceBatch3Error(f"{name} must be {'>' if strict else '>='} 0 and finite")
    return v


def require_probability(name: str, value: float) -> float:
    v = float(value)
    if not math.isfinite(v) or v < 0 or v > 1:
        raise ScienceBatch3Error(f"{name} must be a probability in [0, 1]")
    return v


def require_int(name: str, value: int, minimum: int = 1) -> int:
    if isinstance(value, bool) or int(value) != value or int(value) < minimum:
        raise ScienceBatch3Error(f"{name} must be an integer >= {minimum}")
    return int(value)


def softmax(Z: ArrayLike, axis: int = -1) -> NDArray[np.floating]:
    Z = np.asarray(Z, dtype=float)
    m = np.max(Z, axis=axis, keepdims=True)
    E = np.exp(Z - m)
    return E / E.sum(axis=axis, keepdims=True)


def sigmoid(z: ArrayLike) -> NDArray[np.floating]:
    z = np.asarray(z, dtype=float)
    out = np.empty_like(z)
    pos = z >= 0
    out[pos] = 1.0 / (1.0 + np.exp(-z[pos]))
    ez = np.exp(z[~pos])
    out[~pos] = ez / (1.0 + ez)
    return out


def multiclass_log_loss(P: ArrayLike, y: ArrayLike, eps: float = 1e-15) -> float:
    P = np.asarray(P, dtype=float)
    y = as_labels(y, P.shape[1])
    if P.shape[0] != y.size:
        raise ScienceBatch3Error("P and y length mismatch")
    p = np.clip(P[np.arange(y.size), y], eps, 1.0)
    return float(-np.mean(np.log(p)))


def per_row_log_loss(P: ArrayLike, y: ArrayLike, eps: float = 1e-15) -> NDArray[np.floating]:
    P = np.asarray(P, dtype=float)
    y = as_labels(y, P.shape[1])
    return -np.log(np.clip(P[np.arange(y.size), y], eps, 1.0))


def one_hot(y: ArrayLike, n_classes: int) -> NDArray[np.floating]:
    y = as_labels(y, n_classes)
    out = np.zeros((y.size, n_classes))
    out[np.arange(y.size), y] = 1.0
    return out


def fair_odds(p: ArrayLike) -> NDArray[np.floating]:
    """Decimal fair odds 1/p (inf where p == 0, NaN where p is NaN)."""
    p = np.asarray(p, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(p > 0, 1.0 / p, np.where(np.isnan(p), np.nan, np.inf))
