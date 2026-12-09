"""Independent, bounded synthetic references for AN04/QR01–QR05."""
import math
from decimal import Decimal as D, localcontext
from fractions import Fraction as F

import numpy as np
import pytest

from futodds.science import quant_research as qr
from futodds.science.analytics_engines import scenario_simulation
from futodds.science.b3_common import ScienceBatch3Error


@pytest.mark.parametrize("model,rho", [("independent_poisson", 0), ("dixon_coles", F(1,8))])
def test_scenario_conditioned_cartesian_reference(model, rho):
    rows = scenario_simulation(1, 1, [1, 2], [.5, 1], model=model, rho=float(rho), max_goals=3)
    rules = [lambda h,a:h>a, lambda h,a:h==a, lambda h,a:h<a,
             lambda h,a:h+a>=3, lambda h,a:bool(h*a)]
    for row,(h,a) in zip(rows,[(1,F(1,2)),(1,1),(2,F(1,2)),(2,1)],strict=True):
        assert (row["shock_home"],row["shock_away"]) == (h,a)
        corrections = {(0,0):1-h*a*rho,(0,1):1+h*rho,(1,0):1+a*rho,(1,1):1-rho}
        cells = {(i,j):F(h**i*a**j,math.factorial(i)*math.factorial(j))*corrections.get((i,j),1)
                 for i in range(4) for j in range(4)}
        for rule,key in zip(rules,["home","draw","away","over_2_5","btts"],strict=True):
            oracle = sum(v for (i,j),v in cells.items() if rule(i,j))/sum(cells.values())
            assert row[key] == pytest.approx(float(oracle), abs=3e-15, rel=0)


def test_scenario_invalid_shocked_rate():
    with pytest.raises(ScienceBatch3Error,match="shocked home"):
        scenario_simulation(1e308,1,[2],[1])


def test_thinning_piecewise_poisson_independent_moments():
    # Integrated rates 2 and 6 on disjoint halves; counts are independent Poissons.
    n = 1600
    counts=[]
    for seed in range(n):
        events = qr.nonhomogeneous_poisson_thinning(lambda t:np.where(t<1,2.,6.),6,2,seed=seed)
        assert np.all((0<=events)&(events<2)) and np.all(events[1:]>=events[:-1])
        counts.append([int(np.sum(events<1)),int(np.sum(events>=1))])
    values=np.asarray(counts)
    for i,rate in enumerate([2,6]):
        assert abs(values[:,i].mean()-rate) < 5*math.sqrt(rate/n)
        # For Poisson, central fourth moment μ₄=λ+3λ².
        assert abs(np.mean((values[:,i]-rate)**2)-rate) < 5*math.sqrt((rate+2*rate**2)/n)
    assert abs(np.mean((values[:,0]-2)*(values[:,1]-6))) < 5*math.sqrt(12/n)


@pytest.mark.parametrize("rate", [lambda t:math.nan,lambda t:np.ones((len(t),1)),
                                  lambda t:float(np.nextafter(6,math.inf))])
def test_thinning_sampled_rate_contract(rate):
    with pytest.raises(ScienceBatch3Error,match="rate_fn"):
        qr.nonhomogeneous_poisson_thinning(rate,6,2,seed=4)
    assert qr.nonhomogeneous_poisson_thinning(lambda t:0.,6,2,seed=4).size == 0


@pytest.mark.parametrize("n,burn", [(5,0),(6,3),(7,4)])
def test_lyapunov_periodic_chain_rule(n,burn):
    # This Hermite cubic switches 0↔1, with actual slopes 2 and 8.
    expected_product=math.prod(8 if i%2 else 2 for i in range(burn,n+burn))
    observed=qr.lyapunov_exponent_1d(lambda x:12*x**3-15*x*x+2*x+1,
                                     lambda x:36*x*x-30*x+2,0,n=n,burn=burn)
    assert observed == pytest.approx(math.log(expected_product)/n,abs=1e-14,rel=0)


def test_lyapunov_zero_and_nonfinite_semantics():
    assert qr.lyapunov_exponent_1d(lambda x:1-x,lambda x:0 if x else 2,0,n=2,burn=0) == -math.inf
    with pytest.raises(ScienceBatch3Error,match="derivative"):
        qr.lyapunov_exponent_1d(lambda x:1-x,lambda x:math.nan if x else 0,0,n=2,burn=0)
    with pytest.raises(ScienceBatch3Error,match="state"):
        qr.lyapunov_exponent_1d(lambda x:math.inf,lambda x:1,0,n=2,burn=1)


def test_information_subnormal_and_support():
    tiny=5e-324
    for p,q in [([1.,tiny],[1.,0.]),([0.,1.],[1.,tiny]),([.25,.75],[.5,.5])]:
        with localcontext() as ctx:
            ctx.prec=500
            a,b=list(map(D,p)),list(map(D,q))
            H=lambda u:-sum(x*x.ln() for x in u if x)
            js=float(H([(x+y)/2 for x,y in zip(a,b,strict=True)])-(H(a)+H(b))/2)
            ce=float(-sum(x*y.ln() for x,y in zip(a,b,strict=True) if x)) if all(not x or y for x,y in zip(a,b,strict=True)) else math.inf
        got=qr.information_measures(p,q)
        assert got["js"] == pytest.approx(js,abs=0,rel=4e-14)
        assert got["cross_entropy"] == pytest.approx(ce,abs=0,rel=4e-14)
    # A perfectly linked rare indicator has I(X;Y)=H(X) even when p² underflows.
    assert qr.mutual_information([[1,0],[0,tiny]]) == -tiny*math.log(tiny)


