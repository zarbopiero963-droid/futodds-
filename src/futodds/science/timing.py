"""PRE-MATCH half-time / second-half / goal-timing models (PL-15).

Standard independent Poisson process constructions. Period splits use an
explicit half-share parameter (default 0.45 for the first half, a widely
used football average, not a Futodds vendor constant).

Slots: 27, 29, 30, 32, 33, 34, 35, PB04, PB13.
"""

from __future__ import annotations

import math
from fractions import Fraction
from sys import float_info

import numpy as np
from numpy.typing import ArrayLike, NDArray

from futodds.science.batch2_common import ScienceBatch2Error
from futodds.science.count_models import _poisson_time_exposure
from futodds.science.distributions import (
    independent_poisson_score_matrix,
    poisson_pmf,
    poisson_pmf_range,
)
from futodds.science.markets import ScoreMatrix


DEFAULT_HT_SHARE = 0.45  # documented laboratory default, not a vendor constant


def period_lambdas(
    lambda_home: float,
    lambda_away: float,
    *,
    ht_share: float = DEFAULT_HT_SHARE,
    second_half_share: float | None = None,
) -> dict[str, float]:
    """Split FT rates using the legacy scalar or two independently rounded shares.

    With only HT supplied, the legacy strict (0, 1) contract and complement
    calculation are unchanged. Pass both outputs of period_goal_ratio_model
    to preserve a small share even when its partner rounded to 1. Endpoints
    are accepted only in the explicit paired form. The binary64 sum must be
    within one ULP of 1; neither component is clamped or renormalized.
    """
    for name, value in (("lambda_home", lambda_home), ("lambda_away", lambda_away)):
        if not math.isfinite(value) or value < 0:
            raise ScienceBatch2Error(f"{name} must be finite and >= 0")
    if second_half_share is None:
        if not math.isfinite(ht_share) or not (0.0 < ht_share < 1.0):
            raise ScienceBatch2Error("ht_share must be in (0, 1)")
        second_half_share = 1.0 - ht_share
    else:
        for name, value in (("ht_share", ht_share), ("second_half_share", second_half_share)):
            if (isinstance(value, (bool, np.bool_)) or not math.isfinite(value)
                    or not 0.0 <= value <= 1.0):
                raise ScienceBatch2Error(f"paired {name} must be finite and in [0, 1]")
        if abs(math.fsum((ht_share, second_half_share)) - 1.0) > math.ulp(1.0):
            raise ScienceBatch2Error("paired period shares must sum to 1 within one ULP")
    return {
        "lambda_ht_home": float(ht_share * lambda_home),
        "lambda_ht_away": float(ht_share * lambda_away),
        "lambda_2h_home": float(second_half_share * lambda_home),
        "lambda_2h_away": float(second_half_share * lambda_away),
        "ht_share": float(ht_share),
        "second_half_share": float(second_half_share),
    }


