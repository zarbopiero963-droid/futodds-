"""Vectorized expansion of walk-forward sufficient statistics into market probs.

The causal walk-forward loop only records lambdas, Elo, empirical probabilities
and bookmaker/Futodds inputs at each prediction cutoff. Score matrices and
market probabilities are then built in NumPy batches. The formulas are the
same as ``predict_all`` / ``independent_poisson_score_matrix`` /
``dixon_coles_score_matrix`` / ``independent_negative_binomial_score_matrix``
/ ``_markets_from_matrix`` / ``_ht_over_from_lams`` (max_goals and
renormalize included), so probabilities match the scalar path within 1e-12.
"""

from __future__ import annotations

import math
from typing import Any, Iterable, Mapping, Sequence

import numpy as np
from scipy.special import gammaln

from futodds.benchmark.walkforward import (
    ELO_HA,
    MAX_GOALS,
    _clip_simplex,
    _devig_or_none,
    _emp_cs,
    _emp_probs,
)
from futodds.science.distributions import CS_EXACT_MAX, CS_LABELS
from futodds.science.ratings import elo_three_way, elo_to_expected_goals


G_FT = MAX_GOALS + 1  # 8
G_HT = 6 + 1  # 7, matches _ht_over_from_lams(..., max_goals=6)
N_CS = len(CS_LABELS)  # 28


def poisson_pmf_range_batch(lams: np.ndarray, max_k: int) -> np.ndarray:
    """Batch version of ``poisson_pmf_range`` — shape (n, max_k+1)."""
    lams = np.asarray(lams, dtype=float).reshape(-1)
    k = np.arange(max_k + 1, dtype=float)
    out = np.zeros((lams.shape[0], max_k + 1), dtype=float)
    zero = lams == 0
    out[zero, 0] = 1.0
    pos = ~zero
    if np.any(pos):
        lv = lams[pos]
        log_p = -lv[:, None] + k[None, :] * np.log(lv)[:, None] - gammaln(k + 1.0)[None, :]
        out[pos] = np.exp(log_p)
    return out


def independent_poisson_matrices_batch(
    lambda_home: np.ndarray,
    lambda_away: np.ndarray,
    max_goals: int,
    *,
    renormalize: bool = True,
) -> np.ndarray:
    home = poisson_pmf_range_batch(lambda_home, max_goals)
    away = poisson_pmf_range_batch(lambda_away, max_goals)
    mat = home[:, :, None] * away[:, None, :]
    totals = mat.reshape(mat.shape[0], -1).sum(axis=1)
    if renormalize:
        ok = totals > 0
        mat[ok] = mat[ok] / totals[ok, None, None]
    return mat


def dixon_coles_matrices_batch(
    lambda_home: np.ndarray,
    lambda_away: np.ndarray,
    rho: np.ndarray,
    max_goals: int,
    *,
    renormalize: bool = True,
) -> np.ndarray:
    """Independent Poisson grid times per-row Dixon-Coles τ, then renormalize."""
    lh = np.asarray(lambda_home, dtype=float).reshape(-1)
    la = np.asarray(lambda_away, dtype=float).reshape(-1)
    rho = np.asarray(rho, dtype=float).reshape(-1)
    base = independent_poisson_matrices_batch(lh, la, max_goals, renormalize=False)
    tau = np.ones_like(base)
    # Low-score 2x2 block (same formulas as dixon_coles_tau).
    tau[:, 0, 0] = 1.0 - lh * la * rho
    tau[:, 1, 0] = 1.0 + la * rho
    tau[:, 0, 1] = 1.0 + lh * rho
    tau[:, 1, 1] = 1.0 - rho
    tau = np.clip(tau, 0.0, None)
    mat = base * tau
    totals = mat.reshape(mat.shape[0], -1).sum(axis=1)
    if renormalize:
        ok = totals > 0
        mat[ok] = mat[ok] / totals[ok, None, None]
    return mat


