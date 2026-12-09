"""SP02 cubic stability against analytically factored spectra."""
from fractions import Fraction
import math

import pytest

from futodds.science.stat_physics import linear_system_stability

pytestmark = pytest.mark.hard


@pytest.mark.parametrize("z", [math.nextafter(.875, 0), .875, math.nextafter(.875, 1)])
def test_e08_sp02_cubic_discrete_rotation_adjacent_to_unit_circle(z):
    # Complex pair with squared modulus 9/16 + z/2, plus simple root 1/4.
    matrix = [[.75, -.5, 0], [z, .75, 0], [0, 0, .25]]
    expected = Fraction(9, 16) + Fraction(z)/2 < 1
    assert linear_system_stability(matrix)["stable"] is expected


@pytest.mark.parametrize("r", [math.nextafter(-1., 0), -1., math.nextafter(-1., -2)])
def test_e08_sp02_cubic_discrete_real_root_at_bilinear_pole(r):
    # Triangular eigenvalues, in particular -1 must not disappear as a result
    # of the bilinear polynomial's degree dropping by one.
    matrix = [[.5, 2, 0], [0, .25, 4], [0, 0, r]]
    assert linear_system_stability(matrix)["stable"] is (abs(r) < 1)


@pytest.mark.parametrize("a", [-.0078125, 0., .0078125])
def test_e08_sp02_cubic_continuous_coupled_companion(a):
    # Construct exact dyadic coefficients from roots -1/16 and a +/- 3i/4.
    b, d = .75, .0625
    mod_sq = a*a + b*b
    c2, c1, c0 = d-2*a, mod_sq-2*a*d, d*mod_sq
    matrix = [[0, 0, -c0], [1, 0, -c1], [0, 1, -c2]]
    assert linear_system_stability(matrix, discrete=False)["stable"] is (a < 0)


@pytest.mark.parametrize("u", [math.nextafter(1., 0), 1., math.nextafter(1., 2)])
def test_e08_sp02_cubic_continuous_near_zero_real_root(u):
    # Eigenvalues of a block triangular form: -1 +/- sqrt(u) and -1/2.
    matrix = [[-1., 1., 0], [u, -1., 0], [-.5, 1., -.5]]
    assert linear_system_stability(matrix, discrete=False)["stable"] is (u < 1)


@pytest.mark.parametrize("d", [.875, 1., 1.125])
def test_e08_sp02_cubic_discrete_coupled_companion(d):
    # Roots of (z-1/4)(z**2-3/2*z+d): conjugate pair with squared modulus d.
    c2, c1, c0 = -1.75, d+.375, -.25*d
    matrix = [[0, 0, -c0], [1, 0, -c1], [0, 1, -c2]]
    assert linear_system_stability(matrix)["stable"] is (d < 1)
