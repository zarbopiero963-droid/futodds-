"""PRE-MATCH laboratory indicators (PL-15).

Every function is tagged PROPRIETARY_LAB_DEFINITION: the *name* comes from
the catalog / GitHub issues; the *formula* is a documented laboratory
definition and is NOT a Futodds vendor formula.

These are PRE-MATCH only: they consume pre-kickoff rates, historical
series, or market odds. They are not live in-play engines.
"""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

from futodds.science.batch2_common import ScienceBatch2Error, as_float_array, clip_simplex
from futodds.science.indicators_core import shannon_entropy
from futodds.science.timing import DEFAULT_HT_SHARE, goal_timing_cdf, period_lambdas


def shot_quality_index(expected_goals: float, shots: float) -> float:
    """Slot I08 — Shot Quality Index = xG / shots. NaN if shots<=0."""
    if not math.isfinite(expected_goals) or expected_goals < 0:
        raise ScienceBatch2Error("expected_goals must be finite and >= 0")
    if not math.isfinite(shots) or shots < 0:
        raise ScienceBatch2Error("shots must be finite and >= 0")
    if shots <= 0:
        return float("nan")
    return float(expected_goals / shots)


def conversion_pressure(goals: float, expected_goals: float, shots: float) -> float:
    """Slot I09 — Conversion Pressure = goals/shots − xG/shots (finishing residual)."""
    if not math.isfinite(goals) or goals < 0:
        raise ScienceBatch2Error("goals must be finite and >= 0")
    q = shot_quality_index(expected_goals, shots)
    if not math.isfinite(q) or shots <= 0:
        return float("nan")
    return float(goals / shots - q)


def goal_imminence_score(lam: float, window_minutes: float, *, match_length: float = 90.0) -> float:
    """Slot I15 — Goal Imminence: P(at least one goal in a forward window)=1-e^{-λ w/T}."""
    return goal_timing_cdf(window_minutes, lam, match_length=match_length)


def market_pressure_divergence(model_probs: ArrayLike, market_probs: ArrayLike) -> float:
    """Slot I16 — Market-Pressure Divergence: 0.5 * L1(model, market) (total variation)."""
    p = clip_simplex(model_probs)
    q = clip_simplex(market_probs)
    if p.size != q.size or np.any(np.isnan(p)) or np.any(np.isnan(q)):
        raise ScienceBatch2Error("model and market probabilities must be finite and aligned")
    return float(0.5 * np.abs(p - q).sum())


def odds_momentum(odds_now: float, odds_reference: float) -> float:
    """Slot I17 — Odds Momentum: log(odds_now / odds_reference) (decimal odds > 1)."""
    for name, value in ("odds_now", odds_now), ("odds_reference", odds_reference):
        if not math.isfinite(value) or value <= 1.0:
            raise ScienceBatch2Error(f"{name} must be finite and > 1")
    return float(math.log(odds_now / odds_reference))


def market_shock_index(implied_now: float, implied_reference: float) -> float:
    """Slot I18 — Market Shock Index: |Δ implied probability|."""
    for name, value in ("implied_now", implied_now), ("implied_reference", implied_reference):
        if not math.isfinite(value) or value < 0 or value > 1:
            raise ScienceBatch2Error(f"{name} must be a probability in [0, 1]")
    return float(abs(implied_now - implied_reference))


def fair_price_gap(model_prob: float, market_odds: float) -> float:
    """Slot I19 — Fair Price Gap: 1/p_model − market_odds (decimal gap on the selection)."""
    if not math.isfinite(model_prob) or not (0.0 < model_prob <= 1.0):
        raise ScienceBatch2Error("model_prob must be in (0, 1]")
    if not math.isfinite(market_odds) or market_odds <= 1.0:
        raise ScienceBatch2Error("market_odds must be > 1")
    return float(1.0 / model_prob - market_odds)