def negative_binomial_pmf_range_batch(
    mu: np.ndarray,
    alpha: np.ndarray,
    max_k: int,
) -> np.ndarray:
    """Batch version of ``negative_binomial_pmf`` on k=0..max_k. Shape (n, max_k+1)."""
    mu = np.asarray(mu, dtype=float).reshape(-1)
    alpha = np.asarray(alpha, dtype=float).reshape(-1)
    n = mu.shape[0]
    k = np.arange(max_k + 1, dtype=float)
    out = np.zeros((n, max_k + 1), dtype=float)

    poisson_mask = alpha == 0
    if np.any(poisson_mask):
        out[poisson_mask] = poisson_pmf_range_batch(mu[poisson_mask], max_k)

    nb_mask = ~poisson_mask
    if np.any(nb_mask):
        mu_nb = mu[nb_mask]
        a_nb = alpha[nb_mask]
        r = 1.0 / a_nb
        part = np.zeros((mu_nb.shape[0], max_k + 1), dtype=float)
        zero_mu = mu_nb == 0
        part[zero_mu, 0] = 1.0
        pos = ~zero_mu
        if np.any(pos):
            r_p = r[pos][:, None]
            mu_p = mu_nb[pos][:, None]
            k_p = k[None, :]
            log_p = (
                gammaln(k_p + r_p)
                - gammaln(k_p + 1.0)
                - gammaln(r_p)
                + r_p * np.log(r_p / (r_p + mu_p))
                + k_p * np.log(mu_p / (r_p + mu_p))
            )
            part[pos] = np.exp(log_p)
        out[nb_mask] = part
    return out


def independent_nb_matrices_batch(
    mu_home: np.ndarray,
    mu_away: np.ndarray,
    alpha_home: np.ndarray,
    alpha_away: np.ndarray,
    max_goals: int,
    *,
    renormalize: bool = True,
) -> np.ndarray:
    ph = negative_binomial_pmf_range_batch(mu_home, alpha_home, max_goals)
    pa = negative_binomial_pmf_range_batch(mu_away, alpha_away, max_goals)
    mat = ph[:, :, None] * pa[:, None, :]
    totals = mat.reshape(mat.shape[0], -1).sum(axis=1)
    if renormalize:
        ok = totals > 0
        mat[ok] = mat[ok] / totals[ok, None, None]
    return mat


def correct_score_grid_batch(mat: np.ndarray) -> np.ndarray:
    """Vectorized ``correct_score_grid_from_matrix`` for a stack of matrices."""
    mat = np.asarray(mat, dtype=float)
    n, hmax, amax = mat.shape
    eh = min(hmax, CS_EXACT_MAX + 1)
    ea = min(amax, CS_EXACT_MAX + 1)
    out = np.zeros((n, N_CS), dtype=float)
    out[:, : eh * ea] = mat[:, :eh, :ea].reshape(n, eh * ea)

    hh = np.arange(hmax)[:, None]
    aa = np.arange(amax)[None, :]
    rest = (hh > CS_EXACT_MAX) | (aa > CS_EXACT_MAX)
    aoh = rest & (hh > aa)
    aoa = rest & (hh < aa)
    aod = rest & (hh == aa)
    out[:, 25] = mat[:, aoh].sum(axis=1)
    out[:, 26] = mat[:, aoa].sum(axis=1)
    out[:, 27] = mat[:, aod].sum(axis=1)
    totals = out.sum(axis=1, keepdims=True)
    totals = np.where(totals > 0, totals, 1.0)
    return out / totals


def markets_from_matrices_batch(mat: np.ndarray) -> dict[str, np.ndarray]:
    """Batch ``_markets_from_matrix``. Returns one_x_two (n,3), o25 (n,2), btts (n,2), cs (n,28)."""
    n, g, _ = mat.shape
    ii = np.arange(g)[:, None]
    jj = np.arange(g)[None, :]
    p_h = mat[:, ii > jj].sum(axis=1)
    p_d = mat[:, ii == jj].sum(axis=1)
    p_a = mat[:, ii < jj].sum(axis=1)
    one = np.clip(np.stack([p_h, p_d, p_a], axis=1), 0.0, None)
    s = one.sum(axis=1, keepdims=True)
    s = np.where(s > 0, s, 1.0)
    one = one / s
    totals = (ii + jj).astype(float)
    p_o25 = mat[:, totals > 2.5].sum(axis=1)
    p_btts = mat[:, (ii > 0) & (jj > 0)].sum(axis=1)
    o25 = np.stack([p_o25, 1.0 - p_o25], axis=1)
    btts = np.stack([p_btts, 1.0 - p_btts], axis=1)
    cs = correct_score_grid_batch(mat)
    return {"one_x_two": one, "o25": o25, "btts": btts, "cs": cs}


