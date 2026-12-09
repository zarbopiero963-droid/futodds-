"""HARD checks for H2H decay homogeneity and downstream point orientation."""
from fractions import Fraction
import math

import numpy as np
import pytest

from futodds.science.engines_prematch import expected_points
from futodds.science.strength_models import h2h_model, weighted_h2h


@pytest.mark.hard
@pytest.mark.parametrize("half,age,prior_exp", [(4,256,-64), (1,1073,-1073), (2,2040,-1021)])
def test_e08_58_half_life_translation_requires_matching_prior_scale(half, age, prior_exp):
    # Adding one half-life halves every observation weight. Halving the
    # pseudocount as well preserves posterior ratios, even at subnormal scale.
    prior = math.ldexp(1.0, prior_exp)
    outcomes = [0, 0, 1, 2, 2, 1]
    ages = [age, age+half, age+2*half, age+3*half, age+4*half, math.nan]
    got = weighted_h2h(outcomes, ages, half_life=half, prior=prior)
    translated = weighted_h2h(outcomes, [a+half for a in ages], half_life=half, prior=prior/2)
    unit_prior = Fraction(2)**(prior_exp+age//half)
    masses = [unit_prior+Fraction(3,2), unit_prior+Fraction(1,4), unit_prior+Fraction(3,16)]
    expected = [float(m/sum(masses)) for m in masses]
    np.testing.assert_allclose(got, expected, rtol=2e-13, atol=0)
    np.testing.assert_allclose(translated, expected, rtol=2e-13, atol=0)
    unmatched = weighted_h2h(outcomes, [a+half for a in ages], half_life=half, prior=prior)
    assert abs(unmatched[0]-expected[0]) > 0.02


@pytest.mark.hard
@pytest.mark.parametrize("prior", [0.5, 2.0])
def test_e08_57_58_63_zero_age_bridge_and_home_away_orientation(prior):
    # Zero age means unit weight, so the two H2H entry points agree.
    # Reorienting outcomes must swap the endpoint points, not the draw.
    outcomes = [0, 1, 0, 2, 0, 0, 0, 2, 0]
    p = weighted_h2h(outcomes, [0]*len(outcomes), prior=prior)
    reversed_p = weighted_h2h([2-y for y in outcomes], [0]*len(outcomes), prior=prior)
    mass = [Fraction(n)+Fraction(prior) for n in (6, 1, 2)]
    ph, pd, pa = [x/sum(mass) for x in mass]
    np.testing.assert_allclose(p, [float(ph), float(pd), float(pa)], rtol=1e-14, atol=0)
    np.testing.assert_allclose(p, h2h_model(6, 1, 2, prior=prior), rtol=1e-14, atol=0)
    np.testing.assert_allclose(reversed_p, p[::-1], rtol=1e-14, atol=0)
    xp, rev = expected_points(*p), expected_points(*reversed_p)
    for result, left, right in ((xp, ph, pa), (rev, pa, ph)):
        assert result["home_xpts"] == pytest.approx(float(3*left+pd), rel=1e-14, abs=0)
        assert result["away_xpts"] == pytest.approx(float(3*right+pd), rel=1e-14, abs=0)
        assert result["draw_p"] == pytest.approx(float(pd), rel=1e-14, abs=0)
        assert result["home_xpts"]+result["away_xpts"] == pytest.approx(float(3-pd), rel=1e-14, abs=0)
