"""Reproduce scoped precision losses against independent Decimal definitions."""
from decimal import Decimal as D, localcontext
import json
from math import isclose, ulp
from fractions import Fraction

from futodds.science.distributions import dixon_coles_score_matrix,bivariate_poisson_score_matrix
from futodds.science.engines_ext import timing_probability_engine
from futodds.science.engines_prematch import team_goal_engine
from futodds.science.survival import competing_risks_cif
from futodds.science.descriptive import sample_mean
from futodds.science.ratings import rolling_form
from futodds.science.shrinkage import shrink_toward_prior

def probe():
    rows=[]
    def record(slot,owner,case,observed,expected):
        a,b=float(observed),float(expected)
        rows.append({"id":slot,"owner_pr":owner,"case":case,"actual":a,"independent_expected":b,
                     "status":"PASS" if a==b or (a>0 and b>0 and isclose(a,b,abs_tol=0,rel_tol=2e-14)) else "FAIL"})
    with localcontext() as ctx:
        ctx.prec=800
        rate=1e-20
        exact_rate=D.from_float(rate)
        want=D(1)-(-2*exact_rate).exp()
        record("3",43,"Dixon–Coles: no correlation, grid cap 0",dixon_coles_score_matrix(rate,rate,0.,0)[1],want)
        record("4",43,"Bivariate Poisson: no common process, grid cap 0",bivariate_poisson_score_matrix(rate,rate,0.,0)[1],want)
        q=ulp(0.0)
        want=(D(1)-(-(2*D.from_float(q)*D(".5625"))).exp())/2
        record("77",43,"Constant hazards: two minimum positive rates, t=.5625",competing_risks_cif(.5625,[q,q])["cif"][0],want)
        # Relative Poisson weights in the finite 0..8 domain. Exact normalization
        # cancels exp(-mu), so this need not trust the provider or the production PMF.
        weights=[D(1)]
        for k in range(1,9):
            weights.append(weights[-1]*exact_rate/k)
        markets=team_goal_engine(rate,max_goals=8)
        for k in (1,2):
            record("PB03",47,f"Team goals: P(goals >= {k}) on the finite support",
                   markets[f"p_over_{k-.5}"],sum(weights[k:])/sum(weights))
        want=(-D(120)*80/90).exp()-(-D(120)).exp()
        record("PB04",49,"First-goal mass in minutes 80–90",timing_probability_engine(60,60,edges_minutes=(0,80,90))["intervals"]["80-90"]["p_any_first"],want)
    xs=(1e16,1.0,-1e16)
    expected=sum(map(Fraction,xs))/len(xs)
    record("48",43,"Finite mixed-sign mean loses residual",sample_mean(xs),expected)
    for sid,window in (("52",3),("53",5),("54",10),("55",5),("56",5)):
        record(sid,43,"Shared finite mixed-sign rolling mean loses residual",rolling_form(xs,window=window),expected)
    eps=Fraction(ulp(1.0))
    denom=2+3*eps
    record("49",43,"Near-cancellation after rounded weighted products",
           shrink_toward_prior(float(1+eps),float(1+eps),-1,float(1+2*eps)),eps*eps/denom)
    return rows

if __name__=="__main__":
    result=probe()
    print(json.dumps({"scope":"ISOLATED_SYNTHETIC_BOUNDARY_PROBE","checks":result},sort_keys=True,allow_nan=False))
    raise SystemExit(any(x["status"]=="FAIL" for x in result))
