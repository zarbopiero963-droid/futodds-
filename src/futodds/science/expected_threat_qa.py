"""Finite-horizon expected threat from observed, possession-scoped action counts."""
from __future__ import annotations

from collections.abc import Sequence
from numbers import Integral

import numpy as np


def expected_threat(
    shots: Sequence[int], goals: Sequence[int], moves: Sequence[Sequence[int]],
    other_ends: Sequence[int], *, horizon: int,
) -> np.ndarray:
    """Return one goal probability per pitch zone within the next horizon actions.

    Successful retained moves are counted by (origin, destination). All shots
    and possession ends (including unsuccessful moves) are absorbing here.
    Counts must come from the same observation sample. Unknown or wholly
    unobserved zones are not interpreted as zero-probability states.
    """
    if type(horizon) is not int or not 1 <= horizon <= 128:
        raise ValueError("horizon must be a whole number in [1, 128]")
    n = len(shots)
    if not 1 <= n <= 256:
        raise ValueError("zone count must lie in [1, 256]")
    if len(goals) != n or len(other_ends) != n or len(moves) != n:
        raise ValueError("mismatched zone dimensions")

    def counts(values: Sequence[int]) -> np.ndarray:
        if len(values) != n or any(not isinstance(x, Integral) or isinstance(x, bool)
                                   or not 0 <= x <= 10**12 for x in values):
            raise ValueError("zone counts must be nonnegative observed integers")
        return np.array(values, dtype=np.int64)

    shot = counts(shots)
    goal = counts(goals)
    end = counts(other_ends)
    move = np.stack([counts(row) for row in moves])
    if np.any(goal > shot):
        raise ValueError("goals must be a subset of shots")
    total = shot + end + move.sum(axis=1)
    if np.any(total == 0):
        raise ValueError("unobserved zone cannot be assigned a value")

    terminal_gain = goal / total
    propagation = move / total[:, None]
    value = np.zeros(n, dtype=np.float64)
    for _ in range(horizon):
        value = terminal_gain + propagation @ value
    return value
