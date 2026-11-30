"""Independent closed-form references for Batch 2 slots. Must not import futodds."""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.special import gammaln
from scipy.stats import norm, poisson, nbinom

from tests.scientific.independent_references import (
    implied_probabilities,
    devig_multiplicative,
    shin_probabilities,
    independent_poisson_matrix,
    one_x_two,
    over_under,
    kelly_fraction,
    negative_binomial_pmf,
    zero_inflated_poisson_pmf,
)


def zinb_pmf(k, mu, alpha, pi):
    k = np.asarray(k)
    nb = negative_binomial_pmf(k, mu, alpha)
    is0 = np.isclose(np.asarray(k, dtype=float), 0.0, atol=1e-12)
    out = (1.0 - pi) * nb
    return np.where(is0, pi + out, out)


def remaining_goals_pmf(k, full_time_lambda, minutes_remaining=90.0, match_length=90.0):
    lam = full_time_lambda * (minutes_remaining / match_length)
    return poisson.pmf(k, lam)


def exponential_hazard(time, rate):
    t = np.asarray(time, dtype=float)
    S = np.exp(-rate * t)
    return {"hazard": np.full_like(t, rate, dtype=float), "survival": S, "cumulative_hazard": rate * t, "cdf": 1.0 - S}


def weibull_hazard(time, shape, scale):
    t = np.asarray(time, dtype=float)
    h = (shape / scale) * (t / scale) ** (shape - 1)
    H = (t / scale) ** shape
    S = np.exp(-H)
    return {"hazard": h, "survival": S, "cumulative_hazard": H, "cdf": 1.0 - S}


def competing_risks_cif(time, rates):
    t = np.asarray(time, dtype=float)
    rates = np.asarray(rates, dtype=float)
    Lam = float(rates.sum())
    cif = {}
    for i, lam in enumerate(rates):
        cif[i] = (lam / Lam) * (1.0 - np.exp(-Lam * t)) if Lam > 0 else np.zeros_like(t)
    return cif


def linear_pool(members, weights=None):
    M = np.asarray(members, dtype=float)
    if weights is None:
        w = np.full(M.shape[0], 1.0 / M.shape[0])
    else:
        w = np.asarray(weights, dtype=float)
        w = w / w.sum()
    p = w @ M
    return p / p.sum()


def log_pool(members, weights):
    M = np.asarray(members, dtype=float)
    w = np.asarray(weights, dtype=float)
    w = w / w.sum()
    # Π p_i^{w_i} = exp(Σ w_i log p_i)
    logp = np.sum(w[:, None] * np.log(np.clip(M, 1e-15, None)), axis=0)
    p = np.exp(logp - logp.max())
    return p / p.sum()


def gaussian_copula_cdf(u, v, rho):
    u = np.clip(np.asarray(u, dtype=float), 1e-15, 1 - 1e-15)
    v = np.clip(np.asarray(v, dtype=float), 1e-15, 1 - 1e-15)
    from scipy.stats import multivariate_normal
    zu, zv = norm.ppf(u), norm.ppf(v)
    cov = np.array([[1.0, rho], [rho, 1.0]])
    # vectorized pairwise
    out = np.empty(np.broadcast(u, v).shape, dtype=float)
    zu_b, zv_b = np.broadcast_arrays(zu, zv)
    flat = np.column_stack([zu_b.ravel(), zv_b.ravel()])
    # cdf of bivariate normal
    vals = []
    mv = multivariate_normal(mean=[0, 0], cov=cov)
    for row in flat:
        vals.append(float(mv.cdf(row)))
    return np.asarray(vals, dtype=float).reshape(out.shape)


def clayton_copula_cdf(u, v, theta):
    u = np.asarray(u, dtype=float)
    v = np.asarray(v, dtype=float)
    return (u ** (-theta) + v ** (-theta) - 1.0) ** (-1.0 / theta)


def gumbel_copula_cdf(u, v, theta):
    u = np.asarray(u, dtype=float)
    v = np.asarray(v, dtype=float)
    return np.exp(-(((-np.log(u)) ** theta + (-np.log(v)) ** theta) ** (1.0 / theta)))


def tail_dependence(family, parameter):
    if family == "gaussian":
        return {"lambda_lower": 0.0, "lambda_upper": 0.0}
    if family == "clayton":
        return {"lambda_lower": 2.0 ** (-1.0 / parameter), "lambda_upper": 0.0}
    if family == "gumbel":
        return {"lambda_lower": 0.0, "lambda_upper": 2.0 - 2.0 ** (1.0 / parameter)}
    raise ValueError(family)


def plackett_luce(lam_i, lam_j):
    return lam_i / (lam_i + lam_j)


def thurstone(s_i, s_j, sigma=1.0):
    return float(norm.cdf((s_i - s_j) / (sigma * math.sqrt(2.0))))


def implied_intensity(p_no_event, horizon=1.0):
    return float(-math.log(p_no_event) / horizon)


def min_variance_weights(cov):
    Sigma = np.asarray(cov, dtype=float)
    ones = np.ones(Sigma.shape[0])
    inv = np.linalg.inv(Sigma)
    raw = inv @ ones
    w = raw / raw.sum()
    return w


def markowitz_target(mu, cov, target):
    # Closed-form with budget constraint 1'w=1 and w'mu=r, shorts allowed.
    mu = np.asarray(mu, dtype=float)
    Sigma = np.asarray(cov, dtype=float)
    n = mu.size
    ones = np.ones(n)
    inv = np.linalg.inv(Sigma)
    A = float(ones @ inv @ ones)
    B = float(ones @ inv @ mu)
    C = float(mu @ inv @ mu)
    # w = y * inv*ones + z * inv*mu
    # A y + B z = 1, B y + C z = r
    mat = np.array([[A, B], [B, C]])
    yz = np.linalg.solve(mat, np.array([1.0, target]))
    w = yz[0] * (inv @ ones) + yz[1] * (inv @ mu)
    return w
