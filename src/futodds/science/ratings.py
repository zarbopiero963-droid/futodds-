"""Time-decayed form, Elo, and attack-defence strength ratings.

All methods are proprietary FUTODDS implementations of classical techniques.
They are NOT_TRAINED / NOT_VALIDATED and are not Futodds vendor formulas.

Temporal no-leakage rule: only observations with age >= 0 (strictly prior to,
or at, the declared cutoff) may enter a PRE-MATCH feature.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from sys import float_info

import numpy as np
from numpy.typing import ArrayLike, NDArray

from futodds.science.descriptive import sample_mean


class RatingError(ValueError):
    """Invalid rating or form parameters."""


def _as_float(x: ArrayLike) -> NDArray[np.floating]:
    return np.asarray(x, dtype=float)


def _validate_decay(ages: NDArray[np.floating], half_life: float) -> None:
    if not math.isfinite(half_life) or half_life <= 0:
        raise RatingError("half_life must be a finite number > 0")
    if np.any(ages < 0):
        raise RatingError("negative ages are future observations and are forbidden (no leakage)")
    if np.any(np.isinf(ages)):
        raise RatingError("ages must be finite or NaN")


def _decay(ages: NDArray[np.floating], half_life: float) -> NDArray[np.floating]:
    # Huge valid ratios saturate to a zero weight; NaN ages stay NaN.
    with np.errstate(over="ignore", under="ignore"):
        return np.exp2(-(ages / half_life))


def _shrink_by_half_lives(value: float, elapsed: float, denominator: float = 1.0) -> float:
    # The largest finite value needs fewer than 2200 powers of two to
    # round to zero. Delaying the rounding preserves tiny nonzero products.
    if elapsed > 2200:
        return math.copysign(0.0, value)
    whole = int(elapsed)
    mantissa, power = math.frexp(value)
    return math.ldexp(mantissa * 2.0 ** (whole - elapsed) / denominator, power - whole)


def time_decay_weights(ages: ArrayLike, half_life: float) -> NDArray[np.floating]:
    """Absolute weights w = 2 ** (-age / half_life); reject future observations."""
    age_arr = _as_float(ages)
    _validate_decay(age_arr, half_life)
    return _decay(age_arr, half_life)


def time_decay_weighted_mean(
    values: ArrayLike,
    ages: ArrayLike,
    half_life: float,
) -> float:
    """Time-decay weighted mean, skipping NaN values/ages. No future ages."""
    val = _as_float(values)
    age = _as_float(ages)
    if val.shape != age.shape:
        raise RatingError("values and ages must have the same shape")
    _validate_decay(age, half_life)
    mask = np.isfinite(val) & np.isfinite(age)
    if not np.any(mask):
        return float("nan")
    x, valid_ages = val[mask], age[mask]
    # The common age factor cancels in the ratio. The youngest valid sample
    # now has weight 1 even if every absolute weight rounded to zero.
    offsets = valid_ages - valid_ages.min()
    w = _decay(offsets, half_life)
    denominator = float(w.sum())
    with np.errstate(under="ignore"):
        p = w / denominator
    try:
        return math.fsum(
            float(a) * float(b) if a >= float_info.min
            else _shrink_by_half_lives(float(b), float(offset) / float(half_life), denominator)
            for a, b, offset in zip(p, x, offsets)
        )
    except OverflowError:
        # Valid finite samples define a convex combination. If rounding the
        # normalized weights pushed the intermediate past the float range,
        # re-evaluate in units of the largest magnitude.
        level = float(np.max(np.abs(x)))
        result = math.fsum(float(a) * (float(b) / level) for a, b in zip(p, x))
        return min(1.0, max(-1.0, result)) * level


def rolling_form(
    values: ArrayLike,
    *,
    window: int,
    ages: ArrayLike | None = None,
    half_life: float | None = None,
) -> float:
    """Window over finite observations supplied oldest to newest without ages.

    With ages, select at most the window smallest finite ages (stable ties)
    and decay by half-life. The caller must attest availability and choose the
    team/venue before supplying observations; this function cannot see a feed.
    """
    if isinstance(window, (bool, np.bool_)) or not isinstance(window, (int, np.integer)) or window <= 0:
        raise RatingError("window must be a positive integer")
    val = _as_float(values)
    if val.ndim != 1:
        raise RatingError("values must be one-dimensional")
    if ages is None:
        return sample_mean(val[np.isfinite(val)][-window:])
    age = _as_float(ages)
    if age.shape != val.shape:
        raise RatingError("values and ages must have the same shape")
    if half_life is None:
        raise RatingError("half_life is required when ages are provided")
    _validate_decay(age, half_life)
    mask = np.isfinite(val) & np.isfinite(age)
    if not np.any(mask):
        return float("nan")
    # most recent = smallest non-negative age
    order = np.argsort(age[mask], kind="stable")
    take = order[:window]
    return time_decay_weighted_mean(val[mask][take], age[mask][take], half_life)


def elo_expected(rating: float, opponent: float, home_advantage: float = 0.0, scale: float = 400.0) -> float:
    """Standard Elo expected score in [0, 1]."""
    for name, value in ("rating", rating), ("opponent", opponent), ("home_advantage", home_advantage), ("scale", scale):
        if not math.isfinite(value):
            raise RatingError(f"{name} must be finite")
    if scale <= 0:
        raise RatingError("Elo scale must be > 0")
    r, o, h, k = map(float, (rating, opponent, home_advantage, scale))
    try:
        exponent = math.fsum((o, -r, -h)) / k
    except OverflowError:
        # A finite rating difference can exceed the float range before
        # division by a large scale. Preserve that division and cancellation.
        from fractions import Fraction

        exact = (Fraction(o) - Fraction(r) - Fraction(h)) / Fraction(k)
        try:
            exponent = float(exact)
        except OverflowError:
            exponent = math.inf if exact > 0 else -math.inf
    small = 10.0 ** (-abs(exponent))
    return small / (1.0 + small) if exponent > 0 else 1.0 / (1.0 + small)


def elo_update(
    rating: float,
    opponent: float,
    score: float,
    k: float,
    *,
    home_advantage: float = 0.0,
    scale: float = 400.0,
) -> tuple[float, float]:
    """Update one side's rating. ``score`` is 1, 0.5 or 0 (or a fractional score).

    Returns (new_rating, expected_score).
    """
    if not math.isfinite(score) or score < 0 or score > 1:
        raise RatingError("score must be in [0, 1]")
    if not math.isfinite(k) or k < 0:
        raise RatingError("K must be a finite number >= 0")
    expected = elo_expected(rating, opponent, home_advantage=home_advantage, scale=scale)
    return rating + k * (score - expected), expected


def update_dynamic_elo(
    home_rating: float,
    away_rating: float,
    home_score: float,
    *,
    k: float = 20.0,
    home_advantage: float = 60.0,
    scale: float = 400.0,
) -> tuple[float, float]:
    """Update both teams after a match. ``home_score`` is 1 / 0.5 / 0."""
    new_home, _ = elo_update(
        home_rating, away_rating, home_score, k, home_advantage=home_advantage, scale=scale
    )
    new_away, _ = elo_update(
        away_rating, home_rating, 1.0 - home_score, k, home_advantage=-home_advantage, scale=scale
    )
    return new_home, new_away


def time_decay_elo(
    rating: float,
    days_idle: float,
    half_life: float,
    mean: float = 1500.0,
) -> float:
    """Regress a rating toward ``mean`` as inactivity grows."""
    if not math.isfinite(rating) or not math.isfinite(mean):
        raise RatingError("rating and mean must be finite")
    if days_idle < 0:
        raise RatingError("days_idle cannot be negative (no leakage)")
    w = float(time_decay_weights(np.array([days_idle], dtype=float), half_life)[0])
    if days_idle == 0:
        return float(rating)
    elapsed = float(days_idle) / float(half_life)
    delta = float(rating) - float(mean)
    if w >= 0.5:
        # Keep the small complement instead of subtracting a rounded weight
        # from 1, and apply it from the rating side of the interpolation.
        if elapsed < float_info.min:
            age_m, age_e = math.frexp(float(days_idle))
            life_m, life_e = math.frexp(float(half_life))

            def correction(value: float) -> float:
                value_m, value_e = math.frexp(value)
                # For a subnormal ratio the quadratic term cannot affect
                # binary64 even after scaling by the largest finite endpoint.
                return math.ldexp(value_m * (age_m / life_m) * math.log(2.0),
                                  age_e - life_e + value_e)
        else:
            complement = -math.expm1(-math.log(2.0) * elapsed)

            def correction(value: float) -> float:
                return value * complement

        if math.isfinite(delta):
            return float(rating) - correction(delta)
        return math.fsum((float(rating), correction(float(mean)), -correction(float(rating))))
    if 0.0 <= w < float_info.min:
        # A rounded-to-zero (or subnormal) weight need not make a scaled
        # rating residual unrepresentable. Split exponent and mantissa.
        if math.isfinite(delta):
            return float(mean) + _shrink_by_half_lives(delta, elapsed)
        return math.fsum((float(mean), _shrink_by_half_lives(float(rating), elapsed),
                          -_shrink_by_half_lives(float(mean), elapsed)))
    # Opposite-sign finite endpoints can overflow in their difference.
    if not math.isfinite(delta):
        return (1.0 - w) * float(mean) + w * float(rating)
    return float(mean) + delta * w


@dataclass
class AttackDefenceResult:
    attack: dict[str, float]
    defence: dict[str, float]
    home_advantage: float
    iterations: int
    converged: bool
    base_rate: float = 1.0


def fit_attack_defence(
    home_ids: ArrayLike,
    away_ids: ArrayLike,
    home_goals: ArrayLike,
    away_goals: ArrayLike,
    *,
    weights: ArrayLike | None = None,
    max_iter: int = 200,
    tol: float = 1e-8,
    initial_home_advantage: float = 1.1,
    fit_league_base: bool = False,
) -> AttackDefenceResult:
    """Iterative attack/defence strengths with multiplicative home advantage.

    ``att`` and ``def`` are normalised so that their means equal 1.
    Expected home goals ≈ att_home * def_away * HA
    Expected away goals ≈ att_away * def_home

    Opt-in fit_league_base also fits a shared base goal rate, leaving the
    historical default unchanged. Multiply both expectations by this rate.
    """
    homes = np.asarray(list(home_ids))
    aways = np.asarray(list(away_ids))
    hg = _as_float(home_goals)
    ag = _as_float(away_goals)
    if any(v.ndim != 1 for v in (homes, aways, hg, ag)):
        raise RatingError("team IDs and goal counts must be one-dimensional")
    if (isinstance(max_iter, (bool, np.bool_)) or not isinstance(max_iter, (int, np.integer))
            or max_iter <= 0):
        raise RatingError("max_iter must be a positive integer")
    if type(fit_league_base) is not bool:
        raise RatingError("fit_league_base must be boolean")
    if not math.isfinite(tol) or tol <= 0:
        raise RatingError("tol must be finite and > 0")
    n = hg.size
    if not (len(homes) == len(aways) == n == ag.size):
        raise RatingError("match arrays must have the same length")
    if np.any(hg < 0) or np.any(ag < 0):
        raise RatingError("goals cannot be negative")
    if weights is None:
        w = np.ones(n, dtype=float)
    else:
        w = _as_float(weights)
        if w.shape != (n,):
            raise RatingError("weights must match the number of matches")
        if np.any(w < 0):
            raise RatingError("weights cannot be negative")
    mask = np.isfinite(hg) & np.isfinite(ag) & np.isfinite(w)
    if fit_league_base:
        mask &= w > 0
    homes, aways, hg, ag, w = homes[mask], aways[mask], hg[mask], ag[mask], w[mask]
    total_weight = float(w.sum())
    if not math.isfinite(total_weight) or total_weight <= 0:
        raise RatingError("at least one positive finite match weight is required")
    teams = sorted(set(homes.tolist()) | set(aways.tolist()), key=str)
    if not teams:
        raise RatingError("no finite matches to fit")
    index = {team: i for i, team in enumerate(teams)}
    t = len(teams)
    att = np.ones(t, dtype=float)
    deff = np.ones(t, dtype=float)
    ha = float(initial_home_advantage)
    if not math.isfinite(ha) or ha <= 0:
        raise RatingError("home advantage must be finite and > 0")
    base_rate = 1.0
    if fit_league_base:
        weighted_home, weighted_away = float(np.dot(w, hg)), float(np.dot(w, ag))
        if not (math.isfinite(weighted_home) and math.isfinite(weighted_away)
                and weighted_home > 0 and weighted_away > 0):
            raise RatingError("positive finite weighted goals at both venues are required for a fitted base")

    hi = np.array([index[x] for x in homes], dtype=int)
    ai = np.array([index[x] for x in aways], dtype=int)

    converged = False
    it = 0
    for it in range(1, max_iter + 1):
        prev_att, prev_def, prev_ha, prev_base = att.copy(), deff.copy(), ha, base_rate

        att_num = np.zeros(t, dtype=float)
        att_den = np.zeros(t, dtype=float)
        def_num = np.zeros(t, dtype=float)
        def_den = np.zeros(t, dtype=float)

        # Gauss-Seidel: refresh attack given current defence, then defence
        # given the new attack. Simultaneous (Jacobi) updates can oscillate
        # on small, tightly coupled schedules.
        np.add.at(att_num, hi, w * hg)
        np.add.at(att_den, hi, w * deff[ai] * ha * base_rate)
        np.add.at(att_num, ai, w * ag)
        np.add.at(att_den, ai, w * deff[hi] * base_rate)
        att = np.divide(att_num, np.maximum(att_den, 1e-12))
        att = np.maximum(att, 1e-3)
        att_mean = float(att.mean())
        att = att / att_mean
        if fit_league_base:
            base_rate *= att_mean


        np.add.at(def_num, ai, w * hg)
        np.add.at(def_den, ai, w * att[hi] * ha * base_rate)
        np.add.at(def_num, hi, w * ag)
        np.add.at(def_den, hi, w * att[ai] * base_rate)
        deff = np.divide(def_num, np.maximum(def_den, 1e-12))
        deff = np.maximum(deff, 1e-3)
        deff = deff / deff.mean()

        home_baseline = float(np.dot(w, att[hi] * deff[ai]))
        if fit_league_base:
            away_baseline = float(np.dot(w, att[ai] * deff[hi]))
            if not (math.isfinite(away_baseline) and math.isfinite(home_baseline)
                    and away_baseline > 0 and home_baseline > 0):
                raise RatingError("nonfinite or zero venue exposure")
            base_rate = weighted_away / away_baseline
            ha = (weighted_home / home_baseline) / base_rate if base_rate > 0 else float("nan")
            if not (math.isfinite(base_rate) and base_rate > 0 and math.isfinite(ha) and ha > 0):
                raise RatingError("nonfinite or zero fitted venue factors")
        else:
            ha_num = float(np.dot(w, hg))
            ha = ha_num / home_baseline if home_baseline > 0 else prev_ha
            ha = max(ha, 1e-6)

        delta = (
            float(np.max(np.abs(att - prev_att)))
            + float(np.max(np.abs(deff - prev_def)))
            + abs(ha - prev_ha)
            + abs(base_rate - prev_base)
        )
        if delta < tol:
            converged = True
            break

    return AttackDefenceResult(
        attack={team: float(att[i]) for team, i in index.items()},
        defence={team: float(deff[i]) for team, i in index.items()},
        home_advantage=float(ha),
        iterations=it,
        converged=converged,
        base_rate=base_rate,
    )


def home_away_split_strengths(
    home_ids: ArrayLike,
    away_ids: ArrayLike,
    home_goals: ArrayLike,
    away_goals: ArrayLike,
    *,
    weights: ArrayLike | None = None,
    shrink: float = 0.3,
) -> dict[str, dict[str, float]]:
    """Venue-split attack/defence, shrunk toward the global att/def means.

    ``shrink`` in [0, 1] is the weight on the global (venue-pooled) rating.
    """
    if not math.isfinite(shrink) or shrink < 0 or shrink > 1:
        raise RatingError("shrink must be in [0, 1]")
    homes = np.asarray(list(home_ids))
    aways = np.asarray(list(away_ids))
    hg = _as_float(home_goals)
    ag = _as_float(away_goals)
    if any(v.ndim != 1 for v in (homes, aways, hg, ag)):
        raise RatingError("team IDs and goal counts must be one-dimensional")
    if weights is None:
        w = np.ones(hg.shape, dtype=float)
    else:
        w = _as_float(weights)
    global_fit = fit_attack_defence(homes, aways, hg, ag, weights=w)

    # Fit and venue rates must use the same complete match cohort. Otherwise
    # a team excluded from the fit may be looked up with no global rating.
    finite = np.isfinite(hg) & np.isfinite(ag) & np.isfinite(w)
    homes, aways, hg, ag, w = homes[finite], aways[finite], hg[finite], ag[finite], w[finite]
    teams = sorted(set(homes.tolist()) | set(aways.tolist()), key=str)
    # Home venue: team as home
    home_att: dict[str, float] = {}
    home_def: dict[str, float] = {}
    away_att: dict[str, float] = {}
    away_def: dict[str, float] = {}
    for team in teams:
        h_mask = homes == team
        a_mask = aways == team
        # rates vs 1.0 baseline, then shrink
        def _rate(goals, mask) -> float:
            if not np.any(mask) or float(w[mask].sum()) <= 0:
                return float("nan")
            return float(np.dot(w[mask], goals[mask]) / w[mask].sum())

        # These are raw rates, not full iterative strengths; shrink to global att/def
        # converted through a simple ratio against the sample mean rate.
        home_att[team] = _rate(hg, h_mask)
        home_def[team] = _rate(ag, h_mask)
        away_att[team] = _rate(ag, a_mask)
        away_def[team] = _rate(hg, a_mask)

    def _shrink(raw: dict[str, float], global_map: dict[str, float], kind: str) -> dict[str, float]:
        # Convert raw rates to multipliers relative to the mean finite rate,
        # then shrink toward the global att/def (already mean-1).
        finite = [v for v in raw.values() if math.isfinite(v)]
        mean_rate = float(np.mean(finite)) if finite else 1.0
        mean_rate = mean_rate if mean_rate > 0 else 1.0
        out: dict[str, float] = {}
        for team, value in raw.items():
            g = global_map[team]
            if not math.isfinite(value):
                out[team] = g
                continue
            local = value / mean_rate
            out[team] = shrink * g + (1.0 - shrink) * local
        return out

    return {
        "home_attack": _shrink(home_att, global_fit.attack, "att"),
        "away_attack": _shrink(away_att, global_fit.attack, "att"),
        "home_defence": _shrink(home_def, global_fit.defence, "def"),
        "away_defence": _shrink(away_def, global_fit.defence, "def"),
        "global_attack": global_fit.attack,
        "global_defence": global_fit.defence,
        "home_advantage": {"value": global_fit.home_advantage},
    }


def expected_goals(
    attack_home: float,
    defence_away: float,
    attack_away: float,
    defence_home: float,
    home_advantage: float,
    *,
    base_rate: float = 1.0,
) -> tuple[float, float]:
    """λ_H = base * att_H * def_A * HA, λ_A = base * att_A * def_H. All factors must be > 0."""
    for name, value in (
        ("attack_home", attack_home),
        ("defence_away", defence_away),
        ("attack_away", attack_away),
        ("defence_home", defence_home),
        ("home_advantage", home_advantage),
        ("base_rate", base_rate),
    ):
        if not math.isfinite(value) or value <= 0:
            raise RatingError(f"{name} must be finite and > 0")
    def _multiply(*factors: float) -> float:
        mantissa, power = 1.0, 0
        for factor in factors:
            m, e = math.frexp(factor)
            mantissa *= m
            power += e
        try:
            result = math.ldexp(mantissa, power)
        except OverflowError as exc:
            raise RatingError("expected goals fall outside finite positive floating-point range") from exc
        if not math.isfinite(result) or result <= 0:
            raise RatingError("expected goals fall outside finite positive floating-point range")
        return result

    return (_multiply(base_rate, attack_home, defence_away, home_advantage),
            _multiply(base_rate, attack_away, defence_home))



def elo_three_way(
    rating_home: float,
    rating_away: float,
    *,
    home_advantage: float = 65.0,
    scale: float = 400.0,
    draw_base: float = 0.27,
    draw_decay: float = 0.85,
) -> dict[str, float]:
    """Map a rating difference to a 1X2 distribution.

    p_home_2way = Elo expected score. P(draw) = draw_base * exp(-draw_decay * δ²)
    with δ = (R_h + HA - R_a)/scale, then the remaining mass is split by the
    two-way Elo probability. Output is renormalized to sum to 1.
    """
    if scale <= 0 or draw_base < 0 or draw_decay < 0:
        raise RatingError("scale, draw_base and draw_decay must be valid (>=0, scale>0)")
    expected = elo_expected(rating_home, rating_away, home_advantage=home_advantage, scale=scale)
    delta = (rating_home + home_advantage - rating_away) / scale
    p_draw = draw_base * math.exp(-draw_decay * delta * delta)
    p_draw = min(max(p_draw, 0.0), 0.60)
    rem = 1.0 - p_draw
    p_home = rem * expected
    p_away = rem * (1.0 - expected)
    s = p_home + p_draw + p_away
    if s <= 0:
        raise RatingError("degenerate Elo 1X2 distribution")
    return {"home": p_home / s, "draw": p_draw / s, "away": p_away / s, "delta": delta}


def elo_to_expected_goals(
    rating_home: float,
    rating_away: float,
    *,
    home_advantage: float = 65.0,
    scale: float = 400.0,
    mu_log_total: float = math.log(2.6),
    kappa: float = 0.85,
    home_share: float = 0.54,
) -> dict[str, float]:
    """Map Elo ratings to expected goals via a log-linear goal-difference link.

    log λ_H + log λ_A = mu_log_total (approximately), and
    log(λ_H/λ_A) = kappa * (R_h + HA - R_a)/scale, with a baseline home share
    used when the rating gap is zero (absorbed into HA if HA is calibrated).
    """
    if scale <= 0 or kappa < 0:
        raise RatingError("scale must be > 0 and kappa >= 0")
    delta = (rating_home + home_advantage - rating_away) / scale
    # baseline split
    share = min(max(home_share, 0.05), 0.95)
    # goal difference tilt
    log_ratio = math.log(share / (1.0 - share)) + kappa * delta
    # λ_H + λ_A = T, λ_H/λ_A = exp(log_ratio)
    total = math.exp(mu_log_total)
    ratio = math.exp(log_ratio)
    lam_h = total * ratio / (1.0 + ratio)
    lam_a = total / (1.0 + ratio)
    return {"lambda_home": float(lam_h), "lambda_away": float(lam_a), "total": float(total), "delta": float(delta)}
