"""Shared, independently tested scoring module for Benchmark V2.

GATE 2 fix: a one-element probability vector ``[p]`` (probability of
class 0: Over / Yes) MUST be expanded to ``[p, 1-p]`` *before* any
simplex clipping or renormalisation. The V1 function ``monthly_logloss``
called ``_clip_simplex`` first, which maps every positive ``[p]`` to
``[1.0]`` and then (after a later expansion) to ``[1.0, 0.0]``. That
bug produced a monthly Over 0.5 HT log-loss of 9.6492 against an
overall log-loss of ~0.59 on the same sample.

Class encodings (explicit, tested, used for every overall and monthly
metric):

- ``one_x_two``: classes ``[home, draw, away]`` = indices 0, 1, 2
- ``o25``: classes ``[over, under]`` = 0, 1; scalar/size-1 ``p`` = P(over)
- ``btts``: classes ``[yes, no]`` = 0, 1; scalar/size-1 ``p`` = P(yes)
- ``ht05``: classes ``[over, under]`` = 0, 1; scalar/size-1 ``p`` = P(over 0.5 HT)
- ``cs``: correct-score grid as produced by ``correct_score_grid_from_matrix``
"""

from __future__ import annotations

import math
from collections import defaultdict
from typing import Any, Iterable, Mapping, Sequence

import numpy as np
from numpy.typing import ArrayLike, NDArray


class ScoringError(ValueError):
    """Invalid probabilities, outcomes or encodings."""


EPS = 1e-15

# market_key -> (n_classes, class_names, size1_means_class0)
MARKET_ENCODINGS: dict[str, dict[str, Any]] = {
    "one_x_two": {
        "n_classes": 3,
        "names": ("home", "draw", "away"),
        "size1_is_class0": False,
    },
    "o25": {
        "n_classes": 2,
        "names": ("over", "under"),
        "size1_is_class0": True,
        "positive_name": "over",
    },
    "btts": {
        "n_classes": 2,
        "names": ("yes", "no"),
        "size1_is_class0": True,
        "positive_name": "yes",
    },
    "ht05": {
        "n_classes": 2,
        "names": ("over", "under"),
        "size1_is_class0": True,
        "positive_name": "over",
    },
    "cs": {
        "n_classes": None,  # variable, from the vector
        "names": None,
        "size1_is_class0": False,
    },
}

BINARY_MARKET_ENCODINGS = ("o25", "btts", "ht05")


def as_probability_vector(
    p: ArrayLike,
    *,
    market: str | None = None,
    n_classes: int | None = None,
    eps: float = EPS,
) -> NDArray[np.floating]:
    """Return a valid simplex vector, expanding a binary scalar FIRST.

    Order of operations (the V1 monthly bug inverted the first two):

    1. Interpret a scalar / length-1 vector as P(class 0) and expand
       to ``[p, 1-p]`` when the market is binary (or ``n_classes==2``).
    2. Clip negatives to 0, renormalise to the simplex.
    3. Clip away from {0, 1} by ``eps`` and renormalise again so that
       log-loss is finite and the vector still sums to 1.
    """
    if eps <= 0 or eps >= 0.5:
        raise ScoringError("eps must be in (0, 0.5)")
    arr = np.asarray(p, dtype=float).reshape(-1)
    if arr.size == 0 or not np.all(np.isfinite(arr)):
        raise ScoringError("probability vector must be finite and non-empty")

    expected = n_classes
    size1_is_class0 = True
    if market is not None:
        if market not in MARKET_ENCODINGS:
            raise ScoringError(f"unknown market encoding: {market}")
        enc = MARKET_ENCODINGS[market]
        expected = enc["n_classes"] if expected is None else expected
        size1_is_class0 = bool(enc["size1_is_class0"])

    if arr.size == 1:
        if expected not in (None, 2) and not size1_is_class0:
            raise ScoringError(
                f"scalar probability is only valid for binary markets, got market={market!r}"
            )
        p0 = float(arr[0])
        if p0 < -1e-12 or p0 > 1.0 + 1e-12:
            raise ScoringError("scalar probability must be in [0, 1]")
        arr = np.array([p0, 1.0 - p0], dtype=float)

    if expected is not None and arr.size != expected:
        raise ScoringError(
            f"expected {expected} classes for market={market!r}, got length {arr.size}"
        )
    if np.any(arr < -1e-12):
        raise ScoringError("probabilities cannot be negative")
    arr = np.clip(arr, 0.0, None)
    total = float(arr.sum())
    if total <= 0.0:
        arr = np.full(arr.size, 1.0 / arr.size, dtype=float)
    else:
        arr = arr / total
    arr = np.clip(arr, eps, 1.0)
    arr = arr / arr.sum()
    return arr


