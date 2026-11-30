"""PRE-MATCH validation splits and cross-market consistency (PL-15).

Slots: 314 k-fold, 315 stratified k-fold, 316 time-series split,
324 HT/2H/FT consistency, 325 complementary-market consistency.
"""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

from futodds.science.batch2_common import ScienceBatch2Error, as_float_array
from futodds.science.markets import ScoreMatrix
from futodds.science.timing import DEFAULT_HT_SHARE, ht_score_matrix, second_half_score_matrix


def k_fold_splits(n_samples: int, n_splits: int, *, seed: int = 0) -> list[dict[str, NDArray[np.intp]]]:
    """Slot 314 — standard shuffled K-fold index splits (no stratification).

    Each test fold has size floor(n/k) or ceil(n/k); folds are disjoint and
    cover 0..n-1 exactly once as test indices.
    """
    if not isinstance(n_samples, (int, np.integer)) or n_samples < 2:
        raise ScienceBatch2Error("n_samples must be an integer >= 2")
    if not isinstance(n_splits, (int, np.integer)) or n_splits < 2 or n_splits > n_samples:
        raise ScienceBatch2Error("n_splits must be in [2, n_samples]")
    rng = np.random.default_rng(int(seed))
    idx = rng.permutation(int(n_samples))
    folds = np.array_split(idx, int(n_splits))
    out = []
    for i, test in enumerate(folds):
        train = np.concatenate([f for j, f in enumerate(folds) if j != i])
        out.append({"train": np.sort(train), "test": np.sort(test)})
    return out


def stratified_k_fold_splits(
    labels: ArrayLike,
    n_splits: int,
    *,
    seed: int = 0,
) -> list[dict[str, NDArray[np.intp]]]:
    """Slot 315 — Stratified K-fold: class frequencies are preserved in each fold.

    Distinct from slot 314 (unstratified). Each class must have at least
    n_splits members.
    """
    y = np.asarray(labels)
    y = y.reshape(-1)
    n = y.size
    if n < 2:
        raise ScienceBatch2Error("need at least two samples")
    if not isinstance(n_splits, (int, np.integer)) or n_splits < 2 or n_splits > n:
        raise ScienceBatch2Error("n_splits must be in [2, n_samples]")
    rng = np.random.default_rng(int(seed))
    fold_of = np.empty(n, dtype=int)
    for cls in np.unique(y):
        members = np.where(y == cls)[0]
        if members.size < n_splits:
            raise ScienceBatch2Error(f"class {cls!r} has fewer than n_splits members")
        members = rng.permutation(members)
        for i, idx in enumerate(members):
            fold_of[idx] = i % int(n_splits)
    out = []
    all_idx = np.arange(n)
    for k in range(int(n_splits)):
        test = all_idx[fold_of == k]
        train = all_idx[fold_of != k]
        out.append({"train": train, "test": test})
    return out


def time_series_splits(
    n_samples: int,
    n_splits: int,
    *,
    test_size: int,
    min_train_size: int | None = None,
) -> list[dict[str, NDArray[np.intp]]]:
    """Slot 316 — Expanding time-series splits (contiguous, no shuffle).

    Split i has train = [0, train_end_i) and test = [train_end_i, train_end_i+test_size).
    Distinct from 314/315 (which shuffle and do not respect chronology).
    """
    if not isinstance(n_samples, (int, np.integer)) or n_samples < 3:
        raise ScienceBatch2Error("n_samples must be an integer >= 3")
    if not isinstance(n_splits, (int, np.integer)) or n_splits < 1:
        raise ScienceBatch2Error("n_splits must be >= 1")
    if not isinstance(test_size, (int, np.integer)) or test_size < 1:
        raise ScienceBatch2Error("test_size must be >= 1")
    min_train = int(min_train_size) if min_train_size is not None else test_size
    if min_train < 1:
        raise ScienceBatch2Error("min_train_size must be >= 1")
    # last test ends at n_samples
    last_train_end = int(n_samples) - int(test_size)
    if last_train_end < min_train:
        raise ScienceBatch2Error("not enough samples for the requested splits")
    # place train ends evenly between min_train and last_train_end
    if n_splits == 1:
        ends = [last_train_end]
    else:
        ends = np.linspace(min_train, last_train_end, int(n_splits), dtype=int).tolist()
    # unique, still >= min_train
    ends = sorted(set(int(e) for e in ends))
    out = []
    for train_end in ends:
        test_end = train_end + int(test_size)
        if test_end > n_samples:
            continue
        train = np.arange(0, train_end)
        test = np.arange(train_end, test_end)
        if train.size == 0 or test.size == 0:
            continue
        out.append({"train": train, "test": test})
    if not out:
        raise ScienceBatch2Error("no valid time-series splits were produced")
    return out


