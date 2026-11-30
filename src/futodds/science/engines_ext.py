"""Additional PRE-MATCH probabilistic engines (PL-15).

Slots: PB04 Timing (interval first-goal book), PB05 Corners, PB06 Cards,
PB07 Shots, PB09 Comeback, PB10 Score-state transitions, PB13 Goal sequences
(the last lives in timing.goal_sequence_engine).
"""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import NDArray

from futodds.science.batch2_common import ScienceBatch2Error
from futodds.science.distributions import independent_poisson_score_matrix, poisson_pmf, poisson_pmf_range
from futodds.science.markets import ScoreMatrix
from futodds.science.timing import DEFAULT_HT_SHARE, goal_timing_model, period_lambdas


def timing_probability_engine(
    lambda_home: float,
    lambda_away: float,
    *,
    edges_minutes: tuple[float, ...] = (0.0, 15.0, 30.0, 45.0, 60.0, 75.0, 90.0),
    match_length: float = 90.0,
) -> dict[str, object]:
    """Slot PB04 — Timing Probability Engine: first-goal *interval* probabilities.

    Distinct from slot 35 (a CDF / competing-risk report at a single t):
    this engine returns P(first goal in [t_i, t_{i+1})) for a documented
    partition of the match, which must sum (with P(scoreless)) to 1.
    """
    edges = list(edges_minutes)
    if len(edges) < 2 or any(edges[i] >= edges[i + 1] for i in range(len(edges) - 1)):
        raise ScienceBatch2Error("edges_minutes must be strictly increasing")
    if edges[0] != 0.0:
        raise ScienceBatch2Error("the first edge must be 0")
    cdfs = [goal_timing_model(lambda_home, lambda_away, t, match_length=match_length) for t in edges]
    intervals = {}
    for i in range(len(edges) - 1):
        key = f"{edges[i]:g}-{edges[i+1]:g}"
        intervals[key] = {
            "p_any_first": cdfs[i + 1]["p_any_goal"] - cdfs[i]["p_any_goal"],
            "p_home_first": cdfs[i + 1]["p_home_scores_first"] - cdfs[i]["p_home_scores_first"],
            "p_away_first": cdfs[i + 1]["p_away_scores_first"] - cdfs[i]["p_away_scores_first"],
        }
    p_scoreless = cdfs[-1]["p_still_scoreless"]
    return {
        "intervals": intervals,
        "p_scoreless": p_scoreless,
        "edges_minutes": edges,
    }


def _count_engine(expected: float, lines: tuple[float, ...], *, max_k: int = 20) -> dict[str, object]:
    if not math.isfinite(expected) or expected < 0:
        raise ScienceBatch2Error("expected count must be finite and >= 0")
    if not lines:
        raise ScienceBatch2Error("at least one line is required")
    line_max = max(float(x) for x in lines)
    # Truncation must sit well above every line and the Poisson mean, otherwise
    # the residual tail is incorrectly assigned as "over" for every line.
    need = max(
        int(max_k),
        int(math.ceil(max(line_max, 0.0))) + 40,
        int(math.ceil(expected + 12.0 * math.sqrt(expected + 1.0))) + 5,
    )
    pmf = poisson_pmf_range(expected, need)
    # tail
    tail = max(0.0, 1.0 - float(pmf.sum()))
    book = {}
    for line in lines:
        if not math.isfinite(line):
            raise ScienceBatch2Error("lines must be finite")
        p_over = 0.0
        p_under = 0.0
        p_push = 0.0
        for k, p in enumerate(pmf):
            if k > line:
                p_over += float(p)
            elif k < line:
                p_under += float(p)
            else:
                p_push += float(p)
        # tail is all k > max_k, hence over any typical football line
        p_over += tail
        book[str(line)] = {"over": p_over, "under": p_under, "push": p_push}
    return {"lambda": float(expected), "pmf": pmf, "tail": tail, "over_under": book}


def corner_probability_engine(
    expected_corners: float,
    *,
    lines: tuple[float, ...] = (8.5, 9.5, 10.5, 11.5),
) -> dict[str, object]:
    """Slot PB05 — Corner Probability Engine: Poisson totals book on corner lines."""
    return _count_engine(expected_corners, lines)


def card_probability_engine(
    expected_cards: float,
    *,
    lines: tuple[float, ...] = (3.5, 4.5, 5.5),
) -> dict[str, object]:
    """Slot PB06 — Card Probability Engine: Poisson totals book on card lines."""
    return _count_engine(expected_cards, lines)


def shot_probability_engine(
    expected_shots: float,
    *,
    lines: tuple[float, ...] = (20.5, 24.5, 28.5),
) -> dict[str, object]:
    """Slot PB07 — Shot Probability Engine: Poisson totals book on shot lines."""
    return _count_engine(expected_shots, lines)


