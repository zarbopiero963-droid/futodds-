"""Descriptive statistics, dispersion, and association measures.

PROPRIETARY_FUTODDS technical implementations of classical statistics.
NOT_TRAINED / NOT_VALIDATED. Not Futodds vendor formulas.
"""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray


class DescriptiveError(ValueError):
    """Invalid descriptive-statistic input."""


_EPS = 1e-15


def _as_float(x: ArrayLike) -> NDArray[np.floating]:
    return np.asarray(x, dtype=float)


def _finite(x: ArrayLike) -> NDArray[np.floating]:
    arr = _as_float(x)
    return arr[np.isfinite(arr)]


def sample_mean(x: ArrayLike) -> float:
    arr = _finite(x)
    if arr.size == 0:
        return float("nan")
    return float(arr.mean())


def sample_variance(x: ArrayLike, *, ddof: int = 1) -> float:
    arr = _finite(x)
    if arr.size <= ddof:
        return float("nan")
    return float(arr.var(ddof=ddof))


def sample_std(x: ArrayLike, *, ddof: int = 1) -> float:
    v = sample_variance(x, ddof=ddof)
    return float(math.sqrt(v)) if math.isfinite(v) else float("nan")


def coefficient_of_variation(x: ArrayLike, *, ddof: int = 1, eps: float = _EPS) -> float:
    """CV = std / |mean|; undefined if n < 2 or |mean| < eps."""
    arr = _finite(x)
    if arr.size < 2:
        return float("nan")
    mu = float(arr.mean())
    if abs(mu) < eps:
        return float("nan")
    return float(arr.std(ddof=ddof) / abs(mu))


def skewness(x: ArrayLike) -> float:
    """Bias-corrected Fisher-Pearson skewness (g1)."""
    arr = _finite(x)
    n = arr.size
    if n < 3:
        return float("nan")
    m = arr.mean()
    s = arr.std(ddof=1)
    if s < _EPS:
        return 0.0
    m3 = np.mean((arr - m) ** 3)
    g1 = m3 / (s ** 3)
    return float(g1)


def kurtosis_excess(x: ArrayLike) -> float:
    """Excess kurtosis (Fisher); 0 for a Gaussian."""
    arr = _finite(x)
    n = arr.size
    if n < 4:
        return float("nan")
    m = arr.mean()
    s = arr.std(ddof=1)
    if s < _EPS:
        return float("nan")
    m4 = np.mean((arr - m) ** 4)
    return float(m4 / (s ** 4) - 3.0)


def overdispersion_index(x: ArrayLike) -> float:
    """Var / mean for a non-negative count series (1 ≈ Poisson)."""
    arr = _finite(x)
    if arr.size < 2:
        return float("nan")
    mu = float(arr.mean())
    if mu <= _EPS:
        return float("nan")
    return float(arr.var(ddof=1) / mu)


def covariance(x: ArrayLike, y: ArrayLike, *, ddof: int = 1) -> float:
    xa, ya = _as_float(x), _as_float(y)
    if xa.shape != ya.shape:
        raise DescriptiveError("x and y must have the same shape")
    mask = np.isfinite(xa) & np.isfinite(ya)
    xa, ya = xa[mask], ya[mask]
    if xa.size <= ddof:
        return float("nan")
    return float(np.cov(xa, ya, ddof=ddof)[0, 1])


def pearson_correlation(x: ArrayLike, y: ArrayLike) -> float:
    xa, ya = _as_float(x), _as_float(y)
    if xa.shape != ya.shape:
        raise DescriptiveError("x and y must have the same shape")
    mask = np.isfinite(xa) & np.isfinite(ya)
    xa, ya = xa[mask], ya[mask]
    if xa.size < 3 or xa.std() < _EPS or ya.std() < _EPS:
        return float("nan")
    return float(np.corrcoef(xa, ya)[0, 1])


def spearman_correlation(x: ArrayLike, y: ArrayLike) -> float:
    """Pearson correlation of mid-ranks."""
    xa, ya = _as_float(x), _as_float(y)
    if xa.shape != ya.shape:
        raise DescriptiveError("x and y must have the same shape")
    mask = np.isfinite(xa) & np.isfinite(ya)
    xa, ya = xa[mask], ya[mask]
    if xa.size < 3:
        return float("nan")

    def _rank(v: NDArray[np.floating]) -> NDArray[np.floating]:
        order = np.argsort(v, kind="mergesort")
        ranks = np.empty(v.size, dtype=float)
        ranks[order] = np.arange(1, v.size + 1, dtype=float)
        # average ties
        _, inv, counts = np.unique(v, return_inverse=True, return_counts=True)
        if np.any(counts > 1):
            sums = np.bincount(inv, weights=ranks)
            ranks = sums[inv] / counts[inv]
        return ranks

    return pearson_correlation(_rank(xa), _rank(ya))


def home_advantage_goals(home_goals: ArrayLike, away_goals: ArrayLike) -> float:
    """Mean(home_goals - away_goals) over finished matches."""
    h, a = _as_float(home_goals), _as_float(away_goals)
    mask = np.isfinite(h) & np.isfinite(a)
    if not np.any(mask):
        return float("nan")
    return float((h[mask] - a[mask]).mean())


def rate_with_exposure(counts: ArrayLike, exposures: ArrayLike) -> float:
    c, e = _as_float(counts), _as_float(exposures)
    mask = np.isfinite(c) & np.isfinite(e) & (e > 0)
    if not np.any(mask):
        return float("nan")
    return float(c[mask].sum() / e[mask].sum())