def ht_over_from_lams_batch(lh: np.ndarray, la: np.ndarray) -> np.ndarray:
    """Batch ``_ht_over_from_lams`` (Poisson, max_goals=6, renormalize=True)."""
    mat = independent_poisson_matrices_batch(lh, la, 6, renormalize=True)
    # P(home+away > 0) = 1 - P00
    return 1.0 - mat[:, 0, 0]


def collect_predict_components(state: Any, row: Mapping[str, Any], t: Any) -> dict[str, Any]:
    """Causal sufficient statistics at one cutoff — no score-matrix work."""
    from futodds.benchmark.walkforward import LabState  # local, for typing only

    home, away, league = str(row["home_key"]), str(row["away_key"]), str(row["competition"])
    lam_h, lam_a, _, _ = state.predict_lambdas(home, away, league, t)
    lam_h_hi, lam_a_hi, _, _ = state.predict_lambdas(home, away, league, t, shrink_k=max(state.eb_k, 20.0))
    ht_h, ht_a = state.predict_ht_lambdas(home, away, league, t)
    rh, ra = state.get_elo(home), state.get_elo(away)
    e3 = elo_three_way(rh, ra, home_advantage=ELO_HA, draw_base=state.elo_draw_base, draw_decay=state.elo_draw_decay)
    eg = elo_to_expected_goals(rh, ra, home_advantage=ELO_HA, mu_log_total=state.elo_mu_log_total)
    return {
        "lam_h": float(lam_h),
        "lam_a": float(lam_a),
        "lam_h_hi": float(lam_h_hi),
        "lam_a_hi": float(lam_a_hi),
        "ht_h": float(ht_h),
        "ht_a": float(ht_a),
        "rho": float(state.rho),
        "alpha_nb": float(state.alpha_nb),
        "elo_lh": float(eg["lambda_home"]),
        "elo_la": float(eg["lambda_away"]),
        "elo_1x2": np.array([e3["home"], e3["draw"], e3["away"]], dtype=float),
        "emp_1x2": np.asarray(_emp_probs(state, league, "1x2"), dtype=float),
        "emp_o25": np.asarray(_emp_probs(state, league, "o25"), dtype=float),
        "emp_btts": np.asarray(_emp_probs(state, league, "btts"), dtype=float),
        "emp_ht": np.asarray(_emp_probs(state, league, "ht")[:1], dtype=float),
        "emp_cs": np.asarray(_emp_cs(state, league), dtype=float),
        "odds_1x2": np.array([row.get("odds_ft_home"), row.get("odds_ft_draw"), row.get("odds_ft_away")], dtype=float),
        "odds_o25": np.array([row.get("odds_over_25"), row.get("odds_under_25")], dtype=float),
        "odds_btts": np.array([row.get("odds_btts_yes"), row.get("odds_btts_no")], dtype=float),
        "odds_ht": np.array([row.get("odds_over_05_ht"), row.get("odds_under_05_ht")], dtype=float),
        "fo_1x2": [row.get("prob_home_win"), row.get("prob_draw"), row.get("prob_away_win")],
        "fo_o25": [row.get("prob_over_25"), row.get("prob_under_25")],
        "fo_btts": [row.get("prob_btts_yes"), row.get("prob_btts_no")],
        "fo_ht": [row.get("prob_over_05_ht")],
    }


def _fo_vec(vals: Sequence[Any]) -> np.ndarray | None:
    arr = np.array(list(vals), dtype=float)
    if not np.all(np.isfinite(arr)) or np.any(arr < 0):
        return None
    if arr.size == 1:
        if not (0 < arr[0] < 1):
            return None
        return arr
    return _clip_simplex(arr)


