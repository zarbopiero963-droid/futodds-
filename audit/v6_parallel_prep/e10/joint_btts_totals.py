"""E10 research: joint BTTS × total-goal probabilities and admissibility."""
from fractions import Fraction

from projection_contract import project


ATOMS = (("yes", "over"), ("yes", "under"), ("no", "over"), ("no", "under"))


def joint_btts_totals(grid, k, *, tail=None):
    """Decompose total >k vs <=k and BTTS into four jointly exclusive atoms.

    Bounds are unconditional. Unknown exterior mass can be allocated among
    feasible atoms, but only once in total. No implied price or fit.
    """
    if type(k) is not int or not 0 <= k <= 62:
        raise ValueError("use a bounded nonnegative integer goal threshold")
    base = project(grid, tail)
    minimum_exterior = min(len(grid), len(grid[0]))
    feasible = {
        ("yes", "over"): True,
        ("yes", "under"): k >= minimum_exterior + 1,
        ("no", "over"): True,
        ("no", "under"): k >= minimum_exterior,
    }
    atom_mass = dict.fromkeys(ATOMS, Fraction(0))

    def add(h, a, p):
        atom = ("yes" if h and a else "no", "over" if h + a > k else "under")
        atom_mass[atom] += p

    for h, row in enumerate(grid):
        for a, p in enumerate(row):
            add(h, a, p)
    if tail is not None:
        for (h, a), p in tail.items():
            add(h, a, p)
    unknown = base["unknown"]
    atom_bounds = {key: (p, p + unknown * feasible[key]) for key, p in atom_mass.items()}
    return {"scope": "SYNTHETIC_PROJECTION_ONLY", "unknown": unknown,
            "atom_bounds": atom_bounds}


def joint_admissible(receipt, proposed):
    """Require one coherent exact distribution, not just marginal upper bounds."""
    bounds = receipt["atom_bounds"]
    if not isinstance(proposed, dict) or proposed.keys() != bounds.keys():
        return False
    return (all(type(v) in (Fraction, int) and bounds[key][0] <= v <= bounds[key][1]
                for key, v in proposed.items())
            and sum(proposed.values(), Fraction(0)) == 1)
