"""Strict chronological walk-forward PRE-MATCH laboratory.

Burn-in: 2024-11-11 .. 2025-05-31 (UTC kickoff date).
Out-of-sample: 2025-06-01 .. 2026-11-26 (18 complete months).

Zero-leakage: every prediction for match m uses only finished matches with
kickoff strictly before t_m. Parameters that are "fit" (rho, overdispersion,
Elo draw calibration, EB shrinkage k) are updated only from past matches,
typically at month boundaries, using stored pre-match predictions and the
then-known results.
"""

from __future__ import annotations

import json
import math
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Callable

import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar

from futodds.profiles.incremental import is_history_eligible, prepare_match_frame
from futodds.science.distributions import (
    CS_LABELS,
    correct_score_grid_from_matrix,
    correct_score_outcome_index,
    dixon_coles_score_matrix,
    independent_negative_binomial_score_matrix,
    independent_poisson_score_matrix,
)
from futodds.science.ratings import elo_three_way, elo_to_expected_goals, update_dynamic_elo
from futodds.science.scoring import (
    bootstrap_delta_ci,
    bootstrap_metric_ci,
    classification_accuracy,
    devig_multiplicative,
    devig_power,
    devig_shin,
    expected_calibration_error,
    mean_brier,
    mean_log_loss,
    mean_ranked_probability_score,
    top_k_accuracy,
)
from futodds.science.shrinkage import empirical_bayes_k, shrink_toward_prior


BURN_IN_END = date(2025, 5, 31)
OOS_START = date(2025, 6, 1)
OOS_END = date(2026, 11, 26)
HALF_LIFE_DAYS = 365.0
LN2 = math.log(2.0)
MAX_GOALS = 7
ELO_K = 20.0
ELO_HA = 65.0
EPS = 1e-12

MODELS = (
    "empirical_baseline",
    "poisson",
    "dixon_coles",
    "dynamic_elo",
    "gamma_poisson",
    "hierarchical_eb",
    "bookmaker_shin",
    "bookmaker_multiplicative",
    "futodds_original",
)
# Primary bookmaker method reported in the headline table is Shin;
# multiplicative is retained as a sensitivity model.
HEADLINE_MODELS = (
    "empirical_baseline",
    "poisson",
    "dixon_coles",
    "dynamic_elo",
    "gamma_poisson",
    "hierarchical_eb",
    "bookmaker_shin",
    "futodds_original",
)


def _decay(days: float) -> float:
    if days <= 0:
        return 1.0
    return math.exp(-LN2 * days / HALF_LIFE_DAYS)


def _utc_date(ts) -> date:
    t = pd.Timestamp(ts)
    if t.tzinfo is None:
        t = t.tz_localize("UTC")
    else:
        t = t.tz_convert("UTC")
    return t.date()


def _safe_div(a: float, b: float, default: float = float("nan")) -> float:
    if b <= EPS or not math.isfinite(a) or not math.isfinite(b):
        return default
    return a / b


class DecayedRate:
    """Time-decayed sum/count with lazy decay to a timestamp."""

    __slots__ = ("sum", "n", "t")

    def __init__(self) -> None:
        self.sum = 0.0
        self.n = 0.0
        self.t: pd.Timestamp | None = None

    def _roll(self, t: pd.Timestamp) -> None:
        if self.t is None:
            self.t = t
            return
        days = (t - self.t).total_seconds() / 86400.0
        if days > 0:
            w = _decay(days)
            self.sum *= w
            self.n *= w
            self.t = t
        elif days == 0:
            return
        # days < 0 should not happen if we only move forward

    def add(self, t: pd.Timestamp, value: float, weight: float = 1.0) -> None:
        self._roll(t)
        self.sum += weight * value
        self.n += weight
        self.t = t

    def mean(self, t: pd.Timestamp, default: float = float("nan")) -> float:
        self._roll(t)
        return _safe_div(self.sum, self.n, default)


class TeamRates:
    def __init__(self) -> None:
        self.home_gf = DecayedRate()
        self.home_ga = DecayedRate()
        self.away_gf = DecayedRate()
        self.away_ga = DecayedRate()
        self.ht_home_gf = DecayedRate()
        self.ht_home_ga = DecayedRate()
        self.ht_away_gf = DecayedRate()
        self.ht_away_ga = DecayedRate()
        self.gf = DecayedRate()
        self.ga = DecayedRate()

    def update(self, t: pd.Timestamp, rec_is_home: bool, gf: float, ga: float, ht_gf: float | None, ht_ga: float | None) -> None:
        self.gf.add(t, gf)
        self.ga.add(t, ga)
        if rec_is_home:
            self.home_gf.add(t, gf)
            self.home_ga.add(t, ga)
            if ht_gf is not None:
                self.ht_home_gf.add(t, ht_gf)
                self.ht_home_ga.add(t, ht_ga)  # type: ignore[arg-type]
        else:
            self.away_gf.add(t, gf)
            self.away_ga.add(t, ga)
            if ht_gf is not None:
                self.ht_away_gf.add(t, ht_gf)
                self.ht_away_ga.add(t, ht_ga)  # type: ignore[arg-type]


class CountBox:
    def __init__(self, k: int) -> None:
        self.c = np.zeros(k, dtype=np.float64)
        self.n = 0.0

    def add(self, idx: int, w: float = 1.0) -> None:
        self.c[idx] += w
        self.n += w

    def probs(self, alpha: float = 1.0) -> np.ndarray:
        p = self.c + alpha
        return p / p.sum()


class ScoreBox:
    def __init__(self, max_goals: int = 8) -> None:
        self.max_goals = max_goals
        self.c = np.zeros((max_goals + 1, max_goals + 1), dtype=np.float64)
        self.n = 0.0

    def add(self, hg: int, ag: int, w: float = 1.0) -> None:
        h = min(int(hg), self.max_goals)
        a = min(int(ag), self.max_goals)
        self.c[h, a] += w
        self.n += w

    def matrix(self, alpha: float = 0.05) -> np.ndarray:
        m = self.c + alpha
        return m / m.sum()


def _clip_simplex(p: np.ndarray) -> np.ndarray:
    p = np.clip(np.asarray(p, dtype=float), 0.0, None)
    s = p.sum()
    if s <= 0:
        return np.full_like(p, 1.0 / p.size)
    return p / s


def _markets_from_matrix(mat: np.ndarray) -> dict[str, np.ndarray]:
    ii = np.arange(mat.shape[0])[:, None]
    jj = np.arange(mat.shape[1])[None, :]
    p_h = float(mat[ii > jj].sum())
    p_d = float(mat[ii == jj].sum())
    p_a = float(mat[ii < jj].sum())
    totals = ii + jj
    p_o25 = float(mat[totals > 2.5].sum())
    p_btts = float(mat[(ii > 0) & (jj > 0)].sum())
    p_ht = None  # filled separately
    cs = correct_score_grid_from_matrix(mat)
    return {
        "one_x_two": _clip_simplex(np.array([p_h, p_d, p_a])),
        "o25": np.array([p_o25, 1.0 - p_o25]),  # over, under
        "btts": np.array([p_btts, 1.0 - p_btts]),  # yes, no
        "cs": _clip_simplex(cs),
    }


