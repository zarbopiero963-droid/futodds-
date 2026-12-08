"""E08: algebraic small-matrix references; no accounts or orders."""
from fractions import Fraction as F

import numpy as np
import pytest

from futodds.science.money import markowitz_portfolio, minimum_variance_portfolio


@pytest.mark.parametrize("scale", [1., 1e-180, 1e180])
def test_markowitz_complete_square_oracle(scale):
    # With r=1, the constraints give w0=w2=x, w1=1-2x.
    # Variance / scale = 2x²+2(1-2x)²; its derivative is 20x-8.
    r=markowitz_portfolio([0,1,2],np.diag([1.,2.,1.])*scale,target_return=1.)
    np.testing.assert_allclose(r["weights"],[float(F(2,5)),float(F(1,5)),float(F(2,5))],rtol=0,atol=2e-14)
    assert r["variance"]/scale==pytest.approx(.4,abs=2e-14)
    assert r["target_satisfied"] is True


@pytest.mark.parametrize("scale", [1.,1e-180,1e180])
def test_minimum_variance_scalar_derivative_oracle(scale):
    # V(x)=x²+4(1-x)², stationary at 4/5.
    r=minimum_variance_portfolio(np.diag([1.,4.])*scale)
    np.testing.assert_allclose(r["weights"],[.8,.2],rtol=0,atol=2e-14)
    assert r["variance"]/scale==pytest.approx(.8,abs=2e-14)


@pytest.mark.parametrize("matrix",[
    [[1.,1.], [0.,1.]], [[1.,2.],[2.,1.]], [[1.,1.],[1.,1.]],
    [[np.nan,0.],[0.,1.]], [[np.inf,0.],[0.,1.]], [[1e-14,0.],[0.,1.]],
])
def test_invalid_or_unqualified_covariance_rejected(matrix):
    with pytest.raises(ValueError):
        markowitz_portfolio([0.,1.],matrix,target_return=.5)
    with pytest.raises(ValueError):
        minimum_variance_portfolio(matrix)


def test_long_only_projection_reports_actual_missed_target():
    o=markowitz_portfolio([0.,1.,2.],np.eye(3),target_return=1.9,allow_short=False)
    assert o["method"]=="long_only_projection_heuristic"
    assert o["expected_return"]==pytest.approx(float(F(114,67)),abs=2e-14)
    assert o["target_residual"]==pytest.approx(float(F(114,67)-F(19,10)),abs=2e-14)
    assert o["target_satisfied"] is False


def test_minimum_variance_projection_remains_labelled_heuristic():
    # Unconstrained stationary point is (5/4,-1/4).
    mat=[[1.,1.5],[1.5,4.]]
    np.testing.assert_allclose(minimum_variance_portfolio(mat)["weights"],[1.25,-.25],atol=2e-14)
    q=minimum_variance_portfolio(mat,allow_short=False)
    np.testing.assert_array_equal(q['weights'],[1.,0.])
    assert q["method"]=="long_only_projection_heuristic"


@pytest.mark.parametrize("mu,target",[([1.,1.],1.),([0.,np.nan],.5),([0.,1.],float('inf'))])
def test_bad_target_contract(mu,target):
    with pytest.raises(ValueError):
        markowitz_portfolio(mu,np.eye(2),target_return=target)


def test_long_only_nearly_equal_returns_do_not_mask_infeasible_target():
    r=markowitz_portfolio([1.,1.+1e-12],np.eye(2),target_return=1.+2e-12,allow_short=False)
    assert r["expected_return"]==1.+1e-12
    assert r["target_residual"]<0
    assert r["target_satisfied"] is False