def comeback_probability_engine(
    lambda_home: float,
    lambda_away: float,
) -> dict[str, float]:
    """Slot PB09 — Comeback Probability: P(side wins after conceding the first goal).

    Under competing homogeneous Poisson processes, P(home wins | away scored
    first) equals P(home eventually outscores away starting from 0-1), which
    is P(H-A ≥ 2) for the remaining full-match rates? Careful: first-goal
    time is random. A standard closed form for independent Poissons over a
    fixed horizon, *ignoring the consumed time* (PRE-MATCH kickoff
    counterfactual, documented approximation AVAILABILITY_ESTIMATED), is:

        start from (0,1) with the original lambdas over the full match
        (upper bound / conservative, because remaining time is shorter).

    We also report the tighter 'memoryless remaining-time integral' used
    in slot 215 style: numerically integrate over first-goal time the
    probability that home still wins from (0,1) in remaining time.

    The primary reported value is the *integral* form. The 90-minute
    conservative matrix is returned as a sensitivity companion.
    """
    for name, value in ("lambda_home", lambda_home), ("lambda_away", lambda_away):
        if not math.isfinite(value) or value < 0:
            raise ScienceBatch2Error(f"{name} must be finite and >= 0")

    def _p_home_win_from_01(lh: float, la: float, horizon_frac: float, max_goals: int = 10) -> float:
        mat, _ = independent_poisson_score_matrix(lh * horizon_frac, la * horizon_frac, max_goals, renormalize=True)
        # start 0-1 so FT is (h, 1+a); home wins if h > 1+a
        p = 0.0
        for i in range(mat.shape[0]):
            for j in range(mat.shape[1]):
                if i > 1 + j:
                    p += float(mat[i, j])
        return p

    # Conservative: full remaining match after a hypothetical 0' first goal.
    conservative = _p_home_win_from_01(lambda_home, lambda_away, 1.0)
    # Integral over first-goal time given away scores first (t ~ Exp(Λ) | t<1)
    total = lambda_home + lambda_away
    if total == 0:
        integral = 0.0
    else:
        xs, ws = np.polynomial.legendre.leggauss(16)
        t_nodes = 0.5 * (xs + 1.0)
        w_nodes = 0.5 * ws
        denom = 1.0 - math.exp(-total)
        acc = 0.0
        for t, w in zip(t_nodes, w_nodes, strict=True):
            dens = total * math.exp(-total * t)
            acc += w * dens * _p_home_win_from_01(lambda_home, lambda_away, 1.0 - float(t))
        integral = acc / denom if denom > 0 else 0.0
    # Symmetric for away comeback
    # reuse by swapping
    return {
        "p_home_comeback": float(min(1.0, max(0.0, integral))),
        "p_home_comeback_conservative": float(conservative),
        "availability": "COUNTERFACTUAL_REMAINING_TIME_INTEGRAL",
    }


def score_transition_engine(
    lambda_home: float,
    lambda_away: float,
    *,
    interval_share: float = 0.5,
    max_goals: int = 6,
) -> NDArray[np.floating]:
    """Slot PB10 — Score Transition Engine: kernel P(score after interval | current).

    States are flattened (h, a) with h,a in 0..max_goals. The transition
    adds an independent-Poisson increment with rates * interval_share.
    Distinct from slot 33 (a single HT→FT conditional matrix for one HT score).
    """
    if not math.isfinite(interval_share) or not (0.0 < interval_share <= 1.0):
        raise ScienceBatch2Error("interval_share must be in (0, 1]")
    for name, value in ("lambda_home", lambda_home), ("lambda_away", lambda_away):
        if not math.isfinite(value) or value < 0:
            raise ScienceBatch2Error(f"{name} must be finite and >= 0")
    inc, _ = independent_poisson_score_matrix(
        lambda_home * interval_share, lambda_away * interval_share, max_goals, renormalize=True
    )
    k = max_goals + 1
    n = k * k
    ker = np.zeros((n, n), dtype=float)
    for h0 in range(k):
        for a0 in range(k):
            src = h0 * k + a0
            for dh in range(k):
                for da in range(k):
                    h1, a1 = h0 + dh, a0 + da
                    if h1 >= k or a1 >= k:
                        # mass that would leave the grid stays in the clipped cell
                        h1 = min(h1, k - 1)
                        a1 = min(a1, k - 1)
                    ker[src, h1 * k + a1] += inc[dh, da]
    # Renormalise rows (clipping may concentrate the tail)
    row_sum = ker.sum(axis=1, keepdims=True)
    ker = np.divide(ker, row_sum, out=np.zeros_like(ker), where=row_sum > 0)
    return ker
