"""PRE-MATCH calendar, rest, standings and referee models (PL-15).

Laboratory definitions of standard counting / shrinkage statistics.
Not Futodds vendor formulas.
Slots: 107, 109, 113, 115, 139, 140, 141, 142, 143, 144.
"""

from __future__ import annotations

import math
from collections import defaultdict

import numpy as np
from numpy.typing import ArrayLike, NDArray

from futodds.science.batch2_common import ScienceBatch2Error, as_float_array
from futodds.science.distributions import poisson_pmf, poisson_pmf_range


def rest_engine(
    rest_days_home: float,
    rest_days_away: float,
    *,
    optimal_rest: float = 7.0,
    fatigue_scale: float = 3.0,
) -> dict[str, float]:
    """Slot 107 — Rest Engine: days of rest and a concave rest-effect score.

    effect(d) = 1 - exp(-d / fatigue_scale) - max(0, d-optimal_rest)/30
    which rises quickly up to roughly a week and then mildly penalises
    unusually long layoffs. ``rest_advantage`` = effect(home) - effect(away).

    PROPRIETARY_LAB_DEFINITION for the effect curve; the raw day counts are
    standard. Acceptance: more rest (below optimal) raises the effect;
    equal rest ⇒ advantage 0; negative days raise.
    """
    for name, value in ("rest_days_home", rest_days_home), ("rest_days_away", rest_days_away):
        if not math.isfinite(value) or value < 0:
            raise ScienceBatch2Error(f"{name} must be finite and >= 0")
    if not math.isfinite(optimal_rest) or optimal_rest <= 0:
        raise ScienceBatch2Error("optimal_rest must be > 0")
    if not math.isfinite(fatigue_scale) or fatigue_scale <= 0:
        raise ScienceBatch2Error("fatigue_scale must be > 0")

    def _effect(days: float) -> float:
        gain = 1.0 - math.exp(-days / fatigue_scale)
        layoff = max(0.0, days - optimal_rest) / 30.0
        return gain - layoff

    eh, ea = _effect(rest_days_home), _effect(rest_days_away)
    return {
        "rest_days_home": float(rest_days_home),
        "rest_days_away": float(rest_days_away),
        "rest_effect_home": float(eh),
        "rest_effect_away": float(ea),
        "rest_advantage": float(eh - ea),
    }


def fixture_congestion_model(
    match_ages_days: ArrayLike,
    *,
    window_days: float = 7.0,
) -> dict[str, float]:
    """Slot 109 — Fixture Congestion: count of finished matches in a look-back window.

    ``match_ages_days`` are days since each previous match (must be >= 0).
    congestion_score = n_in_window / (window_days / 3.5)  (1 ≈ a match every 3.5 days).

    Acceptance: empty history ⇒ 0; a match at age=window_days is included;
    ages > window are excluded; negative ages raise (no future fixtures).
    """
    if not math.isfinite(window_days) or window_days <= 0:
        raise ScienceBatch2Error("window_days must be finite and > 0")
    ages = as_float_array(match_ages_days).reshape(-1)
    if np.any(ages[np.isfinite(ages)] < 0):
        raise ScienceBatch2Error("match ages must be >= 0 (no future matches)")
    ages = ages[np.isfinite(ages)]
    n = int(np.sum(ages <= window_days))
    expected = window_days / 3.5
    return {
        "n_in_window": n,
        "window_days": float(window_days),
        "congestion_score": float(n / expected) if expected > 0 else float("nan"),
    }


def schedule_strength_model(
    opponent_strengths: ArrayLike,
    *,
    weights: ArrayLike | None = None,
) -> dict[str, float]:
    """Slot 113 — Schedule Strength: weighted mean of upcoming/past opponent strengths.

    Acceptance: uniform weights recover the arithmetic mean; empty or all-NaN
    input returns NaN; weights must be >= 0.
    """
    s = as_float_array(opponent_strengths).reshape(-1)
    if s.size == 0:
        return {"schedule_strength": float("nan"), "n": 0}
    if weights is None:
        w = np.ones_like(s)
    else:
        w = as_float_array(weights).reshape(-1)
        if w.size != s.size:
            raise ScienceBatch2Error("weights must align with opponent_strengths")
        if np.any(w[np.isfinite(w)] < 0):
            raise ScienceBatch2Error("weights must be >= 0")
    ok = np.isfinite(s) & np.isfinite(w)
    if not np.any(ok) or float(w[ok].sum()) <= 0:
        return {"schedule_strength": float("nan"), "n": int(ok.sum())}
    return {
        "schedule_strength": float(np.sum(s[ok] * w[ok]) / w[ok].sum()),
        "n": int(ok.sum()),
    }


