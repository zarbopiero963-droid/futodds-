"""Post-hoc probability calibrators for PRE-MATCH engines (fit on strictly past data only).

- ``TemperatureCalibrator``: q ∝ p^(1/T) (Guo et al. 2017), one scalar per fit.
- ``PlattCalibrator``: q = σ(a·logit p + b) (Platt 1999); multiclass = one-vs-rest + renormalise.
- ``IsotonicCalibrator``: weighted pool-adjacent-violators (Zadrozny & Elkan 2002) on a
  1e-3 probability grid; multiclass = one-vs-rest + renormalise.

Inputs are probability matrices (n, k) and integer outcomes. Outputs are clipped to
[EPS, 1 − EPS] and renormalised, so log-loss stays finite. Preliminary engineering;
not scientific validation.
"""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy import optimize

EPS = 1e-4


class CalibrationError(ValueError):
    pass


def _check(P: ArrayLike, y: ArrayLike | None = None) -> tuple[NDArray, NDArray | None]:
    P = np.asarray(P, float)
    if P.ndim != 2 or P.shape[1] < 2 or not np.all(np.isfinite(P)) or np.any(P < 0):
        raise CalibrationError("P must be a finite non-negative (n, k>=2) matrix")
    P = P / P.sum(axis=1, keepdims=True)
    if y is None:
        return P, None
    y = np.asarray(y)
    if y.shape != (P.shape[0],) or np.any(y < 0) or np.any(y >= P.shape[1]):
        raise CalibrationError("y must hold class indices aligned with P")
    if P.shape[0] == 0:
        raise CalibrationError("empty training set")
    return P, y.astype(int)


def _finish(Q: NDArray) -> NDArray:
    Q = np.clip(Q, EPS, 1 - EPS)
    return Q / Q.sum(axis=1, keepdims=True)


def _logit(p: NDArray) -> NDArray:
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p) - np.log1p(-p)


class IdentityCalibrator:
    name = "raw"

    def fit(self, P: ArrayLike, y: ArrayLike) -> "IdentityCalibrator":
        _check(P, y)
        return self

    def predict(self, P: ArrayLike) -> NDArray:
        return _finish(_check(P)[0])


class TemperatureCalibrator:
    name = "temperature"

    def __init__(self, bounds: tuple[float, float] = (0.05, 20.0)):
        self.bounds = bounds
        self.inv_t = 1.0

    def fit(self, P: ArrayLike, y: ArrayLike) -> "TemperatureCalibrator":
        P, y = _check(P, y)
        L = np.log(np.clip(P, 1e-12, 1))

        def nll(a: float) -> float:
            Z = a * L
            Z -= Z.max(axis=1, keepdims=True)
            return float(np.mean(np.log(np.exp(Z).sum(axis=1)) - Z[np.arange(y.size), y]))

        lo, hi = 1 / self.bounds[1], 1 / self.bounds[0]
        self.inv_t = float(optimize.minimize_scalar(nll, bounds=(lo, hi), method="bounded",
                                                    options={"xatol": 1e-6}).x)
        return self

    @property
    def temperature(self) -> float:
        return 1.0 / self.inv_t

    def predict(self, P: ArrayLike) -> NDArray:
        P = _check(P)[0]
        Z = self.inv_t * np.log(np.clip(P, 1e-12, 1))
        Z -= Z.max(axis=1, keepdims=True)
        E = np.exp(Z)
        return _finish(E / E.sum(axis=1, keepdims=True))


def _fit_platt(x: NDArray, t: NDArray) -> tuple[float, float]:
    """Logistic regression of t on x (two parameters), with Platt's target smoothing."""
    n_pos, n_neg = t.sum(), t.size - t.sum()
    tt = np.where(t > 0, (n_pos + 1) / (n_pos + 2), 1 / (n_neg + 2))

    def f(w: NDArray) -> tuple[float, NDArray]:
        z = w[0] * x + w[1]
        ll = np.logaddexp(0, z) - tt * z
        s = 1 / (1 + np.exp(-z))
        g = s - tt
        return float(ll.mean()), np.array([np.mean(g * x), np.mean(g)])

    res = optimize.minimize(f, np.array([1.0, 0.0]), jac=True, method="L-BFGS-B",
                            bounds=[(-50, 50), (-50, 50)])
    return float(res.x[0]), float(res.x[1])


