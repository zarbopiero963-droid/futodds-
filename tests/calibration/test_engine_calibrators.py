"""FAST tests for PRE-MATCH engine calibrators (independent references, synthetic data)."""

from __future__ import annotations

import numpy as np
import pytest
from scipy import optimize

from futodds.engines.calibration import (
    CALIBRATORS, CalibrationError, IsotonicCalibrator, PlattCalibrator, TemperatureCalibrator, pav,
)
from futodds.engines.league_walkforward import metrics
from futodds.science.scoring import mean_brier, mean_log_loss

pytestmark = pytest.mark.fast


def _binary(n=8000, power=1.6, seed=0, overconfidence=1.0):
    rng = np.random.default_rng(seed)
    p = rng.uniform(0.05, 0.95, n)
    true = p ** power
    true = 1 / (1 + np.exp(-np.log(true / (1 - true)) / overconfidence))
    ev = rng.uniform(size=n) < true
    return np.c_[p, 1 - p], np.where(ev, 0, 1)


def _ll(P, y):
    return float(np.mean(-np.log(P[np.arange(y.size), y])))


def test_pav_matches_quadratic_program():
    rng = np.random.default_rng(1)
    x = np.sort(rng.uniform(size=40))
    y = (rng.uniform(size=40) < x).astype(float)
    _, f = pav(x, y)
    cons = [{"type": "ineq", "fun": lambda z, i=i: z[i + 1] - z[i]} for i in range(39)]
    ref = optimize.minimize(lambda z: np.sum((z - y) ** 2), np.full(40, y.mean()), constraints=cons,
                            method="SLSQP", options={"maxiter": 500, "ftol": 1e-12}).x
    assert np.allclose(f, ref, atol=1e-4) and np.all(np.diff(f) >= -1e-12)


def test_temperature_matches_bruteforce_grid():
    rng = np.random.default_rng(2)
    L = rng.normal(size=(3000, 3)) * 1.5
    P = np.exp(L) / np.exp(L).sum(1, keepdims=True)
    y = np.array([rng.choice(3, p=np.exp(0.5 * l) / np.exp(0.5 * l).sum()) for l in L])
    cal = TemperatureCalibrator().fit(P, y)
    grid = np.linspace(0.2, 1.5, 1301)
    nll = [np.mean(-np.log((P ** a / (P ** a).sum(1, keepdims=True))[np.arange(y.size), y])) for a in grid]
    assert cal.inv_t == pytest.approx(grid[int(np.argmin(nll))], abs=2e-3)
    assert cal.inv_t == pytest.approx(0.5, abs=0.08)


def test_platt_matches_direct_logistic_mle():
    P, y = _binary()
    cal = PlattCalibrator().fit(P, y)
    x = np.log(P[:, 0] / P[:, 1]); t = (y == 0).astype(float)
    n1, n0 = t.sum(), t.size - t.sum()
    tt = np.where(t > 0, (n1 + 1) / (n1 + 2), 1 / (n0 + 2))
    ref = optimize.minimize(lambda w: np.mean(np.logaddexp(0, w[0] * x + w[1]) - tt * (w[0] * x + w[1])),
                            [1.0, 0.0], method="Nelder-Mead", options={"xatol": 1e-8, "fatol": 1e-12}).x
    assert np.allclose(cal.params[0], ref, atol=1e-3)


@pytest.mark.parametrize("name", ["platt", "isotonic", "temperature"])
def test_calibrators_improve_miscalibrated_holdout(name):
    P, y = _binary(20000, overconfidence=2.0)  # distorted and over-confident forecasts
    cal = CALIBRATORS[name]().fit(P[:10000], y[:10000])
    Q = cal.predict(P[10000:])
    assert np.allclose(Q.sum(1), 1) and Q.min() > 0
    raw = CALIBRATORS["raw"]().predict(P[10000:])
    gain = _ll(raw, y[10000:]) - _ll(Q, y[10000:])
    assert gain > 0.01


