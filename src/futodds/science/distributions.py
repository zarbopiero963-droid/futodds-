"""Proprietary PRE-MATCH count distributions.

Classical statistical models implemented by FUTODDS. None of these formulas
are attributed to the Futodds data vendor. Implementations are technical
only (IMPLEMENTED / NOT_TRAINED / NOT_VALIDATED).
"""

from __future__ import annotations

import math
from typing import Literal

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.special import gammaln


class DistributionError(ValueError):
    """Invalid parameters for a count distribution."""


def _as_float_array(x: ArrayLike) -> NDArray[np.floating]:
    arr = np.asarray(x, dtype=float)
    return arr


def _require_non_negative(name: str, values: NDArray[np.floating]) -> None:
    if np.any(~np.isfinite(values) & ~np.isnan(values)):
        raise DistributionError(f"{name} must be finite or NaN")
    if np.any(values < 0):
        raise DistributionError(f"{name} must be >= 0")


def poisson_pmf(k: ArrayLike, lam: ArrayLike) -> NDArray[np.floating]:
    """Vectorized Poisson PMF P(K=k | λ) = e^{-λ} λ^k / k!.

    λ=0 yields 1 at k=0 and 0 for k>0. Negative λ or k raises. Non-integer k
    is rejected (a Poisson is defined on ℕ₀).
    """
    k_arr = _as_float_array(k)
    lam_arr = _as_float_array(lam)
    fractional = (k_arr != np.floor(k_arr)) & np.isfinite(k_arr)
    if np.any(fractional):
        raise DistributionError("k must be an integer count")
    _require_non_negative("k", k_arr)
    _require_non_negative("lambda", lam_arr)

    k_arr, lam_arr = np.broadcast_arrays(k_arr, lam_arr)
    out = np.full(k_arr.shape, np.nan, dtype=float)
    valid = np.isfinite(k_arr) & np.isfinite(lam_arr)
    if not np.any(valid):
        return out if out.shape else np.array(np.nan)

    kv = k_arr[valid]
    lv = lam_arr[valid]
    # log pmf = -λ + k log λ - log Γ(k+1), with λ=0 handled separately
    result = np.zeros_like(lv)
    zero_l = lv == 0
    result[zero_l] = np.where(kv[zero_l] == 0, 1.0, 0.0)
    pos = ~zero_l
    if np.any(pos):
        log_p = -lv[pos] + kv[pos] * np.log(lv[pos]) - gammaln(kv[pos] + 1.0)
        result[pos] = np.exp(log_p)
    out[valid] = result
    return out if out.ndim else float(out)  # type: ignore[return-value]


def poisson_pmf_range(lam: float, max_k: int) -> NDArray[np.floating]:
    """PMF for k=0..max_k (inclusive). Does not include the upper tail."""
    if max_k < 0:
        raise DistributionError("max_k must be >= 0")
    return poisson_pmf(np.arange(max_k + 1, dtype=int), lam)


def independent_poisson_score_matrix(
    lambda_home: float,
    lambda_away: float,
    max_goals: int = 10,
    *,
    renormalize: bool = True,
) -> tuple[NDArray[np.floating], float]:
    """Independent Poisson joint score matrix P(H=i, A=j).

    Returns (matrix, tail_mass) where tail_mass is the probability mass
    outside the 0..max_goals grid before optional renormalization.
    """
    _check_lambda_pair(lambda_home, lambda_away, max_goals)
    home = poisson_pmf_range(lambda_home, max_goals)
    away = poisson_pmf_range(lambda_away, max_goals)
    matrix = np.outer(home, away)
    tail = 1.0 - float(matrix.sum())
    tail = max(0.0, tail)
    if renormalize:
        total = float(matrix.sum())
        if total <= 0:
            raise DistributionError("score matrix has zero mass")
        matrix = matrix / total
    return matrix, tail


