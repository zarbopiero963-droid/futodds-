"""Scoped continuity checks, compiled source mutants and existing QA consumer."""
from pathlib import Path
import math
import sys

import numpy as np
import pytest

from futodds.science import distributions, markets


def scalar(k,rate):
    return math.exp(-rate)*rate**k/math.factorial(k)


def ref_grid(h,a,cap):
    return np.array([[scalar(i,h)*scalar(j,a) for j in range(cap+1)] for i in range(cap+1)])


def ref_signed(k,h,a):
    # At h=2.3/a=0.8 the omitted Poisson mass above 64 is < 1e-60.
    return math.fsum(scalar(j+k,h)*scalar(j,a) for j in range(max(0,-k), min(64,64-k)+1))


def check_one(runtime):
    np.testing.assert_allclose(runtime["poisson_pmf"](np.arange(5), 1.7),
                               [scalar(i,1.7) for i in range(5)],rtol=4e-13,atol=0.0)


def check_two(runtime):
    got,tail=runtime["independent_poisson_score_matrix"](2.3,.8,4,renormalize=False)
    grid=ref_grid(2.3,.8,4)
    np.testing.assert_allclose(got,grid,rtol=4e-13,atol=0.0)
    assert tail==pytest.approx(1.0-math.fsum(grid.flat),abs=2e-15,rel=1e-12)


def check_eight(runtime):
    k=range(-4,5)
    np.testing.assert_allclose(runtime["skellam_pmf"](k,2.3,.8),
                               [ref_signed(d,2.3,.8) for d in k],rtol=2e-10,atol=0.0)


@pytest.mark.fast
@pytest.mark.parametrize("check",[check_one,check_two,check_eight],ids=["ID1","ID2","ID8"])
def test_scoped_positive_oracles(check):
    check(vars(distributions))


@pytest.mark.hard
@pytest.mark.parametrize(("check","old","new"),[
  (check_one,"log_p = -lv[small] +","log_p = lv[small] +"),
  (check_two,"matrix = np.outer(home, away)","matrix = np.outer(away, home)"),
  (check_two,"tail = larger + (1.0 - larger) * smaller","tail = 0.0"),
  (check_eight,"skellam.pmf(kv2, aa2, bb2)","skellam.pmf(-kv2, aa2, bb2)"),
],ids=["ID1-rate-sign","ID2-transpose","ID2-no-tail","ID8-difference-sign"])
def test_compiled_source_mutants_fail_scoped_contract(check,old,new):
    check(vars(distributions))
    path=Path(distributions.__file__)
    raw=path.read_text(encoding="utf-8")
    assert raw.count(old)==1, "mutation locator changed; re-audit candidate"
    isolated={"__name__":"e08_isolated_distribution_mutant","__file__":str(path)}
    exec(compile(raw.replace(old,new,1),str(path),"exec"),isolated)
    with pytest.raises(AssertionError):
        check(isolated)


@pytest.mark.hard
def test_id1_id2_observed_scorematrix_integration_and_mass():
    calls=set()
    bindings=(distributions.poisson_pmf.__code__,distributions.independent_poisson_score_matrix.__code__)
    def trace(frame,event,arg):
        if event=="call" and frame.f_code in bindings:
            calls.add(frame.f_code)
    previous=sys.getprofile()
    try:
        sys.setprofile(trace)
        got=markets.ScoreMatrix.from_lambdas(2.3,.8,model="independent_poisson",max_goals=4,renormalize=False)
    finally:
        sys.setprofile(previous)
    grid=ref_grid(2.3,.8,4)
    assert calls==set(bindings)
    np.testing.assert_allclose(got.matrix,grid,rtol=4e-13,atol=0.0)
    assert got.tail_mass==pytest.approx(1-math.fsum(grid.flat),abs=2e-15)
    assert got.one_x_two()["home"]==pytest.approx(math.fsum(np.tril(grid,-1).flat),abs=2e-15)


@pytest.mark.hard
def test_id1_id2_id8_stress_and_symmetry_numerical_contract():
    n=np.arange(4096)
    p=distributions.poisson_pmf(n,1800.0)
    assert np.isfinite(p).all()
    assert math.fsum(p)==pytest.approx(1,abs=3e-13)
    j,t=distributions.independent_poisson_score_matrix(27.5,31.25,256,renormalize=False)
    swapped,ts=distributions.independent_poisson_score_matrix(31.25,27.5,256,renormalize=False)
    assert j.shape==(257,257)
    np.testing.assert_allclose(j,swapped.T,rtol=1e-14)
    assert math.fsum(j.flat)+t==pytest.approx(1,abs=3e-13)
    assert t==ts
    k=np.arange(-2048,2049)
    forward=distributions.skellam_pmf(k,55.,37.)
    reverse=distributions.skellam_pmf(-k,37.,55.)
    assert np.isfinite(forward).all()
    assert math.fsum(forward)==pytest.approx(1,abs=3e-13)
    np.testing.assert_allclose(forward,reverse,rtol=2e-10,atol=1e-33)
