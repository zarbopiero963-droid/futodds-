"""Time-dependent (calendar-day / weekly) block bootstrap CIs (GATE 5).

The estimator is the mean of the per-event scores. Whole blocks are resampled
with replacement; this preserves same-day dependence. The implementation is
vectorized with NumPy (block sums / sizes) and is mathematically identical to
concatenating the resampled block values and taking their mean.
"""

from __future__ import annotations

from typing import Any, Sequence

import numpy as np


def _block_sums_and_sizes(
    values: np.ndarray,
    block_ids: Sequence[Any] | np.ndarray,
) -> tuple[np.ndarray, np.ndarray, int]:
    x = np.asarray(values, dtype=float)
    if x.ndim != 1:
        x = x.reshape(-1)
    blocks = np.asarray(block_ids)
    if blocks.shape[0] != x.shape[0]:
        raise ValueError("values and block_ids must have the same length")
    # np.unique is stable for strings and keeps a consistent inverse.
    _, inverse, counts = np.unique(blocks, return_inverse=True, return_counts=True)
    n_blocks = int(counts.shape[0])
    sums = np.bincount(inverse, weights=x, minlength=n_blocks)
    return sums, counts.astype(float), n_blocks


def _bootstrap_means(
    block_sums: np.ndarray,
    block_n: np.ndarray,
    n_boot: int,
    seed: int,
) -> np.ndarray:
    n_blocks = int(block_sums.shape[0])
    rng = np.random.default_rng(seed)
    # Same draw as the original loop: rng.integers(0, n_blocks, size=n_blocks)
    # once per replicate, stacked into (n_boot, n_blocks).
    draws = rng.integers(0, n_blocks, size=(int(n_boot), n_blocks))
    boot_sum = block_sums[draws].sum(axis=1)
    boot_n = block_n[draws].sum(axis=1)
    return boot_sum / np.maximum(boot_n, 1e-15)


def block_bootstrap_ci(
    values: np.ndarray,
    block_ids: Sequence[Any] | np.ndarray,
    *,
    n_boot: int = 400,
    alpha: float = 0.05,
    seed: int = 20261130,
) -> dict[str, Any]:
    """Percentile CI for the mean, resampling whole blocks with replacement.

    Calendar-day (or ISO-week) block IDs must be supplied by the caller.
    """
    x = np.asarray(values, dtype=float).reshape(-1)
    if x.size == 0:
        return {
            "low": None,
            "high": None,
            "mean": None,
            "estimate": None,
            "n": 0,
            "n_boot": int(n_boot),
            "n_blocks": 0,
            "alpha": float(alpha),
        }
    sums, sizes, n_blocks = _block_sums_and_sizes(x, block_ids)
    point = float(x.mean())
    if n_blocks <= 1 or n_boot <= 0:
        return {
            "low": point,
            "high": point,
            "mean": point,
            "estimate": point,
            "n": int(x.size),
            "n_boot": int(n_boot),
            "n_blocks": int(n_blocks),
            "alpha": float(alpha),
        }
    boots = _bootstrap_means(sums, sizes, n_boot, seed)
    lo, hi = np.quantile(boots, [alpha / 2.0, 1.0 - alpha / 2.0])
    return {
        "low": float(lo),
        "high": float(hi),
        "mean": point,
        "estimate": point,
        "n": int(x.size),
        "n_boot": int(n_boot),
        "n_blocks": int(n_blocks),
        "alpha": float(alpha),
    }


def block_bootstrap_delta_ci(
    values_a: np.ndarray,
    values_b: np.ndarray,
    block_ids: Sequence[Any] | np.ndarray,
    *,
    n_boot: int = 400,
    alpha: float = 0.05,
    seed: int = 20261130,
) -> dict[str, Any]:
    """Paired block-bootstrap CI for mean(values_a - values_b)."""
    a = np.asarray(values_a, dtype=float).reshape(-1)
    b = np.asarray(values_b, dtype=float).reshape(-1)
    if a.shape != b.shape:
        raise ValueError("values_a and values_b must have the same shape")
    return block_bootstrap_ci(a - b, block_ids, n_boot=n_boot, alpha=alpha, seed=seed)