def test_calibrated_input_is_left_nearly_unchanged():
    rng = np.random.default_rng(3)
    p = rng.uniform(0.05, 0.95, 30000)
    y = np.where(rng.uniform(size=p.size) < p, 0, 1)
    P = np.c_[p, 1 - p]
    for name in ("platt", "temperature"):
        Q = CALIBRATORS[name]().fit(P, y).predict(P)
        assert np.max(np.abs(Q - np.clip(P, 1e-4, 1 - 1e-4))) < 0.03


def test_multiclass_ovr_renormalises():
    rng = np.random.default_rng(4)
    L = rng.normal(size=(4000, 3)); P = np.exp(L) / np.exp(L).sum(1, keepdims=True)
    y = np.array([rng.choice(3, p=p) for p in P])
    for name in ("platt", "isotonic"):
        Q = CALIBRATORS[name]().fit(P, y).predict(P)
        assert np.allclose(Q.sum(1), 1) and Q.shape == P.shape


def test_fail_closed_inputs():
    with pytest.raises(CalibrationError):
        PlattCalibrator().fit(np.array([[0.5, np.nan]]), [0])
    with pytest.raises(CalibrationError):
        IsotonicCalibrator().fit(np.array([[0.5, 0.5]]), [2])
    with pytest.raises(CalibrationError):
        PlattCalibrator().predict(np.array([[0.5, 0.5]]))
    with pytest.raises(CalibrationError):
        TemperatureCalibrator().fit(np.zeros((0, 2)), np.zeros(0, int))


def test_metrics_agree_with_shared_scoring_module():
    rng = np.random.default_rng(5)
    L = rng.normal(size=(500, 3)); P = np.exp(L) / np.exp(L).sum(1, keepdims=True)
    y = rng.integers(0, 3, 500)
    m = metrics(P, y)
    assert m["log_loss"] == pytest.approx(mean_log_loss(P, y))
    assert m["brier"] == pytest.approx(mean_brier(P, y))


def test_loglinear_pool_recovers_generating_weights():
    from futodds.engines.calibration import LogLinearPool

    rng = np.random.default_rng(6)
    n = 30000
    L1, L2 = rng.normal(size=(n, 3)), rng.normal(size=(n, 3))
    P1, P2 = (np.exp(L) / np.exp(L).sum(1, keepdims=True) for L in (L1, L2))
    Z = 1.2 * np.log(P1) + 0.4 * np.log(P2)
    T = np.exp(Z) / np.exp(Z).sum(1, keepdims=True)
    y = (rng.uniform(size=n)[:, None] > np.cumsum(T, 1)).sum(1)
    pool = LogLinearPool(l2=0.0).fit([P1, P2], y)
    assert np.allclose(pool.w, [1.2, 0.4], atol=0.06) and np.allclose(pool.b, 0, atol=0.05)
    Q = pool.predict([P1, P2])
    assert _ll(Q, y) <= min(_ll(P1, y), _ll(P2, y))


def test_loglinear_pool_gradient_matches_finite_differences():
    from futodds.engines.calibration import LogLinearPool

    rng = np.random.default_rng(7)
    Ps = [np.exp(L) / np.exp(L).sum(1, keepdims=True) for L in rng.normal(size=(2, 200, 3))]
    y = rng.integers(0, 3, 200)
    pool = LogLinearPool(l2=0.0).fit(Ps, y)
    Ls = np.stack([np.log(P) for P in Ps])

    def nll(theta):
        Z = np.tensordot(theta[:2], Ls, axes=1) + np.r_[0, theta[2:]]
        return np.mean(np.log(np.exp(Z).sum(1)) - Z[np.arange(200), y])

    theta = np.r_[pool.w, pool.b[1:]]
    g = [(nll(theta + e) - nll(theta - e)) / 2e-6 for e in np.eye(4) * 1e-6]
    inner = theta[:2] > 1e-6  # at the optimum the gradient vanishes on free coordinates
    assert np.allclose(np.array(g)[np.r_[inner, True, True]], 0, atol=1e-4)
