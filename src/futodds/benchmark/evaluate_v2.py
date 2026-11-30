"""Evaluation, V1/V2 comparison, monthly metrics, calibration (GATE 2, 5)."""

from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable

import numpy as np

from futodds.benchmark.walkforward import HEADLINE_MODELS, MODELS
from futodds.evaluation.bootstrap import block_bootstrap_ci, block_bootstrap_delta_ci
from futodds.evaluation.scoring import monthly_log_loss, score_records


MARKET_MAP = {
    "1x2_ft": "one_x_two",
    "over_under_2_5_ft": "o25",
    "btts_ft": "btts",
    "over_0_5_ht": "ht05",
    "correct_score_ft": "cs",
}

# Models selected on Benchmark V1 (full OOS common-support log-loss) and
# frozen for the independent holdout. This is a historical selection, not
# a claim of superiority over Futodds or bookmakers.
V1_SELECTED_LAB_MODELS = {
    "1x2_ft": "dynamic_elo",
    "over_under_2_5_ft": "poisson",
    "btts_ft": "empirical_baseline",
    "over_0_5_ht": "poisson",
    "correct_score_ft": "gamma_poisson",
}

N_BOOT = 400
TOP_LEAGUES = 15


def _clean(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {k: _clean(v) for k, v in obj.items() if not str(k).startswith("_")}
    if isinstance(obj, list):
        return [_clean(v) for v in obj]
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, (np.floating, np.integer)):
        return obj.item()
    if isinstance(obj, float) and (math.isnan(obj) or math.isinf(obj)):
        return None
    return obj


def _filter_period(records: list[dict[str, Any]], period: str | None) -> list[dict[str, Any]]:
    if period is None or period == "oos_full":
        return [r for r in records if r.get("period") in {"oos_pre_holdout", "independent_holdout"}]
    if period == "oos_pre_holdout":
        return [r for r in records if r.get("period") == "oos_pre_holdout"]
    if period == "independent_holdout":
        return [r for r in records if r.get("period") == "independent_holdout"]
    return list(records)


def common_support(records: list[dict[str, Any]], market_key: str, models: Iterable[str]) -> list[dict[str, Any]]:
    models = tuple(models)
    kept = []
    for r in records:
        if r.get("y", {}).get(market_key) is None:
            continue
        ok = True
        for m in models:
            p = (r.get("preds") or {}).get(m, {}).get(market_key) if m in (r.get("preds") or {}) else None
            if p is None:
                ok = False
                break
        if ok:
            kept.append(r)
    return kept


def evaluate_models(
    records: list[dict[str, Any]],
    models: tuple[str, ...] | list[str],
    *,
    n_boot: int = N_BOOT,
) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for mname, key in MARKET_MAP.items():
        block: dict[str, Any] = {}
        for model in models:
            scored = score_records(records, model, key)
            if scored is None:
                block[model] = {"n": 0, "available": False}
                continue
            row = scored
            blocks = row["_blocks"]
            ci_ll = block_bootstrap_ci(row["_ll_vec"], blocks, n_boot=n_boot, seed=20261130)
            ci_br = block_bootstrap_ci(row["_br_vec"], blocks, n_boot=n_boot, seed=20261131)
            row["log_loss_ci95_block"] = [ci_ll["low"], ci_ll["high"]]
            row["brier_ci95_block"] = [ci_br["low"], ci_br["high"]]
            row["log_loss_block_bootstrap"] = _clean(ci_ll)
            row["brier_block_bootstrap"] = _clean(ci_br)
            # Keep a lighter iid bootstrap? Skip to save time; block is the primary CI.
            month = monthly_log_loss(records, model, key)
            if month:
                vals = np.array(list(month.values()), dtype=float)
                row["log_loss_by_month"] = month
                row["log_loss_monthly_mean"] = float(vals.mean())
                row["log_loss_monthly_std"] = float(vals.std(ddof=1)) if len(vals) > 1 else 0.0
                row["n_months"] = int(len(vals))
            block[model] = row
        # Paired deltas vs bookmaker / Futodds (never phrased as superiority claims)
        refs = [m for m in ("bookmaker_shin", "futodds_original") if m in models]
        for model in models:
            src = block.get(model)
            if not src or not src.get("available") or "_ll_vec" not in src:
                continue
            src["deltas"] = {}
            for ref in refs:
                other = block.get(ref)
                if not other or not other.get("available") or "_ll_vec" not in other:
                    continue
                a, b = src["_ll_vec"], other["_ll_vec"]
                if len(a) != len(b):
                    continue
                ci = block_bootstrap_delta_ci(a, b, src["_blocks"], n_boot=n_boot, seed=20261133)
                src["deltas"][f"log_loss_minus_{ref}"] = {
                    "estimate": ci["estimate"],
                    "ci95": [ci["low"], ci["high"]],
                    "n": ci["n"],
                    "n_blocks": ci["n_blocks"],
                    "note": (
                        "Negative estimate means the lab model has lower log-loss "
                        "than the reference on this sample. This is a descriptive "
                        "delta, not a claim of scientific superiority. Futodds "
                        "probabilities remain TEMPORAL_STATUS_UNVERIFIED_CAVEAT."
                    ),
                }
        out[mname] = block
    return out