def period_goal_ratio_model(
    ht_goals: ArrayLike,
    second_half_goals: ArrayLike,
    *,
    prior_ht_share: float = DEFAULT_HT_SHARE,
    prior_strength: float = 4.0,
) -> dict[str, float]:
    """Slot 34 — Period Goal Ratio Model: estimate HT share from period counts.

    Distinct from :func:`period_lambdas`, which only *applies* a known share
    to split FT expected goals. This estimator uses additive smoothing:

        ratio = (sum HT + prior_strength * prior_ht_share)
                / (sum HT + sum 2H + prior_strength)

    Acceptance: all-zero counts recover ``prior_ht_share``; doubling a period
    strictly raises that period's share; output is in (0, 1) when the prior
    is in (0, 1) and counts are finite and >= 0 in real arithmetic; rounding can reach endpoints.
    """
    ht = np.asarray(ht_goals, dtype=float).reshape(-1)
    sh = np.asarray(second_half_goals, dtype=float).reshape(-1)
    if ht.size != sh.size:
        raise ScienceBatch2Error("HT and second-half series must have the same length")
    if np.any(ht < 0) or np.any(sh < 0) or np.any(np.isinf(ht)) or np.any(np.isinf(sh)):
        raise ScienceBatch2Error("period goal counts must be finite or missing and >= 0")
    if not math.isfinite(prior_ht_share) or not (0.0 < prior_ht_share < 1.0):
        raise ScienceBatch2Error("prior_ht_share must be in (0, 1)")
    if not math.isfinite(prior_strength) or prior_strength <= 0:
        raise ScienceBatch2Error("prior_strength must be finite and > 0")
    ok = np.isfinite(ht) & np.isfinite(sh)
    ht_sum = float(ht[ok].sum())
    sh_sum = float(sh[ok].sum())
    if not math.isfinite(ht_sum) or not math.isfinite(sh_sum):
        raise ScienceBatch2Error("period totals must be finite")
    scale = max(ht_sum, sh_sum, prior_strength)
    early = ht_sum/scale + (prior_strength/scale)*prior_ht_share
    late = sh_sum/scale + (prior_strength/scale)*(1.0-prior_ht_share)
    denom = early + late
    first_share, late_share = float(early/denom), float(late/denom)
    if min(first_share, late_share) <= float_info.min:
        # Scaling can round each pseudo-count down before addition. Resolve
        # only the subnormal boundary with exact binary64 operands, rounding
        # each final probability once. Missing pairs remain excluded.
        prior = Fraction.from_float(float(prior_ht_share))
        strength = Fraction.from_float(float(prior_strength))
        first_exact = sum((Fraction.from_float(float(v)) for v in ht[ok]), Fraction(0))
        late_exact = sum((Fraction.from_float(float(v)) for v in sh[ok]), Fraction(0))
        exact_total = first_exact + late_exact + strength
        first_share = float((first_exact + strength * prior) / exact_total)
        late_share = float((late_exact + strength * (1 - prior)) / exact_total)
    return {
        "ht_share": first_share,
        "second_half_share": late_share,
        "ht_goals": ht_sum,
        "second_half_goals": sh_sum,
        "n_matches": int(ok.sum()),
        "prior_ht_share": float(prior_ht_share),
        "prior_strength": float(prior_strength),
    }


def ht_score_matrix(
    lambda_home: float,
    lambda_away: float,
    *,
    ht_share: float = DEFAULT_HT_SHARE,
    second_half_share: float | None = None,
    max_goals: int = 8,
) -> ScoreMatrix:
    """Independent Poisson HT score matrix (slot 29)."""
    rates = period_lambdas(lambda_home, lambda_away, ht_share=ht_share,
                           second_half_share=second_half_share)
    mat, tail = _conditional_period_score_matrix(
        rates["lambda_ht_home"], rates["lambda_ht_away"], max_goals
    )
    return ScoreMatrix(mat, tail_mass=tail, model="independent_poisson_ht")


def second_half_score_matrix(
    lambda_home: float,
    lambda_away: float,
    *,
    ht_share: float = DEFAULT_HT_SHARE,
    second_half_share: float | None = None,
    max_goals: int = 8,
) -> ScoreMatrix:
    """Independent Poisson second-half score matrix (slots 27, 30)."""
    rates = period_lambdas(lambda_home, lambda_away, ht_share=ht_share,
                           second_half_share=second_half_share)
    mat, tail = _conditional_period_score_matrix(
        rates["lambda_2h_home"], rates["lambda_2h_away"], max_goals
    )
    return ScoreMatrix(mat, tail_mass=tail, model="independent_poisson_2h")


