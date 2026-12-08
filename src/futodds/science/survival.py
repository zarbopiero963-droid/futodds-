"""PRE-MATCH survival, hazard and Bayesian-update models (PL-15).

Standard statistical formulas. Not Futodds vendor formulas.
Slots: 67, 70, 74, 75, 76, 77.
"""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

from futodds.science.batch2_common import (
    ScienceBatch2Error,
    as_float_array,
)
from futodds.science.shrinkage import gamma_poisson_posterior


def dynamic_bayesian_update(
    goals: ArrayLike,
    exposures: ArrayLike,
    *,
    prior_shape: float = 1.0,
    prior_rate: float = 1.0,
) -> dict[str, NDArray[np.floating]]:
    """Slot 67 — Dynamic Bayesian Model: sequential Gamma-Poisson updates.

    After each finished match t with goals y_t and exposure e_t (typically 1):

        α_t = α_{t-1} + y_t,   β_t = β_{t-1} + e_t,   λ̂_t = α_t / β_t

    Acceptance: the last mean equals (α0+sum y)/(β0+sum e); NaN matches are
    skipped; all posterior means stay > 0 when the prior is > 0.
    """
    y = as_float_array(goals).reshape(-1)
    e = as_float_array(exposures).reshape(-1)
    if y.size != e.size or y.size == 0:
        raise ScienceBatch2Error("goals and exposures must be non-empty and aligned")
    if np.any(np.isinf(y) | np.isinf(e) | (y < 0) | (e <= 0)):
        raise ScienceBatch2Error("goals must be finite >= 0 and exposure finite > 0, or missing")
    if not math.isfinite(prior_shape) or prior_shape <= 0 or not math.isfinite(prior_rate) or prior_rate <= 0:
        raise ScienceBatch2Error("Gamma prior shape and rate must be finite and > 0")
    n = y.size
    means = np.full(n, np.nan, dtype=float)
    shapes = np.full(n, np.nan, dtype=float)
    rates = np.full(n, np.nan, dtype=float)
    a, b = float(prior_shape), float(prior_rate)
    for t in range(n):
        if np.isfinite(y[t]) and np.isfinite(e[t]):
            post = gamma_poisson_posterior(
                float(y[t]), float(e[t]), prior_shape=a, prior_rate=b
            )
            a = float(post["posterior_shape"])
            b = float(post["posterior_rate"])
            means[t] = float(post["posterior_mean"])
        else:
            means[t] = a / b
        if not math.isfinite(float(means[t])) or means[t] <= 0:
            raise ScienceBatch2Error("posterior mean exceeds representable range")
        shapes[t] = a
        rates[t] = b
    return {"posterior_mean": means, "posterior_shape": shapes, "posterior_rate": rates}


def market_aware_bayesian_update(
    prior: ArrayLike,
    market: ArrayLike,
    *,
    market_strength: float = 1.0,
) -> NDArray[np.floating]:
    """Slot 70 — Market-Aware Bayesian Update of a categorical (1X2) prior.

    Logarithmic opinion pool of the model prior and the market simplex
    with non-negative strength ``κ = market_strength``:

        α = κ / (1 + κ)
        posterior ∝ prior^{1-α} * market^{α}

    κ=0 leaves the normalized prior unchanged. For κ>0, structural
    zeros are preserved outside the common support; disjoint support
    is undefined. As κ→∞ the pool approaches market mass conditional
    on common support. Equal distributions are a fixed point.

    Acceptance: output is a simplex; market_strength=0 recovers the prior;
    identical prior and market is a fixed point.
    """
    p, m = as_float_array(prior), as_float_array(market)
    if (p.ndim != 1 or p.shape != m.shape or p.size == 0
            or not np.all(np.isfinite(p)) or not np.all(np.isfinite(m))
            or np.any(p < 0) or np.any(m < 0) or p.max() <= 0 or m.max() <= 0):
        raise ScienceBatch2Error("prior and market must be finite nonnegative mass vectors of equal shape")
    if not math.isfinite(market_strength) or market_strength < 0:
        raise ScienceBatch2Error("market_strength must be finite and >= 0")
    if market_strength == 0.0:
        scaled = p / p.max()
        return scaled / scaled.sum()
    support = (p > 0) & (m > 0)
    if not support.any():
        raise ScienceBatch2Error("prior and market have disjoint support")
    own_weight = 1.0 / (1.0 + market_strength)
    market_weight = market_strength / (1.0 + market_strength)
    # Raw masses and normalized masses give identical log-pool ratios;
    # retaining raw masses preserves the intersection even near underflow.
    log_post = own_weight * np.log(p[support]) + market_weight * np.log(m[support])
    post = np.zeros_like(p)
    post[support] = np.exp(log_post - np.max(log_post))
    return post / post.sum()