def dixon_coles_tau(
    i: ArrayLike,
    j: ArrayLike,
    lambda_home: float,
    lambda_away: float,
    rho: float,
) -> NDArray[np.floating]:
    """Dixon-Coles low-score correlation factor τ_ρ(i, j)."""
    if not math.isfinite(rho):
        raise DistributionError("rho must be finite")
    _check_lambda_pair(lambda_home, lambda_away, 1)
    _assert_valid_dixon_coles_rho(lambda_home, lambda_away, rho)

    ii = _as_float_array(i)
    jj = _as_float_array(j)
    ii, jj = np.broadcast_arrays(ii, jj)
    tau = np.ones(ii.shape, dtype=float)
    m00 = (ii == 0) & (jj == 0)
    m10 = (ii == 1) & (jj == 0)
    m01 = (ii == 0) & (jj == 1)
    m11 = (ii == 1) & (jj == 1)
    tau[m00] = 1.0 - lambda_home * lambda_away * rho
    tau[m10] = 1.0 + lambda_away * rho
    tau[m01] = 1.0 + lambda_home * rho
    tau[m11] = 1.0 - rho
    if np.any(tau < -1e-12):
        raise DistributionError("Dixon-Coles tau became negative; rho out of range")
    return np.clip(tau, 0.0, None)


def dixon_coles_rho_bounds(lambda_home: float, lambda_away: float) -> tuple[float, float]:
    """Admissible rho interval so that all four low-score τ factors stay ≥ 0."""
    _check_lambda_pair(lambda_home, lambda_away, 1)
    # 1 - ρ ≥ 0 ⇒ ρ ≤ 1
    upper = 1.0
    product = lambda_home * lambda_away
    if product > 0:
        upper = min(upper, 1.0 / product)
    # 1 + λ_A ρ ≥ 0, 1 + λ_H ρ ≥ 0
    lowers = [-1.0]  # loose floor; 1-ρ already caps at 1
    if lambda_away > 0:
        lowers.append(-1.0 / lambda_away)
    if lambda_home > 0:
        lowers.append(-1.0 / lambda_home)
    lower = max(lowers)
    if lower > upper:
        raise DistributionError("empty Dixon-Coles rho interval for these lambdas")
    return lower, upper


def _assert_valid_dixon_coles_rho(lambda_home: float, lambda_away: float, rho: float) -> None:
    lower, upper = dixon_coles_rho_bounds(lambda_home, lambda_away)
    if rho < lower - 1e-12 or rho > upper + 1e-12:
        raise DistributionError(
            f"rho={rho} outside admissible interval [{lower}, {upper}] for given lambdas"
        )


def dixon_coles_score_matrix(
    lambda_home: float,
    lambda_away: float,
    rho: float,
    max_goals: int = 10,
    *,
    renormalize: bool = True,
) -> tuple[NDArray[np.floating], float]:
    """Dixon-Coles joint score matrix with low-score correlation rho.

    When rho=0 this coincides with the independent Poisson matrix.
    """
    base, _ = independent_poisson_score_matrix(
        lambda_home, lambda_away, max_goals, renormalize=False
    )
    ii = np.arange(max_goals + 1)[:, None]
    jj = np.arange(max_goals + 1)[None, :]
    tau = dixon_coles_tau(ii, jj, lambda_home, lambda_away, rho)
    matrix = base * tau
    tail = 1.0 - float(matrix.sum())
    # Dependence only changes the 2x2 low-score block, so tail is almost the
    # independent Poisson tail; clamp tiny negatives from rounding.
    tail = max(0.0, tail)
    if renormalize:
        total = float(matrix.sum())
        if total <= 0:
            raise DistributionError("Dixon-Coles matrix has zero mass")
        matrix = matrix / total
    return matrix, tail