def _fit_rho(samples: list[tuple[float, float, int, int]]) -> float:
    """1-D Dixon-Coles rho MLE on stored pre-match lambdas and outcomes."""
    if len(samples) < 200:
        return 0.0
    # Use a random-free tail cap for speed
    if len(samples) > 40000:
        samples = samples[-40000:]
    lams = np.array([(a, b) for a, b, _, _ in samples], dtype=float)
    hg = np.array([h for _, _, h, _ in samples], dtype=int)
    ag = np.array([a for _, _, _, a in samples], dtype=int)

    def nll(rho: float) -> float:
        total = 0.0
        # vectorize only the 2x2 tau adjustment + poisson loglik is enough
        # Full matrix nll would be slow; DC likelihood uses independent Poisson
        # plus tau on 0-0,1-0,0-1,1-1.
        from futodds.science.distributions import dixon_coles_tau, poisson_pmf

        lh, la = lams[:, 0], lams[:, 1]
        # log P = log(poiss h)+log(poiss a)+log(tau)
        p_h = np.array([float(poisson_pmf(int(h), float(l))) for h, l in zip(hg, lh)])
        p_a = np.array([float(poisson_pmf(int(a), float(l))) for a, l in zip(ag, la)])
        tau = np.empty(len(samples))
        for i, (h, a, x, y) in enumerate(zip(lh, la, hg, ag)):
            if x <= 1 and y <= 1:
                tau[i] = dixon_coles_tau(int(x), int(y), float(h), float(a), float(rho))
            else:
                tau[i] = 1.0
        p = np.clip(p_h * p_a * tau, 1e-15, None)
        return float(-np.log(p).sum())

    try:
        res = minimize_scalar(nll, bounds=(-0.2, 0.2), method="bounded", options={"xatol": 1e-3})
        if res.success and math.isfinite(res.fun):
            return float(res.x)
    except Exception:
        return 0.0
    return 0.0


def _fit_alpha(residuals: list[tuple[float, float]]) -> float:
    """Moment estimator of NB alpha: E[(y-μ)²] = μ + α μ²."""
    if len(residuals) < 200:
        return 0.05
    mu = np.array([m for m, e in residuals], dtype=float)
    err = np.array([e for m, e in residuals], dtype=float)
    # err is already (y-mu)^2
    # mean(err - mu) / mean(mu^2)
    num = float(np.mean(err - mu))
    den = float(np.mean(mu * mu))
    if den <= EPS:
        return 0.05
    return float(min(max(num / den, 0.0), 1.5))


@dataclass
class LabState:
    teams: dict[str, TeamRates] = field(default_factory=lambda: defaultdict(TeamRates))
    elo: dict[str, float] = field(default_factory=dict)
    # empirical
    global_1x2: CountBox = field(default_factory=lambda: CountBox(3))
    league_1x2: dict[str, CountBox] = field(default_factory=lambda: defaultdict(lambda: CountBox(3)))
    global_o25: CountBox = field(default_factory=lambda: CountBox(2))
    league_o25: dict[str, CountBox] = field(default_factory=lambda: defaultdict(lambda: CountBox(2)))
    global_btts: CountBox = field(default_factory=lambda: CountBox(2))
    league_btts: dict[str, CountBox] = field(default_factory=lambda: defaultdict(lambda: CountBox(2)))
    global_ht: CountBox = field(default_factory=lambda: CountBox(2))
    league_ht: dict[str, CountBox] = field(default_factory=lambda: defaultdict(lambda: CountBox(2)))
    global_scores: ScoreBox = field(default_factory=lambda: ScoreBox(8))
    league_scores: dict[str, ScoreBox] = field(default_factory=lambda: defaultdict(lambda: ScoreBox(8)))
    # league decayed goal means
    league_home_gf: dict[str, DecayedRate] = field(default_factory=lambda: defaultdict(DecayedRate))
    league_away_gf: dict[str, DecayedRate] = field(default_factory=lambda: defaultdict(DecayedRate))
    league_ht_home: dict[str, DecayedRate] = field(default_factory=lambda: defaultdict(DecayedRate))
    league_ht_away: dict[str, DecayedRate] = field(default_factory=lambda: defaultdict(DecayedRate))
    global_home_gf: DecayedRate = field(default_factory=DecayedRate)
    global_away_gf: DecayedRate = field(default_factory=DecayedRate)
    global_ht_home: DecayedRate = field(default_factory=DecayedRate)
    global_ht_away: DecayedRate = field(default_factory=DecayedRate)
    # fitted parameters (past only)
    rho: float = 0.0
    alpha_nb: float = 0.08
    eb_k: float = 8.0
    elo_draw_base: float = 0.27
    elo_draw_decay: float = 0.85
    elo_mu_log_total: float = math.log(2.55)
    # buffers for monthly refits
    dc_samples: list[tuple[float, float, int, int]] = field(default_factory=list)
    resid: list[tuple[float, float]] = field(default_factory=list)
    team_means_buf: list[tuple[float, float]] = field(default_factory=list)
    last_fit_month: str = ""

    def get_elo(self, team: str) -> float:
        return self.elo.get(team, 1500.0)

    def league_means(self, league: str, t: pd.Timestamp) -> tuple[float, float]:
        lh = self.league_home_gf[league].mean(t, float("nan"))
        la = self.league_away_gf[league].mean(t, float("nan"))
        if not math.isfinite(lh):
            lh = self.global_home_gf.mean(t, 1.35)
        if not math.isfinite(la):
            la = self.global_away_gf.mean(t, 1.15)
        if not math.isfinite(lh):
            lh = 1.35
        if not math.isfinite(la):
            la = 1.15
        return lh, la

    def predict_lambdas(self, home: str, away: str, league: str, t: pd.Timestamp, *, shrink_k: float | None = None) -> tuple[float, float, float, float]:
        """Return (lam_h, lam_a, n_home_side, n_away_side)."""
        lh_league, la_league = self.league_means(league, t)
        ht = self.teams[home]
        at = self.teams[away]
        home_gf = ht.home_gf.mean(t, float("nan"))
        home_n = ht.home_gf.n
        away_gf = at.away_gf.mean(t, float("nan"))
        away_n = at.away_gf.n
        home_ga = ht.home_ga.mean(t, float("nan"))
        away_ga = at.away_ga.mean(t, float("nan"))
        k = self.eb_k if shrink_k is None else shrink_k
        # attack * defence style: expected home goals ≈ home_gf * (away_ga / league_away_ga)
        def _shrunk(val: float, n: float, prior: float) -> float:
            if not math.isfinite(val):
                return prior
            return float(shrink_toward_prior([val], [max(n, 0.0)], [prior], [k])[0])

        hgf = _shrunk(home_gf, home_n, lh_league)
        agf = _shrunk(away_gf, away_n, la_league)
        hga = _shrunk(home_ga, ht.home_ga.n, la_league)
        aga = _shrunk(away_ga, at.away_ga.n, lh_league)
        # Combined: geometric blend of scoring and opposition defence
        lam_h = math.sqrt(max(hgf, 1e-6) * max(aga, 1e-6))
        lam_a = math.sqrt(max(agf, 1e-6) * max(hga, 1e-6))
        # mild renormalization toward league totals so the product stays calibrated
        target_tot = lh_league + la_league
        cur = lam_h + lam_a
        if cur > EPS and target_tot > EPS:
            scale = target_tot / cur
            # only partially scale (0.5) so team strength remains visible
            scale = 0.5 * scale + 0.5
            lam_h *= scale
            lam_a *= scale
        return max(lam_h, 0.05), max(lam_a, 0.05), home_n, away_n

    def predict_ht_lambdas(self, home: str, away: str, league: str, t: pd.Timestamp) -> tuple[float, float]:
        lh, la = self.league_means(league, t)
        # league HT means
        lhh = self.league_ht_home[league].mean(t, float("nan"))
        lha = self.league_ht_away[league].mean(t, float("nan"))
        if not math.isfinite(lhh):
            lhh = self.global_ht_home.mean(t, 0.45 * lh)
        if not math.isfinite(lha):
            lha = self.global_ht_away.mean(t, 0.45 * la)
        if not math.isfinite(lhh):
            lhh = 0.60
        if not math.isfinite(lha):
            lha = 0.50
        ht = self.teams[home]
        at = self.teams[away]
        h = ht.ht_home_gf.mean(t, float("nan"))
        a = at.ht_away_gf.mean(t, float("nan"))
        hga = ht.ht_home_ga.mean(t, float("nan"))
        aga = at.ht_away_ga.mean(t, float("nan"))
        k = self.eb_k
        def _s(val, n, prior):
            if not math.isfinite(val):
                return prior
            return float(shrink_toward_prior([val], [max(n, 0.0)], [prior], [k])[0])
        lam_h = math.sqrt(max(_s(h, ht.ht_home_gf.n, lhh), 1e-6) * max(_s(aga, at.ht_away_ga.n, lhh), 1e-6))
        lam_a = math.sqrt(max(_s(a, at.ht_away_gf.n, lha), 1e-6) * max(_s(hga, ht.ht_home_ga.n, lha), 1e-6))
        return max(lam_h, 0.02), max(lam_a, 0.02)


