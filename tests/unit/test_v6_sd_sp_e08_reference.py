"""Small independent algebraic references for SD03, SP02 and SP04."""
import cmath
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
import math

import numpy as np
import pytest

from futodds.science.b3_common import ScienceBatch3Error
from futodds.science.scientific_discovery import benjamini_hochberg
from futodds.science.stat_physics import linear_system_stability, rolling_outcome_entropy


@pytest.mark.parametrize("order", [[0, 1, 2, 3, 4], [4, 2, 1, 0, 3], [3, 1, 0, 4, 2]])
@pytest.mark.parametrize("q", [.015625, .03125, .0625, 1.])
def test_bh_exact_step_up_shuffle_and_ties(order,q):
    # Independent step-up law: the adjusted value for atom i is the
    # smallest cutoff allowing some weak-larger threshold to cover i.
    p = tuple(F(x) for x in [.015625,.015625,.03125,.125,1.])
    expected=[]
    for i in order:
        expanded=[t*len(p)/sum(x<=t for x in p) for t in set(p) if t>=p[i]]
        expected.append(min(F(1),*expanded))
    r=benjamini_hochberg([float(p[i]) for i in order],q=q)
    np.testing.assert_array_equal(r["p_adjusted"],list(map(float,expected)))
    np.testing.assert_array_equal(r["reject"],[v<=F(q) for v in expected])


def test_bh_compare_before_float_rounding():
    # m=3, tied smallest rank 2: 3 * represented .6 / 2 lies
    # strictly between the two adjacent tested representations around .9.
    at=benjamini_hochberg([.125,.125,.25,.5],q=.25)
    np.testing.assert_array_equal(at["reject"],[True,True,False,False])
    assert at["p_adjusted"][0]==.25
    cut = F(.6)*3/2
    values = [.6,.6,1.]
    for q in [math.nextafter(.9,0),.9]:
        result=benjamini_hochberg(values,q=q)
        assert result["p_adjusted"][0] == float(cut)
        assert result["reject"][0] == (cut<=F(q))
    # Here exact cut lies strictly above its rounded display.
    p=.3
    target=float(F(p)*3)
    assert F(p)*3>F(target)
    result=benjamini_hochberg([p,1,1],q=target)
    assert result["p_adjusted"][0]==target and not result["reject"][0]


@pytest.mark.parametrize("M,expected", [
    ([[.25,-.5],[.5,.25]], [.25+.5j,.25-.5j]),
    ([[0,-1],[1,0]], [1j,-1j]),
    ([[1,10],[0,1]], [1,1]),
    ([[.5,1024],[0,.5]], [.5,.5]),
    ([[.5,2],[-.25,.25]], [(.75+cmath.sqrt(.75**2-4*.625))/2,
                             (.75-cmath.sqrt(.75**2-4*.625))/2]),
    ([[-.5,2],[-.25,-.25]], [(-.75+cmath.sqrt(.75**2-4*.625))/2,
                               (-.75-cmath.sqrt(.75**2-4*.625))/2]),
])
def test_spectral_roots_known_rotation_jordan_polynomial(M,expected):
    radius=max(map(abs,expected)); real=max(complex(x).real for x in expected)
    for discrete in [True,False]:
        r=linear_system_stability(M,discrete=discrete)
        assert r["spectral_radius"]==pytest.approx(radius,abs=2e-15,rel=0)
        assert r["max_real_part"]==pytest.approx(real,abs=2e-15,rel=0)
        np.testing.assert_allclose(np.sort_complex(r["eigenvalues"]),np.sort_complex(expected),rtol=0,atol=2e-15)
        assert r["stable"] is (radius<1 if discrete else real<0)


def test_spectral_exact_complex_unit_boundary():
    x,y,z = .75, .5, .875
    matrix=[[x,-y],[z,x]]
    # The discriminant is negative and det=.75²+.5*.875=1 exactly.
    assert not linear_system_stability(matrix)["stable"]
    matrix[1][0]=math.nextafter(z,0)
    assert linear_system_stability(matrix)["stable"]
    matrix[1][0]=math.nextafter(z,1)
    assert not linear_system_stability(matrix)["stable"]


@pytest.mark.parametrize("pseudo", [0.,.5,1e308])
def test_rolling_entropy_history_only_decimal(pseudo):
    labels=[0,0,1,2,2,1,0,0]
    got=rolling_outcome_entropy(labels,3,window=3,pseudo=pseudo)
    with localcontext() as ctx:
        ctx.prec=340
        a=D(pseudo)
        entropy=lambda c:float(-sum(p*p.ln() for p in (v/sum(c) for v in c) if p))
        # Independent direct historical windows and manual class counts.
        reference=[entropy([D(labels[t-3:t].count(j))+a for j in range(3)])
                   for t in range(3,len(labels))]
    assert np.isnan(got[:3]).all()
    np.testing.assert_allclose(got[3:],reference,rtol=0,atol=2e-15)
    changed=labels.copy(); changed[5:]=[2,2,2]
    np.testing.assert_array_equal(got[:6],rolling_outcome_entropy(changed,3,window=3,pseudo=pseudo)[:6])


@pytest.mark.parametrize("pseudo", [-.001,math.inf,math.nan])
def test_rolling_entropy_rejects_nonphysical_prior(pseudo):
    with pytest.raises(ScienceBatch3Error,match="pseudo"):
        rolling_outcome_entropy([0,1],2,window=1,pseudo=pseudo)


def test_bh_rejects_complex_projection():
    for dtype in [complex,object]:
        with pytest.raises(ScienceBatch3Error,match="real"):
            benjamini_hochberg(np.asarray([.1 + .2j,.05],dtype=dtype))
    with pytest.raises(ScienceBatch3Error,match="real"):
        benjamini_hochberg([.02],q=np.complex128(.05+.1j))


def test_spectral_rejects_complex_projection():
    for dtype in [complex,object]:
        with pytest.raises(ScienceBatch3Error,match="real"):
            linear_system_stability(np.asarray([[.2+1j,0],[0,.3]],dtype=dtype))


def test_rolling_entropy_rejects_complex_or_matrix_labels():
    for dtype in [complex,object]:
        with pytest.raises(ScienceBatch3Error,match="real"):
            rolling_outcome_entropy(np.asarray([0+1j,1],dtype=dtype),2,window=1)
    with pytest.raises(ScienceBatch3Error,match="one-dimensional"):
        rolling_outcome_entropy(np.asarray([[0,1],[1,0]]),2,window=1)
    with pytest.raises(ScienceBatch3Error,match="real"):
        rolling_outcome_entropy([0,1],2,window=1,pseudo=np.complex128(.25+.1j))
