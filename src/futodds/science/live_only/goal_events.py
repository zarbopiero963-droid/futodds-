"""LIVE_ONLY goal-event probabilities from an explicit in-play state (Batch 3D).

Slots 69, 78-86, 210-212, 217, 218, 271, I86, I87, I90, I91. Goals of each team
follow independent (inhomogeneous) Poisson processes with the linear profile in
_common.cum_intensity. Pure mathematics: no feed, no pipeline wiring.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy import stats

from futodds.science.b3_common import ScienceBatch3Error, as_vector, require_int, require_positive
from futodds.science.live_only._common import MATCH_MINUTES, check_minute, cum_intensity

LIVE_ONLY = True


# --------------------------------------------------------------------------- 69
def bayesian_live_update(prior: ArrayLike, likelihoods: ArrayLike) -> dict[str, NDArray]:
    """Bayes' rule over discrete hypotheses: P(H|E) = P(E|H)P(H)/Σ_H' P(E|H')P(H').
    likelihoods may be a vector (one event) or a matrix (events × hypotheses, applied sequentially)."""
    p = as_vector(prior, "prior")
    if np.any(p < 0) or abs(p.sum() - 1) > 1e-9:
        raise ScienceBatch3Error("prior must be a probability vector")
    L = np.atleast_2d(np.asarray(likelihoods, float))
    if L.shape[1] != p.size or np.any(L < 0) or not np.all(np.isfinite(L)):
        raise ScienceBatch3Error("likelihoods must be non-negative with one column per hypothesis")
    path, log_ev = [p], 0.0
    for row in L:
        un = path[-1] * row
        z = un.sum()
        if z <= 0:
            raise ScienceBatch3Error("evidence has zero probability under every hypothesis")
        log_ev += math.log(z)
        path.append(un / z)
    return {"posterior": path[-1], "path": np.array(path), "log_evidence": log_ev}


# --------------------------------------------------------------------------- 78
def time_to_next_goal(lam_home: float, lam_away: float, minute: float, *, kappa: float = 0.0, grid: int = 2000) -> dict[str, float]:
    """Next-goal time T after `minute`: S(u) = exp(−Λ(minute, minute+u)); returns P(no further goal),
    E[min(T, remaining)] = ∫_0^{rem} S(u) du (trapezoid on `grid` points) and the median if it exists."""
    m = check_minute(minute)
    lam = require_positive("lam_home", lam_home, strict=False) + require_positive("lam_away", lam_away, strict=False)
    rem = MATCH_MINUTES - m
    u = np.linspace(0.0, rem, require_int("grid", grid, 10))
    S = np.array([math.exp(-cum_intensity(lam, m, m + v, kappa)) for v in u])
    p_none = float(S[-1])
    med = float("nan")
    if p_none < 0.5:
        med = float(np.interp(0.5, S[::-1], u[::-1]))
    return {"p_no_further_goal": p_none, "expected_truncated_minutes": float(np.trapezoid(S, u)), "median_minutes": med}


# --------------------------------------------------------------------------- 79 / 80
def _next_goal(lh: float, la: float, minute: float, kappa: float) -> tuple[float, float, float]:
    m = check_minute(minute)
    lh = require_positive("lam_home", lh, strict=False)
    la = require_positive("lam_away", la, strict=False)
    tot = lh + la
    if tot == 0:
        return 0.0, 0.0, 1.0
    p_any = -math.expm1(-cum_intensity(tot, m, MATCH_MINUTES, kappa))
    return lh / tot * p_any, la / tot * p_any, 1 - p_any  # common profile ⇒ constant hazard ratio


def next_goal_home_probability(lam_home: float, lam_away: float, minute: float, *, kappa: float = 0.0) -> float:
    """P(home scores the next goal before FT) = λH/(λH+λA)·(1 − e^{−Λ_rem}) (proportional hazards)."""
    return _next_goal(lam_home, lam_away, minute, kappa)[0]


def next_goal_away_probability(lam_home: float, lam_away: float, minute: float, *, kappa: float = 0.0) -> float:
    """P(away scores the next goal before FT) = λA/(λH+λA)·(1 − e^{−Λ_rem})."""
    return _next_goal(lam_home, lam_away, minute, kappa)[1]


# --------------------------------------------------------------------------- 81
def no_more_goals_probability(lam_home: float, lam_away: float, minute: float, *, kappa: float = 0.0) -> float:
    """P(no further goals) = exp(−∫_minute^90 (λH+λA)(t) dt)."""
    m = check_minute(minute)
    tot = require_positive("lam_home", lam_home, strict=False) + require_positive("lam_away", lam_away, strict=False)
    return math.exp(-cum_intensity(tot, m, MATCH_MINUTES, kappa))


# --------------------------------------------------------------------------- 82-86, 212
def goal_in_next_x_minutes(lam_home: float, lam_away: float, minute: float, x: float, *, kappa: float = 0.0) -> float:
    """P(≥1 goal in [minute, min(minute+x, 90)]) = 1 − exp(−Λ)."""
    m = check_minute(minute)
    xx = require_positive("x", x)
    tot = require_positive("lam_home", lam_home, strict=False) + require_positive("lam_away", lam_away, strict=False)
    return -math.expm1(-cum_intensity(tot, m, min(m + xx, MATCH_MINUTES), kappa))


def goal_next_5_minutes(lam_home: float, lam_away: float, minute: float, *, kappa: float = 0.0) -> float:
    """Slot 82: goal_in_next_x_minutes with x = 5."""
    return goal_in_next_x_minutes(lam_home, lam_away, minute, 5.0, kappa=kappa)


def goal_next_10_minutes(lam_home: float, lam_away: float, minute: float, *, kappa: float = 0.0) -> float:
    """Slot 83: x = 10."""
    return goal_in_next_x_minutes(lam_home, lam_away, minute, 10.0, kappa=kappa)


def goal_next_15_minutes(lam_home: float, lam_away: float, minute: float, *, kappa: float = 0.0) -> float:
    """Slot 84: x = 15."""
    return goal_in_next_x_minutes(lam_home, lam_away, minute, 15.0, kappa=kappa)


def goal_before_half_time(lam_home: float, lam_away: float, minute: float, *, kappa: float = 0.0) -> float:
    """Slot 85: P(≥1 goal in [minute, 45]); 0 once minute ≥ 45."""
    m = check_minute(minute)
    if m >= 45:
        return 0.0
    return goal_in_next_x_minutes(lam_home, lam_away, m, 45.0 - m, kappa=kappa)


def goal_before_full_time(lam_home: float, lam_away: float, minute: float, *, kappa: float = 0.0) -> float:
    """Slot 86: P(≥1 goal in [minute, 90]) = 1 − P(no more goals)."""
    return 1.0 - no_more_goals_probability(lam_home, lam_away, minute, kappa=kappa)


# --------------------------------------------------------------------------- 210 / 211
def next_goal_market_engine(lam_home: float, lam_away: float, minute: float, *, kappa: float = 0.0, margin: float = 0.0) -> dict[str, Any]:
    """Three-way next-goal market (home / away / no goal): fair probabilities and odds
    with an optional proportional margin."""
    ph, pa, pn = _next_goal(lam_home, lam_away, minute, kappa)
    p = np.array([ph, pa, pn])
    mg = require_positive("margin", margin, strict=False)
    with np.errstate(divide="ignore"):
        odds = np.where(p > 0, 1 / (p * (1 + mg)), np.inf)
    return {"probs": p, "decimal_odds": odds, "labels": np.array(["home", "away", "none"])}


def no_more_goals_market(score_home: int, score_away: int, lam_home: float, lam_away: float, minute: float, *,
                         kappa: float = 0.0) -> dict[str, Any]:
    """'No more goals' market: P(final score = current score) and its complement, with fair odds."""
    sh, sa = require_int("score_home", score_home, 0), require_int("score_away", score_away, 0)
    p = no_more_goals_probability(lam_home, lam_away, minute, kappa=kappa)
    return {"final_score_if_no_goal": (sh, sa), "p_no_more": p, "p_more": 1 - p,
            "fair_no_more": 1 / p if p > 0 else math.inf, "fair_more": 1 / (1 - p) if p < 1 else math.inf}


# --------------------------------------------------------------------------- 217 / 218
def _state_rates(score_home: int, score_away: int, lam_home: float, lam_away: float, lead_factor: float, trail_factor: float):
    sh, sa = require_int("score_home", score_home, 0), require_int("score_away", score_away, 0)
    lf, tf = require_positive("lead_factor", lead_factor), require_positive("trail_factor", trail_factor)
    lh, la = require_positive("lam_home", lam_home, strict=False), require_positive("lam_away", lam_away, strict=False)
    if sh > sa:
        return lh * lf, la * tf
    if sh < sa:
        return lh * tf, la * lf
    return lh, la


def next_goal_home_given_state(score_home: int, score_away: int, lam_home: float, lam_away: float, minute: float, *,
                               lead_factor: float = 0.9, trail_factor: float = 1.15, kappa: float = 0.0) -> float:
    """P(next goal home | score state, minute): score-state multipliers on the rates (leading team
    × lead_factor, trailing × trail_factor; Dixon & Robinson 1998), then the next-goal formula."""
    lh, la = _state_rates(score_home, score_away, lam_home, lam_away, lead_factor, trail_factor)
    return _next_goal(lh, la, minute, kappa)[0]


def no_more_goals_given_state(score_home: int, score_away: int, lam_home: float, lam_away: float, minute: float, *,
                              lead_factor: float = 0.9, trail_factor: float = 1.15, kappa: float = 0.0) -> float:
    """P(no more goals | score state, minute) with the same score-state multipliers (state held until
    the next goal, which ends the event)."""
    lh, la = _state_rates(score_home, score_away, lam_home, lam_away, lead_factor, trail_factor)
    return no_more_goals_probability(lh, la, minute, kappa=kappa)


# --------------------------------------------------------------------------- 271
def kaplan_meier(times: ArrayLike, events: ArrayLike) -> dict[str, NDArray]:
    """Kaplan–Meier survival estimate (Kaplan & Meier 1958) at the distinct event times."""
    t, e = as_vector(times, "times"), as_vector(events, "events")
    if t.size != e.size or np.any((e != 0) & (e != 1)) or np.any(t < 0):
        raise ScienceBatch3Error("times >= 0 and binary events of equal length required")
    ut = np.unique(t[e == 1])
    S, s = [], 1.0
    for u in ut:
        n_risk = np.sum(t >= u)
        d = np.sum((t == u) & (e == 1))
        s *= 1 - d / n_risk
        S.append(s)
    return {"times": ut, "survival": np.array(S)}


def time_to_event_calibration(pred_prob_by_horizon: ArrayLike, times: ArrayLike, events: ArrayLike, horizon: float, *,
                              n_bins: int = 5) -> dict[str, Any]:
    """Calibration of predicted P(event by horizon) under right censoring: predictions are
    binned (quantiles) and compared with 1 − KM(horizon) inside each bin; reports the
    count-weighted absolute calibration error."""
    p = as_vector(pred_prob_by_horizon, "pred_prob_by_horizon")
    t, e = as_vector(times, "times"), as_vector(events, "events")
    if not (p.size == t.size == e.size) or np.any((p < 0) | (p > 1)):
        raise ScienceBatch3Error("aligned predictions in [0,1], times and events required")
    h = require_positive("horizon", horizon)
    nb = require_int("n_bins", n_bins, 1)
    edges = np.quantile(p, np.linspace(0, 1, nb + 1))
    idx = np.clip(np.searchsorted(edges[1:-1], p, side="right"), 0, nb - 1)
    rows = []
    for b in range(nb):
        m = idx == b
        if not m.any():
            continue
        km = kaplan_meier(t[m], e[m])
        s_h = float(km["survival"][km["times"] <= h][-1]) if np.any(km["times"] <= h) else 1.0
        rows.append((float(p[m].mean()), 1 - s_h, int(m.sum())))
    arr = np.array(rows)
    err = float(np.sum(arr[:, 2] * np.abs(arr[:, 0] - arr[:, 1])) / arr[:, 2].sum())
    return {"bins": arr, "calibration_error": err}


# --------------------------------------------------------------------------- I86 / I87 / I90 / I91
def remaining_goal_entropy(lam_home: float, lam_away: float, minute: float, *, kappa: float = 0.0, max_goals: int = 15) -> float:
    """Shannon entropy (nats) of the joint distribution of remaining (home, away) goals."""
    m = check_minute(minute)
    mh = cum_intensity(require_positive("lam_home", lam_home, strict=False), m, MATCH_MINUTES, kappa)
    ma = cum_intensity(require_positive("lam_away", lam_away, strict=False), m, MATCH_MINUTES, kappa)
    k = np.arange(require_int("max_goals", max_goals, 2) + 1)
    P = np.outer(stats.poisson.pmf(k, mh), stats.poisson.pmf(k, ma))
    P = P / P.sum()
    q = P[P > 0]
    return float(-(q * np.log(q)).sum())


def scoreline_transition_risk(lam_home: float, lam_away: float, t0: float, t1: float, *, kappa: float = 0.0) -> dict[str, float]:
    """P(the scoreline changes in [t0, t1]) = 1 − exp(−∫(λH+λA)); split by first scorer."""
    a, b = check_minute(t0, "t0"), check_minute(t1, "t1")
    lh, la = require_positive("lam_home", lam_home, strict=False), require_positive("lam_away", lam_away, strict=False)
    if lh + la == 0:
        return {"p_change": 0.0, "p_home_first": 0.0, "p_away_first": 0.0}
    p = -math.expm1(-cum_intensity(lh + la, a, b, kappa))
    return {"p_change": p, "p_home_first": p * lh / (lh + la), "p_away_first": p * la / (lh + la)}


def goal_chain_probability(lam_home: float, lam_away: float, minute: float, window: float, k: int, *, kappa: float = 0.0) -> float:
    """P(at least k goals in the next `window` minutes) = Poisson tail of the window intensity."""
    m = check_minute(minute)
    tot = require_positive("lam_home", lam_home, strict=False) + require_positive("lam_away", lam_away, strict=False)
    lam = cum_intensity(tot, m, min(m + require_positive("window", window), MATCH_MINUTES), kappa)
    return float(stats.poisson.sf(require_int("k", k) - 1, lam))


def corner_burst_probability(corner_rate_per90: float, window: float, k: int, *, excitation: float = 0.0) -> float:
    """P(≥k corners in a window): Poisson(r·w/90) when excitation = 0; with excitation η ∈ [0,1)
    corners cluster as a geometric (Pólya–Aeppli) compound Poisson with the same mean:
    clusters ~ Poi(r w (1−η)/90), cluster size ~ Geometric(1−η)."""
    r = require_positive("corner_rate_per90", corner_rate_per90, strict=False)
    w = require_positive("window", window)
    kk = require_int("k", k)
    eta = float(excitation)
    if not (0 <= eta < 1):
        raise ScienceBatch3Error("excitation must lie in [0, 1)")
    mean = r * w / MATCH_MINUTES
    if eta == 0:
        return float(stats.poisson.sf(kk - 1, mean))
    lam_c = mean * (1 - eta)
    # P(N = n) for n < k by convolution over the number of clusters
    pmf = np.zeros(kk)
    pmf[0] = math.exp(-lam_c)
    size = np.array([0.0] + [(1 - eta) * eta ** (j - 1) for j in range(1, kk)])
    conv = np.zeros(kk); conv[0] = 1.0
    for c in range(1, kk):
        conv = np.convolve(conv, size)[:kk]
        pmf += stats.poisson.pmf(c, lam_c) * conv
    return float(max(0.0, 1 - pmf.sum()))
