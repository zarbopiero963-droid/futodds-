"""PRE-MATCH rating, ranking, H2H, momentum and luck models (PL-15).

Standard statistical constructions. Not Futodds vendor formulas.
Slots: 41, 42, 46, 47, 57, 58, 59, 60, 62, 64.
"""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.stats import norm

from futodds.science.batch2_common import (
    ScienceBatch2Error,
    as_float_array,
)


def _gaussian_weights(prior_variance: float, noise: float) -> tuple[float, float, float]:
    """Return observation weight, prior weight, and posterior variance."""
    if prior_variance >= noise:
        ratio = noise / prior_variance
        total = 1.0 + ratio
        return 1.0 / total, ratio / total, noise / total
    ratio = prior_variance / noise
    total = 1.0 + ratio
    return ratio / total, 1.0 / total, prior_variance / total


def _gaussian_level(prior: float, observed: float, gain: float, keep: float) -> float:
    diff = observed - prior
    if not math.isfinite(diff):
        return math.fsum((gain * observed, keep * prior))
    if gain <= keep:
        return prior + gain * diff
    return observed - keep * diff


def kalman_filter_team_strength(
    observations: ArrayLike,
    *,
    process_variance: float = 0.01,
    observation_variance: float = 1.0,
    initial_mean: float = 0.0,
    initial_variance: float = 1.0,
) -> dict[str, NDArray[np.floating]]:
    """Scalar local-level Kalman filter (slots 41 State-Space, 42 Kalman).

    State: x_t = x_{t-1} + w_t,  y_t = x_t + v_t,
    with Var(w)=Q, Var(v)=R. Observations may be historical goal
    differences or log-rate residuals (PRE-MATCH, finished matches only).
    NaN observations skip the update (predict-only step).
    """
    y = as_float_array(observations).reshape(-1)
    if y.size == 0 or np.isinf(y).any():
        raise ScienceBatch2Error("observations must be non-empty and cannot contain infinity")
    for name, value in (
        ("process_variance", process_variance),
        ("observation_variance", observation_variance),
        ("initial_variance", initial_variance),
    ):
        if not math.isfinite(value) or value <= 0:
            raise ScienceBatch2Error(f"{name} must be finite and > 0")
    if not math.isfinite(initial_mean):
        raise ScienceBatch2Error("initial_mean must be finite")

    n = y.size
    means = np.empty(n, dtype=float)
    variances = np.empty(n, dtype=float)
    x = float(initial_mean)
    p = float(initial_variance)
    q = float(process_variance)
    r = float(observation_variance)
    for t in range(n):
        # Predict
        p = p + q
        if not math.isfinite(p):
            raise ScienceBatch2Error("predicted variance is outside float range")
        if np.isnan(y[t]):
            means[t] = x
            variances[t] = p
            continue
        gain, keep, p = _gaussian_weights(p, r)
        x = _gaussian_level(x, float(y[t]), gain, keep)
        means[t] = x
        variances[t] = p
    return {
        "filtered_mean": means,
        "filtered_variance": variances,
        "latest_mean": np.array([means[-1]], dtype=float),
        "latest_variance": np.array([variances[-1]], dtype=float),
    }


