"""E08: independent Decimal survival and analytical lifetime integrals."""
from decimal import Decimal, localcontext
import math

import numpy as np
import pytest

from futodds.science.batch2_common import ScienceBatch2Error
from futodds.science.survival import (
    competing_risks_cif, exponential_hazard_model, survival_analysis, weibull_hazard_model,
)


def d(x):
    return Decimal.from_float(float(x))


@pytest.mark.parametrize("rate,times", [(2.5,[0,0.125,0.5,2]), pytest.param(0,[0,1,100], marks=pytest.mark.hard),
                                        pytest.param(1e308,[0,8e-306], marks=pytest.mark.hard), pytest.param(1e-300,[0,1e300], marks=pytest.mark.hard)])
def test_exponential_hazard_decimal_density(rate,times):
    with localcontext() as c:
        c.prec=100
        h=[d(rate)*d(t) for t in times]
        s=[(-x).exp() for x in h]
        expected={"hazard":[rate]*len(times),"survival":s,"cdf":[1-v for v in s],
                  "cumulative_hazard":h,"pdf":[d(rate)*v for v in s]}
    actual=exponential_hazard_model(times,rate)
    for k,v in expected.items():
        np.testing.assert_allclose(actual[k],list(map(float,v)),rtol=4e-13,atol=0)


@pytest.mark.parametrize("shape,scale,times", [
    pytest.param(0.5,2,[0,0.02,1,4], marks=pytest.mark.hard), (1,1.5,[0,0.3,1.5]), (2,1.5,[0,0.02,1,3]),
    pytest.param(0.001,1e-300,[1e300,1e100], marks=pytest.mark.hard), pytest.param(1.001,2e-320,[1e-321,1e-319], marks=pytest.mark.hard),
])
def test_weibull_reference_log_ratio(shape,scale,times):
    with localcontext() as c:
        c.prec=100
        expected={k:[] for k in ("hazard","survival","cdf","cumulative_hazard","pdf")}
        a,b=d(shape),d(scale)
        for t in times:
            if t==0:
                hazard=(math.inf if shape<1 else 0.0 if shape>1 else float(1/b))
                vals=(hazard,1,0,0,hazard)
            else:
                z=d(t)/b
                h=z**a
                p=(a/b)*z**(a-1)
                s=(-h).exp()
                vals=(p,s,1-s,h,p*s)
            for key,v in zip(expected,vals):
                expected[key].append(float(v))
    result=weibull_hazard_model(times,shape=shape,scale=scale)
    for k,v in expected.items():
        np.testing.assert_allclose(result[k],v,rtol=6e-13,atol=0)


@pytest.mark.parametrize("shape,scale,expected_mean", [pytest.param(1,3,3, marks=pytest.mark.fast),pytest.param(0.5,3,6, marks=pytest.mark.fast),pytest.param(2,2,math.sqrt(math.pi), marks=pytest.mark.fast),pytest.param(0.01,1e-300,math.factorial(100)*1e-300, marks=pytest.mark.hard)])
def test_weibull_lifetime_integral_and_median(shape,scale,expected_mean):
    out=survival_analysis([0,1],family="weibull",shape=shape,scale=scale)
    assert out["mean_lifetime"]==pytest.approx(expected_mean,rel=5e-13,abs=0)
    with localcontext() as c:
        c.prec = 100
        expected_t = d(scale) * Decimal(2).ln() ** (1 / d(shape))
        reported = out["median_lifetime"]
        rounded = float(expected_t)
        assert reported == pytest.approx(rounded,rel=5e-13,abs=math.ulp(rounded))
        # A subnormal median is rounded before the curve consumes it.
        expected_s = float((-((d(reported) / d(scale)) ** d(shape))).exp())
    verify=weibull_hazard_model(reported,shape=shape,scale=scale)
    assert verify["survival"]==pytest.approx(expected_s,rel=5e-13,abs=0)


@pytest.mark.parametrize("rates,times", [([0,2,1],[0.0,0.5,1.5]),pytest.param([1e308,1e308],[0,1e-308,1e-307], marks=pytest.mark.hard),
                                         pytest.param([0,0],[0,1.5,3], marks=pytest.mark.hard),pytest.param([1e-300,1e-300],[1e300,1e301], marks=pytest.mark.hard)])
def test_competing_causes_integrate_independent_hazards(rates,times):
    with localcontext() as c:
        c.prec=100
        total=sum(map(d,rates))
        cdf=[1-(-total*d(t)).exp() for t in times]
        cif=[[d(r)*p/total if total else Decimal(0) for p in cdf] for r in rates]
        np.testing.assert_allclose(competing_risks_cif(times,rates)["cif"],
                                    [[float(p) for p in row] for row in cif],rtol=5e-14,atol=0)


@pytest.mark.hard
def test_hazard_negative_infinite_and_missing_time_domains():
    funcs=[lambda t: exponential_hazard_model(t,1),
           lambda t: weibull_hazard_model(t,shape=0.5,scale=1),
           lambda t: competing_risks_cif(t,[1,0]),
           lambda t: competing_risks_cif(t,[0,0])]
    for f in funcs:
        for t in (math.inf,-math.inf,-1):
            with pytest.raises(ScienceBatch2Error):
                f([0,t])
        assert math.isnan(f([math.nan])["survival"][0])
    assert survival_analysis([0],rate=0)["mean_lifetime"]==math.inf
