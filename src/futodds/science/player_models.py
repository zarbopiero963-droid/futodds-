"""Batch 3 player / lineup laboratory (slots 117-127) and GP team strength (45).

DATA GAP: the historical CSVs available to FUTODDS contain no player,
lineup, minutes, suspension or passing-network data. These routines are
pure mathematics on caller-supplied player tables; they cannot be
REAL_DATA_TESTED until such data exists. Nothing here is attributed to
Futodds. PRE-MATCH use requires lineups known before kickoff.
"""

from __future__ import annotations

import math
from typing import Any, Mapping, Sequence

import numpy as np
from numpy.typing import ArrayLike, NDArray

from futodds.science.b3_common import (
    ScienceBatch3Error,
    as_matrix,
    as_vector,
    require_int,
    require_positive,
    require_probability,
)


# --------------------------------------------------------------------------- 45
def rbf_kernel(t1: ArrayLike, t2: ArrayLike, *, variance: float, length_scale: float) -> NDArray[np.floating]:
    a, b = as_vector(t1, "t1"), as_vector(t2, "t2")
    require_positive("variance", variance)
    require_positive("length_scale", length_scale)
    return variance * np.exp(-0.5 * ((a[:, None] - b[None, :]) / length_scale) ** 2)


def gaussian_process_team_strength(times: ArrayLike, ratings: ArrayLike, query_times: ArrayLike, *, variance: float = 0.25,
                                   length_scale: float = 60.0, noise: float = 0.5, prior_mean: float = 0.0) -> dict[str, Any]:
    """GP regression posterior of a latent team strength f(t) observed with
    Gaussian noise (Rasmussen & Williams 2006, Alg. 2.1):
    μ* = m + K*ᵀ(K+σ²I)⁻¹(y−m), Σ* = K** − K*ᵀ(K+σ²I)⁻¹K*.
    Query times earlier than the last observation are allowed only for
    smoothing audits; PRE-MATCH use must pass observations strictly before kickoff."""
    t, y, q = as_vector(times, "times"), as_vector(ratings, "ratings"), as_vector(query_times, "query_times")
    if t.size != y.size:
        raise ScienceBatch3Error("times and ratings length mismatch")
    m = float(prior_mean)
    if not math.isfinite(m):
        raise ScienceBatch3Error("prior_mean must be finite")
    sigma = require_positive("noise", noise)
    s2 = sigma * sigma
    if not math.isfinite(s2) or s2 == 0:
        raise ScienceBatch3Error("noise variance must be positive and representable")
    K = rbf_kernel(t, t, variance=variance, length_scale=length_scale) + s2 * np.eye(t.size)
    Ks = rbf_kernel(t, q, variance=variance, length_scale=length_scale)
    Kss = rbf_kernel(q, q, variance=variance, length_scale=length_scale)
    with np.errstate(over="ignore", invalid="ignore"):
        residual = y - m
        if not np.all(np.isfinite(K)) or not np.all(np.isfinite(residual)):
            raise ScienceBatch3Error("Gaussian process inputs exceed representable range")
        try:
            L = np.linalg.cholesky(K)
            alpha = np.linalg.solve(L.T, np.linalg.solve(L, residual))
            V = np.linalg.solve(L, Ks)
        except np.linalg.LinAlgError as exc:
            raise ScienceBatch3Error("Gaussian process covariance could not be factored") from exc
        mu = m + Ks.T @ alpha
        cov = Kss - V.T @ V
        lml = -0.5 * residual @ alpha - np.sum(np.log(np.diag(L))) - 0.5 * t.size * math.log(2 * math.pi)
    if not np.all(np.isfinite(mu)) or not np.all(np.isfinite(cov)) or not math.isfinite(lml):
        raise ScienceBatch3Error("Gaussian process posterior is not finite")
    return {"mean": mu, "std": np.sqrt(np.clip(np.diag(cov), 0, None)), "cov": cov, "log_marginal_likelihood": float(lml)}


