"""Batch 3B advanced analytical engines (AN03-AN09, AN12). PRE-MATCH only.

All inputs must be pre-kickoff information (or historical outcomes of
earlier matches). Not Futodds vendor formulas; not validated OOS.
"""

from __future__ import annotations

import itertools
import math
from typing import Any, Sequence

import numpy as np
from numpy.typing import ArrayLike, NDArray

from futodds.science.b3_common import ScienceBatch3Error, as_matrix, as_vector, require_int, require_positive
from futodds.science.distributions import dixon_coles_rho_bounds, score_matrix_from_lambdas


# --------------------------------------------------------------------------- AN03
def match_similarity_knn(history_features: ArrayLike, query: ArrayLike, k: int = 10, *, ridge: float = 1e-9) -> dict[str, NDArray]:
    """k nearest historical matches by Mahalanobis distance
    d(x,y)=√((x−y)ᵀ S⁻¹ (x−y)), S = covariance of the history (Mahalanobis 1936)."""
    H = as_matrix(history_features, "history_features")
    q = as_vector(query, "query")
    if q.size != H.shape[1] or H.shape[0] < 2:
        raise ScienceBatch3Error("query dimension must match history; need >= 2 rows")
    k = require_int("k", k)
    if k > H.shape[0]:
        raise ScienceBatch3Error("k exceeds the number of historical rows")
    require_positive("ridge", ridge, strict=False)
    S = np.atleast_2d(np.cov(H, rowvar=False)) + ridge * np.eye(H.shape[1])
    Si = np.linalg.inv(S)
    D = H - q
    d = np.sqrt(np.einsum("ij,jk,ik->i", D, Si, D))
    idx = np.argsort(d, kind="mergesort")[:k]
    return {"indices": idx, "distances": d[idx]}


# --------------------------------------------------------------------------- AN04
def _markets(M):
    g = np.arange(M.shape[0])
    H, A = np.meshgrid(g, g, indexing="ij")
    return {"home": float(M[H > A].sum()), "draw": float(M[H == A].sum()), "away": float(M[H < A].sum()),
            "over_2_5": float(M[H + A > 2].sum()), "btts": float(M[(H > 0) & (A > 0)].sum())}


def scenario_simulation(lambda_home: float, lambda_away: float, shocks_home: Sequence[float], shocks_away: Sequence[float], *,
                        model: str = "independent_poisson", rho: float = 0.0, max_goals: int = 12) -> list[dict[str, Any]]:
    """Deterministic scenario grid: market probabilities for λ_H·s_H, λ_A·s_A
    over all multiplicative shocks, conditional on the retained score grid."""
    require_positive("lambda_home", lambda_home)
    require_positive("lambda_away", lambda_away)
    if model not in {"independent_poisson", "dixon_coles"}:
        raise ScienceBatch3Error("model must be 'independent_poisson' or 'dixon_coles'")
    if len(shocks_home) == 0 or len(shocks_away) == 0:
        raise ScienceBatch3Error("shock lists must be non-empty")
    out = []
    for sh, sa in itertools.product(shocks_home, shocks_away):
        require_positive("shock", sh); require_positive("shock", sa)
        home = require_positive("shocked home rate", lambda_home * sh)
        away = require_positive("shocked away rate", lambda_away * sa)
        if model == "dixon_coles":
            lo, hi = dixon_coles_rho_bounds(home, away)
            if not math.isfinite(rho) or not lo <= rho <= hi:
                raise ScienceBatch3Error("rho is outside the admissible scenario interval")
        M, _ = score_matrix_from_lambdas(home, away, model=model, rho=rho, max_goals=max_goals)
        grid = np.asarray(M)
        mass = float(grid.sum())
        if not math.isfinite(mass) or mass <= 0 or np.any(grid < 0):
            raise ScienceBatch3Error("scenario score-grid mass must be finite and positive")
        out.append({"shock_home": sh, "shock_away": sa, **_markets(grid / mass)})
    return out


