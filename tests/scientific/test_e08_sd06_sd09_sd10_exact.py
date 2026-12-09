"""Scoped E08 reference and fail-closed tests for SD06, SD09 and SD10."""
import math
from decimal import Decimal, localcontext
from fractions import Fraction

import numpy as np
import pytest

from futodds.science import scientific_discovery as sd


def test_sd06_additive_uniform_inert_dim_oracle():
    # Var(U[0,1])=1/12; one additive term has coefficient 1,
    # one has coefficient 2, and the third coordinate is inert.
    result=sd.sobol_indices(lambda x:x[:,0]+2*x[:,1],[[0,1]]*3,n=30000,seed=605)
    assert result["variance"]==pytest.approx(5/12,abs=0.01)
    for k in ("first_order","total"):
        np.testing.assert_allclose(result[k],[.2,.8,0],atol=.025,rtol=0)
        assert result[k][2]==0


@pytest.mark.parametrize("callback", [lambda x:1., lambda x:x[:,[0]],
    lambda x:np.full(x.shape[0],np.nan),lambda x:x[:-1,0],
    lambda x:x[:,0]+1j])
def test_sd06_reject_finite_shape_contract(callback):
    with pytest.raises(sd.ScienceBatch3Error,match="callback"):
        sd.sobol_indices(callback,[[0,1]],n=10)


def test_sd06_variance_ratios_stable_when_physical_variance_is_subnormal():
    seed,n=605,30000
    rng=np.random.default_rng(seed)
    a,b=rng.random((n,1))[:,0],rng.random((n,1))[:,0]
    unscaled=np.r_[a,b]
    v=float(np.var(unscaled))
    fB=b-unscaled.mean()
    first=float(np.mean(fB*(b-a))/v)
    total=float(np.mean((a-b)**2)/(2*v))
    response=9e-162
    r=sd.sobol_indices(lambda x:response*x[:,0],[[0,1]],n=n,seed=seed)
    assert r["first_order"][0]==pytest.approx(first,rel=2e-14)
    assert r["total"][0]==pytest.approx(total,rel=2e-14)
    with localcontext() as decimal:
        decimal.prec=80
        expected=float(Decimal.from_float(v)*Decimal.from_float(response)**2)
    assert 0<expected<np.finfo(float).tiny and r["variance"]==expected
    with pytest.raises(sd.ScienceBatch3Error,match="bounds must be real"):
        sd.sobol_indices(lambda x:x[:,0],np.array([[0,1+1j]]),n=20)


def test_sd06_callback_guard_on_hybrid_not_only_base():
    calls=0
    def callback(x):
        nonlocal calls
        calls+=1
        return np.full(len(x),np.inf) if calls==3 else x[:,0]
    with pytest.raises(sd.ScienceBatch3Error,match="callback"):
        sd.sobol_indices(callback,[[0,1]],n=10)
    assert calls==3


@pytest.mark.parametrize("bounds,callback,error", [
    ([[-1e308,1e308]], lambda x:x[:,0], "width"),
    ([[0,1]],lambda x:np.sign(x[:,0]-.5)*1e308,"variance"),
    ([[0,1]],lambda x:np.zeros(len(x)),"variance")])
def test_sd06_reject_overflow_or_zero_variance(bounds,callback,error):
    with pytest.raises(sd.ScienceBatch3Error,match=error):
        sd.sobol_indices(callback,bounds,n=50)


def test_sd09_explicit_clean_reference_when_zero_level_omitted():
    X=np.array([[-1.],[0.],[1.]])
    labels=np.array([0,1,1])
    def pred(z):
        p=np.clip(.5+z[:,0]/4,.1,.9)
        return np.c_[1-p,p]
    outcome=sd.robustness_lab(pred,X,labels,noise_levels=(0.8,),n_repeats=1,seed=9)
    ref=-math.fsum(log for log in map(math.log,[.75,.5,.75]))/3
    draws=np.random.default_rng(9).normal(size=X.shape)
    p=pred(X+draws*math.sqrt(Fraction(2,3))*0.8)[np.arange(3),labels]
    noisy=-math.fsum(map(math.log,p))/3
    assert outcome["zero_noise_log_loss"]==pytest.approx(ref)
    assert outcome["log_loss"][0.8]==pytest.approx(noisy)
    assert outcome["degradation"][0.8]==pytest.approx(noisy-ref)


