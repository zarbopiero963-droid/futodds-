"""PRE-MATCH Monte Carlo match simulators (PL-15).

Slots: 181 IID Poisson, 184 antithetic variates, 185 bivariate Poisson MC.
Each estimator is unbiased for the corresponding 1X2 / totals probability
but uses a distinct sampling scheme (variance and dependence differ).
"""

from __future__ import annotations

import math

import numpy as np

from futodds.science.batch2_common import ScienceBatch2Error


def _validate_sim(lambda_home: float, lambda_away: float, n_sims: int, seed: int) -> None:
    for name, value in ("lambda_home", lambda_home), ("lambda_away", lambda_away):
        if not math.isfinite(value) or value < 0:
            raise ScienceBatch2Error(f"{name} must be finite and >= 0")
    if (isinstance(n_sims, (bool, np.bool_)) or
            not isinstance(n_sims, (int, np.integer)) or n_sims < 1):
        raise ScienceBatch2Error("n_sims must be an integer >= 1")
    if (isinstance(seed, (bool, np.bool_)) or
            not isinstance(seed, (int, np.integer)) or seed < 0):
        raise ScienceBatch2Error("seed must be a nonnegative integer")


def _poisson_from_uniform(values, rate):
    """Use the inverse CDF only at probabilities in the open unit interval."""
    from scipy.stats import poisson

    # NumPy's uniform generator can emit 0 exactly; its complement can be 1.
    # Preserve interior draws, adjusting only those endpoints to the nearest
    # interior boundaries of the 53-bit grid.
    p = np.where(values == 0.0, np.ldexp(1.0, -53),
                 np.where(values == 1.0, np.nextafter(1.0, 0.0), values))
    out = poisson.ppf(p, mu=rate)
    if np.any(~np.isfinite(out)) or np.any(out < 0):
        raise ScienceBatch2Error("inverse Poisson result outside finite score domain")
    return out


def _summarise(home: np.ndarray, away: np.ndarray) -> dict[str, float]:
    return {
        "p_home": float(np.mean(home > away)),
        "p_draw": float(np.mean(home == away)),
        "p_away": float(np.mean(home < away)),
        "p_over_2_5": float(np.mean(home + away > 2.5)),
        "p_btts": float(np.mean((home > 0) & (away > 0))),
        "mean_home": float(np.mean(home)),
        "mean_away": float(np.mean(away)),
        "n_sims": int(home.size),
    }


def monte_carlo_poisson_matches(
    lambda_home: float,
    lambda_away: float,
    *,
    n_sims: int = 10_000,
    seed: int = 0,
) -> dict[str, float]:
    """Slot 181 — IID independent Poisson match simulation (fixed seed)."""
    _validate_sim(lambda_home, lambda_away, n_sims, seed)
    rng = np.random.default_rng(int(seed))
    home = rng.poisson(lambda_home, size=n_sims).astype(float)
    away = rng.poisson(lambda_away, size=n_sims).astype(float)
    return _summarise(home, away)


def antithetic_monte_carlo(
    lambda_home: float,
    lambda_away: float,
    *,
    n_pairs: int = 5_000,
    seed: int = 0,
) -> dict[str, float]:
    """Slot 184 — Antithetic-variate Poisson simulation.

    For each uniform U, also use 1-U in the inverse Poisson CDF. The sample
    mean is unbiased and, for monotone score functionals, has variance less
    than or equal to the IID estimator with 2 n_pairs draws.

    Distinct from slot 181 (IID, no pairing).
    """
    _validate_sim(lambda_home, lambda_away, n_pairs, seed)
    rng = np.random.default_rng(int(seed))
    u_h = rng.random(n_pairs)
    u_a = rng.random(n_pairs)
    h1 = _poisson_from_uniform(u_h, lambda_home)
    h2 = _poisson_from_uniform(1.0 - u_h, lambda_home)
    a1 = _poisson_from_uniform(u_a, lambda_away)
    a2 = _poisson_from_uniform(1.0 - u_a, lambda_away)
    home = np.concatenate([h1, h2])
    away = np.concatenate([a1, a2])
    out = _summarise(home, away)
    out["n_pairs"] = int(n_pairs)
    return out


def bivariate_poisson_monte_carlo(
    lambda_home: float,
    lambda_away: float,
    *,
    covariance: float = 0.1,
    n_sims: int = 10_000,
    seed: int = 0,
) -> dict[str, float]:
    """Slot 185 — Common-shock bivariate Poisson Monte Carlo.

    H = X+Z, A = Y+Z with X~Pois(λ_H-c), Y~Pois(λ_A-c), Z~Pois(c),
    0 ≤ c ≤ min(λ_H, λ_A). Distinct from slots 181/184 (independence).
    """
    _validate_sim(lambda_home, lambda_away, n_sims, seed)
    if not math.isfinite(covariance) or covariance < 0:
        raise ScienceBatch2Error("covariance must be finite and >= 0")
    if covariance > min(lambda_home, lambda_away) + 1e-12:
        raise ScienceBatch2Error("covariance cannot exceed min(lambda_home, lambda_away)")
    c = min(covariance, lambda_home, lambda_away)
    rng = np.random.default_rng(int(seed))
    z = rng.poisson(c, size=n_sims)
    x = rng.poisson(lambda_home - c, size=n_sims)
    y = rng.poisson(lambda_away - c, size=n_sims)
    out = _summarise((x + z).astype(float), (y + z).astype(float))
    out["covariance"] = float(c)
    return out