def expand_components(
    components: Sequence[Mapping[str, Any]],
    *,
    models: Iterable[str],
) -> list[dict[str, dict[str, np.ndarray | None]]]:
    """Turn a list of ``collect_predict_components`` dicts into ``predict_all``-shaped preds."""
    models = tuple(models)
    n = len(components)
    if n == 0:
        return []

    def col(name: str) -> np.ndarray:
        return np.asarray([c[name] for c in components], dtype=float)

    want = set(models)
    # Always keep debug lambdas.
    poi = dix = elo = nb = hi = None
    ht_lab = ht_elo = None

    if want & {"poisson", "dixon_coles", "gamma_poisson", "hierarchical_eb", "dynamic_elo", "empirical_baseline"} or True:
        if want & {"poisson"}:
            poi = markets_from_matrices_batch(
                independent_poisson_matrices_batch(col("lam_h"), col("lam_a"), MAX_GOALS, renormalize=True)
            )
            ht_lab = ht_over_from_lams_batch(col("ht_h"), col("ht_a"))
        if want & {"dixon_coles"}:
            dix = markets_from_matrices_batch(
                dixon_coles_matrices_batch(col("lam_h"), col("lam_a"), col("rho"), MAX_GOALS, renormalize=True)
            )
            if ht_lab is None:
                ht_lab = ht_over_from_lams_batch(col("ht_h"), col("ht_a"))
        if want & {"gamma_poisson"}:
            nb = markets_from_matrices_batch(
                independent_nb_matrices_batch(
                    col("lam_h"), col("lam_a"), col("alpha_nb"), col("alpha_nb"), MAX_GOALS, renormalize=True
                )
            )
            if ht_lab is None:
                ht_lab = ht_over_from_lams_batch(col("ht_h"), col("ht_a"))
        if want & {"hierarchical_eb"}:
            hi = markets_from_matrices_batch(
                independent_poisson_matrices_batch(col("lam_h_hi"), col("lam_a_hi"), MAX_GOALS, renormalize=True)
            )
            if ht_lab is None:
                ht_lab = ht_over_from_lams_batch(col("ht_h"), col("ht_a"))
        if want & {"dynamic_elo"}:
            elo = markets_from_matrices_batch(
                independent_poisson_matrices_batch(col("elo_lh"), col("elo_la"), MAX_GOALS, renormalize=True)
            )
            ht_elo = ht_over_from_lams_batch(0.45 * col("elo_lh"), 0.45 * col("elo_la"))

    out: list[dict[str, dict[str, np.ndarray | None]]] = []
    for i, c in enumerate(components):
        preds: dict[str, dict[str, np.ndarray | None]] = {}
        if "empirical_baseline" in want:
            emp_ht = np.array([float(np.asarray(c["emp_ht"]).reshape(-1)[0])], dtype=float)
            preds["empirical_baseline"] = {
                "one_x_two": np.asarray(c["emp_1x2"], dtype=float),
                "o25": np.asarray(c["emp_o25"], dtype=float),
                "btts": np.asarray(c["emp_btts"], dtype=float),
                "ht05": emp_ht,
                "cs": np.asarray(c["emp_cs"], dtype=float),
            }
        if poi is not None and "poisson" in want:
            preds["poisson"] = {
                "one_x_two": poi["one_x_two"][i],
                "o25": poi["o25"][i],
                "btts": poi["btts"][i],
                "cs": poi["cs"][i],
                "ht05": np.array([ht_lab[i]], dtype=float),
            }
        if dix is not None and "dixon_coles" in want:
            preds["dixon_coles"] = {
                "one_x_two": dix["one_x_two"][i],
                "o25": dix["o25"][i],
                "btts": dix["btts"][i],
                "cs": dix["cs"][i],
                "ht05": np.array([ht_lab[i]], dtype=float),
            }
        if elo is not None and "dynamic_elo" in want:
            preds["dynamic_elo"] = {
                "one_x_two": _clip_simplex(np.asarray(c["elo_1x2"], dtype=float)),
                "o25": elo["o25"][i],
                "btts": elo["btts"][i],
                "cs": elo["cs"][i],
                "ht05": np.array([ht_elo[i]], dtype=float),
            }
        if nb is not None and "gamma_poisson" in want:
            preds["gamma_poisson"] = {
                "one_x_two": nb["one_x_two"][i],
                "o25": nb["o25"][i],
                "btts": nb["btts"][i],
                "cs": nb["cs"][i],
                "ht05": np.array([ht_lab[i]], dtype=float),
            }
        if hi is not None and "hierarchical_eb" in want:
            preds["hierarchical_eb"] = {
                "one_x_two": hi["one_x_two"][i],
                "o25": hi["o25"][i],
                "btts": hi["btts"][i],
                "cs": hi["cs"][i],
                "ht05": np.array([ht_lab[i]], dtype=float),
            }
        if "bookmaker_shin" in want or "bookmaker_multiplicative" in want:
            def bk(method: str) -> dict[str, np.ndarray | None]:
                pack: dict[str, np.ndarray | None] = {
                    "one_x_two": _devig_or_none(np.asarray(c["odds_1x2"], dtype=float), method),
                    "o25": _devig_or_none(np.asarray(c["odds_o25"], dtype=float), method),
                    "btts": _devig_or_none(np.asarray(c["odds_btts"], dtype=float), method),
                    "ht05": None,
                    "cs": None,
                }
                p4 = _devig_or_none(np.asarray(c["odds_ht"], dtype=float), method)
                pack["ht05"] = None if p4 is None else p4[:1]
                return pack

            if "bookmaker_shin" in want:
                preds["bookmaker_shin"] = bk("shin")
            if "bookmaker_multiplicative" in want:
                preds["bookmaker_multiplicative"] = bk("multiplicative")
        if "futodds_original" in want:
            fut: dict[str, np.ndarray | None] = {
                "one_x_two": _fo_vec(c["fo_1x2"]),
                "o25": None,
                "btts": None,
                "ht05": _fo_vec(c["fo_ht"]),
                "cs": None,
            }
            p_o, p_u = c["fo_o25"]
            if p_o is not None and p_u is not None and math.isfinite(p_o) and math.isfinite(p_u) and p_o >= 0 and p_u >= 0 and (p_o + p_u) > 0:
                fut["o25"] = _clip_simplex(np.array([p_o, p_u], dtype=float))
            p_y, p_n = c["fo_btts"]
            if p_y is not None and p_n is not None and math.isfinite(p_y) and math.isfinite(p_n) and p_y >= 0 and p_n >= 0 and (p_y + p_n) > 0:
                fut["btts"] = _clip_simplex(np.array([p_y, p_n], dtype=float))
            preds["futodds_original"] = fut
        preds["_debug_lambdas"] = {"poisson": np.array([c["lam_h"], c["lam_a"]], dtype=float)}
        out.append(preds)
    return out


