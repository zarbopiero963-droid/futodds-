"""Batch 3C PRE-MATCH match-state models (slots 87, 89, 90, 91, 93, 99, 100, 104).

Markov / continuous-time Markov chain pricing of whole-match outcomes from
pre-match rates. No in-play feed is read: states evolve only inside the model.
Rates are per 90 minutes. Shots, possession and cards are absent from the
historical CSVs, so those parameters are DATA GAP inputs. Mathematical
verification only; no predictive certification.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy import integrate, linalg, stats

from futodds.science.b3_common import ScienceBatch3Error, as_matrix, as_vector, require_int, require_positive, require_probability


def _markets(M: NDArray) -> dict[str, float]:
    i, j = np.indices(M.shape)
    return {"home": float(M[i > j].sum()), "draw": float(M[i == j].sum()), "away": float(M[i < j].sum()),
            "over_2_5": float(M[i + j > 2].sum()), "btts": float(M[(i > 0) & (j > 0)].sum())}


# --------------------------------------------------------------------------- 87
def markov_chain_match_state(initial: ArrayLike, transition: ArrayLike, n_steps: int) -> dict[str, NDArray]:
    """Discrete-time chain p_{t+1} = p_t T; returns p_n, the full path and the stationary
    distribution (left eigenvector of T for eigenvalue 1)."""
    p = as_vector(initial, "initial")
    T = as_matrix(transition, "transition")
    if T.shape != (p.size, p.size) or np.any(T < 0) or not np.allclose(T.sum(1), 1, atol=1e-9):
        raise ScienceBatch3Error("transition must be square, row-stochastic and match initial")
    if np.any(p < 0) or abs(p.sum() - 1) > 1e-9:
        raise ScienceBatch3Error("initial must be a probability vector")
    path = [p]
    for _ in range(require_int("n_steps", n_steps, 0)):
        path.append(path[-1] @ T)
    vals, vecs = np.linalg.eig(T.T)
    v = np.real(vecs[:, np.argmin(np.abs(vals - 1))])
    return {"distribution": path[-1], "path": np.array(path), "stationary": v / v.sum()}


# --------------------------------------------------------------------------- 89
def _grid_generator(lh: float, la: float, G: int) -> NDArray:
    n = (G + 1) ** 2
    Q = np.zeros((n, n))
    idx = lambda h, a: h * (G + 1) + a  # noqa: E731
    for h in range(G + 1):
        for a in range(G + 1):
            s = idx(h, a)
            if h < G:
                Q[s, idx(h + 1, a)] = lh
            if a < G:
                Q[s, idx(h, a + 1)] = la
            Q[s, s] = -Q[s].sum()
    return Q


def score_state_ctmc(lambda_home: float, lambda_away: float, *, duration: float = 1.0, initial_score: tuple[int, int] = (0, 0),
                     max_goals: int = 10) -> dict[str, Any]:
    """Score process as a CTMC on the (home, away) grid with goal rates λH, λA:
    p(t) = p(0) exp(Q t) (Kolmogorov forward equation); duration in units of 90'.
    Mass reaching the truncation edge stays there (reported as edge_mass)."""
    lh, la = require_positive("lambda_home", lambda_home, strict=False), require_positive("lambda_away", lambda_away, strict=False)
    t = require_positive("duration", duration, strict=False)
    G = require_int("max_goals", max_goals, 2)
    h0, a0 = (int(v) for v in initial_score)
    if not (0 <= h0 < G and 0 <= a0 < G):
        raise ScienceBatch3Error("initial_score outside the grid")
    p0 = np.zeros((G + 1) ** 2)
    p0[h0 * (G + 1) + a0] = 1.0
    M = (p0 @ linalg.expm(_grid_generator(lh, la, G) * t)).reshape(G + 1, G + 1)
    edge = float(M[G, :].sum() + M[:, G].sum() - M[G, G])
    return {"score_matrix": M, "edge_mass": edge, **_markets(M)}


# --------------------------------------------------------------------------- 90
def red_card_state_model(lambda_home: float, lambda_away: float, red_rate_home: float, red_rate_away: float, *,
                         short_attack_factor: float = 0.75, opp_attack_factor: float = 1.35, max_goals: int = 8) -> dict[str, Any]:
    """CTMC on (home goals, away goals, card state ∈ {none, home red, away red}); at most one red card.
    After a red card to team X: X's rate × short_attack_factor, opponent × opp_attack_factor.
    Card rates per 90'. DATA GAP: factors and card rates are external inputs."""
    lh, la = require_positive("lambda_home", lambda_home, strict=False), require_positive("lambda_away", lambda_away, strict=False)
    rh, ra = require_positive("red_rate_home", red_rate_home, strict=False), require_positive("red_rate_away", red_rate_away, strict=False)
    fs, fo = require_positive("short_attack_factor", short_attack_factor, strict=False), \
        require_positive("opp_attack_factor", opp_attack_factor, strict=False)
    G = require_int("max_goals", max_goals, 2)
    S = (G + 1) ** 2
    rates = {0: (lh, la), 1: (lh * fs, la * fo), 2: (lh * fo, la * fs)}
    Q = np.zeros((3 * S, 3 * S))
    for c in range(3):
        Qc = _grid_generator(*rates[c], G)
        Q[c * S:(c + 1) * S, c * S:(c + 1) * S] = Qc
    for s in range(S):
        Q[s, S + s] += rh
        Q[s, 2 * S + s] += ra
        Q[s, s] -= rh + ra
    p0 = np.zeros(3 * S)
    p0[0] = 1.0
    p = p0 @ linalg.expm(Q)
    M = (p[:S] + p[S:2 * S] + p[2 * S:]).reshape(G + 1, G + 1)
    return {"score_matrix": M, "p_home_red": float(p[S:2 * S].sum()), "p_away_red": float(p[2 * S:].sum()), **_markets(M)}


