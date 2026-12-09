"""PRE-MATCH proprietary indicators (form, efficiency, stability, openness).

All indicators consume only features available strictly before kickoff.
They are technical implementations (IMPLEMENTED) and are NOT_TRAINED /
NOT_VALIDATED until a walk-forward artifact is attached.
Formulas are PROPRIETARY_FUTODDS, not Futodds vendor formulas.
"""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

from futodds.science.descriptive import coefficient_of_variation, sample_mean
from futodds.science.indicators_core import shannon_entropy


class IndicatorPrematchError(ValueError):
    """Invalid pre-match indicator input."""


_EPS = 1e-12


def _f(x: float | None) -> float:
    if x is None:
        return float("nan")
    return float(x)


def _finite(*xs: float) -> bool:
    return all(math.isfinite(float(x)) for x in xs)


def pace_index(expected_total_goals: float, league_total_goals: float) -> float:
    """Expected match total relative to the league total (1 = league average)."""
    e, l = _f(expected_total_goals), _f(league_total_goals)
    if not _finite(e, l) or l <= _EPS:
        return float("nan")
    return e / l


def draw_risk(p_draw: float) -> float:
    """Identity transform of a PRE-MATCH draw probability (clipped to [0,1])."""
    p = _f(p_draw)
    if not math.isfinite(p):
        return float("nan")
    return float(min(max(p, 0.0), 1.0))


def scoring_consistency(goals_for_series: ArrayLike) -> float:
    """1 / (1+CV) of a team's historical goals-for series. Higher = more stable."""
    cv = coefficient_of_variation(goals_for_series)
    if not math.isfinite(cv):
        return float("nan")
    return float(1.0 / (1.0 + max(cv, 0.0)))


def defensive_reliability(goals_against_series: ArrayLike) -> float:
    """1 / (1+CV) of goals-against (lower volatility of concessions)."""
    return scoring_consistency(goals_against_series)


def attack_defence_mismatch(
    attack_home: float, defence_away: float, attack_away: float, defence_home: float
) -> float:
    """(att_H - def_A) - (att_A - def_H): positive favours the home attack edge."""
    vals = [_f(attack_home), _f(defence_away), _f(attack_away), _f(defence_home)]
    if not _finite(*vals):
        return float("nan")
    return (vals[0] - vals[1]) - (vals[2] - vals[3])


def home_away_asymmetry(home_rate: float, away_rate: float) -> float:
    """home_rate - away_rate for a comparable per-match statistic."""
    h, a = _f(home_rate), _f(away_rate)
    if not _finite(h, a):
        return float("nan")
    return h - a


def form_acceleration(recent_rate: float, baseline_rate: float) -> float:
    """Recent window minus longer baseline (positive = improving)."""
    r, b = _f(recent_rate), _f(baseline_rate)
    if not _finite(r, b):
        return float("nan")
    return r - b


def match_openness_index(expected_total_goals: float, league_total_goals: float) -> float:
    """Alias of pace_index, documented as an openness / goal-environment score."""
    return pace_index(expected_total_goals, league_total_goals)


def goal_correlation_index(p_btts: float, p_over_25: float) -> float:
    """Crude dependence remainder: P(BTTS) - P(O2.5) * scale-free residual.

    Under independence of scoring indicators the two probabilities are
    related but not equal; we return P(BTTS) / max(P(O2.5), eps) as a
    relative association index.
    """
    b, o = _f(p_btts), _f(p_over_25)
    if not _finite(b, o) or o <= _EPS:
        return float("nan")
    return b / o


def favourite_fragility(p_favourite: float, favourite_cs_rate: float) -> float:
    """1 - clean-sheet rate of the favourite, weighted by favourite status."""
    p, c = _f(p_favourite), _f(favourite_cs_rate)
    if not _finite(p, c):
        return float("nan")
    return float(p * (1.0 - min(max(c, 0.0), 1.0)))


def underdog_resistance(p_underdog: float, underdog_fts_rate: float) -> float:
    """Underdog probability times the rate of scoring at least once (FTS inverse)."""
    p, s = _f(p_underdog), _f(underdog_fts_rate)
    if not _finite(p, s):
        return float("nan")
    return float(p * min(max(s, 0.0), 1.0))


