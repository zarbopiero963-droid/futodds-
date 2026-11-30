#!/usr/bin/env python3
"""Run Benchmark V2 availability-lag sensitivity (5 policies) in parallel.

Reuses the already certified primary V2 metrics. Causal walk-forwards stay
sequential inside each lag; lags themselves are independent and run as
separate processes. Headline log-loss is computed from batched sufficient
statistics (same expansion/eps as the shared scorer).
"""
from __future__ import annotations

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import pandas as pd

REPO_SRC = Path("/workspace/futodds-repo/src")
sys.path.insert(0, str(REPO_SRC))

from futodds.benchmark.availability import DEFAULT_FT_LAG_MINUTES, SENSITIVITY_LAGS_MINUTES  # noqa: E402
from futodds.benchmark.vectorized_expand import headline_logloss_from_records  # noqa: E402
from futodds.benchmark.walkforward_v2 import prepare_walkforward_frame, run_walkforward_v2  # noqa: E402
from futodds.reconcile.certified_sample import prepare_certified_frame  # noqa: E402

ROOT = Path("/workspace/futodds/science_bench_v2")
OUTPUTS = ROOT / "outputs"
PREPARED = Path("/workspace/futodds/science_bench/outputs/matches_prepared.parquet")
ANOMALIES = Path("/workspace/futodds/dw_build/output/anomalies/csv_anomaly_reconciliation.parquet")
CERT_FULL = OUTPUTS / "certified_full_v2.parquet"
MODELS = ("empirical_baseline", "poisson", "dynamic_elo", "dixon_coles", "gamma_poisson")


def _now() -> str:
    from datetime import datetime, timedelta, timezone
    rome = timezone(timedelta(hours=1), name="CET")
    return datetime.now(rome).strftime("%Y-%m-%d %H:%M:%S CET (Europe/Rome, UTC+1)")


def _log(msg: str) -> None:
    print(f"[{_now()}] {msg}", flush=True)


def ensure_certified() -> Path:
    if CERT_FULL.is_file() and CERT_FULL.stat().st_size > 1_000_000:
        _log(f"reusing {CERT_FULL}")
        return CERT_FULL
    _log("building certified frame for sensitivity")
    matches = pd.read_parquet(PREPARED)
    anomalies = pd.read_parquet(ANOMALIES) if ANOMALIES.is_file() else None
    certified, report = prepare_certified_frame(matches, anomalies=anomalies)
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    certified.to_parquet(CERT_FULL, compression="zstd")
    (OUTPUTS / "certified_sample_report_v2.json").write_text(json.dumps(report, indent=2, default=str))
    _log(f"wrote {CERT_FULL} eval={report.get('certified_history_and_eval_rows')} excluded={report.get('rows_excluded_unresolved_or_conflict')}")
    return CERT_FULL


def run_one_lag(name: str, minutes: int, policy: str, cert_path: str) -> tuple[str, dict]:
    # Re-import in the worker (spawn/fork safe).
    sys.path.insert(0, str(REPO_SRC))
    t0 = time.time()
    _log(f"{name} start (baseline={minutes}, policy={policy})")
    certified = pd.read_parquet(cert_path)
    framed = prepare_walkforward_frame(certified, baseline_minutes=minutes, policy=policy)
    raw = run_walkforward_v2(
        framed,
        models=MODELS,
        progress=lambda m: _log(f"{name} {m}"),
        materialize_preds=False,
    )
    rec = headline_logloss_from_records(raw["records"], MODELS)
    rec["_n_oos_eval"] = raw["n_oos_eval"]
    rec["_runtime_seconds"] = round(time.time() - t0, 1)
    out = OUTPUTS / f"sensitivity_{name}.json"
    out.write_text(json.dumps(rec, indent=2, default=str), encoding="utf-8")
    _log(f"{name} done n_oos={raw['n_oos_eval']} in {rec['_runtime_seconds']}s -> {out}")
    # drop large objects
    del raw, framed, certified
    return name, rec


def main() -> int:
    t0 = time.time()
    workers = int(os.environ.get("FUTODDS_SENS_WORKERS", "2"))
    cert_path = ensure_certified()
    policies = [(f"lag_{m}m", m, "lag") for m in SENSITIVITY_LAGS_MINUTES] + [
        ("next_day_utc", DEFAULT_FT_LAG_MINUTES, "next_day_utc")
    ]
    results: dict[str, dict] = {}
    _log(f"running {len(policies)} lags with {workers} workers")
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futs = {pool.submit(run_one_lag, n, m, p, str(cert_path)): n for n, m, p in policies}
        for fut in as_completed(futs):
            name, rec = fut.result()
            results[name] = rec
    # stable order
    ordered = {n: results[n] for n, _, _ in policies}
    (OUTPUTS / "sensitivity_all_v2.json").write_text(json.dumps(ordered, indent=2, default=str), encoding="utf-8")
    _log(f"all lags complete in {time.time()-t0:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
