"""E08 references for Bayesian aliases, updates and truncated predictive shape."""
import math
from decimal import Decimal, localcontext
from fractions import Fraction

import numpy as np
import pytest

from futodds.science.batch2_common import ScienceBatch2Error
from futodds.science.shrinkage import ShrinkageError, empirical_bayes_k, posterior_predictive_pmf
from futodds.science.survival import dynamic_bayesian_update, market_aware_bayesian_update


@pytest.mark.parametrize("goals,exposure", [
    pytest.param([0, 3, 5], [1, 0.5, 0.25], marks=pytest.mark.fast),
    pytest.param([3, math.nan, 0], [1, 2, math.nan], marks=pytest.mark.hard),
    pytest.param([math.nan, math.nan], [1, 0.5], marks=pytest.mark.hard),
])
def test_dynamic_update_fraction_prefix(goals, exposure):
    actual = dynamic_bayesian_update(goals, exposure, prior_shape=1.5, prior_rate=2)
    for i in range(len(goals)):
        valid = [(g, e) for g, e in zip(goals[:i+1], exposure[:i+1]) if math.isfinite(g) and math.isfinite(e)]
        a = Fraction(3, 2) + sum(Fraction(g) for g, _ in valid)
        b = 2 + sum(Fraction(e) for _, e in valid)
        assert actual["posterior_shape"][i] == float(a)
        assert actual["posterior_rate"][i] == float(b)
        assert actual["posterior_mean"][i] == float(a / b)


@pytest.mark.hard
def test_dynamic_update_rejects_infinity_instead_of_skipping_it():
    for g, e in [(math.inf, 1), (0, math.inf), (math.nan, -math.inf)]:
        with pytest.raises(ScienceBatch2Error):
            dynamic_bayesian_update([g], [e])


@pytest.mark.parametrize("prior,market,strength", [
    pytest.param([1, 3, 6], [3, 4, 3], 1, marks=pytest.mark.fast),
    pytest.param([1, 0, 0], [0, 1, 0], 0, marks=pytest.mark.hard),
    pytest.param([1, 0, 8], [0, 5, 2], 0.5, marks=pytest.mark.hard),
    pytest.param([1e308, 1e308, 1e308], [1, 2, 1], 1, marks=pytest.mark.hard),
    pytest.param([5e-324, 1e308, 0], [1e308, 5e-324, 4], 1, marks=pytest.mark.hard),
    pytest.param([1, 0, 4], [2, 4, 8], 1e308, marks=pytest.mark.hard),
])
def test_opinion_pool_decimal_and_support(prior, market, strength):
    with localcontext() as c:
        c.prec = 100
        k = Decimal.from_float(float(strength))
        if k == 0:
            masses = [Decimal(float(p)) for p in prior]
        else:
            masses = [(Decimal(float(p)).ln() / (1 + k) + (k / (1+k)) * Decimal(float(m)).ln()).exp()
                      if p > 0 and m > 0 else Decimal(0)
                      for p, m in zip(prior, market, strict=True)]
        expected = [float(p / sum(masses)) for p in masses]
    np.testing.assert_allclose(market_aware_bayesian_update(prior,market,market_strength=strength),
                               expected, rtol=2e-13, atol=0)


@pytest.mark.hard
def test_opinion_pool_disjoint_and_bad_mass_rejects():
    for p,m,k in [([1,0],[0,1],1),([1,math.inf],[1,1],1),([1,1],[1,-1e-20],1),
                  ([1,1],[1,1],math.nan),([1,1],[[1,1]],1)]:
        with pytest.raises(ScienceBatch2Error):
            market_aware_bayesian_update(p,m,market_strength=k)


@pytest.mark.parametrize("shape,rate,exposure,kmax", [pytest.param(1,2,1,7, marks=pytest.mark.fast),pytest.param(4,5,0.5,15, marks=pytest.mark.fast),pytest.param(3,0.5,1.5,5, marks=pytest.mark.fast),pytest.param(2,2,1,0, marks=pytest.mark.hard)])
def test_truncated_predictive_fraction_integrated_pmf(shape,rate,exposure,kmax):
    e=Fraction(exposure)
    b=Fraction(rate)
    v=[math.comb(k+shape-1,k)*(b/(b+e))**shape*(e/(b+e))**k for k in range(kmax+1)]
    expected=[float(x/sum(v)) for x in v]
    actual=posterior_predictive_pmf(shape,rate,kmax,exposure=exposure)
    np.testing.assert_allclose(actual,expected,rtol=7e-14,atol=0)


@pytest.mark.hard
def test_predictive_nonfinite_parameters_and_invalid_bounds():
    for a,b,n,e in [(math.nan,2,3,1),(1,math.inf,3,1),(1,2,-1,1),(1,2,True,1),
                    (1,2,1,math.inf),(1,2,1.5,1)]:
        with pytest.raises(ShrinkageError):
            posterior_predictive_pmf(a,b,n,exposure=e)


@pytest.mark.fast
def test_empirical_bayes_fraction_moment_identity():
    means=[0,2,3,5]
    n=[1,3,4,8]
    support=list(zip(means[1:],n[1:]))
    denom=sum(v for _,v in support)
    prior=Fraction(sum(x*k for x,k in support),denom)
    within=prior*len(support)/denom
    tau=sum(k*(x-prior)**2 for x,k in support)/denom-within
    k=max(Fraction(1,2),min(10**6,within*Fraction(denom,len(support))/tau))
    got=empirical_bayes_k(means,n)
    for a,e in [(got["prior_mean"],prior),(got["tau2"],tau),(got["within"],within),(got["k"],k)]:
        assert a==pytest.approx(float(e),rel=4e-15,abs=0)
    assert got["n_groups"]==3

@pytest.mark.parametrize("shape,rate,exposure", [
    pytest.param(1e300, 1e-20, 1e-320, marks=pytest.mark.hard),
    pytest.param(1e-300, 1e200, 1e300, marks=pytest.mark.hard),
])
def test_predictive_preserves_finite_mean_after_rescaling(shape,rate,exposure):
    # On {0,1}, the independent NB identity is p1/p0 = shape*e/(rate+e).
    s,b,e=map(Fraction,(shape,rate,exposure))
    ratio=s*e/(b+e)
    np.testing.assert_allclose(posterior_predictive_pmf(shape,rate,1,exposure=exposure),
                               [float(1/(1+ratio)),float(ratio/(1+ratio))],rtol=3e-13,atol=0)
