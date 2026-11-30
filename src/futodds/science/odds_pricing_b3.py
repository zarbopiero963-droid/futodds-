"""Batch 3B odds-pricing laboratory (OP02, OP05, OP06, OP09, OP10, OP11, OP12).

PRE-MATCH pricing mathematics. Outputs are fair / model prices, never a
betting recommendation. Not Futodds vendor formulas.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy import optimize, stats

from futodds.science.b3_common import ScienceBatch3Error, as_matrix, as_vector, fair_odds, require_positive
from futodds.science.distributions import DistributionError, dixon_coles_score_matrix, independent_poisson_score_matrix


def _probvec(p):
    v = as_vector(p, "probabilities")
    if np.any(v <= 0) or abs(v.sum() - 1) > 1e-9:
        raise ScienceBatch3Error("fair probabilities must be positive and sum to 1")
    return v


# --------------------------------------------------------------------------- OP02
def apply_margin(fair_probs: ArrayLike, overround: float, *, method: str = "proportional") -> dict[str, NDArray]:
    """Turn fair probabilities into a priced book with Σ implied = 1 + m.
    proportional: π_i = (1+m)p_i; additive: π_i = p_i + m/n;
    power: π_i = p_i^{1/k} with k solved so Σπ_i = 1+m (inverse of the power de-vig)."""
    p = _probvec(fair_probs)
    m = float(overround)
    if not (0 <= m < 1):
        raise ScienceBatch3Error("overround must lie in [0, 1)")
    if method == "proportional":
        pi = (1 + m) * p
    elif method == "additive":
        pi = p + m / p.size
    elif method == "power":
        if m == 0:
            pi = p.copy()
        else:
            k = optimize.brentq(lambda kk: np.sum(p ** (1 / kk)) - (1 + m), 1.0 + 1e-12, 50.0, xtol=1e-14)
            pi = p ** (1 / k)
    else:
        raise ScienceBatch3Error("method must be proportional, additive or power")
    if np.any(pi >= 1):
        raise ScienceBatch3Error("margin too large: an implied probability reaches 1")
    return {"implied": pi, "decimal_odds": 1 / pi}


# --------------------------------------------------------------------------- OP05
def piecewise_constant_intensity(event_times: ArrayLike, exposure_per_bin: ArrayLike, bin_edges: ArrayLike) -> dict[str, NDArray]:
    """MLE of a piecewise-constant Poisson intensity: λ_b = N_b / E_b with
    exact Poisson (Garwood) 95% intervals. Times in minutes; exposure in
    match-minutes observed per bin. Requires historical goal minutes (data gap
    in the available CSVs: only FT/HT totals)."""
    t = as_vector(event_times, "event_times", allow_empty=True)
    E = as_vector(exposure_per_bin, "exposure_per_bin")
    edges = as_vector(bin_edges, "bin_edges")
    if edges.size != E.size + 1 or np.any(np.diff(edges) <= 0) or np.any(E <= 0):
        raise ScienceBatch3Error("bin_edges must be increasing with len = len(exposure)+1; exposure > 0")
    if t.size and (t.min() < edges[0] or t.max() > edges[-1]):
        raise ScienceBatch3Error("event_times outside the bin range")
    N = np.histogram(t, bins=edges)[0].astype(float)
    lo = np.where(N > 0, stats.chi2.ppf(0.025, 2 * N) / 2, 0.0) / E
    hi = stats.chi2.ppf(0.975, 2 * (N + 1)) / 2 / E
    return {"counts": N, "rate": N / E, "ci_low": lo, "ci_high": hi}


# --------------------------------------------------------------------------- OP06
def stochastic_intensity_total_goals(mean: float, dispersion: float, line: float) -> dict[str, float]:
    """Over/Under pricing when the total-goal intensity is Gamma-distributed
    (Gamma–Poisson ⇒ NegBin, Var = μ + αμ²). α=0 reduces to Poisson."""
    mu = require_positive("mean", mean)
    a = require_positive("dispersion", dispersion, strict=False)
    if line % 1 != 0.5:
        raise ScienceBatch3Error("line must be a half-goal line (x.5)")
    k = int(math.floor(line))
    if a < 1e-10:  # NegBin → Poisson; avoids loss of precision for r = 1/α → ∞ (error O(αμ²))
        p_under = float(stats.poisson.cdf(k, mu))
    else:
        r = 1 / a
        p_under = float(stats.nbinom.cdf(k, r, r / (r + mu)))
    return {"p_over": 1 - p_under, "p_under": p_under, "fair_over": float(fair_odds([1 - p_under])[0]),
            "fair_under": float(fair_odds([p_under])[0]), "variance": mu + a * mu * mu}


# --------------------------------------------------------------------------- OP09
def poisson_over_sensitivity(lam: float, line: float) -> dict[str, float]:
    """∂P(N > line)/∂λ = P(N = ⌊line⌋; λ) for N ~ Poisson(λ) (exact), plus the
    fair-odds sensitivity ∂(1/p)/∂λ = −p'/p²."""
    lam = require_positive("lam", lam)
    if not (math.isfinite(line) and line > 0) or line % 1 != 0.5:
        raise ScienceBatch3Error("line must be a half-goal line (x.5)")
    k = int(math.floor(line))
    p = float(stats.poisson.sf(k, lam))
    dp = float(stats.poisson.pmf(k, lam))
    return {"p_over": p, "dp_dlambda": dp, "dodds_dlambda": -dp / (p * p) if p > 0 else float("nan")}


