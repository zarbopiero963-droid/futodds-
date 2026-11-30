"""LIVE_ONLY state-space models from an explicit in-play state (Batch 3D).

Slots 88, 92, 97, 98, 102, 103, 105, 106, I74, I75, I85. Pure mathematics.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy import linalg, stats

from futodds.science.b3_common import ScienceBatch3Error, as_matrix, as_vector, require_int, require_positive
from futodds.science.live_only._common import MATCH_MINUTES, check_minute, cum_intensity

LIVE_ONLY = True


def _generator(Q: ArrayLike) -> NDArray:
    Q = as_matrix(Q, "Q")
    if Q.shape[0] != Q.shape[1]:
        raise ScienceBatch3Error("Q must be square")
    off = Q - np.diag(np.diag(Q))
    if np.any(off < 0) or not np.allclose(Q.sum(axis=1), 0, atol=1e-9):
        raise ScienceBatch3Error("Q must be a CTMC generator (off-diagonal >= 0, rows sum to 0)")
    return Q


def _distribution(p: ArrayLike, n: int) -> NDArray:
    p = as_vector(p, "pi0")
    if p.size != n or np.any(p < 0) or abs(p.sum() - 1) > 1e-9:
        raise ScienceBatch3Error("pi0 must be a probability vector matching Q")
    return p


# --------------------------------------------------------------------------- 88
def live_markov_model(score_home: int, score_away: int, minute: float, lam_home: float, lam_away: float, *,
                      kappa: float = 0.0, max_goals: int = 10) -> dict[str, Any]:
    """Final-score distribution from the current state: Markov property of the Poisson goal
    processes ⇒ final = current + independent Poisson(Λ_rem) increments. Returns the matrix of
    final scores (rows home) and 1X2 probabilities."""
    sh, sa = require_int("score_home", score_home, 0), require_int("score_away", score_away, 0)
    m = check_minute(minute)
    n = require_int("max_goals", max_goals, 1)
    mh = cum_intensity(lam_home, m, MATCH_MINUTES, kappa)
    ma = cum_intensity(lam_away, m, MATCH_MINUTES, kappa)
    k = np.arange(n + 1)
    R = np.outer(stats.poisson.pmf(k, mh), stats.poisson.pmf(k, ma))
    R /= R.sum()
    diff = (sh + k)[:, None] - (sa + k)[None, :]
    return {"remaining_matrix": R, "home_offset": sh, "away_offset": sa,
            "p_home": float(R[diff > 0].sum()), "p_draw": float(R[diff == 0].sum()), "p_away": float(R[diff < 0].sum())}


# --------------------------------------------------------------------------- 92 / 106
def pressure_state_model(Q: ArrayLike, pi0: ArrayLike, dt: float, goal_rates: ArrayLike) -> dict[str, Any]:
    """Hidden pressure states as a CTMC: π(t+Δ) = π0·exp(QΔ); expected goals over Δ is
    ∫_0^Δ π0 e^{Qs} r ds, computed exactly with the augmented-matrix (Van Loan 1978) exponential."""
    Q = _generator(Q)
    n = Q.shape[0]
    p0 = _distribution(pi0, n)
    d = require_positive("dt", dt)
    r = as_vector(goal_rates, "goal_rates")
    if r.size != n or np.any(r < 0):
        raise ScienceBatch3Error("goal_rates must be non-negative, one per state")
    A = np.zeros((n + 1, n + 1))
    A[:n, :n] = Q
    A[:n, n] = r
    E = linalg.expm(A * d)
    return {"pi": p0 @ E[:n, :n], "expected_goals": float(p0 @ E[:n, n])}


def live_momentum_model(Q: ArrayLike, pi0: ArrayLike, horizons: ArrayLike) -> dict[str, Any]:
    """Momentum-state CTMC: π(t) = π0·exp(Qt) at each horizon, plus the stationary distribution
    (left null vector of Q)."""
    Q = _generator(Q)
    p0 = _distribution(pi0, Q.shape[0])
    h = as_vector(horizons, "horizons")
    if np.any(h < 0):
        raise ScienceBatch3Error("horizons must be >= 0")
    paths = np.array([p0 @ linalg.expm(Q * t) for t in h])
    w, v = linalg.eig(Q.T)
    s = np.real(v[:, np.argmin(np.abs(w))])
    return {"pi_t": paths, "stationary": s / s.sum()}


# --------------------------------------------------------------------------- 97 / 98
def _dyn(lam0: float, beta: float, s: float, gamma: float, p: float, delta: float, x: float) -> float:
    l0 = require_positive("lambda0", lam0)
    vals = [float(v) for v in (beta, s, gamma, p, delta, x)]
    if not all(math.isfinite(v) for v in vals):
        raise ScienceBatch3Error("coefficients and covariates must be finite")
    z = vals[0] * vals[1] + vals[2] * vals[3] + vals[4] * vals[5]
    if z > 50:
        raise ScienceBatch3Error("linear predictor too large (exp overflow guard)")
    return l0 * math.exp(z)


def dynamic_lambda_home(lambda0: float, score_diff: float, pressure: float, red_card_diff: float, *,
                        beta: float = -0.1, gamma: float = 0.2, delta: float = -0.3) -> float:
    """λH(t) = λ0·exp(β·S + γ·P + δ·X), S = home−away score difference, P = home pressure,
    X = home−away red cards (log-linear intensity; Dixon & Robinson 1998 style)."""
    return _dyn(lambda0, beta, score_diff, gamma, pressure, delta, red_card_diff)


def dynamic_lambda_away(lambda0: float, score_diff: float, pressure: float, red_card_diff: float, *,
                        beta: float = -0.1, gamma: float = 0.2, delta: float = -0.3) -> float:
    """λA(t) = λ0·exp(β·S + γ·P + δ·X) with S, P, X measured from the away side."""
    return _dyn(lambda0, beta, score_diff, gamma, pressure, delta, red_card_diff)


# --------------------------------------------------------------------------- 102 / 103
def _absorbing(P: ArrayLike, n_absorbing: int) -> tuple[NDArray, NDArray]:
    P = as_matrix(P, "P")
    if P.shape[0] != P.shape[1] or np.any(P < 0) or not np.allclose(P.sum(axis=1), 1, atol=1e-9):
        raise ScienceBatch3Error("P must be a row-stochastic square matrix")
    a = require_int("n_absorbing", n_absorbing, 1)
    t = P.shape[0] - a
    if t < 1 or not np.allclose(P[t:, t:], np.eye(a)):
        raise ScienceBatch3Error("the last n_absorbing states must be absorbing")
    return P[:t, :t], P[:t, t:]


def possession_pressure_model(P: ArrayLike, n_absorbing: int) -> dict[str, NDArray]:
    """Absorbing Markov chain over possession/pressure states (Kemeny & Snell 1960): with
    fundamental matrix N = (I − T)^{-1}, absorption probabilities B = N·R and expected steps N·1.
    Absorbing states are outcomes such as goal / possession lost."""
    T, R = _absorbing(P, n_absorbing)
    I = np.eye(T.shape[0])
    try:
        N = np.linalg.solve(I - T, I)
    except np.linalg.LinAlgError as exc:
        raise ScienceBatch3Error("transient block is not transient") from exc
    return {"absorption": N @ R, "expected_steps": N.sum(axis=1), "fundamental": N}


def corner_pressure_model(P: ArrayLike, n_absorbing: int, steps: int) -> dict[str, NDArray]:
    """Finite-horizon absorption for corner sequences: probability of reaching each absorbing
    outcome within `steps` transitions = Σ_{k<steps} T^k R, plus the limit N·R."""
    T, R = _absorbing(P, n_absorbing)
    s = require_int("steps", steps, 1)
    acc, Tk = np.zeros_like(R), np.eye(T.shape[0])
    for _ in range(s):
        acc += Tk @ R
        Tk = Tk @ T
    return {"within_steps": acc, "limit": possession_pressure_model(P, n_absorbing)["absorption"]}


# --------------------------------------------------------------------------- 105
def substitution_impact_model(lam_team: float, minute: float, rating_out: ArrayLike, rating_in: ArrayLike, *,
                              elasticity: float = 0.05, kappa: float = 0.0) -> dict[str, float]:
    """PROPRIETARY_LAB_METHOD: substitutions scale the team's remaining intensity by
    exp(η·Σ(r_in − r_out)); returns the new per-90 rate and the change in expected remaining goals."""
    lam = require_positive("lam_team", lam_team, strict=False)
    m = check_minute(minute)
    ro, ri = as_vector(rating_out, "rating_out"), as_vector(rating_in, "rating_in")
    if ro.size != ri.size:
        raise ScienceBatch3Error("rating_out and rating_in must pair up")
    eta = float(elasticity)
    if not math.isfinite(eta):
        raise ScienceBatch3Error("elasticity must be finite")
    factor = math.exp(min(eta * float((ri - ro).sum()), 50.0))
    before = cum_intensity(lam, m, MATCH_MINUTES, kappa)
    return {"multiplier": factor, "lambda_after": lam * factor, "delta_expected_goals": before * (factor - 1)}


# --------------------------------------------------------------------------- I74 / I75 / I85
def match_regime_detector(observation: ArrayLike, means: ArrayLike, sds: ArrayLike, prior: ArrayLike) -> dict[str, Any]:
    """Posterior over K regimes for one observation vector with independent Gaussian emissions:
    P(k|x) ∝ π_k Π_j N(x_j; μ_kj, σ_kj). Returns the posterior and the MAP regime."""
    x = as_vector(observation, "observation")
    M, S = as_matrix(means, "means"), as_matrix(sds, "sds")
    pi = as_vector(prior, "prior")
    if M.shape != S.shape or M.shape[1] != x.size or pi.size != M.shape[0]:
        raise ScienceBatch3Error("shape mismatch between observation, means, sds and prior")
    if np.any(S <= 0) or np.any(pi < 0) or abs(pi.sum() - 1) > 1e-9:
        raise ScienceBatch3Error("sds must be > 0 and prior a probability vector")
    with np.errstate(divide="ignore"):
        ll = np.log(pi) + stats.norm.logpdf(x[None, :], M, S).sum(axis=1)
    post = np.exp(ll - ll.max())
    post /= post.sum()
    return {"posterior": post, "regime": int(np.argmax(post))}


def regime_transition_index(states: ArrayLike) -> float:
    """Fraction of consecutive steps whose regime label changes: (1/(T−1))Σ 1[s_t ≠ s_{t−1}]."""
    s = np.asarray(states).reshape(-1)
    if s.size < 2:
        raise ScienceBatch3Error("need at least two states")
    return float(np.mean(s[1:] != s[:-1]))


def bayesian_belief_shift(p_old: ArrayLike, p_new: ArrayLike) -> float:
    """KL(p_new ‖ p_old) = Σ p_new log(p_new/p_old) in nats; +inf if p_new puts mass where p_old has none."""
    a, b = as_vector(p_old, "p_old"), as_vector(p_new, "p_new")
    for v in (a, b):
        if np.any(v < 0) or abs(v.sum() - 1) > 1e-9:
            raise ScienceBatch3Error("inputs must be probability vectors")
    if a.size != b.size:
        raise ScienceBatch3Error("length mismatch")
    m = b > 0
    if np.any(a[m] == 0):
        return math.inf
    return float(np.sum(b[m] * np.log(b[m] / a[m])))