def evaluate_period(
    records: list[dict[str, Any]],
    *,
    models: tuple[str, ...] = HEADLINE_MODELS,
    n_boot: int = N_BOOT,
) -> dict[str, Any]:
    full = evaluate_models(records, models, n_boot=n_boot)
    packaged: dict[str, Any] = {}
    for mname, key in MARKET_MAP.items():
        if key == "cs":
            required = [m for m in models if m not in {"bookmaker_shin", "futodds_original"}]
        else:
            required = list(models)
        common = common_support(records, key, required)
        common_eval = evaluate_models(common, required if key == "cs" else models, n_boot=n_boot)
        packaged[mname] = {
            "full_valid_subset": _clean(full[mname]),
            "common_support_subset": _clean(common_eval[mname]),
            "common_support_n": len(common),
            "stability_full_valid": {
                m: {
                    "n_months": full[mname].get(m, {}).get("n_months"),
                    "log_loss_by_month": full[mname].get(m, {}).get("log_loss_by_month"),
                    "log_loss_monthly_mean": full[mname].get(m, {}).get("log_loss_monthly_mean"),
                    "log_loss_monthly_std": full[mname].get(m, {}).get("log_loss_monthly_std"),
                }
                for m in models
                if full[mname].get(m, {}).get("available")
            },
        }
    return packaged


def per_league_analysis(
    records: list[dict[str, Any]],
    *,
    models: tuple[str, ...] = HEADLINE_MODELS,
    top_n: int = TOP_LEAGUES,
) -> dict[str, Any]:
    buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)
    meta: dict[str, dict[str, str]] = {}
    for r in records:
        lid = str(r.get("league_id") or "")
        buckets[lid].append(r)
        if lid not in meta:
            meta[lid] = {
                "league_id": lid,
                "country": str(r.get("country") or ""),
                "competition": str(r.get("competition") or ""),
            }
    ranked = sorted(buckets.items(), key=lambda kv: -len(kv[1]))[:top_n]
    out: dict[str, Any] = {"top_n": top_n, "leagues": []}
    for lid, recs in ranked:
        entry = dict(meta[lid])
        entry["n"] = len(recs)
        entry["markets"] = {}
        for mname, key in MARKET_MAP.items():
            entry["markets"][mname] = {}
            for model in models:
                scored = score_records(recs, model, key)
                if scored is None:
                    continue
                entry["markets"][mname][model] = {
                    "n": scored["n"],
                    "log_loss": scored["log_loss"],
                    "brier": scored["brier"],
                }
        out["leagues"].append(entry)
    return out


def compare_v1_v2(
    v1: dict[str, Any],
    v2_markets: dict[str, Any],
    *,
    sample_label: str,
) -> dict[str, Any]:
    """Side-by-side table of common-support log-loss. No superiority claim."""
    rows = []
    v1_markets = v1.get("markets") or {}
    for mname in MARKET_MAP:
        v1m = (v1_markets.get(mname) or {}).get("common_support_subset") or {}
        v2m = (v2_markets.get(mname) or {}).get("common_support_subset") or {}
        models = sorted(set(v1m) | set(v2m))
        for model in models:
            r1 = v1m.get(model) or {}
            r2 = v2m.get(model) or {}
            if not r1 and not r2:
                continue
            rows.append(
                {
                    "market": mname,
                    "model": model,
                    "v1_n": r1.get("n"),
                    "v2_n": r2.get("n"),
                    "v1_log_loss": r1.get("log_loss"),
                    "v2_log_loss": r2.get("log_loss"),
                    "delta_v2_minus_v1": (
                        None
                        if r1.get("log_loss") is None or r2.get("log_loss") is None
                        else float(r2["log_loss"]) - float(r1["log_loss"])
                    ),
                    "v1_monthly_mean": ((v1_markets.get(mname) or {}).get("stability_full_valid") or {}).get(model, {}).get("log_loss_monthly_mean"),
                    "v2_monthly_mean": ((v2_markets.get(mname) or {}).get("stability_full_valid") or {}).get(model, {}).get("log_loss_monthly_mean"),
                }
            )
    return {
        "sample_label": sample_label,
        "note": (
            "Deltas are descriptive (V2 minus V1 log-loss on each model's "
            "reported common-support sample). Samples are not guaranteed to "
            "be identical: V2 excludes unresolved/conflicting collisions and "
            "uses availability-aware state. This table does not claim "
            "superiority over Futodds."
        ),
        "rows": rows,
    }


def holdout_v1_selected(records_holdout: list[dict[str, Any]]) -> dict[str, Any]:
    """Evaluate the frozen V1-selected lab models on the independent holdout."""
    out: dict[str, Any] = {
        "purpose": (
            "Independent temporal holdout (2026-09-01 .. 2026-11-26) evaluating "
            "lab models selected on Benchmark V1 (full OOS). Model choice is "
            "frozen; the holdout was not used for selection. Not a superiority "
            "claim versus Futodds."
        ),
        "selected_on": "benchmark_walkforward_v1 common-support log-loss (SUPERSEDED)",
        "markets": {},
    }
    for mname, model in V1_SELECTED_LAB_MODELS.items():
        key = MARKET_MAP[mname]
        scored = score_records(records_holdout, model, key)
        refs: dict[str, Any] = {}
        for ref in ("bookmaker_shin", "futodds_original"):
            rs = score_records(records_holdout, ref, key)
            if rs is not None:
                refs[ref] = {"n": rs["n"], "log_loss": rs["log_loss"], "brier": rs["brier"]}
        out["markets"][mname] = {
            "v1_selected_lab_model": model,
            "lab": None if scored is None else {
                "n": scored["n"],
                "log_loss": scored["log_loss"],
                "brier": scored["brier"],
                "ece": scored.get("ece"),
                "log_loss_ci95_block": _clean(
                    block_bootstrap_ci(scored["_ll_vec"], scored["_blocks"], n_boot=N_BOOT, seed=20261130)
                ),
            },
            "references_on_same_holdout_rows_where_available": refs,
        }
    return out


def load_v1_json(path: Path) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))
