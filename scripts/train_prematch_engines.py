#!/usr/bin/env python3
"""Train / calibrate / evaluate per-league PRE-MATCH engines on historical CSV data.

Base probabilities are the Benchmark V2 (PL-16, Shin-fixed) walk-forward records.
They are read read-only and sha256-pinned; the lab models use match history only.
Engines are built with futodds.engines.league_walkforward (strictly past fits).
Comparisons cover the engines, Benchmark V2 lab models, Benchmark V2 bookmaker_shin,
proportional de-vig of the CSV odds and Futodds vendor probabilities. All of them are
scored on the SAME matched sample per market, broken down by league x market x model.

Outputs (committed): docs/engines/PREMATCH_ENGINE_RESULTS.md, prematch_engine_results.json,
prematch_engine_league_market_model.csv. Cache (not committed): engine_work/.
Preliminary engineering results; no scientific certification, no real-money use.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import pickle
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from futodds.engines.league_walkforward import (  # noqa: E402
    LAB_MODELS, MarketData, day_block_delta_ci, metrics, row_log_loss, run_league_engines, run_stacked_engine,
)

V2_RECORDS = Path("/workspace/futodds/scientific_formula_verification/pl16_fix_checkpoints/"
                  "benchmark_v2_shin_fixed/walkforward_records.pkl")
V2_RECORDS_SHA256 = "62c27d6d0440321a3e8b91bebba35ac1ab4a1685b9bffeab671710fd3ab1f447"
PREPARED = Path("/workspace/futodds/science_bench/outputs/matches_prepared.parquet")
CACHE = REPO / "engine_work"
OUT = REPO / "docs" / "engines"
ROME = timezone(timedelta(hours=1), name="CET")
WARMUP_END = np.datetime64("2025-08-31T23:59:59", "ns")  # 2025-06..08 = calibration warm-up, not scored
MARKETS = {  # report key: (record key, n classes, odds columns, futodds available)
    "1x2_ft": ("one_x_two", 3, ["odds_ft_home", "odds_ft_draw", "odds_ft_away"]),
    "over_under_2_5_ft": ("o25", 2, ["odds_over_25", "odds_under_25"]),
    "btts_ft": ("btts", 2, ["odds_btts_yes", "odds_btts_no"]),
    "over_0_5_ht": ("ht05", 2, ["odds_over_05_ht", "odds_under_05_ht"]),
    "correct_score_ft": ("cs", 28, None),
}
COMPARATORS = ("bookmaker_shin", "futodds_original", "market_proportional")
TOP5 = {("England", "Premier League"), ("Spain", "LaLiga"), ("Italy", "Serie A"), ("Germany", "Bundesliga"),
        ("France", "Ligue 1")}


def log(msg: str) -> None:
    print(f"[{datetime.now(ROME):%H:%M:%S} CET] {msg}", flush=True)


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def _vec(p, k: int) -> np.ndarray:
    if p is None:
        return np.full(k, np.nan)
    a = np.asarray(p, float).ravel()
    if a.size == 1 and k == 2:
        a = np.array([a[0], 1 - a[0]])
    if a.size != k or not np.all(np.isfinite(a)) or np.any(a < 0) or a.sum() <= 0:
        return np.full(k, np.nan)
    return a / a.sum()


def build_cache() -> Path:
    path = CACHE / "v2_compact.npz"
    if path.is_file():
        return path
    CACHE.mkdir(exist_ok=True)
    got = sha256(V2_RECORDS)
    if got != V2_RECORDS_SHA256:
        raise SystemExit(f"fail-closed: V2 records sha256 mismatch {got}")
    log("loading Benchmark V2 records (read-only)")
    recs = pickle.load(V2_RECORDS.open("rb"))
    n = len(recs)
    arrays: dict[str, np.ndarray] = {
        "row_id": np.array([r["row_id"] for r in recs], np.int64),
        "country": np.array([r["country"] for r in recs], dtype=object).astype(str),
        "competition": np.array([r["competition"] for r in recs], dtype=object).astype(str),
        "league_id": np.array([r["league_id"] for r in recs], dtype=object).astype(str),
        "cutoff_ns": pd.to_datetime([r["prediction_cutoff_utc"] for r in recs], utc=True).as_unit("ns").asi8,
        "avail_ns": pd.to_datetime([r["result_available_at_utc"] for r in recs], utc=True).as_unit("ns").asi8,
        "day": np.array([r["kickoff_utc_date"] for r in recs], dtype=object).astype(str),
    }
    for mk, (rk, k, _) in MARKETS.items():
        arrays[f"y__{mk}"] = np.array([-1 if r["y"][rk] is None else int(r["y"][rk]) for r in recs], np.int64)
        for model in LAB_MODELS + ("bookmaker_shin", "futodds_original"):
            arrays[f"p__{mk}__{model}"] = np.vstack([_vec((r["preds"].get(model) or {}).get(rk), k) for r in recs])
    del recs
    log("joining CSV odds for proportional de-vig (comparator only)")
    cols = ["row_id"] + [c for _, _, oc in MARKETS.values() if oc for c in oc]
    odds = pd.read_parquet(PREPARED, columns=cols).drop_duplicates("row_id").set_index("row_id")
    odds = odds.reindex(arrays["row_id"])
    for mk, (_, k, oc) in MARKETS.items():
        if oc is None:
            continue
        O = odds[oc].to_numpy(float)
        ok = np.isfinite(O).all(axis=1) & (O > 1.0).all(axis=1)
        inv = np.where(ok[:, None], 1.0 / np.where(ok[:, None], O, 2.0), np.nan)
        arrays[f"p__{mk}__market_proportional"] = inv / inv.sum(axis=1, keepdims=True)
    np.savez_compressed(path, **arrays)
    log(f"cache written: {n} rows")
    return path


def league_label(country: str, comp: str) -> str:
    return f"{country} / {comp}" if country else comp


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-league-n", type=int, default=300, help="min matched eval rows to report a league separately")
    args = ap.parse_args()
    t_start = time.time()
    Z = dict(np.load(build_cache(), allow_pickle=False))
    league = np.char.add(np.char.add(Z["country"], " / "), Z["competition"])
    eval_window = Z["cutoff_ns"] > WARMUP_END.astype(np.int64)
    OUT.mkdir(parents=True, exist_ok=True)
    rows_csv: list[dict] = []
    summary: dict = {"markets": {}}
    for mk, (rk, k, oc) in MARKETS.items():
        y = Z[f"y__{mk}"]
        base = {b: Z[f"p__{mk}__{b}"] for b in LAB_MODELS}
        md = MarketData(mk, league, Z["cutoff_ns"], Z["avail_ns"], y, base)
        cal = ("raw", "temperature") if k > 3 else ("raw", "platt", "isotonic", "temperature")
        log(f"{mk}: walk-forward engines ({len(LAB_MODELS)} models x {len(cal)} calibrators)")
        res = run_league_engines(md, calibrators=cal)
        log(f"{mk}: log-linear pool engine")
        stack = run_stacked_engine(md)
        cands = {f"{b}+{c}": P for (b, c), P in res["preds"].items()}
        comps = {} if oc is None else {c: Z[f"p__{mk}__{c}"] for c in COMPARATORS}
        allp = {"ENGINE_stack": stack["engine"], "ENGINE_per_league": res["engine"], **cands, **comps}
        matched = eval_window & (y >= 0)
        for P in allp.values():
            matched &= np.isfinite(P).all(axis=1)
        n_matched = int(matched.sum())
        gap = {"eligible_eval_rows": int((eval_window & (y >= 0)).sum()), "matched_rows": n_matched}
        for name, P in allp.items():
            gap[f"missing_{name}"] = int((eval_window & (y >= 0) & ~np.isfinite(P).all(axis=1)).sum())
        ll = {name: row_log_loss(P, y) for name, P in allp.items()}
        groups = {"ALL": matched}
        lg, cnt = np.unique(league[matched], return_counts=True)
        big = lg[cnt >= args.min_league_n]
        for L in big:
            groups[str(L)] = matched & (league == L)
        groups[f"OTHER ({int((cnt < args.min_league_n).sum())} leagues)"] = matched & ~np.isin(league, big)
        mk_sum: dict = {"n_matched": n_matched, "data_gaps": gap, "groups": {}, "deltas_ALL": {}}
        for gname, gm in groups.items():
            if not gm.any():
                continue
            per = {}
            for name, P in allp.items():
                m = metrics(P[gm], y[gm])
                per[name] = m
                rows_csv.append({"market": mk, "league": gname, "model": name, **m})
            mk_sum["groups"][gname] = per
        for ref in (["bookmaker_shin", "futodds_original", "market_proportional"] if comps else []) + ["dixon_coles+raw"]:
            for eng in ("ENGINE_stack", "ENGINE_per_league"):
                mk_sum["deltas_ALL"][f"{eng}_minus_{ref}"] = day_block_delta_ci(
                    ll[eng][matched], ll[ref][matched], Z["day"][matched])
        mk_sum["stack_pooled_weights_last_month"] = stack["fit_log"][-1]["pooled_weights"] if stack["fit_log"] else {}
        mk_sum["stack_league_fits_total"] = int(sum(f["n_league_fits"] for f in stack["fit_log"]))
        ch, cc = np.unique(res["choice"][matched], return_counts=True)
        mk_sum["engine_choices"] = {str(a): int(b) for a, b in sorted(zip(ch, cc), key=lambda t: -t[1])}
        fl = pd.DataFrame(res["fit_log"])
        mk_sum["calibration_fits"] = ({} if fl.empty else
                                      fl.groupby("calibrator")[["n_league_fits", "n_pooled_leagues"]].sum().to_dict("index"))
        summary["markets"][mk] = mk_sum
        log(f"{mk}: matched n={n_matched}; ALL stack LL={mk_sum['groups']['ALL']['ENGINE_stack']['log_loss']:.4f}")
    summary["meta"] = {
        "generated": f"{datetime.now(ROME):%Y-%m-%d %H:%M:%S} CET (Europe/Rome, UTC+1)",
        "v2_records_sha256": V2_RECORDS_SHA256,
        "warmup": "2025-06-01..2025-08-31 (calibration/selection warm-up, not scored)",
        "eval_window": "2025-09-01..2026-11-26 (OOS, walk-forward, monthly refits)",
        "runtime_s": round(time.time() - t_start, 1),
        "odds_used_as_features": False,
        "odds_timestamp_pre_kickoff_verified": False,
        "futodds_temporal_status": "TEMPORAL_STATUS_UNVERIFIED_CAVEAT",
        "scientific_certification": "NONE (preliminary)",
    }
    (OUT / "prematch_engine_results.json").write_text(json.dumps(summary, indent=1, default=float))
    with (OUT / "prematch_engine_league_market_model.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["market", "league", "model", "n", "log_loss", "brier", "ece"])
        w.writeheader()
        for r in rows_csv:
            w.writerow({kk: (round(v, 6) if isinstance(v, float) else v) for kk, v in r.items()})
    log(f"done in {time.time() - t_start:.0f}s")


if __name__ == "__main__":
    main()
