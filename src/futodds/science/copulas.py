"""Standard bivariate copulas and tail dependence (PL-15).

Slots: 187 (copula score model), 188 Gaussian, 189 Clayton, 190 Gumbel, 191 tail dependence.
CDFs are textbook formulas; slot 187 builds a joint *score* distribution from
Poisson margins plus a named copula, a different scientific object than the
copula CDF itself.
"""

from __future__ import annotations

import math
import operator

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.integrate import quad
from scipy.special import ndtr, ndtri, ndtri_exp

from futodds.science.batch2_common import ScienceBatch2Error, as_float_array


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
    uu, vv = u_arr[ok], v_arr[ok]
    values = np.empty(uu.shape, dtype=float)
    for idx, (ui, vi) in enumerate(zip(uu, vv, strict=True)):
        if ui == 0.0 or vi == 0.0:
            values[idx] = 0.0
        elif ui == 1.0 or vi == 1.0:
            values[idx] = min(ui, vi)
        elif rho == 0.0:
            values[idx] = ui * vi
        else:
            values[idx] = _gaussian_probability(min(ui, vi), max(ui, vi), rho)
    out[ok] = values
    return out


def _gaussian_probability(u: float, v: float, rho: float) -> float:
    # Integrate against a scaled normal density, so tiny u does not
    # dictate the quadrature absolute tolerance. The omitted left tail
    # carries at most exp(-40) of the scaled marginal mass.
    log_u, y = math.log(u), float(ndtri(v))
    hi = float(ndtri(u))
    lo = float(ndtri_exp(log_u - 40.0))
    scale = math.sqrt((1.0 - rho) * (1.0 + rho))
    log_norm = 0.5 * math.log(math.tau)

    def conditional(x: float) -> float:
        return math.exp(-0.5 * x * x - log_norm - log_u) * float(ndtr((y - rho * x) / scale))

    # Split the conditional transition for highly correlated variables.
    points = sorted({x for k in (-12, -4, 0, 4, 12)
                     for x in ((y + k * scale) / rho,) if lo < x < hi})
    prob, error, *details = quad(
        conditional, lo, hi, points=points, epsabs=8e-15, epsrel=8e-15,
        limit=160, full_output=True,
    )
    # QUADPACK can report a roundoff warning at this tight internal target.
    # Accept only when its explicit estimated error also meets the published
    # (looser) error budget; discard any nonfinite or over-budget result.
    budget = 2e-13 if len(details) == 1 else 4e-14
    if not math.isfinite(prob) or not math.isfinite(error) or error > budget:
        raise ScienceBatch2Error("Gaussian copula quadrature did not converge")
    low = max(0.0, u - (1.0 - v))
    estimate = u * prob
    tolerance = u * (budget + 16 * np.finfo(float).eps)
    if not (low - tolerance <= estimate <= u + tolerance):
        raise ScienceBatch2Error("Gaussian copula violates Fréchet bounds")
    return min(u, max(low, estimate))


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
    where each Poisson margin is separately conditioned on 0..max_goals.
    This is not joint conditioning of an unbounded coupled law.

    Distinct from slots 188–190 (the copula CDF itself) and from 191
    (scalar tail coefficients).
    """
    if not math.isfinite(lambda_home) or lambda_home < 0 or not math.isfinite(lambda_away) or lambda_away < 0:
        raise ScienceBatch2Error("lambdas must be finite and >= 0")
    try:
        cap = operator.index(max_goals)
    except TypeError as exc:
        raise ScienceBatch2Error("max_goals must be a nonnegative integer") from exc
    if isinstance(max_goals, (bool, np.bool_)) or cap < 0:
        raise ScienceBatch2Error("max_goals must be a nonnegative integer")
    cdf_map = {
        "gaussian": gaussian_copula_cdf,
        "clayton": clayton_copula_cdf,
        "gumbel": gumbel_copula_cdf,
    }
    fam = family.lower().strip()
    if fam not in cdf_map:
        raise ScienceBatch2Error("family must be gaussian, clayton or gumbel")
    home = _truncated_poisson(lambda_home, cap)
    away = _truncated_poisson(lambda_away, cap)
    fh = np.minimum(np.cumsum(home), 1.0)
    fa = np.minimum(np.cumsum(away), 1.0)
    fh[-1] = fa[-1] = 1.0
    joint = cdf_map[fam](fh[:, None], fa[None, :], parameter)
    # Independence does not need differencing: preserve tiny cells even when
    # their CDF increment is below the local float64 resolution.
    if (fam == "gaussian" and parameter == 0) or (fam == "gumbel" and parameter == 1):
        return np.multiply.outer(home, away)
    pmf = np.diff(np.diff(np.pad(joint, ((1, 0), (1, 0))), axis=0), axis=1)
    roundoff = 64 * np.finfo(float).eps
    if not np.all(np.isfinite(pmf)) or np.min(pmf) < -roundoff:
        raise ScienceBatch2Error("copula score model produced invalid rectangle mass")
    pmf = np.maximum(0.0, pmf)
    total = pmf.sum()
    tolerance = (cap + 1) * roundoff
    if (
        abs(total - 1.0) > tolerance
        or not np.allclose(pmf.sum(axis=1), home, atol=tolerance, rtol=0.0)
        or not np.allclose(pmf.sum(axis=0), away, atol=tolerance, rtol=0.0)
    ):
        raise ScienceBatch2Error("copula score model did not preserve truncated margins")
    return pmf / total


def _truncated_poisson(rate: float, cap: int) -> NDArray[np.floating]:
    weights = np.zeros(cap + 1, dtype=float)
    if rate == 0.0:
        weights[0] = 1.0
        return weights
    mode = min(cap, int(rate))
    weights[mode] = 1.0
    for goal in range(mode, 0, -1):
        weights[goal - 1] = weights[goal] * (goal / rate)
    for goal in range(mode + 1, cap + 1):
        weights[goal] = weights[goal - 1] * (rate / goal)
    return weights / weights.sum()