def second_half_goal_model(
    lambda_home: float,
    lambda_away: float,
    *,
    ht_share: float = DEFAULT_HT_SHARE,
    second_half_share: float | None = None,
    max_goals: int = 8,
) -> dict[str, object]:
    """Second-half goal PMFs and totals (slot 27)."""
    rates = period_lambdas(lambda_home, lambda_away, ht_share=ht_share,
                           second_half_share=second_half_share)
    sm = second_half_score_matrix(
        lambda_home, lambda_away, ht_share=ht_share, second_half_share=second_half_share,
        max_goals=max_goals
    )
    return {
        "rates": rates,
        "home_pmf": poisson_pmf_range(rates["lambda_2h_home"], max_goals),
        "away_pmf": poisson_pmf_range(rates["lambda_2h_away"], max_goals),
        "score_matrix": sm,
        "one_x_two": sm.one_x_two(),
    }


def ht_ft_joint_matrix(
    lambda_home: float,
    lambda_away: float,
    *,
    ht_share: float = DEFAULT_HT_SHARE,
    second_half_share: float | None = None,
    max_ht_goals: int = 6,
    max_ft_goals: int = 10,
) -> tuple[NDArray[np.floating], NDArray[np.floating]]:
    """Joint P(HT_h, HT_a, FT_h, FT_a) under independent Poisson halves (slot 32).

    Returns two raw joint arrays of shape (max_ht+1, max_ft+1):
    ``joint_home`` = P(HT_h=i, FT_h=j), and analogous ``joint_away``.
    Truncation does not redistribute missing mass and neither returned
    array is a two-team FT score matrix.

    For a compact engine we also expose :func:`ht_ft_engine`.
    """
    rates = period_lambdas(lambda_home, lambda_away, ht_share=ht_share,
                           second_half_share=second_half_share)
    # P(HT=h, FT=f) = P(HT=h) P(2H=f-h) for f>=h, else 0. Independent sides.
    def _joint_one_side(lam_ht: float, lam_2h: float) -> NDArray[np.floating]:
        ht = poisson_pmf_range(lam_ht, max_ht_goals)
        sh = poisson_pmf_range(lam_2h, max_ft_goals)
        joint = np.zeros((max_ht_goals + 1, max_ft_goals + 1), dtype=float)
        for h in range(max_ht_goals + 1):
            for add in range(max_ft_goals + 1):
                f = h + add
                if f > max_ft_goals:
                    break
                joint[h, f] = ht[h] * sh[add]
        return joint

    return (
        _joint_one_side(rates["lambda_ht_home"], rates["lambda_2h_home"]),
        _joint_one_side(rates["lambda_ht_away"], rates["lambda_2h_away"]),
    )


def _bounded_poisson_pmf(rate: float, cap: int) -> NDArray[np.floating]:
    """Poisson counts conditional on staying in 0..cap, without exp(-rate)."""
    weights = np.zeros(cap + 1, dtype=float)
    if rate == 0:
        weights[0] = 1.0
        return weights
    mode = min(cap, math.floor(rate))
    weights[mode] = 1.0
    # Anchor at the mode of the bounded distribution: every ratio is <= 1.
    for k in range(mode, 0, -1):
        weights[k - 1] = weights[k] * (k / rate)
    for k in range(mode + 1, cap + 1):
        weights[k] = weights[k - 1] * (rate / k)
    return weights / weights.sum()


def _conditional_period_score_matrix(
    home_rate: float, away_rate: float, cap: int,
) -> tuple[NDArray[np.floating], float]:
    mat, tail = independent_poisson_score_matrix(home_rate, away_rate, cap, renormalize=False)
    covered = float(mat.sum())
    if covered < float_info.min:
        # A tiny raw mass does not make the finite conditional grid undefined.
        # The tail describes the unconditioned counts, so do not recompute it
        # from the normalized grid.
        mat = np.outer(_bounded_poisson_pmf(home_rate, cap), _bounded_poisson_pmf(away_rate, cap))
    else:
        mat = mat / covered
    return mat, tail