def state_space_team_strength(
    observations: ArrayLike,
    *,
    level_process_variance: float = 0.01,
    slope_process_variance: float = 0.001,
    observation_variance: float = 1.0,
    initial_level: float = 0.0,
    initial_slope: float = 0.0,
    initial_level_variance: float = 1.0,
    initial_slope_variance: float = 0.25,
) -> dict[str, NDArray[np.floating]]:
    """Slot 41 — local linear trend state-space team strength (2-state).

    Distinct from slot 42 (scalar local-level Kalman). The latent state is
    (level, slope) with transition

        level_t = level_{t-1} + slope_{t-1} + w_level
        slope_t = slope_{t-1} + w_slope
        y_t     = level_t + v_t

    Acceptance: a linear observation series is recovered in the level with
    a matching slope; NaN observations skip the update; posterior variances
    stay positive and finite.
    """
    y = as_float_array(observations).reshape(-1)
    if y.size == 0 or np.isinf(y).any():
        raise ScienceBatch2Error("observations must be non-empty and cannot contain infinity")
    for name, value in (
        ("level_process_variance", level_process_variance),
        ("slope_process_variance", slope_process_variance),
        ("observation_variance", observation_variance),
        ("initial_level_variance", initial_level_variance),
        ("initial_slope_variance", initial_slope_variance),
    ):
        if not math.isfinite(value) or value <= 0:
            raise ScienceBatch2Error(f"{name} must be finite and > 0")
    if not math.isfinite(initial_level) or not math.isfinite(initial_slope):
        raise ScienceBatch2Error("initial level and slope must be finite")

    # State: [level, slope]
    F = np.array([[1.0, 1.0], [0.0, 1.0]])
    Q = np.diag([level_process_variance, slope_process_variance])
    R = float(observation_variance)
    x = np.array([initial_level, initial_slope], dtype=float)
    P = np.diag([initial_level_variance, initial_slope_variance])

    n = y.size
    levels = np.empty(n, dtype=float)
    slopes = np.empty(n, dtype=float)
    level_var = np.empty(n, dtype=float)
    for t in range(n):
        x = F @ x
        P = F @ P @ F.T + Q
        if not np.isfinite(P).all() or not np.isfinite(x).all():
            raise ScienceBatch2Error("predicted state is outside float range")
        if np.isnan(y[t]):
            levels[t] = x[0]
            slopes[t] = x[1]
            level_var[t] = P[0, 0]
            continue
        prior_var, cross, slope_var = float(P[0, 0]), float(P[0, 1]), float(P[1, 1])
        gain, keep, post_var = _gaussian_weights(prior_var, R)
        scale = max(prior_var, R)
        slope_gain = (cross / scale) / (1.0 + min(prior_var, R) / scale)
        prior_level, observation = float(x[0]), float(y[t])
        if slope_gain != 0.0:
            innovation = observation - prior_level
            increment = (slope_gain * innovation if math.isfinite(innovation)
                         else math.fsum((slope_gain * observation, -slope_gain * prior_level)))
            x[1] = float(x[1]) + increment
        x[0] = _gaussian_level(prior_level, observation, gain, keep)
        post_cross = cross * keep
        post_slope = slope_var - slope_gain * cross
        # A true posterior covariance is positive semidefinite; do not
        # silently accept a material negative variance or nonfinite state.
        if (post_slope < -8.0 * math.ulp(slope_var)
                or not math.isfinite(post_slope) or not np.isfinite(x).all()):
            raise ScienceBatch2Error("posterior state is outside float range")
        P = np.array([[post_var, post_cross], [post_cross, max(0.0, post_slope)]])
        levels[t] = x[0]
        slopes[t] = x[1]
        level_var[t] = max(P[0, 0], 0.0)
    return {
        "filtered_level": levels,
        "filtered_slope": slopes,
        "level_variance": level_var,
        "latest_level": np.array([levels[-1]], dtype=float),
        "latest_slope": np.array([slopes[-1]], dtype=float),
    }


def plackett_luce_pairwise_probs(strengths: ArrayLike) -> NDArray[np.floating]:
    """Plackett–Luce / Bradley–Terry pairwise P(i beats j) = λ_i / (λ_i+λ_j) (slot 46).

    ``strengths`` must be strictly positive. Returns an n×n matrix with
    zeros on the diagonal (a team is not compared with itself).
    """
    lam = as_float_array(strengths).reshape(-1)
    if lam.size < 2:
        raise ScienceBatch2Error("need at least two strengths")
    if np.any(~np.isfinite(lam)) or np.any(lam <= 0):
        raise ScienceBatch2Error("Plackett-Luce strengths must be finite and > 0")
    # Scaling by the larger strength preserves ratios even when the sum
    # would overflow; do not form the complement by subtracting from one.
    pair_scale = np.maximum(lam[:, None], lam[None, :])
    left = lam[:, None] / pair_scale
    right = lam[None, :] / pair_scale
    probs = left / (left + right)
    np.fill_diagonal(probs, 0.0)
    return probs