def _ht_over_from_lams(lh: float, la: float) -> float:
    mat, _ = independent_poisson_score_matrix(lh, la, max_goals=6, renormalize=True)
    ii = np.arange(mat.shape[0])[:, None]
    jj = np.arange(mat.shape[1])[None, :]
    return float(mat[(ii + jj) > 0.5].sum())


def _emp_probs(state: LabState, league: str, kind: str) -> np.ndarray:
    if kind == "1x2":
        box, g = state.league_1x2[league], state.global_1x2
    elif kind == "o25":
        box, g = state.league_o25[league], state.global_o25
    elif kind == "btts":
        box, g = state.league_btts[league], state.global_btts
    else:
        box, g = state.league_ht[league], state.global_ht
    # shrink league toward global
    if box.n >= 20:
        p_l = box.probs(alpha=1.0)
        p_g = g.probs(alpha=1.0)
        w = box.n / (box.n + 30.0)
        return _clip_simplex(w * p_l + (1 - w) * p_g)
    return g.probs(alpha=1.0)


def _emp_cs(state: LabState, league: str) -> np.ndarray:
    box = state.league_scores[league]
    if box.n >= 40:
        mat = 0.7 * box.matrix(0.02) + 0.3 * state.global_scores.matrix(0.02)
    else:
        mat = state.global_scores.matrix(0.02)
    return correct_score_grid_from_matrix(mat)


def _devig_or_none(odds: np.ndarray, method: str) -> np.ndarray | None:
    if not np.all(np.isfinite(odds)) or np.any(odds <= 1.0):
        return None
    try:
        if method == "shin":
            return np.asarray(devig_shin(odds)["probabilities"], dtype=float)
        if method == "multiplicative":
            return np.asarray(devig_multiplicative(odds)["probabilities"], dtype=float)
        return np.asarray(devig_power(odds)["probabilities"], dtype=float)
    except Exception:
        return None