def upset_probability_index(p_favourite: float, p_underdog: float) -> float:
    """P(underdog win) / (P(favourite)+P(underdog)); excludes the draw."""
    f, u = _f(p_favourite), _f(p_underdog)
    if not _finite(f, u) or (f + u) <= _EPS:
        return float("nan")
    return u / (f + u)


def regression_potential(recent_rate: float, long_run_rate: float) -> float:
    """Long-run minus recent: positive means recent performance is below the baseline."""
    r, l = _f(recent_rate), _f(long_run_rate)
    if not _finite(r, l):
        return float("nan")
    return l - r


def performance_sustainability(recent_cv: float, long_run_cv: float) -> float:
    """1 / (1 + max(recent_cv, long_run_cv)); higher = more sustainable."""
    a, b = _f(recent_cv), _f(long_run_cv)
    vals = [v for v in (a, b) if math.isfinite(v)]
    if not vals:
        return float("nan")
    return float(1.0 / (1.0 + max(0.0, max(vals))))


def scoreline_concentration(correct_score_probs: ArrayLike) -> float:
    """1 - normalized entropy of a correct-score distribution (0=flat, 1=degenerate)."""
    p = np.asarray(correct_score_probs, dtype=float)
    p = p[np.isfinite(p)]
    if p.size < 2 or p.sum() <= 0:
        return float("nan")
    p = p / p.sum()
    ent = shannon_entropy(p)
    max_ent = math.log(p.size)
    if max_ent <= _EPS:
        return float("nan")
    return float(1.0 - ent / max_ent)


def model_consensus_index(probability_vectors: ArrayLike) -> float:
    """1 - mean pairwise L1 distance / 2 of several probability vectors (0..1)."""
    arr = np.asarray(probability_vectors, dtype=float)
    if arr.ndim != 2 or arr.shape[0] < 2:
        return float("nan")
    m = arr.shape[0]
    total = 0.0
    pairs = 0
    for i in range(m):
        for j in range(i + 1, m):
            total += 0.5 * float(np.abs(arr[i] - arr[j]).sum())
            pairs += 1
    if pairs == 0:
        return float("nan")
    return float(1.0 - total / pairs)


def goal_drought_anomaly(failed_to_score_rate: float, league_fts_rate: float) -> float:
    """Team FTS rate minus the league baseline (positive = unusual drought)."""
    t, l = _f(failed_to_score_rate), _f(league_fts_rate)
    if not _finite(t, l):
        return float("nan")
    return t - l


def scoring_rate_deviation(team_gf: float, league_gf: float) -> float:
    t, l = _f(team_gf), _f(league_gf)
    if not _finite(t, l):
        return float("nan")
    return t - l


def opponent_adjusted_strength(team_gf: float, opponent_ga_allowed: float, league_gf: float) -> float:
    """Team scoring rate relative to the quality of defences faced, vs league."""
    t, o, l = _f(team_gf), _f(opponent_ga_allowed), _f(league_gf)
    if not _finite(t, o, l) or o <= _EPS or l <= _EPS:
        return float("nan")
    return (t / o) * l


def true_form_index(recent_ppg: float, baseline_ppg: float, n_recent: float, half_life_n: float = 5.0) -> float:
    """Sample-size-aware blend of recent and baseline points-per-game."""
    r, b, n, h = _f(recent_ppg), _f(baseline_ppg), _f(n_recent), _f(half_life_n)
    if not _finite(r, b, n, h) or h <= 0:
        return float("nan")
    w = n / (n + h)
    return float(w * r + (1.0 - w) * b)


def data_confidence_score(n: float, n_ref: float = 10.0) -> float:
    """n / (n + n_ref) in [0, 1]: how much weight a team-specific estimate deserves."""
    nn, nr = _f(n), _f(n_ref)
    if not _finite(nn, nr) or nn < 0 or nr <= 0:
        return float("nan")
    return float(nn / (nn + nr))


def finishing_efficiency(goals: float, expected_goals: float) -> float:
    """goals / xG (needs match-level or pre-match xG; undefined if xG<=0)."""
    g, x = _f(goals), _f(expected_goals)
    if not _finite(g, x) or x <= _EPS:
        return float("nan")
    return g / x


def finishing_overperformance(goals: float, expected_goals: float) -> float:
    g, x = _f(goals), _f(expected_goals)
    if not _finite(g, x):
        return float("nan")
    return g - x
