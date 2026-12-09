"""Descriptive statistics, dispersion, and association measures.

PROPRIETARY_FUTODDS technical implementations of classical statistics.
NOT_TRAINED / NOT_VALIDATED. Not Futodds vendor formulas.
"""

from __future__ import annotations

import math
from fractions import Fraction

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.stats import kurtosis as scipy_kurtosis
from scipy.stats import skew as scipy_skew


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
    with np.errstate(over="ignore", invalid="ignore"):
        ordinary = float(arr.mean())
    # Opposed finite terms may hide a representable residual before division.
    if math.isfinite(ordinary) and not (arr.min() < 0 < arr.max()):
        return ordinary
    # Finite samples can have an overflowing sum, but their mean cannot.
    return float(sum(Fraction(float(value)) for value in arr) / arr.size)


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


def skewness(x: ArrayLike, *, bias: bool = False) -> float:
    """Fisher-Pearson skewness, matching ``scipy.stats.skew``.

    Parameters
    ----------
    bias:
        If True, return the moment estimator
        ``g1 = m3 / m2^{3/2}`` (SciPy's default ``bias=True``).
        If False (this function's default), return the bias-corrected
        coefficient ``G1 = sqrt(n(n-1))/(n-2) * g1`` used by Excel
        ``SKEW`` and by ``scipy.stats.skew(..., bias=False)``.

    The historical contract of this helper is the *bias-corrected*
    coefficient, so the default is ``bias=False``. That is the opposite
    of SciPy's default; pass ``bias=True`` explicitly to match
    ``scipy.stats.skew(x)``. Non-finite observations are dropped.
    Returns NaN when ``n < 3`` or when the variance is zero (SciPy also
    returns NaN for a constant sample).
    """
    arr = _finite(x)
    n = arr.size
    if n < 3:
        return float("nan")
    if float(arr.std(ddof=0)) < _EPS:
        return float("nan")
    return float(scipy_skew(arr, bias=bias, nan_policy="omit"))


def kurtosis_excess(
    x: ArrayLike, *, fisher: bool = True, bias: bool = False
) -> float:
    """Kurtosis matching ``scipy.stats.kurtosis``.

    Parameters
    ----------
    fisher:
        If True (default), return *excess* kurtosis (Gaussian = 0).
        If False, return Pearson kurtosis (Gaussian = 3).
    bias:
        If True, use the moment estimator ``g2 = m4/m2² - 3``
        (when ``fisher=True``). This is SciPy's default ``bias=True``.
        If False (this function's default), return the bias-corrected
        estimator matching ``scipy.stats.kurtosis(..., bias=False)``.

    SciPy defaults are ``fisher=True, bias=True``. This helper defaults
    to ``fisher=True, bias=False`` so the excess-kurtosis contract is
    bias-corrected, consistent with :func:`skewness`. Non-finite
    observations are dropped. Returns NaN when ``n < 4`` or when the
    variance is zero.
    """
    arr = _finite(x)
    n = arr.size
    if n < 4:
        return float("nan")
    if float(arr.std(ddof=0)) < _EPS:
        return float("nan")
    return float(scipy_kurtosis(arr, fisher=fisher, bias=bias, nan_policy="omit"))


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
