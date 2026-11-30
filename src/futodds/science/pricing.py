"""PRE-MATCH odds-pricing surfaces and implied measures (PL-15).

Slots: OP01 fair price surface, OP03 implied intensity, OP04 implied
distribution, OP07 risk-neutral (multiplicative de-vig), OP08 real-world
(Shin). Not Futodds vendor formulas.
"""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

from futodds.science.batch2_common import ScienceBatch2Error, as_float_array
from futodds.science.distributions import independent_poisson_score_matrix
from futodds.science.markets import ScoreMatrix
from futodds.science.odds_value import _devig_probs, synthetic_odds_from_probs
from futodds.science.scoring import devig_shin, fair_odds


def fair_price_surface(
    lambda_home: float,
    lambda_away: float,
    *,
    ou_lines: tuple[float, ...] = (0.5, 1.5, 2.5, 3.5, 4.5),
    max_goals: int = 12,
) -> dict[str, dict[str, float]]:
    """Slot OP01 — Fair Price Surface: fair decimal odds on a grid of O/U lines."""
    mat, tail = independent_poisson_score_matrix(lambda_home, lambda_away, max_goals, renormalize=True)
    sm = ScoreMatrix(mat, tail_mass=tail)
    surface = {}
    for line in ou_lines:
        ou = sm.over_under(line)
        surface[str(line)] = {
            "p_over": ou["over"],
            "p_under": ou["under"],
            "p_push": ou["push"],
            "fair_odds_over": (1.0 / ou["over"]) if ou["over"] > 0 else math.inf,
            "fair_odds_under": (1.0 / ou["under"]) if ou["under"] > 0 else math.inf,
        }
    return surface


def implied_intensity(p_no_event: float, *, horizon: float = 1.0) -> float:
    """Slot OP03 — Implied Intensity: λ = -log(P(no event)) / horizon, P in (0,1]."""
    if not math.isfinite(p_no_event) or p_no_event <= 0 or p_no_event > 1:
        raise ScienceBatch2Error("p_no_event must be in (0, 1]")
    if not math.isfinite(horizon) or horizon <= 0:
        raise ScienceBatch2Error("horizon must be > 0")
    return float(-math.log(p_no_event) / horizon)


