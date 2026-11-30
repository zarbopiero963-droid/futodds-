"""PRE-MATCH probability ensemble operators (PL-15).

Standard opinion-pool mathematics. Not Futodds vendor formulas.
Slots: 167, 168, 169, 170, 173, 174, 177.
Each slot has a distinct weighting / aggregation rule; shared renormalisation
lives in batch2_common.clip_simplex and is not itself a catalog symbol.
"""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

from futodds.science.batch2_common import ScienceBatch2Error, as_float_array, clip_simplex


def _stack_simplex(members: ArrayLike) -> NDArray[np.floating]:
    arr = as_float_array(members)
    if arr.ndim == 1:
        arr = arr.reshape(1, -1)
    if arr.ndim != 2 or arr.shape[0] < 1 or arr.shape[1] < 1:
        raise ScienceBatch2Error("members must be a (n_models, n_classes) array")
    out = np.vstack([clip_simplex(row) for row in arr])
    if np.any(np.isnan(out)):
        raise ScienceBatch2Error("member probability vectors must be finite and have positive mass")
    return out


def simple_probability_average(members: ArrayLike) -> NDArray[np.floating]:
    """Slot 168 — uniform linear opinion pool (simple average, then renormalise)."""
    stacked = _stack_simplex(members)
    return clip_simplex(stacked.mean(axis=0))


def linear_probability_pool(members: ArrayLike, weights: ArrayLike) -> NDArray[np.floating]:
    """Slot 169 — Linear Probability Pool: Σ w_i p_i with user-supplied weights.

    Weights must be finite, >= 0 and sum to a positive total (they are
    renormalised). Distinct from slot 168 (uniform) and from slots that
    *estimate* weights from historical loss.
    """
    stacked = _stack_simplex(members)
    w = as_float_array(weights).reshape(-1)
    if w.size != stacked.shape[0]:
        raise ScienceBatch2Error("weights must align with the number of members")
    if np.any(~np.isfinite(w)) or np.any(w < 0) or float(w.sum()) <= 0:
        raise ScienceBatch2Error("weights must be finite, >= 0 and not all zero")
    w = w / w.sum()
    return clip_simplex(w @ stacked)


def logarithmic_probability_pool(members: ArrayLike, weights: ArrayLike) -> NDArray[np.floating]:
    """Slot 170 — Logarithmic opinion pool: normalise(Π p_i^{w_i})."""
    stacked = _stack_simplex(members)
    w = as_float_array(weights).reshape(-1)
    if w.size != stacked.shape[0]:
        raise ScienceBatch2Error("weights must align with the number of members")
    if np.any(~np.isfinite(w)) or np.any(w < 0) or float(w.sum()) <= 0:
        raise ScienceBatch2Error("weights must be finite, >= 0 and not all zero")
    w = w / w.sum()
    log_p = np.log(np.clip(stacked, 1e-15, 1.0))
    pooled = np.exp(w @ log_p)
    return clip_simplex(pooled)


def ensemble_inverse_error_weights(
    members: ArrayLike,
    losses: ArrayLike,
) -> dict[str, NDArray[np.floating]]:
    """Slot 167 — Weighted Ensemble with *estimated* inverse-error weights.

    w_i = (1 / ℓ_i) / Σ_j (1 / ℓ_j) for strictly positive losses ℓ
    (e.g. mean log-loss or Brier on a validation window). The pool is then
    the linear opinion pool with those weights.

    Distinct from slot 169 (weights are inputs, not estimated).
    Acceptance: equal losses recover the uniform average; a model with
    half the loss receives twice the weight of the other when two models.
    """
    stacked = _stack_simplex(members)
    ell = as_float_array(losses).reshape(-1)
    if ell.size != stacked.shape[0]:
        raise ScienceBatch2Error("losses must align with the number of members")
    if np.any(~np.isfinite(ell)) or np.any(ell <= 0):
        raise ScienceBatch2Error("losses must be finite and > 0")
    inv = 1.0 / ell
    w = inv / inv.sum()
    pooled = clip_simplex(w @ stacked)
    return {"weights": w, "pooled": pooled}


