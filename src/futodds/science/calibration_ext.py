"""PRE-MATCH calibration reports, grouped ECE and drift (PL-15).

A private ECE helper is shared; each catalog slot has a distinct public
contract (overall reliability report, league groups, market groups,
time-to-kickoff bins, or two-window drift).
Slots: 267, 268, 269, 270, 272.
"""

from __future__ import annotations

import math
from collections import defaultdict

import numpy as np
from numpy.typing import ArrayLike, NDArray

from futodds.science.batch2_common import ScienceBatch2Error, as_float_array
from futodds.science.scoring import expected_calibration_error, reliability_diagram_bins


def _ece(probs: ArrayLike, outcomes: ArrayLike, n_bins: int = 10) -> float:
    value = expected_calibration_error(probs, outcomes, n_bins=n_bins)
    if isinstance(value, dict):
        return float(value.get("ece", value.get("ECE", np.nan)))
    return float(value)


def reliability_calibration(
    probs: ArrayLike,
    outcomes: ArrayLike,
    *,
    n_bins: int = 10,
) -> dict[str, object]:
    """Slot 267 — Reliability Calibration: reliability diagram + ECE in one report."""
    p = as_float_array(probs).reshape(-1)
    y = as_float_array(outcomes).reshape(-1)
    if p.size != y.size or p.size == 0:
        raise ScienceBatch2Error("probs and outcomes must be aligned and non-empty")
    if np.any((p < 0) | (p > 1)) or np.any((y < 0) | (y > 1)):
        # allow only finite 0/1 or [0,1] probabilities
        if np.any(np.isfinite(p) & ((p < 0) | (p > 1))) or np.any(np.isfinite(y) & ((y < 0) | (y > 1))):
            raise ScienceBatch2Error("probs must be in [0, 1] and outcomes in [0, 1]")
    bins = reliability_diagram_bins(p, y, n_bins=n_bins)
    return {"ece": _ece(p, y, n_bins=n_bins), "diagram": bins, "n": int(p.size), "n_bins": int(n_bins)}


def _grouped_ece(
    probs: ArrayLike,
    outcomes: ArrayLike,
    groups: ArrayLike,
    *,
    n_bins: int = 10,
    min_group_size: int = 5,
) -> dict[str, object]:
    p = as_float_array(probs).reshape(-1)
    y = as_float_array(outcomes).reshape(-1)
    g = np.asarray(groups).reshape(-1)
    if p.size != y.size or p.size != g.size or p.size == 0:
        raise ScienceBatch2Error("probs, outcomes and groups must be aligned and non-empty")
    by: dict[str, dict[str, float]] = {}
    for key in np.unique(g):
        mask = g == key
        if int(mask.sum()) < min_group_size:
            by[str(key)] = {"ece": float("nan"), "n": int(mask.sum()), "status": "INSUFFICIENT_N"}
        else:
            by[str(key)] = {"ece": _ece(p[mask], y[mask], n_bins=n_bins), "n": int(mask.sum()), "status": "OK"}
    finite = [v["ece"] for v in by.values() if math.isfinite(v["ece"])]
    return {
        "by_group": by,
        "macro_ece": float(np.mean(finite)) if finite else float("nan"),
        "n_groups": len(by),
        "n_groups_ok": len(finite),
    }


def calibration_by_league(
    probs: ArrayLike,
    outcomes: ArrayLike,
    league_ids: ArrayLike,
    *,
    n_bins: int = 10,
    min_group_size: int = 5,
) -> dict[str, object]:
    """Slot 268 — Calibration by League: ECE computed within each league_id."""
    out = _grouped_ece(probs, outcomes, league_ids, n_bins=n_bins, min_group_size=min_group_size)
    out["grouping"] = "league_id"
    return out


def calibration_by_market(
    probs: ArrayLike,
    outcomes: ArrayLike,
    market_ids: ArrayLike,
    *,
    n_bins: int = 10,
    min_group_size: int = 5,
) -> dict[str, object]:
    """Slot 269 — Calibration by Market: ECE computed within each market_id."""
    out = _grouped_ece(probs, outcomes, market_ids, n_bins=n_bins, min_group_size=min_group_size)
    out["grouping"] = "market_id"
    return out


def calibration_by_time_to_kickoff(
    probs: ArrayLike,
    outcomes: ArrayLike,
    hours_to_kickoff: ArrayLike,
    *,
    bin_edges_hours: tuple[float, ...] = (0.0, 1.0, 6.0, 24.0, 72.0, math.inf),
    n_bins: int = 10,
    min_group_size: int = 5,
) -> dict[str, object]:
    """Slot 270 — Calibration by Time-to-Kickoff: ECE in documented horizon bins.

    Distinct from 268/269 because the grouping key is a numeric horizon
    discretised by ``bin_edges_hours``, not an external identifier.
    """
    h = as_float_array(hours_to_kickoff).reshape(-1)
    if np.any(h[np.isfinite(h)] < 0):
        raise ScienceBatch2Error("hours_to_kickoff must be >= 0")
    edges = list(bin_edges_hours)
    if len(edges) < 2 or any(edges[i] >= edges[i + 1] for i in range(len(edges) - 1)):
        raise ScienceBatch2Error("bin_edges_hours must be strictly increasing")
    labels = []
    for t in h:
        if not math.isfinite(t):
            labels.append("NA")
            continue
        placed = False
        for i in range(len(edges) - 1):
            if edges[i] <= t < edges[i + 1] or (i == len(edges) - 2 and t == edges[i + 1]):
                labels.append(f"[{edges[i]},{edges[i+1]})")
                placed = True
                break
        if not placed:
            labels.append("OTHER")
    out = _grouped_ece(probs, outcomes, np.array(labels, dtype=object), n_bins=n_bins, min_group_size=min_group_size)
    out["grouping"] = "hours_to_kickoff"
    out["bin_edges_hours"] = list(bin_edges_hours)
    return out


def calibration_drift_detection(
    probs_a: ArrayLike,
    outcomes_a: ArrayLike,
    probs_b: ArrayLike,
    outcomes_b: ArrayLike,
    *,
    n_bins: int = 10,
    threshold: float = 0.02,
) -> dict[str, object]:
    """Slot 272 — Calibration Drift: ΔECE between two chronological windows.

    drift = ECE_b - ECE_a (positive ⇒ degradation). ``flag`` is True when
    |drift| >= ``threshold`` (documented laboratory threshold, not a vendor
    constant). Distinct from 267 (single-window report).
    """
    if not math.isfinite(threshold) or threshold < 0:
        raise ScienceBatch2Error("threshold must be finite and >= 0")
    ece_a = _ece(probs_a, outcomes_a, n_bins=n_bins)
    ece_b = _ece(probs_b, outcomes_b, n_bins=n_bins)
    drift = ece_b - ece_a
    return {
        "ece_window_a": ece_a,
        "ece_window_b": ece_b,
        "drift": float(drift) if math.isfinite(drift) else float("nan"),
        "threshold": float(threshold),
        "flag": bool(math.isfinite(drift) and abs(drift) >= threshold),
    }
