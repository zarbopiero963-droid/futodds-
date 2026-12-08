"""E08 slots 257–262: offline, independent numerical references."""

import math
from decimal import Decimal, localcontext

import numpy as np
import pytest

from futodds.science.b3_common import ScienceBatch3Error
from futodds.science.batch2_common import ScienceBatch2Error
from futodds.science.market_engines_b3 import portfolio_standard_deviation
from futodds.science.money import (
    correlation_aware_allocation,
    efficient_frontier,
    expected_portfolio_return,
    portfolio_variance,
    sharpe_ratio,
)


def test_frontier_two_assets_closed_form():
    # The two constraints alone determine w=(1-r/2,r/2), regardless of Σ.
    res = efficient_frontier([0, 2], [[2, 1], [1, 3]], n_points=5)
    np.testing.assert_array_equal(res["target_returns"], [0, .5, 1, 1.5, 2])
    np.testing.assert_allclose(res["weights"], [[1, 0], [.75, .25], [.5, .5], [.25, .75], [0, 1]], atol=1e-14)
    np.testing.assert_allclose(res["portfolio_variances"], [2, 27/16, 7/4, 35/16, 3])
    assert res["target_satisfied"].all()
    np.testing.assert_allclose(res["target_residuals"], 0, atol=1e-14)


def test_frontier_extreme_symmetric_grid_and_projection():
    grid = efficient_frontier([-1e308, 1e308], np.eye(2), n_points=3)
    np.testing.assert_array_equal(grid["target_returns"], [-1e308, 0, 1e308])
    projected = efficient_frontier([0, 1, 2], np.eye(3), n_points=5, allow_short=False)
    assert not projected["target_satisfied"][0] and not projected["target_satisfied"][-1]
    assert projected["target_residuals"][0] > 0 and projected["target_residuals"][-1] < 0
    assert "heuristic" in projected["methods"][0]


@pytest.mark.parametrize("returns", [[], [0, math.nan], [1, 1]])
def test_frontier_bad_returns(returns):
    with pytest.raises(ScienceBatch2Error):
        efficient_frontier(returns, np.eye(len(returns)))


def test_portfolio_return_cancels_finite_terms_without_premature_overflow():
    assert expected_portfolio_return([1e308, 1e308, 1], [2, -2, 7]) == 7


def test_portfolio_return_unrepresentable_errors():
    with pytest.raises(ScienceBatch2Error):
        expected_portfolio_return([1e308], [2])


@pytest.mark.parametrize("scale", [1., 1e-300, 1e300])
def test_covariance_rank_one_against_factorized_decimal(scale):
    # Rank-one projection: scale*(w1-w2)^2, not recoding the quadratic loop.
    w1, w2 = .1, .2
    with localcontext() as ctx:
        ctx.prec = 200
        exact = Decimal(scale) * (Decimal(w1) - Decimal(w2)) ** 2
        std = exact.sqrt()
    s = [[scale, -scale], [-scale, scale]]
    assert portfolio_variance([w1,w2], s) == pytest.approx(float(exact), rel=5e-15, abs=0)
    assert portfolio_standard_deviation([w1,w2], s) == pytest.approx(float(std), rel=5e-15, abs=0)


def test_std_avoids_rounding_variance_to_zero_or_overflow():
    assert portfolio_variance([1e-200], [[1]]) == 0
    assert portfolio_standard_deviation([1e-200], [[1]]) == 1e-200
    with pytest.raises(ScienceBatch2Error):
        portfolio_variance([1e200], [[1]])
    assert portfolio_standard_deviation([1e200], [[1]]) == pytest.approx(1e200)


@pytest.mark.parametrize("sigma", [
    [[math.nan,0],[0,1]], [[1e-200,1e-201],[0,1e-200]], [[1e-200,2e-200],[2e-200,1e-200]],
    [[-1e-50,0],[0,1]], [[1,1+1e-11],[1+1e-11,1]],
])
def test_invalid_covariance_rejected(sigma):
    with pytest.raises(ScienceBatch2Error):
        portfolio_variance([1,-1], sigma)
    with pytest.raises(ScienceBatch3Error):
        portfolio_standard_deviation([1,-1], sigma)


def test_std_bad_tolerance_and_zero_covariance():
    with pytest.raises(ScienceBatch3Error):
        portfolio_standard_deviation([1], [[1]], psd_tol=math.nan)
    assert portfolio_standard_deviation([1], [[0]]) == 0


def test_sharpe_extremes_against_decimal():
    with localcontext() as ctx:
        ctx.prec = 1500
        for a,b,v in [(1e308,-1e308,1e308), (1e-300,math.nextafter(1e-300,0),1e-320), (.125,.0625,.5)]:
            assert sharpe_ratio(a,v,risk_free=b) == float((Decimal(a)-Decimal(b))/Decimal(v))
    with pytest.raises(ScienceBatch2Error):
        sharpe_ratio(1e308, 1e-300)


@pytest.mark.parametrize("risk", [5e-324,1.,1e308])
def test_correlation_allocation_cofactor_oracle(risk):
    # For c=1/2 and edges proportional to (4,1), cofactor numerators (7/2,-1) clip to (7/2,0).
    np.testing.assert_array_equal(correlation_aware_allocation([1e308,2.5e307], [[1,.5],[.5,1]], risk_aversion=risk), [1,0])
    # With c=1/4, (2-c,1-2c)=(7/4,1/2), normalized to (7/9,2/9).
    np.testing.assert_allclose(correlation_aware_allocation([2,1], [[1,.25],[.25,1]], risk_aversion=risk), [7/9,2/9])
    np.testing.assert_array_equal(correlation_aware_allocation([5e-324], [[1]], risk_aversion=risk), [1])


@pytest.mark.parametrize("edges,corr", [
    ([1,2],[[1,1],[1,1]]), ([1,2],[[1,.3],[.2,1]]), ([1,2],[[1.5,0],[0,1]]),
    ([1,math.inf],[[1,0],[0,1]]), ([-1,-1],[[1,0],[0,1]]), ([0],[[1]]),
])
def test_correlation_allocation_rejects_bad_inputs(edges,corr):
    with pytest.raises(ScienceBatch2Error):
        correlation_aware_allocation(edges,corr)


def test_exact_correlation_zero_not_promoted_by_roundoff():
    r = np.full((3, 3), 1 / 16)
    np.fill_diagonal(r, 1)
    # Derive e=R(0,-1/4,-3/4) exactly; every output must be nonpositive.
    with pytest.raises(ScienceBatch2Error, match="no positive"):
        correlation_aware_allocation([-1 / 16, -19 / 64, -49 / 64], r)


def test_exact_correlation_tiny_positive_preserved():
    r = np.full((3, 3), 1 / 16)
    np.fill_diagonal(r, 1)
    e = [math.nextafter(-1 / 16, 0), -19 / 64, -49 / 64]
    # The first edge increases; this SPD equicorrelation inverse has
    # positive diagonal and negative off-diagonals, hence only x[0]>0.
    np.testing.assert_array_equal(correlation_aware_allocation(e, r), [1, 0, 0])


def test_large_correlation_no_unresolved_float_sign():
    with pytest.raises(ScienceBatch2Error, match="signs unresolved"):
        correlation_aware_allocation([1] * 16 + [0], np.eye(17))
    np.testing.assert_array_equal(correlation_aware_allocation([1] * 17, np.eye(17)), np.full(17, 1/17))
