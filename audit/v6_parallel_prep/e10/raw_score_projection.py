"""Offline E10 admission and score-point bounds over a raw ScoreMatrix.

Integration requires the raw-mass contract from E08 / PR #43, in addition
to the existing E09/E11 gates. No production model or data is qualified here.
"""
from math import fsum, isclose, isfinite
from numbers import Real

from projection_contract import project


def _equal(got, expected):
    return (not isinstance(got, bool) and isinstance(got, Real)
            and isfinite(got) and 0 <= got <= 1
            and isclose(got, float(expected), rel_tol=1e-12, abs_tol=0.0))


def raw_score_projection(engine, grid, home, away, *, tail=None):
    """Check raw engine mass against a rational grid and project one score.

    The engine's out-of-grid zero is a sentinel, never used as a probability.
    An omitted exterior yields an interval; an explicit exterior must close
    mass, and gives exact point mass (zero for unlisted exterior scores).
    """
    # Conditional score maps report other=0 even after dropping a nonzero
    # tail. Closed numeric reports alone cannot establish raw semantics.
    if getattr(engine, "renormalized", None) is not False:
        raise ValueError("engine must explicitly declare unconditional raw mode")
    retained = project(grid)["retained"]
    projection = project(grid, tail)
    if any(type(x) is not int or x < 0 for x in (home, away)):
        raise ValueError("point score must be nonnegative integers")
    n = len(grid)
    if len(grid[0]) != n:
        raise ValueError("raw engine grid must be square")
    expected = {f"{h}-{a}": p for h, row in enumerate(grid) for a, p in enumerate(row)}
    expected["other"] = 1 - retained
    if not _equal(getattr(engine, "tail_mass", None), expected["other"]):
        raise ValueError("engine tail metadata disagrees with retained mass")
    scores = engine.correct_score()
    if (scores.keys() != expected.keys()
            or any(not _equal(scores[k], p) for k, p in expected.items())
            or not isclose(fsum(scores.values()), 1, abs_tol=1e-12, rel_tol=0)):
        raise ValueError("engine violates unconditional raw score closure")
    totals = engine.goal_count_distribution()
    retained_totals = dict.fromkeys(range(2 * n - 1), 0)
    for h, row in enumerate(grid):
        for a, p in enumerate(row):
            retained_totals[h + a] += p
    if (totals.keys() != retained_totals.keys()
            or any(not _equal(totals[k], p) for k, p in retained_totals.items())):
        raise ValueError("engine violates retained-only total-goals mass")
    point = engine.correct_score(home, away)
    inside = home < n and away < n
    if point.get("in_grid") is not inside:
        raise ValueError("engine point scope disagrees with supplied grid")
    if inside:
        p = grid[home][away]
        if not _equal(point.get("probability"), p):
            raise ValueError("engine point disagrees with raw score grid")
        bounds, basis = (p, p), "EXACT_RETAINED"
    elif tail is not None:
        p = tail.get((home, away), 0)
        bounds, basis = (p, p), "EXACT_DECLARED_EXTERIOR"
    elif projection["unknown"]:
        bounds, basis = (0, projection["unknown"]), "UNKNOWN_WITHIN_TAIL"
    else:
        bounds, basis = (0, 0), "EXACT_CLOSED_EXTERIOR"
    return {"scope": "OFFLINE_QUALIFICATION_ONLY", "point_basis": basis,
            "point_bounds": bounds, "retained": retained,
            "unknown": projection["unknown"], "retained_totals": retained_totals,
            "total_bounds": projection["totals"]}
