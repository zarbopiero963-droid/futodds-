"""E08 targeted independent oracles: Dixon-Coles/BiPoi tails and ID25."""
from decimal import Decimal as D, localcontext
import math
import random
import unittest

import numpy as np
from futodds.science import distributions as d


def tail_dc(h,a,rho,n):
    with localcontext() as ctx:
        ctx.prec=450
        h,a,r=map(D.from_float,map(float,(h,a,rho)))
        total=D(0)
        for i in range(n+1):
            for j in range(n+1):
                tau={(0,0):1-h*a*r,(0,1):1+h*r,(1,0):1+a*r,(1,1):1-r}.get((i,j),1)
                total+=tau*(h**i if i else 1)*(a**j if j else 1)/math.factorial(i)/math.factorial(j)
        return float(1-total*(-(h+a)).exp())


def tail_biv(l1,l2,l3,n):
    with localcontext() as ctx:
        ctx.prec=450
        a,b,c=map(D.from_float,map(float,(l1,l2,l3)))
        weights=lambda x:[(x**i if i else D(1))/math.factorial(i) for i in range(n+1)]
        x,y,z=map(weights,(a,b,c))
        total=sum(x[i-k]*y[j-k]*z[k] for i in range(n+1) for j in range(n+1) for k in range(min(i,j)+1))
        return float(1-total*(-(a+b+c)).exp())


def team_oracle(mu,alpha,n):
    with localcontext() as ctx:
        ctx.prec=650
        m,b=map(D.from_float,map(float,(mu,alpha)))
        if not b:
            raw=[(m**k if k else D(1))/math.factorial(k) for k in range(n+1)]
        else:
            shape=1/b
            p=b*m/(1+b*m)
            raw=[math.prod(shape+j for j in range(k))*(p**k if k else D(1))/math.factorial(k)
                 for k in range(n+1)]
        norm=sum(raw)
        return np.array([float(w/norm) for w in raw])


class DirectTailTests(unittest.TestCase):
    def assert_tail(self,a,b):
        if b<math.ulp(1.0)*float.fromhex("0x1.0000000000000p-970"):
            self.assertEqual(a,b)
        else:
            self.assertTrue(math.isclose(a,b,abs_tol=0,rel_tol=3e-13),(a,b))

    def test_dixon_coles_window_uses_correct_tail_for_tiny_and_normal_rates(self):
        for h,a,rho,n in [(1e-30,.75e-30,-.3,1),(1e-160,0.,.6,1),(1e-170,0.,.1,1),
                          (1e-22,5e-25,.5,0),(.1,.23,-.8,0),(.1,.23,.7,0),(2.,1.4,-.17,4)]:
            with self.subTest(h=h,a=a,rho=rho,n=n):
                expected=tail_dc(h,a,rho,n)
                for norm in (False,True):
                    matrix,tail=d.dixon_coles_score_matrix(h,a,rho,n,renormalize=norm)
                    self.assert_tail(tail,expected)
                    self.assertAlmostEqual(matrix.sum()+(0 if norm else tail),1,places=13)

    def test_shared_rate_has_its_own_omitted_mass_and_subnormal_support(self):
        for a,b,c,n in [(0.,0.,1e-32,3),(1e-30,2e-30,3e-30,1),
                         (1e-160,0.,1e-160,1),(1e-170,1e-170,1e-170,1),
                         (2e-150,1e-150,0.,1),(.2,1.3,1e-9,6),(0.,0.,0.,2)]:
            with self.subTest(a=a,b=b,c=c,n=n):
                expected=tail_biv(a,b,c,n)
                for norm in (False,True):
                    matrix,tail=d.bivariate_poisson_score_matrix(a,b,c,n,renormalize=norm)
                    self.assert_tail(tail,expected)
                    self.assertAlmostEqual(matrix.sum()+(0 if norm else tail),1,places=13)

    def test_seeded_direct_oracles_over_distinct_scales(self):
        rng=random.Random(437)
        for n in range(1,5):
            for _ in range(5):
                h=10**rng.uniform(-20,.4)
                a=10**rng.uniform(-20,.4)
                common=10**rng.uniform(-20,.4)
                self.assert_tail(d.dixon_coles_score_matrix(h,a,0,n)[1],tail_dc(h,a,0,n))
                self.assert_tail(d.bivariate_poisson_score_matrix(h,a,common,n)[1],tail_biv(h,a,common,n))


class ConditionalSupportTests(unittest.TestCase):
    def test_poisson_and_nb_even_when_every_raw_atom_underflows(self):
        cases=[(1e3,0.,8),(1e308,0.,3),(1e20,.01,8),(1e308,.02,10),(1e308,.2,0),(1e308,1e-50,3)]
        for mu,alpha,n in cases:
            model="poisson" if not alpha else "negbin"
            with self.subTest(mu=mu,alpha=alpha,n=n):
                actual=d.team_goal_pmf(mu,model=model,alpha=alpha,max_goals=n)
                expect=team_oracle(mu,alpha,n)
                self.assertTrue(np.all(np.isfinite(actual)))
                np.testing.assert_allclose(actual,expect,atol=0,rtol=3e-14)
                self.assertAlmostEqual(actual.sum(),1,places=14)

    def test_ordinary_existing_raw_normalization_is_bit_identical(self):
        for model in ("poisson","negbin","gamma_poisson"):
            ks=np.arange(11)
            raw=d.poisson_pmf(ks,1.75) if model=="poisson" else d.negative_binomial_pmf(ks,1.75,.4)
            np.testing.assert_array_equal(d.team_goal_pmf(1.75,model=model,alpha=.4),raw/raw.sum())
        for mu,alpha,n in ((1.0,0.2,True),(-1.,0.4,6),(1.,-1.,6),(1.,float("nan"),6)):
            with self.assertRaises(d.DistributionError):
                d.team_goal_pmf(mu,model="negbin",alpha=alpha,max_goals=n)

    def test_large_seeded_support_against_formula(self):
        rng=random.Random(511)
        for _ in range(20):
            mu=10**rng.uniform(3.1,307)
            alpha=10**rng.uniform(-4,-2)
            cap=rng.randrange(1,9)
            got=d.team_goal_pmf(mu,model="negbin",alpha=alpha,max_goals=cap)
            expected=team_oracle(mu,alpha,cap)
            np.testing.assert_allclose(got,expected,rtol=3e-13,atol=0)