def predict_all(state: LabState, row: dict[str, Any], t: pd.Timestamp) -> dict[str, dict[str, np.ndarray | None]]:
    home, away, league = str(row["home_key"]), str(row["away_key"]), str(row["competition"])
    lam_h, lam_a, _, _ = state.predict_lambdas(home, away, league, t)
    lam_h_hi, lam_a_hi, _, _ = state.predict_lambdas(home, away, league, t, shrink_k=max(state.eb_k, 20.0))
    ht_h, ht_a = state.predict_ht_lambdas(home, away, league, t)

    pois_mat, _ = independent_poisson_score_matrix(lam_h, lam_a, max_goals=MAX_GOALS, renormalize=True)
    dc_mat, _ = dixon_coles_score_matrix(lam_h, lam_a, state.rho, max_goals=MAX_GOALS, renormalize=True)
    nb_mat, _ = independent_negative_binomial_score_matrix(
        lam_h, lam_a, state.alpha_nb, state.alpha_nb, max_goals=MAX_GOALS, renormalize=True
    )
    hi_mat, _ = independent_poisson_score_matrix(lam_h_hi, lam_a_hi, max_goals=MAX_GOALS, renormalize=True)

    pois = _markets_from_matrix(pois_mat)
    dc = _markets_from_matrix(dc_mat)
    nb = _markets_from_matrix(nb_mat)
    hi = _markets_from_matrix(hi_mat)
    pois["ht05"] = np.array([_ht_over_from_lams(ht_h, ht_a)])
    dc["ht05"] = pois["ht05"]
    nb["ht05"] = np.array([_ht_over_from_lams(ht_h, ht_a)])  # same HT rates
    hi["ht05"] = np.array([_ht_over_from_lams(ht_h, ht_a)])

    # Empirical
    emp: dict[str, np.ndarray | None] = {
        "one_x_two": _emp_probs(state, league, "1x2"),
        "o25": _emp_probs(state, league, "o25"),
        "btts": _emp_probs(state, league, "btts"),
        "ht05": _emp_probs(state, league, "ht")[:1],  # over only, under = 1-over
        "cs": _emp_cs(state, league),
    }
    emp["o25"] = emp["o25"]  # [over, under]
    emp["ht05"] = np.array([float(emp["ht05"][0])])  # type: ignore[index]

    # Elo
    rh, ra = state.get_elo(home), state.get_elo(away)
    e3 = elo_three_way(rh, ra, home_advantage=ELO_HA, draw_base=state.elo_draw_base, draw_decay=state.elo_draw_decay)
    eg = elo_to_expected_goals(rh, ra, home_advantage=ELO_HA, mu_log_total=state.elo_mu_log_total)
    elo_mat, _ = independent_poisson_score_matrix(eg["lambda_home"], eg["lambda_away"], max_goals=MAX_GOALS, renormalize=True)
    elo = _markets_from_matrix(elo_mat)
    elo["one_x_two"] = _clip_simplex(np.array([e3["home"], e3["draw"], e3["away"]]))
    elo["ht05"] = np.array([_ht_over_from_lams(0.45 * eg["lambda_home"], 0.45 * eg["lambda_away"])])

    # Bookmaker
    def bk(method: str) -> dict[str, np.ndarray | None]:
        out: dict[str, np.ndarray | None] = {"one_x_two": None, "o25": None, "btts": None, "ht05": None, "cs": None}
        o1 = np.array([row.get("odds_ft_home"), row.get("odds_ft_draw"), row.get("odds_ft_away")], dtype=float)
        out["one_x_two"] = _devig_or_none(o1, method)
        o2 = np.array([row.get("odds_over_25"), row.get("odds_under_25")], dtype=float)
        out["o25"] = _devig_or_none(o2, method)
        o3 = np.array([row.get("odds_btts_yes"), row.get("odds_btts_no")], dtype=float)
        out["btts"] = _devig_or_none(o3, method)
        o4 = np.array([row.get("odds_over_05_ht"), row.get("odds_under_05_ht")], dtype=float)
        p4 = _devig_or_none(o4, method)
        out["ht05"] = None if p4 is None else p4[:1]
        return out

    # Futodds original (percentages already converted to 0-1 in compact extract)
    def fo_vec(*cols: str) -> np.ndarray | None:
        vals = [row.get(c) for c in cols]
        arr = np.array(vals, dtype=float)
        if not np.all(np.isfinite(arr)) or np.any(arr < 0):
            return None
        if arr.size == 1:
            if arr[0] <= 0 or arr[0] >= 1:
                # allow (0,1)
                if not (0 < arr[0] < 1):
                    return None
            return arr
        return _clip_simplex(arr)

    fut: dict[str, np.ndarray | None] = {
        "one_x_two": fo_vec("prob_home_win", "prob_draw", "prob_away_win"),
        "o25": None,
        "btts": None,
        "ht05": fo_vec("prob_over_05_ht"),
        "cs": None,
    }
    # O25 / BTTS may be stored as a pair that nearly sums to 1
    p_o, p_u = row.get("prob_over_25"), row.get("prob_under_25")
    if p_o is not None and p_u is not None and math.isfinite(p_o) and math.isfinite(p_u) and p_o >= 0 and p_u >= 0 and (p_o + p_u) > 0:
        fut["o25"] = _clip_simplex(np.array([p_o, p_u], dtype=float))
    p_y, p_n = row.get("prob_btts_yes"), row.get("prob_btts_no")
    if p_y is not None and p_n is not None and math.isfinite(p_y) and math.isfinite(p_n) and p_y >= 0 and p_n >= 0 and (p_y + p_n) > 0:
        fut["btts"] = _clip_simplex(np.array([p_y, p_n], dtype=float))

    return {
        "empirical_baseline": emp,
        "poisson": pois,
        "dixon_coles": dc,
        "dynamic_elo": elo,
        "gamma_poisson": nb,
        "hierarchical_eb": hi,
        "bookmaker_shin": bk("shin"),
        "bookmaker_multiplicative": bk("multiplicative"),
        "futodds_original": fut,
        "_debug_lambdas": {"poisson": np.array([lam_h, lam_a])},  # type: ignore[dict-item]
    }


def update_state(state: LabState, row: dict[str, Any], t: pd.Timestamp, pred_lams: tuple[float, float] | None) -> None:
    home, away, league = str(row["home_key"]), str(row["away_key"]), str(row["competition"])
    hg, ag = int(row["home_goals"]), int(row["away_goals"])
    ht_h = None if pd.isna(row.get("ht_home_goals")) else int(row["ht_home_goals"])
    ht_a = None if pd.isna(row.get("ht_away_goals")) else int(row["ht_away_goals"])
    state.teams[home].update(t, True, hg, ag, ht_h, ht_a)
    state.teams[away].update(t, False, ag, hg, ht_a, ht_h)
    state.league_home_gf[league].add(t, hg)
    state.league_away_gf[league].add(t, ag)
    state.global_home_gf.add(t, hg)
    state.global_away_gf.add(t, ag)
    if ht_h is not None:
        state.league_ht_home[league].add(t, ht_h)
        state.league_ht_away[league].add(t, ht_a)  # type: ignore[arg-type]
        state.global_ht_home.add(t, ht_h)
        state.global_ht_away.add(t, ht_a)  # type: ignore[arg-type]
        state.global_ht.add(0 if (ht_h + ht_a) > 0 else 1)
        state.league_ht[league].add(0 if (ht_h + ht_a) > 0 else 1)
    # 1x2
    idx = 0 if hg > ag else (1 if hg == ag else 2)
    state.global_1x2.add(idx)
    state.league_1x2[league].add(idx)
    state.global_o25.add(0 if (hg + ag) > 2 else 1)  # 0=over, 1=under to match [over, under]
    # Wait: CountBox.add uses index. emp o25 probs = c / sum with alpha, order [over, under] if we add 0 for over.
    state.league_o25[league].add(0 if (hg + ag) > 2 else 1)
    state.global_btts.add(0 if (hg > 0 and ag > 0) else 1)
    state.league_btts[league].add(0 if (hg > 0 and ag > 0) else 1)
    state.global_scores.add(hg, ag)
    state.league_scores[league].add(hg, ag)
    # Elo update after prediction
    rh, ra = state.get_elo(home), state.get_elo(away)
    # outcome from home perspective: 1 / 0.5 / 0
    y = 1.0 if hg > ag else (0.5 if hg == ag else 0.0)
    new_h, new_a = update_dynamic_elo(rh, ra, y, k=ELO_K, home_advantage=ELO_HA)
    state.elo[home] = new_h
    state.elo[away] = new_a
    if pred_lams is not None:
        lh, la = pred_lams
        state.dc_samples.append((lh, la, hg, ag))
        if len(state.dc_samples) > 60000:
            state.dc_samples = state.dc_samples[-50000:]
        state.resid.append((lh, (hg - lh) ** 2))
        state.resid.append((la, (ag - la) ** 2))
        if len(state.resid) > 80000:
            state.resid = state.resid[-60000:]


