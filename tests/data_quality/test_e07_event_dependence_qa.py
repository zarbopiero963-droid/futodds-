from fractions import Fraction
from itertools import product
from random import Random

import numpy as np
import pytest
from scipy.optimize import linprog
from scipy.special import gammaln

from futodds.science.event_dependence_qa import binary_joint_predictive, triple_intersection_bounds


@pytest.mark.hard
def test_192_dirichlet_integral_ratio_oracle():
    rng = Random(107192)
    for _ in range(84):
        cells = [rng.randrange(25) for _ in range(4)]
        dist = binary_joint_predictive(cells)
        alpha = np.asarray(cells, dtype=float) + .5

        def log_volume(x):
            return sum(gammaln(x)) - gammaln(sum(x))

        independent = [np.exp(log_volume(alpha + axis) - log_volume(alpha)) for axis in np.eye(4)]
        np.testing.assert_allclose([float(x) for x in dist], independent, atol=1e-13, rtol=0)
        assert sum(dist) == 1
        assert binary_joint_predictive([cells[j] for j in (0, 2, 1, 3)]) == (
            dist[0], dist[2], dist[1], dist[3]
        )
    assert binary_joint_predictive([9, 0, 0, 9])[-1] == Fraction(19, 40)


@pytest.mark.hard
def test_193_probabilistic_logic_lp_oracle():
    rng = Random(107193)
    atoms = tuple(product((0, 1), repeat=3))
    rows = np.array([[1 for _ in atoms]] +
                    [[int(all(atom[k] for k in subset)) for atom in atoms]
                     for subset in ((0,), (1,), (2,), (0, 1), (0, 2), (1, 2))])
    objective = np.array([int(all(atom)) for atom in atoms])
    for _ in range(40):
        weights = [rng.randrange(12) for _ in atoms]
        total = sum(weights)
        probabilities = [Fraction(int(x), total) for x in rows @ weights]
        actual = triple_intersection_bounds(probabilities[1:4], probabilities[4:])
        target = [float(p) for p in probabilities]
        lo = linprog(objective, A_eq=rows, b_eq=target, bounds=(0, None), method="highs")
        hi = linprog(-objective, A_eq=rows, b_eq=target, bounds=(0, None), method="highs")
        assert lo.success and hi.success
        np.testing.assert_allclose([float(x) for x in actual], [lo.fun, -hi.fun], atol=2e-15, rtol=0)


def test_193_sharp_nontrivial_and_degenerate():
    half = Fraction(1, 2)
    quarter = Fraction(1, 4)
    assert triple_intersection_bounds((half,) * 3, (quarter,) * 3) == (0, quarter)
    assert triple_intersection_bounds((1, 1, 1), (1, 1, 1)) == (1, 1)
    with pytest.raises(ValueError, match="inconsistent"):
        triple_intersection_bounds((half,) * 3, (half, half, 0))


@pytest.mark.parametrize("data", [[0, 0, 0, 0], [1, 1, 1], [1, 1, 1, True], [1, -1, 1, 1]])
def test_192_invalid_counts(data):
    with pytest.raises(ValueError):
        binary_joint_predictive(data)
