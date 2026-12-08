"""E08: independent arbitrary-precision reference for Archimedean copulas."""
from decimal import Decimal as D, localcontext
import math

import numpy as np
import pytest

from futodds.science.copulas import (
    clayton_copula_cdf, gumbel_copula_cdf, tail_dependence_coefficients,
)


def reference(u, v, t, family):
    with localcontext() as ctx:
        ctx.prec = 100
        x, y, a = map(D.from_float, (u, v, t))
        if family == "clayton":
            return float((x ** -a + y ** -a - 1) ** (-1 / a))
        return float(-(((-x.ln()) ** a + (-y.ln()) ** a) ** (1 / a)))  # log C


@pytest.mark.parametrize("u,v,t", [(0.01, .07, 700.0), (1e-180, .1, 200.0),
    (.1, .95, 1e-15), (1e-65, 1e-60, 3.75), (.13, .27, .8)])
def test_clayton_decimal(u, v, t):
    expected = reference(u, v, t, "clayton")
    actual = float(clayton_copula_cdf(u, v, t))
    assert 0.0 <= actual <= min(u, v)
    assert actual == pytest.approx(expected, rel=2e-13, abs=0)
    assert float(clayton_copula_cdf(v, u, t)) == pytest.approx(expected, rel=2e-13, abs=0)


@pytest.mark.parametrize("u,v,t", [(1e-40, .1, 200.0), (1e-180, 1e-100, 4.0),
    (.01, .03, 700.0), (.97, .94, 60.0), (.14, .2, 1.0001)])
def test_gumbel_decimal(u, v, t):
    expected = math.exp(reference(u, v, t, "gumbel"))
    actual = float(gumbel_copula_cdf(u, v, t))
    assert 0.0 <= actual <= min(u, v)
    assert actual == pytest.approx(expected, rel=2e-13, abs=0)
    assert float(gumbel_copula_cdf(v, u, t)) == pytest.approx(expected, rel=2e-13, abs=0)


def test_tail_gumbel_near_independence():
    t = math.nextafter(1., math.inf)
    with localcontext() as ctx:
        ctx.prec = 85
        expected = float(2 - D(2) ** (1 / D.from_float(t)))
    value = tail_dependence_coefficients("gumbel", t)["lambda_upper"]
    assert value == pytest.approx(expected, rel=2e-15, abs=0)


@pytest.mark.parametrize("f,t", [(gumbel_copula_cdf, 4.), (clayton_copula_cdf, .75)])
def test_boundary_and_missing(f, t):
    a = f([0., .3, 1., 0., 1.], [.3, 1., .3, np.nan, np.inf], t)
    np.testing.assert_array_equal(a[:3], [0., .3, .3])
    assert np.isnan(a[3:]).all()


@pytest.mark.parametrize("f", [gumbel_copula_cdf, clayton_copula_cdf])
@pytest.mark.parametrize("u", [.01, 1e-180, math.ulp(0.)])
def test_large_dependence_approaches_upper_frechet_bound_exactly(f, u):
    assert float(f(u, .5, 200.)) == u


@pytest.mark.parametrize("t", [0.125, 3.75, 1000.0])
def test_tail_clayton_decimal(t):
    with localcontext() as ctx:
        ctx.prec = 85
        expected = float(D(2) ** (-1 / D.from_float(t)))
    result = tail_dependence_coefficients("clayton", t)
    assert result["lambda_lower"] == pytest.approx(expected, rel=2e-15, abs=0)
    assert result["lambda_upper"] == 0.0


def test_tail_gaussian_inside_domain():
    for rho in (-.99, 0., .999):
        r = tail_dependence_coefficients("gaussian", rho)
        assert r["lambda_lower"] == r["lambda_upper"] == 0.0
