"""ID1 Poisson: independent high-precision oracle, properties and integration."""
from decimal import Decimal,localcontext
from math import factorial,sqrt
import inspect
import types
import numpy as np
import pytest
from futodds.science import distributions
from futodds.science.distributions import DistributionError,poisson_pmf,score_matrix_from_lambdas

def decimal_oracle(k,rate):
    if rate==0:return float(k==0)
    with localcontext() as ctx:
        ctx.prec=86
        lam=Decimal.from_float(float(rate))
        return float((-lam).exp()*(lam**k)/Decimal(factorial(k)))

def cases():
    for mu in (0.,1e-14,.23,1.7,12.,64.,200.,1000.,10000.):
        n=int(mu)
        for k in sorted({0,1,2,15,16,max(0,n-4),n,n+4,n+20}):
            yield k,mu
def validate(observed):
    for k,mu in cases():
        expected=decimal_oracle(k,mu)
        actual=float(observed(k,mu))
        if not (np.isfinite(actual) and actual>=0 and ((actual==0) if expected==0 else (actual>0))
                and abs(actual-expected)<=max(2e-13*expected,5e-324)):
            return False
    return True

@pytest.mark.fast
def test_independent_decimal_oracle():
    assert validate(poisson_pmf)

@pytest.mark.hard
@pytest.mark.parametrize("rate",[0.,.3,1.4,8.,80.,1000.,40000.])
def test_mass_and_adjacent_ratio_at_scale(rate):
    stops=int(rate+16*sqrt(rate+1)+80)
    k=np.arange(stops+1)
    actual=poisson_pmf(k,rate)
    assert np.isfinite(actual).all() and (actual>=0).all()
    assert abs(float(np.sum(actual))-1.)<2e-12
    bulk=(actual[:-1]>1e-200)&(actual[1:]>1e-200)
    np.testing.assert_allclose(actual[1:][bulk]*(k[:-1][bulk]+1),actual[:-1][bulk]*rate,rtol=3e-10,atol=0)

@pytest.mark.hard
def test_decimal_oracle_catches_wrong_substitutes():
    wrong=(
        lambda k,mu:0. if mu==0 else poisson_pmf(k,mu),
        lambda k,mu:poisson_pmf(k,min(mu,1000)),
        lambda k,mu:poisson_pmf(k,mu)*(1.001 if mu>0 else 1.),
        lambda k,mu:float(k==0) if mu<1e-10 else poisson_pmf(k,mu),
    )
    assert all(not validate(m) for m in wrong)

@pytest.mark.hard
def test_missing_domain_and_raw_scoring_integration():
    res=poisson_pmf([0.,1.,np.nan],[np.nan,0.,1.])
    assert np.isnan(res[0]) and res[1]==0. and np.isnan(res[2])
    for k,mu in ((-1,2.),(2,-1.),(1.2,1.0),(float("inf"),1.),(0,float("inf"))):
        with pytest.raises(DistributionError):poisson_pmf(k,mu)
    for h,a,cap in ((0.,.37,2),(.29,1.92,4),(3.3,5.1,2)):
        matrix,tail=score_matrix_from_lambdas(h,a,model="independent_poisson",max_goals=cap,renormalize=False)
        expected=np.array([[decimal_oracle(i,h)*decimal_oracle(j,a) for j in range(cap+1)] for i in range(cap+1)])
        np.testing.assert_allclose(matrix,expected,rtol=2e-13,atol=5e-324)
        assert abs(float(tail)-(1-float(expected.sum())))<5e-15

@pytest.mark.hard
def test_observed_subnormal_preserves_positive_mass():
    # Near the binary64 underflow threshold; exact rounded exp comes from Decimal.
    for rate in (711.,740.,744.,745.,746.):
        result=float(poisson_pmf(0,rate))
        expected=decimal_oracle(0,rate)
        assert abs(result-expected)<=5e-324
        assert (result>0) if expected>0 else (result==0)

@pytest.mark.hard
@pytest.mark.parametrize("old,new",[
    ("np.where(kv[zero_l] == 0, 1.0, 0.0)", "np.where(kv[zero_l] == 0, 0.0, 0.0)"),
    ("-deviance - 0.5 * (_LOG_2PI + np.log(k)) - correction",
     "-deviance - 0.5 * (_LOG_2PI + np.log(k)) + correction"),
    ("small = pos & (kv < 16)", "small = pos & (kv < 0)")
])
def test_applied_function_source_mutant_is_detected(old,new):
    # Apply one deliberate error to the actual imported source, never to the checkout.
    src=inspect.getsource(distributions)
    assert src.count(old)==1, "mutation must target one unique branch"
    m=types.ModuleType("_e08_id1_poisson_mutation")
    m.__package__=distributions.__package__
    exec(compile(src.replace(old,new,1),"<local isolated ID1 source mutant>","exec"),m.__dict__)
    with np.errstate(all="ignore"):
        assert not validate(m.poisson_pmf)
