"""Coherent PRE-MATCH market engines built on score matrices and rates.

Technical implementations only. LIVE engines are intentionally absent.
"""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Iterable, Literal

import numpy as np
from numpy.typing import ArrayLike, NDArray

from futodds.science.distributions import (
    CS_LABELS,
    correct_score_grid_from_matrix,
    correct_score_outcome_index,
    independent_negative_binomial_score_matrix,
    score_matrix_from_lambdas,
    team_goal_pmf,
)
from futodds.science.markets import ScoreMatrix
from futodds.science.scoring import devig_multiplicative, devig_power, devig_shin


class EngineError(ValueError):
    """Invalid engine input."""


def _finite_lam(lambda_home: float, lambda_away: float) -> None:
    if not math.isfinite(lambda_home) or not math.isfinite(lambda_away) or lambda_home < 0 or lambda_away < 0:
        raise EngineError("lambdas must be finite and >= 0")


def goal_probability_engine(
    lambda_home: float,
    lambda_away: float,
    *,
    model: Literal["independent_poisson", "dixon_coles", "negbin"] = "dixon_coles",
    rho: float = 0.0,
    alpha: float = 0.0,
    max_goals: int = 8,
) -> dict[str, float]:
    """P(total goals over lines 0.5..4.5) plus BTTS and 1X2 from a score model."""
    sm = prematch_score_matrix(
        lambda_home, lambda_away, model=model, rho=rho, alpha=alpha, max_goals=max_goals
    )
    out: dict[str, float] = {}
    out.update({f"1x2_{k}": v for k, v in sm.one_x_two().items()})
    for line in (0.5, 1.5, 2.5, 3.5, 4.5):
        ou = sm.over_under(line)
        out[f"over_{line}"] = ou["over"]
        out[f"under_{line}"] = ou["under"]
    out.update({f"btts_{k}": v for k, v in sm.btts().items()})
    return out


def prematch_score_matrix(
    lambda_home: float,
    lambda_away: float,
    *,
    model: str = "dixon_coles",
    rho: float = 0.0,
    alpha: float = 0.0,
    alpha_home: float | None = None,
    alpha_away: float | None = None,
    max_goals: int = 8,
) -> ScoreMatrix:
    _finite_lam(lambda_home, lambda_away)
    if model == "negbin":
        ah = alpha if alpha_home is None else alpha_home
        aa = alpha if alpha_away is None else alpha_away
        mat, tail = independent_negative_binomial_score_matrix(
            lambda_home, lambda_away, ah, aa, max_goals=max_goals, renormalize=True
        )
        return ScoreMatrix(matrix=mat, tail_mass=tail, model="negbin")
    mat, tail = score_matrix_from_lambdas(
        lambda_home,
        lambda_away,
        model=model,  # type: ignore[arg-type]
        rho=rho,
        max_goals=max_goals,
        renormalize=True,
    )
    return ScoreMatrix(matrix=mat, tail_mass=tail, model=model)


def correct_score_engine(
    lambda_home: float,
    lambda_away: float,
    *,
    model: str = "dixon_coles",
    rho: float = 0.0,
    alpha: float = 0.0,
    max_goals: int = 8,
    top_n: int | None = None,
) -> dict[str, float]:
    """Return the 28 score bins, or rank a subset without rescaling its mass."""
    if top_n is not None and (isinstance(top_n, (bool, np.bool_))
            or not isinstance(top_n, (int, np.integer)) or not 1 <= top_n <= len(CS_LABELS)):
        raise EngineError("top_n must be an integer within the correct-score grid")
    sm = prematch_score_matrix(
        lambda_home, lambda_away, model=model, rho=rho, alpha=alpha, max_goals=max_goals
    )
    grid = correct_score_grid_from_matrix(sm.matrix)
    ordered = [(label, float(p)) for label, p in zip(CS_LABELS, grid, strict=True)]
    if top_n is not None:
        # Stable ties follow the published order of the 28 categories.
        ordered.sort(key=lambda result: -result[1])
        ordered = ordered[:top_n]
    return dict(ordered)


def team_goal_engine(mu: float, *, model: str = "poisson", alpha: float = 0.0, max_goals: int = 8) -> dict[str, float]:
    p = team_goal_pmf(mu, model=model if model != "gamma_poisson" else "negbin", alpha=alpha, max_goals=max_goals)
    return {str(k): float(p[k]) for k in range(p.size)} | {"p_over_0.5": float(1.0 - p[0]), "p_over_1.5": float(1.0 - p[0] - (p[1] if p.size > 1 else 0.0))}


def joint_probability_engine(score_matrix: ScoreMatrix) -> dict[str, object]:
    """Bundle 1X2, O/U, BTTS, CS grid and a simple consistency report."""
    cs = correct_score_grid_from_matrix(score_matrix.matrix)
    return {
        "one_x_two": score_matrix.one_x_two(),
        "over_under_2.5": score_matrix.over_under(2.5),
        "btts": score_matrix.btts(),
        "correct_score": {lab: float(p) for lab, p in zip(CS_LABELS, cs)},
        "consistency": score_matrix.consistency_report(),
    }


