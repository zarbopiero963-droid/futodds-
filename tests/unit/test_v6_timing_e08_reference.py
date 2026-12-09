"""E08 independent decimal, atom, and analytic references for slots 24–35."""
from decimal import Decimal as D, localcontext
from fractions import Fraction
from itertools import product
from math import factorial

import numpy as np
import pytest

from futodds.science.count_models import remaining_goals_lambda, remaining_goals_pmf
from futodds.science.distributions import DistributionError, team_goal_pmf
from futodds.science.engines_prematch import (
    goal_probability_engine, half_time_over_from_rates, prematch_score_matrix,
)
from futodds.science.timing import (
    ScienceBatch2Error, goal_timing_cdf, goal_timing_model, ht_ft_joint_matrix,
    ht_score_matrix, ht_to_ft_transition, period_goal_ratio_model, second_half_goal_model,
    second_half_score_matrix,
)


def poisson(k, rate):
    return (-rate).exp() * ((rate**k) if k else D(1)) / factorial(k)


def independent_grid(h,a,n):
    with localcontext() as ctx:
        ctx.prec = 100
        return {(i,j):poisson(i,h)*poisson(j,a) for i,j in product(range(n+1),repeat=2)}


def grid_tail(early, grid, values):
    n = len(early)
    direct = np.array([[float(values[i,j]/grid) for j in range(n)] for i in range(n)])
    return direct, float(1-grid)


@pytest.mark.hard
@pytest.mark.parametrize("lam,t,T", [("1.7","35","90"),("1.2","120","90"),("2","0","90"),
                                    ("1e308","60","90"),("1e308","1e-300","1e300")])
def test_remaining_goal_exposure_matches_decimal_reference(lam,t,T):
    x,y,z = map(D,(lam,t,T))
    expected = x*min(y,z)/z
    actual = remaining_goals_lambda(float(x),minutes_remaining=float(y),match_length=float(z))
    assert actual == pytest.approx(float(expected),rel=2e-15,abs=0)
    if x < 10:
        observed = remaining_goals_pmf([0,1,2],float(x),minutes_remaining=float(y),match_length=float(z))
        np.testing.assert_allclose(observed,[float(poisson(k,expected)) for k in range(3)],rtol=0,atol=2e-15)


@pytest.mark.hard
@pytest.mark.parametrize("model,alpha,rate,k", [
    ("poisson",0,"1.7",8),("poisson",0,"0",3),("negbin",1,"3",12),("gamma_poisson",1,"0.5",4),
])
def test_team_distribution_conditional_poisson_or_geometric(model,alpha,rate,k):
    with localcontext() as ctx:
        ctx.prec=100
        mu = D(rate)
        raw = [poisson(j,mu) if alpha==0 else mu**j/(1+mu)**(j+1) for j in range(k+1)]
        expected = [float(p/sum(raw)) for p in raw]
    np.testing.assert_allclose(team_goal_pmf(float(mu),model=model,alpha=alpha,max_goals=k),
                               expected,rtol=0,atol=3e-15)


@pytest.mark.fast
@pytest.mark.parametrize("mu,kwargs", [(float("nan"),{}),(1,{"max_goals":True}),
                                        (1,{"model":"negbin","alpha":float("inf")})])
def test_team_distribution_refuses_undefined_inputs(mu,kwargs):
    with pytest.raises(DistributionError):
        team_goal_pmf(mu,**kwargs)


@pytest.mark.hard
@pytest.mark.parametrize("h,a,share,n", [("0","2",".3",2),("2","1",".45",8),("3","4",".75",6)])
def test_period_conditional_joint_and_raw_team_pmfs(h,a,share,n):
    h,a,s=map(D,(h,a,share))
    for scale,engine in ((s,ht_score_matrix),(1-s,second_half_score_matrix)):
        weights=independent_grid(scale*h,scale*a,n)
        normalizer=sum(weights.values())
        expected,tail=grid_tail(range(n+1),normalizer,weights)
        result=engine(float(h),float(a),ht_share=float(s),max_goals=n)
        np.testing.assert_allclose(result.matrix,expected,rtol=0,atol=3e-15)
        assert result.tail_mass == pytest.approx(tail,rel=0,abs=3e-15)
    second=second_half_goal_model(float(h),float(a),ht_share=float(s),max_goals=n)
    for side,rate in (("home",h),("away",a)):
        np.testing.assert_allclose(second[side+"_pmf"],[float(poisson(k,(1-s)*rate)) for k in range(n+1)],
                                   rtol=0,atol=3e-15)


