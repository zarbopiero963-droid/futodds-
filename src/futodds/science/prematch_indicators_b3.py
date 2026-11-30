"""Batch 3C PRE-MATCH indicators (I01, I02, I05, I07, I10-I14, I27-I30, I32-I34, I48-I50, I62, I66).

Every indicator is computed from information available before kickoff:
strictly-past team histories or pre-match goal rates. Several slots have no
documentary vendor formula; for those an explicit PROPRIETARY_LAB_METHOD
definition is used and recorded as such in the registry. Rates are per
90 minutes unless stated. Nothing here is a predictive certification.
"""

from __future__ import annotations

import math
from typing import Any, Sequence

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy import linalg, stats

from futodds.science.b3_common import (
    ScienceBatch3Error,
    as_labels,
    as_matrix,
    as_vector,
    require_int,
    require_positive,
    require_probability,
)


def _decay(n: int, half_life: float) -> NDArray[np.floating]:
    """Weights for a chronological history (oldest first): w_i = 2^{−(n−1−i)/h}."""
    h = require_positive("half_life", half_life)
    return np.power(0.5, (n - 1 - np.arange(n)) / h)


def _score_matrix(M: ArrayLike) -> NDArray[np.floating]:
    A = as_matrix(M, "score_matrix")
    if np.any(A < 0) or not abs(A.sum() - 1) < 1e-6:
        raise ScienceBatch3Error("score_matrix must be non-negative and sum to 1")
    return A / A.sum()


def _poisson_diff_pmf(lam_a: float, lam_b: float, max_goals: int = 40) -> tuple[NDArray, NDArray]:
    """pmf of D = A − B with A ~ Poi(lam_a), B ~ Poi(lam_b), by explicit convolution."""
    k = np.arange(max_goals + 1)
    pa = np.exp(k * math.log(lam_a) - lam_a - np.array([math.lgamma(v + 1) for v in k])) if lam_a > 0 else (k == 0).astype(float)
    pb = np.exp(k * math.log(lam_b) - lam_b - np.array([math.lgamma(v + 1) for v in k])) if lam_b > 0 else (k == 0).astype(float)
    d = np.arange(-max_goals, max_goals + 1)
    pmf = np.zeros(d.size)
    for i, p in enumerate(pa):
        pmf[i - k + max_goals] += p * pb
    return d, pmf


# --------------------------------------------------------------------------- I01
def pressure_index(features: ArrayLike, league_mean: ArrayLike, league_sd: ArrayLike, *, weights: ArrayLike | None = None,
                   half_life: float = 8.0) -> float:
    """Pre-match attacking pressure: x_i = Σ_k w_k z_ik / Σ_k w_k with z = (f − league mean)/league sd
    per past match (oldest first), then PI = Σ_i d_i x_i / Σ_i d_i with half-life decay d."""
    F = as_matrix(features, "features")
    mu, sd = as_vector(league_mean, "league_mean"), as_vector(league_sd, "league_sd")
    if mu.size != F.shape[1] or sd.size != F.shape[1] or np.any(sd <= 0):
        raise ScienceBatch3Error("league_mean/sd must match feature count; sd > 0")
    w = np.ones(F.shape[1]) if weights is None else as_vector(weights, "weights")
    if w.size != F.shape[1] or np.any(w < 0) or w.sum() <= 0:
        raise ScienceBatch3Error("weights must be non-negative, not all zero, one per feature")
    x = ((F - mu) / sd) @ w / w.sum()
    d = _decay(F.shape[0], half_life)
    return float(d @ x / d.sum())


# --------------------------------------------------------------------------- I02
def goal_pressure(lambda_per90: float, horizon_minutes: float, *, start_minute: float = 0.0,
                  first_half_share: float = 0.5) -> float:
    """P(≥1 goal in [s, s+H]) = 1 − exp(−∫ λ(t) dt) with a two-piece constant intensity:
    share φ of the expected goals in minutes 0–45 and 1−φ in 45–90."""
    lam = require_positive("lambda_per90", lambda_per90, strict=False)
    H = require_positive("horizon_minutes", horizon_minutes)
    s = float(start_minute)
    phi = require_probability("first_half_share", first_half_share)
    if s < 0 or s + H > 90 + 1e-9:
        raise ScienceBatch3Error("window must lie in [0, 90]")
    r1, r2 = lam * phi / 45, lam * (1 - phi) / 45
    a, b = s, s + H
    mass = r1 * max(0.0, min(b, 45) - min(a, 45)) + r2 * max(0.0, max(b, 45) - max(a, 45))
    return float(-math.expm1(-mass))