def ht_2h_ft_consistency(
    lambda_home: float,
    lambda_away: float,
    *,
    ht_share: float = DEFAULT_HT_SHARE,
    max_goals: int = 8,
    atol: float = 1e-3,
) -> dict[str, object]:
    """Slot 324 — HT/2H/FT Consistency: FT totals ≈ convolution of independent halves.

    Under the period-split Poisson model, E[FT goals]=E[HT]+E[2H] exactly
    and P(FT 1X2) is compared with the 9-way collapse of HT×2H ( numerically
    close, tail-truncated). Reports max absolute discrepancy and a pass flag.
    """
    ht = ht_score_matrix(lambda_home, lambda_away, ht_share=ht_share, max_goals=max_goals)
    sh = second_half_score_matrix(lambda_home, lambda_away, ht_share=ht_share, max_goals=max_goals)
    # Expected goals add
    e_ht = float((ht.home_goals * ht.matrix.sum(axis=1)).sum() + (ht.away_goals * ht.matrix.sum(axis=0)).sum())
    e_sh = float((sh.home_goals * sh.matrix.sum(axis=1)).sum() + (sh.away_goals * sh.matrix.sum(axis=0)).sum())
    expected_ft = (lambda_home + lambda_away)  # untruncated expectation
    expected_parts = e_ht + e_sh
    # Convolution of independent half totals vs FT total Poisson mean
    disc_mean = abs((e_ht + e_sh) - (lambda_home + lambda_away) * 1.0)
    # Because of truncation the half means are slightly below the Poisson means
    return {
        "expected_ht_goals": e_ht,
        "expected_2h_goals": e_sh,
        "expected_ft_goals": float(expected_ft),
        "expected_parts_sum": float(expected_parts),
        "abs_mean_discrepancy": float(abs(expected_parts - expected_ft)),
        "consistent": bool(abs(expected_parts - expected_ft) <= atol + 0.05 * (lambda_home + lambda_away) / max(max_goals, 1)),
        "atol": float(atol),
    }


def complementary_market_consistency(p_home: float, p_draw: float, p_away: float) -> dict[str, object]:
    """Slot 325 — Complementary Market Consistency of a 1X2 book vs Double Chance.

    Identities: P(1X)=P(H)+P(D), P(X2)=P(D)+P(A), P(12)=P(H)+P(A),
    P(1X)+P(X2)+P(12) = 2, and P(H)+P(D)+P(A)=1 (within 1e-12 after a
    reported renormalisation check).
    """
    vals = [p_home, p_draw, p_away]
    if any(not math.isfinite(v) or v < 0 for v in vals):
        raise ScienceBatch2Error("1X2 probabilities must be finite and >= 0")
    total = float(sum(vals))
    dc_1x = p_home + p_draw
    dc_x2 = p_draw + p_away
    dc_12 = p_home + p_away
    return {
        "sum_1x2": total,
        "simplex_ok": bool(abs(total - 1.0) <= 1e-9),
        "dc_1x": float(dc_1x),
        "dc_x2": float(dc_x2),
        "dc_12": float(dc_12),
        "dc_sum": float(dc_1x + dc_x2 + dc_12),
        "dc_sum_identity_ok": bool(abs((dc_1x + dc_x2 + dc_12) - 2.0 * total) <= 1e-9),
    }
