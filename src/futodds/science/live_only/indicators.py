"""LIVE_ONLY in-play indicators computed from explicit event/price series (Batch 3D).

Slots 94-96, 101, I68-I73, I76-I81, I84, I88, I89, I92-I97. Pure mathematics; every
series is supplied by the caller (no feed). Several are PROPRIETARY_LAB_METHOD
definitions (documented in the registry) for name-only catalog slots.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy import stats

from futodds.science.b3_common import ScienceBatch3Error, as_matrix, as_vector, require_int, require_positive, sigmoid
from futodds.science.live_only._common import MATCH_MINUTES, check_minute

LIVE_ONLY = True


def _events(times: ArrayLike, weights: ArrayLike | None, now: float) -> tuple[NDArray, NDArray]:
    t = as_vector(times, "times", allow_empty=True)
    w = np.ones_like(t) if weights is None else as_vector(weights, "weights", allow_empty=True)
    if t.size != w.size or np.any(w < 0):
        raise ScienceBatch3Error("times and non-negative weights must align")
    n = check_minute(now, "now")
    if np.any(t > n) or np.any(t < 0):
        raise ScienceBatch3Error("event times must lie in [0, now]")
    return t, w


# --------------------------------------------------------------------------- I88 (+ I70, 95, 96)
def time_decay_pressure(times: ArrayLike, weights: ArrayLike | None, now: float, *, tau: float = 5.0) -> float:
    """Σ_i w_i exp(−(now − t_i)/τ): exponentially decayed event pressure."""
    t, w = _events(times, weights, now)
    return float(np.sum(w * np.exp(-(now - t) / require_positive("tau", tau))))


def threat_accumulation(times: ArrayLike, xthreat: ArrayLike, now: float, *, tau: float = 10.0) -> float:
    """Decayed accumulated expected threat Σ_k xT_k e^{−(now−t_k)/τ} (xT values supplied by the caller)."""
    return time_decay_pressure(times, xthreat, now, tau=tau)


def _side_share(h_t, h_w, a_t, a_w, now, tau) -> tuple[float, float]:
    ph = time_decay_pressure(h_t, h_w, now, tau=tau)
    pa = time_decay_pressure(a_t, a_w, now, tau=tau)
    if ph + pa == 0:
        return 0.5, 0.5
    return ph / (ph + pa), pa / (ph + pa)


def pressure_home_index(home_times: ArrayLike, home_weights: ArrayLike | None, away_times: ArrayLike,
                        away_weights: ArrayLike | None, now: float, *, tau: float = 5.0) -> float:
    """PROPRIETARY_LAB_METHOD: home share of decayed attacking-event pressure, P_H/(P_H+P_A); 0.5 if none."""
    return _side_share(home_times, home_weights, away_times, away_weights, now, tau)[0]


def pressure_away_index(home_times: ArrayLike, home_weights: ArrayLike | None, away_times: ArrayLike,
                        away_weights: ArrayLike | None, now: float, *, tau: float = 5.0) -> float:
    """PROPRIETARY_LAB_METHOD: away share P_A/(P_H+P_A) = 1 − home share."""
    return _side_share(home_times, home_weights, away_times, away_weights, now, tau)[1]


# --------------------------------------------------------------------------- 94
def live_pressure_model(lam_per90: float, pressure: float, minute: float, window: float, *, gamma: float = 0.5) -> dict[str, float]:
    """PROPRIETARY_LAB_METHOD: pressure-modulated intensity λ(t) = λ0·exp(γ·P) held over the window;
    P(goal in window) = 1 − exp(−λ0 e^{γP} w/90)."""
    lam = require_positive("lam_per90", lam_per90, strict=False)
    p, g = float(pressure), float(gamma)
    if not (math.isfinite(p) and math.isfinite(g)) or g * p > 50:
        raise ScienceBatch3Error("pressure and gamma must be finite with γP <= 50")
    m = check_minute(minute)
    w = min(require_positive("window", window), MATCH_MINUTES - m)
    rate = lam * math.exp(g * p)
    return {"lambda_per90": rate, "p_goal_window": -math.expm1(-rate * w / MATCH_MINUTES)}


# --------------------------------------------------------------------------- 101
def dangerous_attack_proxy(zone_shot_probs: ArrayLike, zone_weights: ArrayLike) -> float:
    """Noisy-OR danger: Σ_s w_s [1 − Π_k (1 − p_sk)] over zones s (rows) and chances k (columns);
    weights on the simplex, NaN entries mean 'no chance'."""
    P = np.asarray(zone_shot_probs, float)
    if P.ndim != 2:
        raise ScienceBatch3Error("zone_shot_probs must be a 2-d matrix")
    P = np.nan_to_num(P, nan=0.0)
    w = as_vector(zone_weights, "zone_weights")
    if w.size != P.shape[0] or np.any(w < 0) or abs(w.sum() - 1) > 1e-9 or np.any((P < 0) | (P > 1)):
        raise ScienceBatch3Error("weights must be a simplex over zones and probabilities in [0,1]")
    return float(w @ (1 - np.prod(1 - P, axis=1)))


# --------------------------------------------------------------------------- I68 / I69 / I71
def pressure_acceleration(pressure: ArrayLike, times: ArrayLike) -> NDArray:
    """Second-order accurate derivative dP/dt on a (possibly uneven) grid (numpy.gradient scheme)."""
    p, t = as_vector(pressure, "pressure"), as_vector(times, "times")
    if p.size != t.size or p.size < 3 or np.any(np.diff(t) <= 0):
        raise ScienceBatch3Error("need >= 3 aligned points with strictly increasing times")
    return np.gradient(p, t)


def pressure_persistence(series: ArrayLike, lag: int = 1) -> float:
    """Sample autocorrelation at `lag`: Σ(x_t−x̄)(x_{t−τ}−x̄)/Σ(x_t−x̄)² (Box–Jenkins estimator)."""
    x = as_vector(series, "series")
    k = require_int("lag", lag, 1)
    if x.size <= k + 1:
        raise ScienceBatch3Error("series too short for the lag")
    d = x - x.mean()
    den = float(d @ d)
    if den == 0:
        raise ScienceBatch3Error("constant series has undefined autocorrelation")
    return float(d[k:] @ d[:-k] / den)


def goal_hazard_acceleration(event_times: ArrayLike, t: float, *, bandwidth: float = 5.0) -> dict[str, float]:
    """Kernel hazard λ(t) = Σ_i φ_h(t − t_i) (Gaussian kernel) and its analytic first and second
    time derivatives λ'(t), λ''(t)."""
    e = as_vector(event_times, "event_times", allow_empty=True)
    h = require_positive("bandwidth", bandwidth)
    u = (float(t) - e) / h
    phi = np.exp(-0.5 * u * u) / (h * math.sqrt(2 * math.pi))
    return {"hazard": float(phi.sum()), "d1": float(np.sum(-u / h * phi)), "d2": float(np.sum((u * u - 1) / h ** 2 * phi))}