# --------------------------------------------------------------------------- I05
def vulnerable_score(risks: ArrayLike, weights: ArrayLike | None = None) -> float:
    """Noisy-OR (Pearl 1988): V = 1 − Π_i (1 − w_i s_i), s_i, w_i ∈ [0,1]."""
    s = as_vector(risks, "risks")
    w = np.ones(s.size) if weights is None else as_vector(weights, "weights")
    if w.size != s.size or np.any((s < 0) | (s > 1)) or np.any((w < 0) | (w > 1)):
        raise ScienceBatch3Error("risks and weights must be probabilities of equal length")
    return float(1 - np.prod(1 - w * s))


# --------------------------------------------------------------------------- I07
def territorial_dominance(attacking_for: ArrayLike, attacking_against: ArrayLike, *, half_life: float = 8.0,
                          prior: float = 1.0) -> float:
    """D = (F − A)/(F + A + 2c) ∈ (−1, 1) on decayed attacking volume (corners) for/against."""
    f, a = as_vector(attacking_for), as_vector(attacking_against)
    if f.size != a.size or np.any(f < 0) or np.any(a < 0):
        raise ScienceBatch3Error("non-negative histories of equal length required")
    c = require_positive("prior", prior, strict=False)
    d = _decay(f.size, half_life)
    F, A = float(d @ f), float(d @ a)
    if F + A + 2 * c == 0:
        raise ScienceBatch3Error("no attacking volume and zero prior")
    return (F - A) / (F + A + 2 * c)


# --------------------------------------------------------------------------- I10
def defensive_stress_index(goals_against: ArrayLike, corners_against: ArrayLike, league_goals_mean: float,
                           league_corners_mean: float, *, weights: tuple[float, float] = (0.5, 0.5), half_life: float = 8.0) -> float:
    """DSI = w_g·(decayed goals conceded / league mean) + w_c·(decayed corners conceded / league mean); 1 = league average."""
    g, c = as_vector(goals_against), as_vector(corners_against)
    if g.size != c.size or np.any(g < 0) or np.any(c < 0):
        raise ScienceBatch3Error("non-negative histories of equal length required")
    mg, mc = require_positive("league_goals_mean", league_goals_mean), require_positive("league_corners_mean", league_corners_mean)
    w = np.asarray(weights, float)
    if w.size != 2 or np.any(w < 0) or w.sum() <= 0:
        raise ScienceBatch3Error("weights must be two non-negative numbers")
    d = _decay(g.size, half_life)
    return float((w[0] * (d @ g) / d.sum() / mg + w[1] * (d @ c) / d.sum() / mc) / w.sum())


# --------------------------------------------------------------------------- I11
def comeback_pressure(deficit: int, lam_trailer_remaining: float, lam_leader_remaining: float) -> dict[str, float]:
    """Trailing by d, remaining goals independent Poisson: P(avoid defeat) = P(T − L ≥ d),
    P(win) = P(T − L ≥ d + 1) (Skellam difference)."""
    dfc = require_int("deficit", deficit, 1)
    lt, ll = require_positive("lam_trailer_remaining", lam_trailer_remaining, strict=False), \
        require_positive("lam_leader_remaining", lam_leader_remaining, strict=False)
    d, pmf = _poisson_diff_pmf(lt, ll)
    return {"p_avoid_defeat": float(pmf[d >= dfc].sum()), "p_win": float(pmf[d >= dfc + 1].sum()),
            "p_draw": float(pmf[d == dfc].sum())}


# --------------------------------------------------------------------------- I12
def lead_protection_index(lead: int, lam_leader_remaining: float, lam_trailer_remaining: float) -> dict[str, float]:
    """Leading by ℓ: P(win) = P(L − T > −ℓ), P(not lose) = P(L − T ≥ −ℓ)."""
    ld = require_int("lead", lead, 1)
    ll, lt = require_positive("lam_leader_remaining", lam_leader_remaining, strict=False), \
        require_positive("lam_trailer_remaining", lam_trailer_remaining, strict=False)
    d, pmf = _poisson_diff_pmf(ll, lt)
    return {"p_win": float(pmf[d > -ld].sum()), "p_not_lose": float(pmf[d >= -ld].sum())}


