"""Empirical-Bayes / conjugate-Bayesian shrinkage for sparse rates.

PROPRIETARY_FUTODDS implementations of classical hierarchical methods.
NOT_TRAINED / NOT_VALIDATED unless a walk-forward artifact says otherwise.
Not Futodds vendor formulas.
"""

from __future__ import annotations

import math
from fractions import Fraction

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.stats import gamma as gamma_dist


class ShrinkageError(ValueError):
    """Invalid shrinkage parameters."""


def _as_float(x: ArrayLike) -> NDArray[np.floating]:
    return np.asarray(x, dtype=float)


def shrink_toward_prior(
    observed: ArrayLike,
    n: ArrayLike,
    prior: ArrayLike,
    strength: ArrayLike,
) -> NDArray[np.floating]:
    """Posterior mean of a normal/Poisson-like shrinkage: (n*x + k*μ) / (n+k).

    ``strength`` is the prior pseudo-count k >= 0. ``n`` is the effective
    sample size. Units of ``observed`` and ``prior`` must match.
    """
    x = _as_float(observed)
    nn = _as_float(n)
    mu = _as_float(prior)
    k = _as_float(strength)
    x, nn, mu, k = np.broadcast_arrays(x, nn, mu, k)
    if np.any(~np.isfinite(nn) | ~np.isfinite(k) | (nn < 0) | (k < 0)):
        raise ShrinkageError("n and strength must be finite and >= 0")
    if np.any(((nn > 0) & ~np.isfinite(x)) | (((k > 0) | (nn == 0)) & ~np.isfinite(mu))):
        raise ShrinkageError("active observations and priors must be finite")
    both = (nn > 0) & (k > 0)
    # Do not multiply a missing value by zero: an inactive term is not data.
    sx, sk = np.where(both, nn, 1.0), np.where(both, k, 1.0)
    vx, vk = np.where(both, x, 0.0), np.where(both, mu, 0.0)
    with np.errstate(over="ignore", invalid="ignore", under="ignore"):
        den = sx + sk
        a, b = sx * vx, sk * vk
        total = a + b
        mixed = total / den
        tiny = np.finfo(float).tiny
        opposing = ((vx < 0) & (vk > 0)) | ((vx > 0) & (vk < 0))
        fallback = both & (opposing | ~np.isfinite(den) | ~np.isfinite(mixed) |
                           ((np.abs(a) < tiny) & (vx != 0)) |
                           ((np.abs(b) < tiny) & (vk != 0)))
    # An uncommon exact path prevents premature overflow or underflow of
    # intermediate products, or cancellation of the already-rounded products.
    if np.any(fallback):
        mixed = np.array(mixed, copy=True)
        for flat in np.flatnonzero(fallback):
            index = np.unravel_index(flat, mixed.shape)
            n0, k0, x0, m0 = (Fraction(float(val[index])) for val in (nn, k, x, mu))
            mixed[index] = float((n0 * x0 + k0 * m0) / (n0 + k0))
    return np.where(both, mixed, np.where(nn > 0, x, mu))


def empirical_bayes_k(team_means: ArrayLike, team_n: ArrayLike, *, min_n: int = 2) -> dict[str, float]:
    """Estimate a global shrinkage strength k from between/within variance.

    Uses a simple method-of-moments EB estimator:
        k ≈ σ²_within / max(τ²_between, eps)
    where within variance is pooled and between variance is the excess
    variance of team means.
    """
    m = _as_float(team_means)
    n = _as_float(team_n)
    mask = np.isfinite(m) & np.isfinite(n) & (n >= min_n)
    m, n = m[mask], n[mask]
    if m.size < 3:
        return {"k": float("nan"), "prior_mean": float("nan"), "n_groups": int(m.size)}
    prior = float(np.average(m, weights=n))
    # crude within variance around each mean is unknown; use variance of means
    # weighted by n, then method of moments for a Poisson-like rate.
    var_means = float(np.average((m - prior) ** 2, weights=n))
    # Poisson within contribution ≈ prior / n; residual is tau^2
    within = float(np.average(np.maximum(prior, 1e-6) / n, weights=n))
    tau2 = max(var_means - within, 0.0)
    k = (within * float(np.mean(n))) / tau2 if tau2 > 1e-12 else 1e6
    k = float(min(max(k, 0.5), 1e6))
    return {"k": k, "prior_mean": prior, "n_groups": int(m.size), "tau2": tau2, "within": within}


