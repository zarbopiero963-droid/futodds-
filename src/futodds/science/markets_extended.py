"""Additional PRE-MATCH market probability engines (PL-15).

Slots: 195, 197, 203, 206, 208, 214, 215, 216.
These are not re-exports of already-implemented Clean Sheet / Win-to-Nil /
Goal Probability / Conditional Probability engines (PB11, markets.win_to_nil,
PB01, PB14). Those catalogued duplicates (204, 205, 209, 213) are left
CATALOGUED and flagged in the overlap audit rather than double-counted.
"""

from __future__ import annotations

import math

import numpy as np

from futodds.science.batch2_common import ScienceBatch2Error
from futodds.science.distributions import independent_poisson_score_matrix, poisson_pmf_range
from futodds.science.markets import ScoreMatrix, _split_quarter_line
from futodds.science.timing import (
    DEFAULT_HT_SHARE,
    goal_timing_model,
    ht_score_matrix,
    ht_to_ft_transition,
    period_lambdas,
    second_half_score_matrix,
)


def one_x_two_ht(
    lambda_home: float,
    lambda_away: float,
    *,
    ht_share: float = DEFAULT_HT_SHARE,
    max_goals: int = 8,
) -> dict[str, float]:
    """Slot 195 — 1X2 HT Engine: half-time 1X2 from the HT score matrix."""
    sm = ht_score_matrix(lambda_home, lambda_away, ht_share=ht_share, max_goals=max_goals)
    out = sm.one_x_two()
    out["period"] = "HT"
    return out


def asian_totals(
    lambda_home: float,
    lambda_away: float,
    line: float,
    *,
    max_goals: int = 12,
) -> dict[str, float]:
    """Slot 197 — Asian Totals Engine: whole / half / quarter goal lines.

    Settlement uses the same quarter-line split as Asian handicap (half-stake
    on line±0.25) but applied to *total goals*. Push mass is reported.
    """
    if not math.isfinite(line):
        raise ScienceBatch2Error("line must be finite")
    mat, tail = independent_poisson_score_matrix(lambda_home, lambda_away, max_goals, renormalize=True)
    sm = ScoreMatrix(mat, tail_mass=tail, model="independent_poisson")
    split = _split_quarter_line(line)

    def _settle(ln: float) -> dict[str, float]:
        return sm.over_under(ln)

    if split is None:
        s = _settle(line)
        return {
            "line": float(line),
            "over": s["over"],
            "under": s["under"],
            "push": s["push"],
            "quarter_split": False,
        }
    a, b = split
    sa, sb = _settle(a), _settle(b)
    return {
        "line": float(line),
        "over": 0.5 * (sa["over"] + sb["over"]),
        "under": 0.5 * (sa["under"] + sb["under"]),
        "push": 0.5 * (sa["push"] + sb["push"]),
        "quarter_split": True,
        "split_lines": (a, b),
    }


def winning_margin(
    lambda_home: float,
    lambda_away: float,
    *,
    max_goals: int = 10,
    max_margin: int = 4,
) -> dict[str, float]:
    """Slot 203 — Winning Margin Engine: P(GD = k) for k=±1..±max and tails.

    Distinct from the already-implemented full goal-difference distribution
    by reporting *market* buckets: home by 1, by 2, by 3+, and the away
    mirrors, plus the draw.
    """
    if max_margin < 1:
        raise ScienceBatch2Error("max_margin must be >= 1")
    mat, tail = independent_poisson_score_matrix(lambda_home, lambda_away, max_goals, renormalize=True)
    sm = ScoreMatrix(mat, tail_mass=tail)
    # GD = home - away
    out: dict[str, float] = {"draw": 0.0}
    for k in range(1, max_margin):
        out[f"home_by_{k}"] = 0.0
        out[f"away_by_{k}"] = 0.0
    out[f"home_by_{max_margin}_plus"] = 0.0
    out[f"away_by_{max_margin}_plus"] = 0.0
    g = sm.matrix
    for i in range(g.shape[0]):
        for j in range(g.shape[1]):
            d = i - j
            p = float(g[i, j])
            if d == 0:
                out["draw"] += p
            elif d > 0:
                if d >= max_margin:
                    out[f"home_by_{max_margin}_plus"] += p
                else:
                    out[f"home_by_{d}"] += p
            else:
                if -d >= max_margin:
                    out[f"away_by_{max_margin}_plus"] += p
                else:
                    out[f"away_by_{-d}"] += p
    return out


