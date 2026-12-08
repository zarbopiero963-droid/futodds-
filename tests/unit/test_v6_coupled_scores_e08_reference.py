"""E08 independent references: truncated count polynomials and Gaussian quadrants."""
from decimal import Decimal as D, localcontext
import math

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.stats import norm

from futodds.science.batch2_common import ScienceBatch2Error
from futodds.science.copulas import copula_score_model, gaussian_copula_cdf


def reference_margin(rate, cap):
    a = D.from_float(rate)
    terms = [D(1)] + [a**i / D(math.factorial(i)) for i in range(1, cap + 1)]
    return [p / sum(terms) for p in terms]


@pytest.mark.parametrize("h,a,cap", [(1200., 1000., 8), (0., 2.5, 6), (0.25, 0.75, 12),
    (1e300, 1.1, 5), (10., 4., 0)])
def test_independent_conditioned_margins(h, a, cap):
    with localcontext() as ctx:
        ctx.prec = 100
        expected = [[float(x*y) for y in reference_margin(a, cap)] for x in reference_margin(h, cap)]
    np.testing.assert_allclose(copula_score_model(h, a, max_goals=cap), expected, atol=0, rtol=3e-15)


def test_clayton_dependent_decimal_inclusion_exclusion():
    with localcontext() as ctx:
        ctx.prec = 100
        h = reference_margin(1.2, 4)
        a = reference_margin(2.1, 4)
        H = [D(0)] + [sum(h[:i+1]) for i in range(5)]
        A = [D(0)] + [sum(a[:i+1]) for i in range(5)]
        def direct(u, v):
            return (u**-2 + v**-2 - 1).sqrt()**-1 if u and v else D(0)
        expected = [[float(direct(H[i+1], A[j+1]) - direct(H[i], A[j+1])
                          - direct(H[i+1], A[j]) + direct(H[i], A[j])) for j in range(5)] for i in range(5)]
    np.testing.assert_allclose(
        copula_score_model(1.2, 2.1, family="clayton", parameter=2, max_goals=4),
        expected, atol=1e-14, rtol=2e-12,
    )


@pytest.mark.parametrize("cap", [-1, 1.5, True, np.bool_(False)])
def test_reject_ambiguous_grid_cap(cap):
    with pytest.raises(ScienceBatch2Error, match="nonnegative integer"):
        copula_score_model(1., 1., max_goals=cap)


@pytest.mark.parametrize("rho", [-.75, .2, .95, math.nextafter(-1., 0.), math.nextafter(1., 0.)])
def test_gaussian_quadrant_exact(rho):
    expected = math.acos(-rho) / math.tau
    actual = float(gaussian_copula_cdf(.5, .5, rho))
    assert actual == pytest.approx(expected, rel=2e-7, abs=1e-14)


@pytest.mark.parametrize("u,v,rho", [(.2, .6, -.73), (.11, .33, .9), (.7, .99, -.95)])
def test_gaussian_residual_integral_on_normal_abscissa(u, v, rho):
    y = norm.ppf(v)
    ref = quad(lambda x: norm.pdf(x)*norm.cdf((y-rho*x)/math.sqrt(1-rho*rho)),
               -np.inf, norm.ppf(u), epsabs=1e-12)[0]
    assert float(gaussian_copula_cdf(u, v, rho)) == pytest.approx(ref, abs=2e-12)
    assert float(gaussian_copula_cdf(v, u, rho)) == pytest.approx(ref, abs=2e-12)


def test_exact_boundaries_missing_and_zero_correlation():
    rho = math.nextafter(1., 0.)
    a = gaussian_copula_cdf([0., .3, 1., 0., 1.], [.3, 1., .3, np.nan, np.inf], rho)
    np.testing.assert_array_equal(a[:3], [0., .3, .3])
    assert np.isnan(a[3:]).all()
    assert float(gaussian_copula_cdf(.4, .8, 0.)) == .4*.8


@pytest.mark.parametrize("h,a,rho", [(1.2, 2.1, -.95), (.2, 4., -.95), (.2, 4., -.85), (1.2, 2.1, .95)])
def test_gaussian_dependent_grid_matches_direct_rectangles(h, a, rho):
    with localcontext() as ctx:
        ctx.prec = 100
        hp = np.array([float(x) for x in reference_margin(h, 8)])
        ap = np.array([float(x) for x in reference_margin(a, 8)])
    px, py = np.cumsum(hp), np.cumsum(ap)
    px[-1] = py[-1] = 1.
    x = norm.ppf(np.r_[0., px])
    y = norm.ppf(np.r_[0., py])
    scale = math.sqrt(1.-rho*rho)
    expected = np.array([[quad(lambda z: norm.pdf(z) * (
        norm.cdf((v-rho*z)/scale)-norm.cdf((u-rho*z)/scale)),
        l, r, epsabs=1e-14, epsrel=1e-11)[0] for u,v in zip(y[:-1],y[1:])]
        for l,r in zip(x[:-1],x[1:])])
    actual = copula_score_model(h,a,parameter=rho)
    assert np.min(actual) >= 0
    np.testing.assert_allclose(actual, expected, rtol=2e-10, atol=3e-13)
    np.testing.assert_allclose(actual.sum(axis=1), hp, rtol=0, atol=3e-13)
    np.testing.assert_allclose(actual.sum(axis=0), ap, rtol=0, atol=3e-13)