def ht_to_ft_transition(
    ht_home: int,
    ht_away: int,
    lambda_home: float,
    lambda_away: float,
    *,
    ht_share: float = DEFAULT_HT_SHARE,
    second_half_share: float | None = None,
    max_added: int = 8,
) -> ScoreMatrix:
    """P(FT | observed or hypothesized HT score) from the 2H Poisson (slot 33).

    This is a PRE-MATCH counterfactual / transition kernel, not a live updater.
    FT_home = HT_home + 2H_home, likewise for away.
    """
    if any(isinstance(v,(bool,np.bool_)) or not isinstance(v,(int,np.integer))
           or v < 0 for v in (ht_home,ht_away,max_added)):
        raise ScienceBatch2Error("HT goals and max_added must be nonnegative integers")
    rates = period_lambdas(lambda_home, lambda_away, ht_share=ht_share,
                           second_half_share=second_half_share)
    h, a = rates["lambda_2h_home"], rates["lambda_2h_away"]
    mat, tail = _conditional_period_score_matrix(h, a, max_added)
    # Build a FT grid large enough and shift the 2H mass.
    size = max(ht_home, ht_away) + max_added + 1
    ft = np.zeros((size, size), dtype=float)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            ft[ht_home + i, ht_away + j] += mat[i, j]
    return ScoreMatrix(ft, tail_mass=tail, model="ht_to_ft_transition")


def _tiny_poisson_event_probability(intensity: Fraction, exposure: Fraction) -> float:
    """Round exposure * (1-exp(-intensity))/intensity only once.

    For 0 < intensity < 1 the alternating series gives exact rational
    lower and upper bounds. Both bounds must round to the same float;
    using a linear approximation can misround at a subnormal midpoint.
    """
    if not exposure:
        return 0.0
    upper = term = Fraction(1)
    n = 1
    while True:
        term *= intensity / (n + 1)
        lower = upper - term
        term *= intensity / (n + 2)
        upper = lower + term
        lo, hi = float(exposure * lower), float(exposure * upper)
        if lo == hi:
            return lo
        n += 2


def goal_timing_cdf(
    minutes: float,
    lam: float,
    *,
    match_length: float = 90.0,
) -> float:
    """P(waiting time of a Poisson process with rate λ ≤ minutes).

    F(t) = 1 - exp(-λ t / T). Slot 35 (Goal Timing Model).
    """
    if not math.isfinite(minutes) or minutes < 0:
        raise ScienceBatch2Error("minutes must be finite and >= 0")
    if not math.isfinite(lam) or lam < 0:
        raise ScienceBatch2Error("lambda must be finite and >= 0")
    if not math.isfinite(match_length) or match_length <= 0:
        raise ScienceBatch2Error("match_length must be > 0")
    exposure = _poisson_time_exposure(lam, minutes, match_length)
    if lam and minutes and exposure <= 2 * float_info.min:
        exact = Fraction(float(lam)) * Fraction(float(minutes)) / Fraction(float(match_length))
        return _tiny_poisson_event_probability(exact, exact)
    return -math.expm1(-exposure)