def implied_distribution_from_ou_ladder(
    over_odds: ArrayLike,
    lines: ArrayLike,
) -> dict[str, object]:
    """Slot OP04 — Implied Distribution from an Over/Under *ladder*.

    Distinct from OP07 (de-vig of a mutually exclusive market). Given
    decimal Over odds at half-integer lines 0.5, 1.5, ..., convert each
    to an implied P(total > line) via 1/odds (no de-vig across lines —
    each line is a separate binary market) and invert:

        P(N = 0) = 1 - P(N > 0.5)
        P(N = k) = P(N > k-0.5) - P(N > k+0.5)
        P(N >= K_max) = P(N > last_line)

    Probabilities are clipped at 0 and renormalised if tiny negatives
    appear due to non-monotone market ladders; a ``monotone`` flag reports
    whether the raw implied overs were non-increasing.
    """
    o = as_float_array(over_odds).reshape(-1)
    ln = as_float_array(lines).reshape(-1)
    if o.size != ln.size or o.size < 1:
        raise ScienceBatch2Error("over_odds and lines must be aligned and non-empty")
    if np.any(~np.isfinite(o)) or np.any(o <= 1.0):
        raise ScienceBatch2Error("over odds must be finite and > 1")
    if np.any(~np.isfinite(ln)):
        raise ScienceBatch2Error("lines must be finite")
    order = np.argsort(ln)
    ln, o = ln[order], o[order]
    if len(np.unique(ln)) != ln.size:
        raise ScienceBatch2Error("lines must be unique")
    p_over = 1.0 / o
    monotone = bool(np.all(p_over[1:] <= p_over[:-1] + 1e-12))
    # Build integer PMF on 0..ceil(last_line)
    last = int(math.floor(ln[-1] + 0.5))  # for 4.5 -> 5? P(N>4.5)=P(N>=5)
    # Map line L=k+0.5 to P(N >= k+1)
    levels = {}
    for line, po in zip(ln, p_over, strict=True):
        # expect half-integers
        levels[float(line)] = float(po)
    max_k = int(math.floor(max(ln) + 0.5))  # 4.5 -> 5
    # P(N >= k) from the ladder when a matching line k-0.5 exists
    p_ge = np.zeros(max_k + 2, dtype=float)
    p_ge[0] = 1.0
    for k in range(1, max_k + 1):
        line = k - 0.5
        if line in levels:
            p_ge[k] = levels[line]
        else:
            # interpolate in line space between neighbours is avoided; leave 0 and fill later
            p_ge[k] = np.nan
    # Fill missing P(N>=k) by monotone interpolation / carry
    last_finite = 1.0
    for k in range(1, p_ge.size):
        if np.isfinite(p_ge[k]):
            last_finite = p_ge[k]
        else:
            p_ge[k] = last_finite  # undocumented? Better: require complete half-integer ladder
    # Require complete 0.5,1.5,... ladder for a clean inversion
    expected_lines = np.arange(0.5, max(ln) + 1e-9, 1.0)
    if not np.allclose(ln, expected_lines):
        raise ScienceBatch2Error("lines must be a complete half-integer ladder starting at 0.5")
    pmf = np.empty(max_k + 1, dtype=float)
    for k in range(max_k):
        pmf[k] = p_ge[k] - p_ge[k + 1]
    pmf[max_k] = p_ge[max_k]
    raw_min = float(pmf.min())
    pmf = np.clip(pmf, 0.0, None)
    total = float(pmf.sum())
    if total <= 0:
        raise ScienceBatch2Error("ladder inversion produced no mass")
    pmf = pmf / total
    return {
        "pmf": pmf,
        "p_over": p_over,
        "lines": ln,
        "monotone": monotone,
        "raw_min": raw_min,
        "renormalised": bool(raw_min < -1e-12 or abs(total - 1.0) > 1e-8),
    }




def risk_neutral_price(odds: ArrayLike, payoff: ArrayLike) -> dict[str, object]:
    """Slot OP07 — Risk-Neutral Pricing of a contingent payoff.

    Distinct from the already-implemented No-Vig / multiplicative de-vig
    (slot 220), which only returns the measure. This slot *prices* a payoff
    vector q under that measure: price = p_RN · q, and reports the edge
    versus a quoted price if supplied later by the caller.

    Acceptance: a sure payoff of 1 on every outcome is priced at 1;
    pricing is linear in the payoff; the RN probabilities still sum to 1.
    """
    o = as_float_array(odds).reshape(-1)
    q = as_float_array(payoff).reshape(-1)
    if o.size != q.size or o.size < 2:
        raise ScienceBatch2Error("odds and payoff must be aligned and have length >= 2")
    if np.any(~np.isfinite(o)) or np.any(o <= 1.0):
        raise ScienceBatch2Error("odds must be finite and > 1")
    if np.any(~np.isfinite(q)):
        raise ScienceBatch2Error("payoff must be finite")
    implied = 1.0 / o
    p = implied / implied.sum()
    price = float(p @ q)
    return {
        "price": price,
        "probabilities": p,
        "overround": float(implied.sum() - 1.0),
        "payoff": q,
        "measure": "multiplicative_risk_neutral",
    }


def real_world_from_odds(odds: ArrayLike) -> dict[str, object]:
    """Slot OP08 — Real-World Probability Model: Shin de-vig of a book.

    Distinct from OP07 (multiplicative / risk-neutral). Shin (1993) adjusts
    for favourite-longshot / insider trading via z.
    """
    result = devig_shin(odds)
    p = np.asarray(result["probabilities"], dtype=float)
    return {
        "probabilities": p,
        "z": float(result.get("z", result.get("shin_z", np.nan))),
        "fair_odds": 1.0 / p,
        "measure": "shin_real_world",
        "method": result.get("method", "shin"),
    }