def bivariate_poisson_score_matrix(
    lambda_1: float,
    lambda_2: float,
    lambda_3: float,
    max_goals: int = 10,
    *,
    renormalize: bool = True,
) -> tuple[NDArray[np.floating], float]:
    """Bivariate Poisson (Karlis–Ntzoufras style) joint score matrix.

    H = X1 + X3, A = X2 + X3, Xi ~ Poisson(λi) independent, λ3 = Cov(H,A) ≥ 0.
    Marginal means are λ1+λ3 and λ2+λ3.
    """
    for name, value in ("lambda_1", lambda_1), ("lambda_2", lambda_2), ("lambda_3", lambda_3):
        if not math.isfinite(value) or value < 0:
            raise DistributionError(f"{name} must be a finite number >= 0")
    if max_goals < 0:
        raise DistributionError("max_goals must be >= 0")

    # log P(x,y) = -(l1+l2+l3) + log sum_k l1^{x-k}/(x-k)! * ...
    n = max_goals + 1
    matrix = np.zeros((n, n), dtype=float)
    log_norm = -(lambda_1 + lambda_2 + lambda_3)
    log_l1 = math.log(lambda_1) if lambda_1 > 0 else None
    log_l2 = math.log(lambda_2) if lambda_2 > 0 else None
    log_l3 = math.log(lambda_3) if lambda_3 > 0 else None

    for x in range(n):
        for y in range(n):
            k_max = min(x, y)
            terms: list[float] = []
            for k in range(k_max + 1):
                if lambda_1 == 0 and (x - k) > 0:
                    continue
                if lambda_2 == 0 and (y - k) > 0:
                    continue
                if lambda_3 == 0 and k > 0:
                    continue
                log_term = 0.0
                if (x - k) > 0:
                    assert log_l1 is not None
                    log_term += (x - k) * log_l1
                if (y - k) > 0:
                    assert log_l2 is not None
                    log_term += (y - k) * log_l2
                if k > 0:
                    assert log_l3 is not None
                    log_term += k * log_l3
                log_term -= gammaln(x - k + 1) + gammaln(y - k + 1) + gammaln(k + 1)
                terms.append(log_term)
            if not terms:
                matrix[x, y] = 0.0
            else:
                matrix[x, y] = math.exp(log_norm + _logsumexp(terms))

    tail = 1.0 - float(matrix.sum())
    tail = max(0.0, tail)
    if renormalize:
        total = float(matrix.sum())
        if total <= 0:
            raise DistributionError("bivariate Poisson matrix has zero mass")
        matrix = matrix / total
    return matrix, tail


def negative_binomial_pmf(k: ArrayLike, mu: ArrayLike, alpha: ArrayLike) -> NDArray[np.floating]:
    """Gamma-Poisson / Negative Binomial PMF.

    Mean μ ≥ 0, dispersion α ≥ 0, variance = μ + α μ².
    α = 0 reduces to Poisson(μ). r = 1/α when α > 0.
    """
    k_arr = _as_float_array(k)
    mu_arr = _as_float_array(mu)
    alpha_arr = _as_float_array(alpha)
    fractional = (k_arr != np.floor(k_arr)) & np.isfinite(k_arr)
    if np.any(fractional):
        raise DistributionError("k must be an integer count")
    _require_non_negative("k", k_arr)
    _require_non_negative("mu", mu_arr)
    _require_non_negative("alpha", alpha_arr)

    k_arr, mu_arr, alpha_arr = np.broadcast_arrays(k_arr, mu_arr, alpha_arr)
    out = np.full(k_arr.shape, np.nan, dtype=float)
    valid = np.isfinite(k_arr) & np.isfinite(mu_arr) & np.isfinite(alpha_arr)
    if not np.any(valid):
        return out

    kv = k_arr[valid]
    mv = mu_arr[valid]
    av = alpha_arr[valid]
    result = np.empty_like(mv)

    poisson_mask = av == 0
    if np.any(poisson_mask):
        result[poisson_mask] = poisson_pmf(kv[poisson_mask], mv[poisson_mask])

    nb_mask = ~poisson_mask
    if np.any(nb_mask):
        r = 1.0 / av[nb_mask]
        mu_nb = mv[nb_mask]
        k_nb = kv[nb_mask]
        # When μ=0, NB places all mass at 0
        zero_mu = mu_nb == 0
        part = np.empty_like(mu_nb)
        part[zero_mu] = np.where(k_nb[zero_mu] == 0, 1.0, 0.0)
        pos = ~zero_mu
        if np.any(pos):
            r_p = r[pos]
            mu_p = mu_nb[pos]
            k_p = k_nb[pos]
            # log C(k+r-1, k) = gammaln(k+r) - gammaln(k+1) - gammaln(r)
            log_p = (
                gammaln(k_p + r_p)
                - gammaln(k_p + 1.0)
                - gammaln(r_p)
                + r_p * np.log(r_p / (r_p + mu_p))
                + k_p * np.log(mu_p / (r_p + mu_p))
            )
            part[pos] = np.exp(log_p)
        result[nb_mask] = part

    out[valid] = result
    return out


