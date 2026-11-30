"""Per-league PRE-MATCH engines: chronological walk-forward calibration and model selection.

Inputs are Benchmark V2 lab-model probabilities. They are built from match history only,
availability-aware, with no odds or vendor features. Engines are fitted month by month.
For month m with first prediction cut-off t0, calibrators and the model choice use only
rows whose result became available strictly before t0 (``avail < t0``). Outcomes of
later rows are never read.

Engine for a league L and month m:
  1. For each lab model b and calibrator c, fit c on L's past rows when there are at least
     ``n_min_league`` of them; otherwise use a calibrator pooled over all leagues' past rows.
  2. Pick the (b, c) with the lowest past log-loss on L's past OOS predictions, on rows
     where every candidate exists. With fewer than ``n_min_select`` such rows, use the
     pooled past choice.

Bookmaker odds and Futodds probabilities are NOT inputs. The odds have no pre-kickoff
timestamp, so they serve only as comparators in evaluation.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
from numpy.typing import NDArray

from futodds.engines.calibration import CALIBRATORS, CalibrationError

#: columns an engine is allowed to read (everything else is forbidden as a feature)
ALLOWED_ENGINE_INPUTS = ("league", "cutoff_ns", "avail_ns", "y", "base")
LAB_MODELS = ("empirical_baseline", "poisson", "dixon_coles", "dynamic_elo", "gamma_poisson", "hierarchical_eb")


@dataclass
class MarketData:
    """One market's walk-forward inputs. ``y`` = -1 when the outcome is unknown."""

    market: str
    league: NDArray            # (n,) str
    cutoff_ns: NDArray         # (n,) int64 prediction cut-off (UTC ns)
    avail_ns: NDArray          # (n,) int64 result availability (UTC ns), > cutoff
    y: NDArray                 # (n,) int
    base: dict[str, NDArray]   # lab model -> (n, k); NaN rows = missing
    extra: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        n = self.y.shape[0]
        for name, arr in (("league", self.league), ("cutoff_ns", self.cutoff_ns), ("avail_ns", self.avail_ns)):
            if arr.shape[0] != n:
                raise ValueError(f"{name} misaligned")
        if np.any(self.avail_ns <= self.cutoff_ns):
            raise ValueError("result availability must be strictly after the prediction cut-off")
        for b, P in self.base.items():
            if P.shape[0] != n:
                raise ValueError(f"base model {b} misaligned")

    @property
    def months(self) -> NDArray:
        return self.cutoff_ns.astype("datetime64[ns]").astype("datetime64[M]")


def row_log_loss(P: NDArray, y: NDArray) -> NDArray:
    out = np.full(y.shape[0], np.nan)
    ok = np.isfinite(P).all(axis=1) & (y >= 0)
    out[ok] = -np.log(np.clip(P[ok, y[ok]], 1e-15, 1))
    return out


def run_league_engines(
    md: MarketData,
    *,
    calibrators: tuple[str, ...] = ("raw", "platt", "isotonic", "temperature"),
    models: tuple[str, ...] | None = None,
    n_min_league: int = 300,
    n_min_pooled: int = 500,
    n_min_select: int = 200,
) -> dict[str, Any]:
    models = tuple(models or md.base.keys())
    n = md.y.shape[0]
    k = next(iter(md.base.values())).shape[1]
    cands = [(b, c) for b in models for c in calibrators]
    preds = {bc: np.full((n, k), np.nan) for bc in cands}
    ll = {bc: np.full(n, np.nan) for bc in cands}
    engine = np.full((n, k), np.nan)
    choice = np.full(n, "", dtype=object)
    fit_log: list[dict[str, Any]] = []
    leagues, code = np.unique(md.league, return_inverse=True)
    n_leagues = leagues.size
    months = md.months
    for m in np.unique(months):
        test = np.where(months == m)[0]
        t0 = md.cutoff_ns[test].min()
        train = (md.avail_ns < t0) & (md.y >= 0)  # strict: only results available before the month's first cut-off
        test_codes = np.unique(code[test])
        for b in models:
            Pb = md.base[b]
            fin = np.isfinite(Pb).all(axis=1)
            tb_idx = np.where(train & fin)[0]
            te = test[fin[test]]
            for c in calibrators:
                if c == "raw":
                    preds[(b, c)][te] = CALIBRATORS["raw"]().predict(Pb[te])
                    continue
                pooled = None
                if tb_idx.size >= n_min_pooled:
                    try:
                        pooled = CALIBRATORS[c]().fit(Pb[tb_idx], md.y[tb_idx])
                    except CalibrationError:
                        pooled = None
                counts = np.bincount(code[tb_idx], minlength=n_leagues)
                own = np.zeros(n_leagues, bool)
                own[test_codes] = counts[test_codes] >= n_min_league
                for L in np.where(own)[0]:
                    tl = tb_idx[code[tb_idx] == L]
                    rows = te[code[te] == L]
                    if rows.size:
                        preds[(b, c)][rows] = CALIBRATORS[c]().fit(Pb[tl], md.y[tl]).predict(Pb[rows])
                rest = te[~own[code[te]]]
                if pooled is not None and rest.size:
                    preds[(b, c)][rest] = pooled.predict(Pb[rest])
                if b == models[0]:
                    fit_log.append({"month": str(m), "calibrator": c, "n_league_fits": int(own.sum()),
                                    "n_pooled_leagues": int(test_codes.size - own[test_codes].sum()),
                                    "n_train_pooled": int(tb_idx.size)})
        # model/calibrator selection from strictly-past OOS predictions
        past = train & (months < m)
        if past.any():
            common = past.copy()
            for bc in cands:
                common &= np.isfinite(ll[bc])
            ci = np.where(common)[0]
            if ci.size >= n_min_select:
                cnt = np.bincount(code[ci], minlength=n_leagues)
                S = np.vstack([np.bincount(code[ci], weights=ll[bc][ci], minlength=n_leagues) for bc in cands])
                pooled_best = int(np.argmin(S.sum(axis=1)))
                best = np.where(cnt >= n_min_select, np.argmin(S, axis=0), pooled_best)
                pick = best[code[test]]
                for j in np.unique(pick):
                    rows = test[pick == j]
                    engine[rows] = preds[cands[j]][rows]
                    choice[rows] = f"{cands[j][0]}+{cands[j][1]}"
        for bc in cands:
            ll[bc][test] = row_log_loss(preds[bc][test], md.y[test])
    return {"preds": preds, "engine": engine, "choice": choice, "fit_log": fit_log}


