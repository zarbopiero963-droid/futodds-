"""Independent fixed-basis solver and scalar tree evaluator; synthetic only."""
from fractions import Fraction as F
from itertools import combinations
import math
import unittest
from unittest.mock import patch

import numpy as np
from futodds.science import scientific_discovery as sd
from futodds.science.b3_common import ScienceBatch3Error


def _basis(x):
    return {"x": x, "x^2": x*x, "x^3": x*x*x, "sqrt(x)": math.sqrt(abs(x)),
            "log(1+|x|)": math.log1p(abs(x)), "exp(x)": math.exp(max(-50, min(50, x))),
            "sin(x)": math.sin(x), "1/(1+x^2)": 1/(1+x*x)}


def _exact_regress(rows, outcomes):
    # Independent Gaussian elimination on rational normal equations for
    # these small, well-conditioned fixtures. None is rank deficient.
    k = len(rows[0])
    cols = list(zip(*rows))
    M = [[sum(a*b for a,b in zip(u,v)) for v in cols] +
         [sum(a*b for a,b in zip(u,outcomes))] for u in cols]
    for j in range(k):
        nz = next((i for i in range(j,k) if M[i][j]), None)
        if nz is None:
            return None
        M[j], M[nz] = M[nz], M[j]
        pivot = M[j][j]
        M[j] = [v/pivot for v in M[j]]
        for i in range(k):
            if i != j:
                a = M[i][j]
                M[i] = [u-a*v for u,v in zip(M[i],M[j])]
    coef = [v[-1] for v in M]
    rss = sum((y-sum(c*t for c,t in zip(coef,r)))**2 for r,y in zip(rows,outcomes))
    return coef, rss


def _tree(tree, x):
    if tree == "x":
        return x, 1, 0
    if isinstance(tree, float):
        return tree, 1, 0
    op, a, b = tree
    lhs, lnodes, ldepth = _tree(a,x)
    rhs, rnodes, rdepth = _tree(b,x)
    if op == "+":
        value = lhs+rhs
    elif op == "-":
        value = lhs-rhs
    elif op == "*":
        value = lhs*rhs
    elif op == "/":
        value = lhs if abs(rhs) < 1e-9 else lhs/rhs
    else:
        raise AssertionError("invalid grammar")
    return value, 1+lnodes+rnodes, 1+max(ldepth,rdepth)


class FixedBasisTests(unittest.TestCase):
    def test_exact_exhaustive_bic_and_coefficients(self):
        x = [-1+i/16 for i in range(33)]
        y = [.7 + 1.8*v - .4*v**3 + .01*math.cos(7*v) for v in x]
        cols = [_basis(v) for v in x]
        cases = []
        for n in range(3):
            for terms in combinations(cols[0],n):
                rows = [[F(1)] + [F(c[t]) for t in terms] for c in cols]
                solved = _exact_regress(rows,list(map(F,y)))
                if solved:
                    coef,rss=solved
                    bic=len(y)*math.log(max(float(rss)/len(y),1e-300))+(n+1)*math.log(len(y))
                    cases.append((bic,terms,coef,rss))
        cases.sort(key=lambda c:c[0])
        result=sd.symbolic_regression_search(x,y)
        self.assertEqual(len(result["ranking"]),10)
        for actual,(bic,terms,coef,rss) in zip(result["ranking"],cases[:10]):
            self.assertEqual(actual["terms"],terms)
            self.assertAlmostEqual(actual["bic"],bic,places=7)
            np.testing.assert_allclose(actual["coef"],list(map(float,coef)), rtol=1e-9,atol=1e-10)
            self.assertAlmostEqual(actual["rss"],float(rss),places=10)

    def test_rank_deficiency_and_nonfinite_basis_are_excluded(self):
        result=sd.symbolic_regression_search([2.]*6,[0,1,2,3,4,5],max_terms=8)
        self.assertEqual([x["terms"] for x in result["ranking"]],[()])
        result=sd.symbolic_regression_search([1e110*(i+1) for i in range(6)],list(range(6)))
        self.assertFalse(any("x^3" in item["terms"] for item in result["ranking"]))
        with self.assertRaisesRegex(ScienceBatch3Error,"no numerically admissible"):
            sd.symbolic_regression_search(list(range(6)), [(-1)**i*1e308 for i in range(6)])

    def test_bad_shape_and_budget(self):
        common=list(range(6))
        for x,y,kwargs in (([[1.]]*6,common,{}),(common,common,{"max_terms":9}),
                          (np.array([1+1j]*6,dtype=object),common,{})):
            with self.subTest(kwargs=kwargs), self.assertRaises(ScienceBatch3Error):
                sd.symbolic_regression_search(x,y,**kwargs)


