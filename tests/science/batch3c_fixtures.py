"""Synthetic, seeded data for Batch 3C tests."""

from __future__ import annotations

import numpy as np


def sequence_data(n: int = 300, T: int = 4, seed: int = 0):
    rng = np.random.default_rng(seed)
    S = rng.normal(size=(n, T, 2))
    s = S[:, :, 0].mean(1) - S[:, :, 1].mean(1)
    y = np.digitize(2 * s + rng.logistic(size=n) * 0.3, [-0.4, 0.4])
    return S, y


def tabular3(n: int = 400, seed: int = 1):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 3))
    y = np.digitize(X[:, 0] - 0.5 * X[:, 1] + rng.logistic(size=n) * 0.5, [-0.5, 0.5])
    return X, y


def poisson_matrix(lh: float, la: float, G: int = 15):
    from scipy import stats
    k = np.arange(G + 1)
    M = np.outer(stats.poisson.pmf(k, lh), stats.poisson.pmf(k, la))
    return M / M.sum()
