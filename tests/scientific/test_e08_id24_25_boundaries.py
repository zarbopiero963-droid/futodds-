"""E08 IDs 24/25: raw versus conditional PMF, no claim of LIVE or fitted forecasts."""
from decimal import Decimal as D, localcontext
import math
from pathlib import Path
import sys

import numpy as np
import pytest

from futodds.science import count_models, distributions, engines_prematch


def raw_ref(rate, duration, horizon, bound):
    with localcontext() as c:
        c.prec = 85
        mu = D.from_float(rate)*D.from_float(min(duration,horizon))/D.from_float(horizon)
        return [float((-mu).exp()*(D(1) if n==0 else mu**n)/D(math.factorial(n))) for n in range(bound+1)]


def conditional_ref(rate, bound, alpha=0.0):
    # Drop the common zero-atom before normalizing. This avoids underflow
    # without using the library or the production parameterization.
    with localcontext() as c:
        c.prec = 85
        mu, a = D.from_float(rate),D.from_float(alpha)
        weights=[D(1)]
        for n in range(1,bound+1):
            weights.append(weights[-1]*mu*(1+a*(n-1))/(D(n)*(1+a*mu)))
        z=sum(weights)
        return [float(w/z) for w in weights]


def check_24(fn):
    k=np.arange(5)
    for remaining in (0.,11.,90.,135.):
        np.testing.assert_allclose(fn(k,2.4,minutes_remaining=remaining,match_length=90.),
                                   raw_ref(2.4,remaining,90.,4),rtol=4e-13,atol=0.0)
    # A finite raw prefix is not a law conditioned on the prefix.
    assert math.fsum(fn(k,2.4,minutes_remaining=90.))<1.


def check_25(fn,rate=4.2,cap=4):
    for model,alpha in (("poisson",0.0),("negbin",1.0),("gamma_poisson",0.25)):
        p=fn(rate,model=model,alpha=alpha,max_goals=cap)
        np.testing.assert_allclose(p,conditional_ref(rate,cap,alpha),rtol=6e-13,atol=0.0)
        assert math.fsum(p)==pytest.approx(1.,rel=0,abs=3e-15)


@pytest.mark.fast
def test_e08_id24_raw_duration_and_cap():
    check_24(count_models.remaining_goals_pmf)


@pytest.mark.fast
def test_e08_id25_conditioned_positive_oracles():
    check_25(distributions.team_goal_pmf)


@pytest.mark.hard
@pytest.mark.parametrize("rate,cap",[(950.,2),(1450.,4),(2400.,64)])
def test_e08_id25_poisson_raw_underflow_still_has_conditioned_mass(rate,cap):
    p=distributions.team_goal_pmf(rate,max_goals=cap)
    assert np.isfinite(p).all()
    np.testing.assert_allclose(p,conditional_ref(rate,cap),rtol=7e-13,atol=1e-300)
    assert math.fsum(p)==pytest.approx(1,abs=3e-14)


@pytest.mark.hard
def test_e08_id24_id25_mass_and_mean_stress_across_two_distinct_contracts():
    k=np.arange(4096)
    p=count_models.remaining_goals_pmf(k,1000.,minutes_remaining=45.,match_length=90.)
    assert np.isfinite(p).all()
    assert math.fsum(p)==pytest.approx(1,abs=2e-13)
    assert math.fsum(p*k)==pytest.approx(500,abs=2e-10)
    q=distributions.team_goal_pmf(1450.,max_goals=256)
    assert np.isfinite(q).all() and q.shape==(257,)
    np.testing.assert_allclose(q,conditional_ref(1450.,256),rtol=8e-13,atol=1e-250)


def mutant(module,from_text,to_text,symbol):
    path=Path(module.__file__)
    raw=path.read_text(encoding="utf-8")
    assert raw.count(from_text)==1, "mutation locator version changed"
    scope={"__name__":module.__name__, "__package__":module.__package__, "__file__":str(path)}
    exec(compile(raw.replace(from_text,to_text,1),str(path),"exec"),scope)
    return scope[symbol]


@pytest.mark.hard
def test_e08_id24_compiled_missing_clip_mutant_is_rejected():
    check_24(count_models.remaining_goals_pmf)
    altered=mutant(count_models,"min(minutes_remaining, match_length), match_length)",
                   "minutes_remaining, match_length)","remaining_goals_pmf")
    with pytest.raises(AssertionError):
        check_24(altered)


@pytest.mark.hard
def test_e08_id25_compiled_dropped_mass_normalization_is_rejected():
    check_25(distributions.team_goal_pmf)
    altered=mutant(distributions,"return p / s\n","return p\n","team_goal_pmf")
    with pytest.raises(AssertionError):
        check_25(altered)


@pytest.mark.hard
def test_e08_id25_library_engine_consumes_conditioned_marginal():
    calls=[]
    def trace(frame,event,arg):
        if event=="call" and frame.f_code==distributions.team_goal_pmf.__code__:
            calls.append(frame.f_back.f_code.co_name)
    prior=sys.getprofile()
    try:
        sys.setprofile(trace)
        got=engines_prematch.team_goal_engine(4.2,model="negbin",alpha=1.0,max_goals=8)
    finally:
        sys.setprofile(prior)
    assert calls==["team_goal_engine"]
    p=conditional_ref(4.2,8,1.)
    np.testing.assert_allclose([got[str(k)] for k in range(9)],p,rtol=5e-13,atol=0.0)
    assert got["p_over_1.5"]==pytest.approx(math.fsum(p[2:]),abs=2e-15)


@pytest.mark.hard
def test_e08_id25_compiled_underflow_fallback_removal_is_rejected():
    rate,cap=1450.,4
    expected=conditional_ref(rate,cap)
    np.testing.assert_allclose(distributions.team_goal_pmf(rate,max_goals=cap),
                               expected,rtol=7e-13,atol=0.)
    altered=mutant(distributions,"if not math.isfinite(s) or s < float_info.min:",
                   "if not math.isfinite(s) or s < 0:","team_goal_pmf")
    with np.errstate(divide="ignore",invalid="ignore"):
        wrong=altered(rate,max_goals=cap)
    with pytest.raises(AssertionError):
        np.testing.assert_allclose(wrong,expected,rtol=7e-13,atol=0.)
