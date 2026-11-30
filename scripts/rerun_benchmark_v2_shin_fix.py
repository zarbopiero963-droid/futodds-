#!/usr/bin/env python3
"""Recompute Benchmark V2 after the Shin Σπ correction (PL-16 / t449u).

Reads prepared/certified inputs and Benchmark V1 from the existing science
workspaces (read-only). Writes new artifacts only under:
  - this repository's docs/ (V2 history regenerated; V1 is not touched)
  - the PL-16 checkpoint directory

Does not write to /workspace/futodds-repo, futodds-parquet-pr,
futodds-science-lab-pr, or science_bench_v2/outputs.

Sensitivity lags do not include bookmaker_shin (lab models only) and are
copied from the pre-fix V2 artifact. The primary walk-forward and all
bookmaker_shin columns are fully recomputed.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from futodds.benchmark.availability import (  # noqa: E402
    AVAILABILITY_DOCUMENTATION,
    DEFAULT_FT_LAG_MINUTES,
)
from futodds.benchmark.evaluate_v2 import (  # noqa: E402
    V1_SELECTED_LAB_MODELS,
    compare_v1_v2,
    evaluate_period,
    holdout_v1_selected,
    load_v1_json,
    per_league_analysis,
)
from futodds.benchmark.walkforward import HEADLINE_MODELS  # noqa: E402
from futodds.benchmark.walkforward_v2 import (  # noqa: E402
    prepare_walkforward_frame,
    run_walkforward_v2,
)
from futodds.reconcile.certified_sample import prepare_certified_frame  # noqa: E402

# Reuse report rendering from the in-repo V2 runner. Importing that module
# prepends other worktrees to sys.path; keep this clone first and drop them.
sys.path.insert(0, str(REPO / "scripts"))
from run_benchmark_v2 import write_reports  # noqa: E402

_drop = ("/workspace/futodds-repo", "/workspace/futodds/science_bench", "/workspace/futodds-parquet-pr")
sys.path[:] = [str(REPO / "src")] + [
    p for p in sys.path
    if p != str(REPO / "src") and not any(p.startswith(d) for d in _drop)
]

ROME = timezone(timedelta(hours=1), name="CET")
CHECKPOINT = Path(
    "/workspace/futodds/scientific_formula_verification/pl16_fix_checkpoints/benchmark_v2_shin_fixed"
)
PREPARED = Path("/workspace/futodds/science_bench/outputs/matches_prepared.parquet")
ANOMALIES = Path("/workspace/futodds/dw_build/output/anomalies/csv_anomaly_reconciliation.parquet")
V1_JSON = Path("/workspace/futodds/science_bench/outputs/benchmark_walkforward_v1.json")
OLD_V2 = REPO / "docs" / "benchmark_walkforward_v2.json"
DOCS = REPO / "docs"


def _now() -> str:
    return datetime.now(ROME).strftime("%Y-%m-%d %H:%M:%S CET (Europe/Rome, UTC+1)")


def _log(msg: str) -> None:
    print(f"[{_now()}] {msg}", flush=True)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    t0 = time.time()
    CHECKPOINT.mkdir(parents=True, exist_ok=True)
    _log("loading prepared matches + anomalies")
    matches = pd.read_parquet(PREPARED)
    anomalies = pd.read_parquet(ANOMALIES) if ANOMALIES.is_file() else None
    certified, cert_report = prepare_certified_frame(matches, anomalies=anomalies)
    _log(
        f"certified eval={cert_report['certified_history_and_eval_rows']} "
        f"excluded={cert_report['rows_excluded_unresolved_or_conflict']}"
    )
    framed = prepare_walkforward_frame(
        certified, baseline_minutes=DEFAULT_FT_LAG_MINUTES, policy="lag"
    )
    rec_path = CHECKPOINT / "walkforward_records.pkl"
    raw_meta_path = CHECKPOINT / "walkforward_raw_meta.json"
    import pickle
    records = None
    raw = None
    if rec_path.is_file() and raw_meta_path.is_file():
        _log(f"reusing checkpointed records {rec_path}")
        records = pickle.loads(rec_path.read_bytes())
        raw = json.loads(raw_meta_path.read_text(encoding="utf-8"))
        raw["records"] = records
    else:
        _log(f"primary walk-forward models={HEADLINE_MODELS}")
        raw = run_walkforward_v2(framed, models=HEADLINE_MODELS, progress=_log)
        _log(f"primary done n_oos={raw['n_oos_eval']} ingested={raw['n_ingested_results']}")
        records = raw["records"]
        rec_path.write_bytes(pickle.dumps(records, protocol=4))
        meta = {k: v for k, v in raw.items() if k != "records"}
        raw_meta_path.write_text(json.dumps(meta, default=str), encoding="utf-8")
        _log(f"checkpointed {len(records)} records to {rec_path}")
    oos_full = [r for r in records if r.get("period") in {"oos_pre_holdout", "independent_holdout"}]
    pre = [r for r in records if r.get("period") == "oos_pre_holdout"]
    hold = [r for r in records if r.get("period") == "independent_holdout"]
    _log(f"evaluating full OOS n={len(oos_full)}")
    markets_full = evaluate_period(oos_full, models=HEADLINE_MODELS, n_boot=400)
    _log("evaluating pre-holdout + holdout + per-league")
    markets_pre = evaluate_period(pre, models=HEADLINE_MODELS, n_boot=200)
    markets_hold = evaluate_period(hold, models=HEADLINE_MODELS, n_boot=200)
    leagues = per_league_analysis(oos_full, models=HEADLINE_MODELS)
    holdout = holdout_v1_selected(hold)
    v1 = load_v1_json(V1_JSON) if V1_JSON.is_file() else {}
    comparison = compare_v1_v2(v1, markets_full, sample_label="common_support_full_oos")

    prior = json.loads(OLD_V2.read_text(encoding="utf-8")) if OLD_V2.is_file() else {}
    sensitivity = prior.get("sensitivity") or {"copied": False}
    if isinstance(sensitivity, dict):
        sensitivity = {
            **sensitivity,
            "_pl16_note": (
                "Copied unchanged from the pre-Shin-fix V2 artifact: these lag "
                "policies evaluate lab models only and do not use bookmaker_shin."
            ),
        }
    perturbation = prior.get("perturbation_test") or {"skipped": True}
    delta = prior.get("nine_slot_reclassification") or {}

    payload: dict[str, Any] = {
        "schema": "FUTODDS_WALKFORWARD_BENCHMARK/v2",
        "generated_at": _now(),
        "status": "AWAITING_INDEPENDENT_SCIENTIFIC_REVIEW",
        "superiority_over_futodds_claimed": False,
        "futodds_probabilities_temporal_status": "TEMPORAL_STATUS_UNVERIFIED_CAVEAT",
        "benchmark_v1_status": "SUPERSEDED_HISTORICAL",
        "benchmark_v1_path": str(V1_JSON),
        "availability": AVAILABILITY_DOCUMENTATION,
        "certified_sample": cert_report,
        "burn_in": {"start": "2024-11-11", "end": raw["burn_in_end"]},
        "oos": {"start": raw["oos_start"], "end": raw["oos_end"], "n_eval_matches_any_market": raw["n_oos_eval"]},
        "oos_pre_holdout": {"start": raw["oos_start"], "end": raw["selection_oos_end"], "n": len(pre)},
        "independent_holdout": {"start": raw["holdout_start"], "end": raw["holdout_end"], "n": len(hold)},
        "fitted_parameters_final_causal": {
            "dixon_coles_rho": raw["final_rho"],
            "gamma_poisson_alpha": raw["final_alpha_nb"],
            "hierarchical_shrinkage_k": raw["final_eb_k"],
            "elo_draw_base": raw["final_elo_draw_base"],
            "elo_mu_log_total": raw["final_elo_mu_log_total"],
            "half_life_days": raw["half_life_days"],
            "n_teams_with_elo": raw["n_teams_elo"],
            "n_ingested_results": raw["n_ingested_results"],
        },
        "markets_oos_full": markets_full,
        "markets_oos_pre_holdout": markets_pre,
        "markets_independent_holdout": markets_hold,
        "v1_selected_lab_models_frozen": V1_SELECTED_LAB_MODELS,
        "holdout_v1_selected": holdout,
        "v1_v2_comparison": comparison,
        "per_league": leagues,
        "sensitivity": sensitivity,
        "perturbation_test": perturbation,
        "nine_slot_reclassification": delta,
        "runtime_seconds": None,
        "shin_correction": {
            "formula": "p_i = (sqrt(z^2 + 4(1-z) π_i^2 / Σπ_j) - z) / (2(1-z))",
            "previous_denominator": "Σπ_j^2 (incorrect)",
            "pre_fix_artifact": str(OLD_V2),
            "pre_fix_generated_at": prior.get("generated_at"),
            "pre_fix_metrics_checkpoint": str(
                Path("/workspace/futodds/scientific_formula_verification/pl16_fix_checkpoints/01_old_shin_benchmark_metrics.json")
            ),
            "note": (
                "bookmaker_shin columns were recomputed with the corrected inversion. "
                "Benchmark V1 is retained as SUPERSEDED_HISTORICAL and was not modified. "
                "Sensitivity lag tables do not use Shin and were copied from the pre-fix V2 artifact."
            ),
        },
    }
    payload["runtime_seconds"] = round(time.time() - t0, 1)
    paths = write_reports(payload, CHECKPOINT)
    # Archive the pre-fix V2 docs (history) once, then replace official docs copies.
    history = CHECKPOINT / "pre_fix_docs_history"
    history.mkdir(parents=True, exist_ok=True)
    for name in (
        "benchmark_walkforward_v2.json",
        "benchmark_walkforward_v2.md",
        "benchmark_walkforward_v2_report.txt",
    ):
        src = DOCS / name
        if src.is_file() and not (history / name).is_file():
            (history / name).write_bytes(src.read_bytes())
        new = paths.get("json") if name.endswith(".json") else paths.get("md") if name.endswith(".md") else paths.get("txt")
        # write_reports keys: json, md, txt, comparison?
        dest = DOCS / name
        src_new = CHECKPOINT / name
        if src_new.is_file():
            dest.write_bytes(src_new.read_bytes())
    manifest = []
    for path in CHECKPOINT.glob("benchmark_walkforward_v2*"):
        manifest.append({"file": path.name, "bytes": path.stat().st_size, "sha256": sha256_file(path)})
    man = {
        "generated_at": _now(),
        "timezone": "Europe/Rome (CET, UTC+1)",
        "files": manifest,
    }
    (CHECKPOINT / "sha256_manifest.json").write_text(json.dumps(man, indent=2) + "\n", encoding="utf-8")
    _log(f"wrote reports in {time.time()-t0:.1f}s: {CHECKPOINT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