def standings_engine(
    results: list[tuple[str, str, int, int]],
) -> list[dict[str, object]]:
    """Slot 115 — Standings Engine: league table from finished (home, away, hg, ag) results.

    Ordering: points, then goal difference, then goals scored, then name.
    Acceptance: a 2-1 result awards 3/0 points and +1/-1 GD; draws award 1
    point each; every team that appears is listed; input goals must be >= 0.
    """
    if not results:
        return []
    stats: dict[str, dict[str, int]] = defaultdict(
        lambda: dict(played=0, wins=0, draws=0, losses=0, gf=0, ga=0, points=0)
    )
    for row in results:
        if len(row) != 4:
            raise ScienceBatch2Error("each result must be (home, away, home_goals, away_goals)")
        home, away, hg, ag = row
        if not home or not away or home == away:
            raise ScienceBatch2Error("home and away must be distinct non-empty names")
        if not isinstance(hg, (int, np.integer)) or not isinstance(ag, (int, np.integer)):
            raise ScienceBatch2Error("goals must be integers")
        if hg < 0 or ag < 0:
            raise ScienceBatch2Error("goals must be >= 0")
        stats[str(home)]["played"] += 1
        stats[str(away)]["played"] += 1
        stats[str(home)]["gf"] += int(hg)
        stats[str(home)]["ga"] += int(ag)
        stats[str(away)]["gf"] += int(ag)
        stats[str(away)]["ga"] += int(hg)
        if hg > ag:
            stats[str(home)]["wins"] += 1
            stats[str(home)]["points"] += 3
            stats[str(away)]["losses"] += 1
        elif hg < ag:
            stats[str(away)]["wins"] += 1
            stats[str(away)]["points"] += 3
            stats[str(home)]["losses"] += 1
        else:
            stats[str(home)]["draws"] += 1
            stats[str(away)]["draws"] += 1
            stats[str(home)]["points"] += 1
            stats[str(away)]["points"] += 1
    table = []
    for team, s in stats.items():
        table.append(
            {
                "team": team,
                "played": s["played"],
                "wins": s["wins"],
                "draws": s["draws"],
                "losses": s["losses"],
                "goals_for": s["gf"],
                "goals_against": s["ga"],
                "goal_difference": s["gf"] - s["ga"],
                "points": s["points"],
            }
        )
    table.sort(key=lambda r: (-r["points"], -r["goal_difference"], -r["goals_for"], r["team"]))
    for i, row in enumerate(table, start=1):
        row["position"] = i
    return table


def referee_strictness(
    referee_cards_per_match: float,
    league_cards_per_match: float,
) -> float:
    """Slot 140 — Referee Strictness = referee card rate / league card rate."""
    if not math.isfinite(referee_cards_per_match) or referee_cards_per_match < 0:
        raise ScienceBatch2Error("referee_cards_per_match must be finite and >= 0")
    if not math.isfinite(league_cards_per_match) or league_cards_per_match <= 0:
        raise ScienceBatch2Error("league_cards_per_match must be finite and > 0")
    return float(referee_cards_per_match / league_cards_per_match)


def referee_home_bias(
    referee_home_win_rate: float,
    league_home_win_rate: float,
) -> float:
    """Slot 141 — Referee Home Bias = referee home-win rate − league baseline."""
    for name, value in (
        ("referee_home_win_rate", referee_home_win_rate),
        ("league_home_win_rate", league_home_win_rate),
    ):
        if not math.isfinite(value) or value < 0 or value > 1:
            raise ScienceBatch2Error(f"{name} must be a probability in [0, 1]")
    return float(referee_home_win_rate - league_home_win_rate)


