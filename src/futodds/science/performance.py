"""PRE-MATCH betting performance and predictability metrics (PL-15).

Slots: 294 ROI (on bankroll), 295 Yield (on stakes), 296 Profit Factor,
297 Maximum Drawdown, 298 realised CLV (re-exported from odds_value),
302 Mutual Information, 305 League Predictability.
ROI and Yield are deliberately different normalisers.
"""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

from futodds.science.batch2_common import ScienceBatch2Error, as_float_array
from futodds.science.indicators_core import shannon_entropy
from futodds.science.odds_value import realized_clv  # slot 298 lives in odds_value.py


def roi_on_bankroll(profit: float, starting_bankroll: float) -> float:
    """Slot 294 — ROI = profit / starting_bankroll. Bankroll must be > 0."""
    if not math.isfinite(profit):
        raise ScienceBatch2Error("profit must be finite")
    if not math.isfinite(starting_bankroll) or starting_bankroll <= 0:
        raise ScienceBatch2Error("starting_bankroll must be finite and > 0")
    return float(profit / starting_bankroll)


def yield_on_stakes(profit: float, total_stakes: float) -> float:
    """Slot 295 — Yield = profit / total_stakes. Distinct from ROI (bankroll base)."""
    if not math.isfinite(profit):
        raise ScienceBatch2Error("profit must be finite")
    if not math.isfinite(total_stakes) or total_stakes <= 0:
        raise ScienceBatch2Error("total_stakes must be finite and > 0")
    return float(profit / total_stakes)


def profit_factor(gross_wins: float, gross_losses: float) -> float:
    """Slot 296 — Profit Factor = gross_wins / gross_losses (both >= 0).

    If gross_losses=0 and gross_wins>0 returns +inf; both 0 returns NaN.
    """
    if not math.isfinite(gross_wins) or gross_wins < 0:
        raise ScienceBatch2Error("gross_wins must be finite and >= 0")
    if not math.isfinite(gross_losses) or gross_losses < 0:
        raise ScienceBatch2Error("gross_losses must be finite and >= 0")
    if gross_losses == 0.0:
        return math.inf if gross_wins > 0 else float("nan")
    return float(gross_wins / gross_losses)


def maximum_drawdown(equity_curve: ArrayLike) -> dict[str, float]:
    """Slot 297 — Maximum Drawdown of an equity (or bankroll) path.

    MDD = max_t (peak_t - equity_t) / peak_t, with peak_t = max_{s≤t} equity_s.
    Also reports the absolute peak-to-trough drop. Empty / non-positive peaks
    that cannot form a ratio return NaN for the relative MDD.
    """
    eq = as_float_array(equity_curve).reshape(-1)
    eq = eq[np.isfinite(eq)]
    if eq.size == 0:
        raise ScienceBatch2Error("equity_curve must contain at least one finite point")
    peak = np.maximum.accumulate(eq)
    abs_dd = peak - eq
    with np.errstate(divide="ignore", invalid="ignore"):
        rel = np.where(peak > 0, abs_dd / peak, np.nan)
    return {
        "max_drawdown_abs": float(np.max(abs_dd)),
        "max_drawdown_rel": float(np.nanmax(rel)) if np.any(np.isfinite(rel)) else float("nan"),
        "n": int(eq.size),
    }


def mutual_information(
    x: ArrayLike,
    y: ArrayLike,
    *,
    n_bins: int = 8,
) -> float:
    """Slot 302 — discrete Mutual Information I(X;Y) from equal-width bins.

    I = Σ_{i,j} p_{ij} log(p_{ij}/(p_i p_j)) in nats, over positive bins.
    Acceptance: I(X;X)>0 for a non-degenerate X; I(X; independent Y) ≈ 0;
    I is symmetric and >= 0 (numerical tolerance 1e-12).
    """
    if not isinstance(n_bins, (int, np.integer)) or n_bins < 2:
        raise ScienceBatch2Error("n_bins must be an integer >= 2")
    xa = as_float_array(x).reshape(-1)
    ya = as_float_array(y).reshape(-1)
    if xa.size != ya.size or xa.size == 0:
        raise ScienceBatch2Error("x and y must be aligned and non-empty")
    mask = np.isfinite(xa) & np.isfinite(ya)
    xa, ya = xa[mask], ya[mask]
    if xa.size == 0:
        return float("nan")
    # Constant series: MI is 0
    if np.allclose(xa, xa[0]) or np.allclose(ya, ya[0]):
        return 0.0
    x_edges = np.linspace(xa.min(), xa.max(), n_bins + 1)
    y_edges = np.linspace(ya.min(), ya.max(), n_bins + 1)
    # ensure unique edges
    if np.any(np.diff(x_edges) <= 0) or np.any(np.diff(y_edges) <= 0):
        return 0.0
    H, _, _ = np.histogram2d(xa, ya, bins=[x_edges, y_edges])
    pxy = H / H.sum()
    px = pxy.sum(axis=1, keepdims=True)
    py = pxy.sum(axis=0, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = pxy / (px @ py)
        term = pxy * np.log(ratio)
    term = np.where((pxy > 0) & np.isfinite(term), term, 0.0)
    mi = float(term.sum())
    return max(0.0, mi)


def league_predictability(
    probability_rows: ArrayLike,
    *,
    base: float = math.e,
) -> dict[str, float]:
    """Slot 305 — League Predictability: 1 - mean normalised entropy of 1X2 rows.

    H_norm = H(p) / log(K). Predictability 1 means degenerate forecasts,
    0 means uniform. Rows with invalid mass are ignored.
    """
    arr = as_float_array(probability_rows)
    if arr.ndim == 1:
        arr = arr.reshape(1, -1)
    if arr.ndim != 2 or arr.shape[1] < 2:
        raise ScienceBatch2Error("probability_rows must be (n_matches, n_classes>=2)")
    k = arr.shape[1]
    hmax = math.log(k) if base == math.e else math.log(k) / math.log(base)
    hs = []
    for row in arr:
        if np.any(~np.isfinite(row)) or np.any(row < 0) or float(row.sum()) <= 0:
            continue
        p = row / row.sum()
        hs.append(shannon_entropy(p, base=base) / hmax if hmax > 0 else float("nan"))
    if not hs:
        return {"mean_normalised_entropy": float("nan"), "predictability": float("nan"), "n": 0}
    mean_h = float(np.mean(hs))
    return {
        "mean_normalised_entropy": mean_h,
        "predictability": float(1.0 - mean_h),
        "n": len(hs),
    }