# --------------------------------------------------------------------------- 118
def lineup_strength(ratings: ArrayLike, expected_minutes: ArrayLike, *, full_minutes: float = 90.0) -> float:
    """Minutes-weighted lineup strength S = Σ r_i·m_i / Σ m_i over the
    selected players (Σ m_i is 11·90 for a full XI without substitutions)."""
    r, m = as_vector(ratings, "ratings"), as_vector(expected_minutes, "expected_minutes")
    if r.size != m.size or np.any(m < 0) or np.any(m > full_minutes) or m.sum() <= 0:
        raise ScienceBatch3Error("minutes must be in [0, full_minutes] with positive sum, same length as ratings")
    return float(r @ m / m.sum())


# --------------------------------------------------------------------------- 123
def missing_player_impact(ratings: ArrayLike, minutes_share: ArrayLike, missing: Sequence[int], replacement_ratings: ArrayLike,
                          *, elasticity: float = 1.0) -> dict[str, float]:
    """Strength change when players are replaced:
    ΔS = Σ_{i∈missing} s_i (r'_i − r_i), λ multiplier = exp(elasticity·ΔS)."""
    r, s = as_vector(ratings, "ratings"), as_vector(minutes_share, "minutes_share")
    rep = as_vector(replacement_ratings, "replacement_ratings")
    miss = list(missing)
    if r.size != s.size or len(miss) != rep.size or any(i < 0 or i >= r.size for i in miss):
        raise ScienceBatch3Error("inconsistent player arrays")
    if np.any(s < 0) or abs(s.sum() - 1) > 1e-9:
        raise ScienceBatch3Error("minutes_share must be non-negative and sum to 1")
    d = float(sum(s[i] * (rep[k] - r[i]) for k, i in enumerate(miss)))
    return {"delta_strength": d, "lambda_multiplier": math.exp(elasticity * d)}


# --------------------------------------------------------------------------- 117
def suspension_impact(ratings: ArrayLike, minutes_share: ArrayLike, suspension_prob: ArrayLike, replacement_ratings: ArrayLike,
                      *, elasticity: float = 1.0) -> dict[str, float]:
    """Expected strength change under independent suspension/absence
    probabilities q_i: E[ΔS] = Σ q_i s_i (r'_i − r_i)."""
    r, s = as_vector(ratings), as_vector(minutes_share)
    q, rep = as_vector(suspension_prob), as_vector(replacement_ratings)
    if not (r.size == s.size == q.size == rep.size):
        raise ScienceBatch3Error("arrays must share length")
    if np.any((q < 0) | (q > 1)):
        raise ScienceBatch3Error("suspension probabilities must lie in [0, 1]")
    d = float(np.sum(q * s * (rep - r)))
    return {"expected_delta_strength": d, "expected_lambda_multiplier": math.exp(elasticity * d)}


# --------------------------------------------------------------------------- 119
def lineup_sniper_expected_strength(ratings: ArrayLike, start_prob: ArrayLike, *, n_starters: int = 11) -> dict[str, float]:
    """Expected XI strength under lineup uncertainty with start probabilities
    p_i (Σ p_i = n_starters): E[S] = Σ p_i r_i / n_starters and its variance
    under independent Bernoulli selection, Var = Σ p_i(1−p_i) r_i² / n²."""
    r, p = as_vector(ratings), as_vector(start_prob)
    n = require_int("n_starters", n_starters)
    if r.size != p.size or np.any((p < 0) | (p > 1)):
        raise ScienceBatch3Error("start probabilities must be in [0, 1] and match ratings")
    if abs(p.sum() - n) > 1e-6:
        raise ScienceBatch3Error("start probabilities must sum to n_starters")
    return {"expected_strength": float(p @ r / n), "variance": float(np.sum(p * (1 - p) * r**2) / n**2)}