def referee_card_rate_model(
    expected_cards: float,
    *,
    max_cards: int = 12,
) -> dict[str, object]:
    """Slot 142 — Referee Card Rate Model: Poisson PMF of total cards."""
    if not math.isfinite(expected_cards) or expected_cards < 0:
        raise ScienceBatch2Error("expected_cards must be finite and >= 0")
    if max_cards < 0:
        raise ScienceBatch2Error("max_cards must be >= 0")
    return {
        "lambda": float(expected_cards),
        "pmf": poisson_pmf_range(expected_cards, max_cards),
        "p_over_3_5": float(1.0 - sum(float(poisson_pmf(k, expected_cards)) for k in range(0, 4))),
    }


def referee_penalty_model(
    expected_penalties: float,
    *,
    max_penalties: int = 4,
) -> dict[str, object]:
    """Slot 143 — Referee Penalty Model: Poisson PMF of penalties awarded."""
    if not math.isfinite(expected_penalties) or expected_penalties < 0:
        raise ScienceBatch2Error("expected_penalties must be finite and >= 0")
    if max_penalties < 0:
        raise ScienceBatch2Error("max_penalties must be >= 0")
    p0 = float(math.exp(-expected_penalties))
    return {
        "lambda": float(expected_penalties),
        "pmf": poisson_pmf_range(expected_penalties, max_penalties),
        "p_at_least_one": float(1.0 - p0),
    }


def match_aggression_model(
    team_foul_rate_home: float,
    team_foul_rate_away: float,
    *,
    referee_strictness_factor: float = 1.0,
) -> dict[str, float]:
    """Slot 144 — Match Aggression: expected fouls scaled by referee strictness.

    E[fouls] = (home_rate + away_rate) * strictness_factor.
    Acceptance: factor=1 recovers the sum of rates; factor=0 yields 0;
    rates and the factor must be >= 0.
    """
    for name, value in (
        ("team_foul_rate_home", team_foul_rate_home),
        ("team_foul_rate_away", team_foul_rate_away),
        ("referee_strictness_factor", referee_strictness_factor),
    ):
        if not math.isfinite(value) or value < 0:
            raise ScienceBatch2Error(f"{name} must be finite and >= 0")
    expected = (team_foul_rate_home + team_foul_rate_away) * referee_strictness_factor
    return {
        "expected_fouls": float(expected),
        "expected_fouls_home": float(team_foul_rate_home * referee_strictness_factor),
        "expected_fouls_away": float(team_foul_rate_away * referee_strictness_factor),
        "referee_strictness_factor": float(referee_strictness_factor),
    }


def referee_match_adjustment(
    referee_rate: float,
    league_rate: float,
    *,
    n_referee_matches: int,
    prior_strength: float = 10.0,
) -> dict[str, float]:
    """Slot 139 — Referee Model: shrunk adjustment of a referee rate to a league prior.

    posterior = (n * referee_rate + k * league_rate) / (n + k)
    adjustment = posterior - league_rate

    Distinct from slots 140–144 (which are raw ratios, bias, or PMFs).
    Acceptance: n=0 recovers the league rate (adjustment 0); large n recovers
    the raw referee rate; k and n must be > 0 / >= 0 respectively.
    """
    for name, value in ("referee_rate", referee_rate), ("league_rate", league_rate):
        if not math.isfinite(value) or value < 0:
            raise ScienceBatch2Error(f"{name} must be finite and >= 0")
    if not isinstance(n_referee_matches, (int, np.integer)) or n_referee_matches < 0:
        raise ScienceBatch2Error("n_referee_matches must be an integer >= 0")
    if not math.isfinite(prior_strength) or prior_strength <= 0:
        raise ScienceBatch2Error("prior_strength must be finite and > 0")
    n = float(n_referee_matches)
    k = float(prior_strength)
    posterior = (n * referee_rate + k * league_rate) / (n + k)
    return {
        "posterior_rate": float(posterior),
        "adjustment": float(posterior - league_rate),
        "n": int(n_referee_matches),
        "prior_strength": k,
    }