def as_probability_matrix(
    probabilities: ArrayLike,
    *,
    market: str | None = None,
    n_classes: int | None = None,
    eps: float = EPS,
) -> NDArray[np.floating]:
    """Stack per-event probability vectors with the same expansion rules."""
    raw = np.asarray(probabilities, dtype=float)
    if raw.ndim == 1:
        # Could be one event or a list of binary scalars.
        if market in BINARY_MARKET_ENCODINGS or (n_classes == 2 and raw.ndim == 1):
            # Ambiguous if this is one binary event [p, 1-p] vs many scalars.
            # A 1-d vector of length 2 for a binary market is one event;
            # a 1-d vector of length != 2 of scalars is many events only
            # when the caller passed a list of scalars via score helpers.
            pass
        return as_probability_vector(raw, market=market, n_classes=n_classes, eps=eps).reshape(1, -1)
    if raw.ndim != 2:
        raise ScoringError("probabilities must be a 1-d or 2-d array")
    rows = [
        as_probability_vector(row, market=market, n_classes=n_classes, eps=eps)
        for row in raw
    ]
    return np.vstack(rows)


def log_loss_multiclass(
    probabilities: ArrayLike,
    outcomes: ArrayLike,
    *,
    market: str | None = None,
    eps: float = EPS,
) -> NDArray[np.floating]:
    """Per-event multiclass log loss −log p_y. ``outcomes`` are class indices."""
    P = _coerce_prob_rows(probabilities, market=market, eps=eps)
    y = np.asarray(outcomes, dtype=int).reshape(-1)
    if y.size != P.shape[0]:
        raise ScoringError("outcomes and probabilities have different lengths")
    if np.any(y < 0) or np.any(y >= P.shape[1]):
        raise ScoringError("outcome index out of range for probability vector")
    return -np.log(P[np.arange(P.shape[0]), y])


def brier_score_multiclass(
    probabilities: ArrayLike,
    outcomes: ArrayLike,
    *,
    market: str | None = None,
    eps: float = EPS,
) -> NDArray[np.floating]:
    """Per-event multiclass Brier score Σ_k (p_k − y_k)²."""
    P = _coerce_prob_rows(probabilities, market=market, eps=eps)
    y = np.asarray(outcomes, dtype=int).reshape(-1)
    if y.size != P.shape[0]:
        raise ScoringError("outcomes and probabilities have different lengths")
    if np.any(y < 0) or np.any(y >= P.shape[1]):
        raise ScoringError("outcome index out of range for probability vector")
    onehot = np.zeros_like(P)
    onehot[np.arange(P.shape[0]), y] = 1.0
    return np.sum((P - onehot) ** 2, axis=1)


def mean_log_loss(
    probabilities: ArrayLike,
    outcomes: ArrayLike,
    *,
    market: str | None = None,
    eps: float = EPS,
) -> float:
    ll = log_loss_multiclass(probabilities, outcomes, market=market, eps=eps)
    return float(ll.mean()) if ll.size else float("nan")


def mean_brier(
    probabilities: ArrayLike,
    outcomes: ArrayLike,
    *,
    market: str | None = None,
    eps: float = EPS,
) -> float:
    br = brier_score_multiclass(probabilities, outcomes, market=market, eps=eps)
    return float(br.mean()) if br.size else float("nan")


