"""Standard bivariate copulas and tail dependence (PL-15).

Slots: 187 (copula score model), 188 Gaussian, 189 Clayton, 190 Gumbel, 191 tail dependence.
CDFs are textbook formulas; slot 187 builds a joint *score* distribution from
Poisson margins plus a named copula, a different scientific object than the
copula CDF itself.
"""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.stats import multivariate_normal, norm, poisson

from futodds.science.batch2_common import ScienceBatch2Error, as_float_array
from futodds.science.distributions import poisson_pmf_range


def _validate_uv(u: ArrayLike, v: ArrayLike) -> tuple[NDArray[np.floating], NDArray[np.floating]]:
    u_arr = as_float_array(u)
    v_arr = as_float_array(v)
    u_arr, v_arr = np.broadcast_arrays(u_arr, v_arr)
    if np.any((u_arr < 0) | (u_arr > 1) & np.isfinite(u_arr)) or np.any(
        (v_arr < 0) | (v_arr > 1) & np.isfinite(v_arr)
    ):
        if np.any(np.isfinite(u_arr) & ((u_arr < 0) | (u_arr > 1))) or np.any(
            np.isfinite(v_arr) & ((v_arr < 0) | (v_arr > 1))
        ):
            raise ScienceBatch2Error("copula arguments must be in [0, 1]")
    return u_arr, v_arr


def gaussian_copula_cdf(u: ArrayLike, v: ArrayLike, rho: float) -> NDArray[np.floating]:
    """Slot 188 — Gaussian copula C_ρ(u,v)=Φ_ρ(Φ^{-1}(u), Φ^{-1}(v)), ρ ∈ (-1,1)."""
    if not math.isfinite(rho) or not (-1.0 < rho < 1.0):
        raise ScienceBatch2Error("rho must be in (-1, 1)")
    u_arr, v_arr = _validate_uv(u, v)
    out = np.full(u_arr.shape, np.nan, dtype=float)
    ok = np.isfinite(u_arr) & np.isfinite(v_arr)
    if not np.any(ok):
        return out
    # Boundaries of the unit square
    uu = np.clip(u_arr[ok], 0.0, 1.0)
    vv = np.clip(v_arr[ok], 0.0, 1.0)
    vals = np.empty(uu.shape, dtype=float)
    cov = np.array([[1.0, rho], [rho, 1.0]])
    dist = multivariate_normal(mean=[0.0, 0.0], cov=cov, allow_singular=False)
    for idx, (ui, vi) in enumerate(zip(uu.ravel(), vv.ravel(), strict=True)):
        if ui == 0.0 or vi == 0.0:
            vals.ravel()[idx] = 0.0
        elif ui == 1.0:
            vals.ravel()[idx] = vi
        elif vi == 1.0:
            vals.ravel()[idx] = ui
        else:
            vals.ravel()[idx] = float(dist.cdf([norm.ppf(ui), norm.ppf(vi)]))
    out[ok] = vals
    return out


def clayton_copula_cdf(u: ArrayLike, v: ArrayLike, theta: float) -> NDArray[np.floating]:
    """Slot 189 — Clayton copula C(u,v)=(u^{-θ}+v^{-θ}-1)^{-1/θ}, θ>0."""
    if not math.isfinite(theta) or theta <= 0:
        raise ScienceBatch2Error("Clayton theta must be finite and > 0")
    u_arr, v_arr = _validate_uv(u, v)
    if theta <= 1e-22:
        # The correction to log(u*v) is bounded by roughly theta*(-log u)*(-log v).
        # For finite positive float64 arguments this is below machine precision here.
        c = u_arr * v_arr
    else:
        with np.errstate(divide="ignore", invalid="ignore", over="ignore", under="ignore"):
            lo = np.minimum(-np.log(u_arr), -np.log(v_arr))
            hi = np.maximum(-np.log(u_arr), -np.log(v_arr))
            # Factor exp(theta*hi) before taking the log of the sum.
            adjustment = np.exp(-theta * (hi - lo)) * (-np.expm1(-theta * lo))
            c = np.minimum(u_arr, v_arr) * np.exp(-np.log1p(adjustment) / theta)
    return _restore_unit_square(c, u_arr, v_arr)


def _restore_unit_square(c: NDArray, u: NDArray, v: NDArray) -> NDArray[np.floating]:
    c = np.where((u == 0) | (v == 0), 0.0, c)
    c = np.where(u == 1, v, c)
    c = np.where(v == 1, u, c)
    return np.where(np.isfinite(u) & np.isfinite(v), c, np.nan)


