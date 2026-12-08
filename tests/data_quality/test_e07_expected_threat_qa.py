from fractions import Fraction
from itertools import product
from random import Random

import numpy as np
import pytest

from futodds.science.expected_threat_qa import expected_threat


@pytest.mark.hard
def test_explicit_possession_path_oracle():
    rng = Random(1970129)
    for _ in range(60):
        shots = [rng.randrange(1, 6) for _ in range(3)]
        goals = [rng.randrange(x + 1) for x in shots]
        ends = [rng.randrange(5) for _ in shots]
        moves = [[rng.randrange(3) for _ in shots] for _ in shots]
        denominator = [shots[i] + ends[i] + sum(moves[i]) for i in range(3)]
        previous = np.zeros(3)
        for horizon in range(1, 5):
            ref = []
            for start in range(3):
                score = Fraction(0)
                for k in range(horizon):
                    for suffix in product(range(3), repeat=k):
                        path = (start,) + suffix
                        weight = Fraction(goals[path[-1]], denominator[path[-1]])
                        for i, j in zip(path, path[1:]):
                            weight *= Fraction(moves[i][j], denominator[i])
                        score += weight
                ref.append(float(score))
            actual = expected_threat(shots, goals, moves, ends, horizon=horizon)
            np.testing.assert_allclose(actual, ref, rtol=0, atol=6e-16)
            assert np.all((actual >= previous - 6e-16) & (actual <= 1 + 6e-16))
            previous = actual


def test_absorbing_outcomes_and_closed_cycle():
    assert expected_threat([4], [1], [[0]], [1], horizon=5).tolist() == [0.2]
    assert expected_threat([0], [0], [[8]], [0], horizon=128).tolist() == [0.0]
    np.testing.assert_allclose(expected_threat([0, 3], [0, 1], [[0, 3], [0, 0]],
                                               [1, 0], horizon=2), [0.25, 1 / 3])


@pytest.mark.parametrize("args", [
    ([0], [0], [[0]], [0], 1),
    ([1], [2], [[0]], [0], 1),
    ([1], [1], [[-1]], [0], 1),
    ([1], [1], [[0]], [0], 0),
    ([1], [1], [[0]], [0], True),
    ([1], [1], [[0]], [None], 1),
    ([1], [1], [[0, 0]], [0], 1),
    ([1], [1], [[0]], [0], 129),
    ([True], [0], [[0]], [1], 1),
])
def test_rejects_unqualified_counts_or_horizons(args):
    with pytest.raises(ValueError):
        expected_threat(*args[:4], horizon=args[-1])