@pytest.mark.hard
@pytest.mark.parametrize("h,a", [("0","0"),("3","1.2"),("5","4")])
def test_half_totals_and_full_bundle_against_decimal_atoms(h,a):
    h,a=map(D,(h,a))
    weights=independent_grid(h,a,8)
    norm=sum(weights.values())
    wanted={k:float(sum(v for (i,j),v in weights.items() if sign(i,j))/norm)
           for k,sign in {"home":lambda i,j:i>j,"draw":lambda i,j:i==j,"away":lambda i,j:i<j}.items()}
    ft=prematch_score_matrix(float(h),float(a),max_goals=8,model="independent_poisson")
    assert ft.one_x_two()==pytest.approx(wanted,rel=0,abs=3e-15)
    bundle=goal_probability_engine(float(h),float(a),model="independent_poisson")
    for k,v in wanted.items():
        assert bundle["1x2_"+k]==pytest.approx(v,rel=0,abs=3e-15)
    for line in (.5,2.5,4.5):
        val=float(sum(v for (i,j),v in weights.items() if i+j>line)/norm)
        assert bundle[f"over_{line}"]==pytest.approx(val,rel=0,abs=3e-15)
        assert half_time_over_from_rates(float(h),float(a),line)["over"]==pytest.approx(val,rel=0,abs=3e-15)


@pytest.mark.hard
@pytest.mark.parametrize("h,a,s,n,m", [
    ("0","0",".5",0,3),("2","1",".4",3,6),("1.2","3",".6",5,5),
])
def test_joint_ht_ft_convolution_and_transition_shift(h,a,s,n,m):
    h,a,s=map(D,(h,a,s))
    joints=ht_ft_joint_matrix(float(h),float(a),ht_share=float(s),max_ht_goals=n,max_ft_goals=m)
    for rate,actual in zip((h,a),joints,strict=True):
        expected=np.zeros((n+1,m+1))
        for early,late in product(range(n+1),range(m+1)):
            if early+late<=m:
                expected[early,early+late]=float(poisson(early,s*rate)*poisson(late,(1-s)*rate))
        np.testing.assert_allclose(actual,expected,rtol=0,atol=3e-15)
        for k in range(min(n,m)+1):
            assert actual[:,k].sum()==pytest.approx(float(poisson(k,rate)),rel=0,abs=3e-15)
    base=independent_grid((1-s)*h,(1-s)*a,m)
    total=sum(base.values())
    observed=ht_to_ft_transition(1,2,float(h),float(a),ht_share=float(s),max_added=m)
    expected=np.zeros((m+3,m+3))
    for (i,j),p in base.items():
        expected[1+i,2+j]=float(p/total)
    np.testing.assert_allclose(observed.matrix,expected,rtol=0,atol=3e-15)


@pytest.mark.fast
def test_transition_refuses_partial_noninteger_or_negative_bounds():
    with pytest.raises(ScienceBatch2Error):
        ht_to_ft_transition(.5,0,1,1)
    with pytest.raises(ScienceBatch2Error):
        ht_to_ft_transition(0,0,1,1,max_added=-1)


@pytest.mark.hard
@pytest.mark.parametrize("h,a,prior,strength", [(1,3,".25","4"),(0,0,".45","4"),
                                               (2,1,".4","20"),(10**300,1,".25","2")])
def test_period_share_matches_exact_rational_pseudocount(h,a,prior,strength):
    s,p=Fraction(strength),Fraction(prior)
    out=period_goal_ratio_model([h,np.nan],[a,7],prior_ht_share=float(p),prior_strength=float(s))
    assert out["n_matches"]==1
    assert out["ht_share"]==pytest.approx(float((h+s*p)/(h+a+s)),rel=2e-15,abs=0)
    assert out["second_half_share"]==pytest.approx(float((a+s*(1-p))/(h+a+s)),rel=2e-15,abs=0)