from futodds.evaluation.scoring import EPS


MARKET_YKEY = {
    "1x2_ft": "one_x_two",
    "over_under_2_5_ft": "o25",
    "btts_ft": "btts",
    "over_0_5_ht": "ht05",
    "correct_score_ft": "cs",
}


def _clip_rows(P: np.ndarray, *, binary_size1: bool = False, eps: float = EPS) -> np.ndarray:
    """Vectorized ``as_probability_vector`` over a stack of rows."""
    P = np.asarray(P, dtype=float)
    if P.ndim == 1:
        P = P.reshape(-1, 1)
    if binary_size1 and P.shape[1] == 1:
        P = np.column_stack([P[:, 0], 1.0 - P[:, 0]])
    P = np.clip(P, 0.0, None)
    s = P.sum(axis=1, keepdims=True)
    s = np.where(s > 0, s, 1.0)
    P = P / s
    P = np.clip(P, eps, 1.0)
    s = P.sum(axis=1, keepdims=True)
    return P / s


def model_market_matrices(components: Sequence[Mapping[str, Any]], models: Iterable[str]) -> dict[str, dict[str, np.ndarray]]:
    """Return {model: {market_key: array (n, k)}} from compact components. No Python per-row dicts."""
    models = tuple(models)
    n = len(components)
    if n == 0:
        return {}

    def col(name: str) -> np.ndarray:
        return np.asarray([c[name] for c in components], dtype=float)

    out: dict[str, dict[str, np.ndarray]] = {}
    ht_lab = None
    if "poisson" in models:
        m = markets_from_matrices_batch(
            independent_poisson_matrices_batch(col("lam_h"), col("lam_a"), MAX_GOALS, renormalize=True)
        )
        ht_lab = ht_over_from_lams_batch(col("ht_h"), col("ht_a"))
        m["ht05"] = ht_lab.reshape(n, 1)
        out["poisson"] = m
    if "dixon_coles" in models:
        m = markets_from_matrices_batch(
            dixon_coles_matrices_batch(col("lam_h"), col("lam_a"), col("rho"), MAX_GOALS, renormalize=True)
        )
        if ht_lab is None:
            ht_lab = ht_over_from_lams_batch(col("ht_h"), col("ht_a"))
        m["ht05"] = ht_lab.reshape(n, 1)
        out["dixon_coles"] = m
    if "gamma_poisson" in models:
        m = markets_from_matrices_batch(
            independent_nb_matrices_batch(
                col("lam_h"), col("lam_a"), col("alpha_nb"), col("alpha_nb"), MAX_GOALS, renormalize=True
            )
        )
        if ht_lab is None:
            ht_lab = ht_over_from_lams_batch(col("ht_h"), col("ht_a"))
        m["ht05"] = ht_lab.reshape(n, 1)
        out["gamma_poisson"] = m
    if "hierarchical_eb" in models:
        m = markets_from_matrices_batch(
            independent_poisson_matrices_batch(col("lam_h_hi"), col("lam_a_hi"), MAX_GOALS, renormalize=True)
        )
        if ht_lab is None:
            ht_lab = ht_over_from_lams_batch(col("ht_h"), col("ht_a"))
        m["ht05"] = ht_lab.reshape(n, 1)
        out["hierarchical_eb"] = m
    if "dynamic_elo" in models:
        m = markets_from_matrices_batch(
            independent_poisson_matrices_batch(col("elo_lh"), col("elo_la"), MAX_GOALS, renormalize=True)
        )
        m["ht05"] = ht_over_from_lams_batch(0.45 * col("elo_lh"), 0.45 * col("elo_la")).reshape(n, 1)
        m["one_x_two"] = _clip_rows(np.vstack([np.asarray(c["elo_1x2"], dtype=float) for c in components]))
        out["dynamic_elo"] = m
    if "empirical_baseline" in models:
        out["empirical_baseline"] = {
            "one_x_two": np.vstack([np.asarray(c["emp_1x2"], dtype=float) for c in components]),
            "o25": np.vstack([np.asarray(c["emp_o25"], dtype=float) for c in components]),
            "btts": np.vstack([np.asarray(c["emp_btts"], dtype=float) for c in components]),
            "ht05": np.asarray([float(np.asarray(c["emp_ht"]).reshape(-1)[0]) for c in components], dtype=float).reshape(n, 1),
            "cs": np.vstack([np.asarray(c["emp_cs"], dtype=float) for c in components]),
        }
    return out


