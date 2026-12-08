"""E08 — independent enumeration of score events, with fixed statistical tests."""
from collections import Counter
from decimal import Decimal, localcontext
import math

import numpy as np
import pytest

from futodds.science.batch2_common import ScienceBatch2Error
from futodds.science.monte_carlo_ext import (
    antithetic_control_variate_home_win, conditional_mc_home_win, simulate_match_outcomes,
)
from futodds.science.simulation import (
    _poisson_from_uniform, antithetic_monte_carlo, bivariate_poisson_monte_carlo,
    monte_carlo_poisson_matches,
)


def poisson_terms(rate, count=50):
    d = Decimal(float(rate))
    t = (-d).exp()
    out = [t]
    for k in range(1, count):
        t *= d / k
        out.append(t)
    return out


def enumerate_scores(lh, la, common=0):
    with localcontext() as c:
        c.prec = 55
        ph, pa, pz = [poisson_terms(p) for p in (lh-common, la-common, common)]
        checks = [Decimal(0)]*5
        for h,x in enumerate(ph):
            for a,y in enumerate(pa):
                for z,w in enumerate(pz):
                    q=x*y*w
                    if not q:
                        continue
                    tests=[h>a,h==a,h<a,h+a+z+z>2,h+z>0 and a+z>0]
                    for i,b in enumerate(tests):
                        checks[i] += b*q
        return list(map(float,checks))


@pytest.mark.parametrize("algorithm,kw,common", [
    (monte_carlo_poisson_matches,dict(n_sims=12000),0),
    (antithetic_monte_carlo,dict(n_pairs=6000),0),
    (bivariate_poisson_monte_carlo,dict(covariance=0.4,n_sims=12000),0.4),
])
def test_score_events_independent_poisson_mass(algorithm,kw,common):
    lh,la=1.6,1.1
    expected=enumerate_scores(lh,la,common)
    actual=algorithm(lh,la,seed=218,**kw)
    assert actual==algorithm(lh,la,seed=218,**kw)
    # Pairs, not individual antithetic draws, are independent units.
    n=kw.get("n_pairs",kw.get("n_sims"))
    for name,p in zip(["p_home","p_draw","p_away","p_over_2_5","p_btts"],expected,strict=True):
        assert abs(actual[name]-p) < 6/(2*math.sqrt(n))
    assert math.isclose(sum(actual[k] for k in ("p_home","p_draw","p_away")),1,abs_tol=1e-14)


def test_antithetic_endpoints_do_not_produce_impossible_counts():
    u=np.array([0,2**-54,0.5,1.0,1.0-2**-53])
    draws=_poisson_from_uniform(u,0)
    np.testing.assert_array_equal(draws,np.zeros_like(u))
    assert _poisson_from_uniform(u,3)[3] > 3


@pytest.mark.parametrize("seed", [True,-1])
def test_iid_rejects_bad_seed(seed):
    with pytest.raises(ScienceBatch2Error):
        monte_carlo_poisson_matches(1,1,seed=seed)


def test_full_common_shock_all_matches_draw():
    actual=bivariate_poisson_monte_carlo(1.0,1.0,covariance=1.0,n_sims=5000,seed=370)
    assert (actual["p_home"],actual["p_draw"],actual["p_away"])==(0,1,0)
    assert actual["mean_home"]==actual["mean_away"]


@pytest.mark.parametrize("alg,kw", [(antithetic_control_variate_home_win,{"n_pairs":8000}),
                                    (conditional_mc_home_win,{"n_sims":8000})])
def test_variance_reduced_estimates_match_analytic_probability(alg,kw):
    expected=enumerate_scores(1.6,1.1)[0]
    observed=alg(1.6,1.1,seed=202,**kw)
    assert abs(observed["estimate"]-expected) < 6*observed["std_error"]
    assert observed["std_error"] > 0
    assert alg(0,0,seed=202,**kw)["estimate"]==0


def test_default_100k_score_draws_scaled_mass_and_mc_errors():
    result=simulate_match_outcomes([[1e308,1e308],[1e308,0]],seed=100)
    assert result["n_sims"]==100000
    hist=Counter(zip(map(int,result["home_goals"]),map(int,result["away_goals"])))
    assert not hist[(1,1)]
    for x in ((0,0),(1,0),(0,1)):
        assert abs(hist[x]/100000-1/3)<0.008
    assert set(result["markets"])=={"home","draw","away","over_2_5","btts"}
    for m in result["markets"].values():
        assert m["mc_se"] == math.sqrt(m["p"]*(1-m["p"])/100000)