def market_sensitivities(lambda_home: float, lambda_away: float, *, h: float = 1e-5, max_goals: int = 15) -> dict[str, NDArray]:
    """Central-difference Jacobian of (P_home, P_draw, P_away, P_over2.5, P_btts) w.r.t. (λ_H, λ_A)."""
    def probs(lh, la):
        M, _ = independent_poisson_score_matrix(lh, la, max_goals)
        g = np.arange(max_goals + 1)
        H, A = np.meshgrid(g, g, indexing="ij")
        return np.array([M[H > A].sum(), M[H == A].sum(), M[H < A].sum(), M[H + A > 2].sum(), M[(H > 0) & (A > 0)].sum()])
    lh, la = require_positive("lambda_home", lambda_home), require_positive("lambda_away", lambda_away)
    J = np.column_stack([(probs(lh + h, la) - probs(lh - h, la)) / (2 * h), (probs(lh, la + h) - probs(lh, la - h)) / (2 * h)])
    return {"probs": probs(lh, la), "jacobian": J, "markets": np.array(["home", "draw", "away", "over_2_5", "btts"])}


def _markets_from_matrix(M):
    n = M.shape[0]
    g = np.arange(n)
    H, A = np.meshgrid(g, g, indexing="ij")
    return np.array([M[H > A].sum(), M[H == A].sum(), M[H < A].sum(), M[H + A > 2].sum(), M[(H > 0) & (A > 0)].sum()])


# --------------------------------------------------------------------------- OP10
def cross_market_consistency(p_1x2: ArrayLike, p_over_2_5: float, *, max_goals: int = 15) -> dict[str, Any]:
    """Fit independent-Poisson (λ_H, λ_A) to de-vigged 1X2 and O/U 2.5 by least
    squares; residuals measure cross-market inconsistency (0 ⇔ a Poisson
    score model reproduces both markets)."""
    p = _probvec(p_1x2)
    if p.size != 3 or not (0 < p_over_2_5 < 1):
        raise ScienceBatch3Error("need 3-way 1X2 and an O2.5 probability in (0,1)")
    target = np.r_[p, p_over_2_5]

    def resid(z):
        M, _ = independent_poisson_score_matrix(math.exp(z[0]), math.exp(z[1]), max_goals)
        return _markets_from_matrix(M)[:4] - target

    res = optimize.least_squares(resid, np.log([1.4, 1.1]), xtol=1e-14, ftol=1e-14, gtol=1e-14)
    return {"lambda_home": float(math.exp(res.x[0])), "lambda_away": float(math.exp(res.x[1])),
            "residuals": res.fun, "rmse": float(math.sqrt(np.mean(res.fun**2)))}


# --------------------------------------------------------------------------- OP11
def market_implied_correlation(p_1x2: ArrayLike, p_over_2_5: float, p_btts: float, *, max_goals: int = 15) -> dict[str, Any]:
    """Fit Dixon–Coles (λ_H, λ_A, ρ) to 1X2, O2.5 and BTTS; ρ is the
    market-implied low-score dependence and the implied goal correlation is
    reported from the fitted matrix."""
    p = _probvec(p_1x2)
    target = np.r_[p, p_over_2_5, p_btts]

    def build(z):
        lh, la = math.exp(z[0]), math.exp(z[1])
        lo = max(-1 / lh, -1 / la)
        hi = min(1 / (lh * la), 1.0)
        rho = lo + (hi - lo) / (1 + math.exp(-z[2]))
        M, _ = dixon_coles_score_matrix(lh, la, rho, max_goals)
        return M, lh, la, rho

    def resid(z):
        try:
            return _markets_from_matrix(build(z)[0]) - target
        except (DistributionError, OverflowError):
            return np.full(target.size, 10.0)  # inadmissible region: large constant residual

    for v in (p_over_2_5, p_btts):
        if not (math.isfinite(v) and 0 < v < 1):
            raise ScienceBatch3Error("p_over_2_5 and p_btts must lie in (0, 1)")
    res = optimize.least_squares(resid, [math.log(1.4), math.log(1.1), 0.0],
                                 xtol=1e-14, ftol=1e-14, gtol=1e-14)
    M, lh, la, rho = build(res.x)
    g = np.arange(M.shape[0])
    eh, ea = (M.sum(1) * g).sum(), (M.sum(0) * g).sum()
    cov = (M * np.outer(g, g)).sum() - eh * ea
    vh = (M.sum(1) * g**2).sum() - eh**2
    va = (M.sum(0) * g**2).sum() - ea**2
    return {"lambda_home": lh, "lambda_away": la, "rho": rho, "goal_correlation": float(cov / math.sqrt(vh * va)),
            "residuals": res.fun}


# --------------------------------------------------------------------------- OP12
def fair_odds_uncertainty(lambda_home: float, lambda_away: float, covariance: ArrayLike, *, max_goals: int = 15) -> dict[str, NDArray]:
    """Delta-method standard errors of 1X2/O2.5/BTTS probabilities and fair odds
    given the covariance of (λ_H, λ_A): Var(p) ≈ J Σ Jᵀ, Var(1/p) ≈ Var(p)/p⁴."""
    S = as_matrix(covariance, "covariance")
    if S.shape != (2, 2) or not np.allclose(S, S.T) or np.min(np.linalg.eigvalsh(S)) < -1e-12:
        raise ScienceBatch3Error("covariance must be a 2x2 symmetric PSD matrix")
    sens = market_sensitivities(lambda_home, lambda_away, max_goals=max_goals)
    J, p = sens["jacobian"], sens["probs"]
    var_p = np.einsum("ij,jk,ik->i", J, S, J)
    se_p = np.sqrt(np.clip(var_p, 0, None))
    return {"markets": sens["markets"], "probs": p, "se_prob": se_p, "fair_odds": 1 / p, "se_fair_odds": se_p / p**2}
