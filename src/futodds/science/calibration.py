"""Probability calibration transforms (Platt, temperature, isotonic).

PROPRIETARY_FUTODDS technical implementations. Fitting must be done on
training / past folds only. NOT_TRAINED / NOT_VALIDATED unless a
walk-forward artifact is attached.
"""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray


class CalibrationError(ValueError):
    """Invalid calibration input."""


def _as_float(x: ArrayLike) -> NDArray[np.floating]:
    return np.asarray(x, dtype=float)


def platt_scale_fit(scores: ArrayLike, y: ArrayLike, *, max_iter: int = 30) -> dict[str, float]:
    """Fit P(y=1|s) = σ(a + b s) by iteratively reweighted least squares."""
    s = _as_float(scores)
    yy = _as_float(y)
    mask = np.isfinite(s) & np.isfinite(yy)
    s, yy = s[mask], yy[mask]
    if s.size < 20:
        raise CalibrationError("need at least 20 finite observations to fit Platt scaling")
    X = np.column_stack([np.ones(s.size), s])
    beta = np.array([0.0, 1.0], dtype=float)
    for _ in range(max_iter):
        eta = np.clip(X @ beta, -30, 30)
        pr = 1.0 / (1.0 + np.exp(-eta))
        w = np.clip(pr * (1.0 - pr), 1e-8, None)
        z = eta + (yy - pr) / w
        xtw = X.T * w
        try:
            beta = np.linalg.solve(xtw @ X, xtw @ z)
        except np.linalg.LinAlgError as exc:
            raise CalibrationError("Platt scaling Hessian is singular") from exc
    return {"intercept": float(beta[0]), "slope": float(beta[1]), "n": int(s.size)}


def platt_scale_apply(scores: ArrayLike, intercept: float, slope: float) -> NDArray[np.floating]:
    s = _as_float(scores)
    eta = np.clip(intercept + slope * s, -30, 30)
    return 1.0 / (1.0 + np.exp(-eta))


def temperature_scale_fit(logits: ArrayLike, outcomes: ArrayLike, *, max_iter: int = 50) -> dict[str, float]:
    """Fit a temperature T>0 minimizing NLL of softmax(logits / T).

    ``logits`` has shape (n, k), ``outcomes`` are integer class indices.
    """
    z = _as_float(logits)
    y = np.asarray(outcomes).astype(int)
    if z.ndim != 2 or z.shape[0] != y.shape[0]:
        raise CalibrationError("logits must be (n, k) and match outcomes")
    if z.shape[0] < 20:
        raise CalibrationError("need at least 20 observations to fit temperature scaling")

    def nll(log_t: float) -> tuple[float, float]:
        t = math.exp(log_t)
        s = z / t
        s = s - s.max(axis=1, keepdims=True)
        e = np.exp(s)
        p = e / e.sum(axis=1, keepdims=True)
        row = np.clip(p[np.arange(p.shape[0]), y], 1e-15, 1.0)
        loss = float(-np.log(row).mean())
        # dNLL/dT via finite difference is sufficient and stable
        return loss, t

    # golden-section on log T in [log(0.05), log(20)]
    lo, hi = math.log(0.05), math.log(20.0)
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    c = hi - gr * (hi - lo)
    d = lo + gr * (hi - lo)
    fc = nll(c)[0]
    fd = nll(d)[0]
    for _ in range(max_iter):
        if abs(hi - lo) < 1e-6:
            break
        if fc < fd:
            hi, d, fd = d, c, fc
            c = hi - gr * (hi - lo)
            fc = nll(c)[0]
        else:
            lo, c, fc = c, d, fd
            d = lo + gr * (hi - lo)
            fd = nll(d)[0]
    log_t = 0.5 * (lo + hi)
    loss, t = nll(log_t)
    return {"temperature": float(t), "nll": float(loss), "n": int(z.shape[0])}


def temperature_scale_apply(logits: ArrayLike, temperature: float) -> NDArray[np.floating]:
    if not math.isfinite(temperature) or temperature <= 0:
        raise CalibrationError("temperature must be finite and > 0")
    z = _as_float(logits) / temperature
    if z.ndim == 1:
        z = z.reshape(1, -1)
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def isotonic_regression_fit(p: ArrayLike, y: ArrayLike) -> dict[str, NDArray[np.floating]]:
    """PAV isotonic regression of y on sorted predicted probabilities."""
    s = _as_float(p)
    yy = _as_float(y)
    mask = np.isfinite(s) & np.isfinite(yy)
    s, yy = s[mask], yy[mask]
    if s.size < 10:
        raise CalibrationError("need at least 10 observations to fit isotonic regression")
    order = np.argsort(s, kind="mergesort")
    x_sorted = s[order]
    y_sorted = yy[order]
    # PAV: blocks with sum and count
    sums = y_sorted.copy()
    counts = np.ones_like(y_sorted)
    means = y_sorted.copy()
    idx = list(range(y_sorted.size))
    # simple stack PAV
    starts = [0]
    block_sum = [float(y_sorted[0])]
    block_n = [1]
    for i in range(1, y_sorted.size):
        starts.append(i)
        block_sum.append(float(y_sorted[i]))
        block_n.append(1)
        while len(starts) >= 2:
            m2 = block_sum[-1] / block_n[-1]
            m1 = block_sum[-2] / block_n[-2]
            if m1 <= m2 + 1e-15:
                break
            # merge
            block_sum[-2] += block_sum[-1]
            block_n[-2] += block_n[-1]
            starts.pop()
            block_sum.pop()
            block_n.pop()
    fitted = np.empty_like(y_sorted)
    ends = starts[1:] + [y_sorted.size]
    for a, b, sm, n in zip(starts, ends, block_sum, block_n):
        fitted[a:b] = sm / n
    return {"x": x_sorted, "fitted": fitted}


def isotonic_regression_apply(
    p: ArrayLike, x_fit: ArrayLike, fitted: ArrayLike
) -> NDArray[np.floating]:
    """Piecewise-constant / linearly interpolated isotonic map."""
    p_arr = _as_float(p)
    xf = _as_float(x_fit)
    yf = _as_float(fitted)
    return np.clip(np.interp(p_arr, xf, yf, left=yf[0], right=yf[-1]), 0.0, 1.0)