# --------------------------------------------------------------------------- I13
def equalizer_risk(lead: int, lam_trailer: float, lam_leader: float, minutes_left: float, *, buffer: int = 30) -> float:
    """First-passage probability that the score is level at some time before the end:
    the lead is a birth–death CTMC (up at λ_leader, down at λ_trailer, per 90') absorbed at 0;
    P = [exp(Q τ)]_{ℓ,0}, τ = minutes_left/90 (state space truncated at ℓ + buffer)."""
    ld = require_int("lead", lead, 1)
    up, dn = require_positive("lam_leader", lam_leader, strict=False), require_positive("lam_trailer", lam_trailer, strict=False)
    tau = require_positive("minutes_left", minutes_left, strict=False) / 90.0
    n = ld + require_int("buffer", buffer, 5) + 1
    Q = np.zeros((n, n))
    for s in range(1, n):
        Q[s, s - 1] = dn
        if s + 1 < n:
            Q[s, s + 1] = up
        Q[s, s] = -Q[s].sum()
    return float(linalg.expm(Q * tau)[ld, 0])


# --------------------------------------------------------------------------- I14
def next_goal_bias(lam_home: float, lam_away: float, minutes_left: float = 90.0) -> dict[str, float]:
    """Competing Poisson processes: P(home scores next within τ) = λH/(λH+λA)·(1 − e^{−(λH+λA)τ});
    bias = (P_home − P_away)/(P_home + P_away) = (λH − λA)/(λH + λA)."""
    lh, la = require_positive("lam_home", lam_home, strict=False), require_positive("lam_away", lam_away, strict=False)
    tau = require_positive("minutes_left", minutes_left, strict=False) / 90.0
    tot = lh + la
    if tot == 0:
        return {"p_home_next": 0.0, "p_away_next": 0.0, "p_no_goal": 1.0, "bias": 0.0}
    p_any = -math.expm1(-tot * tau)
    return {"p_home_next": lh / tot * p_any, "p_away_next": la / tot * p_any, "p_no_goal": 1 - p_any, "bias": (lh - la) / tot}


# --------------------------------------------------------------------------- I27
def red_card_impact_index(p_red_own: float, p_red_opp: float, *, own_attack_factor: float, opp_attack_factor: float) -> float:
    """Expected relative change of a team's pre-match goal rate from red-card risk, card time
    uniform on the match and at most one card: E[λ]/λ − 1 = p_own(f_own − 1)/2 + p_opp(f_opp − 1)/2,
    f = multiplicative attack factor after the card (e.g. f_own < 1, f_opp > 1). DATA GAP: no card
    data in the CSVs, so p and f must come from external estimates."""
    po, pp = require_probability("p_red_own", p_red_own), require_probability("p_red_opp", p_red_opp)
    fo, fp = require_positive("own_attack_factor", own_attack_factor, strict=False), \
        require_positive("opp_attack_factor", opp_attack_factor, strict=False)
    return po * (fo - 1) / 2 + pp * (fp - 1) / 2


# --------------------------------------------------------------------------- I28
def corner_pressure_index(team_corners_for: ArrayLike, opp_corners_against: ArrayLike, league_mean: float, *,
                          prior_matches: float = 5.0, line: float = 4.5) -> dict[str, float]:
    """Multiplicative corner model (Maher-type): E[corners] = μ·a_team·d_opp with ratios shrunk
    towards 1 by κ pseudo-matches at the league mean, a = (Σc_for + κμ)/((n + κ)μ),
    d = (Σc_conceded_by_opp + κμ)/((m + κ)μ); CPI = a·d. Also P(team corners > line) under
    Poisson(E[corners])."""
    cf, ca = as_vector(team_corners_for, allow_empty=True), as_vector(opp_corners_against, allow_empty=True)
    if np.any(cf < 0) or np.any(ca < 0):
        raise ScienceBatch3Error("corner counts must be non-negative")
    mu = require_positive("league_mean", league_mean)
    k = require_positive("prior_matches", prior_matches)
    a = (cf.sum() + k * mu) / ((cf.size + k) * mu)
    d = (ca.sum() + k * mu) / ((ca.size + k) * mu)
    lam = mu * a * d
    if line % 1 != 0.5:
        raise ScienceBatch3Error("line must be x.5")
    return {"cpi": float(a * d), "attack_ratio": float(a), "opp_concede_ratio": float(d), "expected_corners": float(lam),
            "p_over": float(stats.poisson.sf(math.floor(line), lam))}


