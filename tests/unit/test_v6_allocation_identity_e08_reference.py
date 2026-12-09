"""E08: offline mathematical identities, not recommendations or execution."""
from decimal import Decimal as D, localcontext
import math
from fractions import Fraction

import pytest

from futodds.science.engines_prematch import kelly_fraction
from futodds.science.money import fractional_kelly, kelly_log_growth, quarter_kelly, stake_cap_model


def exact_optimizer(p, d):
    p, d = Fraction(p), Fraction(d)
    return max(Fraction(0), (p*d-1)/(d-1))


def exact_growth(p, d, f):
    with localcontext() as ctx:
        ctx.prec = 115
        p, d, f = map(D.from_float, (p, d, f))
        if f == 1:
            assert p == 1
            return float(d.ln())
        return float(p*(1+(d-1)*f).ln() + (1-p)*(1-f).ln())


@pytest.mark.parametrize("p,d", [
    (.5, 2.), (math.nextafter(.5, 1.), 2.),
    (math.nextafter(.5, 0.), 2.), (.6, 1.6666666666666667),
    (.1, 1.01), (0., 1e308), (1., 1.0000000000000002), (.89, 12.5),
])
def test_full_optimizer_fraction_oracle(p,d):
    assert kelly_fraction(p,d) == pytest.approx(float(exact_optimizer(p,d)), rel=2e-15, abs=0)


@pytest.mark.parametrize("p,d,factor", [
    (math.nextafter(.5, 1.), 2., .5), (math.nextafter(.5, 1.), 2., .25),
    (.5000001, 2., .5), (.7, 1.5, .25), (1., 2., 1.), (1., math.nextafter(1., 2.), 1.),
])
def test_log_multipliers_match_decimal(p,d,factor):
    f = float(exact_optimizer(p,d))
    fo = f*factor
    a = fractional_kelly(p,d,fraction=factor)
    g = exact_growth(p,d,f)
    h = exact_growth(p,d,fo)
    assert a["stake"] == pytest.approx(fo, rel=2e-15, abs=0)
    assert a["full_kelly_log_growth"] == pytest.approx(g, rel=2e-12, abs=0)
    assert a["log_growth"] == pytest.approx(h, rel=2e-12, abs=0)
    assert a["growth_ratio"] == pytest.approx(h/g, rel=3e-12, abs=0)


@pytest.mark.parametrize("p", [.50001, math.nextafter(.5, 1.)])
def test_quarter_ratio_uses_finite_form_and_no_false_exactness(p):
    d=2.; f=float(exact_optimizer(p,d))
    expected=exact_growth(p,d,f/4)/exact_growth(p,d,f)
    a=quarter_kelly(p,d)
    assert a["quarter_identity_stake"] == pytest.approx(f/4, rel=2e-15, abs=0)
    assert a["growth_ratio"] == pytest.approx(expected, rel=2e-12, abs=0)
    assert a["small_edge_growth_target"] == 7/16


@pytest.mark.parametrize("raw,lo,hi", [(-5.,0.,1.), (.2,.2,1.), (.3,0.,1.), (2.,0.,1.), (1.,.4,.4)])
def test_cap_is_interval_projection(raw,lo,hi):
    actual=stake_cap_model(raw,min_stake=lo,max_stake=hi)
    expected=sorted((lo,raw,hi))[1]
    assert actual["capped_stake"] == expected
    assert actual["capped"] is (raw != expected)


def test_full_allocation_is_undefined_with_possible_loss():
    with pytest.raises(ValueError):
        kelly_log_growth(.999,2.,1.)
