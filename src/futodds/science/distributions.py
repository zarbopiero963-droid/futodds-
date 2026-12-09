"""Proprietary PRE-MATCH count distributions.

Classical statistical models implemented by FUTODDS. None of these formulas
are attributed to the Futodds data vendor. Implementations are technical
only (IMPLEMENTED / NOT_TRAINED / NOT_VALIDATED).
"""

from __future__ import annotations

import math
from decimal import Decimal, localcontext
from sys import float_info
from typing import Literal

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.special import gammainc, gammaln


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


_LOG_2PI = math.log(2.0 * math.pi)


def _poisson_logpmf_large_count(
    k: NDArray[np.floating], lam: NDArray[np.floating],
) -> NDArray[np.floating]:
    """Log mass for represented binary64 counts >=16 and positive finite rates.

    Rearrange Stirling's formula around the nonnegative Poisson deviance.
    For nearly equal count/rate, use the atanh series in v=(k-lam)/(k+lam);
    subtracting two terms of order k*log(k) would lose the entire log mass.
    """
    with np.errstate(over="ignore", under="ignore"):
        diff = k - lam
        v = (0.5 * diff) / (0.5 * k + 0.5 * lam)
        near = np.abs(v) <= 0.25
        deviance = np.empty_like(k)
        if np.any(near):
            x = v[near]
            x2 = x * x
            # 2 atanh(v) = 2v + 2v^3/3 + ... . Keep the locally
            # exact rearrangement 2kv-(k-lam) = (k-lam)*v.
            series = np.full_like(x, 1.0 / 29.0)
            for denom in range(27, 2, -2):
                series = 1.0 / denom + x2 * series
            deviance[near] = diff[near] * x + (k[near] * (2.0 * x)) * x2 * series
        if np.any(~near):
            far_k, far_lam = k[~near], lam[~near]
            ratio = far_k / far_lam
            normal_ratio = np.isfinite(ratio) & (ratio >= np.finfo(float).tiny)
            log_ratio = np.empty_like(far_k)
            log_ratio[normal_ratio] = np.log(ratio[normal_ratio])
            log_ratio[~normal_ratio] = np.log(far_k[~normal_ratio]) - np.log(far_lam[~normal_ratio])
            # Overflow here can only be in the positive, far upper tail,
            # whose mass is already below the binary64 representable range.
            deviance[~near] = far_k * log_ratio - diff[~near]
        inv = 1.0 / k
        inv2 = inv * inv
        # Stirling correction through k**-13; for k>=16 the first omitted
        # term is smaller than the binary64 rounding error of the correction.
        correction = inv * (
            1.0 / 12.0 + inv2 * (-1.0 / 360.0 + inv2 * (
                1.0 / 1260.0 + inv2 * (-1.0 / 1680.0 + inv2 * (
                    1.0 / 1188.0 + inv2 * (-691.0 / 360360.0 + inv2 / 156.0)
                ))
            ))
        )
        return -deviance - 0.5 * (_LOG_2PI + np.log(k)) - correction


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
    small = pos & (kv < 16)
    large = pos & ~small
    with np.errstate(under="ignore"):
        if np.any(small):
            log_p = -lv[small] + kv[small] * np.log(lv[small]) - gammaln(kv[small] + 1.0)
            result[small] = np.exp(log_p)
        if np.any(large):
            result[large] = np.exp(_poisson_logpmf_large_count(kv[large], lv[large]))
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
    # Poisson P(X > k) = P(k+1, lambda), the regularized lower gamma.
    # Combine the two independent tails without subtracting nearly equal
    # numbers or changing any score-cell mass or grid normalization.
    shape = matrix.shape[0]
    if shape == 1:
        # Preserve subnormal P(X > 0) as well.
        home_tail = -math.expm1(-lambda_home)
        away_tail = -math.expm1(-lambda_away)
    else:
        home_tail = float(gammainc(shape, lambda_home))
        away_tail = float(gammainc(shape, lambda_away))
    larger, smaller = max(home_tail, away_tail), min(home_tail, away_tail)
    tail = larger + (1.0 - larger) * smaller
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


def _poisson_survival_raw(rate: float, cap: int) -> float:
    return -math.expm1(-rate) if cap == 0 else float(gammainc(cap + 1, rate))