# --------------------------------------------------------------------------- 120
def expected_vs_official_lineup(ratings: ArrayLike, start_prob: ArrayLike, official_starters: Sequence[int], *,
                                n_starters: int = 11) -> dict[str, Any]:
    """Deviation of the official XI from the expected XI: ΔS = S_official − E[S],
    z = ΔS / sd, and the list of surprise starters/absentees (p<0.5 started /
    p≥0.5 benched). Usable only once the official lineup is published pre-kickoff."""
    r, p = as_vector(ratings), as_vector(start_prob)
    off = sorted(set(int(i) for i in official_starters))
    if len(off) != n_starters or any(i < 0 or i >= r.size for i in off):
        raise ScienceBatch3Error("official_starters must list n_starters valid indices")
    e = lineup_sniper_expected_strength(r, p, n_starters=n_starters)
    so = float(r[off].mean())
    d = so - e["expected_strength"]
    sd = math.sqrt(e["variance"])
    return {"official_strength": so, "expected_strength": e["expected_strength"], "delta": d,
            "z": d / sd if sd > 0 else float("nan"),
            "surprise_starters": [i for i in off if p[i] < 0.5],
            "surprise_absentees": [i for i in range(r.size) if p[i] >= 0.5 and i not in off]}


# --------------------------------------------------------------------------- 121
def player_xg_contribution(player_xg: ArrayLike, player_minutes: ArrayLike, team_xg: float, *, prior_minutes: float = 450.0,
                           prior_share: float | None = None) -> dict[str, NDArray]:
    """Per-90 xG rate and team xG share, with Bayesian shrinkage of the share
    toward the uniform 1/n (or ``prior_share``) using ``prior_minutes`` pseudo-minutes."""
    x, m = as_vector(player_xg), as_vector(player_minutes)
    if x.size != m.size or np.any(x < 0) or np.any(m < 0):
        raise ScienceBatch3Error("xG and minutes must be non-negative and same length")
    T = require_positive("team_xg", team_xg)
    per90 = np.where(m > 0, 90 * x / np.where(m > 0, m, 1), np.nan)
    share = x / T
    ps = 1.0 / x.size if prior_share is None else require_probability("prior_share", prior_share)
    w = m / (m + prior_minutes)
    return {"xg_per90": per90, "xg_share": share, "xg_share_shrunk": w * share + (1 - w) * ps}


# --------------------------------------------------------------------------- 122
def player_elo_contribution(team_elo_deltas: ArrayLike, on_pitch: ArrayLike, *, ridge: float = 1.0) -> NDArray[np.floating]:
    """Regularised adjusted plus-minus on Elo: solve min ||d − Xc||² + ridge·||c||²
    where d are per-match team Elo changes and X[m, i] is player i's share of
    minutes in match m (Rosenbaum-style APM with ridge, Sill 2010)."""
    d = as_vector(team_elo_deltas, "team_elo_deltas")
    X = as_matrix(on_pitch, "on_pitch")
    if X.shape[0] != d.size:
        raise ScienceBatch3Error("rows of on_pitch must match matches")
    lam = require_positive("ridge", ridge)
    return np.linalg.solve(X.T @ X + lam * np.eye(X.shape[1]), X.T @ d)


# --------------------------------------------------------------------------- 124
def player_pair_synergy(outcomes: ArrayLike, together: ArrayLike, player_a_only: ArrayLike, player_b_only: ArrayLike) -> dict[str, float]:
    """Two-way interaction (synergy) of a player pair from match outcomes
    (e.g. goal difference per 90) in four configurations:
    synergy = (ȳ_AB − ȳ_A) − (ȳ_B − ȳ_∅), the classical 2×2 interaction contrast."""
    y = as_vector(outcomes)
    m_ab, m_a, m_b = (np.asarray(v, bool) for v in (together, player_a_only, player_b_only))
    if not (m_ab.size == m_a.size == m_b.size == y.size):
        raise ScienceBatch3Error("masks must match outcomes")
    if np.any(m_ab & m_a) or np.any(m_ab & m_b) or np.any(m_a & m_b):
        raise ScienceBatch3Error("configurations must be disjoint")
    m_0 = ~(m_ab | m_a | m_b)
    groups = [m_ab, m_a, m_b, m_0]
    if any(g.sum() == 0 for g in groups):
        raise ScienceBatch3Error("each configuration needs at least one match")
    yab, ya, yb, y0 = (float(y[g].mean()) for g in groups)
    return {"synergy": (yab - ya) - (yb - y0), "mean_ab": yab, "mean_a": ya, "mean_b": yb, "mean_none": y0}