# --------------------------------------------------------------------------- 91
def possession_state_model(switch_home_to_away: float, switch_away_to_home: float, goal_rate_home_in_possession: float,
                           goal_rate_away_in_possession: float, *, p_home_start: float = 0.5, duration: float = 1.0) -> dict[str, float]:
    """Two-state possession CTMC (switch rates a: H→A, b: A→H per 90'); goals occur at
    rate g_H only in home possession and g_A only in away possession. Expected occupation
    E[T_H] = π_H t + (p_H(0) − π_H)(1 − e^{−(a+b)t})/(a+b), π_H = b/(a+b); E[goals] = g·E[T].
    DATA GAP: no possession sequences in the CSVs."""
    a, b = require_positive("switch_home_to_away", switch_home_to_away), require_positive("switch_away_to_home", switch_away_to_home)
    gh, ga = require_positive("goal_rate_home_in_possession", goal_rate_home_in_possession, strict=False), \
        require_positive("goal_rate_away_in_possession", goal_rate_away_in_possession, strict=False)
    p0 = require_probability("p_home_start", p_home_start)
    t = require_positive("duration", duration, strict=False)
    pi = b / (a + b)
    occ_h = pi * t + (p0 - pi) * (-math.expm1(-(a + b) * t)) / (a + b)
    return {"expected_home_possession_time": occ_h, "expected_away_possession_time": t - occ_h, "stationary_home_share": pi,
            "expected_home_goals": gh * occ_h, "expected_away_goals": ga * (t - occ_h)}


# --------------------------------------------------------------------------- 93
def conditional_match_state(lam_home_1h: float, lam_away_1h: float, lam_home_2h: float, lam_away_2h: float, *,
                            max_goals: int = 10) -> dict[str, Any]:
    """Half-time state model with independent Poisson halves: joint HT/FT double-result
    market (3×3, rows HT H/D/A, columns FT H/D/A) and P(FT result | HT score)."""
    lams = [require_positive(n, v, strict=False) for n, v in
            (("lam_home_1h", lam_home_1h), ("lam_away_1h", lam_away_1h), ("lam_home_2h", lam_home_2h), ("lam_away_2h", lam_away_2h))]
    G = require_int("max_goals", max_goals, 2)
    k = np.arange(G + 1)
    p1 = np.outer(stats.poisson.pmf(k, lams[0]), stats.poisson.pmf(k, lams[1]))
    p2 = np.outer(stats.poisson.pmf(k, lams[2]), stats.poisson.pmf(k, lams[3]))
    # distribution of 2H goal difference
    d2 = {}
    for x in range(G + 1):
        for y in range(G + 1):
            d2[x - y] = d2.get(x - y, 0.0) + p2[x, y]
    res = lambda d: 0 if d > 0 else (1 if d == 0 else 2)  # noqa: E731
    htft = np.zeros((3, 3))
    cond = {}
    for h in range(G + 1):
        for a in range(G + 1):
            row = np.zeros(3)
            for dd, pr in d2.items():
                row[res(h - a + dd)] += pr
            htft[res(h - a)] += p1[h, a] * row
            if h <= 4 and a <= 4:
                cond[(h, a)] = row / row.sum()
    return {"ht_ft": htft / htft.sum(), "ft_given_ht": cond, "ht_score_matrix": p1}


