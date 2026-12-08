"""E10 research fixture: exact score-market projections, not a fitted engine.

Provide a complete retained rectangle and optionally an exact finite exterior
partition. Omitting the exterior preserves unknown mass as event bounds.
All inputs are exact Fraction or int; no renormalization is performed.
"""
from fractions import Fraction


_LIMIT = 32


def _mass(value):
    if type(value) not in (int, Fraction) or not 0 <= value <= 1:
        raise ValueError("mass must be rational in [0, 1]")
    return Fraction(value)


def project(grid, tail=None):
    """Project (home x away) rectangle and optional exterior score->mass map.

    Result events are inclusive (lower, upper) unconditional bounds.
    "over_k.5" is represented by key k under "over", with total >= k+1.
    Omitted tail means no restriction on exterior scores; explicit empty
    tail means the retained grid already has unit mass.
    """
    if not isinstance(grid, (list, tuple)) or not 1 <= len(grid) <= _LIMIT:
        raise ValueError("home axis out of bounds")
    if not isinstance(grid[0], (list, tuple)) or not 1 <= len(grid[0]) <= _LIMIT:
        raise ValueError("away axis out of bounds")
    nr, nc = len(grid), len(grid[0])
    if any(not isinstance(row, (list, tuple)) or len(row) != nc for row in grid):
        raise ValueError("ragged score grid")
    retained = {(h, a): _mass(value) for h, row in enumerate(grid)
                for a, value in enumerate(row)}
    retained_mass = sum(retained.values(), Fraction(0))
    missing = 1 - retained_mass
    if missing < 0:
        raise ValueError("retained mass exceeds one")
    known = retained.copy()
    if tail is not None:
        if not isinstance(tail, dict) or len(tail) > _LIMIT ** 2:
            raise ValueError("invalid bounded tail")
        for score, value in tail.items():
            if (not isinstance(score, tuple) or len(score) != 2 or
                any(type(n) is not int or not 0 <= n < _LIMIT for n in score)
                or score in retained):
                raise ValueError("invalid exterior score")
            known[score] = _mass(value)
        if sum(known.values(), Fraction(0)) != 1:
            raise ValueError("explicit exterior does not close mass")
    unknown = missing if tail is None else Fraction(0)
    # Any exterior score is allowed for the unknown-tail mode. One exterior
    # axis starts at nr (home) or nc (away), with the other axis starting at 0.
    # For 1X2 and BTTS, each outcome is possible somewhere in the exterior.
    # For goal totals, all exterior scores have at least min(nr,nc) goals.
    def bounds(predicate, possible=True, forced=False):
        subtotal = sum((p for (h, a), p in known.items() if predicate(h, a)), Fraction(0))
        return subtotal + unknown * forced, subtotal + unknown * possible

    totals = {
        g: bounds(lambda h, a, g=g: h + a == g, possible=g >= min(nr, nc))
        for g in range(2 * _LIMIT - 1)
    }
    # Complement the Over interval; avoid treating marginal upper bounds as
    # jointly attainable. Exact totals above the reporting cap remain valid
    # possible exterior outcomes and are included in Over intervals.
    over = {
        k: bounds(lambda h, a, k=k: h + a > k, forced=k < min(nr, nc))
        for k in range(2 * _LIMIT - 1)
    }
    under = {k: (1 - hi, 1 - lo) for k, (lo, hi) in over.items()}
    return {
        "retained": retained_mass, "closed_tail": tail is not None or not missing,
        "unknown": unknown, "scope": "SYNTHETIC_PROJECTION_ONLY",
        "1x2": {"home": bounds(lambda h, a: h > a),
                "draw": bounds(lambda h, a: h == a),
                "away": bounds(lambda h, a: h < a)},
        "btts": {"yes": bounds(lambda h, a: min(h, a) > 0),
                 "no": bounds(lambda h, a: min(h, a) == 0)},
        "totals": totals, "over": over, "under": under,
    }