# --------------------------------------------------------------------------- 125
def network_synergy(adjacency: ArrayLike) -> dict[str, Any]:
    """Passing-network cohesion: algebraic connectivity λ₂ of the graph
    Laplacian L = D − W (Fiedler 1973) and eigenvector centrality of W."""
    W = as_matrix(adjacency, "adjacency")
    if W.shape[0] != W.shape[1] or np.any(W < 0):
        raise ScienceBatch3Error("adjacency must be square and non-negative")
    Ws = 0.5 * (W + W.T)
    np.fill_diagonal(Ws, 0)
    L = np.diag(Ws.sum(axis=1)) - Ws
    ev = np.linalg.eigvalsh(L)
    vals, vecs = np.linalg.eigh(Ws)
    c = np.abs(vecs[:, -1])
    return {"algebraic_connectivity": float(ev[1]) if ev.size > 1 else 0.0,
            "eigenvector_centrality": c / c.sum() if c.sum() > 0 else c}


# --------------------------------------------------------------------------- 126
def gcn_normalised_adjacency(adjacency: ArrayLike) -> NDArray[np.floating]:
    """Â = D̃^{-1/2}(A+I)D̃^{-1/2} (Kipf & Welling 2017)."""
    A = as_matrix(adjacency, "adjacency")
    if A.shape[0] != A.shape[1] or np.any(A < 0):
        raise ScienceBatch3Error("adjacency must be square and non-negative")
    At = A + np.eye(A.shape[0])
    dinv = 1.0 / np.sqrt(At.sum(axis=1))
    return At * dinv[:, None] * dinv[None, :]


def graph_convolution_forward(adjacency: ArrayLike, features: ArrayLike, weights: Sequence[ArrayLike]) -> NDArray[np.floating]:
    """Multi-layer GCN forward pass H^{l+1} = ReLU(Â H^l W^l) (last layer linear).
    Training of W is the caller's responsibility (not trained here)."""
    Ah = gcn_normalised_adjacency(adjacency)
    H = as_matrix(features, "features")
    if H.shape[0] != Ah.shape[0]:
        raise ScienceBatch3Error("features rows must match nodes")
    for li, W in enumerate(weights):
        H = Ah @ H @ as_matrix(W, f"weights[{li}]")
        if li < len(weights) - 1:
            H = np.maximum(H, 0)
    return H


# --------------------------------------------------------------------------- 127
def player_embeddings_ppmi_svd(cooccurrence: ArrayLike, dim: int) -> NDArray[np.floating]:
    """Player embeddings by truncated SVD of the positive PMI matrix of a
    player–context co-occurrence table (Levy & Goldberg 2014): E = U_d Σ_d^{1/2}."""
    C = as_matrix(cooccurrence, "cooccurrence")
    if np.any(C < 0) or C.sum() <= 0:
        raise ScienceBatch3Error("co-occurrence counts must be non-negative with positive total")
    d = require_int("dim", dim)
    if d > min(C.shape):
        raise ScienceBatch3Error("dim too large")
    total = C.sum()
    pr = C.sum(axis=1, keepdims=True) / total
    pc = C.sum(axis=0, keepdims=True) / total
    with np.errstate(divide="ignore", invalid="ignore"):
        pmi = np.log((C / total) / (pr * pc))
    ppmi = np.where(np.isfinite(pmi) & (pmi > 0), pmi, 0.0)
    U, S, _ = np.linalg.svd(ppmi, full_matrices=False)
    return U[:, :d] * np.sqrt(S[:d])[None, :]