class GeneticTreeTests(unittest.TestCase):
    def test_replay_tree_predictions_and_parsimony_independently(self):
        x=np.linspace(-2,2,29)
        y=2*x**2-1
        config=dict(population=20,generations=10,max_depth=3,parsimony=.035,seed=51)
        a=sd.genetic_programming_regression(x,y,**config)
        b=sd.genetic_programming_regression(x,y,**config)
        self.assertEqual(a["best_tree"],b["best_tree"])
        self.assertEqual(a["fitness"],b["fitness"])
        tree=a["best_tree"]
        fit_values=[_tree(tree,float(v)) for v in x]
        node_count=fit_values[0][1]
        self.assertLessEqual(fit_values[0][2],3)
        exact_score=math.fsum((v[0]-target)**2 for v,target in zip(fit_values,y))/len(y)+.035*node_count
        self.assertAlmostEqual(a["fitness"],exact_score,places=13)
        probe=[-3.25,.25,2.25]
        np.testing.assert_allclose(a["predict"](probe),[_tree(tree,z)[0] for z in probe],rtol=0,atol=2e-15)

    def test_protected_division_including_exact_threshold(self):
        tree=("/",2.,"x")
        with patch.object(sd,"_gp_random",return_value=tree):
            a=sd.genetic_programming_regression([1,2,4],[2,1,.5],population=4,generations=0,max_depth=1)
        self.assertAlmostEqual(a["fitness"],.003,places=14)
        probes=[0.,-5e-10,1e-9,1e-8]
        expected=[2.,2.,2/1e-9,2/1e-8]
        np.testing.assert_array_equal(a["predict"](probes),expected)

    def test_high_but_finite_mse_and_nonrepresentable_average(self):
        with patch.object(sd, "_gp_random", return_value=0.):
            a = sd.genetic_programming_regression([1,2,3],[1e154]*3,population=4,
                                                   generations=0,parsimony=0)
            self.assertEqual(a["fitness"],1e308)
            # Even one squared residual can overflow although the average is finite.
            b = sd.genetic_programming_regression([1,2,3],[1.5e154,0.,0.],population=4,
                                                   generations=0,parsimony=0)
            self.assertAlmostEqual(b["fitness"]/1e308,.75,places=14)
            with self.assertRaisesRegex(ScienceBatch3Error,"no finite"):
                sd.genetic_programming_regression([1,2,3],[1.5e154]*3,population=4,
                                                   generations=0,parsimony=0)

    def test_nonfinite_fit_or_prediction_fails_closed(self):
        with patch.object(sd,"_gp_random",return_value=("*","x","x")):
            with self.assertRaisesRegex(ScienceBatch3Error,"no finite"):
                sd.genetic_programming_regression([1e200]*3,[0,0,0],population=4,generations=0)
            a=sd.genetic_programming_regression([1,2,3],[1,4,9],population=4,generations=0)
            with self.assertRaisesRegex(ScienceBatch3Error,"not representable"):
                a["predict"]([1e200])

    def test_leaf_only_with_mutation_and_limits(self):
        x=[0,1,2]; y=x
        a=sd.genetic_programming_regression(x,y,population=4,generations=10,max_depth=0,seed=2)
        self.assertEqual(_tree(a["best_tree"],.5)[2],0)
        for params in ({"max_depth":-1},{"population":513},{"generations":121},{"seed":-1},
                       {"parsimony":np.complex128(1)},{ "parsimony":math.inf }):
            with self.subTest(params=params),self.assertRaises(ScienceBatch3Error):
                sd.genetic_programming_regression(x,y,**params)


if __name__ == "__main__":
    unittest.main()
