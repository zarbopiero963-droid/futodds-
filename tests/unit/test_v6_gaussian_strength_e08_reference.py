"""Dense Gaussian conditioning from independent shock coefficients, not a filter."""
from fractions import Fraction as Q
import math
import sys

import pytest

from futodds.science.strength_models import (
    ScienceBatch2Error, kalman_filter_team_strength, state_space_team_strength,
)


def solve(a, b):
    rows = [list(row) + [v] for row,v in zip(a,b)]
    for i in range(len(rows)):
        pivot = rows[i][i]
        rows[i] = [v / pivot for v in rows[i]]
        for k,r in enumerate(rows):
            if k != i:
                factor = r[i]
                rows[k] = [v-factor*w for v,w in zip(r,rows[i])]
    return [r[-1] for r in rows]


def dense_reference(history, *, init_level, p, q, r, slope=None):
    """Condition the final latent state on every available y in this prefix."""
    t0 = len(history)
    variances = {("initial_level",0):Q(p)}
    variances.update({("level",k):Q(q) for k in range(1,t0+1)})
    if slope is not None:
        slope0, p1, q1 = slope
        variances[("initial_slope",0)] = Q(p1)
        variances.update({("slope",k):Q(q1) for k in range(1,t0+1)})
    else:
        slope0 = 0

    def level(t):
        result = {("initial_level",0):1, **{("level",i):1 for i in range(1,t+1)}}
        if slope is not None:
            result[("initial_slope",0)] = t
            result.update({("slope",i):t-i for i in range(1,t)})
        return result

    def cov(a,b):
        return sum(variances[k]*v*b.get(k,0) for k,v in a.items())

    seen = [(t,level(t),Q(y)) for t,y in enumerate(history,1) if not math.isnan(y)]
    covariance = [[cov(a,b) + (Q(r) if i==j else 0)
                   for j,(_,b,_) in enumerate(seen)] for i,(_,a,_) in enumerate(seen)]
    rhs = [y-Q(init_level)-t*Q(slope0) for t,_,y in seen]

    def posterior(coeff, location):
        k = [cov(coeff,x) for _,x,_ in seen]
        w = solve(covariance,k)
        return (location + sum(wi*d for wi,d in zip(w,rhs)),
                cov(coeff,coeff) - sum(wi*ki for wi,ki in zip(w,k)))

    lev, var = posterior(level(t0), Q(init_level)+t0*Q(slope0))
    if slope is None:
        return float(lev),float(var)
    slope_coeff = {("initial_slope",0):1, **{("slope",i):1 for i in range(1,t0+1)}}
    sl,_ = posterior(slope_coeff,Q(slope0))
    return float(lev),float(var),float(sl)


NAN=math.nan
MAX=sys.float_info.max


@pytest.mark.hard
@pytest.mark.parametrize("obs,m,p,q,r", [
    ([1.,2.,3.,1.],0.,1.,.125,2.),
    ([NAN,2.,NAN,-1.],1.,.5,.25,.5),
    ([NAN,NAN],-2.,1.,2.,3.),
    ([2.,2.,2.],3.,1e80,1.,1e-8),
    ([1.],0.,8e307,1.,1e308),
    ([-MAX],MAX,1.,1.,2.),
    ([3.,NAN],2.,1e-8,1e-9,1e80),
])
def test_local_level_dense_gaussian(obs,m,p,q,r):
    a=kalman_filter_team_strength(obs,initial_mean=m,initial_variance=p,process_variance=q,
                                  observation_variance=r)
    for i,(mean,var) in enumerate(zip(a["filtered_mean"],a["filtered_variance"]),1):
        m0,v0=dense_reference(obs[:i],init_level=m,p=p,q=q,r=r)
        assert mean == pytest.approx(m0,rel=3e-14,abs=1e-15)
        assert var == pytest.approx(v0,rel=3e-14,abs=0.0)


@pytest.mark.hard
@pytest.mark.parametrize("obs,m,b,p,p1,q,q1,r", [
    ([1.,2.,3.,4.],0.,.5,1.,.5,.125,.0625,2.),
    ([NAN,2.,NAN,-1.],1.,-.25,.5,.5,.25,.125,.5),
    ([NAN,NAN],-2.,2.,1.,1.,2.,3.,3.),
    ([2.,2.,2.],3.,0.,1e80,1.,1.,.25,1e-8),
    ([0.],0.,0.,8e307,1.,1.,1.,1e308),
])
def test_local_trend_dense_gaussian(obs,m,b,p,p1,q,q1,r):
    a=state_space_team_strength(obs,initial_level=m,initial_slope=b,initial_level_variance=p,
           initial_slope_variance=p1,level_process_variance=q,slope_process_variance=q1,
           observation_variance=r)
    for i,(mean,var,slope) in enumerate(zip(a["filtered_level"],a["level_variance"],
                                          a["filtered_slope"]),1):
        m0,v0,b0=dense_reference(obs[:i],init_level=m,p=p,q=q,r=r,slope=(b,p1,q1))
        assert mean == pytest.approx(m0,rel=3e-14,abs=1e-15)
        assert var == pytest.approx(v0,rel=3e-14,abs=0.0)
        assert slope == pytest.approx(b0,rel=3e-14,abs=1e-15)


@pytest.mark.fast
@pytest.mark.parametrize("filter_fn", [kalman_filter_team_strength,state_space_team_strength])
def test_gaussian_strength_prefix_invariance_and_invalid_infinity(filter_fn):
    a=filter_fn([1.,NAN,2.])
    b=filter_fn([1.,NAN,2.,-7.])
    for key in a:
        if not key.startswith("latest_"):
            assert (b[key][:3]==a[key]).all()
    with pytest.raises(ScienceBatch2Error):
        filter_fn([1.,math.inf])