def test_sd09_tiny_simple_scaled_column_keeps_noise():
    tiny=1e-200
    X=np.array([[-tiny],[tiny],[0.]])
    labels=np.array([0,1,1])
    def pred(z):
        p=np.clip(.5+.25*z[:,0]/tiny,.1,.9)
        return np.c_[1-p,p]
    outcome=sd.robustness_lab(pred,X,labels,noise_levels=(0.8,),n_repeats=1,seed=9)
    rng=np.random.default_rng(9)
    Y=X+(.8*tiny*math.sqrt(Fraction(2,3)))*rng.normal(size=X.shape)
    clean=-np.log(pred(X)[np.arange(3),labels]).mean()
    noisy=-np.log(pred(Y)[np.arange(3),labels]).mean()
    assert noisy-clean==pytest.approx(.18866383165,abs=1e-11)
    assert outcome["degradation"][.8]==pytest.approx(noisy-clean,rel=1e-14)
    for Xbad,levels,hint in ((X.astype(complex)+1j,(0.,),"features"),(X,(np.complex128(1j),),"noise")):
        with pytest.raises(sd.ScienceBatch3Error,match=hint):
            sd.robustness_lab(pred,Xbad,labels,noise_levels=levels)


@pytest.mark.parametrize("labels", [[0,2],[0,.5],[0,float("nan")],[[0],[1]]])
def test_sd09_reject_bad_label_support(labels):
    with pytest.raises(sd.ScienceBatch3Error,match="label"):
        sd.robustness_lab(lambda z:np.ones((len(z),2))/2,[[0],[1]],labels)


@pytest.mark.parametrize("noise", [(),(0.,0.),(float("nan"),),(float("inf"),),(-1.,)])
def test_sd09_reject_bad_noise_levels(noise):
    with pytest.raises(sd.ScienceBatch3Error,match="noise levels"):
        sd.robustness_lab(lambda z:np.ones((len(z),2))/2,[[0],[1]],[0,1],noise_levels=noise)


@pytest.mark.parametrize("callback",[
    lambda z:np.ones(len(z)),lambda z:np.full((len(z),2),np.nan),
    lambda z:np.tile([.5+1j,.5-1j],(len(z),1)),
    lambda z:np.tile([1.1,-.1],(len(z),1)),lambda z:np.tile([.7,.7],(len(z),1)),
])
def test_sd09_reject_nonprobability_callbacks(callback):
    with pytest.raises(sd.ScienceBatch3Error,match="probability"):
        sd.robustness_lab(callback,[[0],[1]],[0,1])


def test_sd09_reject_perturbation_overflow_and_support_large_clean_scale():
    p=lambda z:np.ones((len(z),2))/2
    report=sd.robustness_lab(p,[[-1e308],[1e308]],[0,1],noise_levels=(1e-308,))
    assert report["degradation"][1e-308]==0
    with pytest.raises(sd.ScienceBatch3Error,match="perturbation"):
        sd.robustness_lab(p,[[-1],[1]]*32,[0,1]*32,noise_levels=(1e308,))


def test_sd10_hand_pooled_pearson_and_df2_survival():
    report=sd.score_distribution_gof([55,35,3,7,0,0],[.5,.4,.04,.03,.03,0])
    # Sparse positive cells combine into one (O,E)=(10,10).
    statistic=25/50+25/40
    assert report==pytest.approx({"chi2":statistic,"df":2,"cells":3,"p_value":math.exp(-statistic/2)})


@pytest.mark.parametrize("observed,probabilities,kwargs,error",[
    ([49,50,1],[.5,.5,0],{},"structurally impossible"),
    ([45,47,5,3],[.49,.48,.02,.01],{},"pooled expected"),
    ([50,50],[.5,.5],{"min_expected":1},"threshold of five"),
    ([25.5,24.5],[.5,.5],{},"counts"),
    ([50,50],[.5,.5],{"n_fitted_params":.5},"integer"),
    ([2**52,2**52+1],[.5,.5],{},"total"),
    (np.array([50,50+1j]),[.5,.5],{},"must be real"),
])
def test_sd10_fails_closed_outside_asymptotic_support(observed,probabilities,kwargs,error):
    with pytest.raises(sd.ScienceBatch3Error,match=error):
        sd.score_distribution_gof(observed,probabilities,**kwargs)

@pytest.mark.parametrize("kwargs",[{"n":np.complex128(10+0j)},{"seed":np.complex128(0+0j)}])
def test_sd06_reject_complex_scalar_controls(kwargs):
    with pytest.raises(sd.ScienceBatch3Error,match="real scalars"):
        sd.sobol_indices(lambda x:x[:,0],[[0,1]],**({"n":10}|kwargs))


@pytest.mark.parametrize("kwargs",[{"n_repeats":np.complex128(1+0j)},{"seed":np.complex128(0+0j)}])
def test_sd09_reject_complex_scalar_controls(kwargs):
    with pytest.raises(sd.ScienceBatch3Error,match="real scalars"):
        sd.robustness_lab(lambda z:np.ones((len(z),2))/2,[[0],[1]],[0,1],**kwargs)


@pytest.mark.parametrize("kwargs",[{"min_expected":np.complex128(5+3j)},
                                    {"n_fitted_params":np.complex128(0+0j)}])
def test_sd10_reject_complex_scalar_controls(kwargs):
    with pytest.raises(sd.ScienceBatch3Error,match="real scalars"):
        sd.score_distribution_gof([50,50],[.5,.5],**kwargs)