@pytest.mark.parametrize("ratio", [F(1,2),F(2),F(1)])
def test_max_entropy_finite_geometric_oracle(ratio):
    atoms=[ratio**k for k in range(5)]
    norm=sum(atoms)
    expected=[float(x/norm) for x in atoms]
    mean=sum(k*x for k,x in enumerate(atoms))/norm
    result=qr.max_entropy_count_distribution(float(mean),4)
    np.testing.assert_allclose(result["pmf"],expected,rtol=4e-14,atol=0)
    assert result["theta"] == pytest.approx(-math.log(float(ratio)),abs=1e-13,rel=0)


@pytest.mark.parametrize("mean", [1e-200,5e-324,float(np.nextafter(1.,0.))])
def test_max_entropy_bernoulli_extreme(mean):
    out=qr.max_entropy_count_distribution(mean,1)
    np.testing.assert_allclose(out["pmf"],[1-mean,mean],rtol=1e-12,atol=0)
    with localcontext() as ctx:
        ctx.prec=400
        m=D(mean)
        assert out["theta"] == pytest.approx(float(((1-m)/m).ln()),abs=2e-13,rel=0)


@pytest.mark.parametrize("times,T,mu,alpha,beta", [
    ([.2,.7,1.1],1.3,.04,.3,1.6),([0.,1.],1.,1.,1e200,1e-250),
    ([0.,1.],1.,1e-100,1e-100,5e-324),([],2.,.25,.12,.8),([0.,.5],1.,.2,0.,.5),
])
def test_hawkes_direct_decimal_compensator(times,T,mu,alpha,beta):
    with localcontext() as ctx:
        ctx.prec=750
        ts=list(map(D,times)); T,mu,alpha,beta=map(D,[T,mu,alpha,beta])
        direct=sum((mu+alpha*sum(((-beta*(t-u)).exp() for u in ts if u<t),D(0))).ln() for t in ts)
        compensator=mu*T+sum(alpha*(1-(-beta*(T-t)).exp())/beta for t in ts)
        oracle=float(direct-compensator)
    assert qr.hawkes_exp_loglik(times,float(T),float(mu),float(alpha),float(beta)) == pytest.approx(oracle,rel=1e-14,abs=0)


def test_hawkes_reject_duplicate_and_unrepresentable():
    with pytest.raises(ScienceBatch3Error,match="strictly increasing"):
        qr.hawkes_exp_loglik([.2,.2],1,.1,.2,.3)
    with pytest.raises(ScienceBatch3Error,match="representable"):
        qr.hawkes_exp_loglik([],1e308,1e308,.2,.3)


def test_scenario_rejects_rho_outside_exact_interval():
    for rho in [1+5e-13, -1-5e-13, math.nan]:
        with pytest.raises(ScienceBatch3Error, match="admissible scenario"):
            scenario_simulation(1,1,[1],[1],model="dixon_coles",rho=rho)
    # Endpoints are admissible and stay usable, with zero factors permitted.
    for rho in [-1,1]:
        res = scenario_simulation(1,1,[1],[1],model="dixon_coles",rho=rho)[0]
        assert res["home"]+res["draw"]+res["away"] == pytest.approx(1)


def test_information_oversized_atom_rejected_in_both_roles_and_joint():
    excess = [1+8e-10, 0]
    valid = [1, 0]
    for p,q in [(excess,valid), (valid,excess)]:
        with pytest.raises(ScienceBatch3Error, match="atoms"):
            qr.information_measures(p,q)
    with pytest.raises(ScienceBatch3Error, match="atoms"):
        qr.mutual_information([[0,0],[0,excess[0]]])


def test_information_near_unit_mass_renormalized_in_both_roles_and_joint():
    p, q = [.25,.75-8e-10], [.4,.6+8e-10]
    with localcontext() as ctx:
        ctx.prec=80
        p0, q0 = [D(x) for x in p], [D(x) for x in q]
        p0, q0 = [x/sum(p0) for x in p0], [x/sum(q0) for x in q0]
        for x,y,a,b in [(p,q,p0,q0),(q,p,q0,p0)]:
            observed = qr.information_measures(x,y)
            assert observed["cross_entropy"] == pytest.approx(float(-sum(i*j.ln() for i,j in zip(a,b))),abs=2e-15,rel=0)
            assert observed["kl"] == pytest.approx(float(sum(i*(i/j).ln() for i,j in zip(a,b))),abs=2e-15,rel=0)
        # Diagonal joint gives I(X;X)=H(X) on the normalized marginal.
        assert qr.mutual_information([[p[0],0],[0,p[1]]]) == pytest.approx(
            float(-sum(x*x.ln() for x in p0)),abs=2e-15,rel=0
        )
    for v in [1-8e-10, math.nextafter(1.,0.)]:
        assert qr.information_measures([v,0],[1,0]) == dict.fromkeys(("entropy","cross_entropy","kl","js"),0.)
        assert qr.information_measures([1,0],[v,0]) == dict.fromkeys(("entropy","cross_entropy","kl","js"),0.)
        assert qr.mutual_information([[v,0],[0,0]]) == 0.