def _union_mass(a: float, b: float) -> float:
    larger, smaller = max(a, b), min(a, b)
    return larger + (1.0 - larger) * smaller


def _decimal_poisson_survival(rate: Decimal, cap: int) -> Decimal:
    """Positive Poisson survival series for the exceptionally tiny tail path."""
    if not rate:
        return Decimal(0)
    k = cap + 1
    term = (-rate).exp() * rate**k / math.factorial(k)
    total = term
    while term:
        k += 1
        term *= rate / k
        updated = total + term
        if updated == total:
            return total
        total = updated
    return total


def _square_poisson_tail(home: float, away: float, cap: int) -> float:
    if cap == 0:
        return -math.expm1(-(home + away))
    tail = _union_mass(_poisson_survival_raw(home, cap), _poisson_survival_raw(away, cap))
    if tail <= float_info.min and (home or away):
        # scipy's gamma path can round a representable subnormal tail to zero.
        # Combine both disjoint contributions before rounding once to float.
        with localcontext() as ctx:
            ctx.prec = 100
            h, a = map(Decimal.from_float, (float(home), float(away)))
            hq = _decimal_poisson_survival(h, cap)
            aq = _decimal_poisson_survival(a, cap)
            return float(hq + (1 - hq) * aq)
    return tail


def _bivariate_small_tail(l1: float, l2: float, l3: float, cap: int) -> float:
    """Condition the omitted mass on the independent shared count X3."""
    if cap == 0:
        return -math.expm1(-(l1 + l2 + l3))
    if l3 == 0:
        return _square_poisson_tail(l1, l2, cap)
    shared = poisson_pmf_range(l3, cap)
    tail = math.fsum([_poisson_survival_raw(l3, cap)] + [
        p * _union_mass(_poisson_survival_raw(l1, cap - c), _poisson_survival_raw(l2, cap - c))
        for c, p in enumerate(shared)
    ])
    if tail <= float_info.min:
        # Rounded subnormal atoms are not a safe basis for this convolution.
        with localcontext() as ctx:
            ctx.prec = 100
            a, b, common = map(Decimal.from_float, (float(l1), float(l2), float(l3)))
            own = _decimal_poisson_survival(common, cap)
            p = (-common).exp()
            for c in range(cap + 1):
                u = _decimal_poisson_survival(a, cap - c)
                v = _decimal_poisson_survival(b, cap - c)
                own += p * (u + (1 - u) * v)
                p *= common / (c + 1)
            return float(own)
    return tail