def distributional_ensemble(matrices: ArrayLike, weights: ArrayLike | None = None) -> NDArray[np.floating]:
    """Slot 173 — Distributional Ensemble: linear pool of joint *score matrices*.

    Distinct from 168/169 which pool 1-d probability vectors. Each matrix
    must be square, non-negative and is renormalised before averaging.
    """
    arr = as_float_array(matrices)
    if arr.ndim != 3 or arr.shape[1] != arr.shape[2]:
        raise ScienceBatch2Error("matrices must have shape (n_models, k, k)")
    n = arr.shape[0]
    if weights is None:
        w = np.full(n, 1.0 / n)
    else:
        w = as_float_array(weights).reshape(-1)
        if w.size != n or np.any(w < 0) or not np.all(np.isfinite(w)) or float(w.sum()) <= 0:
            raise ScienceBatch2Error("invalid ensemble weights")
        w = w / w.sum()
    acc = np.zeros(arr.shape[1:], dtype=float)
    for i in range(n):
        mat = arr[i]
        if np.any(mat < -1e-12):
            raise ScienceBatch2Error("score matrices cannot be negative")
        total = float(np.nansum(np.clip(mat, 0.0, None)))
        if total <= 0:
            raise ScienceBatch2Error("score matrix has no positive mass")
        acc += w[i] * (np.clip(mat, 0.0, None) / total)
    return acc / acc.sum()


def dynamic_ensemble_weights(
    losses_over_time: ArrayLike,
    *,
    half_life: float = 5.0,
) -> NDArray[np.floating]:
    """Slot 174 — Dynamic Ensemble Weights: time-decayed inverse-error weights.

    ``losses_over_time`` has shape (n_steps, n_models), oldest first.
    Each step's loss is weighted by exp(-ln2 * age / half_life) where age
    is the number of steps from the end. Final w_i ∝ 1 / decayed_mean_loss_i.

    Distinct from slot 167 (static mean loss, no time decay).
    """
    arr = as_float_array(losses_over_time)
    if arr.ndim != 2 or arr.shape[0] < 1 or arr.shape[1] < 1:
        raise ScienceBatch2Error("losses_over_time must be (n_steps, n_models)")
    if np.any(arr[np.isfinite(arr)] <= 0):
        raise ScienceBatch2Error("losses must be > 0")
    if not math.isfinite(half_life) or half_life <= 0:
        raise ScienceBatch2Error("half_life must be finite and > 0")
    n_steps = arr.shape[0]
    ages = (n_steps - 1) - np.arange(n_steps)
    decay = np.exp(-math.log(2.0) * ages / half_life)
    # NaN losses are ignored in the weighted mean
    wmean = np.zeros(arr.shape[1], dtype=float)
    for j in range(arr.shape[1]):
        col = arr[:, j]
        ok = np.isfinite(col)
        if not np.any(ok):
            raise ScienceBatch2Error("each model must have at least one finite loss")
        wmean[j] = float(np.sum(col[ok] * decay[ok]) / decay[ok].sum())
    inv = 1.0 / wmean
    return inv / inv.sum()


def performance_boltzmann_ensemble(
    members: ArrayLike,
    losses: ArrayLike,
    *,
    temperature: float = 1.0,
) -> dict[str, NDArray[np.floating]]:
    """Slot 177 — Performance-Weighted Ensemble: softmax(-loss / T) weights.

    w_i = exp(-ℓ_i / T) / Σ exp(-ℓ_j / T). Distinct from inverse-error
    (slot 167): a Boltzmann pool with T→0 concentrates on the best model,
    while T→∞ recovers the uniform average.
    """
    stacked = _stack_simplex(members)
    ell = as_float_array(losses).reshape(-1)
    if ell.size != stacked.shape[0]:
        raise ScienceBatch2Error("losses must align with the number of members")
    if np.any(~np.isfinite(ell)):
        raise ScienceBatch2Error("losses must be finite")
    if not math.isfinite(temperature) or temperature <= 0:
        raise ScienceBatch2Error("temperature must be finite and > 0")
    z = -ell / temperature
    z = z - np.max(z)
    w = np.exp(z)
    w = w / w.sum()
    return {"weights": w, "pooled": clip_simplex(w @ stacked)}
