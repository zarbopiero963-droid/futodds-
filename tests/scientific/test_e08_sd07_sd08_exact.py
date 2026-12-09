"""E08 references for SD07 Normal EI and SD08 local Poisson Fisher."""
import math
from decimal import Decimal, localcontext

import numpy as np
import pytest
from scipy.integrate import quad

from futodds.science import scientific_discovery as sd


def test_sd07_exact_hinge_and_boundary_finiteness():
    np.testing.assert_array_equal(sd.expected_improvement([0,2,3], [0,0,0], 3, xi=1),
                                  [2,0,0])
    for best,xi in ((float("inf"),0), (1,float("nan")), ([1],0), (1,[0])):
        with pytest.raises(sd.ScienceBatch3Error, match="finite scalars"):
            sd.expected_improvement([1],[1],best,xi=xi)
    with pytest.raises(sd.ScienceBatch3Error, match="margin not representable"):
        sd.expected_improvement([-1e308],[1],1e308)


@pytest.mark.parametrize("mu,sigma,best,xi", [(0.2,0.3,0.4,0.0),(1.0,0.5,0.2,0.01),
                                             (-0.3,2.0,0.0,0.1),(8.,1.,0.,0.),
                                             (14.,1.,0.,0.),(4e301,1e300,0.,0.)])
def test_sd07_independent_normal_quadrature_including_scaled_tail(mu,sigma,best,xi):
    # Transform the payoff integral directly, rather than evaluating a CDF/PDF
    # difference. Combine exp(-z*z/2) with scale in the final exponent.
    z=((best-mu)-xi)/sigma
    if z<0:
        area=quad(lambda u:u*math.exp(z*u-u*u/2),0,np.inf,epsabs=1e-14)[0]
        ref=math.exp(math.log(sigma)-z*z/2-math.log(2*math.pi)/2+math.log(area))
    else:
        area=quad(lambda x:(z-x)*math.exp(-x*x/2),-np.inf,z,epsabs=1e-12)[0]
        ref=sigma*area/math.sqrt(2*math.pi)
    actual=sd.expected_improvement([mu],[sigma],best,xi=xi)[0]
    assert actual>0
    assert actual==pytest.approx(ref,rel=4e-11,abs=0)


def test_sd07_exact_affine_cancellation_before_hinge_and_standardization():
    assert sd.expected_improvement([-1.],[0.],1e16,xi=1e16)[0]==1.
    expected=quad(lambda u:u*math.exp(-0.5*(u+1)**2)/math.sqrt(2*math.pi),0,np.inf,epsabs=1e-14)[0]
    assert sd.expected_improvement([1.],[1.],1e16,xi=1e16)[0]==pytest.approx(expected,rel=1e-14)
    # best − mu overflows in the naive sequential order, but the
    # represented final affine expression has a finite value.
    assert sd.expected_improvement([-1e308],[0.],1e308,xi=1e308)[0]==1e308


def test_sd08_hessian_rank_se_and_collinear():
    X=np.array([[1.,-2.,1.],[1,1,-1],[1,2,2],[1,0,1],[1,-.5,-1.]])
    beta=np.array([.1,.2,-.3])
    y=np.array([1.,2.,1.,4.,0.])
    def nll(b):
        return math.fsum(math.exp(float(x@b))-float(q*(x@b)) for x,q in zip(X,y))
    h=2e-4
    eye=h*np.eye(3)
    H=np.array([[(nll(beta+u+v)-nll(beta+u-v)-nll(beta-u+v)+nll(beta-u-v))/(4*h*h)
                 for v in eye] for u in eye])
    report=sd.poisson_glm_identifiability(X,beta)
    assert report["rank"]==3 and report["identifiable"]
    np.testing.assert_allclose(report["fisher_information"],H,atol=2e-6,rtol=1e-6)
    np.testing.assert_allclose(report["se"],np.sqrt(np.diag(np.linalg.solve(H,np.eye(3)))),rtol=1e-6)
    assert report["condition_number"]==pytest.approx(np.linalg.cond(H),rel=1e-6)
    v=np.array([1.,2.,3.])
    singular=sd.poisson_glm_identifiability(np.c_[v,2*v],[0,0])
    assert singular["rank"]==1 and not singular["identifiable"]
    assert np.isinf(singular["condition_number"]) and np.isnan(singular["se"]).all()
    np.testing.assert_array_equal(singular["fisher_information"],[[14,28],[28,56]])


@pytest.mark.parametrize("D,b,error", [([[1e308]],[2.],"predictor"),
    ([[1.]],[1000.],"information not representable"),([[1.]],[-1000.],"underflow"),
    ([[1e200]],[0.],"information not representable"),([[1e-200]],[0.],"underflow")])
def test_sd08_fails_closed_outside_representable_audit(D,b,error):
    with pytest.raises(sd.ScienceBatch3Error,match=error):
        sd.poisson_glm_identifiability(D,b)


def test_sd08_small_but_representable_information_has_finite_se():
    small=sd.poisson_glm_identifiability([[1]],[-735])
    assert small["rank"]==1 and small["identifiable"]
    assert small["se"][0]==pytest.approx(1/math.sqrt(small["fisher_information"][0,0]),rel=1e-14)

@pytest.mark.parametrize("design,beta",[(2.**500,-745./2.**500), (2.**500,-746./2.**500),
                                       (2.**-500,745./2.**-500), (1e154,-745./1e154)])
def test_sd08_decimal_weighted_information_without_rounding_raw_mean(design,beta):
    report=sd.poisson_glm_identifiability([[design]],[beta])
    with localcontext() as ctx:
        ctx.prec=80
        expected=Decimal.from_float(design * beta).exp()*Decimal.from_float(design)**2
        expected_se=1/expected.sqrt()
    assert report["rank"]==1 and report["identifiable"]
    assert report["fisher_information"][0,0]==pytest.approx(float(expected),rel=4e-15)
    assert report["se"][0]==pytest.approx(float(expected_se),rel=4e-15)