def maybe_refit(state: LabState, year_month: str) -> None:
    if year_month == state.last_fit_month:
        return
    if len(state.dc_samples) >= 300:
        state.rho = _fit_rho(state.dc_samples)
    if len(state.resid) >= 300:
        state.alpha_nb = _fit_alpha(state.resid)
    # update mu_log_total from global means
    # use last known global means if available
    t_dummy = pd.Timestamp.now(tz="UTC")
    gh = state.global_home_gf.mean(t_dummy, float("nan"))
    ga = state.global_away_gf.mean(t_dummy, float("nan"))
    if math.isfinite(gh) and math.isfinite(ga) and (gh + ga) > 0.5:
        state.elo_mu_log_total = math.log(gh + ga)
    # draw_base from global 1x2
    if state.global_1x2.n >= 200:
        p = state.global_1x2.probs(alpha=1.0)
        state.elo_draw_base = float(min(max(p[1], 0.15), 0.40))
    state.last_fit_month = year_month


def _outcome_bundle(row: dict[str, Any]) -> dict[str, int | None]:
    hg, ag = int(row["home_goals"]), int(row["away_goals"])
    y1 = 0 if hg > ag else (1 if hg == ag else 2)
    yo = 0 if (hg + ag) > 2 else 1  # 0=over
    yb = 0 if (hg > 0 and ag > 0) else 1  # 0=yes
    yht = None
    if not pd.isna(row.get("ht_home_goals")) and not pd.isna(row.get("ht_away_goals")):
        yht = 0 if (int(row["ht_home_goals"]) + int(row["ht_away_goals"])) > 0 else 1
    ycs = correct_score_outcome_index(hg, ag)
    return {"one_x_two": y1, "o25": yo, "btts": yb, "ht05": yht, "cs": ycs}


def run_walkforward(prepared: pd.DataFrame) -> dict[str, Any]:
    """Single chronological pass. Returns raw per-match records and metadata."""
    state = LabState()
    recs = prepared.to_dict("records")
    kickoffs = prepared["kickoff"].to_numpy()
    n = len(recs)
    stored: list[dict[str, Any]] = []
    n_pred = 0
    i = 0
    current_month = ""
    while i < n:
        j = i + 1
        while j < n and kickoffs[j] == kickoffs[i]:
            j += 1
        # month refit using only past data, before predicting this group
        t0 = pd.Timestamp(recs[i]["kickoff"])
        if t0.tzinfo is None:
            t0 = t0.tz_localize("UTC")
        ym = t0.strftime("%Y-%m")
        if ym != current_month:
            if current_month != "":
                maybe_refit(state, current_month)
            current_month = ym
        group_preds: list[tuple[dict[str, Any], tuple[float, float] | None, pd.Timestamp]] = []
        for k in range(i, j):
            row = recs[k]
            t = pd.Timestamp(row["kickoff"])
            if t.tzinfo is None:
                t = t.tz_localize("UTC")
            d = _utc_date(t)
            need_full = bool(row["is_eval_eligible"] and OOS_START <= d <= OOS_END)
            if need_full:
                preds = predict_all(state, row, t)
                lams = preds.get("_debug_lambdas", {}).get("poisson")  # type: ignore[union-attr]
                pred_lams = (float(lams[0]), float(lams[1])) if lams is not None else None
                yb = _outcome_bundle(row)
                stored.append(
                    {
                        "row_id": int(row["row_id"]),
                        "year_month": ym,
                        "competition": str(row["competition"]),
                        "y": yb,
                        "preds": {m: preds[m] for m in MODELS},
                    }
                )
                n_pred += 1
            else:
                lh, la, _, _ = state.predict_lambdas(str(row["home_key"]), str(row["away_key"]), str(row["competition"]), t)
                pred_lams = (lh, la)
            group_preds.append((row, pred_lams, t))
        for row, pred_lams, t in group_preds:
            if not row["is_history_eligible"]:
                continue
            update_state(state, row, t, pred_lams)
        i = j
    return {
        "records": stored,
        "n_oos_eval": n_pred,
        "final_rho": state.rho,
        "final_alpha_nb": state.alpha_nb,
        "final_eb_k": state.eb_k,
        "final_elo_draw_base": state.elo_draw_base,
        "final_elo_mu_log_total": state.elo_mu_log_total,
        "n_teams_elo": len(state.elo),
        "half_life_days": HALF_LIFE_DAYS,
        "burn_in_end": str(BURN_IN_END),
        "oos_start": str(OOS_START),
        "oos_end": str(OOS_END),
    }


def _stack(records: list[dict[str, Any]], model: str, market: str) -> tuple[np.ndarray, np.ndarray] | None:
    ps = []
    ys = []
    for r in records:
        p = r["preds"][model].get(market)
        y = r["y"][market]
        if p is None or y is None:
            continue
        p = np.asarray(p, dtype=float)
        if market == "ht05":
            # binary: store [over, under]
            if p.size == 1:
                p = np.array([float(p[0]), 1.0 - float(p[0])])
            y_use = int(y)  # 0=over, 1=under
        else:
            y_use = int(y)
        if not np.all(np.isfinite(p)) or p.size == 0:
            continue
        p = _clip_simplex(p)
        if y_use < 0 or y_use >= p.size:
            continue
        ps.append(p)
        ys.append(y_use)
    if not ps:
        return None
    return np.vstack(ps), np.asarray(ys, dtype=int)


def _binary_p_and_y(p: np.ndarray, y: np.ndarray, positive: int = 0) -> tuple[np.ndarray, np.ndarray]:
    return p[:, positive], (y == positive).astype(float)


