"""Offline references for SP05–SP07. No fitted or predictive real-data claims."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
import math

import numpy as np
import pytest

from futodds.science.b3_common import ScienceBatch3Error
from futodds.science.stat_physics import (
    boltzmann_distribution, detrended_fluctuation_analysis, fit_temperature, pagerank,
)


@pytest.mark.parametrize("E,T", [([0.,1.,2.],1.3),([-1e308,1e308],1e308),
                                  ([1e308,1e308],1e308),([1e-300,3e-300],1e-300),
                                  ([0.,5e307],1e306)])
def test_boltzmann_direct_decimal(E,T):
    with localcontext() as ctx:
        ctx.prec=120
        v=list(map(D,E)); t=D(T)
        terms=[(-x/t).exp() for x in v]; z=sum(terms)
        p=[x/z for x in terms]
        reference={"p":[float(x) for x in p],"log_partition":float(z.ln()),
                   "free_energy":float(-t*z.ln()),"mean_energy":float(sum(x*y for x,y in zip(p,v))),
                   "entropy":float(-sum(x*x.ln() for x in p))}
    out=boltzmann_distribution(E,T)
    np.testing.assert_allclose(out["p"],reference.pop("p"),rtol=2e-15,atol=0)
    for k,target in reference.items():
        assert out[k] == pytest.approx(target,rel=3e-15,abs=0)


def test_boltzmann_unrepresentable_not_silent():
    with pytest.raises(ScienceBatch3Error,match="representable"):
        boltzmann_distribution([-1e308]*4,1e308)
    with pytest.raises(ScienceBatch3Error,match="log partition"):
        boltzmann_distribution([1e308,1e308],.01)


@pytest.mark.parametrize("offset",[0,2**40,-2**40])
def test_temperature_binomial_optimum_and_logit_translation(offset):
    # Repeated gap logit: MLE for class frequency 3/4 solves
    # sigmoid(2/T)=3/4; input shift cannot affect that optimum.
    logits=[[offset+2,offset]]*4
    observed=fit_temperature(logits,[0,0,0,1])
    assert observed == pytest.approx(2/math.log(3),rel=2e-7,abs=0)


def test_temperature_extreme_misclassification_reaches_upper_boundary():
    # An opposing, impossibly confident observation decreases the loss
    # monotonically as T increases; no probability floor makes it flat.
    assert fit_temperature([[1e308,-1e308]],[1]) == math.exp(5)


@pytest.mark.parametrize("mag",[1.,1e308,5e-324])
def test_pagerank_closed_linear_equations_with_dangling_node(mag):
    W=[[mag,mag,0],[0,0,mag],[0,0,0]]
    r=pagerank(W,damping=.5)
    # First two coordinates equal x; x=1/6+x/4+(1-2x)/6 ⇒ 4/13.
    np.testing.assert_allclose(r,[4/13,4/13,5/13],rtol=0,atol=5e-14)
    assert r.sum() == pytest.approx(1,abs=2e-15,rel=0)


def test_pagerank_iteration_exhaustion_and_invalid_tolerance():
    with pytest.raises(ScienceBatch3Error,match="did not converge"):
        pagerank([[0,1],[0,0]],max_iter=1)
    for tol in (0,-1,math.inf,math.nan):
        with pytest.raises(ScienceBatch3Error,match="tol"):
            pagerank([[0,1],[0,0]],tol=tol)


def dfa_reference(original, scales):
    exact_mean=F(sum(original),len(original))
    Y=[]; value=F(0)
    for x in original:
        value+=x-exact_mean
        Y.append(value)
    with localcontext() as ctx:
        ctx.prec=75
        fs=[]
        for s in scales:
            sq=F(0); m=len(Y)//s; t=list(range(s))
            sum_t=sum(t); sum_t2=sum(i*i for i in t)
            det=s*sum_t2-sum_t**2
            for k in range(m):
                seg=Y[k*s:(k+1)*s]
                sum_y=sum(seg); sum_ty=sum(i*y for i,y in zip(t,seg))
                intercept=(sum_t2*sum_y-sum_t*sum_ty)/det
                slope=(s*sum_ty-sum_t*sum_y)/det
                sq+=sum((y-intercept-slope*i)**2 for i,y in zip(t,seg))
            ratio=sq/(m*s)
            fs.append((D(ratio.numerator)/D(ratio.denominator)).sqrt())
        x=[D(s).ln() for s in scales]; y=[f.ln() for f in fs]; n=D(len(x))
        alpha=(n*sum(a*b for a,b in zip(x,y))-sum(x)*sum(y))/(n*sum(a*a for a in x)-sum(x)**2)
        return fs,alpha


@pytest.mark.parametrize("factor,offset",[(1.,0.),(1e-300,0.),(1e300,0.),(1.,2**48)])
def test_dfa_fraction_normal_equations_and_scale(factor,offset):
    signal=[(j*j+7*j)%11-5 for j in range(41)]
    scales=[4,5,7,9]
    fs,alpha=dfa_reference(signal,scales)
    output=detrended_fluctuation_analysis(np.asarray(signal)*factor+offset,scales=scales)
    np.testing.assert_allclose(output["fluctuation"],[float(f)*factor for f in fs],rtol=2e-14,atol=0)
    assert output["alpha"] == pytest.approx(float(alpha),rel=0,abs=3e-14)


def test_dfa_constant_and_zero_residual_scales_fail_closed():
    with pytest.raises(ScienceBatch3Error,match="constant"):
        detrended_fluctuation_analysis([7]*40,scales=[4,5,10])
    with pytest.raises(ScienceBatch3Error,match="zero residual"):
        detrended_fluctuation_analysis([1]*10+[2]*10,scales=[4,5,10])


@pytest.mark.parametrize("scales",[[4,5,5.5],[4,5,math.nan],[[4,5,6]],[4,5,200]])
def test_dfa_bad_scale_values(scales):
    with pytest.raises(ScienceBatch3Error,match="scales"):
        detrended_fluctuation_analysis(list(range(40)),scales=scales)


def test_pagerank_near_unit_damping_cannot_claim_false_convergence():
    d=1-1e-15
    a=1e-14
    # Incoming non-teleport probability at state 0 is only d/(1+a)
    # from state 0. Solve that scalar equation, on actual binary inputs.
    first=(1-F(d))/2/(1-F(d)/(1+F(a)))
    assert float(first) == pytest.approx(.04542151504469454,rel=2e-15)
    with pytest.raises(ScienceBatch3Error,match="did not converge|numerical resolution"):
        pagerank([[1.,a],[0.,1.]],damping=d,max_iter=500)


def test_pagerank_exact_residual_can_reject_unattainable_accuracy():
    # The unique vector is (1/3,1/3,1/3), none of whose coordinates
    # can be represented exactly as binary64.
    with pytest.raises(ScienceBatch3Error,match="numerical resolution"):
        pagerank(np.zeros((3,3)),damping=.5,tol=1e-18)