# --------------------------------------------------------------------------- AN05
def frequent_patterns(transactions: Sequence[Sequence[str]], *, min_support: float = 0.1, max_len: int = 3) -> dict[str, Any]:
    """Apriori frequent itemsets (Agrawal & Srikant 1994) and association rules
    A→B with support, confidence = s(A∪B)/s(A) and lift = conf/s(B)."""
    T = [frozenset(t) for t in transactions]
    if not T or not (0 < min_support <= 1):
        raise ScienceBatch3Error("need transactions and min_support in (0,1]")
    n = len(T)
    items = sorted({i for t in T for i in t})
    sup = {}
    level = [frozenset([i]) for i in items]
    for L in range(1, require_int("max_len", max_len) + 1):
        counts = {c: sum(1 for t in T if c <= t) / n for c in level}
        freq = {c: s for c, s in counts.items() if s >= min_support}
        sup.update(freq)
        keys = sorted(freq, key=sorted)
        level = list({a | b for a, b in itertools.combinations(keys, 2) if len(a | b) == L + 1
                      and all(frozenset(sub) in freq for sub in itertools.combinations(a | b, L))})
        if not level:
            break
    rules = []
    for iset, s in sup.items():
        if len(iset) < 2:
            continue
        for r in range(1, len(iset)):
            for A in itertools.combinations(sorted(iset), r):
                A = frozenset(A); B = iset - A
                conf = s / sup[A]
                rules.append({"antecedent": tuple(sorted(A)), "consequent": tuple(sorted(B)), "support": s,
                              "confidence": conf, "lift": conf / sup[B]})
    return {"itemsets": {tuple(sorted(k)): v for k, v in sup.items()}, "rules": sorted(rules, key=lambda r: -r["lift"])}


# --------------------------------------------------------------------------- AN06
def robust_anomaly_scores(x: ArrayLike, *, threshold: float = 3.5) -> dict[str, NDArray]:
    """Modified z-score M_i = 0.6745 (x_i − median)/MAD (Iglewicz & Hoaglin 1993);
    |M_i| > threshold flags an anomaly. MAD = 0 ⇒ scores undefined: fail closed."""
    v = as_vector(x)
    require_positive("threshold", threshold)
    med = np.median(v)
    mad = np.median(np.abs(v - med))
    if mad == 0:
        raise ScienceBatch3Error("MAD is zero: modified z-scores are undefined")
    z = 0.6745 * (v - med) / mad
    return {"modified_z": z, "anomaly": np.abs(z) > threshold, "median": float(med), "mad": float(mad)}


# --------------------------------------------------------------------------- AN07
def mutual_information_ranking(X: ArrayLike, y: ArrayLike, *, n_bins: int = 10, miller_madow: bool = True) -> dict[str, NDArray]:
    """Rank features by plug-in mutual information I(X_j; Y) on quantile bins,
    optional Miller–Madow bias correction (Paninski 2003)."""
    D = as_matrix(X)
    yy = np.asarray(y, int)
    if yy.size != D.shape[0]:
        raise ScienceBatch3Error("y length mismatch")
    nb = require_int("n_bins", n_bins, 2)
    mi = np.zeros(D.shape[1])
    for j in range(D.shape[1]):
        edges = np.unique(np.quantile(D[:, j], np.linspace(0, 1, nb + 1)[1:-1]))
        xb = np.searchsorted(edges, D[:, j], side="right")
        J = np.zeros((xb.max() + 1, yy.max() + 1))
        np.add.at(J, (xb, yy), 1)
        n = J.sum()
        P = J / n
        px, py = P.sum(1, keepdims=True), P.sum(0, keepdims=True)
        nz = P > 0
        v = float(np.sum(P[nz] * np.log(P[nz] / (px @ py)[nz])))
        if miller_madow:
            kx, ky, kxy = int((px > 0).sum()), int((py > 0).sum()), int(nz.sum())
            # MI = Hx + Hy − Hxy and Miller–Madow adds (k−1)/(2n) to each entropy
            v += (kx + ky - kxy - 1) / (2 * n)
        mi[j] = max(v, 0.0)  # MI ≥ 0; the bias correction can undershoot
    return {"mutual_information": mi, "ranking": np.argsort(-mi, kind="mergesort")}