# --------------------------------------------------------------------------- I29
def card_pressure_index(card_counts: ArrayLike, league_mean: float, *, prior_matches: float = 5.0, line: float = 2.5) -> dict[str, float]:
    """Gamma–Poisson card rate: prior Gamma(κμ, κ), posterior Gamma(κμ + Σc, κ + n);
    CPI = posterior mean / μ; predictive NegBin(r = κμ + Σc, p = (κ+n)/(κ+n+1)) for P(cards > line).
    DATA GAP: the CSVs carry no card counts."""
    c = as_vector(card_counts, allow_empty=True)
    if np.any(c < 0) or np.any(c != np.round(c)):
        raise ScienceBatch3Error("card counts must be non-negative integers")
    mu = require_positive("league_mean", league_mean)
    k = require_positive("prior_matches", prior_matches)
    shape, rate = k * mu + c.sum(), k + c.size
    if line % 1 != 0.5:
        raise ScienceBatch3Error("line must be x.5")
    p_over = float(stats.nbinom.sf(math.floor(line), shape, rate / (rate + 1)))
    return {"cpi": float(shape / rate / mu), "posterior_shape": float(shape), "posterior_rate": float(rate), "p_over": p_over}


# --------------------------------------------------------------------------- I30
def game_state_volatility(score_matrix: ArrayLike) -> dict[str, float]:
    """SD of goal difference and of total goals under the pre-match score distribution."""
    M = _score_matrix(score_matrix)
    i, j = np.indices(M.shape)
    out = {}
    for name, v in (("goal_difference", i - j), ("total_goals", i + j)):
        m = float((M * v).sum())
        out[f"sd_{name}"] = math.sqrt(max(float((M * v * v).sum()) - m * m, 0.0))
    return out


# --------------------------------------------------------------------------- I32
def chaos_index(score_matrix: ArrayLike) -> float:
    """Normalised Shannon entropy of the correct-score distribution, H(M)/log(#cells) ∈ [0, 1]."""
    M = _score_matrix(score_matrix)
    p = M[M > 0]
    return float(-(p * np.log(p)).sum() / math.log(M.size)) if M.size > 1 else 0.0


# --------------------------------------------------------------------------- I33
def dead_match_index(score_matrix: ArrayLike, *, max_total: int = 1) -> float:
    """P(total goals ≤ k) under the pre-match score distribution (default k = 1)."""
    M = _score_matrix(score_matrix)
    i, j = np.indices(M.shape)
    return float(M[i + j <= require_int("max_total", max_total, 0)].sum())


# --------------------------------------------------------------------------- I34
def false_pressure_index(corners_for: ArrayLike, goals_for: ArrayLike, league_corners_per_goal: float, *,
                         prior_matches: float = 5.0, prior_goals_per_match: float = 1.3) -> float:
    """log of the shrunk corners-per-goal ratio relative to the league: > 0 means more
    attacking volume per goal than average (pressure that does not convert)."""
    c, g = as_vector(corners_for, allow_empty=True), as_vector(goals_for, allow_empty=True)
    if c.size != g.size or np.any(c < 0) or np.any(g < 0):
        raise ScienceBatch3Error("non-negative histories of equal length required")
    r = require_positive("league_corners_per_goal", league_corners_per_goal)
    k = require_positive("prior_matches", prior_matches)
    prior_goals = k * require_positive("prior_goals_per_match", prior_goals_per_match)
    ratio = (c.sum() + prior_goals * r) / (g.sum() + prior_goals)
    return float(math.log(ratio / r))


# --------------------------------------------------------------------------- I48 / I49
def _beta_rating(success: NDArray, prior_a: float, prior_b: float, level: float) -> dict[str, float]:
    a = require_positive("prior_a", prior_a) + success.sum()
    b = require_positive("prior_b", prior_b) + success.size - success.sum()
    lo, hi = stats.beta.ppf([(1 - level) / 2, (1 + level) / 2], a, b)
    return {"rating": float(a / (a + b)), "n": int(success.size), "ci_low": float(lo), "ci_high": float(hi)}


def comeback_ability_rating(ht_goal_diff: ArrayLike, ft_goal_diff: ArrayLike, *, prior_a: float = 2.0, prior_b: float = 6.0,
                            level: float = 0.9) -> dict[str, float]:
    """Beta–Binomial rating of P(avoid defeat at FT | trailing at HT) from the team's past matches
    (goal differences from the team's perspective)."""
    h, f = as_vector(ht_goal_diff, allow_empty=True), as_vector(ft_goal_diff, allow_empty=True)
    if h.size != f.size:
        raise ScienceBatch3Error("HT and FT histories must align")
    m = h < 0
    return _beta_rating((f[m] >= 0).astype(float), prior_a, prior_b, level)


