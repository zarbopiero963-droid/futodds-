"""E08 independent finite-grid mass, projections and exact-score buckets."""
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction
from itertools import product
from math import factorial

import numpy as np
import pytest

from futodds.science.engines_prematch import EngineError, correct_score_engine
from futodds.science.markets import MarketError, ScoreMatrix, score_matrix_from_lambdas


@pytest.mark.hard
@pytest.mark.parametrize("home,away,grid", [(0,0,0),(0,3,2),(2,1,1),(3,2,5),(5,5,8)])
def test_dispatch_and_raw_tail_matches_decimal_atoms(home,away,grid):
    with localcontext() as ctx:
        ctx.prec = 100
        h, a = map(Decimal, (home,away))
        atoms = [[(-(h+a)).exp()*(h**i if i else 1)*(a**j if j else 1)/factorial(i)/factorial(j)
                  for j in range(grid+1)] for i in range(grid+1)]
        covered = sum(map(sum,atoms))
        expected = np.array([[float(x) for x in row] for row in atoms])
        conditional = np.array([[float(x/covered) for x in row] for row in atoms])
        tail = float(1-covered)
    kwargs = dict(max_goals=grid,model="independent_poisson")
    raw, omit = score_matrix_from_lambdas(home,away,renormalize=False,**kwargs)
    np.testing.assert_allclose(raw,expected,rtol=0,atol=3e-15)
    assert omit == pytest.approx(tail,rel=0,abs=3e-15)
    smoke = ScoreMatrix.from_lambdas(home,away,renormalize=False,**kwargs)
    np.testing.assert_allclose(smoke.matrix,expected,rtol=0,atol=3e-15)
    assert sum(smoke.correct_score().values()) == pytest.approx(1,rel=0,abs=3e-15)
    assert sum(smoke.btts().values()) == pytest.approx(float(covered),rel=0,abs=3e-15)
    assert smoke.consistency_report()["ok"]
    normalized = ScoreMatrix.from_lambdas(home,away,renormalize=True,**kwargs)
    np.testing.assert_allclose(normalized.matrix,conditional,rtol=0,atol=3e-15)
    assert normalized.tail_mass == pytest.approx(tail,rel=0,abs=3e-15)