def lay_value_index(model_prob: float, lay_odds: float) -> float:
    """Slot I20 — Lay Value Index: EV of laying at Betfair-style decimal odds.

    EV_lay = (1-p) * (lay_odds / (lay_odds-1) - 1? wait)

    The liability on a 1-unit lay is (odds-1); profit if the selection loses
    is 1 (the backer's stake). For a lay stake of 1 (profit 1 when losing):
        EV = (1-p) * 1 - p * (odds-1) = 1 - p*odds
    which is the negative of the back EV. We report EV_lay = 1 - p*odds.
    """
    if not math.isfinite(model_prob) or not (0.0 <= model_prob <= 1.0):
        raise ScienceBatch2Error("model_prob must be in [0, 1]")
    if not math.isfinite(lay_odds) or lay_odds <= 1.0:
        raise ScienceBatch2Error("lay_odds must be > 1")
    return float(1.0 - model_prob * lay_odds)


def back_value_index(model_prob: float, back_odds: float) -> float:
    """Slot I21 — Back Value Index: EV of backing = p*odds - 1."""
    if not math.isfinite(model_prob) or not (0.0 <= model_prob <= 1.0):
        raise ScienceBatch2Error("model_prob must be in [0, 1]")
    if not math.isfinite(back_odds) or back_odds <= 1.0:
        raise ScienceBatch2Error("back_odds must be > 1")
    return float(model_prob * back_odds - 1.0)


def dutching_opportunity_score(odds: ArrayLike) -> dict[str, float]:
    """Slot I22 — Dutching Opportunity: 1 - Σ 1/odds_i over a mutually exclusive set.

    Positive values mean a Dutch book (arbitrage) exists; 0 is a fair book;
    negative is an overround. Odds must be > 1.
    """
    o = as_float_array(odds).reshape(-1)
    if o.size < 2:
        raise ScienceBatch2Error("need at least two mutually exclusive outcomes")
    if np.any(~np.isfinite(o)) or np.any(o <= 1.0):
        raise ScienceBatch2Error("odds must be finite and > 1")
    overround = float(np.sum(1.0 / o) - 1.0)
    return {"opportunity": float(-overround), "implied_sum": float(np.sum(1.0 / o)), "n": int(o.size)}


def late_goal_index(total_lambda: float, *, late_minutes: float = 15.0, match_length: float = 90.0) -> float:
    """Slot I24 — Late Goal Index: P(at least one goal in the last ``late_minutes``)."""
    return goal_timing_cdf(late_minutes, total_lambda, match_length=match_length)


def first_goal_risk(lambda_home: float, lambda_away: float) -> dict[str, float]:
    """Slot I25 — First Goal Risk: P(home opens), P(away opens), P(scoreless).

    Competing Poisson processes over the full match: P(scoreless)=e^{-(λH+λA)},
    P(home opens)=(λH/(λH+λA))(1-P(scoreless)).
    """
    for name, value in ("lambda_home", lambda_home), ("lambda_away", lambda_away):
        if not math.isfinite(value) or value < 0:
            raise ScienceBatch2Error(f"{name} must be finite and >= 0")
    total = lambda_home + lambda_away
    p0 = math.exp(-total)
    if total == 0:
        return {"p_home_opens": 0.0, "p_away_opens": 0.0, "p_scoreless": 1.0}
    return {
        "p_home_opens": (lambda_home / total) * (1.0 - p0),
        "p_away_opens": (lambda_away / total) * (1.0 - p0),
        "p_scoreless": float(p0),
    }


def second_goal_risk(lambda_home: float, lambda_away: float) -> float:
    """Slot I26 — Second Goal Risk: P(total goals ≥ 2) under independent Poissons.

    P(N>=2)=1-e^{-Λ}(1+Λ), Λ=λH+λA. Distinct from I25 (first-goal split).
    """
    for name, value in ("lambda_home", lambda_home), ("lambda_away", lambda_away):
        if not math.isfinite(value) or value < 0:
            raise ScienceBatch2Error(f"{name} must be finite and >= 0")
    total = lambda_home + lambda_away
    return float(1.0 - math.exp(-total) * (1.0 + total))