class PlattCalibrator:
    name = "platt"

    def __init__(self) -> None:
        self.params: list[tuple[float, float]] = []

    def fit(self, P: ArrayLike, y: ArrayLike) -> "PlattCalibrator":
        P, y = _check(P, y)
        cols = [0] if P.shape[1] == 2 else range(P.shape[1])
        self.params = [_fit_platt(_logit(P[:, k]), (y == k).astype(float)) for k in cols]
        return self

    def predict(self, P: ArrayLike) -> NDArray:
        P = _check(P)[0]
        if not self.params:
            raise CalibrationError("not fitted")
        if P.shape[1] == 2:
            a, b = self.params[0]
            q = 1 / (1 + np.exp(-(a * _logit(P[:, 0]) + b)))
            return _finish(np.column_stack([q, 1 - q]))
        Q = np.column_stack([1 / (1 + np.exp(-(a * _logit(P[:, k]) + b))) for k, (a, b) in enumerate(self.params)])
        return _finish(Q / Q.sum(axis=1, keepdims=True))


def pav(x: ArrayLike, y: ArrayLike, w: ArrayLike | None = None) -> tuple[NDArray, NDArray]:
    """Weighted pool-adjacent-violators: non-decreasing fit of y on sorted x.
    Returns (x_sorted_unique, fitted values)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    w = np.ones_like(x) if w is None else np.asarray(w, float)
    order = np.argsort(x, kind="mergesort")
    x, y, w = x[order], y[order], w[order]
    ux, inv = np.unique(x, return_inverse=True)
    wy = np.bincount(inv, weights=w * y)
    ww = np.bincount(inv, weights=w)
    vals, wts, sizes = [], [], []
    for v, wt in zip(wy / ww, ww):
        vals.append(v); wts.append(wt); sizes.append(1)
        while len(vals) > 1 and vals[-2] > vals[-1]:
            v2, w2, s2 = vals.pop(), wts.pop(), sizes.pop()
            v1, w1, s1 = vals.pop(), wts.pop(), sizes.pop()
            vals.append((v1 * w1 + v2 * w2) / (w1 + w2)); wts.append(w1 + w2); sizes.append(s1 + s2)
    fitted = np.repeat(vals, sizes)
    return ux, fitted


class IsotonicCalibrator:
    name = "isotonic"

    def __init__(self, grid: float = 1e-3) -> None:
        self.grid = grid
        self.maps: list[tuple[NDArray, NDArray]] = []

    def _fit_one(self, p: NDArray, t: NDArray) -> tuple[NDArray, NDArray]:
        g = np.round(p / self.grid) * self.grid  # aggregate to a grid: fast and stable on large n
        return pav(g, t)

    def fit(self, P: ArrayLike, y: ArrayLike) -> "IsotonicCalibrator":
        P, y = _check(P, y)
        cols = [0] if P.shape[1] == 2 else range(P.shape[1])
        self.maps = [self._fit_one(P[:, k], (y == k).astype(float)) for k in cols]
        return self

    def predict(self, P: ArrayLike) -> NDArray:
        P = _check(P)[0]
        if not self.maps:
            raise CalibrationError("not fitted")
        if P.shape[1] == 2:
            xs, fs = self.maps[0]
            q = np.interp(P[:, 0], xs, fs)
            return _finish(np.column_stack([q, 1 - q]))
        Q = np.column_stack([np.interp(P[:, k], xs, fs) for k, (xs, fs) in enumerate(self.maps)])
        Q = np.clip(Q, EPS, None)
        return _finish(Q / Q.sum(axis=1, keepdims=True))


CALIBRATORS = {"raw": IdentityCalibrator, "platt": PlattCalibrator, "isotonic": IsotonicCalibrator,
               "temperature": TemperatureCalibrator}