# --------------------------------------------------------------------------- I72 / I84
def offensive_burst_detector(event_times: ArrayLike, now: float, window: float, baseline_per90: float, *,
                             alpha: float = 0.05) -> dict[str, Any]:
    """Burst test: n events in the last `window` minutes vs Poisson(baseline·w/90);
    p = P(N ≥ n), burst if p < α."""
    t, _ = _events(event_times, None, now)
    w = require_positive("window", window)
    mu = require_positive("baseline_per90", baseline_per90) * w / MATCH_MINUTES
    n = int(np.sum(t > now - w))
    p = float(stats.poisson.sf(n - 1, mu)) if n > 0 else 1.0
    return {"count": n, "expected": mu, "p_value": p, "burst": p < float(alpha)}


def prematch_expectation_deviation(goals_so_far: int, expected_goals_full: float, minute: float) -> dict[str, float]:
    """Deviation of observed goals from the pre-match expectation pro-rated to the minute:
    μ = xG·m/90, z = (g − μ)/√μ, two-sided mid-p style tail p-values from Poisson(μ)."""
    g = require_int("goals_so_far", goals_so_far, 0)
    m = check_minute(minute)
    mu = require_positive("expected_goals_full", expected_goals_full) * m / MATCH_MINUTES
    if mu == 0:
        raise ScienceBatch3Error("minute must be > 0")
    return {"expected": mu, "z": (g - mu) / math.sqrt(mu), "p_upper": float(stats.poisson.sf(g - 1, mu)),
            "p_lower": float(stats.poisson.cdf(g, mu))}


# --------------------------------------------------------------------------- I73 / I76 / I77 / I78 / I79 / I80 / I81
def defensive_breakdown_risk(opp_xg_last: float, opp_xg_baseline: float, def_actions_last: float,
                             def_actions_baseline: float) -> float:
    """PROPRIETARY_LAB_METHOD: (opp xG ratio)/(defensive-action ratio) − 1, floored at −1;
    > 0 means the opponent is creating more per defensive action than usual."""
    a = require_positive("opp_xg_last", opp_xg_last, strict=False) / require_positive("opp_xg_baseline", opp_xg_baseline)
    b = require_positive("def_actions_last", def_actions_last) / require_positive("def_actions_baseline", def_actions_baseline)
    return max(-1.0, a / b - 1.0)