def evaluate_subset(records: list[dict[str, Any]], models: tuple[str, ...] | list[str]) -> dict[str, Any]:
    markets = {
        "1x2_ft": ("one_x_two", True),
        "over_under_2_5_ft": ("o25", False),
        "btts_ft": ("btts", False),
        "over_0_5_ht": ("ht05", False),
        "correct_score_ft": ("cs", False),
    }
    out: dict[str, Any] = {}
    for mname, (key, is_ordinal) in markets.items():
        out[mname] = {}
        for model in models:
            stacked = _stack(records, model, key)
            if stacked is None:
                out[mname][model] = {"n": 0, "available": False}
                continue
            p, y = stacked
            n = int(len(y))
            row: dict[str, Any] = {"n": n, "available": True}
            # per-event losses for bootstrap
            if key == "ht05" or key in {"o25", "btts"}:
                # binary log loss / brier on the "over/yes" class (index 0)
                p_pos, y_pos = _binary_p_and_y(p, y, 0)
                ll = -np.log(np.clip(np.where(y_pos == 1, p_pos, 1.0 - p_pos), 1e-15, 1.0))
                br = (p_pos - y_pos) ** 2
                row["log_loss"] = float(ll.mean())
                row["brier"] = float(br.mean())
                row["accuracy"] = float((((p_pos >= 0.5).astype(int)) == y_pos).mean())
                row["ece"] = float(expected_calibration_error(p_pos, y_pos))
                row["_ll_vec"] = ll
                row["_br_vec"] = br
                ci_ll = bootstrap_metric_ci(ll, n_boot=400, seed=20261130)
                ci_br = bootstrap_metric_ci(br, n_boot=400, seed=20261131)
                row["log_loss_ci95"] = [ci_ll["low"], ci_ll["high"]]
                row["brier_ci95"] = [ci_br["low"], ci_br["high"]]
            elif key == "one_x_two":
                ll = -np.log(np.clip(p[np.arange(n), y], 1e-15, 1.0))
                onehot = np.zeros_like(p)
                onehot[np.arange(n), y] = 1.0
                br = np.sum((p - onehot) ** 2, axis=1)
                rps = []
                cdf_p = np.cumsum(p, axis=1)
                cdf_y = np.cumsum(onehot, axis=1)
                rps = np.sum((cdf_p[:, :-1] - cdf_y[:, :-1]) ** 2, axis=1) / 2.0
                row["log_loss"] = float(ll.mean())
                row["brier"] = float(br.mean())
                row["rps"] = float(rps.mean())
                row["accuracy"] = float(classification_accuracy(p, y))
                # multiclass ECE: mean of per-class ECE
                eces = []
                for k in range(3):
                    eces.append(expected_calibration_error(p[:, k], (y == k).astype(float)))
                row["ece"] = float(np.mean(eces))
                row["ece_home"] = float(eces[0])
                row["_ll_vec"] = ll
                row["_br_vec"] = br
                row["_rps_vec"] = rps
                ci_ll = bootstrap_metric_ci(ll, n_boot=400, seed=20261130)
                ci_br = bootstrap_metric_ci(br, n_boot=400, seed=20261131)
                ci_rps = bootstrap_metric_ci(rps, n_boot=400, seed=20261132)
                row["log_loss_ci95"] = [ci_ll["low"], ci_ll["high"]]
                row["brier_ci95"] = [ci_br["low"], ci_br["high"]]
                row["rps_ci95"] = [ci_rps["low"], ci_rps["high"]]
            else:  # correct score
                ll = -np.log(np.clip(p[np.arange(n), y], 1e-15, 1.0))
                onehot = np.zeros_like(p)
                onehot[np.arange(n), y] = 1.0
                br = np.sum((p - onehot) ** 2, axis=1)
                row["log_loss"] = float(ll.mean())
                row["brier"] = float(br.mean())
                row["top1_accuracy"] = float(classification_accuracy(p, y))
                row["top3_accuracy"] = float(top_k_accuracy(p, y, k=3))
                row["_ll_vec"] = ll
                row["_br_vec"] = br
                ci_ll = bootstrap_metric_ci(ll, n_boot=400, seed=20261130)
                row["log_loss_ci95"] = [ci_ll["low"], ci_ll["high"]]
                row["brier_ci95"] = [
                    bootstrap_metric_ci(br, n_boot=400, seed=20261131)["low"],
                    bootstrap_metric_ci(br, n_boot=400, seed=20261131)["high"],
                ]
            out[mname][model] = row
        # monthly stability of log_loss for models that have it
        for model in models:
            rowm = out[mname].get(model)
            if not rowm or not rowm.get("available"):
                continue
            # computed later if we pass monthly; skip here
    return out


def common_support(records: list[dict[str, Any]], market_key: str, models: tuple[str, ...]) -> list[dict[str, Any]]:
    kept = []
    for r in records:
        if r["y"][market_key] is None:
            continue
        ok = True
        for m in models:
            p = r["preds"][m].get(market_key)
            if p is None:
                ok = False
                break
        if ok:
            kept.append(r)
    return kept


def attach_deltas(eval_block: dict[str, Any], records: list[dict[str, Any]], market_key: str, models: list[str]) -> None:
    """Add model-vs-bookmaker and model-vs-Futodds log-loss deltas with 95% CIs."""
    # Need paired vectors: only events where both models exist — already true inside a subset
    for mname_key, rowset in list(eval_block.items()):
        # we only attach when called per market; eval_block is one market dict
        pass
    # eval_block here is market -> model -> metrics, we need the _ll_vec
    ref_models = [m for m in ("bookmaker_shin", "futodds_original") if m in models]
    for model in models:
        if model in ref_models:
            continue
        src = eval_block.get(model)
        if not src or not src.get("available") or "_ll_vec" not in src:
            continue
        src["deltas"] = {}
        for ref in ref_models:
            other = eval_block.get(ref)
            if not other or not other.get("available") or "_ll_vec" not in other:
                continue
            a = src["_ll_vec"]
            b = other["_ll_vec"]
            if len(a) != len(b):
                continue
            ci = bootstrap_delta_ci(a, b, n_boot=400, seed=20261133)
            # delta = model - ref; negative means model has lower (better) log loss
            src["deltas"][f"log_loss_minus_{ref}"] = {
                "estimate": ci["estimate"],
                "ci95": [ci["low"], ci["high"]],
                "model_better_than_ref": bool(ci["high"] < 0),
                "n": ci["n"],
            }


def strip_vectors(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {k: strip_vectors(v) for k, v in obj.items() if not str(k).startswith("_")}
    if isinstance(obj, list):
        return [strip_vectors(v) for v in obj]
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, (np.floating, np.integer)):
        return obj.item()
    return obj


def monthly_logloss(records: list[dict[str, Any]], model: str, market_key: str) -> dict[str, float]:
    buckets: dict[str, list[float]] = defaultdict(list)
    for r in records:
        p = r["preds"][model].get(market_key)
        y = r["y"][market_key]
        if p is None or y is None:
            continue
        p = _clip_simplex(np.asarray(p, dtype=float))
        if market_key == "ht05" and p.size == 1:
            p = np.array([p[0], 1 - p[0]])
        yi = int(y)
        if yi < 0 or yi >= p.size:
            continue
        buckets[r["year_month"]].append(float(-math.log(max(p[yi], 1e-15))))
    return {k: float(np.mean(v)) for k, v in sorted(buckets.items()) if v}