def _conditioned_count_weights(mu: float, alpha: float, cap: int) -> NDArray[np.floating]:
    """Mode-anchored conditional Poisson/NB weights, without unconditioned P(0)."""
    weights = np.zeros(cap + 1, dtype=float)
    if not mu:
        weights[0] = 1.0
        return weights
    # Ratio P(k+1)/P(k) = (a + k*b)/(k+1), with a = μ/(1+αμ)
    # and b = αμ/(1+αμ). Compute without overflowing αμ, or k*b+a.
    product = float(alpha) * float(mu)
    if math.isinf(product):
        inv = 1.0 / alpha
        d = 1.0 + inv / mu
        a, b = inv / d, 1.0 / d
    else:
        d = 1.0 + product
        a, b = mu / d, product / d

    def ratio(k: int) -> float:
        return a / (k + 1) + b * (k / (k + 1))

    lo, hi = 0, cap
    if a > 1.0:
        # For a>1 and b<=1 the adjacent ratio is decreasing; find the
        # first step <=1, or use the upper boundary as the bounded mode.
        while lo < hi:
            mid = (lo + hi) // 2
            if ratio(mid) > 1.0:
                lo = mid + 1
            else:
                hi = mid
    mode = lo
    weights[mode] = 1.0
    for k in range(mode - 1, -1, -1):
        weights[k] = float(weights[k + 1]) / ratio(k)
    for k in range(mode, cap):
        weights[k + 1] = float(weights[k]) * ratio(k)
    return weights / float(weights.sum())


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
    if rho == 0:
        # Keep the independent matrix bit-for-bit while evaluating its tail
        # on the correct side of the subnormal boundary.
        matrix, _ = independent_poisson_score_matrix(
            lambda_home, lambda_away, max_goals, renormalize=renormalize
        )
        return matrix, _square_poisson_tail(lambda_home, lambda_away, max_goals)
    base, _ = independent_poisson_score_matrix(
        lambda_home, lambda_away, max_goals, renormalize=False
    )
    ii = np.arange(max_goals + 1)[:, None]
    jj = np.arange(max_goals + 1)[None, :]
    tau = dixon_coles_tau(ii, jj, lambda_home, lambda_away, rho)
    matrix = base * tau
    if max_goals >= 1:
        # All four modified cells are inside; their corrections sum to zero.
        tail = _square_poisson_tail(lambda_home, lambda_away, max_goals)
    else:
        # Only (0,0) is inside. Its DC correction has opposite sign to the
        # tail correction; factor P(1,1) without forming an overflowing λhλa.
        p11 = (lambda_home * math.exp(-lambda_home)) * (lambda_away * math.exp(-lambda_away))
        tail = _square_poisson_tail(lambda_home, lambda_away, 0) + rho * p11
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

    complement = 1.0 - float(matrix.sum())
    # Complement is well-conditioned for a substantial omitted mass. Near
    # coverage=1, use the direct positive conditional sum instead.
    tail = (complement if complement >= 0.125 else
            _bivariate_small_tail(lambda_1, lambda_2, lambda_3, max_goals))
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
        alpha_nb = av[nb_mask]
        mu_nb = mv[nb_mask]
        k_nb = kv[nb_mask]
        # When μ=0, NB places all mass at 0
        zero_mu = mu_nb == 0
        part = np.empty_like(mu_nb)
        part[zero_mu] = np.where(k_nb[zero_mu] == 0, 1.0, 0.0)
        pos = ~zero_mu
        if np.any(pos):
            a, m, k_pos = alpha_nb[pos], mu_nb[pos], k_nb[pos]
            small = k_pos <= 256
            log_p = np.empty_like(m)
            if np.any(small):
                # Cancel alpha analytically before evaluating the count
                # coefficient. Gamma differences lose all precision near
                # alpha=0, and 1/alpha can overflow for subnormal alpha.
                a_s, m_s, k_s = a[small], m[small], k_pos[small]
                log_a, log_m = np.log(a_s), np.log(m_s)
                z = log_a + log_m
                log_den = np.logaddexp(0.0, z)
                # log1p(alpha * mu)/alpha tends to mu. Below exp(-37)
                # the correction is below binary64 relative resolution.
                base = m_s.copy()
                outside_limit = z > -37.0
                base[outside_limit] = log_den[outside_limit] / a_s[outside_limit]
                value = k_s * (log_m - log_den) - gammaln(k_s + 1.0) - base
                for j in range(1, int(k_s.max())):
                    contributes = k_s > j
                    value[contributes] += np.logaddexp(0.0, log_a[contributes] + math.log(j))
                log_p[small] = value
            if np.any(~small):
                # Existing general-count path. The stable finite product
                # above is bounded to keep the runtime independent of
                # arbitrarily large count values.
                r_p = 1.0 / a[~small]
                mu_p, k_p = m[~small], k_pos[~small]
                log_p[~small] = (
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



def skellam_pmf(k: ArrayLike, mu1: ArrayLike, mu2: ArrayLike) -> NDArray[np.floating]:
    """P(K=k) for K = X-Y, X~Poisson(μ1), Y~Poisson(μ2), independent.

    The positive-rate branch uses the SciPy implementation, avoiding
    intermediate overflow from direct unscaled Bessel multiplication.
    """
    from scipy.stats import skellam

    k_arr = np.asarray(k)
    mu1_arr = _as_float_array(mu1)
    mu2_arr = _as_float_array(mu2)
    _require_non_negative("mu1", np.where(np.isnan(mu1_arr), 0, mu1_arr))
    _require_non_negative("mu2", np.where(np.isnan(mu2_arr), 0, mu2_arr))
    k_b, m1_b, m2_b = np.broadcast_arrays(k_arr, mu1_arr, mu2_arr)
    out = np.full(k_b.shape, np.nan, dtype=float)
    valid = np.isfinite(m1_b) & np.isfinite(m2_b)
    # k must be integer-valued
    k_flat = np.asarray(k_b, dtype=float)
    intish = np.isfinite(k_flat) & (k_flat == np.rint(k_flat))
    valid = valid & intish
    if not np.any(valid):
        return out
    kk = k_flat[valid]
    a = m1_b[valid]
    b = m2_b[valid]
    part = np.zeros(kk.shape, dtype=float)
    both0 = (a == 0) & (b == 0)
    part[both0] = (kk[both0] == 0).astype(float)
    rest = ~both0
    if np.any(rest):
        aa, bb, kv = a[rest], b[rest], kk[rest]
        # Handle zeros carefully
        term = np.zeros(kv.shape, dtype=float)
        mask_a0 = aa == 0
        mask_b0 = bb == 0
        mask_nz = ~mask_a0 & ~mask_b0
        # If mu1=0, K = -Y, P(K=k)=Poisson(mu2).pmf(-k) for k<=0
        if np.any(mask_a0):
            kn = kv[mask_a0]
            out_a = np.zeros(kn.shape, dtype=float)
            ok = kn <= 0
            if np.any(ok):
                out_a[ok] = poisson_pmf(-kn[ok], bb[mask_a0][ok])
            term[mask_a0] = out_a
        if np.any(mask_b0):
            kn = kv[mask_b0]
            out_b = np.zeros(kn.shape, dtype=float)
            ok = kn >= 0
            if np.any(ok):
                out_b[ok] = poisson_pmf(kn[ok], aa[mask_b0][ok])
            term[mask_b0] = out_b
        if np.any(mask_nz):
            aa2, bb2, kv2 = aa[mask_nz], bb[mask_nz], kv[mask_nz]
            term[mask_nz] = skellam.pmf(kv2, aa2, bb2)
            if np.any(~np.isfinite(term[mask_nz])):
                raise DistributionError("Skellam PMF did not converge for finite positive rates")
        part[rest] = term
    out[valid] = part
    return out


def _validate_mixture_weight(pi: ArrayLike, *, name: str = "pi") -> None:
    """Validate a mixture weight with explicit precedence.

    Checks run in this order; the first match raises (except NaN):

    1. NaN  — no raise; NaN is propagated by the caller (same policy as lam).
    2. +inf — raise DistributionError
    3. -inf — raise DistributionError
    4. finite values outside [0, 1] — raise DistributionError

    Finite values in [0, 1] are accepted.  This order avoids the previous
    operator-precedence bug ``(pi < 0) | (pi > 1) & isfinite(pi)``, which
    let ±inf slip through as if they were in-domain.
    """
    arr = np.asarray(pi, dtype=float)
    if arr.size == 0:
        return
    if np.any(np.isposinf(arr)):
        raise DistributionError(f"{name} must be finite (got +inf)")
    if np.any(np.isneginf(arr)):
        raise DistributionError(f"{name} must be finite (got -inf)")
    finite = np.isfinite(arr)
    if np.any(finite & ((arr < 0.0) | (arr > 1.0))):
        raise DistributionError(f"{name} must be in [0, 1]")


def zero_inflated_poisson_pmf(k: ArrayLike, lam: ArrayLike, pi: ArrayLike) -> NDArray[np.floating]:
    """ZIP: P(0)=π+(1-π)e^{-λ}; P(k)= (1-π) Poisson(k|λ) for k>0. π∈[0,1]."""
    k_arr = np.asarray(k)
    lam_arr = _as_float_array(lam)
    pi_arr = _as_float_array(pi)
    _require_non_negative("lam", np.where(np.isnan(lam_arr), 0, lam_arr))
    _validate_mixture_weight(pi_arr, name="pi")
    k_b, l_b, p_b = np.broadcast_arrays(k_arr, lam_arr, pi_arr)
    poiss = poisson_pmf(k_b, l_b)
    k_f = np.asarray(k_b, dtype=float)
    is_zero = np.isclose(k_f, 0.0, atol=1e-12)
    out = (1.0 - p_b) * poiss
    out = np.where(is_zero, p_b + out, out)
    out = np.where(np.isfinite(l_b) & np.isfinite(p_b), out, np.nan)
    return out


def independent_negative_binomial_score_matrix(
    mu_home: float,
    mu_away: float,
    alpha_home: float,
    alpha_away: float,
    max_goals: int = 10,
    *,
    renormalize: bool = True,
) -> tuple[NDArray[np.floating], float]:
    """Independent Gamma-Poisson / NegBin joint score matrix."""
    _check_lambda_pair(mu_home, mu_away, max_goals)
    if alpha_home < 0 or alpha_away < 0 or not math.isfinite(alpha_home) or not math.isfinite(alpha_away):
        raise DistributionError("alpha parameters must be finite and >= 0")
    ks = np.arange(0, max_goals + 1)
    ph = negative_binomial_pmf(ks, mu_home, alpha_home)
    pa = negative_binomial_pmf(ks, mu_away, alpha_away)
    mat = np.outer(ph, pa)
    tail = max(0.0, 1.0 - float(mat.sum()))
    if renormalize:
        s = float(mat.sum())
        if s <= 0:
            raise DistributionError("negative binomial score matrix has zero mass")
        mat = mat / s
    return mat, tail


# Correct-score reporting grid: 0-0..4-4 plus any-other home/away/draw.
CS_EXACT_MAX = 4
CS_LABELS: tuple[str, ...] = tuple(
    f"{h}-{a}" for h in range(CS_EXACT_MAX + 1) for a in range(CS_EXACT_MAX + 1)
) + ("AOH", "AOA", "AOD")


def correct_score_grid_from_matrix(matrix: ArrayLike) -> NDArray[np.floating]:
    """Collapse a joint score matrix onto the 0-0..4-4 + AOH/AOA/AOD grid (28 bins)."""
    mat = np.asarray(matrix, dtype=float)
    if mat.ndim != 2 or mat.shape[0] < 1 or mat.shape[1] < 1:
        raise DistributionError("matrix must be a 2-d score array")
    if np.any(mat < -1e-12):
        raise DistributionError("score matrix cannot contain negative probabilities")
    out = np.zeros(len(CS_LABELS), dtype=float)
    hmax, amax = mat.shape
    for h in range(min(hmax, CS_EXACT_MAX + 1)):
        for a in range(min(amax, CS_EXACT_MAX + 1)):
            out[h * (CS_EXACT_MAX + 1) + a] = mat[h, a]
    aoh = aoa = aod = 0.0
    for h in range(hmax):
        for a in range(amax):
            if h <= CS_EXACT_MAX and a <= CS_EXACT_MAX:
                continue
            if h > a:
                aoh += mat[h, a]
            elif h < a:
                aoa += mat[h, a]
            else:
                aod += mat[h, a]
    out[25] = aoh
    out[26] = aoa
    out[27] = aod
    s = float(out.sum())
    if s <= 0:
        raise DistributionError("correct-score grid has zero mass")
    return out / s


def correct_score_outcome_index(home_goals: int, away_goals: int) -> int:
    """Return the 28-bin index of an observed full-time score."""
    if home_goals < 0 or away_goals < 0:
        raise DistributionError("goals must be >= 0")
    if home_goals <= CS_EXACT_MAX and away_goals <= CS_EXACT_MAX:
        return int(home_goals * (CS_EXACT_MAX + 1) + away_goals)
    if home_goals > away_goals:
        return 25
    if home_goals < away_goals:
        return 26
    return 27


def team_goal_pmf(mu: float, *, model: str = "poisson", alpha: float = 0.0, max_goals: int = 10) -> NDArray[np.floating]:
    """Marginal team goal PMF on 0..max_goals (renormalized truncated)."""
    if model not in {"poisson", "negbin", "gamma_poisson"}:
        raise DistributionError(f"unknown team goal model {model!r}")
    if not math.isfinite(mu) or mu < 0:
        raise DistributionError("team goal mean must be finite and >= 0")
    if (isinstance(max_goals, (bool, np.bool_)) or not isinstance(max_goals, (int, np.integer))
            or max_goals < 0):
        raise DistributionError("max_goals must be a nonnegative integer")
    if model != "poisson" and (not math.isfinite(alpha) or alpha < 0):
        raise DistributionError("dispersion must be finite and >= 0")
    ks = np.arange(0, max_goals + 1)
    with np.errstate(over="ignore", under="ignore", invalid="ignore", divide="ignore"):
        if model == "poisson":
            p = poisson_pmf(ks, mu)
        else:
            p = negative_binomial_pmf(ks, mu, alpha)
    s = float(np.sum(p))
    if not math.isfinite(s) or s < float_info.min:
        return _conditioned_count_weights(mu, 0.0 if model == "poisson" else alpha, max_goals)
    return p / s
