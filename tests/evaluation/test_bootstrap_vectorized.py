"""Block-bootstrap vectorization is identical to concatenating resampled blocks."""

from __future__ import annotations

import numpy as np

from futodds.evaluation.bootstrap import block_bootstrap_ci, block_bootstrap_delta_ci


def _naive_block_bootstrap_ci(values, block_ids, *, n_boot, seed, alpha=0.05):
    x = np.asarray(values, dtype=float).reshape(-1)
    blocks = np.asarray(block_ids)
    _, inverse = np.unique(blocks, return_inverse=True)
    n_blocks = int(inverse.max()) + 1 if inverse.size else 0
    groups = [x[inverse == i] for i in range(n_blocks)]
    rng = np.random.default_rng(seed)
    boots = np.empty(n_boot, dtype=float)
    for i in range(n_boot):
        draw = rng.integers(0, n_blocks, size=n_blocks)
        sample = np.concatenate([groups[j] for j in draw])
        boots[i] = sample.mean()
    lo, hi = np.quantile(boots, [alpha / 2.0, 1.0 - alpha / 2.0])
    return {"low": float(lo), "high": float(hi), "mean": float(x.mean()), "boots": boots}


def test_vectorized_block_bootstrap_matches_naive_concatenate():
    rng = np.random.default_rng(20261130)
    n = 5000
    x = rng.normal(size=n)
    blocks = np.array([f"d{d:03d}" for d in rng.integers(0, 80, size=n)])
    naive = _naive_block_bootstrap_ci(x, blocks, n_boot=200, seed=12345)
    fast = block_bootstrap_ci(x, blocks, n_boot=200, seed=12345)
    assert abs(fast["mean"] - naive["mean"]) < 1e-15
    assert abs(fast["low"] - naive["low"]) < 1e-12
    assert abs(fast["high"] - naive["high"]) < 1e-12


def test_paired_delta_bootstrap_uses_same_identity():
    rng = np.random.default_rng(7)
    n = 2000
    a = rng.random(n)
    b = rng.random(n)
    blocks = rng.integers(0, 40, size=n)
    fast = block_bootstrap_delta_ci(a, b, blocks, n_boot=120, seed=99)
    naive = _naive_block_bootstrap_ci(a - b, blocks, n_boot=120, seed=99)
    assert abs(fast["low"] - naive["low"]) < 1e-12
    assert abs(fast["high"] - naive["high"]) < 1e-12