def ordinal_thurstone_probs(
    ratings: ArrayLike,
    *,
    scale: float = 1.0,
) -> NDArray[np.floating]:
    """Thurstone–Mosteller / ordinal probit P(i > j) = Φ((s_i-s_j)/(scale√2)) (slot 47).

    ``scale`` is the intra-team Gaussian noise σ > 0. Diagonal is zero.
    """
    s = as_float_array(ratings).reshape(-1)
    if s.size < 2:
        raise ScienceBatch2Error("need at least two ratings")
    if np.any(~np.isfinite(s)):
        raise ScienceBatch2Error("ratings must be finite")
    if not math.isfinite(scale) or scale <= 0:
        raise ScienceBatch2Error("scale must be finite and > 0")
    left, right = s[:, None], s[None, :]
    with np.errstate(over="ignore"):
        delta = left - right
        z = delta / scale
        overflow = np.isinf(delta)
        if np.any(overflow):
            # Overflow on subtraction requires opposite signs. Scaling
            # first cannot introduce inf−inf for those cells.
            i, j = np.nonzero(overflow)
            z[i, j] = s[i] / scale - s[j] / scale
    diff = z / math.sqrt(2.0)
    probs = norm.cdf(diff)
    np.fill_diagonal(probs, 0.0)
    return probs


def h2h_model(
    home_wins: int,
    draws: int,
    away_wins: int,
    *,
    prior: float = 1.0,
) -> NDArray[np.floating]:
    """Dirichlet-smoothed H2H 1X2 frequencies (slot 57).

    posterior mean = (counts + prior) / (n + 3 prior). ``prior`` > 0 is a
    symmetric Dirichlet pseudo-count (Jeffreys = 0.5, uniform = 1).
    """
    counts = np.array([home_wins, draws, away_wins], dtype=float)
    if np.any(counts < 0) or not np.all(np.isfinite(counts)):
        raise ScienceBatch2Error("H2H counts must be finite and >= 0")
    if np.any(counts != np.floor(counts)):
        raise ScienceBatch2Error("H2H counts must be integers")
    if not math.isfinite(prior) or prior <= 0:
        raise ScienceBatch2Error("prior must be finite and > 0")
    scale = max(float(counts.max()), prior)
    post = counts / scale + prior / scale
    return post / post.sum()


def weighted_h2h(
    outcomes: ArrayLike,
    ages: ArrayLike,
    *,
    half_life: float = 365.0,
    prior: float = 1.0,
) -> NDArray[np.floating]:
    """Time-decayed H2H 1X2 (slot 58).

    ``outcomes`` are 0=home, 1=draw, 2=away for finished historical meetings.
    ``ages`` are days before the target kickoff (must be >= 0, no future).
    """
    y = as_float_array(outcomes).reshape(-1)
    age = as_float_array(ages).reshape(-1)
    if y.size != age.size:
        raise ScienceBatch2Error("outcomes and ages must have the same length")
    if np.any(~np.isin(y, [0.0, 1.0, 2.0])):
        raise ScienceBatch2Error("outcomes must be 0 (H), 1 (D) or 2 (A)")
    if np.any((age < 0) | np.isinf(age)):
        raise ScienceBatch2Error("ages must be nonnegative and finite or missing")
    if not math.isfinite(half_life) or half_life <= 0:
        raise ScienceBatch2Error("half_life must be finite and > 0")
    if not math.isfinite(prior) or prior <= 0:
        raise ScienceBatch2Error("prior must be finite and > 0")
    # Scale the *logarithms* relative to a maximum before exponentiating; even
    # subnormal priors can have a meaningful competitor below the float floor.
    log_prior = math.log(prior)
    acc = np.full(3, log_prior)
    valid = ~np.isnan(age)
    with np.errstate(over="ignore", under="ignore"):
        log_weights = -(age[valid] / half_life) * math.log(2.0)
        np.logaddexp.at(acc, y[valid].astype(int), log_weights)
        mass = np.exp(acc - acc.max())
    return mass / mass.sum()