def expected_calibration_error(
    probabilities_positive: ArrayLike,
    outcomes_positive: ArrayLike,
    *,
    n_bins: int = 15,
) -> float:
    """Binary ECE on P(class 0) / 1{y==0} or any supplied positive-class pair."""
    p = np.asarray(probabilities_positive, dtype=float).reshape(-1)
    y = np.asarray(outcomes_positive, dtype=float).reshape(-1)
    if p.size != y.size or p.size == 0:
        return float("nan")
    bins = np.linspace(0.0, 1.0, n_bins + 1)
    # right-inclusive last bin
    idx = np.clip(np.digitize(p, bins[1:-1], right=False), 0, n_bins - 1)
    ece = 0.0
    n = p.size
    for b in range(n_bins):
        mask = idx == b
        if not np.any(mask):
            continue
        ece += (mask.sum() / n) * abs(float(p[mask].mean()) - float(y[mask].mean()))
    return float(ece)


def reliability_bins(
    probabilities_positive: ArrayLike,
    outcomes_positive: ArrayLike,
    *,
    n_bins: int = 15,
) -> list[dict[str, float]]:
    """Reliability-diagram bins for a binary forecast (positive class)."""
    p = np.asarray(probabilities_positive, dtype=float).reshape(-1)
    y = np.asarray(outcomes_positive, dtype=float).reshape(-1)
    if p.size != y.size:
        raise ScoringError("reliability bins require aligned vectors")
    bins = np.linspace(0.0, 1.0, n_bins + 1)
    idx = np.clip(np.digitize(p, bins[1:-1], right=False), 0, n_bins - 1)
    out: list[dict[str, float]] = []
    for b in range(n_bins):
        mask = idx == b
        rec = {
            "bin": b,
            "low": float(bins[b]),
            "high": float(bins[b + 1]),
            "n": int(mask.sum()),
            "mean_predicted": float("nan"),
            "mean_observed": float("nan"),
        }
        if np.any(mask):
            rec["mean_predicted"] = float(p[mask].mean())
            rec["mean_observed"] = float(y[mask].mean())
        out.append(rec)
    return out


def monthly_log_loss(
    records: Sequence[Mapping[str, Any]],
    model: str,
    market_key: str,
    *,
    month_field: str = "year_month",
    eps: float = EPS,
) -> dict[str, float]:
    """Mean log-loss by calendar month using the shared expansion rules."""
    buckets: dict[str, list[float]] = defaultdict(list)
    for rec in records:
        packed = _extract_p_y(rec, model, market_key)
        if packed is None:
            continue
        p, y = packed
        try:
            vec = as_probability_vector(p, market=market_key, eps=eps)
        except ScoringError:
            continue
        if y < 0 or y >= vec.size:
            continue
        buckets[str(rec[month_field])].append(float(-math.log(max(float(vec[y]), eps))))
    return {k: float(np.mean(v)) for k, v in sorted(buckets.items()) if v}