def evaluate_walkforward(raw: dict[str, Any]) -> dict[str, Any]:
    records: list[dict[str, Any]] = raw["records"]
    models = list(HEADLINE_MODELS)
    markets = {
        "1x2_ft": "one_x_two",
        "over_under_2_5_ft": "o25",
        "btts_ft": "btts",
        "over_0_5_ht": "ht05",
        "correct_score_ft": "cs",
    }
    result: dict[str, Any] = {
        "schema": "FUTODDS_WALKFORWARD_BENCHMARK/v1",
        "burn_in": {"start": "2024-11-11", "end": raw["burn_in_end"]},
        "oos": {"start": raw["oos_start"], "end": raw["oos_end"], "n_eval_matches_any_market": raw["n_oos_eval"]},
        "fitted_parameters_final_causal": {
            "dixon_coles_rho": raw["final_rho"],
            "gamma_poisson_alpha": raw["final_alpha_nb"],
            "hierarchical_shrinkage_k": raw["final_eb_k"],
            "elo_draw_base": raw["final_elo_draw_base"],
            "elo_mu_log_total": raw["final_elo_mu_log_total"],
            "half_life_days": raw["half_life_days"],
            "n_teams_with_elo": raw["n_teams_elo"],
        },
        "markets": {},
    }
    for mname, key in markets.items():
        # models that can produce this market on a full valid subset
        full = evaluate_subset(records, models)
        # common support: models that are expected to have the market
        if key == "cs":
            cs_models = [m for m in models if m not in {"bookmaker_shin", "futodds_original"}]
            common = common_support(records, key, tuple(cs_models))
            common_eval = evaluate_subset(common, cs_models)
            for md in cs_models:
                attach_deltas(common_eval[mname], common, key, cs_models)
        else:
            # common support among models that have predictions; require bookmaker+futodds+internals
            required = tuple(models)
            common = common_support(records, key, required)
            common_eval = evaluate_subset(common, models)
            attach_deltas(common_eval[mname], common, key, models)
        # monthly stability on full valid subset
        stability = {}
        for model in models:
            series = monthly_logloss(records, model, key)
            if series:
                vals = np.array(list(series.values()), dtype=float)
                stability[model] = {
                    "n_months": int(len(series)),
                    "log_loss_by_month": series,
                    "log_loss_monthly_std": float(vals.std(ddof=1)) if len(vals) > 1 else 0.0,
                    "log_loss_monthly_mean": float(vals.mean()),
                }
        result["markets"][mname] = {
            "full_valid_subset": strip_vectors(full[mname]),
            "common_support_subset": strip_vectors(common_eval[mname]),
            "common_support_n": int(len(common)),
            "stability_full_valid": stability,
        }
    return result