# --------------------------------------------------------------------------- AN08
def calibration_slope_intercept(p: ArrayLike, y: ArrayLike, *, max_iter: int = 100) -> dict[str, float]:
    """Cox (1958) recalibration logistic regression logit P(y=1) = a + b·logit(p):
    perfect calibration ⇔ a = 0, b = 1. Newton–Raphson MLE."""
    pv = as_vector(p)
    yy = as_vector(y)
    if pv.size != yy.size or np.any((pv <= 0) | (pv >= 1)) or np.any((yy != 0) & (yy != 1)):
        raise ScienceBatch3Error("p must be in (0,1) and y binary, same length")
    L = np.log(pv / (1 - pv))
    Z = np.column_stack([np.ones(L.size), L])
    if yy.size < 3 or yy.min() == yy.max():
        raise ScienceBatch3Error("need at least 3 observations with both outcomes")
    th = np.array([0.0, 1.0])
    converged = False
    for _ in range(max_iter):
        q = 1 / (1 + np.exp(-np.clip(Z @ th, -500, 500)))
        g = Z.T @ (yy - q)
        Hm = (Z * (q * (1 - q))[:, None]).T @ Z
        try:
            step = np.linalg.solve(Hm, g)
        except np.linalg.LinAlgError as exc:
            raise ScienceBatch3Error("singular information matrix (separation or constant p)") from exc
        th += step
        if not np.all(np.isfinite(th)) or np.max(np.abs(th)) > 1e6:
            raise ScienceBatch3Error("MLE diverged (complete separation)")
        if np.max(np.abs(step)) < 1e-12:
            converged = True
            break
    if not converged:
        raise ScienceBatch3Error("Newton-Raphson did not converge (likely separation)")
    cov = np.linalg.inv(Hm)
    return {"intercept": float(th[0]), "slope": float(th[1]), "se_intercept": float(math.sqrt(cov[0, 0])), "se_slope": float(math.sqrt(cov[1, 1]))}


# --------------------------------------------------------------------------- AN09
def cusum_regime_detector(x: ArrayLike, *, target_mean: float, sd: float, k: float = 0.5, h: float = 5.0) -> dict[str, Any]:
    """Two-sided tabular CUSUM (Page 1954) on standardised z_t=(x_t−μ0)/σ:
    S⁺_t = max(0, S⁺_{t−1} + z_t − k), S⁻_t = max(0, S⁻_{t−1} − z_t − k); alarm when > h."""
    v = as_vector(x)
    s = require_positive("sd", sd)
    require_positive("k", k, strict=False)
    require_positive("h", h)
    if not math.isfinite(float(target_mean)):
        raise ScienceBatch3Error("target_mean must be finite")
    z = (v - target_mean) / s
    Sp, Sm = np.zeros(v.size), np.zeros(v.size)
    for t in range(v.size):
        Sp[t] = max(0.0, (Sp[t - 1] if t else 0.0) + z[t] - k)
        Sm[t] = max(0.0, (Sm[t - 1] if t else 0.0) - z[t] - k)
    alarms = np.flatnonzero((Sp > h) | (Sm > h))
    return {"s_plus": Sp, "s_minus": Sm, "first_alarm": int(alarms[0]) if alarms.size else -1}


# --------------------------------------------------------------------------- AN12
def counterfactual_market_delta(lambda_home: float, lambda_away: float, lambda_home_cf: float, lambda_away_cf: float, *,
                                model: str = "independent_poisson", rho: float = 0.0, max_goals: int = 15) -> dict[str, dict[str, float]]:
    """Counterfactual (interventional) market change under do(λ = λ'):
    Δp = p(λ') − p(λ) for 1X2, O2.5 and BTTS, all else equal."""
    for nm, v in (("lambda_home", lambda_home), ("lambda_away", lambda_away), ("lambda_home_cf", lambda_home_cf),
                  ("lambda_away_cf", lambda_away_cf)):
        require_positive(nm, v, strict=False)
    M0, _ = score_matrix_from_lambdas(lambda_home, lambda_away, model=model, rho=rho, max_goals=max_goals)
    M1, _ = score_matrix_from_lambdas(lambda_home_cf, lambda_away_cf, model=model, rho=rho, max_goals=max_goals)
    a, b = _markets(np.asarray(M0) / np.sum(M0)), _markets(np.asarray(M1) / np.sum(M1))
    return {"factual": a, "counterfactual": b, "delta": {k: b[k] - a[k] for k in a}}
