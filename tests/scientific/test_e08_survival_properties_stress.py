"""Scoped deterministic properties and bounded vectors; no real-data proof."""
from decimal import Decimal, localcontext
import math
from pathlib import Path
import runpy

import numpy as np
import pytest
from futodds.science import survival


def test_slot_74_exponential_memoryless_and_time_unit_change():
    u=np.array([.125,.25,.5,1.,2.,3.,5.])
    v=np.array([3.,2.,1.,.5,.25,.125,.25])
    rate=.375
    exp=survival.exponential_hazard_model
    left,right=exp(u,rate),exp(v,rate)
    both=exp(u+v,rate)
    np.testing.assert_allclose(both["survival"],left["survival"]*right["survival"],rtol=2e-15,atol=0)
    # This property also checks the event-side recurrence instead of computing 1-S.
    np.testing.assert_allclose(both["cdf"],left["cdf"]+left["survival"]*right["cdf"],rtol=2e-15,atol=0)
    convert=exp(u*3600,rate/3600)
    np.testing.assert_allclose(convert["pdf"]*3600,left["pdf"],rtol=4e-15,atol=0)


def test_slot_75_weibull_hazard_power_and_time_unit_change():
    t=np.array([.25,.5,1.,2.,4.,8.,12.])
    shape,scale=1.75,3.
    wb=survival.weibull_hazard_model
    f=wb(t,shape=shape,scale=scale)
    doubled=wb(2*t,shape=shape,scale=scale)
    np.testing.assert_allclose(doubled["hazard"],2**(shape-1)*f["hazard"],rtol=4e-15,atol=0)
    np.testing.assert_allclose(doubled["cumulative_hazard"],2**shape*f["cumulative_hazard"],rtol=4e-15,atol=0)
    converted=wb(t*60,shape=shape,scale=scale*60)
    np.testing.assert_allclose(converted["cdf"],f["cdf"],rtol=4e-15,atol=0)
    np.testing.assert_allclose(converted["pdf"]*60,f["pdf"],rtol=1e-14,atol=0)


def test_slot_77_causes_permutation_and_split_merge():
    risk=survival.competing_risks_cif
    t=[0.,.001,.25,.75,1.5,4.]
    base=risk(t,[.25,.125,.75,0.])
    perm=(2,0,3,1)
    reordered=risk(t,np.array([.25,.125,.75,0.])[list(perm)])
    np.testing.assert_allclose(reordered["cif"],base["cif"][list(perm)],rtol=4e-15,atol=0)
    merged=risk(t,[.25,.875,0.])
    np.testing.assert_allclose(merged["cif"][1],base["cif"][1]+base["cif"][2],rtol=4e-15,atol=0)
    np.testing.assert_allclose(merged["cif"][0],base["cif"][0],rtol=4e-15,atol=0)
    np.testing.assert_allclose(base["cif"].sum(axis=0),base["event_cdf"],rtol=4e-15,atol=0)
    np.testing.assert_array_equal(base["cif"][3],0.)


def _assert_bounded_sequence(cd,s):
    assert np.isfinite(cd).all() and np.isfinite(s).all()
    assert np.all((0 <= cd)&(cd <= 1)) and np.all((0 <= s)&(s <= 1))
    assert np.all(np.diff(cd)>=0) and np.all(np.diff(s)<=0)
    np.testing.assert_allclose(cd+s,1.,rtol=0,atol=4e-16)


def test_slot_74_bounded_vector_hazard_stress():
    age=np.geomspace(2.**-60,450,32768)
    ordinary=survival.exponential_hazard_model(age,1.)
    _assert_bounded_sequence(ordinary["cdf"],ordinary["survival"])
    wide=survival.exponential_hazard_model(np.ldexp(age,500),2.**-500)
    np.testing.assert_array_equal(ordinary["cdf"],wide["cdf"])


def test_slot_75_bounded_vector_hazard_stress():
    age=np.geomspace(2.**-60,64,32768)
    g=survival.weibull_hazard_model(age,shape=2.,scale=1.)
    _assert_bounded_sequence(g["cdf"],g["survival"])
    wide=survival.weibull_hazard_model(np.ldexp(age,500),shape=2.,scale=2.**500)
    np.testing.assert_array_equal(wide["cdf"],g["cdf"])
    assert np.isfinite(wide["pdf"]).all()


def test_slot_77_bounded_vector_and_cause_stress():
    age=np.geomspace(2.**-60,128,8192)
    rates=2.**np.arange(-16.,16.) # 32 causes, with finite dyadic share.
    out=survival.competing_risks_cif(age,rates)
    _assert_bounded_sequence(out["event_cdf"],out["survival"])
    cif=out["cif"]
    assert cif.shape==(32,8192) and np.isfinite(cif).all() and (cif>=0).all()
    assert np.all(np.diff(cif,axis=1)>=0)
    np.testing.assert_allclose(cif.sum(axis=0),out["event_cdf"],rtol=4e-15,atol=0)


@pytest.mark.hard
def test_e08_survival_targeted_mutants_rejected(capsys):
    root = Path(__file__).resolve().parents[2]
    runner = runpy.run_path(str(root / "scripts/verify_e08_survival_property_mutants.py"))
    assert runner["main"]() == 0
    assert capsys.readouterr().out.splitlines() == [
        "E08_PROPERTY_MUTANT_KILLED_74",
        "E08_PROPERTY_MUTANT_KILLED_75",
        "E08_PROPERTY_MUTANT_KILLED_76",
        "E08_PROPERTY_MUTANT_KILLED_77",
    ]


def test_slot_76_weibull_factorial_mean_when_gamma_overflows():
    # 1/k is dyadic-exact here. Gamma(1+n) = n! gives an independent
    # large-integer reference: never evaluate production lgamma or exp.
    for inverse_shape, scale in ((16, 2.0**-1073), (256, 2.0**-1000),
                                 (256, 2.0**-990), (512, 2.0**-1000)):
        with localcontext() as ctx:
            ctx.prec = 100
            expected = float(Decimal.from_float(scale) * math.factorial(inverse_shape))
        out = survival.survival_analysis([1.0], family="weibull",
                                         shape=1.0/inverse_shape, scale=scale)
        actual = out["mean_lifetime"]
        assert actual > 0
        assert math.isclose(actual, expected, rel_tol=1.0e-12, abs_tol=0.0)


def test_slot_76_weibull_median_quantile_invariant_across_scales():
    # Solve S(t)=1/2 independently in Decimal via the integer power of ln 2.
    for inverse_shape, scale in ((1, 2.0**500), (2, 1.0), (16, 2.0**-400),
                                 (256, 2.0**-500)):
        with localcontext() as ctx:
            ctx.prec = 100
            median = float(Decimal.from_float(scale) * Decimal(2).ln() ** inverse_shape)
        out = survival.survival_analysis([median], family="weibull",
                                         shape=1.0/inverse_shape, scale=scale)
        assert math.isclose(out["median_lifetime"], median, rel_tol=1.0e-12, abs_tol=0.0)
        np.testing.assert_allclose(out["curves"]["survival"], [0.5], rtol=2e-14, atol=0)