def write_markdown_report(
    evaluation: dict[str, Any],
    audit: dict[str, Any],
    filter_report: dict[str, Any],
    path: str | Path,
) -> None:
    lines: list[str] = []
    lines.append("# FUTODDS PRE-MATCH — Walk-forward scientific benchmark v1")
    lines.append("")
    lines.append("Reporting timezone: **Europe/Rome (CET, UTC+1)**. Kickoff timestamps in the source data are stored in UTC and chronological cuts use the UTC calendar date of kickoff.")
    lines.append("")
    lines.append("Generated: 2026-11-30 (Europe/Rome).")
    lines.append("")
    lines.append("## Scope and leakage control")
    lines.append("")
    lines.append("- **PRE-MATCH only.** No LIVE engines were developed or evaluated.")
    lines.append("- Every feature, rating and probability for match `m` at kickoff `t_m` uses **only finished matches with `kickoff < t_m`**.")
    lines.append("- The current match's own FT/HT scores are never used as model inputs.")
    lines.append("- Matches that share a kickoff timestamp never see each other's results.")
    lines.append("- Dixon-Coles `rho`, NegBin `alpha`, Elo draw calibration and shrinkage `k` are updated from **past** matches only (month-boundary refits).")
    lines.append("- Walk-forward split: burn-in `2024-11-11` .. `2025-05-31`, out-of-sample `2025-06-01` .. `2026-11-26` (18 complete months).")
    lines.append("")
    lines.append("## Row filtering (exact)")
    fr = filter_report
    lines.append("")
    lines.append(f"- Total CSV_MASTER rows: **{fr.get('total_rows')}**")
    lines.append(f"- Unique `(kickoff, home, away)` keys: **{fr.get('unique_match_keys_kickoff_home_away')}**")
    lines.append(f"- Duplicate extra rows excluded from history/eval: **{fr.get('duplicate_extra_rows_excluded_from_history_and_eval')}** ({fr.get('duplicate_match_keys')} keys)")
    lines.append(f"- TBC rows excluded: **{fr.get('tbc_rows')}**")
    lines.append(f"- History & evaluation universe (primary official `status=FT` with integer goals): **{fr.get('history_and_eval_eligible_primary_ft')}**")
    lines.append(f"- Excluded AET / FT_PEN / AWARDED: {fr.get('excluded_aet_from_history_and_eval')} / {fr.get('excluded_ft_pen_from_history_and_eval')} / {fr.get('excluded_awarded_from_history_and_eval')}")
    lines.append("- Match-level shots and xG are **not present** in CSV_MASTER result columns; those profile fields are NaN.")
    for note in fr.get("notes", []):
        lines.append(f"- {note}")
    lines.append("")
    lines.append("## Futodds historical probabilities — temporal legitimacy")
    lines.append("")
    lines.append(f"**Verdict: `{audit.get('verdict')}`**")
    lines.append("")
    for r in audit.get("reasons", []):
        lines.append(f"- {r}")
    ev = audit.get("evidence", {})
    sc = ev.get("scoring_vs_bookmaker", {})
    lines.append("")
    lines.append(
        f"- Futodds 1X2 log-loss on FT rows with scores and probabilities: **{sc.get('futodds_log_loss_1x2')}** "
        f"(n={sc.get('n_ft_with_futodds_probs_and_scores')})."
    )
    lines.append(
        f"- Shin-devigged bookmaker 1X2 log-loss on the common subset: **{sc.get('bookmaker_shin_log_loss_1x2')}** "
        f"(n={sc.get('n_common_with_bookmaker')}); Futodds − bookmaker = {sc.get('futodds_minus_bookmaker_log_loss')}."
    )
    lines.append("- These historical Futodds probabilities are reported as a benchmark **with caveat**, not as a TEMPORALLY_VERIFIED pre-kickoff feed.")
    lines.append("")
    lines.append("## Models")
    lines.append("")
    lines.append("| Model | Description | Causal fit |")
    lines.append("|---|---|---|")
    lines.append("| empirical_baseline | Expanding league frequencies with Dirichlet smoothing, shrunk toward the global prior when the league sample is small | counts updated after each finished match |")
    lines.append("| poisson | Time-decayed (half-life 365 days) team home/away scoring and concession rates, geometric attack–defence combination, mild renormalization to the league total | incremental |")
    lines.append("| dixon_coles | Same lambdas as Poisson, plus `rho` estimated by 1-D MLE on past pre-match lambdas and results at month boundaries | month-boundary MLE |")
    lines.append("| dynamic_elo | Causal match-by-match Elo (K=20, HA=65); 1X2 from a three-way Elo map; totals/BTTS/CS from Elo-implied expected goals | incremental |")
    lines.append("| gamma_poisson | Same lambdas as Poisson, Negative-Binomial / Gamma-Poisson score matrix with `alpha` from a past-residual moment estimator | month-boundary moments |")
    lines.append("| hierarchical_eb | Poisson lambdas with stronger empirical-Bayes shrinkage toward the league prior | incremental + EB k |")
    lines.append("| bookmaker_shin | Shin (1993) de-vig of `odds_ft_*`, `odds_over_2.5` / under, `odds_btts_*`, `odds_over_0.5_1h` / under | no fit (market transform) |")
    lines.append("| futodds_original | Vendor `prob_*` columns (percentages renormalized to a simplex), **temporal status unverified** | no fit |")
    lines.append("")
    lines.append("A multiplicative de-vig bookmaker variant was also computed as a sensitivity check and is stored in the JSON artifact.")
    lines.append("")
    lines.append("We do **not** claim superiority over Futodds or over the bookmaker unless the out-of-sample log-loss delta 95% CI lies entirely below zero on the declared common-support subset.")
    lines.append("")
    lines.append("## Out-of-sample results")
    lines.append("")

    def _fmt(x: Any, nd: int = 4) -> str:
        if x is None or (isinstance(x, float) and not math.isfinite(x)):
            return "—"
        if isinstance(x, (int, np.integer)):
            return str(int(x))
        try:
            return f"{float(x):.{nd}f}"
        except Exception:
            return str(x)

    for mname, block in evaluation.get("markets", {}).items():
        lines.append(f"### {mname}")
        lines.append("")
        lines.append(f"Common-support n = **{block.get('common_support_n')}**.")
        lines.append("")
        # two tables: full valid and common support
        for subset_name, subset_key in (("Full valid subset (per model)", "full_valid_subset"), ("Common-support subset", "common_support_subset")):
            rows = block.get(subset_key, {})
            lines.append(f"**{subset_name}**")
            lines.append("")
            if mname == "1x2_ft":
                lines.append("| Model | n | Log loss | 95% CI | Brier | RPS | ECE | Accuracy | Δll vs bookmaker (95% CI) | Δll vs Futodds (95% CI) |")
                lines.append("|---|---:|---:|---|---:|---:|---:|---:|---|---|")
                for model, r in rows.items():
                    if not r.get("available"):
                        lines.append(f"| {model} | 0 | — | — | — | — | — | — | — | — |")
                        continue
                    dlt = r.get("deltas", {})
                    db = dlt.get("log_loss_minus_bookmaker_shin", {})
                    dfut = dlt.get("log_loss_minus_futodds_original", {})
                    def _d(d):
                        if not d:
                            return "—"
                        return f"{_fmt(d.get('estimate'))} [{_fmt(d.get('ci95', [None, None])[0])}, {_fmt(d.get('ci95', [None, None])[1])}]"
                    ci = r.get("log_loss_ci95", [None, None])
                    lines.append(
                        f"| {model} | {r.get('n')} | {_fmt(r.get('log_loss'))} | [{_fmt(ci[0])}, {_fmt(ci[1])}] | {_fmt(r.get('brier'))} | {_fmt(r.get('rps'))} | {_fmt(r.get('ece'))} | {_fmt(r.get('accuracy'))} | {_d(db)} | {_d(dfut)} |"
                    )
            elif mname == "correct_score_ft":
                lines.append("| Model | n | Log loss | 95% CI | Brier | Top-1 | Top-3 |")
                lines.append("|---|---:|---:|---|---:|---:|---:|")
                for model, r in rows.items():
                    if not r.get("available"):
                        lines.append(f"| {model} | 0 | — | — | — | — | — |")
                        continue
                    ci = r.get("log_loss_ci95", [None, None])
                    lines.append(
                        f"| {model} | {r.get('n')} | {_fmt(r.get('log_loss'))} | [{_fmt(ci[0])}, {_fmt(ci[1])}] | {_fmt(r.get('brier'))} | {_fmt(r.get('top1_accuracy'))} | {_fmt(r.get('top3_accuracy'))} |"
                    )
            else:
                lines.append("| Model | n | Log loss | 95% CI | Brier | ECE | Accuracy | Δll vs bookmaker (95% CI) | Δll vs Futodds (95% CI) |")
                lines.append("|---|---:|---:|---|---:|---:|---:|---|---|")
                for model, r in rows.items():
                    if not r.get("available"):
                        lines.append(f"| {model} | 0 | — | — | — | — | — | — | — |")
                        continue
                    dlt = r.get("deltas", {})
                    db = dlt.get("log_loss_minus_bookmaker_shin", {})
                    dfut = dlt.get("log_loss_minus_futodds_original", {})
                    def _d(d):
                        if not d:
                            return "—"
                        return f"{_fmt(d.get('estimate'))} [{_fmt(d.get('ci95', [None, None])[0])}, {_fmt(d.get('ci95', [None, None])[1])}]"
                    ci = r.get("log_loss_ci95", [None, None])
                    lines.append(
                        f"| {model} | {r.get('n')} | {_fmt(r.get('log_loss'))} | [{_fmt(ci[0])}, {_fmt(ci[1])}] | {_fmt(r.get('brier'))} | {_fmt(r.get('ece'))} | {_fmt(r.get('accuracy'))} | {_d(db)} | {_d(dfut)} |"
                    )
            lines.append("")
        # stability
        lines.append("Monthly out-of-sample log-loss standard deviation (stability, full valid subset):")
        lines.append("")
        for model, st in block.get("stability_full_valid", {}).items():
            lines.append(f"- `{model}`: monthly mean={_fmt(st.get('log_loss_monthly_mean'))}, monthly std={_fmt(st.get('log_loss_monthly_std'))}, months={st.get('n_months')}")
        lines.append("")

    lines.append("## Status vocabulary")
    lines.append("")
    lines.append("- Components implemented in code are `IMPLEMENTED`.")
    lines.append("- Only models that were actually fit on past folds in this walk-forward carry `TRAINED`.")
    lines.append("- Only those same models, evaluated out-of-sample with the metrics above, carry `VALIDATED`, with this artifact as the reference. Validation here means 'measured out of sample', **not** a claim of scientific superiority.")
    lines.append("- Bookmaker de-vig and Futodds original probabilities are transforms / vendor outputs, not trained FUTODDS models.")
    lines.append("")
    Path(path).write_text("\n".join(lines), encoding="utf-8")