def score_records(
    records: Sequence[Mapping[str, Any]],
    model: str,
    market_key: str,
    *,
    eps: float = EPS,
    n_ece_bins: int = 15,
) -> dict[str, Any] | None:
    """Aggregate metrics plus per-event vectors for a model/market."""
    ps: list[np.ndarray] = []
    ys: list[int] = []
    months: list[str] = []
    blocks: list[str] = []
    row_ids: list[Any] = []
    for rec in records:
        packed = _extract_p_y(rec, model, market_key)
        if packed is None:
            continue
        p, y = packed
        try:
            vec = as_probability_vector(p, market=market_key, eps=eps)
        except ScoringError:
            continue
        if y < 0 or y >= vec.size:
            continue
        ps.append(vec)
        ys.append(y)
        months.append(str(rec.get("year_month", "")))
        blocks.append(str(rec.get("block_id") or rec.get("kickoff_utc_date") or rec.get("year_month") or ""))
        row_ids.append(rec.get("row_id"))
    if not ps:
        return None
    P = np.vstack(ps)
    y = np.asarray(ys, dtype=int)
    ll = -np.log(P[np.arange(len(y)), y])
    onehot = np.zeros_like(P)
    onehot[np.arange(len(y)), y] = 1.0
    br = np.sum((P - onehot) ** 2, axis=1)
    acc = float((np.argmax(P, axis=1) == y).mean())
    out: dict[str, Any] = {
        "n": int(len(y)),
        "available": True,
        "log_loss": float(ll.mean()),
        "brier": float(br.mean()),
        "accuracy": acc,
        "_ll_vec": ll,
        "_br_vec": br,
        "_P": P,
        "_y": y,
        "_months": months,
        "_blocks": blocks,
        "_row_ids": row_ids,
    }
    if P.shape[1] == 2:
        # Positive class is index 0 (over / yes).
        p_pos = P[:, 0]
        y_pos = (y == 0).astype(float)
        out["ece"] = float(expected_calibration_error(p_pos, y_pos, n_bins=n_ece_bins))
        out["reliability_bins"] = reliability_bins(p_pos, y_pos, n_bins=n_ece_bins)
        out["_p_pos"] = p_pos
        out["_y_pos"] = y_pos
    else:
        eces = [
            expected_calibration_error(P[:, k], (y == k).astype(float), n_bins=n_ece_bins)
            for k in range(P.shape[1])
        ]
        out["ece"] = float(np.mean(eces))
        out["ece_per_class"] = [float(v) for v in eces]
        # Home-win (class 0) reliability for 1X2.
        out["reliability_bins"] = reliability_bins(P[:, 0], (y == 0).astype(float), n_bins=n_ece_bins)
    if market_key == "cs" and P.shape[1] >= 3:
        top3 = []
        for i in range(len(y)):
            top3.append(1.0 if y[i] in np.argsort(P[i])[-3:] else 0.0)
        out["top1_accuracy"] = acc
        out["top3_accuracy"] = float(np.mean(top3))
    if market_key == "one_x_two" and P.shape[1] == 3:
        cdf_p = np.cumsum(P, axis=1)
        cdf_y = np.cumsum(onehot, axis=1)
        rps = np.sum((cdf_p[:, :-1] - cdf_y[:, :-1]) ** 2, axis=1) / 2.0
        out["rps"] = float(rps.mean())
        out["_rps_vec"] = rps
    return out


def v1_buggy_clip_then_expand(p: ArrayLike) -> NDArray[np.floating]:
    """Reproduce the V1 monthly_logloss bug (DO NOT USE for scoring)."""
    arr = np.asarray(p, dtype=float).reshape(-1)
    arr = np.clip(arr, 0.0, None)
    s = arr.sum()
    if s <= 0:
        arr = np.full_like(arr, 1.0 / arr.size)
    else:
        arr = arr / s
    if arr.size == 1:
        arr = np.array([arr[0], 1.0 - arr[0]], dtype=float)
    return arr


def _extract_p_y(
    rec: Mapping[str, Any], model: str, market_key: str
) -> tuple[np.ndarray, int] | None:
    preds = rec.get("preds") or {}
    model_preds = preds.get(model) if isinstance(preds, Mapping) else None
    if not isinstance(model_preds, Mapping):
        return None
    p = model_preds.get(market_key)
    y = (rec.get("y") or {}).get(market_key)
    if p is None or y is None:
        return None
    try:
        yi = int(y)
    except (TypeError, ValueError):
        return None
    return np.asarray(p, dtype=float), yi


def _coerce_prob_rows(
    probabilities: ArrayLike,
    *,
    market: str | None,
    eps: float,
) -> NDArray[np.floating]:
    raw = np.asarray(probabilities, dtype=float)
    if raw.ndim == 0 or (raw.ndim == 1 and (market in BINARY_MARKET_ENCODINGS) and raw.size != 2):
        # list of binary scalars
        rows = [as_probability_vector(v, market=market, eps=eps) for v in np.atleast_1d(raw)]
        return np.vstack(rows)
    if raw.ndim == 1:
        return as_probability_vector(raw, market=market, eps=eps).reshape(1, -1)
    if raw.ndim == 2:
        if raw.shape[1] == 1:
            rows = [as_probability_vector(v, market=market, eps=eps) for v in raw]
            return np.vstack(rows)
        return np.vstack(
            [as_probability_vector(row, market=market, eps=eps) for row in raw]
        )
    raise ScoringError("probabilities must be 1-d or 2-d")