def momentum_reversal(momentum: ArrayLike, *, threshold: float = 0.0) -> NDArray:
    """Indices t where the momentum series changes sign with |Δ| > threshold (sign(m_t) ≠ sign(m_{t−1}))."""
    m = as_vector(momentum, "momentum")
    th = require_positive("threshold", threshold, strict=False)
    if m.size < 2:
        raise ScienceBatch3Error("need >= 2 points")
    s = np.sign(m)
    idx = np.where((s[1:] * s[:-1] < 0) & (np.abs(np.diff(m)) > th))[0] + 1
    return idx


def pressure_asymmetry(home_pressure: float, away_pressure: float) -> float:
    """(P_H − P_A)/(P_H + P_A) ∈ [−1, 1]; 0 when both are zero."""
    a = require_positive("home_pressure", home_pressure, strict=False)
    b = require_positive("away_pressure", away_pressure, strict=False)
    return 0.0 if a + b == 0 else (a - b) / (a + b)


def counterattack_vulnerability(features: ArrayLike, coefs: ArrayLike, intercept: float = 0.0) -> float:
    """σ(b + wᵀx) with caller-supplied coefficients (e.g. defensive-line height, players committed
    forward, transition speed). INTERPRETATION_ONLY score, not a calibrated probability."""
    x, w = as_vector(features, "features"), as_vector(coefs, "coefs")
    if x.size != w.size:
        raise ScienceBatch3Error("features and coefs must align")
    return float(sigmoid(float(intercept) + float(w @ x)))


def sustained_dominance(diff_series: ArrayLike, window: int, *, kappa: float = 1.0) -> NDArray:
    """Rolling lower-confidence dominance: mean − κ·sd/√w of the last `window` differences
    (home − away); > 0 indicates dominance sustained beyond noise."""
    d = as_vector(diff_series, "diff_series")
    w = require_int("window", window, 2)
    if d.size < w:
        raise ScienceBatch3Error("series shorter than window")
    k = require_positive("kappa", kappa, strict=False)
    win = np.lib.stride_tricks.sliding_window_view(d, w)
    return win.mean(axis=1) - k * win.std(axis=1, ddof=1) / math.sqrt(w)


def sterile_possession_detector(possession_share: float, threat_per_possession: float, baseline_threat: float, *,
                                share_threshold: float = 0.6, ratio_threshold: float = 0.5) -> dict[str, Any]:
    """PROPRIETARY_LAB_METHOD: possession is 'sterile' if share > s* and threat-per-possession
    is below r*·baseline. Score = share·(1 − min(1, ratio))."""
    s = float(possession_share)
    if not (0 <= s <= 1):
        raise ScienceBatch3Error("possession_share must lie in [0,1]")
    r = require_positive("threat_per_possession", threat_per_possession, strict=False) / require_positive("baseline_threat", baseline_threat)
    return {"ratio": r, "score": s * (1 - min(1.0, r)), "sterile": bool(s > share_threshold and r < ratio_threshold)}


def shot_quality_acceleration(shot_times: ArrayLike, shot_xg: ArrayLike) -> float:
    """PROPRIETARY_LAB_METHOD: OLS slope of xG per shot against shot time (xG/shot per minute)."""
    t, x = as_vector(shot_times, "shot_times"), as_vector(shot_xg, "shot_xg")
    if t.size != x.size or t.size < 2 or np.ptp(t) == 0 or np.any((x < 0) | (x > 1)):
        raise ScienceBatch3Error("need >= 2 shots at distinct times with xG in [0,1]")
    tc = t - t.mean()
    return float(tc @ (x - x.mean()) / (tc @ tc))


# --------------------------------------------------------------------------- I89 / I92
def multi_window_consensus(indicators: ArrayLike, weights: ArrayLike) -> dict[str, float]:
    """Σ α_k I_k with α on the simplex, plus sign agreement (share of windows agreeing with the consensus sign)."""
    I, a = as_vector(indicators, "indicators"), as_vector(weights, "weights")
    if I.size != a.size or np.any(a < 0) or abs(a.sum() - 1) > 1e-9:
        raise ScienceBatch3Error("weights must be a simplex aligned with indicators")
    c = float(a @ I)
    return {"consensus": c, "agreement": float(np.mean(np.sign(I) == np.sign(c)))}


