"""Batch 3 Monte Carlo laboratory (slots 182, 183, 186). PRE-MATCH only.

Variance-reduced and large-sample simulation of a joint score distribution.
Estimates always carry a Monte Carlo standard error. Not vendor formulas.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from numpy.typing import ArrayLike
from scipy import stats

from futodds.science.b3_common import ScienceBatch3Error, require_int, require_positive
from futodds.science.simulation import _poisson_from_uniform


def _lams(lh: float, la: float) -> tuple[float, float]:
    return require_positive("lambda_home", lh, strict=False), require_positive("lambda_away", la, strict=False)


# --------------------------------------------------------------------------- 182
def antithetic_control_variate_home_win(lambda_home: float, lambda_away: float, *, n_pairs: int = 20000, seed: int = 0) -> dict[str, Any]:
    """P(H>A) for independent Poisson goals by inverse-CDF sampling with
    antithetic uniforms (U, 1−U) and the control variate H−A whose mean
    λ_H−λ_A is known (Glasserman 2004, ch. 4)."""
    lh, la = _lams(lambda_home, lambda_away)
    n = require_int("n_pairs", n_pairs, 2)
    rng = np.random.default_rng(seed)
    u = rng.random((n, 2))
    def draw(U):
        return _poisson_from_uniform(U[:, 0], lh), _poisson_from_uniform(U[:, 1], la)
    h1, a1 = draw(u)
    h2, a2 = draw(1 - u)
    y = 0.5 * ((h1 > a1).astype(float) + (h2 > a2).astype(float))
    c = 0.5 * ((h1 - a1) + (h2 - a2))
    mu_c = lh - la
    cov = np.cov(y, c, ddof=1)
    beta = cov[0, 1] / cov[1, 1] if cov[1, 1] > 0 else 0.0
    adj = y - beta * (c - mu_c)
    plain = (h1 > a1).astype(float)
    return {"estimate": float(adj.mean()), "std_error": float(adj.std(ddof=1) / math.sqrt(n)),
            "antithetic_only": float(y.mean()), "plain_std_error": float(plain.std(ddof=1) / math.sqrt(n)),
            "beta": float(beta)}


# --------------------------------------------------------------------------- 183
def simulate_match_outcomes(score_matrix: ArrayLike, *, n_sims: int = 100_000, seed: int = 0) -> dict[str, Any]:
    """Draw ``n_sims`` final scores from a joint score matrix (default 100k) and
    report empirical 1X2 / O2.5 / BTTS frequencies with binomial MC errors."""
    M = np.asarray(score_matrix, float)
    if (M.ndim != 2 or M.shape[0] != M.shape[1] or not M.size or
            np.any(M < 0) or not np.all(np.isfinite(M)) or M.max() <= 0):
        raise ScienceBatch3Error("score_matrix must be a finite non-negative square matrix")
    n = require_int("n_sims", n_sims)
    scaled = M / M.max()
    p = (scaled / scaled.sum()).ravel()
    rng = np.random.default_rng(seed)
    flat = rng.choice(p.size, size=n, p=p)
    h, a = np.divmod(flat, M.shape[1])
    ev = {"home": h > a, "draw": h == a, "away": h < a, "over_2_5": h + a > 2.5, "btts": (h > 0) & (a > 0)}
    out = {}
    for k, v in ev.items():
        q = float(v.mean())
        out[k] = {"p": q, "mc_se": math.sqrt(q * (1 - q) / n)}
    return {"n_sims": n, "markets": out, "home_goals": h, "away_goals": a}


# --------------------------------------------------------------------------- 186
def conditional_mc_home_win(lambda_home: float, lambda_away: float, *, n_sims: int = 20000, seed: int = 0) -> dict[str, Any]:
    """Conditional (Rao–Blackwellised) Monte Carlo: sample A ~ Poi(λ_A) and
    average the exact P(H > A | A) = 1 − F_Poi(A; λ_H). Unbiased with variance
    ≤ the crude estimator's (Ross 2013, Simulation, §9.4)."""
    lh, la = _lams(lambda_home, lambda_away)
    n = require_int("n_sims", n_sims, 2)
    rng = np.random.default_rng(seed)
    a = rng.poisson(la, size=n)
    cond = stats.poisson.sf(a, lh)
    h = rng.poisson(lh, size=n)
    crude = (h > a).astype(float)
    return {"estimate": float(cond.mean()), "std_error": float(cond.std(ddof=1) / math.sqrt(n)),
            "crude_estimate": float(crude.mean()), "crude_std_error": float(crude.std(ddof=1) / math.sqrt(n))}
