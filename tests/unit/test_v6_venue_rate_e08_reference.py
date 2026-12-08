"""E08 split venue rates. Companion pooled-fit validation is separate."""
from fractions import Fraction

import numpy as np
import pytest

from futodds.science.ratings import RatingError, home_away_split_strengths

TEAMS = ("a", "b", "c")
VALUES = (("a", "b", 3, 1, 2), ("a", "c", 1, 4, 1),
          ("b", "a", 0, 3, 2), ("b", "c", 3, 2, 1),
          ("c", "a", 2, 1, 3), ("c", "b", 1, 2, 1))
FIELDS = ("home_attack", "home_defence", "away_attack", "away_defence")


def _run(rows, shrink=0, iterables=False):
    a,b,c,d,e = tuple(zip(*rows))
    return home_away_split_strengths(iter(a) if iterables else a, iter(b) if iterables else b,
                                     c,d, weights=e, shrink=shrink)


def _atoms(rows, venue, goal):
    result = {}
    for team in TEAMS:
        atoms = [row[goal] for row in rows if row[venue] == team for _ in range(row[4])]
        result[team] = Fraction(sum(atoms), len(atoms))
    avg = sum(result.values()) / len(result)
    return {k: (v/avg if avg else v) for k,v in result.items()}


@pytest.mark.hard
@pytest.mark.parametrize("scale", [1, 2, 3])
def test_venue_rate_oracles_13_16(scale):
    rows = tuple((h,a,gH*scale,gA*scale,w) for h,a,gH,gA,w in VALUES)
    field_parameters = ((0,2),(0,3),(1,3),(1,2))
    for field,(venue,goal) in zip(FIELDS, field_parameters, strict=True):
        rate = _atoms(rows, venue, goal)
        for shrink in (Fraction(0), Fraction(1,4), Fraction(1)):
            data = _run(rows, shrink=float(shrink), iterables=True)
            side = "global_attack" if field.endswith("attack") else "global_defence"
            for team in TEAMS:
                pooled = Fraction.from_float(data[side][team])
                expected = (1-shrink)*rate[team] + shrink*pooled
                assert data[field][team] == pytest.approx(float(expected), rel=0, abs=1e-14)


@pytest.mark.fast
@pytest.mark.parametrize("incomplete", [
    ("a","b",3,np.nan,1), ("b","c",np.nan,2,1), ("x","b",np.nan,2,1),
    ("x","b",2,3,np.nan), ("b","x",2,np.inf,1),
])
def test_no_mixed_cohort_from_incomplete_match(incomplete):
    without = _run(VALUES, shrink=0.25)
    with_missing = _run((*VALUES,incomplete), shrink=0.25)
    assert with_missing == without


@pytest.mark.hard
@pytest.mark.parametrize("weight", [None, 0])
def test_local_role_without_support_returns_its_global_rating(weight):
    rows = tuple(row for row in VALUES if row[1] != "a") if weight is None else tuple(
        (*row[:4], weight) if row[1] == "a" else row for row in VALUES
    )
    for s in (0, 0.25, 1):
        variant = _run(rows, shrink=s)
        assert variant["away_attack"]["a"] == variant["global_attack"]["a"]
        assert variant["away_defence"]["a"] == variant["global_defence"]["a"]


@pytest.mark.hard
def test_zero_average_scoring_rate_does_not_divide_by_zero():
    rows = tuple((h,a,0,g_away,w) for h,a,_,g_away,w in VALUES)
    s = .25
    data = _run(rows, shrink=s)
    for team in TEAMS:
        assert data["home_attack"][team] == s * data["global_attack"][team]
        assert data["away_defence"][team] == s * data["global_defence"][team]


@pytest.mark.fast
def test_rejects_non_one_dimensional_inputs():
    with pytest.raises(RatingError, match="one-dimensional"):
        home_away_split_strengths(("a", "b"), ("b", "a"), [[1, 2]], [[3], [4]])
