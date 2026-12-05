#!/usr/bin/env python3
"""Read-only engineering audit of strict pre-kickoff base-model timing.

Uses already inspected historical cohorts only; emits aggregate evidence,
not per-match predictions, performance ranks or confirmatory decisions.
"""
import argparse
from bisect import bisect_right
import json
from pathlib import Path

import numpy as np
import pandas as pd

from futodds.benchmark.availability import is_ingestible_status
from futodds.benchmark.walkforward_v2 import prepare_walkforward_frame, run_walkforward_v2
from futodds.reconcile.certified_sample import prepare_certified_frame

from run_prematch_csv_pilot import COLS, verify

MODELS = ("empirical_baseline", "poisson", "dixon_coles", "dynamic_elo")
LEAD_SECONDS = 60
MUTATE_AFTER = pd.Timestamp("2026-10-15T00:00:00Z")


def forecast_bits(row):
    return tuple((model, market, None if a is None else np.asarray(a).tobytes())
                 for model, markets in sorted(row["preds"].items())
                 for market, a in sorted(markets.items()))


def audit_league(certified):
    frame = prepare_walkforward_frame(certified, policy="next_day_utc",
                                     decision_lead_seconds=LEAD_SECONDS)
    if frame["row_id"].isna().any() or frame["row_id"].duplicated().any():
        raise ValueError("Nonunique source fixture identities")
    rows_by_id = frame.set_index("row_id")
    availability = sorted((pd.Timestamp(r.result_available_at_utc), bool(r.availability_is_verified))
                          for r in frame.itertuples(index=False)
                          if r.is_history_eligible and is_ingestible_status(r.status))
    timestamps = [t for t, _ in availability]
    estimated = [0]
    for _, verified in availability:
        estimated.append(estimated[-1] + int(not verified))
    opts = {"models": MODELS, "store_all_models": False, "emit_timing_provenance": True}
    base = run_walkforward_v2(frame, **opts)["records"]
    mutant = run_walkforward_v2(frame, mutate_goals_after=MUTATE_AFTER, **opts)["records"]
    key = lambda row: (row["row_id"], row["prediction_cutoff_utc"])
    altered = {key(r): r for r in mutant}
    if not base or len(base) != len(altered) or {key(r) for r in base} != set(altered):
        raise ValueError("Perturbation changed the prediction cohort")
    before = after_changed = synthetic_time_count = 0
    for r in base:
        p = r["timing_provenance"]
        cutoff = pd.Timestamp(r["prediction_cutoff_utc"])
        kick = pd.Timestamp(p["fixture_kickoff_utc"])
        source = rows_by_id.loc[r["row_id"]]
        actual_availability = pd.Timestamp(source["result_available_at_utc"])
        support = bisect_right(timestamps, cutoff)
        if (kick != pd.Timestamp(source["fixture_kickoff_utc"])
                or (kick - cutoff).total_seconds() != LEAD_SECONDS
                or actual_availability != pd.Timestamp(r["result_available_at_utc"])
                or not kick < actual_availability
                or p["base_state_result_events"] != support
                or p["base_state_estimated_result_events"] != estimated[support]
                or p["base_state_max_result_availability_utc"] != (
                    timestamps[support-1].isoformat() if support else None)):
            raise ValueError("Forecast timing disagrees with independently indexed availability")
        synthetic_time_count += not p["target_availability_is_verified"]
        same = forecast_bits(r) == forecast_bits(altered[key(r)])
        if cutoff <= MUTATE_AFTER:
            before += 1
            if not same:
                raise ValueError("Future result perturbation changed an earlier forecast")
        else:
            after_changed += not same
    if not before or not after_changed:
        raise ValueError("Perturbation is not informative in both time periods")
    return {"forecasts": len(base), "estimated_target_availability": synthetic_time_count,
            "earlier_forecasts_unchanged": before, "later_forecasts_changed": after_changed,
            "audited_model_families": list(MODELS)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared", required=True, type=Path)
    parser.add_argument("--prepared-sha256", required=True)
    parser.add_argument("--anomalies", required=True, type=Path)
    parser.add_argument("--anomalies-sha256", required=True)
    parser.add_argument("--league", action="append", required=True,
                        help="Previously inspected country|competition")
    args = parser.parse_args()
    pairs = [tuple(x.split("|")) for x in args.league]
    if any(len(x) != 2 or not all(x) for x in pairs) or len(set(pairs)) != len(pairs):
        raise ValueError("Expected distinct country|competition pairs")
    verify(args.prepared, args.prepared_sha256)
    verify(args.anomalies, args.anomalies_sha256)
    inputs = pd.read_parquet(args.prepared, columns=COLS)
    anomalies = pd.read_parquet(args.anomalies,
        columns=["date_raw", "home", "away", "competition", "collision_class"])
    result = []
    for country, competition in pairs:
        sample = inputs.loc[(inputs["country"] == country) & (inputs["competition"] == competition)]
        if sample.empty:
            raise ValueError("Missing selected cohort")
        c, _ = prepare_certified_frame(sample, anomalies=anomalies)
        result.append({"country": country, "competition": competition, **audit_league(c)})
    print(json.dumps({"decision_lead_seconds": LEAD_SECONDS,
        "perturbation_boundary_utc": MUTATE_AFTER.isoformat(),
        "result_availability_policy": "ESTIMATED_NEXT_DAY_UTC_WITH_MIN_LAG",
        "scope": "HISTORICAL_TIMING_ENGINEERING_AUDIT_ONLY",
        "vendor_timestamp_verified": False, "predictive_certification": False,
        "promotion": "NOT_AUTHORIZED_NOT_EVALUATED", "leagues": result}, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
