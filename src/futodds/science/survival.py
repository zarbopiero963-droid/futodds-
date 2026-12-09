"""PRE-MATCH survival, hazard and Bayesian-update models (PL-15).

Standard statistical formulas. Not Futodds vendor formulas.
Slots: 67, 70, 74, 75, 76, 77.
"""

from __future__ import annotations

import math
from fractions import Fraction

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


def _times(time):
    t = as_float_array(time)
    if np.any((t < 0) | np.isinf(t)):
        raise ScienceBatch2Error("time must be finite >= 0 or missing")
    return t


def exponential_hazard_model(
    time: ArrayLike,
    rate: float,
) -> dict[str, NDArray[np.floating]]:
    """Slot 74 — Exponential hazard h(t)=λ, S(t)=e^{-λt}, F(t)=1-S(t), H(t)=λt."""
    if not math.isfinite(rate) or rate < 0:
        raise ScienceBatch2Error("rate must be finite and >= 0")
    t = _times(time)
    with np.errstate(over="ignore", under="ignore", invalid="ignore"):
        cum = rate * t
        surv = np.exp(-cum)
        cdf = -np.expm1(-cum)
        if rate == 0.0:
            pdf = np.where(np.isnan(t), np.nan, 0.0)
        else:
            pdf = np.where(t == 0.0, rate, np.exp(math.log(rate) - cum))
    haz = np.where(np.isnan(t), np.nan, rate)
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
    t = _times(time)
    with np.errstate(over="ignore", under="ignore", divide="ignore", invalid="ignore"):
        ratio = t / scale
        log_ratio = np.where((ratio > 0) & np.isfinite(ratio), np.log(ratio),
                             np.log(t) - math.log(scale))
        # A rounded quotient near one can lose most of its fractional part.
        # The subtraction is exact in this range (Sterbenz's lemma).
        near_one = (ratio >= 0.9375) & (ratio <= 1.0625)
        np.log1p((t - scale) / scale, out=log_ratio, where=near_one)
        cum = np.exp(shape * log_ratio)
        surv = np.exp(-cum)
        cdf = -np.expm1(-cum)
        log_haz = math.log(shape) - math.log(scale) + (shape - 1.0) * log_ratio
        haz = np.exp(log_haz)
        pdf = np.where(np.isposinf(cum), 0.0, np.exp(log_haz - cum))
    at_zero = (0.0 if shape > 1.0 else (math.inf if shape < 1.0 else 1.0 / scale))
    haz = np.where(t == 0.0, at_zero, haz)
    pdf = np.where(t == 0.0, at_zero, pdf)
    return {"hazard": haz, "survival": surv, "cdf": cdf, "cumulative_hazard": cum, "pdf": pdf}


def _exp_or_inf(x: float) -> float:
    try:
        return math.exp(x)
    except OverflowError:
        return math.inf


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
        log_scale = math.log(scale)
        inverse = 1.0 / shape
        median = _exp_or_inf(log_scale + math.log(math.log(2.0)) * inverse)
        # E[T] = λ Γ(1+1/k); evaluate the scale in log space before exp.
        try:
            mean = _exp_or_inf(log_scale + math.lgamma(1.0 + inverse))
        except OverflowError:
            mean = math.inf
    else:
        raise ScienceBatch2Error("family must be 'exponential' or 'weibull'")
    return {
        "family": family,
        "curves": curves,
        "median_lifetime": float(median),
        "mean_lifetime": float(mean),
    }


def _round_tiny_exposure_below_leading(leading: Fraction) -> float:
    """Round a tiny dyadic leading term with a strictly negative correction.

    At subnormal total exposure the relative correction is below 2**-1022;
    the exact binary64 input products cannot be that close to a midpoint
    without being at the midpoint. A sum of nonnegative input rates can
    have more significant bits, however; see its separate CDF path.
    """
    rounded = float(leading)
    if rounded > leading:
        previous = math.nextafter(rounded, 0.0)
        if leading == (Fraction(rounded) + Fraction(previous)) / 2:
            return previous
    return rounded


def competing_risks_cif(
    time: ArrayLike,
    rates: ArrayLike,
) -> dict[str, NDArray[np.floating]]:
    """Slot 77 — Competing-risks cumulative incidence under constant hazards.

    Cause-specific hazards λ_j > 0 (or >= 0), overall λ=Σ λ_j,
    CIF_j(t) = (λ_j/λ) (1-e^{-λ t}) for λ>0, else 0.
    CIF sums to the event CDF; P(no event)=e^{-λ t}.
    """
    t = _times(time)
    lam = as_float_array(rates).reshape(-1)
    if lam.size < 1:
        raise ScienceBatch2Error("need at least one cause-specific rate")
    if np.any(~np.isfinite(lam)) or np.any(lam < 0):
        raise ScienceBatch2Error("cause-specific rates must be finite and >= 0")
    scale = float(lam.max())
    if scale == 0:
        one = np.where(np.isnan(t), np.nan, 1.0)
        zero = np.where(np.isnan(t), np.nan, 0.0)
        return {"cif": np.broadcast_to(zero, (lam.size,) + t.shape).copy(),
                "event_cdf": zero, "survival": one, "rates": lam}
    scaled = lam / scale
    total_scaled = math.fsum(scaled)
    # Represent total*t without requiring the unscaled sum to fit at t=0
    # or at subnormal times.
    tm, te = np.frexp(t)
    sm, se = math.frexp(scale)
    with np.errstate(over="ignore", under="ignore", invalid="ignore"):
        exposure = np.ldexp((tm * sm) * total_scaled, te + se)
        event_cdf = -np.expm1(-exposure)
        surv = np.exp(-exposure)
    shares = scaled / total_scaled
    cif = shares[(...,) + (None,) * t.ndim] * event_cdf
    # In the extremely small-exposure regime CIF_j = (lambda_j*t) * phi(x),
    # phi(x) = -expm1(-x)/x = 1 - x/2 + ..., x = total*t. Computing it
    # from the already rounded subnormal event CDF can erase entire causes.
    # Compute each leading term from the exact input product, accounting
    # for the strictly negative correction at a representable midpoint.
    tiny = (t > 0) & (exposure <= np.finfo(float).tiny)
    if np.any(tiny):
        indices = [index if t.ndim else ()
                   for index in zip(*np.nonzero(np.atleast_1d(tiny)))]
        for idx in indices:
            time_exact = Fraction(float(t[idx]))
            for cause, rate in enumerate(lam):
                if rate > 0:
                    cif[(cause,) + idx] = _round_tiny_exposure_below_leading(
                        Fraction(float(rate)) * time_exact
                    )
    return {"cif": cif, "event_cdf": event_cdf, "survival": surv, "rates": lam}
