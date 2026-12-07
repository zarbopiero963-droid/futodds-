#!/usr/bin/env python3
"""Replay the four preregistered exploratory cohorts; emit aggregates only."""
import argparse
from collections import defaultdict
from io import StringIO
import json
from math import fsum, isclose, log
from pathlib import Path

import pandas as pd

from run_prematch_csv_expansion import COLS, N_BOOT, SEED, league_report, verify

COHORTS = (("Spain", "La Liga"), ("Germany", "Bundesliga"),
           ("France", "Ligue 1"), ("Brazil", "Serie A"))


def audit(rows, anomalies):
    if rows["row_id"].isna().any() or rows["row_id"].duplicated().any():
        raise ValueError("Nonunique source fixture identities")
    cells, recomputed, matched_combinations, unique = [], 0, 0, set()
    for country, league in COHORTS:
        with StringIO() as records:
            result = league_report(rows, anomalies, country, league,
                                   record_stream=records, decision_lead_seconds=60)
            records.seek(0)
            by_market = defaultdict(list)
            for line in records:
                z = json.loads(line)
                by_market[z["market"]].append((z["row_id"], z["result_index"],
                    {**z["single_models"], **z["engines_and_ensembles"]}))
        for market, details in sorted(result["markets"].items()):
            evidence = details["paired_all_candidates"]
            required = set(evidence["per_candidate"])
            sample = [(rid, y, pred) for rid, y, pred in by_market[market] if required.issubset(pred)]
            if (len(sample) != evidence["matched_n"]
                    or len({rid for rid, _, _ in sample}) != len(sample)):
                raise ValueError("Paired cohort count or uniqueness mismatch")
            matched_combinations += len(sample)
            unique.update((country, league, rid) for rid, _, _ in sample)
            for model, stats in evidence["scores"].items():
                nll = fsum(-log(max(1e-15, pred[model][y])) for _, y, pred in sample)/len(sample)
                brier = fsum(fsum((v - (j == y))**2 for j, v in enumerate(pred[model]))
                            for _, y, pred in sample)/len(sample)
                if (not isclose(stats["log_loss"], nll, rel_tol=0, abs_tol=1e-12)
                        or not isclose(stats["brier"], brier, rel_tol=0, abs_tol=1e-12)):
                    raise ValueError("Independent score recomputation disagreed")
                recomputed += 2
            cells.append({"country": country, "league": league, "market": market, **evidence})
        if not result["markets"]:
            cells.append({"country": country, "league": league, "market": None,
                          "status": result.get("status", "NO_RECORDS"), "matched_n": 0})
    return {"stage": "EXPLORATORY_PILOT_NOT_CERTIFIED", "predeclared_issue_comment": 7446970120,
            "decision_lead_seconds": 60, "availability": "ESTIMATED_NEXT_DAY_UTC_WITH_MIN_LAG",
            "vendor": "NOT_RUN_TIMESTAMPS_NOT_VERIFIED",
            "bootstrap_draws": N_BOOT, "bootstrap_seed": SEED,
            "matched_match_market_rows": matched_combinations, "unique_matched_fixtures": len(unique),
            "independent_metric_recalculations": recomputed, "cells": cells}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared", required=True, type=Path)
    parser.add_argument("--prepared-sha256", required=True)
    parser.add_argument("--anomalies", required=True, type=Path)
    parser.add_argument("--anomalies-sha256", required=True)
    opts = parser.parse_args()
    verify(opts.prepared, opts.prepared_sha256)
    verify(opts.anomalies, opts.anomalies_sha256)
    rows = pd.read_parquet(opts.prepared, columns=COLS)
    anomalies = pd.read_parquet(opts.anomalies,
        columns=["date_raw", "home", "away", "competition", "collision_class"])
    print(json.dumps(audit(rows, anomalies), sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
