"""Synthetic, seeded data for Batch 3 tests (no real datasets)."""

from __future__ import annotations

import numpy as np


def ordinal_data(n: int = 500, seed: int = 0):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 3))
    z = 1.2 * X[:, 0] - 0.6 * X[:, 1]
    y = np.digitize(z + rng.logistic(size=n) * 0.7, [-0.6, 0.6])
    return X, y


def binary_data(n: int = 400, seed: int = 1):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 2))
    p = 1 / (1 + np.exp(-(0.3 + 1.5 * X[:, 0] - 0.8 * X[:, 1])))
    y = (rng.random(n) < p).astype(int)
    return X, y


def three_model_probs(n: int = 600, seed: int = 2):
    """Three base models of varying quality for a 3-class target."""
    rng = np.random.default_rng(seed)
    true = rng.dirichlet([3, 2, 3], size=n)
    y = np.array([rng.choice(3, p=p) for p in true])
    good = 0.8 * true + 0.2 / 3
    mid = 0.5 * true + 0.5 / 3
    noise = rng.dirichlet([1, 1, 1], size=n)
    return [good, mid, noise], y


def simplex_ok(P, atol=1e-8):
    P = np.asarray(P, float)
    return bool(np.all(np.isfinite(P)) and np.all(P >= -atol) and np.allclose(P.sum(axis=-1), 1, atol=atol))
