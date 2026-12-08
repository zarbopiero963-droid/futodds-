"""Audit existing ScoreMatrix against rational Asian handicap settlement.

On quarter lines the current engine averages adjacent legs, which is not the
joint probability of the five settlement outcomes. Never substitute one for
the other. This standalone audit cannot place orders or compute prices.
"""
from fractions import Fraction
from math import isclose

from futodds.science.markets import ScoreMatrix


OUTCOMES = ("win", "half_win", "push", "half_loss", "loss")


def _assert_close(got, expected):
    if not isclose(got, float(expected), abs_tol=1e-13, rel_tol=1e-13):
        raise ValueError("engine projection differs from rational oracle")


def audit_score_grid(grid, quarter_ticks, *, side="home"):
    """Audit a square exact retained grid; unknown exterior is not normalized.

    The engine is exercised only on the conditional retained grid. Full-space
    outcomes below use absolute retained mass and interval-valued missing mass.
    """
    if (type(quarter_ticks) is not int or abs(quarter_ticks) > 40
        or side not in ("home", "away")):
        raise ValueError("use bounded integer quarter ticks and a valid side")
    if not isinstance(grid, (tuple,list)) or not 1 <= len(grid) <= 16:
        raise ValueError("invalid bounded score grid")
    n = len(grid)
    if any(not isinstance(row,(tuple,list)) or len(row) != n for row in grid):
        raise ValueError("score grid must be square")
    if any(type(x) not in (int,Fraction) or not 0 <= x <= 1 for row in grid for x in row):
        raise ValueError("invalid score mass")
    weights = [[Fraction(x) for x in row] for row in grid]
    retained = sum((sum(row) for row in weights),Fraction(0))
    if not 0 < retained <= 1:
        raise ValueError("retained mass must be in (0,1]")
    missing = 1-retained

    absolute = dict.fromkeys(OUTCOMES,Fraction(0))
    legs = dict.fromkeys(("win","push","loss"),Fraction(0))
    quarter = quarter_ticks % 2 != 0
    matrix = ScoreMatrix([[float(x/retained) for x in row] for row in weights])
    score = matrix.correct_score()
    ordinary = {key: Fraction(0) for key in ("home", "draw", "away", "btts_yes", "over_25")}
    for h, row in enumerate(weights):
        for a, mass in enumerate(row):
            _assert_close(score[f"{h}-{a}"], mass/retained)
            ordinary["home" if h > a else "away" if h < a else "draw"] += mass
            if h and a:
                ordinary["btts_yes"] += mass
            if h + a >= 3:
                ordinary["over_25"] += mass
            d = h-a if side == "home" else a-h
            adjusted = 4*d + quarter_ticks
            if adjusted == 0: key = "push"
            elif quarter and adjusted == 1: key = "half_win"
            elif quarter and adjusted == -1: key = "half_loss"
            elif adjusted > 0: key = "win"
            else: key = "loss"
            absolute[key] += mass
            for k in (-1,1) if quarter else (0,):
                x = adjusted + k
                leg_key = "win" if x > 0 else ("loss" if x < 0 else "push")
                legs[leg_key] += mass / (2 if quarter else 1)

    got = matrix.asian_handicap(quarter_ticks/4, side=side)
    for k in OUTCOMES:
        _assert_close(got[k], legs.get(k, 0)/retained)
    outcome = matrix.one_x_two()
    for key in ("home","draw","away"):
        _assert_close(outcome[key], ordinary[key]/retained)
    _assert_close(matrix.btts()["yes"], ordinary["btts_yes"]/retained)
    _assert_close(matrix.over_under(2.5)["over"], ordinary["over_25"]/retained)
    if quarter_ticks == 0:
        _assert_close(outcome[side],absolute["win"]/retained)
        _assert_close(outcome["draw"],absolute["push"]/retained)

    # For any possible exterior score (unbounded nonnegative scores outside
    # a finite square), every integer margin is possible. The line phase
    # determines whether any integer margin can push or half-settle.
    possible = {"win","loss"}
    if quarter_ticks % 4 == 0: possible.add("push")
    if quarter: possible.add("half_win" if quarter_ticks % 4 == 1 else "half_loss")
    return {
        "scope": "OFFLINE_AUDIT_ONLY", "engine_mass": "CONDITIONAL_ON_RETAINED_ONLY",
        "retained": retained, "unknown": missing,
        "true_outcomes": {k:(v,v + (missing if k in possible else 0)) for k,v in absolute.items()},
        "engine_result_semantics": "ADJACENT_LEG_MIX_NOT_SETTLEMENT" if quarter else "EXACT_ON_RETAINED",
        "observed_semantic_gap": bool(absolute["half_win"] or absolute["half_loss"]),
        "conditional_leg_mass": {k:v/retained for k,v in legs.items()},
        "conditional_markets": {k:v/retained for k,v in ordinary.items()},
    }
