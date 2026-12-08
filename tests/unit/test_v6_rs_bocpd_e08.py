"""Independent finite R/S and rational change-history references, offline only."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from itertools import accumulate
import math

import numpy as np
import pytest

from futodds.science.b3_common import ScienceBatch3Error
from futodds.science.stat_physics import bocpd_poisson, hurst_rescaled_range


@pytest.mark.parametrize("factor,offset", [(1.,0.),(1e-300,0.),(1.,2**48), (1e308,0.)])
def test_rs_pairwise_exact_window_oracle(factor, offset):
    x=[1,0,1,-1,1,-1,0,1,-1,0,0,1,1,-1,-1,-1]
    expected=[]
    with localcontext() as ctx:
        ctx.prec=70
        for n in (4,8):
            values=[]
            for start in range(0,len(x),n):
                seg=x[start:start+n]
                # Alternative denominator: n*s = sqrt(sum_{j<k}(xj-xk)^2).
                sq=sum((a-b)**2 for j,a in enumerate(seg) for b in seg[:j])
                prefix=list(accumulate(seg))
                q=[n*s-j*prefix[-1] for j,s in enumerate(prefix,1)]
                if sq:
                    values.append(D(max(q)-min(q))/D(sq).sqrt())
            expected.append(sum(values)/len(values))
        slope=(expected[1]/expected[0]).ln()/D(2).ln()
    observed=hurst_rescaled_range(np.asarray(x)*factor+offset,min_window=4)
    np.testing.assert_array_equal(observed["window_sizes"],[4,8])
    np.testing.assert_allclose(observed["rs"],[float(r) for r in expected],rtol=0,atol=2e-15)
    assert observed["hurst"] == pytest.approx(float(slope),rel=0,abs=2e-15)


@pytest.mark.parametrize("window",[True,0,1,2.5,math.inf,1000000000])
def test_rs_invalid_integer_window(window):
    with pytest.raises(ScienceBatch3Error):
        hurst_rescaled_range(list(range(32)),min_window=window)


def test_rs_constant_blocks_and_bounded_vector():
    for values in ([3.]*32, np.ones((4,8)), np.zeros(131073), [1+1j]*32):
        with pytest.raises(ScienceBatch3Error):
            hurst_rescaled_range(values,min_window=4)
    # The size-4 scale has only constant blocks; discard that scale without
    # inventing a zero R/S value, but keep the nondegenerate size-8/16 scales.
    rows=hurst_rescaled_range(np.repeat([0,1,1,0,1,0,0,1],4),min_window=4)
    np.testing.assert_array_equal(rows["window_sizes"],[8,16])
    assert np.all(rows["rs"]>0)


def enumerate_histories(xs,h,a0,b0):
    # Enumerate each history separately rather than collapsing in log
    # run-length state. For integer shape use exact combinatorial NegBin.
    paths=[(0,a0,b0,F(1))]; results=[[F(1)]]
    for k in xs:
        step=[]
        for run,a,b,w in paths:
            predictive=math.comb(k+a-1,k)*(b/(1+b))**a*(1/(1+b))**k
            post=w*predictive
            step.append((0,a0,b0,post*h))
            step.append((run+1,a+k,b+1,post*(1-h)))
        total=sum(w for _,_,_,w in step)
        vals=[F(0)]*(len(results)+1)
        for run,a,b,w in step:
            vals[run]+=w/total
        results.append(vals)
        paths=step
    return results


@pytest.mark.parametrize("xs,h,a,b",[
    ([0,1,4,0,2],F(1,8),2,F(3,2)),
    ([1,0,5,0],F(3,4),1,F(1,2)),
    ([1200,0,1200],F(1,4),1,F(1)),
])
def test_bocpd_exact_path_enumeration(xs,h,a,b):
    expected=enumerate_histories(xs,h,a,b)
    out=bocpd_poisson(xs,hazard=float(h),a0=a,b0=float(b))
    for i,vals in enumerate(expected):
        np.testing.assert_allclose(out["run_length_posterior"][i,:i+1],
                                   [float(v) for v in vals],atol=2e-12,rtol=5e-12)
        assert np.all(out["run_length_posterior"][i,i+1:] == 0)
    np.testing.assert_array_equal(out["p_changepoint"],[float(h)]*len(xs))


def test_bocpd_prefix_invariance_and_high_count_bound():
    base=[0,1,2,1,0]
    q=bocpd_poisson(base,hazard=.13)["run_length_posterior"]
    for tail in ([1000000,200000,1000000],[0,0,0]):
        wide=bocpd_poisson(base+tail,hazard=.13)["run_length_posterior"]
        np.testing.assert_array_equal(wide[:len(q),:len(q)],q)
        assert np.isfinite(wide).all()
        np.testing.assert_allclose(wide.sum(axis=1),1.,rtol=0,atol=2e-15)


@pytest.mark.parametrize("x,kw",[([1000001],{}),([2**80],{}),([[1,2]],{}),([1]*2049,{}),
                                 ([1],{"a0":1e7}),([1],{"b0":1e7}),([1],{"hazard":math.nan}),
                                 ([1,True],{}),(["1"],{})])
def test_bocpd_unqualified_numerical_inputs_fail(x,kw):
    with pytest.raises(ScienceBatch3Error):
        bocpd_poisson(x,**kw)
