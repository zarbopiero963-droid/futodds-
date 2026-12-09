"""ID20: explicit integration of the public matrix factory and the projection."""
from decimal import Decimal as D, localcontext
from math import fsum
import pytest
from futodds.science.markets import ScoreMatrix


def independent_atoms(home,away,limit):
    with localcontext() as ctx:
        ctx.prec=160
        def atoms(rate):
            x=D(str(rate))
            probs=[(-x).exp()]
            for k in range(1,limit+1):probs.append(probs[-1]*x/k)
            return probs
        totals=[D(0)]*(2*limit+1)
        for h,x in enumerate(atoms(home)):
            for a,y in enumerate(atoms(away)):
                totals[h+a]+=x*y
        return [float(v) for v in totals]


@pytest.mark.fast
@pytest.mark.parametrize("conditional",[False,True])
def test_id20_factory_routes_raw_or_conditioned_totals(conditional):
    dist=ScoreMatrix.from_lambdas(.7,1.9,model="independent_poisson",max_goals=2,renormalize=conditional)
    expected=independent_atoms(.7,1.9,2)
    if conditional: expected=[x/fsum(expected) for x in expected]
    actual=dist.goal_count_distribution()
    assert list(actual)==list(range(5))
    assert list(actual.values())==pytest.approx(expected,abs=2e-15,rel=0)
    assert fsum(actual.values())==pytest.approx(1 if conditional else 1-dist.tail_mass,abs=2e-15,rel=0)


@pytest.mark.hard
@pytest.mark.parametrize("home,away,limit",[(0,0,0),(0,9,4),(.02,17,5),(21,3,7),(1e-20,1e-20,0),(1.2,1.9,8)])
def test_id20_raw_cross_layer_support_and_atoms(home,away,limit):
    model=ScoreMatrix.from_lambdas(home,away,model="independent_poisson",max_goals=limit,renormalize=False)
    actual=model.goal_count_distribution()
    transposed=ScoreMatrix.from_lambdas(away,home,model="independent_poisson",max_goals=limit,renormalize=False)
    assert list(actual.values())==pytest.approx(independent_atoms(home,away,limit),abs=2e-15,rel=0)
    assert list(actual.values())==pytest.approx(list(transposed.goal_count_distribution().values()),abs=2e-15,rel=0)
    assert fsum(actual.values())+model.tail_mass==pytest.approx(1,abs=2e-15,rel=0)
    if home==away==1e-20:
        assert model.tail_mass==pytest.approx(2e-20,rel=1e-14,abs=0)