@pytest.mark.hard
def test_discrete_projections_against_replicated_atoms():
    for cells in product(range(4),repeat=4):
        if not sum(cells):
            continue
        urn = [(p//2,p%2) for p,n in enumerate(cells) for _ in range(n)]
        sm = ScoreMatrix(np.array(cells).reshape(2,2))
        sums = Counter(h+a for h,a in urn)
        diff = Counter(h-a for h,a in urn)
        exact = Counter(urn)
        for k in range(3):
            assert sm.goal_count_distribution()[k] == pytest.approx(float(Fraction(sums[k],len(urn))),rel=0,abs=2e-15)
        for k in (-1,0,1):
            assert sm.goal_difference_distribution()[k] == pytest.approx(float(Fraction(diff[k],len(urn))),rel=0,abs=2e-15)
        for h,a in product(range(2),repeat=2):
            assert sm.correct_score(h,a)["probability"] == pytest.approx(float(Fraction(exact[h,a],len(urn))),rel=0,abs=2e-15)


@pytest.mark.fast
@pytest.mark.parametrize("bad,tail", [([[np.nan]],0), ([[np.inf]],0), ([[-.005,1],[0,0]],0),
                                     ([[1]],float("nan")), ([[1]],1.0001)])
def test_joint_matrix_rejects_nonfinite_or_inconsistent_mass(bad,tail):
    with pytest.raises(MarketError):
        ScoreMatrix(np.asarray(bad),tail_mass=tail)


@pytest.mark.fast
def test_tail_and_score_request_contract():
    with pytest.raises(MarketError,match="unit mass"):
        ScoreMatrix(np.array([[.25]]),tail_mass=.5,renormalized=False)
    m = ScoreMatrix(np.array([[1.0]]))
    for h,a in ((0,None),(0.5,0),(True,0),(-1,0)):
        with pytest.raises(MarketError):
            m.correct_score(h,a)
    assert m.correct_score(1,0) == {"probability":0.0,"in_grid":False}


@pytest.mark.hard
@pytest.mark.parametrize("h,a,grid", [(1,2,8),(3,4,10),(0,4,8),(5,5,11)])
def test_28_score_buckets_against_independent_raw_partition(h,a,grid):
    with localcontext() as ctx:
        ctx.prec = 100
        raw = {}
        h, a = map(Decimal, (h,a))
        for i,j in product(range(grid+1),repeat=2):
            p = (-(h+a)).exp()*(h**i if i else 1)*(a**j if j else 1)/factorial(i)/factorial(j)
            key = f"{i}-{j}" if max(i,j)<=4 else ("AOH" if i>j else "AOA" if j>i else "AOD")
            raw[key] = raw.get(key,0)+p
        total = sum(raw.values())
        expected = {key:float(p/total) for key,p in raw.items()}
    got = correct_score_engine(float(h),float(a),model="independent_poisson",max_goals=grid)
    assert len(got)==28
    assert got == pytest.approx(expected,rel=0,abs=3e-15)


@pytest.mark.hard
@pytest.mark.parametrize("model", ["dixon_coles", "bivariate_poisson"])
def test_dispatch_preserves_independent_dependent_model_cells(model):
    h,a,cut = Decimal("1.8"),Decimal("1.2"),5
    rho,cov = Decimal("-0.08"),Decimal(".25")
    with localcontext() as ctx:
        ctx.prec = 100
        expected = np.zeros((cut+1,cut+1))
        adjustment = {(0,0):1-h*a*rho,(0,1):1+h*rho,(1,0):1+a*rho,(1,1):1-rho}
        for i,j in product(range(cut+1),repeat=2):
            if model == "dixon_coles":
                p = (-(h+a)).exp()*h**i*a**j/factorial(i)/factorial(j)
                p *= adjustment.get((i,j),1)
            else:
                p = (-(h+a-cov)).exp()*sum(
                    (h-cov)**(i-z)*(a-cov)**(j-z)*cov**z /
                    (factorial(i-z)*factorial(j-z)*factorial(z)) for z in range(min(i,j)+1)
                )
            expected[i,j] = float(p)
    got,tail = score_matrix_from_lambdas(float(h),float(a),model=model,rho=float(rho),
                                        covariance=float(cov),max_goals=cut,renormalize=False)
    np.testing.assert_allclose(got,expected,rtol=0,atol=3e-15)
    assert tail == pytest.approx(1-expected.sum(),rel=0,abs=3e-15)


@pytest.mark.hard
def test_top_n_keeps_original_mass_and_order_of_exact_ties():
    h,a,grid = Decimal(".7"),Decimal("1.3"),8
    with localcontext() as ctx:
        ctx.prec = 100
        # The leading 3 events are all exact score counts for these rates.
        weights = {(i,j):h**i*a**j/factorial(i)/factorial(j)
                   for i,j in product(range(grid+1),repeat=2)}
        order = sorted(weights,key=weights.get,reverse=True)[:3]
        norm = sum(weights.values())
        expected = {f"{i}-{j}":float(weights[i,j]/norm) for i,j in order}
    got = correct_score_engine(float(h),float(a),model="independent_poisson",max_goals=grid,top_n=3)
    assert list(got) == list(expected)
    assert got == pytest.approx(expected,rel=0,abs=3e-15)
    assert sum(got.values()) < 1
    assert list(correct_score_engine(0,0,model="independent_poisson",top_n=4)) == ["0-0","0-1","0-2","0-3"]


@pytest.mark.fast
@pytest.mark.parametrize("n", [True,0,29,1.5])
def test_top_n_rejects_bad_rank_size(n):
    with pytest.raises(EngineError,match="top_n"):
        correct_score_engine(1,1,top_n=n)
