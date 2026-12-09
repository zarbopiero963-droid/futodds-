"""ID21/ID22 finite score-grid routes; no production/forecast claim."""
from decimal import Decimal as D, localcontext
from math import fsum

import pytest

from futodds.science.markets import ScoreMatrix, MarketError


def oracle(home,away,limit,conditional):
    with localcontext() as ctx:
        ctx.prec=120
        def masses(rate):
            r=D(str(rate))
            p=[(-r).exp()]
            for i in range(1,limit+1): p.append(p[-1]*r/i)
            return p
        H,A=masses(home),masses(away)
        raw={(h,a):p*q for h,p in enumerate(H) for a,q in enumerate(A)}
        denom=sum(raw.values())
        if conditional:
            return {k:v/denom for k,v in raw.items()},D(0)
        return raw,D(1)-denom


def model(home,away,limit,conditional):
    return ScoreMatrix.from_lambdas(home,away,model="independent_poisson",max_goals=limit,renormalize=conditional)


@pytest.mark.fast
@pytest.mark.parametrize("conditional",[False,True])
def test_id21_factory_routes_signed_difference_with_zeros(conditional):
    cap=4
    for home,away in ((.7,1.9),(0,1.9)):
        expect,other=oracle(home,away,cap,conditional)
        m=model(home,away,cap,conditional)
        got=m.goal_difference_distribution()
        assert list(got)==list(range(-cap,cap+1))
        want=[float(sum(v for (i,j),v in expect.items() if i-j==k)) for k in got]
        assert list(got.values())==pytest.approx(want,abs=2e-15,rel=0)
        assert fsum(got.values())+float(other)==pytest.approx(1,abs=2e-15,rel=0)
        assert got[-1]>got[1]


@pytest.mark.hard
@pytest.mark.parametrize("home,away,cap",[(0,0,0),(.02,17,5),(21,3,7),(1e-20,1e-20,0),(0,1.9,3)])
def test_id21_transpose_raw_support_and_tail(home,away,cap):
    fw=model(home,away,cap,False)
    tw=model(away,home,cap,False)
    got=fw.goal_difference_distribution()
    want,other=oracle(home,away,cap,False)
    assert list(got)==list(range(-cap,cap+1))
    assert list(got.values())==pytest.approx([float(sum(v for (i,j),v in want.items() if i-j==k))
                                             for k in got],abs=2e-15,rel=0)
    assert list(got.values())==pytest.approx(list(reversed(tw.goal_difference_distribution().values())),abs=2e-15,rel=0)
    assert fsum(got.values())+float(other)==pytest.approx(1,abs=2e-15,rel=0)


@pytest.mark.fast
@pytest.mark.parametrize("conditional",[False,True])
def test_id22_factory_bulk_order_and_native_point(conditional):
    cap=3
    expected,other=oracle(.7,1.9,cap,conditional)
    m=model(.7,1.9,cap,conditional)
    got=m.correct_score()
    assert list(got)==[f"{i}-{j}" for i,j in expected]+["other"]
    assert got["other"]==pytest.approx(float(other),abs=2e-15,rel=0)
    assert got["0-1"]>got["1-0"]
    for i,j in expected:
        p=m.correct_score(i,j)
        assert p["in_grid"] is True
        assert p["probability"]==got[f"{i}-{j}"]
        assert p["probability"]==pytest.approx(float(expected[i,j]),abs=2e-15,rel=0)


@pytest.mark.hard
@pytest.mark.parametrize("home,away,cap",[(0,0,0),(.02,17,5),(1e-20,1e-20,0),(0,1.9,3)])
def test_id22_raw_tail_and_outside_grid_point_placeholder(home,away,cap):
    want,other=oracle(home,away,cap,False)
    m=model(home,away,cap,False)
    got=m.correct_score()
    assert m.correct_score(cap+1,0)=={"probability":0.0,"in_grid":False}
    assert got["other"]==pytest.approx(float(other),rel=2e-14,abs=0)
    assert fsum(got.values())==pytest.approx(1,abs=2e-15,rel=0)
    for i,j in want:
        assert got[f"{i}-{j}"]==pytest.approx(float(want[i,j]),abs=2e-15,rel=0)
    with pytest.raises(MarketError): m.correct_score(True,0)
    with pytest.raises(MarketError): m.correct_score(0)