def exponential_hazard_model(
    time: ArrayLike,
    rate: float,
) -> dict[str, NDArray[np.floating]]:
    """Slot 74 — Exponential hazard h(t)=λ, S(t)=e^{-λt}, F(t)=1-S(t), H(t)=λt."""
    if not math.isfinite(rate) or rate < 0:
        raise ScienceBatch2Error("rate must be finite and >= 0")
    t = as_float_array(time)
    if np.any(t[np.isfinite(t)] < 0):
        raise ScienceBatch2Error("time must be >= 0")
    cum = rate * t
    surv = np.exp(-cum)
    cdf = -np.expm1(-cum)
    haz = np.full(t.shape, rate, dtype=float)
    haz = np.where(np.isfinite(t), haz, np.nan)
    pdf = rate * surv
    return {"hazard": haz, "survival": surv, "cdf": cdf, "cumulative_hazard": cum, "pdf": pdf}


def weibull_hazard_model(
    time: ArrayLike,
    *,
    shape: float,
    scale: float,
) -> dict[str, NDArray[np.floating]]:
    """Slot 75 — Weibull hazard h(t)=(k/λ)(t/λ)^{k-1}, S=exp(-(t/λ)^k).

    ``shape`` is k>0, ``scale`` is λ>0 (standard Weibull).
    """
    if not math.isfinite(shape) or shape <= 0 or not math.isfinite(scale) or scale <= 0:
        raise ScienceBatch2Error("Weibull shape and scale must be finite and > 0")
    t = as_float_array(time)
    if np.any(t[np.isfinite(t)] < 0):
        raise ScienceBatch2Error("time must be >= 0")
    z = t / scale
    cum = np.power(z, shape)
    surv = np.exp(-cum)
    # h(0) is 0 for k>1, inf for k<1, 1/λ for k=1
    with np.errstate(divide="ignore", invalid="ignore"):
        haz = (shape / scale) * np.power(z, shape - 1.0)
    haz = np.where(t == 0.0, (0.0 if shape > 1.0 else (math.inf if shape < 1.0 else 1.0 / scale)), haz)
    cdf = -np.expm1(-cum)
    pdf = haz * surv
    pdf = np.where(np.isfinite(t), pdf, np.nan)
    return {"hazard": haz, "survival": surv, "cdf": cdf, "cumulative_hazard": cum, "pdf": pdf}


def survival_analysis(
    time: ArrayLike,
    *,
    family: str = "exponential",
    rate: float | None = None,
    shape: float | None = None,
    scale: float | None = None,
) -> dict[str, object]:
    """Slot 76 — Survival Analysis: S, F, H, median lifetime for a named family.

    Distinct from slots 74/75 (which return the raw curves). This entry point
    also reports the median lifetime t_{1/2} = S^{-1}(0.5) and mean lifetime
    when it exists.

    Exponential median = ln(2)/λ; Weibull median = λ (ln 2)^{1/k}.
    """
    family = family.lower().strip()
    t = as_float_array(time)
    if family == "exponential":
        if rate is None:
            raise ScienceBatch2Error("rate is required for the exponential family")
        curves = exponential_hazard_model(t, rate)
        median = (math.log(2.0) / rate) if rate > 0 else math.inf
        mean = (1.0 / rate) if rate > 0 else math.inf
    elif family == "weibull":
        if shape is None or scale is None:
            raise ScienceBatch2Error("shape and scale are required for the Weibull family")
        curves = weibull_hazard_model(t, shape=shape, scale=scale)
        median = scale * (math.log(2.0) ** (1.0 / shape))
        # E[T] = λ Γ(1+1/k)
        from math import gamma
        mean = scale * gamma(1.0 + 1.0 / shape)
    else:
        raise ScienceBatch2Error("family must be 'exponential' or 'weibull'")
    return {
        "family": family,
        "curves": curves,
        "median_lifetime": float(median),
        "mean_lifetime": float(mean),
    }


def competing_risks_cif(
    time: ArrayLike,
    rates: ArrayLike,
) -> dict[str, NDArray[np.floating]]:
    """Slot 77 — Competing-risks cumulative incidence under constant hazards.

    Cause-specific hazards λ_j > 0 (or >= 0), overall λ=Σ λ_j,
    CIF_j(t) = (λ_j/λ) (1-e^{-λ t}) for λ>0, else 0.
    CIF sums to the event CDF; P(no event)=e^{-λ t}.
    """
    t = as_float_array(time)
    lam = as_float_array(rates).reshape(-1)
    if lam.size < 1:
        raise ScienceBatch2Error("need at least one cause-specific rate")
    if np.any(~np.isfinite(lam)) or np.any(lam < 0):
        raise ScienceBatch2Error("cause-specific rates must be finite and >= 0")
    if np.any(t[np.isfinite(t)] < 0):
        raise ScienceBatch2Error("time must be >= 0")
    total = float(lam.sum())
    exposure = total * t
    event_cdf = -np.expm1(-exposure)
    surv = np.exp(-exposure)
    if total == 0.0:
        cifs = np.zeros((lam.size, t.size if t.ndim else 1), dtype=float)
        if t.ndim == 0:
            cifs = cifs.reshape(lam.size)
        else:
            cifs = np.zeros((lam.size,) + t.shape, dtype=float)
        return {"cif": cifs, "event_cdf": event_cdf, "survival": surv, "rates": lam}
    shares = lam / total
    cif = shares[(...,) + (None,) * t.ndim] * event_cdf
    return {"cif": cif, "event_cdf": event_cdf, "survival": surv, "rates": lam}