def lead_retention_rating(ht_goal_diff: ArrayLike, ft_goal_diff: ArrayLike, *, prior_a: float = 7.0, prior_b: float = 3.0,
                          level: float = 0.9) -> dict[str, float]:
    """Beta–Binomial rating of P(win at FT | leading at HT) from the team's past matches."""
    h, f = as_vector(ht_goal_diff, allow_empty=True), as_vector(ft_goal_diff, allow_empty=True)
    if h.size != f.size:
        raise ScienceBatch3Error("HT and FT histories must align")
    m = h > 0
    return _beta_rating((f[m] > 0).astype(float), prior_a, prior_b, level)


# --------------------------------------------------------------------------- I50
def tactical_compatibility(style_a: ArrayLike, style_b: ArrayLike, *, scale: ArrayLike | None = None) -> float:
    """Cosine similarity of standardised style vectors (e.g. goals for/against, corners
    for/against, first-half goal share), cos θ = a·b/(|a||b|) ∈ [−1, 1]."""
    a, b = as_vector(style_a, "style_a"), as_vector(style_b, "style_b")
    if a.size != b.size:
        raise ScienceBatch3Error("style vectors must have equal length")
    if scale is not None:
        s = as_vector(scale, "scale")
        if s.size != a.size or np.any(s <= 0):
            raise ScienceBatch3Error("scale must be positive, one per feature")
        a, b = a / s, b / s
    ma, mb = np.max(np.abs(a)), np.max(np.abs(b))
    if ma == 0 or mb == 0:
        raise ScienceBatch3Error("zero style vector")
    a, b = a / ma, b / mb  # rescale first: cosine is scale-invariant and this avoids overflow
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    return float(np.clip(a @ b / (na * nb), -1.0, 1.0))


# --------------------------------------------------------------------------- I62
def goal_timing_profile(ht_goals: ArrayLike, ft_goals: ArrayLike, *, prior_a: float = 4.5, prior_b: float = 5.5,
                        level: float = 0.9) -> dict[str, float]:
    """First-half goal share φ ~ Beta(a + Σ HT goals, b + Σ 2H goals) (binomial thinning of
    Poisson goals into halves); piecewise intensities per 45' from the mean rate."""
    h, f = as_vector(ht_goals, allow_empty=True), as_vector(ft_goals, allow_empty=True)
    if h.size != f.size or np.any(h < 0) or np.any(f < h):
        raise ScienceBatch3Error("need 0 <= HT goals <= FT goals, aligned")
    a = require_positive("prior_a", prior_a) + h.sum()
    b = require_positive("prior_b", prior_b) + (f - h).sum()
    lo, hi = stats.beta.ppf([(1 - level) / 2, (1 + level) / 2], a, b)
    rate = float(f.mean()) if f.size else float("nan")
    phi = a / (a + b)
    return {"first_half_share": float(phi), "ci_low": float(lo), "ci_high": float(hi),
            "rate_first_half_per45": rate * phi, "rate_second_half_per45": rate * (1 - phi)}


# --------------------------------------------------------------------------- I66
def historical_similarity_score(history_features: ArrayLike, history_outcomes: ArrayLike, query: ArrayLike,
                                n_classes: int = 3, *, bandwidth: float = 1.0) -> dict[str, Any]:
    """Nadaraya–Watson outcome frequencies: HSS_y = Σ_i w_i 1{y_i = y}/Σ_i w_i,
    w_i = exp(−||z_i − z*||²/(2h²)), z standardised with the history's mean and SD.
    The history must contain only matches played before the query."""
    H = as_matrix(history_features, "history_features")
    K = require_int("n_classes", n_classes, 2)
    y = as_labels(history_outcomes, K)
    q = as_vector(query, "query")
    if y.size != H.shape[0] or q.size != H.shape[1]:
        raise ScienceBatch3Error("history/outcomes/query dimensions disagree")
    h = require_positive("bandwidth", bandwidth)
    mu, sd = H.mean(0), H.std(0)
    sd[sd == 0] = 1.0
    d2 = np.sum(((H - mu) / sd - (q - mu) / sd) ** 2, axis=1)
    logw = -d2 / (2 * h * h)
    w = np.exp(logw - logw.max())
    p = np.bincount(y, weights=w, minlength=K) / w.sum()
    return {"probs": p, "effective_n": float(w.sum() ** 2 / (w @ w))}
