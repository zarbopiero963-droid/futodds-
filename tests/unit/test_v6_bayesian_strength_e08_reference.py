"""Conjugacy and pooled-strength checks using closed forms independent of runtime."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
import math

import numpy as np
import pytest

from futodds.science.shrinkage import (
    ShrinkageError, gamma_poisson_posterior, hierarchical_team_rates,
)


def integer_gamma_cdf(rate, x, shape):
    with localcontext() as ctx:
        ctx.prec = 70
        z = D(rate) * D(x)
        return float(1 - (-z).exp() * sum(z**i / math.factorial(i) for i in range(shape)))


@pytest.mark.hard
@pytest.mark.parametrize("goals,exposure,shape,rate", [
    (0.,0.,1.,1.), (3.,2.,2.,3.), (0.,9.,6.,.25), (22.,11.,3.,1.5),
    (2.,3.,2.,2e154), (0.,0.,2.,6e-145),
])
def test_gamma_posterior_closed_moments_and_quantile_inversion(goals,exposure,shape,rate):
    out = gamma_poisson_posterior(goals,exposure,shape,rate)
    a, b = Q(shape)+Q(goals), Q(rate)+Q(exposure)
    moments={"posterior_shape":a,"posterior_rate":b,"posterior_mean":a/b,
             "posterior_variance":a/b**2,"predictive_mean":a/b,
             "predictive_variance":a/b+a/b**2,"predictive_alpha":1/a}
    for key,value in moments.items():
        assert out[key] == pytest.approx(float(value),rel=2e-14,abs=0)
        assert math.isfinite(out[key])
    for key,level in (("credible_low",.025),("credible_high",.975)):
        assert integer_gamma_cdf(float(b),out[key],int(a)) == pytest.approx(level,abs=3e-13)


def pool_reference(goals,exposure,prior_given=None,min_n=1):
    g,n=[Q(x) for x in goals],[Q(x) for x in exposure]
    fit=[(gi,ni) for gi,ni in zip(g,n) if ni>=max(min_n,2)]
    if len(fit)<3:
        mu,k=Q(6,5),Q(8)
    else:
        fitted_total=sum(ni for _,ni in fit)
        mu=sum(gi for gi,_ in fit)/fitted_total
        poisson_mu=max(mu,Q(1,10**6))
        # E[r²]−E[r]² via independent raw sufficient statistics.
        between=sum(gi**2/ni for gi,ni in fit)/fitted_total-mu**2
        residual=between-poisson_mu*len(fit)/fitted_total
        k=max(Q(1,2),min(Q(10**6),poisson_mu/residual)) if residual>Q(1,10**12) else Q(10**6)
    if prior_given is not None:
        mu=Q(prior_given)
    return float(mu),float(k),[float((gi+k*mu)/(ni+k)) for gi,ni in zip(g,n)],len(fit)


@pytest.mark.hard
@pytest.mark.parametrize("goals,exposure,prior,min_n", [
    ([0,8,90,4],[0,8,15,12],None,1),
    ([0,2,4,0],[0,2,2,2],0.,1),
    ([0,4],[0,2],None,1),
    ([0,0],[0,0],2.5,1),
    ([0,9,180,4],[0,9,15,12],1.125,6),
    ([0,3,2000,0],[0,3,15,12],None,1),
    ([0,0,0,0],[0,3,4,5],None,1),
])
def test_hierarchical_rates_independent_pool_and_empty_group(goals,exposure,prior,min_n):
    ref_prior,ref_k,rates,n_groups=pool_reference(goals,exposure,prior,min_n)
    out=hierarchical_team_rates(goals,exposure,league_prior=prior,min_n=min_n)
    assert out["n_groups"]==n_groups
    assert out["prior"] == pytest.approx(ref_prior,rel=3e-14,abs=0)
    assert out["k"] == pytest.approx(ref_k,rel=3e-13,abs=0)
    np.testing.assert_allclose(out["rates"],rates,rtol=3e-13,atol=0)
    assert out["raw"][0] != out["raw"][0] and out["rates"][0]==out["prior"]
    reverse=hierarchical_team_rates(goals[::-1],exposure[::-1],league_prior=prior,min_n=min_n)
    np.testing.assert_allclose(out["rates"],reverse["rates"][::-1],rtol=3e-13,atol=0)


@pytest.mark.fast
@pytest.mark.parametrize("args",[(math.nan,1.,1.,1.),(1.,0.,1.,1.),
                                  (0.,1.,math.inf,1.),(0.,1.,1.,-1.),(0.,-1.,1.,1.)])
def test_gamma_rejects_invalid_statistics(args):
    with pytest.raises(ShrinkageError):
        gamma_poisson_posterior(*args)


@pytest.mark.fast
@pytest.mark.parametrize("g,n,p", [([1],[0],None),([1],[-1],None),
    ([math.nan],[1],None),([0],[1],-1),([0],[1],math.inf)])
def test_pool_rejects_invalid_statistics(g,n,p):
    with pytest.raises(ShrinkageError):
        hierarchical_team_rates(g,n,league_prior=p)



@pytest.mark.hard
def test_pool_preserves_small_exposure_contribution():
    exposure = math.ulp(0.0)
    goals = exposure * 1e308
    out = hierarchical_team_rates([goals], [exposure], league_prior=0.0)
    expected = float(Q(goals) / (Q(exposure) + 8))
    assert expected > 0
    assert out["rates"][0] == pytest.approx(expected, rel=3e-15, abs=0)