def gamma_poisson_posterior(
    goals: float,
    exposure: float,
    prior_shape: float,
    prior_rate: float,
) -> dict[str, float]:
    """Gamma prior (shape α, rate β) + Poisson likelihood → Gamma posterior.

    Mean rate μ has prior α/β. After observing ``goals`` in ``exposure``
    (typically matches), posterior is Gamma(α+goals, β+exposure).
    Predictive distribution is Negative-Binomial.
    """
    goals, exposure, prior_shape, prior_rate = map(float, (goals, exposure, prior_shape, prior_rate))
    if not all(map(math.isfinite, (goals, exposure, prior_shape, prior_rate))):
        raise ShrinkageError("goals, exposure and Gamma parameters must be finite")
    if goals < 0 or exposure < 0 or (exposure == 0 and goals != 0):
        raise ShrinkageError("nonnegative goals require compatible nonnegative exposure")
    if prior_shape <= 0 or prior_rate <= 0:
        raise ShrinkageError("prior_shape and prior_rate must be > 0")
    post_shape = prior_shape + goals
    post_rate = prior_rate + exposure
    if not (math.isfinite(post_shape) and math.isfinite(post_rate)):
        raise ShrinkageError("Gamma posterior parameters are outside float range")
    mean = post_shape / post_rate
    # Compute in two divisions: squaring a finite rate can overflow or
    # underflow even if the variance is representable.
    var = mean / post_rate
    scale = 1.0 / post_rate
    alpha_nb = 1.0 / post_shape
    pred_var = mean + var
    if not all(map(math.isfinite, (mean, var, scale, alpha_nb, pred_var))):
        raise ShrinkageError("Gamma posterior summaries are outside float range")
    # 95% equal-tail credible interval on the rate.
    lo = float(gamma_dist.ppf(0.025, a=post_shape, scale=scale))
    hi = float(gamma_dist.ppf(0.975, a=post_shape, scale=scale))
    if not (0 <= lo <= hi and math.isfinite(hi)):
        raise ShrinkageError("Gamma posterior quantiles are outside float range")
    # NegBin dispersion α_nb in the μ+αμ² convention: var = μ + μ²/shape
    # Predictive: NB with r=post_shape, p=post_rate/(post_rate+1) for unit exposure.
    pred_mean = mean
    return {
        "posterior_shape": float(post_shape),
        "posterior_rate": float(post_rate),
        "posterior_mean": float(mean),
        "posterior_variance": float(var),
        "credible_low": lo,
        "credible_high": hi,
        "predictive_mean": float(pred_mean),
        "predictive_variance": float(pred_var),
        "predictive_alpha": float(alpha_nb),
    }


def posterior_predictive_pmf(
    posterior_shape: float,
    posterior_rate: float,
    max_k: int = 10,
    *,
    exposure: float = 1.0,
) -> NDArray[np.floating]:
    """Gamma-Poisson predictive law conditional on the returned range 0..max_k."""
    from futodds.science.distributions import negative_binomial_pmf

    if any(not math.isfinite(x) or x <= 0 for x in (posterior_shape, posterior_rate, exposure)):
        raise ShrinkageError("posterior parameters and exposure must be finite and > 0")
    if isinstance(max_k, (bool, np.bool_)) or not isinstance(max_k, (int, np.integer)) or max_k < 0:
        raise ShrinkageError("max_k must be a nonnegative integer")
    sm, se = math.frexp(posterior_shape)
    rm, re = math.frexp(posterior_rate)
    em, ee = math.frexp(exposure)
    try:
        mu = math.ldexp((sm * em) / rm, se + ee - re)
    except OverflowError as exc:
        raise ShrinkageError("predictive mean exceeds representable range") from exc
    # var = mu + mu^2 / shape  => alpha = 1/shape
    alpha = 1.0 / posterior_shape
    if not math.isfinite(alpha):
        raise ShrinkageError("predictive dispersion exceeds representable range")
    ks = np.arange(0, max_k + 1)
    p = negative_binomial_pmf(ks, mu, alpha)
    s = float(p.sum())
    if not math.isfinite(s) or s <= 0:
        raise ShrinkageError("selected predictive range has no representable mass")
    return p / s


def hierarchical_team_rates(
    team_goals: ArrayLike,
    team_n: ArrayLike,
    *,
    league_prior: float | None = None,
    min_n: int = 1,
) -> dict[str, NDArray[np.floating] | float]:
    """Shrink each team's observed rate toward an EB league prior."""
    g = _as_float(team_goals)
    n = _as_float(team_n)
    if g.shape != n.shape:
        raise ShrinkageError("team_goals and team_n must match")
    if (not np.isfinite(g).all() or not np.isfinite(n).all()
            or np.any((g < 0) | (n < 0) | ((n == 0) & (g != 0)))):
        raise ShrinkageError("team counts and exposures must be finite, nonnegative and compatible")
    if league_prior is not None and (not math.isfinite(league_prior) or league_prior < 0):
        raise ShrinkageError("league_prior must be finite and nonnegative")
    with np.errstate(over="ignore"):
        raw = np.divide(g, n, out=np.full_like(g, np.nan), where=n > 0)
    if np.isinf(raw).any():
        raise ShrinkageError("observed team rate is outside float range")
    try:
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            eb = empirical_bayes_k(raw, n, min_n=max(min_n, 2))
    except FloatingPointError as error:
        raise ShrinkageError("league pooling statistics are outside float range") from error
    prior = float(league_prior) if league_prior is not None else float(eb["prior_mean"])
    k = float(eb["k"]) if math.isfinite(eb["k"]) else 8.0
    if not math.isfinite(prior):
        prior = 1.2
    # A team with no observations has no raw rate and must inherit the
    # league prior; zero multiplied by NaN would otherwise propagate NaN.
    scale = np.maximum(n, k)
    own, league_weight = n / scale, k / scale
    total = own + league_weight
    shrunk = np.where(n == 0, prior,
                      ((g / scale) / total) + (league_weight / total) * prior)
    if not np.isfinite(shrunk).all():
        raise ShrinkageError("shrunk team rate is outside float range")
    return {"rates": shrunk, "raw": raw, "prior": prior, "k": k, "n_groups": eb["n_groups"]}