def ewma_series(values: ArrayLike, *, span: int) -> float:
    """Last EWMA value of a finished-match series (oldest first)."""
    if (isinstance(span, (bool, np.bool_)) or not isinstance(span, (int, np.integer))
            or span < 1):
        raise ScienceBatch2Error("span must be an integer >= 1")
    try:
        alpha = 2.0 / (int(span) + 1.0)
    except OverflowError as exc:
        raise ScienceBatch2Error("span exceeds float range") from exc
    arr = as_float_array(values).reshape(-1)
    arr = arr[np.isfinite(arr)]
    if arr.size == 0:
        return float("nan")
    level = float(arr[0])
    for x in arr[1:]:
        value = float(x)
        updated = alpha * value + (1.0 - alpha) * level
        level = max(min(value, level), min(max(value, level), updated))
    return level


def goal_momentum(goals: ArrayLike, *, span: int = 5) -> float:
    """EWMA of historical goals scored (slot 59)."""
    arr = as_float_array(goals)
    if np.any(arr[np.isfinite(arr)] < 0):
        raise ScienceBatch2Error("goals cannot be negative")
    return ewma_series(goals, span=span)


def momentum_model(results: ArrayLike, *, span: int = 5) -> float:
    """EWMA of historical match points or scores in [0, 3] or [0, 1] (slot 60)."""
    arr = as_float_array(results)
    clean = arr[np.isfinite(arr)]
    if np.any((clean < 0) | (clean > 3)):
        raise ScienceBatch2Error("match points or scores must be in [0, 3]")
    return ewma_series(arr, span=span)


def actual_points_vs_xpts_gap(actual_points: float, expected_points: float) -> float:
    """Slot 64 — raw signed gap actual points − expected points (xPTS).

    Acceptance: gap(5, 5)=0; gap is linear in actual and in −expected;
    non-finite inputs return NaN (no silent zero).
    """
    if not math.isfinite(actual_points) or not math.isfinite(expected_points):
        return float("nan")
    return float(actual_points - expected_points)


def luck_index(
    actual_points: float,
    expected_points: float,
    *,
    n_matches: int,
    points_variance: float | None = None,
    p_win: float | None = None,
    p_draw: float | None = None,
    p_loss: float | None = None,
) -> float:
    """Slot 62 — standardised luck: (actual − xPTS) / sqrt(n * Var(points)).

    Distinct from slot 64 (raw gap). Variance is either supplied or computed
    from a 3/1/0 outcome distribution: Var = E[pts^2] − E[pts]^2 with
    E[pts]=3 p_win + p_draw. If probabilities are omitted, a documented
    laboratory default Var=2.0 (typical 1X2 points variance) is used.

    The sign follows the raw gap. Doubling n with the same gap scales it
    by 1/sqrt(2); doubling both n and the gap scales it by sqrt(2).
    Zero variance returns NaN; an invalid n is rejected.
    """
    gap = actual_points_vs_xpts_gap(actual_points, expected_points)
    if not math.isfinite(gap):
        return float("nan")
    if (isinstance(n_matches, (bool, np.bool_)) or
            not isinstance(n_matches, (int, np.integer)) or n_matches < 1):
        raise ScienceBatch2Error("n_matches must be an integer >= 1")
    if p_win is not None or p_draw is not None or p_loss is not None:
        vals = [p_win, p_draw, p_loss]
        if any(v is None or not math.isfinite(v) or v < 0 for v in vals):
            raise ScienceBatch2Error("p_win, p_draw, p_loss must all be finite and >= 0")
        scale = max(vals)
        if scale <= 0:
            return float("nan")
        scaled = [v / scale for v in vals]
        total = math.fsum(scaled)
        pw, pd, pl = (v / total for v in scaled)
        # Pairwise squared differences avoid cancellation in E[X^2]-E[X]^2.
        var = math.fsum((4.0 * pw * pd, 9.0 * pw * pl, pd * pl))
    elif points_variance is not None:
        if not math.isfinite(points_variance) or points_variance < 0:
            raise ScienceBatch2Error("points_variance must be finite and >= 0")
        var = float(points_variance)
    else:
        var = 2.0  # documented laboratory default, not a vendor constant
    try:
        denom = math.sqrt(int(n_matches)) * math.sqrt(var)
    except OverflowError as exc:
        raise ScienceBatch2Error("n_matches exceeds float range") from exc
    if denom <= 0:
        return float("nan")
    return float(gap / denom)
