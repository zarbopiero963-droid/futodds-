"""Count-distribution extensions for PRE-MATCH goal modelling (PL-15).

Standard statistical formulas only. Not Futodds vendor formulas.
Slots: 7 (ZINB), 9 (xG Goal Model), 10 (xGA Model), 24 (Remaining Goals).
"""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

from futodds.science.batch2_common import (
    ScienceBatch2Error,
    as_float_array,
    require_finite_non_negative,
)
from futodds.science.distributions import (
    DistributionError,
    independent_poisson_score_matrix,
    negative_binomial_pmf,
    poisson_pmf,
    poisson_pmf_range,
)


def _validate_mixture_weight(pi, *, name: str = "pi") -> None:
    """Validate a mixture weight with explicit precedence.

    Checks run in this order; the first match raises (except NaN):

    1. NaN  — no raise; NaN is propagated by the caller (same policy as mu).
    2. +inf — raise ScienceBatch2Error
    3. -inf — raise ScienceBatch2Error
    4. finite values outside [0, 1] — raise ScienceBatch2Error

    Finite values in [0, 1] are accepted.  This order avoids the previous
    operator-precedence bug ``(pi < 0) | (pi > 1) & isfinite(pi)``, which
    let ±inf slip through as if they were in-domain.
    """
    arr = np.asarray(pi, dtype=float)
    if arr.size == 0:
        return
    if np.any(np.isposinf(arr)):
        raise ScienceBatch2Error(f"{name} must be finite (got +inf)")
    if np.any(np.isneginf(arr)):
        raise ScienceBatch2Error(f"{name} must be finite (got -inf)")
    finite = np.isfinite(arr)
    if np.any(finite & ((arr < 0.0) | (arr > 1.0))):
        raise ScienceBatch2Error(f"{name} must be in [0, 1]")


def zero_inflated_negative_binomial_pmf(
    k: ArrayLike,
    mu: ArrayLike,
    alpha: ArrayLike,
    pi: ArrayLike,
) -> NDArray[np.floating]:
    """Zero-inflated Negative Binomial (standard mixture).

    P(0) = π + (1-π) NB(0; μ, α)
    P(k) = (1-π) NB(k; μ, α) for k > 0

    μ ≥ 0 is the NB mean, α ≥ 0 the NB dispersion (Var = μ + α μ²),
    π ∈ [0, 1] the extra-zero probability. α = 0 reduces to ZIP.
    NaN inputs propagate; negative parameters raise.
    """
    k_arr = as_float_array(k)
    mu_arr = as_float_array(mu)
    alpha_arr = as_float_array(alpha)
    pi_arr = as_float_array(pi)
    fractional = (k_arr != np.floor(k_arr)) & np.isfinite(k_arr)
    if np.any(fractional):
        raise ScienceBatch2Error("k must be an integer count")
    require_finite_non_negative("k", k_arr)
    require_finite_non_negative("mu", mu_arr)
    require_finite_non_negative("alpha", alpha_arr)
    _validate_mixture_weight(pi_arr, name="pi")

    k_b, mu_b, a_b, p_b = np.broadcast_arrays(k_arr, mu_arr, alpha_arr, pi_arr)
    try:
        nb = negative_binomial_pmf(k_b, mu_b, a_b)
    except DistributionError as exc:
        raise ScienceBatch2Error(str(exc)) from exc
    is_zero = np.isclose(k_b, 0.0, atol=1e-12)
    out = (1.0 - p_b) * nb
    out = np.where(is_zero, p_b + out, out)
    out = np.where(np.isfinite(mu_b) & np.isfinite(a_b) & np.isfinite(p_b), out, np.nan)
    return out


def xg_goal_pmf(k: ArrayLike, xg: ArrayLike) -> NDArray[np.floating]:
    """xG Goal Model (standard): treat pre-match expected goals as a Poisson mean.

    P(K=k | xG) = Poisson(k | λ=xG). This is the classical independent-Poisson
    xG count model, not a Futodds vendor finishing model.
    """
    return poisson_pmf(k, xg)


def xg_score_matrix(
    xg_home: float,
    xg_away: float,
    *,
    max_goals: int = 10,
    renormalize: bool = True,
) -> tuple[NDArray[np.floating], float]:
    """Independent Poisson joint score matrix with λ equal to pre-match xG."""
    if not math.isfinite(xg_home) or xg_home < 0 or not math.isfinite(xg_away) or xg_away < 0:
        raise ScienceBatch2Error("xG values must be finite and >= 0")
    return independent_poisson_score_matrix(
        xg_home, xg_away, max_goals, renormalize=renormalize
    )