# --------------------------------------------------------------------------- evaluation
def ece_market(P: NDArray, y: NDArray, n_bins: int = 10) -> float:
    """Binary markets: ECE of the positive (index 0) class; multiclass: mean one-vs-rest ECE
    (same convention as Benchmark V2)."""
    from futodds.science.scoring import expected_calibration_error

    if P.shape[1] == 2:
        return float(expected_calibration_error(P[:, 0], (y == 0).astype(float), n_bins=n_bins))
    if P.shape[1] > 3:  # correct score: top-label ECE
        top = P.argmax(axis=1)
        return float(expected_calibration_error(P[np.arange(y.size), top], (top == y).astype(float), n_bins=n_bins))
    return float(np.mean([expected_calibration_error(P[:, j], (y == j).astype(float), n_bins=n_bins)
                          for j in range(P.shape[1])]))


def metrics(P: NDArray, y: NDArray) -> dict[str, float]:
    oh = np.zeros_like(P)
    oh[np.arange(y.size), y] = 1
    return {"n": int(y.size), "log_loss": float(np.mean(-np.log(np.clip(P[np.arange(y.size), y], 1e-15, 1)))),
            "brier": float(np.mean(((P - oh) ** 2).sum(axis=1))), "ece": ece_market(P, y)}


def day_block_delta_ci(loss_a: NDArray, loss_b: NDArray, day: NDArray, *, n_boot: int = 1000,
                       seed: int = 20261130) -> dict[str, float]:
    """Paired mean(loss_a − loss_b) with a calendar-day block bootstrap 95% CI."""
    d = loss_a - loss_b
    ud, inv = np.unique(day, return_inverse=True)
    s, c = np.bincount(inv, weights=d), np.bincount(inv).astype(float)
    rng = np.random.default_rng(seed)
    boots = np.empty(n_boot)
    for i in range(n_boot):
        idx = rng.integers(0, ud.size, ud.size)
        boots[i] = s[idx].sum() / c[idx].sum()
    return {"delta": float(d.mean()), "low": float(np.quantile(boots, 0.025)),
            "high": float(np.quantile(boots, 0.975)), "n_days": int(ud.size)}


def run_stacked_engine(
    md: MarketData,
    *,
    models: tuple[str, ...] | None = None,
    n_min_league: int = 1000,
    n_min_pooled: int = 500,
) -> dict[str, Any]:
    """Per-league log-linear pool of the lab models, refitted monthly on strictly past rows
    (avail < month's first cut-off). Leagues with fewer than ``n_min_league`` past rows use
    the pooled fit."""
    from futodds.engines.calibration import LogLinearPool

    models = tuple(models or md.base.keys())
    n = md.y.shape[0]
    k = next(iter(md.base.values())).shape[1]
    out = np.full((n, k), np.nan)
    leagues, code = np.unique(md.league, return_inverse=True)
    fin = np.ones(n, bool)
    for b in models:
        fin &= np.isfinite(md.base[b]).all(axis=1)
    months = md.months
    log: list[dict[str, Any]] = []
    for m in np.unique(months):
        test = np.where(months == m)[0]
        te = test[fin[test]]
        t0 = md.cutoff_ns[test].min()
        tr = np.where((md.avail_ns < t0) & (md.y >= 0) & fin)[0]
        if tr.size < n_min_pooled or te.size == 0:
            continue
        pooled = LogLinearPool().fit([md.base[b][tr] for b in models], md.y[tr])
        counts = np.bincount(code[tr], minlength=leagues.size)
        own = counts >= n_min_league
        for L in np.unique(code[te][own[code[te]]]):
            tl, rows = tr[code[tr] == L], te[code[te] == L]
            out[rows] = LogLinearPool().fit([md.base[b][tl] for b in models], md.y[tl]).predict([md.base[b][rows] for b in models])
        rest = te[~own[code[te]]]
        if rest.size:
            out[rest] = pooled.predict([md.base[b][rest] for b in models])
        log.append({"month": str(m), "n_league_fits": int(np.unique(code[te][own[code[te]]]).size),
                    "pooled_weights": dict(zip(models, np.round(pooled.w, 4).tolist()))})
    return {"engine": out, "fit_log": log}
