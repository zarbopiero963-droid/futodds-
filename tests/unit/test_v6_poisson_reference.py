"""Independent NIST PMF oracle at high precision, and targeted mutant checks."""
import math

import mpmath as mp
import numpy as np
import pytest

from futodds.science.distributions import independent_poisson_score_matrix, poisson_pmf


def exact_pmf(rate,k):
    with mp.workdps(90):
        rate=mp.mpf(str(rate))
        return mp.exp(-rate)*rate**int(k)/mp.factorial(int(k)) if k else mp.exp(-rate)


def exact_matrix(home,away,limit):
    with mp.workdps(90):
        m=[[exact_pmf(home,i)*exact_pmf(away,j) for j in range(limit+1)] for i in range(limit+1)]
        total=sum(v for row in m for v in row)
        return np.asarray(m,dtype=float),float(1-total)


@pytest.mark.parametrize("rate", [0.0,1e-8,0.2,2.0,5.9,30.0,100.0])
def test_nist_pmf_independent_reference(rate):
    ks=np.array([0,1,2,3,7,10,20,50,100])
    expected=np.array([float(exact_pmf(rate,k)) for k in ks])
    np.testing.assert_allclose(poisson_pmf(ks,rate),expected,rtol=4e-13,atol=1e-18)
    assert math.isclose(float(poisson_pmf(0,rate)),math.exp(-rate),rel_tol=1e-13)


def check_joint(got,tail,expected,outside):
    np.testing.assert_allclose(got,expected,rtol=4e-13,atol=1e-17)
    assert math.isclose(tail,outside,abs_tol=2e-14)
    assert math.isclose(float(got.sum())+tail,1,abs_tol=2e-14)


def test_joint_properties_for_deterministic_generated_cases():
    rng=np.random.default_rng(20261205)
    for home,away,limit in [(0,0,0),(2,1,0)]+[(float(h),float(a),int(k)) for h,a,k in
            zip(rng.uniform(0,12,24),rng.uniform(0,12,24),rng.integers(1,16,24))]:
        expected,tail=exact_matrix(home,away,limit)
        observed,actual=independent_poisson_score_matrix(home,away,limit,renormalize=False)
        check_joint(observed,actual,expected,tail)
        conditioned,outside=independent_poisson_score_matrix(home,away,limit,renormalize=True)
        assert math.isclose(outside,actual,abs_tol=2e-14)
        np.testing.assert_allclose(conditioned,expected/expected.sum(),rtol=4e-13,atol=1e-17)
        reversed_,_=independent_poisson_score_matrix(away,home,limit,renormalize=False)
        np.testing.assert_allclose(reversed_,observed.T,rtol=4e-13,atol=1e-17)


@pytest.mark.parametrize("mutant",["transpose","omit_tail","scale_mass"])
def test_oracle_rejects_representative_joint_mutants(mutant):
    expected,tail=exact_matrix(2,1,3)
    actual,outside=independent_poisson_score_matrix(2,1,3,renormalize=False)
    if mutant=="transpose":
        actual=actual.T
    elif mutant=="omit_tail":
        outside=0
    else:
        actual=1.01*actual
    with pytest.raises(AssertionError):
        check_joint(actual,outside,expected,tail)
