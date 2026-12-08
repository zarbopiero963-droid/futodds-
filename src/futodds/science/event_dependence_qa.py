"""Diagnostic probability of joint events; no odds, sizing or trading routes."""
from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction


def binary_joint_predictive(counts_00_01_10_11: Sequence[int]) -> tuple[Fraction, ...]:
    """Posterior predictive cells, joint 2×2 multinomial with Dirichlet(½,…,½).

    Only for four admissible cells from the same observation population;
    the caller must exclude structurally impossible combinations.
    """
    if len(counts_00_01_10_11) != 4 or any(
        type(x) is not int or x < 0 for x in counts_00_01_10_11
    ):
        raise ValueError("Four nonnegative integer cell counts are required.")
    total = sum(counts_00_01_10_11)
    if not total:
        raise ValueError("No joint event observations.")
    return tuple(Fraction(2 * x + 1, 2 * total + 4) for x in counts_00_01_10_11)


def triple_intersection_bounds(
    marginals: Sequence[Fraction], pairwise_ab_ac_bc: Sequence[Fraction],
) -> tuple[Fraction, Fraction]:
    """Sharp bound on P(A∩B∩C) under exact marginal and pairwise probabilities."""
    if len(marginals) != 3 or len(pairwise_ab_ac_bc) != 3 or any(
        not (isinstance(x, Fraction) or type(x) is int) or not 0 <= x <= 1
        for x in (*marginals, *pairwise_ab_ac_bc)
    ):
        raise ValueError("Three exact marginals and three exact pairwise probabilities required.")
    a, b, c = map(Fraction, marginals)
    ab, ac, bc = map(Fraction, pairwise_ab_ac_bc)
    lower = max(Fraction(), ab + ac - a, ab + bc - b, ac + bc - c)
    upper = min(ab, ac, bc, 1 - a - b - c + ab + ac + bc)
    if lower > upper:
        raise ValueError("Pairwise and marginal probabilities are jointly inconsistent.")
    return lower, upper