def extreme_event_engine(score_matrix: ScoreMatrix, *, threshold: int = 5) -> dict[str, float]:
    """P(home>=thr), P(away>=thr), P(total>=thr), P(goal difference >= thr)."""
    mat = score_matrix.matrix
    ii = np.arange(mat.shape[0])[:, None]
    jj = np.arange(mat.shape[1])[None, :]
    return {
        "home_ge_threshold": float(mat[ii[:, 0] >= threshold, :].sum()) if mat.shape[0] > threshold else 0.0,
        "away_ge_threshold": float(mat[:, jj[0] >= threshold].sum()) if mat.shape[1] > threshold else 0.0,
        "total_ge_threshold": float(mat[(ii + jj) >= threshold].sum()),
        "abs_diff_ge_threshold": float(mat[np.abs(ii - jj) >= threshold].sum()),
        "threshold": float(threshold),
    }


def uncertainty_from_lambda(
    lambda_home: float,
    lambda_away: float,
    se_home: float,
    se_away: float,
    *,
    n_draws: int = 200,
    seed: int = 20261130,
    max_goals: int = 8,
) -> dict[str, float]:
    """Monte Carlo 1X2 uncertainty under independent Gaussian lambda noise (truncated at 0)."""
    _finite_lam(lambda_home, lambda_away)
    if se_home < 0 or se_away < 0:
        raise EngineError("standard errors must be >= 0")
    rng = np.random.default_rng(seed)
    lh = np.clip(rng.normal(lambda_home, se_home, size=n_draws), 0, None)
    la = np.clip(rng.normal(lambda_away, se_away, size=n_draws), 0, None)
    ph = np.empty(n_draws)
    pd = np.empty(n_draws)
    pa = np.empty(n_draws)
    for i in range(n_draws):
        sm = prematch_score_matrix(float(lh[i]), float(la[i]), model="independent_poisson", max_goals=max_goals)
        o = sm.one_x_two()
        ph[i], pd[i], pa[i] = o["home"], o["draw"], o["away"]
    return {
        "p_home_mean": float(ph.mean()),
        "p_draw_mean": float(pd.mean()),
        "p_away_mean": float(pa.mean()),
        "p_home_std": float(ph.std(ddof=1)),
        "p_draw_std": float(pd.std(ddof=1)),
        "p_away_std": float(pa.std(ddof=1)),
        "n_draws": float(n_draws),
    }


def market_probability_book(odds: ArrayLike) -> dict[str, object]:
    """Multiplicative, Shin and power de-vig of a single mutually exclusive market."""
    return {
        "multiplicative": devig_multiplicative(odds),
        "shin": devig_shin(odds),
        "power": devig_power(odds),
    }


def empirical_baseline_probs(counts: ArrayLike, *, alpha: float = 1.0) -> NDArray[np.floating]:
    """Dirichlet-smoothed empirical frequencies (alpha is the prior pseudo-count)."""
    c = np.asarray(counts, dtype=float)
    if np.any(c < 0) or not np.all(np.isfinite(c)):
        raise EngineError("counts must be finite and >= 0")
    if alpha < 0:
        raise EngineError("alpha must be >= 0")
    p = c + alpha
    s = float(p.sum())
    if s <= 0:
        raise EngineError("smoothed counts have zero mass")
    return p / s


def half_time_over_from_rates(lambda_ht_home: float, lambda_ht_away: float, line: float = 0.5) -> dict[str, float]:
    """Independent Poisson HT totals for a half-integer line."""
    sm = prematch_score_matrix(lambda_ht_home, lambda_ht_away, model="independent_poisson", max_goals=8)
    return sm.over_under(line)



def kelly_fraction(probability: float, decimal_odds: float, *, fraction: float = 1.0) -> float:
    """Kelly stake as a fraction of bankroll: f* = p - (1-p)/(odds-1), scaled.

    Returns 0 if the edge is non-positive. ``fraction`` in (0, 1] implements
    fractional Kelly (0.5 = half Kelly). This is a mathematical identity, not
    an authorization to wager real money.
    """
    if not math.isfinite(probability) or not (0 <= probability <= 1):
        raise EngineError("probability must be in [0, 1]")
    if not math.isfinite(decimal_odds) or decimal_odds <= 1:
        raise EngineError("decimal odds must be > 1")
    if not math.isfinite(fraction) or fraction <= 0 or fraction > 1:
        raise EngineError("fraction must be in (0, 1]")
    b = decimal_odds - 1.0
    loss_term = (1.0 - probability) / b
    edge = probability - loss_term
    if abs(edge) <= 1e-12 * max(probability, loss_term):
        # Near break-even, preserve the sign of the actual float64 inputs.
        p_exact = Fraction(float(probability))
        d_exact = Fraction(float(decimal_odds))
        edge = float((p_exact * d_exact - 1) / (d_exact - 1))
    return float(max(0.0, fraction * edge))


def expected_points(p_home: float, p_draw: float, p_away: float) -> dict[str, float]:
    """Expected league points (3/1/0) for home and away from a 1X2 distribution."""
    vals = [p_home, p_draw, p_away]
    if any(not math.isfinite(v) or v < 0 for v in vals):
        raise EngineError("1X2 probabilities must be finite and >= 0")
    scale = max(vals)
    if scale <= 0:
        raise EngineError("1X2 probabilities have zero mass")
    masses = [v / scale for v in vals]
    total = math.fsum(masses)
    ph, pd, pa = (v / total for v in masses)
    return {"home_xpts": 3.0 * ph + 1.0 * pd, "away_xpts": 3.0 * pa + 1.0 * pd, "draw_p": pd}