def xg_goal_model(
    xg_home: float,
    xg_away: float,
    *,
    max_goals: int = 10,
) -> dict[str, object]:
    """Slot 9 — xG Goal Model: scoring distributions from pre-match xG.

    Each side's goals-for follow Poisson(xG); the joint is independent Poisson.
    Acceptance: P(K=0)=e^{-xG}; E[goals]=xG; raising xG_home raises P(home win)
    and does not change the away marginal.
    """
    if not math.isfinite(xg_home) or xg_home < 0 or not math.isfinite(xg_away) or xg_away < 0:
        raise ScienceBatch2Error("xG values must be finite and >= 0")
    if max_goals < 0:
        raise ScienceBatch2Error("max_goals must be >= 0")
    mat, tail = xg_score_matrix(xg_home, xg_away, max_goals=max_goals)
    return {
        "xg_home": float(xg_home),
        "xg_away": float(xg_away),
        "home_scored_pmf": poisson_pmf_range(xg_home, max_goals),
        "away_scored_pmf": poisson_pmf_range(xg_away, max_goals),
        "score_matrix": mat,
        "tail_mass": float(tail),
    }


def xga_conceded_pmf(k: ArrayLike, xga: ArrayLike) -> NDArray[np.floating]:
    """Poisson PMF of goals conceded given pre-match xGA (defensive view)."""
    return poisson_pmf(k, xga)


def xga_model(
    xga_home: float,
    xga_away: float,
    *,
    max_goals: int = 10,
) -> dict[str, object]:
    """Slot 10 — xGA Model: concession distributions and clean-sheet probs.

    Distinct from slot 9 (scoring / xG). Here λ is expected goals *against*.
    Acceptance: P(home clean sheet)=e^{-xga_home}; P(away CS)=e^{-xga_away};
    increasing xga_home strictly decreases the home clean-sheet probability.
    """
    if not math.isfinite(xga_home) or xga_home < 0 or not math.isfinite(xga_away) or xga_away < 0:
        raise ScienceBatch2Error(f"xGA values must be finite and >= 0")
    if max_goals < 0:
        raise ScienceBatch2Error("max_goals must be >= 0")
    return {
        "xga_home": float(xga_home),
        "xga_away": float(xga_away),
        "home_conceded_pmf": poisson_pmf_range(xga_home, max_goals),
        "away_conceded_pmf": poisson_pmf_range(xga_away, max_goals),
        "p_home_clean_sheet": float(math.exp(-xga_home)),
        "p_away_clean_sheet": float(math.exp(-xga_away)),
        "expected_total_conceded": float(xga_home + xga_away),
    }


def _poisson_time_exposure(rate: float, elapsed: float, horizon: float, *, rate_factor: float = 1.0) -> float:
    """rate*rate_factor*elapsed/horizon for qualified nonnegative finite inputs."""
    if rate == 0 or elapsed == 0:
        return 0.0
    m1, e1 = math.frexp(rate)
    m2, e2 = math.frexp(elapsed)
    m3, e3 = math.frexp(horizon)
    m4, e4 = math.frexp(rate_factor)
    try:
        return math.ldexp(m1*m2*m4/m3, e1+e2+e4-e3)
    except OverflowError:
        # Valid for an unbounded waiting-time horizon: the CDF saturates at 1.
        return math.inf


def remaining_goals_lambda(
    full_time_lambda: float,
    *,
    minutes_remaining: float = 90.0,
    match_length: float = 90.0,
) -> float:
    """Remaining expected goals under a homogeneous Poisson process.

    PRE-MATCH default is minutes_remaining = match_length, so λ_rem = λ_FT.
    The availability of a mid-match remaining-time argument does not make this
    a LIVE engine: call sites must pass a pre-kickoff horizon (typically 90).
    """
    if not math.isfinite(full_time_lambda) or full_time_lambda < 0:
        raise ScienceBatch2Error("full_time_lambda must be finite and >= 0")
    if not math.isfinite(minutes_remaining) or minutes_remaining < 0:
        raise ScienceBatch2Error("minutes_remaining must be finite and >= 0")
    if not math.isfinite(match_length) or match_length <= 0:
        raise ScienceBatch2Error("match_length must be finite and > 0")
    return _poisson_time_exposure(full_time_lambda, min(minutes_remaining, match_length), match_length)


def remaining_goals_pmf(
    k: ArrayLike,
    full_time_lambda: float,
    *,
    minutes_remaining: float = 90.0,
    match_length: float = 90.0,
) -> NDArray[np.floating]:
    """Poisson PMF of remaining goals given a homogeneous rate and horizon."""
    lam = remaining_goals_lambda(
        full_time_lambda,
        minutes_remaining=minutes_remaining,
        match_length=match_length,
    )
    return poisson_pmf(k, lam)


def remaining_goals_pmf_range(
    full_time_lambda: float,
    *,
    minutes_remaining: float = 90.0,
    match_length: float = 90.0,
    max_k: int = 10,
) -> NDArray[np.floating]:
    lam = remaining_goals_lambda(
        full_time_lambda,
        minutes_remaining=minutes_remaining,
        match_length=match_length,
    )
    return poisson_pmf_range(lam, max_k)