def gumbel_copula_cdf(u: ArrayLike, v: ArrayLike, theta: float) -> NDArray[np.floating]:
    """Slot 190 — Gumbel copula C=exp(-[(-log u)^θ + (-log v)^θ]^{1/θ}), θ≥1."""
    if not math.isfinite(theta) or theta < 1.0:
        raise ScienceBatch2Error("Gumbel theta must be finite and >= 1")
    u_arr, v_arr = _validate_uv(u, v)
    if theta == 1.0:
        return _restore_unit_square(u_arr * v_arr, u_arr, v_arr)
    with np.errstate(divide="ignore", invalid="ignore", over="ignore", under="ignore"):
        lo = np.minimum(-np.log(u_arr), -np.log(v_arr))
        hi = np.maximum(-np.log(u_arr), -np.log(v_arr))
        log_scale = np.log1p(np.exp(theta * np.log(lo / hi))) / theta
        c = np.minimum(u_arr, v_arr) * np.exp(-hi * np.expm1(log_scale))
    return _restore_unit_square(c, u_arr, v_arr)


def tail_dependence_coefficients(family: str, parameter: float) -> dict[str, float]:
    """Slot 191 — Lower / upper tail dependence λ_L, λ_U for a named copula.

    Gaussian (ρ): λ_L=λ_U=0 for |ρ|<1.
    Clayton (θ>0): λ_L=2^{-1/θ}, λ_U=0.
    Gumbel (θ≥1): λ_L=0, λ_U=2-2^{1/θ}.
    """
    fam = family.lower().strip()
    if not math.isfinite(parameter):
        raise ScienceBatch2Error("parameter must be finite")
    if fam == "gaussian":
        if not (-1.0 < parameter < 1.0):
            raise ScienceBatch2Error("gaussian rho must be in (-1, 1)")
        return {"family": "gaussian", "parameter": float(parameter), "lambda_lower": 0.0, "lambda_upper": 0.0}
    if fam == "clayton":
        if parameter <= 0:
            raise ScienceBatch2Error("Clayton theta must be > 0")
        return {
            "family": "clayton",
            "parameter": float(parameter),
            "lambda_lower": float(2.0 ** (-1.0 / parameter)),
            "lambda_upper": 0.0,
        }
    if fam == "gumbel":
        if parameter < 1.0:
            raise ScienceBatch2Error("Gumbel theta must be >= 1")
        return {
            "family": "gumbel",
            "parameter": float(parameter),
            "lambda_lower": 0.0,
            "lambda_upper": -2.0 * math.expm1(-math.log(2.0) * ((parameter - 1.0) / parameter)),
        }
    raise ScienceBatch2Error("family must be gaussian, clayton or gumbel")


def copula_score_model(
    lambda_home: float,
    lambda_away: float,
    *,
    family: str = "gaussian",
    parameter: float = 0.0,
    max_goals: int = 8,
) -> NDArray[np.floating]:
    """Slot 187 — Copula Model: joint score PMF from Poisson margins + a copula.

    Uses the discrete copula construction
        P(H≤i, A≤j) = C(F_H(i), F_A(j))
    then inversion to a PMF on {0..max_goals}^2, renormalised.

    Distinct from slots 188–190 (the copula CDF itself) and from 191
    (scalar tail coefficients).
    """
    if not math.isfinite(lambda_home) or lambda_home < 0 or not math.isfinite(lambda_away) or lambda_away < 0:
        raise ScienceBatch2Error("lambdas must be finite and >= 0")
    if max_goals < 0:
        raise ScienceBatch2Error("max_goals must be >= 0")
    fam = family.lower().strip()
    # CDFs F(k)=P(X<=k)
    fh = np.cumsum(poisson_pmf_range(lambda_home, max_goals))
    fa = np.cumsum(poisson_pmf_range(lambda_away, max_goals))
    # include almost-1 at the grid end (truncated Poisson)
    fh = np.clip(fh / fh[-1] if fh[-1] > 0 else fh, 0.0, 1.0)
    fa = np.clip(fa / fa[-1] if fa[-1] > 0 else fa, 0.0, 1.0)

    def C(u, v):
        if fam == "gaussian":
            return float(gaussian_copula_cdf(u, v, parameter))
        if fam == "clayton":
            return float(clayton_copula_cdf(u, v, parameter))
        if fam == "gumbel":
            return float(gumbel_copula_cdf(u, v, parameter))
        raise ScienceBatch2Error("family must be gaussian, clayton or gumbel")

    # Joint CDF grid, with F(-1)=0
    k = max_goals + 1
    joint_cdf = np.zeros((k, k), dtype=float)
    for i in range(k):
        for j in range(k):
            joint_cdf[i, j] = C(fh[i], fa[j])
    pmf = np.zeros_like(joint_cdf)
    for i in range(k):
        for j in range(k):
            c_ij = joint_cdf[i, j]
            c_im = joint_cdf[i - 1, j] if i else 0.0
            c_mj = joint_cdf[i, j - 1] if j else 0.0
            c_mm = joint_cdf[i - 1, j - 1] if i and j else 0.0
            pmf[i, j] = c_ij - c_im - c_mj + c_mm
    pmf = np.clip(pmf, 0.0, None)
    total = float(pmf.sum())
    if total <= 0:
        raise ScienceBatch2Error("copula score model produced no mass")
    return pmf / total