@pytest.mark.fast
def test_period_ratio_never_treats_infinite_totals_as_missing():
    with pytest.raises(ScienceBatch2Error):
        period_goal_ratio_model([1,float("inf")],[0,2])


@pytest.mark.hard
@pytest.mark.parametrize("h,a,t,T", [
    ("1.5","2","25","90"),("0","0","6","90"),("1e-20","0","1","1"),
    ("1e308","1e308","0","90"),("1e308","1e308","1","90"),("20","20","90","90"),
])
def test_first_goal_survival_and_cdf_against_decimal(h,a,t,T):
    x,y,z,w=map(D,(h,a,t,T))
    with localcontext() as ctx:
        ctx.prec=100
        scale=-(x+y)*z/w
        survival=D(0) if scale < -1000 else scale.exp()
        p=1-survival
        hfirst=p*x/(x+y) if x+y else 0
    got=goal_timing_model(float(x),float(y),float(z),match_length=float(w))
    assert got["p_any_goal"]==pytest.approx(float(p),rel=3e-15,abs=0)
    assert got["p_still_scoreless"]==pytest.approx(float(survival),rel=3e-15,abs=0)
    assert got["p_home_scores_first"]==pytest.approx(float(hfirst),rel=3e-15,abs=0)
    if got["p_any_goal"]>0:
        assert got["p_away_scores_first"]+got["p_home_scores_first"]==pytest.approx(got["p_any_goal"],rel=3e-15,abs=0)
    assert goal_timing_cdf(float(z),float(x),match_length=float(w))==got["p_home_has_scored"]


@pytest.mark.hard
def test_any_goal_rounds_after_combining_subnormal_rate_components():
    # A half-min-float exposure is zero per team in binary64, but their
    # aggregate can faithfully represent a first-goal probability.
    tiny = float.fromhex("0x0.0000000000001p-1022")
    result = goal_timing_model(tiny, tiny, .5, match_length=1)
    assert result["p_any_goal"] == tiny
    assert result["p_home_has_scored"] == result["p_away_has_scored"] == 0


@pytest.mark.fast
def test_slot_32_joint_ht_ft_retains_raw_partial_rows():
    # With the HT cap at zero, P(HT=0, FT=j) is the independent product
    # of the two zero-count factors and the second-half Poisson monomial.
    home, away = ht_ft_joint_matrix(2.0, 1.0, ht_share=0.5, max_ht_goals=0, max_ft_goals=2)
    for actual, total_factor, coefficients in (
        (home, D(-2).exp(), (D(1), D(1), D("0.5"))),
        (away, D(-1).exp(), (D(1), D("0.5"), D("0.125"))),
    ):
        expected = [[float(total_factor * c) for c in coefficients]]
        np.testing.assert_allclose(actual, expected, rtol=0, atol=2e-15)


@pytest.mark.hard
@pytest.mark.parametrize("home,away,match_length,units", [
    (3., 2., 8., (1, 0, 0)),
    (1.5, 1., 1., (2, 1, 1)),
    (2.**52 - 0.5, 0.125, 1., (2**52, 2**52 - 1, 0)),
])
def test_slot_35_rounds_each_tiny_first_goal_probability(home, away, match_length, units):
    tiny = float.fromhex("0x0.0000000000001p-1022")
    with localcontext() as ctx:
        # Keep the second-order term that decides exact halfway cases.
        ctx.prec = 800
        h, a, scale = D.from_float(home), D.from_float(away), D.from_float(tiny) / D.from_float(match_length)
        any_goal = 1 - (-(h+a)*scale).exp()
        expected = tuple(map(float, (any_goal, any_goal*h/(h+a), any_goal*a/(h+a))))
        marginal = float(1 - (-h*scale).exp())
    assert expected == tuple(u*tiny for u in units)
    result = goal_timing_model(home, away, tiny, match_length=match_length)
    assert tuple(result[key] for key in ("p_any_goal", "p_home_scores_first", "p_away_scores_first")) == expected
    assert result["p_still_scoreless"] == 1
    assert result["p_home_has_scored"] == goal_timing_cdf(tiny, home, match_length=match_length) == marginal