def gamma_poisson_pmf(k: ArrayLike, mu: ArrayLike, alpha: ArrayLike) -> NDArray[np.floating]:
    """Alias of :func:`negative_binomial_pmf` (Gamma-Poisson mixture)."""
    return negative_binomial_pmf(k, mu, alpha)


def negative_binomial_variance(mu: ArrayLike, alpha: ArrayLike) -> NDArray[np.floating]:
    """Var = μ + α μ². Returns NaN where inputs are NaN."""
    mu_arr = _as_float_array(mu)
    alpha_arr = _as_float_array(alpha)
    _require_non_negative("mu", np.where(np.isnan(mu_arr), 0, mu_arr))
    _require_non_negative("alpha", np.where(np.isnan(alpha_arr), 0, alpha_arr))
    return mu_arr + alpha_arr * np.square(mu_arr)


def _check_lambda_pair(lambda_home: float, lambda_away: float, max_goals: int) -> None:
    for name, value in ("lambda_home", lambda_home), ("lambda_away", lambda_away):
        if not math.isfinite(value) or value < 0:
            raise DistributionError(f"{name} must be a finite number >= 0")
    if max_goals < 0:
        raise DistributionError("max_goals must be >= 0")


def _logsumexp(values: list[float]) -> float:
    m = max(values)
    if not math.isfinite(m):
        return m
    return m + math.log(sum(math.exp(v - m) for v in values))


ModelName = Literal["independent_poisson", "dixon_coles", "bivariate_poisson"]


def score_matrix_from_lambdas(
    lambda_home: float,
    lambda_away: float,
    *,
    model: ModelName = "dixon_coles",
    rho: float = 0.0,
    covariance: float = 0.0,
    max_goals: int = 10,
    renormalize: bool = True,
) -> tuple[NDArray[np.floating], float]:
    """Build a joint score matrix from a named dependence model."""
    if model == "independent_poisson":
        return independent_poisson_score_matrix(
            lambda_home, lambda_away, max_goals, renormalize=renormalize
        )
    if model == "dixon_coles":
        return dixon_coles_score_matrix(
            lambda_home, lambda_away, rho, max_goals, renormalize=renormalize
        )
    if model == "bivariate_poisson":
        # λ_H = λ1+λ3, λ_A = λ2+λ3, λ3=covariance
        if covariance < 0:
            raise DistributionError("bivariate Poisson covariance (lambda_3) must be >= 0")
        if covariance > min(lambda_home, lambda_away) + 1e-12:
            raise DistributionError(
                "lambda_3 cannot exceed both marginal means (λ1=λ_H-λ3 would be negative)"
            )
        lam1 = lambda_home - covariance
        lam2 = lambda_away - covariance
        return bivariate_poisson_score_matrix(
            lam1, lam2, covariance, max_goals, renormalize=renormalize
        )
    raise DistributionError(f"unknown score model {model!r}")
