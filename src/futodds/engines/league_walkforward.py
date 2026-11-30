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
    months = md.months
    for m in np.unique(months):
        test = np.where(months == m)[0]
        t0 = md.cutoff_ns[test].min()
        train = (md.avail_ns < t0) & (md.y >= 0)  # strict: only results available before the month's first cut-off
        test_leagues = np.unique(md.league[test])
        for b in models:
            Pb = md.base[b]
            fin = np.isfinite(Pb).all(axis=1)
            tb = train & fin
            for c in calibrators:
                if c == "raw":
                    sel = test[fin[test]]
                    preds[(b, c)][sel] = CALIBRATORS["raw"]().predict(Pb[sel])
                    continue
                pooled = None
                if tb.sum() >= n_min_pooled:
                    try:
                        pooled = CALIBRATORS[c]().fit(Pb[tb], md.y[tb])
                    except CalibrationError:
                        pooled = None
                for L in test_leagues:
                    rows = test[(md.league[test] == L) & fin[test]]
                    if rows.size == 0:
                        continue
                    tl = tb & (md.league == L)
                    cal, scope = pooled, "pooled"
                    if tl.sum() >= n_min_league:
                        cal, scope = CALIBRATORS[c]().fit(Pb[tl], md.y[tl]), "league"
                    if cal is None:
                        continue
                    preds[(b, c)][rows] = cal.predict(Pb[rows])
                    if b == models[0]:
                        fit_log.append({"month": str(m), "league": str(L), "calibrator": c, "scope": scope,
                                        "n_train": int(tl.sum() if scope == "league" else tb.sum())})
        # model/calibrator selection from strictly-past OOS predictions
        past = train & (months < m)
        if past.any():
            common = past.copy()
            for bc in cands:
                common &= np.isfinite(ll[bc])
            pooled_best = None
            if common.sum() >= n_min_select:
                pooled_best = min(cands, key=lambda bc: float(np.mean(ll[bc][common])))
            for L in test_leagues:
                cl = common & (md.league == L)
                best = min(cands, key=lambda bc: float(np.mean(ll[bc][cl]))) if cl.sum() >= n_min_select else pooled_best
                if best is None:
                    continue
                rows = test[md.league[test] == L]
                engine[rows] = preds[best][rows]
                choice[rows] = f"{best[0]}+{best[1]}"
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