@pytest.mark.fast
def test_slot_33_one_step_shift_and_unconditional_tail():
    result = ht_to_ft_transition(1, 2, 2.0, 0.0, ht_share=0.5, max_added=1)
    expected = np.zeros((4, 4))
    expected[1:3, 2] = 0.5
    np.testing.assert_array_equal(result.matrix, expected)
    with localcontext() as ctx:
        ctx.prec = 70
        assert result.tail_mass == pytest.approx(float(1 - 2*D(-1).exp()), rel=3e-15, abs=0)
    assert result.renormalized and result.model == "ht_to_ft_transition"


@pytest.mark.hard
@pytest.mark.parametrize("home,away,cap", [
    (2000.0, 0.0, 2),
    (1450.0, 0.0, 1),
    (1200.0, 600.0, 2),
    (float.fromhex("0x1.fffffffffffffp+1023"), 0.0, 1),
    (2000.0, 5.0, 0),
    (0.0, 0.0, 0),
])
def test_slot_33_retains_bounded_law_when_raw_grid_underflows(home, away, cap):
    def exact_weights(rate):
        rate = Fraction(rate) / 2
        return [Fraction(1)] + [rate**k / factorial(k) for k in range(1, cap+1)]

    h, a = exact_weights(home), exact_weights(away)
    expected = np.zeros((cap+3, cap+3))
    normalizer = sum(h)*sum(a)
    for i, j in product(range(cap+1), repeat=2):
        expected[1+i, 2+j] = float(h[i]*a[j]/normalizer)
    result = ht_to_ft_transition(1, 2, home, away, ht_share=0.5, max_added=cap)
    np.testing.assert_allclose(result.matrix, expected, rtol=3e-15, atol=0)
    # For every positive-rate case above the exact excluded mass differs
    # from 1 by much less than half an ulp; the zero-rate case has no tail.
    assert result.tail_mass == (1.0 if home or away else 0.0)
    assert result.renormalized and result.model == "ht_to_ft_transition"


@pytest.mark.hard
@pytest.mark.parametrize("home,away,cap", [
    (2000.0, 0.0, 2),  # retained raw mass rounds to zero
    (1450.0, 0.0, 1),  # positive but subnormal retained mass
    (1200.0, 600.0, 2),  # individual raw laws are usable, joint raw grid is not
    (2.0, 1.0, 2),
    (0.0, 0.0, 0),
])
def test_slot_29_ht_conditional_lattice_exact_weights(home, away, cap):
    _check_conditional_half(ht_score_matrix, "independent_poisson_ht", home, away, cap)


@pytest.mark.hard
@pytest.mark.parametrize("home,away,cap", [
    (0.0, 2000.0, 2),
    (0.0, 1450.0, 1),
    (600.0, 1200.0, 2),
    (1.0, 2.0, 2),
    (0.0, 0.0, 0),
])
def test_slot_30_second_half_conditional_lattice_exact_weights(home, away, cap):
    _check_conditional_half(second_half_score_matrix, "independent_poisson_2h", home, away, cap)


def _check_conditional_half(model, model_name, home, away, cap):
    # The common exponential cancels in conditioning. Compute every
    # coefficient directly from rational powers and factorials.
    h, a = Fraction(home) / 2, Fraction(away) / 2
    exact = [[h**i * a**j / (factorial(i) * factorial(j))
              for j in range(cap + 1)] for i in range(cap + 1)]
    normalizer = sum(map(sum, exact))
    expected = [[float(v / normalizer) for v in row] for row in exact]
    result = model(home, away, ht_share=0.5, max_goals=cap)
    np.testing.assert_allclose(result.matrix, expected, rtol=3e-15, atol=0)
    if max(h, a) >= 300:
        # In these fixtures the excluded mass rounds to 1 (the retained
        # mass is below half an ulp); this tail is not the conditional grid.
        assert result.tail_mass == 1.0
    else:
        with localcontext() as ctx:
            ctx.prec = 70
            exponent = D(-home) / 2 - D(away) / 2
            retained = exponent.exp() * D(normalizer.numerator) / D(normalizer.denominator)
            assert result.tail_mass == pytest.approx(float(1 - retained), rel=3e-15, abs=0)
    assert result.renormalized and result.model == model_name