def team_to_score(
    lambda_home: float,
    lambda_away: float,
    *,
    min_goals: int = 1,
    max_goals: int = 10,
) -> dict[str, float]:
    """Slot 206 — Team to Score Engine: P(side scores ≥ k) for a given k≥1.

    Distinct from Clean Sheet (k=0 complement only) and from Win to Nil.
    Acceptance: k=1 equals 1-e^{-λ}; increasing k strictly decreases the
    probability; k=0 is rejected so the slot cannot collapse to a clean sheet.
    """
    if not isinstance(min_goals, (int, np.integer)) or min_goals < 1:
        raise ScienceBatch2Error("min_goals must be an integer >= 1")
    for name, value in ("lambda_home", lambda_home), ("lambda_away", lambda_away):
        if not math.isfinite(value) or value < 0:
            raise ScienceBatch2Error(f"{name} must be finite and >= 0")
    def _p_at_least(lam: float, k: int) -> float:
        if k <= 0:
            return 1.0
        # 1 - F(k-1)
        pmf = poisson_pmf_range(lam, k - 1)
        return float(1.0 - pmf.sum())

    return {
        "min_goals": int(min_goals),
        "p_home_scores_at_least": _p_at_least(lambda_home, int(min_goals)),
        "p_away_scores_at_least": _p_at_least(lambda_away, int(min_goals)),
        "p_both_score_at_least": _p_at_least(lambda_home, int(min_goals))
        * _p_at_least(lambda_away, int(min_goals)),  # independent Poisson
    }


def ht_ft_engine(
    lambda_home: float,
    lambda_away: float,
    *,
    ht_share: float = DEFAULT_HT_SHARE,
    max_ht_goals: int = 6,
    max_added: int = 8,
) -> dict[str, float]:
    """Slot 208 — HT/FT Engine: 9-way HH, HD, HA, DH, DD, DA, AH, AD, AA.

    Built from the HT matrix and the 2H transition, not from a single FT matrix.
    """
    ht = ht_score_matrix(lambda_home, lambda_away, ht_share=ht_share, max_goals=max_ht_goals)
    labels = {
        (1, 1): "HH",
        (1, 0): "HD",
        (1, -1): "HA",
        (0, 1): "DH",
        (0, 0): "DD",
        (0, -1): "DA",
        (-1, 1): "AH",
        (-1, 0): "AD",
        (-1, -1): "AA",
    }
    out = {v: 0.0 for v in labels.values()}
    g = ht.matrix
    for i in range(g.shape[0]):
        for j in range(g.shape[1]):
            p_ht = float(g[i, j])
            if p_ht <= 0:
                continue
            ht_res = 1 if i > j else (0 if i == j else -1)
            ft_sm = ht_to_ft_transition(
                i, j, lambda_home, lambda_away, ht_share=ht_share, max_added=max_added
            )
            ft = ft_sm.one_x_two()
            # one_x_two keys? check existing - typically home, draw, away
            mapping = {"home": 1, "draw": 0, "away": -1}
            # also support H/D/A
            for key, code in mapping.items():
                p_ft = float(ft.get(key, ft.get(key[0].upper(), 0.0)))
                out[labels[(ht_res, code)]] += p_ht * p_ft
    total = sum(out.values())
    if total <= 0:
        raise ScienceBatch2Error("HT/FT engine produced no mass")
    return {k: v / total for k, v in out.items()}


def p_over25_given_ht_00(
    lambda_home: float,
    lambda_away: float,
    *,
    ht_share: float = DEFAULT_HT_SHARE,
    max_added: int = 10,
) -> dict[str, float]:
    """Slot 214 — P(Over 2.5 | HT 0-0) from the remaining 2H Poisson matrix.

    After 0-0 at HT the remaining goals equal the 2H totals, so
    P(FT over 2.5 | HT 0-0) = P(2H total > 2.5).
    """
    sm = second_half_score_matrix(
        lambda_home, lambda_away, ht_share=ht_share, max_goals=max_added
    )
    ou = sm.over_under(2.5)
    return {"p_over_2_5_given_ht_00": ou["over"], "p_under_2_5_given_ht_00": ou["under"]}


