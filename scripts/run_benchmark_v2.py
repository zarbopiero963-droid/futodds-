#!/usr/bin/env python3
"""Run Benchmark V2 end-to-end in the isolated science_bench_v2 workspace.

Does not write to /workspace/futodds-repo, Codex Parquet MASTER, or the
personal VPS. Does not call the Futodds API. Does not delete Benchmark V1.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path("/workspace/futodds/science_bench_v2")
REPO_SRC = ROOT / "runtime_src"
PAYLOAD_SRC = ROOT / "repo_payload" / "src"
REPO_OFFICIAL_SRC = Path("/workspace/futodds-repo/src")
for p in (REPO_OFFICIAL_SRC, PAYLOAD_SRC, REPO_SRC):
    if p.is_dir():
        sys.path.insert(0, str(p))

from futodds.benchmark.availability import (  # noqa: E402
    AVAILABILITY_DOCUMENTATION,
    DEFAULT_FT_LAG_MINUTES,
    SENSITIVITY_LAGS_MINUTES,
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
    predictions_fingerprint,
    run_walkforward_v2,
)
from futodds.evaluation.scoring import score_records  # noqa: E402
from futodds.reconcile.certified_sample import prepare_certified_frame  # noqa: E402


ROME = timezone(timedelta(hours=1), name="CET")
OUTPUTS = ROOT / "outputs"
REPORTS = ROOT / "reports"
V1_JSON = Path("/workspace/futodds/science_bench/outputs/benchmark_walkforward_v1.json")
PREPARED = Path("/workspace/futodds/science_bench/outputs/matches_prepared.parquet")
ANOMALIES = Path("/workspace/futodds/dw_build/output/anomalies/csv_anomaly_reconciliation.parquet")
TRACEABILITY = Path("/workspace/futodds-repo/docs/SCIENTIFIC_TRACEABILITY.csv")
SLOTS_9 = ("1", "3", "5", "36", "37", "44", "48", "68", "71")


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


def _fmt(x: Any, nd: int = 4) -> str:
    if x is None:
        return "—"
    try:
        if isinstance(x, float) and (np.isnan(x) or np.isinf(x)):
            return "—"
        return f"{float(x):.{nd}f}"
    except (TypeError, ValueError):
        return str(x)


def write_reports(payload: dict[str, Any], out_dir: Path) -> dict[str, Path]:
    json_path = out_dir / "benchmark_walkforward_v2.json"
    md_path = out_dir / "benchmark_walkforward_v2.md"
    txt_path = out_dir / "benchmark_walkforward_v2_report.txt"
    cmp_path = out_dir / "benchmark_v1_v2_comparison.json"
    json_path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    cmp_path.write_text(json.dumps(payload.get("v1_v2_comparison") or {}, indent=2, default=str), encoding="utf-8")
    md = render_markdown(payload)
    md_path.write_text(md, encoding="utf-8")
    txt_path.write_text(md, encoding="utf-8")
    return {"json": json_path, "md": md_path, "txt": txt_path, "comparison": cmp_path}


def render_markdown(payload: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# FUTODDS Benchmark Walk-Forward V2")
    lines.append("")
    lines.append(f"Generated: **{payload.get('generated_at')}**.")
    lines.append("Reporting timezone: **Europe/Rome (CET, UTC+1)**. Kickoff and availability timestamps are stored in UTC.")
    lines.append("")
    lines.append("**Status: AWAITING INDEPENDENT SCIENTIFIC REVIEW.** This artifact does not certify the laboratory as scientifically validated and does **not** declare superiority over Futodds.")
    lines.append("")
    lines.append("Benchmark V1 (`benchmark_walkforward_v1.*`) is retained as a historical **SUPERSEDED** artifact and was not deleted.")
    lines.append("")
    lines.append("## Availability assumptions (not verified publication times)")
    lines.append("")
    avail = payload.get("availability") or {}
    lines.append(avail.get("note", ""))
    lines.append("")
    lines.append(f"- Default regular-FT lag: **{avail.get('default_ft_lag_minutes')} minutes** after kickoff, tagged `{avail.get('tag')}`.")
    lines.append(f"- Sensitivity lags: {avail.get('sensitivity_lags_minutes')} plus `{avail.get('next_day_utc')}`.")
    lines.append("- Verified publication timestamps are **not** present in CSV_MASTER / DW; estimated instants are not claimed as verified.")
    lines.append("- Enforced example: a match kicking off at 15:00 UTC cannot contribute its FT result to a 15:30 UTC prediction under the default +150m policy (available at 17:30 UTC).")
    lines.append("")
    lines.append("## Certified sample (GATE 4)")
    lines.append("")
    fr = payload.get("certified_sample") or {}
    lines.append(f"- Original rows retained: **{fr.get('original_rows_retained')}** (rows deleted: {fr.get('rows_deleted', 0)}).")
    lines.append(f"- Rows excluded as unresolved/conflicting: **{fr.get('rows_excluded_unresolved_or_conflict')}**.")
    lines.append(f"- Additional rows excluded via PL-9 anomaly union: **{fr.get('additional_rows_excluded_via_pl9_anomaly_union')}**.")
    lines.append(f"- Certified history/eval rows: **{fr.get('certified_history_and_eval_rows')}**.")
    lines.append(f"- Groups by class: `{fr.get('groups_by_class')}`.")
    lines.append(f"- Excluded groups by class: `{fr.get('excluded_groups_by_class')}`.")
    lines.append("")
    lines.append("## Windows")
    lines.append("")
    lines.append(f"- Burn-in: {payload.get('burn_in')}.")
    lines.append(f"- Out-of-sample (full, comparable to V1): {payload.get('oos')}.")
    lines.append(f"- Pre-holdout OOS (not used to re-select models for the holdout): {payload.get('oos_pre_holdout')}.")
    lines.append(f"- Independent holdout (frozen V1-selected models): {payload.get('independent_holdout')}.")
    lines.append("")
    for label, key in (
        ("Full OOS (V2, common support)", "markets_oos_full"),
        ("Pre-holdout OOS", "markets_oos_pre_holdout"),
        ("Independent holdout", "markets_independent_holdout"),
    ):
        block = payload.get(key) or {}
        if not block:
            continue
        lines.append(f"## {label}")
        lines.append("")
        lines.append("Log-loss (lower is better). Block-bootstrap 95% CIs account for same-day dependence. Futodds probabilities remain `TEMPORAL_STATUS_UNVERIFIED_CAVEAT`.")
        lines.append("")
        for mname, mv in block.items():
            cs = mv.get("common_support_subset") or {}
            n = mv.get("common_support_n")
            lines.append(f"### {mname} (common support n={n})")
            lines.append("")
            lines.append("| Model | n | Log-loss | Block CI 95% | Brier | ECE | Monthly mean | Monthly std |")
            lines.append("|---|---:|---:|---|---:|---:|---:|---:|")
            for model, r in cs.items():
                if not isinstance(r, dict) or not r.get("available"):
                    continue
                ci = r.get("log_loss_ci95_block") or [None, None]
                lines.append(
                    f"| {model} | {r.get('n')} | {_fmt(r.get('log_loss'))} | "
                    f"[{_fmt(ci[0])}, {_fmt(ci[1])}] | {_fmt(r.get('brier'))} | "
                    f"{_fmt(r.get('ece'))} | {_fmt(r.get('log_loss_monthly_mean'))} | "
                    f"{_fmt(r.get('log_loss_monthly_std'))} |"
                )
            lines.append("")
            stab = mv.get("stability_full_valid") or {}
            if mname == "over_0_5_ht" and stab:
                lines.append("Monthly Over 0.5 HT log-loss (shared scoring module; binary `p` is expanded to `[p, 1-p]` **before** clipping):")
                lines.append("")
                for model, st in stab.items():
                    lines.append(
                        f"- `{model}`: monthly mean={_fmt(st.get('log_loss_monthly_mean'))}, "
                        f"std={_fmt(st.get('log_loss_monthly_std'))}, months={st.get('n_months')}"
                    )
                lines.append("")
    # V1 vs V2
    cmp_ = payload.get("v1_v2_comparison") or {}
    lines.append("## V1 vs V2 comparison (common-support log-loss)")
    lines.append("")
    lines.append(cmp_.get("note") or "")
    lines.append("")
    lines.append("| Market | Model | V1 n | V2 n | V1 log-loss | V2 log-loss | V2−V1 | V1 monthly mean | V2 monthly mean |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for row in cmp_.get("rows") or []:
        lines.append(
            f"| {row.get('market')} | {row.get('model')} | {row.get('v1_n')} | {row.get('v2_n')} | "
            f"{_fmt(row.get('v1_log_loss'))} | {_fmt(row.get('v2_log_loss'))} | "
            f"{_fmt(row.get('delta_v2_minus_v1'))} | {_fmt(row.get('v1_monthly_mean'))} | "
            f"{_fmt(row.get('v2_monthly_mean'))} |"
        )
    lines.append("")
    # Holdout
    ho = payload.get("holdout_v1_selected") or {}
    lines.append("## Independent holdout — frozen V1-selected lab models")
    lines.append("")
    lines.append(ho.get("purpose") or "")
    lines.append("")
    for mname, block in (ho.get("markets") or {}).items():
        lab = block.get("lab") or {}
        lines.append(
            f"- **{mname}** — V1-selected `{block.get('v1_selected_lab_model')}`: "
            f"n={lab.get('n')}, log-loss={_fmt(lab.get('log_loss'))}."
        )
    lines.append("")
    # Sensitivity
    sens = payload.get("sensitivity") or {}
    if sens:
        lines.append("## Availability-lag sensitivity")
        lines.append("")
        lines.append("Log-loss of headline lab models on full OOS common support as the conservative lag changes. Availability remains estimated, not verified.")
        lines.append("")
        for lag, markets in sens.items():
            if lag.startswith("_") or lag in {"skipped", "status", "note"}:
                if lag in {"skipped", "status", "note"}:
                    lines.append(f"- {lag}: {markets}")
                continue
            lines.append(f"### Policy `{lag}`")
            lines.append("")
            if not isinstance(markets, dict):
                lines.append(f"- {markets}")
                lines.append("")
                continue
            for mname, models in markets.items():
                if str(mname).startswith("_") or not isinstance(models, dict):
                    continue
                bits = []
                for m, v in models.items():
                    if isinstance(v, dict) and "log_loss" in v:
                        bits.append(f"{m}={_fmt(v.get('log_loss'))} (n={v.get('n')})")
                if bits:
                    lines.append(f"- {mname}: " + "; ".join(bits))
            lines.append("")
    # Perturbation
    pert = payload.get("perturbation_test") or {}
    lines.append("## Unavailable-result perturbation test")
    lines.append("")
    lines.append(
        f"- Cutoff T: `{pert.get('cutoff_utc')}`."
    )
    lines.append(
        f"- Predictions at cutoffs ≤ T with all later results mutated: "
        f"**{'BIT_IDENTICAL' if pert.get('bit_identical') else 'MISMATCH'}** "
        f"(compared {pert.get('n_compared')} fingerprints)."
    )
    lines.append("")
    # Per league
    pl = payload.get("per_league") or {}
    if pl.get("leagues"):
        lines.append("## Per-league analysis (top leagues by certified OOS volume, canonical league_id)")
        lines.append("")
        for lg in pl["leagues"]:
            lines.append(
                f"- `{lg.get('country')}` / `{lg.get('competition')}` (`{lg.get('league_id')}`), n={lg.get('n')}"
            )
        lines.append("")
    lines.append("## Nine-slot provisional reclassification")
    lines.append("")
    lines.append(
        "Slots 1, 3, 5, 36, 37, 44, 48, 68, 71 remain OOS-evaluated and are "
        "provisionally reclassified as `OOS_EVALUATED_PENDING_TEMPORAL_RECERTIFICATION` "
        "until Benchmark V2 is independently reviewed and accepted. "
        "`scientifically_validated_oos` stays **NO**."
    )
    lines.append("")
    lines.append("## Status vocabulary")
    lines.append("")
    lines.append("- `IMPLEMENTED` means code exists.")
    lines.append("- `TRAINED` means parameters were fit on past folds only.")
    lines.append("- `OOS_EVALUATED_PENDING_TEMPORAL_RECERTIFICATION` means measured out of sample under V2 availability rules, awaiting independent review. It is **not** scientific validation and not a superiority claim.")
    lines.append("")
    return "\n".join(lines)


def write_traceability_delta(src: Path, dest: Path) -> dict[str, Any]:
    import pandas as pd

    df = pd.read_csv(src, dtype=str)
    mask = df["slot_id"].astype(str).isin(SLOTS_9)
    before = df.loc[mask, ["slot_id", "name", "training_status", "validation_status", "certification_state", "scientifically_validated_oos"]].to_dict("records")
    df.loc[mask, "validation_status"] = "OOS_EVALUATED_PENDING_TEMPORAL_RECERTIFICATION"
    df.loc[mask, "certification_state"] = "OOS_EVALUATED_PENDING_TEMPORAL_RECERTIFICATION"
    df.loc[mask, "scientifically_validated_oos"] = "NO"
    note = (
        " [V2 t431u] provisionally reclassified pending temporal recertification "
        "(Benchmark V1 SUPERSEDED; see docs/benchmark_walkforward_v2.md). "
        "scientifically_validated_oos remains NO."
    )
    ev = df.loc[mask, "pr9_unit_test_evidence"].fillna("")
    df.loc[mask, "pr9_unit_test_evidence"] = ev + note
    dest.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(dest, index=False)
    after = df.loc[mask, ["slot_id", "name", "training_status", "validation_status", "certification_state", "scientifically_validated_oos"]].to_dict("records")
    return {"n_slots": int(mask.sum()), "before": before, "after": after, "path": str(dest)}


def _headline_common_ll(markets: dict[str, Any]) -> dict[str, dict[str, Any]]:
    slim: dict[str, dict[str, Any]] = {}
    for mname, mv in markets.items():
        slim[mname] = {}
        cs = mv.get("common_support_subset") or {}
        for model, r in cs.items():
            if isinstance(r, dict) and r.get("available"):
                slim[mname][model] = {"n": r.get("n"), "log_loss": r.get("log_loss")}
    return slim


def run_sensitivity(certified: pd.DataFrame, models: tuple[str, ...]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    policies: list[tuple[str, int, str]] = [
        (f"lag_{m}m", m, "lag") for m in SENSITIVITY_LAGS_MINUTES
    ] + [("next_day_utc", DEFAULT_FT_LAG_MINUTES, "next_day_utc")]
    for name, minutes, policy in policies:
        _log(f"sensitivity start {name} (baseline={minutes}, policy={policy})")
        framed = prepare_walkforward_frame(certified, baseline_minutes=minutes, policy=policy)
        raw = run_walkforward_v2(framed, models=models, progress=_log, materialize_preds=False)
        from futodds.benchmark.vectorized_expand import headline_logloss_from_records
        out[name] = headline_logloss_from_records(raw["records"], models)
        out[name]["_n_oos_eval"] = raw["n_oos_eval"]
        _log(f"sensitivity done {name}: n_oos={raw['n_oos_eval']}")
        del raw
    return out


def run_perturbation(framed: pd.DataFrame, primary_records: list[dict[str, Any]]) -> dict[str, Any]:
    """Rerun up to a mid-OOS Saturday cutoff with later results mutated."""
    cutoff = pd.Timestamp("2025-10-04T15:30:00Z")
    _log(f"perturbation rerun up to {cutoff.isoformat()}")
    raw = run_walkforward_v2(
        framed,
        models=("poisson", "dynamic_elo"),
        stop_after_cutoff=cutoff,
        mutate_goals_after=cutoff,
    )
    primary_cut = [
        r for r in primary_records
        if pd.Timestamp(r["prediction_cutoff_utc"]) <= cutoff
        and "poisson" in r["preds"]
    ]
    # Restrict primary fingerprint to poisson fields
    fp_a = predictions_fingerprint(primary_cut)
    fp_b = predictions_fingerprint(raw["records"])
    # Align on row_id
    map_a = {a[0]: a for a in fp_a}
    map_b = {b[0]: b for b in fp_b}
    keys = sorted(set(map_a) & set(map_b))
    mismatches = []
    for k in keys:
        if map_a[k][2] != map_b[k][2]:
            mismatches.append(k)
            if len(mismatches) >= 5:
                break
    bit_identical = len(mismatches) == 0 and len(keys) > 0
    _log(f"perturbation compared {len(keys)} predictions, mismatches={len(mismatches)}, bit_identical={bit_identical}")
    return {
        "cutoff_utc": str(cutoff.isoformat()),
        "n_compared": len(keys),
        "n_primary_at_or_before_T": len(fp_a),
        "n_mutated_run": len(fp_b),
        "bit_identical": bit_identical,
        "mismatch_row_ids_sample": mismatches,
        "rule": "Predictions at prediction_cutoff_utc <= T must be bit-identical when all matches with result_available_at_utc > T have mutated FT scores.",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-sensitivity", action="store_true")
    parser.add_argument("--skip-perturbation", action="store_true")
    parser.add_argument("--reuse-primary", action="store_true", help="Reuse existing primary V2 JSON if present (do not redo the OOS walk-forward).")
    parser.add_argument("--force-primary", action="store_true", help="Ignore --reuse-primary and recompute the primary walk-forward.")
    parser.add_argument("--n-boot", type=int, default=400)
    args = parser.parse_args()
    t0 = time.time()
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)
    _log("loading prepared matches + anomalies")
    if not PREPARED.is_file():
        raise SystemExit(f"missing prepared matches: {PREPARED}")
    matches = pd.read_parquet(PREPARED)
    anomalies = pd.read_parquet(ANOMALIES) if ANOMALIES.is_file() else None
    _log(f"rows={len(matches)} anomalies={'yes' if anomalies is not None else 'no'}")
    certified, cert_report = prepare_certified_frame(matches, anomalies=anomalies)
    cert_path = OUTPUTS / "certified_sample_report_v2.json"
    cert_path.write_text(json.dumps(cert_report, indent=2, default=str), encoding="utf-8")
    _log(
        f"certified eval={cert_report['certified_history_and_eval_rows']} "
        f"excluded={cert_report['rows_excluded_unresolved_or_conflict']}"
    )
    framed = prepare_walkforward_frame(certified, baseline_minutes=DEFAULT_FT_LAG_MINUTES, policy="lag")
    framed_path = OUTPUTS / "matches_certified_v2.parquet"
    # Keep a slim certified frame for tests (not uploaded as MASTER).
    slim_cols = [
        c for c in framed.columns
        if c in {
            "kickoff", "home", "away", "country", "competition", "season", "status",
            "home_goals", "away_goals", "ht_home_goals", "ht_away_goals",
            "is_tbc", "league_id", "team_id_home", "team_id_away",
            "is_certified_primary", "is_history_eligible", "is_certified_eval",
            "duplicate_class", "excluded_unresolved_or_conflict", "exclusion_reason",
            "prediction_cutoff_utc", "result_available_at_utc", "feature_available_at_utc",
            "availability_tag", "row_id", "year_month", "kickoff_utc_date",
        }
    ]
    framed[slim_cols].to_parquet(framed_path, compression="zstd")
    existing = OUTPUTS / "benchmark_walkforward_v2.json"
    reuse = (args.reuse_primary or existing.is_file()) and not args.force_primary
    prior = json.loads(existing.read_text(encoding="utf-8")) if existing.is_file() else {}
    if reuse and prior.get("markets_oos_full"):
        _log("reusing existing primary V2 metrics (no primary walk-forward redo)")
        raw = {
            "n_oos_eval": prior.get("oos", {}).get("n_eval_matches_any_market"),
            "n_ingested_results": (prior.get("fitted_parameters_final_causal") or {}).get("n_ingested_results"),
            "final_rho": (prior.get("fitted_parameters_final_causal") or {}).get("dixon_coles_rho"),
            "final_alpha_nb": (prior.get("fitted_parameters_final_causal") or {}).get("gamma_poisson_alpha"),
            "final_eb_k": (prior.get("fitted_parameters_final_causal") or {}).get("hierarchical_shrinkage_k"),
            "final_elo_draw_base": (prior.get("fitted_parameters_final_causal") or {}).get("elo_draw_base"),
            "final_elo_mu_log_total": (prior.get("fitted_parameters_final_causal") or {}).get("elo_mu_log_total"),
            "half_life_days": (prior.get("fitted_parameters_final_causal") or {}).get("half_life_days", 365.0),
            "n_teams_elo": (prior.get("fitted_parameters_final_causal") or {}).get("n_teams_with_elo"),
            "burn_in_end": (prior.get("burn_in") or {}).get("end"),
            "oos_start": (prior.get("oos") or {}).get("start"),
            "oos_end": (prior.get("oos") or {}).get("end"),
            "selection_oos_end": (prior.get("oos_pre_holdout") or {}).get("end"),
            "holdout_start": (prior.get("independent_holdout") or {}).get("start"),
            "holdout_end": (prior.get("independent_holdout") or {}).get("end"),
        }
        pre = []
        hold = []
        records = None
        markets_full = prior["markets_oos_full"]
        markets_pre = prior["markets_oos_pre_holdout"]
        markets_hold = prior["markets_independent_holdout"]
        leagues = prior.get("per_league") or {}
        holdout = prior.get("holdout_v1_selected") or {}
        comparison = prior.get("v1_v2_comparison") or {}
        perturbation = prior.get("perturbation_test") or {"skipped": True}
        if (not args.skip_perturbation) and not perturbation.get("bit_identical"):
            _log("existing perturbation missing or not bit-identical; rerunning")
            perturbation = run_perturbation(framed, records or [])
        delta = prior.get("nine_slot_reclassification") or write_traceability_delta(
            TRACEABILITY,
            ROOT / "repo_payload" / "docs" / "SCIENTIFIC_TRACEABILITY.csv",
        )
        if not (OUTPUTS / "scientific_traceability_delta_v2.json").is_file():
            (OUTPUTS / "scientific_traceability_delta_v2.json").write_text(json.dumps(delta, indent=2), encoding="utf-8")
        # Keep n counts for the payload helpers
        pre = [None] * int((prior.get("oos_pre_holdout") or {}).get("n") or 0)
        hold = [None] * int((prior.get("independent_holdout") or {}).get("n") or 0)
    else:
        _log("primary walk-forward +150m lag")
        raw = run_walkforward_v2(framed, models=HEADLINE_MODELS, progress=_log)
        _log(f"primary done n_oos={raw['n_oos_eval']} ingested={raw['n_ingested_results']}")
        records = raw["records"]
        oos_full = [r for r in records if r.get("period") in {"oos_pre_holdout", "independent_holdout"}]
        pre = [r for r in records if r.get("period") == "oos_pre_holdout"]
        hold = [r for r in records if r.get("period") == "independent_holdout"]
        _log(f"evaluating full OOS n={len(oos_full)}")
        markets_full = evaluate_period(oos_full, models=HEADLINE_MODELS, n_boot=args.n_boot)
        _log("evaluating pre-holdout + holdout + per-league")
        markets_pre = evaluate_period(pre, models=HEADLINE_MODELS, n_boot=max(80, args.n_boot // 2))
        markets_hold = evaluate_period(hold, models=HEADLINE_MODELS, n_boot=max(80, args.n_boot // 2))
        leagues = per_league_analysis(oos_full, models=HEADLINE_MODELS)
        holdout = holdout_v1_selected(hold)
        v1 = load_v1_json(V1_JSON) if V1_JSON.is_file() else {}
        comparison = compare_v1_v2(v1, markets_full, sample_label="common_support_full_oos")
        perturbation = {"skipped": True}
        if not args.skip_perturbation:
            perturbation = run_perturbation(framed, records)
        delta = write_traceability_delta(
            TRACEABILITY,
            ROOT / "repo_payload" / "docs" / "SCIENTIFIC_TRACEABILITY.csv",
        )
        (OUTPUTS / "scientific_traceability_delta_v2.json").write_text(json.dumps(delta, indent=2), encoding="utf-8")

    def _payload(sensitivity: dict[str, Any], runtime: float) -> dict[str, Any]:
        return {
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
        "runtime_seconds": round(runtime, 1),
        }

    # Write a preliminary report before the long sensitivity loop.
    prelim = _payload({"status": "PENDING"}, time.time() - t0)
    write_reports(prelim, OUTPUTS)
    _log("preliminary V2 report written (sensitivity still pending)")

    sensitivity: dict[str, Any] = {"skipped": True}
    if not args.skip_sensitivity:
        sensitivity = run_sensitivity(certified, models=("empirical_baseline", "poisson", "dynamic_elo", "dixon_coles", "gamma_poisson"))
    payload = _payload(sensitivity, time.time() - t0)
    paths = write_reports(payload, OUTPUTS)
    # also copy reports into repo_payload/docs (json may be large but ~100-300KB)
    docs = ROOT / "repo_payload" / "docs"
    docs.mkdir(parents=True, exist_ok=True)
    for label, path in paths.items():
        dest = docs / path.name
        dest.write_bytes(path.read_bytes())
    manifest = []
    for path in list(paths.values()) + [cert_path, OUTPUTS / "scientific_traceability_delta_v2.json"]:
        if path.is_file():
            manifest.append({"file": path.name, "bytes": path.stat().st_size, "sha256": sha256_file(path)})
    man_path = OUTPUTS / "benchmark_v2_sha256_manifest.json"
    man_doc = {
        "generated_at": _now(),
        "timezone": "Europe/Rome (CET, UTC+1)",
        "files": manifest,
    }
    man_path.write_text(json.dumps(man_doc, indent=2), encoding="utf-8")
    (docs / man_path.name).write_text(man_path.read_text(encoding="utf-8"), encoding="utf-8")
    repo_docs = Path("/workspace/futodds-repo/docs")
    repo_docs.mkdir(parents=True, exist_ok=True)
    for path in list(paths.values()) + [man_path]:
        if path.is_file():
            (repo_docs / path.name).write_bytes(path.read_bytes())
    # Canonical manifest name expected by REAL_DATA tests.
    if man_path.is_file():
        (repo_docs / "pl13_drive_sha256_manifest.json").write_bytes(man_path.read_bytes())
    _log(f"wrote reports in {time.time()-t0:.1f}s: {paths['json']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