def goal_timing_model(
    lambda_home: float,
    lambda_away: float,
    minutes: float,
    *,
    match_length: float = 90.0,
) -> dict[str, float]:
    """Timing probabilities for first home / away / any goal by ``minutes`` (slot 35).

    Competing independent Poisson processes:
    P(home first) = λ_H / (λ_H+λ_A) * (1-exp(-(λ_H+λ_A) t/T)), or 0 if both 0.
    """
    for name, value in ("lambda_home", lambda_home), ("lambda_away", lambda_away):
        if not math.isfinite(value) or value < 0:
            raise ScienceBatch2Error(f"{name} must be finite and >= 0")
    if not math.isfinite(minutes) or minutes < 0:
        raise ScienceBatch2Error("minutes must be finite and >= 0")
    if not math.isfinite(match_length) or match_length <= 0:
        raise ScienceBatch2Error("match_length must be > 0")
    scale = max(lambda_home, lambda_away)
    if scale == 0.0:
        p_any = p_home_first = p_away_first = 0.0
        p_scoreless = 1.0
    else:
        h, a = lambda_home/scale, lambda_away/scale
        ratio_total = h + a
        # Apply the bounded combined rate ratio before rounding time exposure.
        total = _poisson_time_exposure(scale, minutes, match_length, rate_factor=ratio_total)
        p_scoreless = math.exp(-total)
        if minutes and total <= 2 * float_info.min:
            duration = Fraction(float(minutes)) / Fraction(float(match_length))
            home_exposure, away_exposure = Fraction(float(lambda_home)) * duration, Fraction(float(lambda_away)) * duration
            exact_total = home_exposure + away_exposure
            p_any = _tiny_poisson_event_probability(exact_total, exact_total)
            p_home_first = _tiny_poisson_event_probability(exact_total, home_exposure)
            p_away_first = _tiny_poisson_event_probability(exact_total, away_exposure)
        else:
            p_any = -math.expm1(-total)
            p_home_first = (h / ratio_total) * p_any
            p_away_first = (a / ratio_total) * p_any
    return {
        "minutes": float(minutes),
        "p_any_goal": p_any,
        "p_home_scores_first": p_home_first,
        "p_away_scores_first": p_away_first,
        "p_still_scoreless": p_scoreless,
        "p_home_has_scored": goal_timing_cdf(minutes, lambda_home, match_length=match_length),
        "p_away_has_scored": goal_timing_cdf(minutes, lambda_away, match_length=match_length),
    }



def goal_sequence_engine(
    lambda_home: float,
    lambda_away: float,
    *,
    max_events: int = 4,
) -> dict[str, float]:
    """PB13 Goal Sequence Engine: first-event and short sequence probabilities.

    Under independent Poisson processes the first event is categorical with
    probabilities proportional to the rates (or 'no further goal' if we look
    at a remaining horizon of the full match for the opening goal only).
    Opening-goal probabilities:
        P(home opens) = λ_H / (λ_H+λ_A)
        P(away opens) = λ_A / (λ_H+λ_A)
        P(0-0)        = exp(-(λ_H+λ_A)) over the full match
    The two-goal sequences home-then-home, home-then-away, ... use the
    same competing-rate construction after the first event (rates unchanged
    under a homogeneous process).
    """
    for name, value in ("lambda_home", lambda_home), ("lambda_away", lambda_away):
        if not math.isfinite(value) or value < 0:
            raise ScienceBatch2Error(f"{name} must be finite and >= 0")
    if max_events < 1:
        raise ScienceBatch2Error("max_events must be >= 1")
    total = lambda_home + lambda_away
    p_scoreless = float(math.exp(-total))
    if total == 0.0:
        return {"p_scoreless": 1.0, "p_home_opens": 0.0, "p_away_opens": 0.0}
    p_h = lambda_home / total
    p_a = lambda_away / total
    p_opens_someone = 1.0 - p_scoreless
    out = {
        "p_scoreless": p_scoreless,
        "p_home_opens": p_h * p_opens_someone,
        "p_away_opens": p_a * p_opens_someone,
        "p_home_first_conditional": p_h,
        "p_away_first_conditional": p_a,
    }
    # Two-goal paths (ignore the residual scoreless-after-first mass split;
    # report sequence probabilities among matches with at least two goals
    # via competing rates, times P(N>=2)).
    p_at_least_two = float(1.0 - math.exp(-total) * (1.0 + total))
    out["p_at_least_two_goals"] = p_at_least_two
    out["p_HH_opens"] = p_h * p_h * p_at_least_two
    out["p_HA_opens"] = p_h * p_a * p_at_least_two
    out["p_AH_opens"] = p_a * p_h * p_at_least_two
    out["p_AA_opens"] = p_a * p_a * p_at_least_two
    return out