def disciplinary_escalation(card_times: ArrayLike, card_weights: ArrayLike | None, now: float, *, tau: float = 15.0) -> float:
    """Decayed card load Σ w_i e^{−(now−t_i)/τ} (e.g. yellow = 1, red = 2.5)."""
    return time_decay_pressure(card_times, card_weights, now, tau=tau)


# --------------------------------------------------------------------------- I93-I97 (market microstructure, LAB)
def liquidity_stress_index(spreads: ArrayLike, depths: ArrayLike, *, min_history: int = 5) -> NDArray:
    """PROPRIETARY_LAB_METHOD: z(spread) − z(depth) with expanding past-only means/sds
    (no look-ahead); NaN until `min_history` past points exist."""
    s, d = as_vector(spreads, "spreads"), as_vector(depths, "depths")
    if s.size != d.size or np.any(d <= 0) or np.any(s < 0):
        raise ScienceBatch3Error("aligned spreads >= 0 and depths > 0 required")
    mh = require_int("min_history", min_history, 2)
    out = np.full(s.size, np.nan)
    for t in range(mh, s.size):
        zs = [(v[t] - v[:t].mean()) / v[:t].std(ddof=1) if v[:t].std(ddof=1) > 0 else 0.0 for v in (s, d)]
        out[t] = zs[0] - zs[1]
    return out


def order_book_instability(bid_volume: ArrayLike, ask_volume: ArrayLike) -> NDArray:
    """PROPRIETARY_LAB_METHOD: order-book imbalance (V_b − V_a)/(V_b + V_a) per snapshot."""
    b, a = as_vector(bid_volume, "bid_volume"), as_vector(ask_volume, "ask_volume")
    if b.size != a.size or np.any(b < 0) or np.any(a < 0) or np.any(a + b == 0):
        raise ScienceBatch3Error("aligned non-negative volumes with positive totals required")
    return (b - a) / (b + a)


def market_repricing_lag(event_series: ArrayLike, price_changes: ArrayLike, max_lag: int) -> dict[str, Any]:
    """PROPRIETARY_LAB_METHOD: lag L ∈ [0, max_lag] maximising |corr(e_t, Δp_{t+L})|."""
    e, p = as_vector(event_series, "event_series"), as_vector(price_changes, "price_changes")
    L = require_int("max_lag", max_lag, 0)
    if e.size != p.size or e.size < L + 3:
        raise ScienceBatch3Error("aligned series longer than max_lag + 2 required")
    cors = []
    for k in range(L + 1):
        x, y = e[: e.size - k], p[k:]
        cors.append(0.0 if x.std() == 0 or y.std() == 0 else float(np.corrcoef(x, y)[0, 1]))
    c = np.array(cors)
    return {"lag": int(np.argmax(np.abs(c))), "correlations": c}


def event_impact_score(prices: ArrayLike, event_index: int, *, pre: int = 10) -> float:
    """PROPRIETARY_LAB_METHOD: (p_{e+1} − p_e)/σ(Δp over the `pre` changes before the event)."""
    p = as_vector(prices, "prices")
    i = require_int("event_index", event_index, 0)
    n = require_int("pre", pre, 2)
    if i < n or i + 1 >= p.size:
        raise ScienceBatch3Error("not enough history before or price after the event")
    sd = np.diff(p[i - n : i + 1]).std(ddof=1)
    if sd == 0:
        raise ScienceBatch3Error("zero pre-event volatility")
    return float((p[i + 1] - p[i]) / sd)


def live_prediction_reliability(probs: ArrayLike, outcomes: ArrayLike, *, n_bins: int = 10) -> dict[str, float]:
    """Reliability of binary live predictions: Brier score and equal-width ECE
    (Σ_b (n_b/N)|ȳ_b − p̄_b|)."""
    p, y = as_vector(probs, "probs"), as_vector(outcomes, "outcomes")
    if p.size != y.size or np.any((p < 0) | (p > 1)) or np.any((y != 0) & (y != 1)):
        raise ScienceBatch3Error("aligned probabilities and binary outcomes required")
    nb = require_int("n_bins", n_bins, 1)
    b = np.minimum((p * nb).astype(int), nb - 1)
    ece = sum(abs(y[b == k].mean() - p[b == k].mean()) * np.mean(b == k) for k in range(nb) if np.any(b == k))
    return {"brier": float(np.mean((p - y) ** 2)), "ece": float(ece), "n": int(p.size)}