# --------------------------------------------------------------------------- 99
def shot_intensity_model(shot_rate_home: float, shot_rate_away: float, conversion_home: float, conversion_away: float, *,
                         shot_dispersion: float = 0.0, max_goals: int = 10) -> dict[str, Any]:
    """Shots ~ Poisson(s) (or Gamma-mixed with dispersion α), each converted independently
    with probability c ⇒ goals ~ Poisson(s·c) (thinning) or NegBin(r = 1/α, mean s·c).
    DATA GAP: no shot counts in the CSVs."""
    sh, sa = require_positive("shot_rate_home", shot_rate_home, strict=False), require_positive("shot_rate_away", shot_rate_away, strict=False)
    ch, ca = require_probability("conversion_home", conversion_home), require_probability("conversion_away", conversion_away)
    al = require_positive("shot_dispersion", shot_dispersion, strict=False)
    G = require_int("max_goals", max_goals, 2)
    k = np.arange(G + 1)

    def pmf(m):
        if al == 0:
            return stats.poisson.pmf(k, m)
        r = 1 / al
        return stats.nbinom.pmf(k, r, r / (r + m))
    ph, pa = pmf(sh * ch), pmf(sa * ca)
    M = np.outer(ph, pa)
    M = M / M.sum()
    return {"expected_goals_home": sh * ch, "expected_goals_away": sa * ca, "score_matrix": M, **_markets(M)}


# --------------------------------------------------------------------------- 100
def shots_on_target_intensity(shot_rate: float, p_on_target: float, p_goal_given_on_target: float) -> dict[str, float]:
    """Marked thinning of Poisson shots: on-target ~ Poi(s·q), goals ~ Poi(s·q·g),
    saved-on-target ~ Poi(s·q·(1−g)) independent of goals; P(≥1 SoT) and P(≥1 goal).
    DATA GAP: no shot or SoT data in the CSVs."""
    s = require_positive("shot_rate", shot_rate, strict=False)
    q, g = require_probability("p_on_target", p_on_target), require_probability("p_goal_given_on_target", p_goal_given_on_target)
    return {"sot_rate": s * q, "goal_rate": s * q * g, "saved_rate": s * q * (1 - g), "p_at_least_one_sot": -math.expm1(-s * q),
            "p_at_least_one_goal": -math.expm1(-s * q * g)}


# --------------------------------------------------------------------------- 104
def card_impact_model(lambda_home: float, lambda_away: float, red_rate_home: float, red_rate_away: float, *,
                      short_attack_factor: float = 0.75, opp_attack_factor: float = 1.35, max_goals: int = 8) -> dict[str, Any]:
    """Pre-match card impact on markets: Δ = markets(red-card CTMC, slot 90) − markets(no-card
    baseline). DATA GAP: card rates/factors from external estimates."""
    with_cards = red_card_state_model(lambda_home, lambda_away, red_rate_home, red_rate_away,
                                      short_attack_factor=short_attack_factor, opp_attack_factor=opp_attack_factor, max_goals=max_goals)
    base = red_card_state_model(lambda_home, lambda_away, 0.0, 0.0, max_goals=max_goals)
    keys = ("home", "draw", "away", "over_2_5", "btts")
    return {"with_cards": {k: with_cards[k] for k in keys}, "baseline": {k: base[k] for k in keys},
            "delta": {k: with_cards[k] - base[k] for k in keys}}
