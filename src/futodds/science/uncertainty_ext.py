"""PRE-MATCH uncertainty summaries (PL-15).

Five distinct scientific objects: a credible *interval*, a posterior
dispersion scalar, a Poisson-λ interval, a team-strength interval, and a
Dirichlet market-probability covariance.
Slots: 275, 276, 277, 278, 279.
Already-implemented bootstrap CI / uncertainty engines are not reused as
catalog symbols here.
"""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.stats import beta as beta_dist, gamma as gamma_dist, norm

from futodds.science.batch2_common import ScienceBatch2Error, as_float_array, clip_simplex


def bayesian_credible_interval(
    family: str,
    *,
    level: float = 0.95,
    shape: float | None = None,
    rate: float | None = None,
    alpha: float | None = None,
    beta: float | None = None,
    mean: float | None = None,
    std: float | None = None,
) -> dict[str, float]:
    """Slot 275 — equal-tail Bayesian credible interval for a named posterior.

    Families: 'gamma' (shape, rate), 'beta' (alpha, beta), 'normal' (mean, std).
    ``level`` is 1-α, in (0, 1). Acceptance: a 95% Gamma interval contains
    the mean; level=0.5 is strictly narrower than level=0.95.
    """
    if not math.isfinite(level) or not (0.0 < level < 1.0):
        raise ScienceBatch2Error("level must be in (0, 1)")
    lo_q, hi_q = (1.0 - level) / 2.0, 1.0 - (1.0 - level) / 2.0
    fam = family.lower().strip()
    if fam == "gamma":
        if shape is None or rate is None or shape <= 0 or rate <= 0:
            raise ScienceBatch2Error("gamma family requires shape>0 and rate>0")
        lo = float(gamma_dist.ppf(lo_q, a=shape, scale=1.0 / rate))
        hi = float(gamma_dist.ppf(hi_q, a=shape, scale=1.0 / rate))
        centre = shape / rate
    elif fam == "beta":
        if alpha is None or beta is None or alpha <= 0 or beta <= 0:
            raise ScienceBatch2Error("beta family requires alpha>0 and beta>0")
        lo = float(beta_dist.ppf(lo_q, a=alpha, b=beta))
        hi = float(beta_dist.ppf(hi_q, a=alpha, b=beta))
        centre = alpha / (alpha + beta)
    elif fam == "normal":
        if mean is None or std is None or std <= 0 or not math.isfinite(mean):
            raise ScienceBatch2Error("normal family requires finite mean and std>0")
        lo = float(norm.ppf(lo_q, loc=mean, scale=std))
        hi = float(norm.ppf(hi_q, loc=mean, scale=std))
        centre = mean
    else:
        raise ScienceBatch2Error("family must be gamma, beta or normal")
    return {"family": fam, "level": float(level), "low": lo, "high": hi, "centre": float(centre)}


def posterior_uncertainty(
    family: str,
    *,
    shape: float | None = None,
    rate: float | None = None,
    alpha: float | None = None,
    beta: float | None = None,
    mean: float | None = None,
    std: float | None = None,
) -> dict[str, float]:
    """Slot 276 — Posterior Uncertainty: std and coefficient of variation.

    Distinct from slot 275 (interval endpoints). CV = std / |mean|.
    """
    fam = family.lower().strip()
    if fam == "gamma":
        if shape is None or rate is None or shape <= 0 or rate <= 0:
            raise ScienceBatch2Error("gamma family requires shape>0 and rate>0")
        mu, var = shape / rate, shape / (rate ** 2)
    elif fam == "beta":
        if alpha is None or beta is None or alpha <= 0 or beta <= 0:
            raise ScienceBatch2Error("beta family requires alpha>0 and beta>0")
        mu = alpha / (alpha + beta)
        var = (alpha * beta) / (((alpha + beta) ** 2) * (alpha + beta + 1.0))
    elif fam == "normal":
        if mean is None or std is None or std < 0 or not math.isfinite(mean):
            raise ScienceBatch2Error("normal family requires finite mean and std>=0")
        mu, var = mean, std ** 2
    else:
        raise ScienceBatch2Error("family must be gamma, beta or normal")
    sigma = math.sqrt(var)
    cv = (sigma / abs(mu)) if abs(mu) > 0 else float("nan")
    return {"family": fam, "mean": float(mu), "std": float(sigma), "variance": float(var), "cv": float(cv)}


def lambda_uncertainty(
    posterior_shape: float,
    posterior_rate: float,
    *,
    level: float = 0.95,
) -> dict[str, float]:
    """Slot 277 — λ Uncertainty: Gamma posterior interval and CV on a Poisson rate."""
    interval = bayesian_credible_interval("gamma", level=level, shape=posterior_shape, rate=posterior_rate)
    disp = posterior_uncertainty("gamma", shape=posterior_shape, rate=posterior_rate)
    return {
        "lambda_mean": disp["mean"],
        "lambda_std": disp["std"],
        "lambda_cv": disp["cv"],
        "low": interval["low"],
        "high": interval["high"],
        "level": float(level),
    }


def team_strength_uncertainty(
    rating: float,
    rating_variance: float,
    *,
    level: float = 0.95,
) -> dict[str, float]:
    """Slot 278 — Team Strength Uncertainty: normal interval on a rating/strength."""
    if not math.isfinite(rating):
        raise ScienceBatch2Error("rating must be finite")
    if not math.isfinite(rating_variance) or rating_variance < 0:
        raise ScienceBatch2Error("rating_variance must be finite and >= 0")
    std = math.sqrt(rating_variance)
    if std == 0:
        return {"mean": float(rating), "std": 0.0, "low": float(rating), "high": float(rating), "level": float(level)}
    interval = bayesian_credible_interval("normal", level=level, mean=rating, std=std)
    return {"mean": float(rating), "std": float(std), "low": interval["low"], "high": interval["high"], "level": float(level)}


def market_probability_uncertainty(
    probs: ArrayLike,
    *,
    concentration: float,
) -> dict[str, object]:
    """Slot 279 — Market Probability Uncertainty under a Dirichlet(κ p) model.

    For p on the simplex and concentration κ>0, Var(p_i)= p_i(1-p_i)/(κ+1).
    Acceptance: variances are >=0 and sum of means equals 1; larger κ
    strictly reduces every non-degenerate variance.
    """
    p = clip_simplex(probs)
    if np.any(np.isnan(p)):
        raise ScienceBatch2Error("probs must form a finite simplex")
    if not math.isfinite(concentration) or concentration <= 0:
        raise ScienceBatch2Error("concentration must be finite and > 0")
    var = p * (1.0 - p) / (concentration + 1.0)
    return {
        "mean": p,
        "variance": var,
        "std": np.sqrt(var),
        "concentration": float(concentration),
    }
