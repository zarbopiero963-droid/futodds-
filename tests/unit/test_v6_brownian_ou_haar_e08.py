"""Independent synthetic reference coverage for SP08, SP09 and SP10."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
import math

import numpy as np
import pytest

from futodds.science.b3_common import ScienceBatch3Error
from futodds.science.stat_physics import (
    brownian_goal_difference, ou_ar1_fit,
    haar_wavelet_decomposition, haar_wavelet_reconstruct,
)


def cdf_power_series(z):
    # Independent integral of the standard-normal PDF around zero.
    return .5 + math.fsum((-1)**k*z**(2*k+1)/(2**k*math.factorial(k)*(2*k+1))
                          for k in range(36))/math.sqrt(2*math.pi)


@pytest.mark.parametrize("mu,sigma,t,lead",[(.2,1.3,1.5,-.4),(0.,2.,.5,0.),
                                           (.8,1.5,2.,.1),(1e308,1e308,2.,-1e308)])
def test_brownian_integral_symmetry_with_finite_mean(mu,sigma,t,lead):
    m=float(F(lead)+F(mu)*F(t))
    sd=sigma*math.sqrt(t)
    observed=brownian_goal_difference(mu,sigma,t=t,current_lead=lead)
    assert observed["mean"] == m
    assert observed["sd"] == pytest.approx(sd,rel=1e-15,abs=0)
    assert observed["p_home_ahead"] == pytest.approx(cdf_power_series(m/sd),abs=2e-15,rel=0)
    opposite=brownian_goal_difference(-mu,sigma,t=t,current_lead=-lead)
    assert opposite["p_home_ahead"]+observed["p_home_ahead"] == pytest.approx(1,abs=2e-15)


def test_brownian_tiny_tail_has_mills_bounds():
    out=brownian_goal_difference(0,1,current_lead=-38)["p_home_ahead"]
    density=math.exp(-38**2/2)/math.sqrt(2*math.pi)
    # Mills inequalities: x*φ(x)/(1+x²) < Φ(-x) < φ(x)/x.
    assert density*38/(1+38**2) < out < density/38


@pytest.mark.parametrize("mu,sigma,t,lead",[(math.inf,1,1,0),(0,1,1,math.nan),
                                           (1e308,1,2,0),(0,1e308,4,0),(0,5e-324,5e-324,0)])
def test_brownian_invalid_and_unrepresentable_not_silent(mu,sigma,t,lead):
    with pytest.raises(ScienceBatch3Error):
        brownian_goal_difference(mu,sigma,t=t,current_lead=lead)


@pytest.mark.parametrize("level",[0,2**49,-2**49])
def test_ou_exact_affine_recovery_with_large_offsets(level):
    x=[float(level+64*2**-i) for i in range(10)]
    result=ou_ar1_fit(x,dt=2)
    assert result["phi"] == .5 and result["mean_reverting"]
    assert result["theta"] == math.log(2)/2 and result["half_life"] == 2.
    assert result["mu"] == level
    assert result["sigma"] == 0.  # deterministic affine case


def test_ou_nonzero_variance_pairwise_oracle():
    series=[4,5,4,6,6,8,7,9,7,8,9,10]
    px,py=series[:-1],series[1:]
    pairs=[((px[i]-px[j]),(py[i]-py[j])) for i in range(len(px)) for j in range(i)]
    phi=F(sum(x*y for x,y in pairs),sum(x*x for x,_ in pairs))
    intercept=(sum(py)-phi*sum(px))/len(px)
    var=sum((y-intercept-phi*x)**2 for x,y in zip(px,py))/(len(px)-2)
    with localcontext() as ctx:
        ctx.prec=100
        p=D(phi.numerator)/D(phi.denominator)
        theta=-p.ln()/2
        sigma=(D(var.numerator)/D(var.denominator)*2*theta/(1-p*p)).sqrt()
    r=ou_ar1_fit(series,dt=2)
    assert r["phi"]==float(phi)
    assert r["mu"]==float(intercept/(1-phi))
    assert r["theta"]==pytest.approx(float(theta),rel=2e-15,abs=0)
    assert r["sigma"]==pytest.approx(float(sigma),rel=2e-15,abs=0)


def test_ou_near_unit_and_singular_guards():
    # 20 predictors, final value 4 ULP-scale units below an exact ramp.
    # Covariance correction implies 0<1−φ<2⁻⁵⁴: rounds to φ=1.
    scale=2**50
    unresolved=[float(i*scale) for i in range(20)]+[float(20*scale-4)]
    with pytest.raises(ScienceBatch3Error,match="numerical resolution"):
        ou_ar1_fit(unresolved)
    qualify=[float(i*scale) for i in range(20)]+[float(20*scale-16)]
    r=ou_ar1_fit(qualify)
    assert r["mean_reverting"] and 0<r["phi"]<1 and r["theta"]>0
    ramp=ou_ar1_fit([float(i*scale) for i in range(20)])
    assert ramp["phi"]==1 and not ramp["mean_reverting"] and math.isnan(ramp["theta"])
    with pytest.raises(ScienceBatch3Error,match="constant lagged"):
        ou_ar1_fit([2]*9+[3])
    with pytest.raises(ScienceBatch3Error,match="decay"):
        ou_ar1_fit([float(2**(-i)) for i in range(10)],dt=5e-324)


@pytest.mark.parametrize("levels",[1,2,3])
def test_haar_independent_multilevel_basis_and_parseval(levels):
    v=[-3,1,2,7,-4,2,0,9]
    out=haar_wavelet_decomposition(v,levels)
    # The normalized block sums and signed halves are direct inner products
    # with Haar basis vectors; unlike production, no iterative pair tree.
    expected_detail=[]
    for j in range(1,levels+1):
        block=2**j
        expected_detail.append([(sum(v[i:i+block//2])-sum(v[i+block//2:i+block]))/math.sqrt(block)
                                for i in range(0,len(v),block)])
    span=2**levels
    expected_a=[sum(v[i:i+span])/math.sqrt(span) for i in range(0,len(v),span)]
    np.testing.assert_allclose(out["approximation"],expected_a,rtol=0,atol=4e-15)
    for actual,expected in zip(out["details"],expected_detail,strict=True):
        np.testing.assert_allclose(actual,expected,rtol=0,atol=4e-15)
    # Reconstruct the coefficients supplied by the independent basis, not the
    # implementation's own coefficients, and independently compare Parseval.
    np.testing.assert_allclose(haar_wavelet_reconstruct(expected_a,expected_detail),v,rtol=0,atol=5e-15)
    assert sum(out["energy_per_level"])+out["energy_approx"] == pytest.approx(sum(x*x for x in v),rel=2e-15)


@pytest.mark.parametrize("a,d", [([1,2],[[1]]),([1,2],[[1,2,3]]),([1],[[1],[1]]),
                                ([[1,2]],[]),([1],[[1+1j]]),([1],[[math.nan]])])
def test_haar_malformed_sublength_values_rejected(a,d):
    with pytest.raises(ScienceBatch3Error):
        haar_wavelet_reconstruct(a,d)


def test_haar_invalid_depth_and_unrepresentable_energy():
    with pytest.raises(ScienceBatch3Error,match="depth"):
        haar_wavelet_decomposition([1,2],10**5000)
    with pytest.raises(ScienceBatch3Error,match="energy"):
        haar_wavelet_decomposition([1e160,1e160],1)


def test_brownian_subnormal_reported_sd_not_used_to_standardize():
    step=math.ulp(0.)
    observed=brownian_goal_difference(0,step,t=2,current_lead=step)
    opposite=brownian_goal_difference(0,step,t=2,current_lead=-step)
    assert observed["sd"] == step # sqrt(2)*step rounds back to step
    reference=cdf_power_series(1/math.sqrt(2))
    assert observed["p_home_ahead"] == pytest.approx(reference,abs=2e-15,rel=0)
    assert opposite["p_home_ahead"] == pytest.approx(1-reference,abs=2e-15,rel=0)


def test_ou_subnormal_phi_log_uses_exact_slope_ratio():
    step=math.ulp(0.)
    r=ou_ar1_fit([-1,-1,0,-1,0,1,1,-1,1,4*step])
    # Exact finite-sample OLS gives phi=(20/31)*step, which prints as step.
    with localcontext() as ctx:
        ctx.prec=100
        expected=float(-(D(20)/D(31)*D(step)).ln())
    assert r["phi"] == step
    assert r["theta"] == pytest.approx(expected,abs=2e-13,rel=0)
    # Quarter as much exact slope gives phi below half an output ULP.
    with pytest.raises(ScienceBatch3Error,match="numerical resolution"):
        ou_ar1_fit([-1,-1,0,-1,0,1,1,-1,1,step])