def headline_logloss_from_records(records: Sequence[Mapping[str, Any]], models: Iterable[str]) -> dict[str, dict[str, Any]]:
    """Common-support log-loss per market/model, matching ``evaluate_period`` headline numbers.

    Uses the same expansion-then-eps-clip as the shared scorer. No block-bootstrap,
    no ECE — those are not part of the sensitivity artifact.
    """
    models = tuple(models)
    comps = [r["_comp"] for r in records]
    packed = model_market_matrices(comps, models)
    slim: dict[str, dict[str, Any]] = {}
    for mname, key in MARKET_YKEY.items():
        y = np.array([r.get("y", {}).get(key) if r.get("y") else None for r in records], dtype=object)
        valid = np.array([v is not None and v == v for v in y], dtype=bool)  # not None / not nan
        # common support: valid y and finite P for every requested model
        for model in models:
            P = packed[model][key]
            finite = np.isfinite(P).all(axis=1)
            valid = valid & finite
        yi = np.array([int(v) for v, ok in zip(y, valid) if ok], dtype=int)
        slim[mname] = {}
        for model in models:
            P = _clip_rows(packed[model][key][valid], binary_size1=(key == "ht05" and packed[model][key].shape[1] == 1))
            ll = -np.log(P[np.arange(len(yi)), yi])
            slim[mname][model] = {"n": int(len(yi)), "log_loss": float(ll.mean()) if len(yi) else None}
    return slim