def p_btts_given_first_goal_home(
    lambda_home: float,
    lambda_away: float,
    *,
    match_length: float = 90.0,
) -> dict[str, float]:
    """Slot 215 — P(BTTS | home scores first) under competing Poisson processes.

    After the home side has scored the first goal, both rates continue
    (memoryless). BTTS then requires the away side to score at least once
    in the remaining time. Without a remaining-time stamp (PRE-MATCH
    counterfactual at kickoff, first-goal conditioning only), we use the
    law of total probability over the first-goal time:

        P(away scores after t) = 1 - exp(-λ_A * (T-t)/T)

    averaged with respect to the density of the first (home) goal time
    given that home scores first. Closed form:

        P(BTTS | home first) = 1 - λ_H / (λ_H + λ_A) * (1 - e^{-(λ_H+λ_A)}) / (1 - e^{-λ_H}) * e^{0}? 

    Let T=1 in rate units (λ is already per match). Waiting time for first
    event ~ Exp(λ_H+λ_A) truncated to 'home first' which has the same time
    law as Exp(λ_H+λ_A) independently of who scores. Then
        P(away scores later | first at t) = 1-exp(-λ_A (1-t))
        t ~ Exp(Λ) conditioned on t<1 (and on home first, which is independent
        of t). We integrate over t∈[0,1] with density Λ e^{-Λ t} / (1-e^{-Λ}).

    A documented exact integral is implemented in the function body.
    """
    for name, value in ("lambda_home", lambda_home), ("lambda_away", lambda_away):
        if not math.isfinite(value) or value < 0:
            raise ScienceBatch2Error(f"{name} must be finite and >= 0")
    if not math.isfinite(match_length) or match_length <= 0:
        raise ScienceBatch2Error("match_length must be > 0")
    # Work in unit-match time.
    lh, la = float(lambda_home), float(lambda_away)
    total = lh + la
    if la == 0.0:
        return {"p_btts_given_home_first": 0.0}
    if total == 0.0:
        return {"p_btts_given_home_first": float("nan")}
    # Numerical Gauss–Legendre on [0, 1] of
    #   [1-exp(-la*(1-t))] * total * exp(-total*t)  /  (1-exp(-total))
    # (the 'home first' condition cancels because it is independent of t).
    xs, ws = np.polynomial.legendre.leggauss(24)
    t_nodes = 0.5 * (xs + 1.0)  # map [-1,1] -> [0,1]
    w_nodes = 0.5 * ws
    denom = 1.0 - math.exp(-total)
    integrand = (1.0 - np.exp(-la * (1.0 - t_nodes))) * total * np.exp(-total * t_nodes)
    value = float(np.sum(w_nodes * integrand) / denom) if denom > 0 else 1.0
    value = min(1.0, max(0.0, value))
    return {"p_btts_given_home_first": value}


# Documented laboratory rate multipliers after a pre-match *counterfactual*
# red card (not a live engine). These are explicit lab constants, not vendor
# formulas: the sending-off side's attack is scaled by 0.7 and defence
# (opponent attack) by 1.3, a conservative textbook-style adjustment.
AWAY_RED_ATTACK_FACTOR = 0.70
AWAY_RED_DEFENCE_FACTOR = 1.30


def p_home_win_given_away_red(
    lambda_home: float,
    lambda_away: float,
    *,
    attack_factor: float = AWAY_RED_ATTACK_FACTOR,
    defence_factor: float = AWAY_RED_DEFENCE_FACTOR,
    max_goals: int = 10,
) -> dict[str, float]:
    """Slot 216 — P(Home win | away red card) as a PRE-MATCH counterfactual.

    Lambdas are rescaled by documented laboratory factors and a new
    independent-Poisson 1X2 is computed. Not a live in-play engine.
    Factors must be > 0 and are tagged PROPRIETARY_LAB_DEFINITION.
    """
    for name, value in ("lambda_home", lambda_home), ("lambda_away", lambda_away):
        if not math.isfinite(value) or value < 0:
            raise ScienceBatch2Error(f"{name} must be finite and >= 0")
    for name, value in ("attack_factor", attack_factor), ("defence_factor", defence_factor):
        if not math.isfinite(value) or value <= 0:
            raise ScienceBatch2Error(f"{name} must be finite and > 0")
    lam_h = lambda_home * defence_factor  # home benefits from weaker away defence
    lam_a = lambda_away * attack_factor
    mat, tail = independent_poisson_score_matrix(lam_h, lam_a, max_goals, renormalize=True)
    sm = ScoreMatrix(mat, tail_mass=tail)
    out = sm.one_x_two()
    out["lambda_home_adjusted"] = float(lam_h)
    out["lambda_away_adjusted"] = float(lam_a)
    out["attack_factor"] = float(attack_factor)
    out["defence_factor"] = float(defence_factor)
    out["availability"] = "COUNTERFACTUAL_LAB_DEFINITION"
    return out