def expected_dominance_index(lambda_home: float, lambda_away: float) -> float:
    """Slot I41 — Expected Dominance: (λH-λA)/(λH+λA) ∈ [-1,1], 0 if both 0."""
    for name, value in ("lambda_home", lambda_home), ("lambda_away", lambda_away):
        if not math.isfinite(value) or value < 0:
            raise ScienceBatch2Error(f"{name} must be finite and >= 0")
    total = lambda_home + lambda_away
    if total == 0:
        return 0.0
    return float((lambda_home - lambda_away) / total)


def first_half_explosiveness(
    lambda_home: float,
    lambda_away: float,
    *,
    ht_share: float = DEFAULT_HT_SHARE,
) -> float:
    """Slot I45 — First Half Explosiveness: P(HT total ≥ 2) under the period split."""
    rates = period_lambdas(lambda_home, lambda_away, ht_share=ht_share)
    lam = rates["lambda_ht_home"] + rates["lambda_ht_away"]
    return float(1.0 - math.exp(-lam) * (1.0 + lam))


def second_half_acceleration(
    lambda_home: float,
    lambda_away: float,
    *,
    ht_share: float = DEFAULT_HT_SHARE,
) -> float:
    """Slot I46 — Second Half Acceleration: λ_2H / λ_HT − 1 (0 = even split).

    Distinct from I45 (a probability of early goals). If λ_HT=0 and λ_2H>0
    returns +inf; both 0 returns NaN.
    """
    rates = period_lambdas(lambda_home, lambda_away, ht_share=ht_share)
    ht = rates["lambda_ht_home"] + rates["lambda_ht_away"]
    sh = rates["lambda_2h_home"] + rates["lambda_2h_away"]
    if ht == 0 and sh == 0:
        return float("nan")
    if ht == 0:
        return math.inf
    return float(sh / ht - 1.0)


def late_goal_susceptibility(
    lambda_concede: float,
    *,
    late_minutes: float = 15.0,
    match_length: float = 90.0,
) -> float:
    """Slot I47 — Late Goal Susceptibility: P(team concedes in the last window)."""
    return goal_timing_cdf(late_minutes, lambda_concede, match_length=match_length)


def rest_advantage_index(
    rest_days_home: float,
    rest_days_away: float,
    *,
    scale: float = 3.0,
) -> float:
    """Slot I60 — Rest Advantage Index: tanh-scaled rest difference.

    (1-e^{-dH/s}) - (1-e^{-dA/s}), distinct from slot 107 which also applies
    a long-layoff penalty and returns a richer rest report.
    """
    for name, value in ("rest_days_home", rest_days_home), ("rest_days_away", rest_days_away):
        if not math.isfinite(value) or value < 0:
            raise ScienceBatch2Error(f"{name} must be finite and >= 0")
    if not math.isfinite(scale) or scale <= 0:
        raise ScienceBatch2Error("scale must be > 0")
    return float((1.0 - math.exp(-rest_days_home / scale)) - (1.0 - math.exp(-rest_days_away / scale)))


def schedule_fatigue_index(matches_in_last_7_days: int) -> float:
    """Slot I61 — Schedule Fatigue: 1 - exp(-n / 2) for n matches in the last 7 days.

    Distinct from slot 109 (a count + congestion score using a configurable
    window). Acceptance: n=0 → 0; increasing n raises the index toward 1.
    """
    if not isinstance(matches_in_last_7_days, (int, np.integer)) or matches_in_last_7_days < 0:
        raise ScienceBatch2Error("matches_in_last_7_days must be an integer >= 0")
    return float(1.0 - math.exp(-float(matches_in_last_7_days) / 2.0))


def prediction_stability_index(probs_a: ArrayLike, probs_b: ArrayLike) -> float:
    """Slot I65 — Prediction Stability: 1 - TV(p_a, p_b) ∈ [0, 1]."""
    return float(1.0 - market_pressure_divergence(probs_a, probs_b))


def match_predictability_index(probs: ArrayLike) -> float:
    """Slot I67 — Match Predictability: 1 - H(p)/log(K) of a single 1X2 (or market) vector."""
    p = clip_simplex(probs)
    if np.any(np.isnan(p)):
        return float("nan")
    hmax = math.log(p.size)
    if hmax <= 0:
        return float("nan")
    return float(1.0 - shannon_entropy(p) / hmax)
