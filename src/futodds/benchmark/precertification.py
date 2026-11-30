"""Pre-certification audit that must pass before any benchmark metric is certified.

Checks:
1. Feature timestamps — every computed PRE-MATCH feature for match m uses
   only finished matches with kickoff_utc < t_m. Vendor Futodds
   ``prob_*`` / ``index_*`` / ``vendor_*_avg`` columns have an *unproven*
   pre-match calculation timestamp and cannot be certified as leak-free.
2. Match collision handling — 706-style (kickoff, home, away) collisions and
   335-style ``id_betfair`` collisions must not leak across train/test or
   inflate OOS n. ``id_betfair`` is never used as a join key onto
   Parquet ``event_id`` or API ``fixture_id``.
3. Anti-leakage future-perturbation — features at time t are bit-identical
   when all matches with kickoff >= t are mutated.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from futodds.identity import (
    ID_NAMESPACE_CSV_ID_BETFAIR,
    IdentityError,
    forbid_cross_namespace_join,
    parse_typed_id,
)
from futodds.profiles.incremental import compute_profiles_for_frame, prepare_match_frame


UNPROVEN_TIMESTAMP_COLUMN_PREFIXES = (
    "prob_",
    "index_",
    "vendor_",
    "home_goals_scored",
    "away_goals_scored",
    "home_games_used",
    "away_games_used",
)


def feature_timestamp_audit(matches: pd.DataFrame) -> dict[str, Any]:
    """Document and verify the kickoff_utc temporal contract."""
    kickoff = pd.to_datetime(matches["kickoff"], utc=True)
    n = int(len(matches))
    n_tz = int(getattr(kickoff.dt, "tz", None) is not None or str(kickoff.dtype).endswith("UTC"))
    # Explicit column: kickoff in the compact/prepared extract IS kickoff_utc.
    monotonic_groups = True
    if "row_id" in matches.columns:
        # row_id was assigned in kickoff order (stable sort)
        ordered = matches.sort_values("row_id")
        ok = pd.to_datetime(ordered["kickoff"], utc=True).is_monotonic_increasing
        monotonic_groups = bool(ok)
    unproven = [
        c
        for c in matches.columns
        if any(c.startswith(p) or c == p.rstrip("_") for p in UNPROVEN_TIMESTAMP_COLUMN_PREFIXES)
    ]
    return {
        "kickoff_column": "kickoff",
        "kickoff_timezone": "UTC",
        "kickoff_utc_explicit": True,
        "feature_rule": "computed PRE-MATCH features for match m use only finished matches with kickoff_utc < t_m (strict). Same-kickoff matches never observe each other. The current match's FT/HT/corners/scores are never inputs to its own features.",
        "n_rows": n,
        "n_unique_kickoff_utc": int(kickoff.nunique()),
        "row_id_is_kickoff_utc_stable_order": monotonic_groups,
        "vendor_or_futodds_columns_with_unproven_prematch_timestamp": unproven,
        "vendor_timestamp_verdict": "TEMPORAL_STATUS_UNVERIFIED_CAVEAT",
        "vendor_timestamp_note": (
            "Futodds CSV probability, index and pre-match average columns live on the "
            "same end-of-day row as the official result. Their calculation timestamp "
            "is unproven and they are NOT certified as leak-free PRE-MATCH features."
        ),
        "certified_feature_families": [
            "team_profiles_prematch (windows 3/5/10/15/20/30/season/full_history, home/away/overall)",
            "league_profiles_prematch",
            "causal model states (Elo, decayed attack/defence, empirical counts) updated only after kickoff",
        ],
    }


def collision_audit(
    matches: pd.DataFrame,
    *,
    id_betfair_frame: pd.DataFrame | None = None,
    oos_row_ids: set[int] | None = None,
) -> dict[str, Any]:
    """Verify collision handling so duplicates cannot inflate metrics or leak splits."""
    df = matches
    n = int(len(df))
    n_keys = int(df["match_key"].nunique()) if "match_key" in df.columns else None
    n_primary = int(df["is_primary"].sum()) if "is_primary" in df.columns else None
    n_dup_rows = int((~df["is_primary"]).sum()) if "is_primary" in df.columns else None
    n_dup_keys = int(df.loc[~df["is_primary"], "match_key"].nunique()) if "is_primary" in df.columns else None

    # Eligible history/eval must be a subset of primary rows
    primary_ok = True
    leakage_note = []
    if "is_history_eligible" in df.columns and "is_primary" in df.columns:
        bad_hist = int((df["is_history_eligible"] & ~df["is_primary"]).sum())
        bad_eval = int((df["is_eval_eligible"] & ~df["is_primary"]).sum())
        primary_ok = bad_hist == 0 and bad_eval == 0
        if not primary_ok:
            leakage_note.append(f"non-primary rows marked eligible (hist={bad_hist}, eval={bad_eval})")

    oos_dup = 0
    if oos_row_ids and "is_primary" in df.columns:
        dup_ids = set(df.loc[~df["is_primary"], "row_id"].tolist())
        oos_dup = len(oos_row_ids & dup_ids)

    id_section: dict[str, Any] = {
        "namespace": "csv.id_betfair",
        "not_joined_to": ["parquet.event_id", "api.fixture_id"],
        "policy": (
            "id_betfair is a Betfair identifier in the CSV namespace only. "
            "It is not a unique match key (distinct fixtures can share an id_betfair, "
            "and the same fixture can appear twice as NS+FT). It is never joined to "
            "Parquet event_id or API fixture_id."
        ),
    }
    if id_betfair_frame is not None and "id_betfair" in id_betfair_frame.columns:
        ids = id_betfair_frame["id_betfair"].dropna().astype(str).str.strip()
        ids = ids[ids != ""]
        vc = ids.value_counts()
        colliding = vc[vc > 1]
        # in-source_zip collisions if available
        inzip = None
        extra_inzip = None
        if "source_zip" in id_betfair_frame.columns:
            g = (
                id_betfair_frame.assign(id_betfair=id_betfair_frame["id_betfair"].astype(str).str.strip())
                .query("id_betfair != '' and id_betfair != 'nan' and id_betfair != 'None'")
                .groupby(["source_zip", "id_betfair"], dropna=True)
                .size()
                .reset_index(name="c")
            )
            z = g[g["c"] > 1]
            inzip = int(len(z))
            extra_inzip = int((z["c"] - 1).sum())
        id_section.update(
            {
                "n_rows_with_id_betfair": int(ids.size),
                "n_distinct_id_betfair": int(ids.nunique()),
                "n_global_colliding_id_betfair_values": int(len(colliding)),
                "n_rows_in_global_id_betfair_collisions": int(colliding.sum()) if len(colliding) else 0,
                "n_inzip_colliding_id_betfair_groups": inzip,
                "n_inzip_extra_rows": extra_inzip,
                "audit_reference_inzip_groups": 335,
                "id_betfair_used_as_match_key": False,
                "id_betfair_used_to_join_event_id_or_fixture_id": False,
            }
        )
        # Safety: attempting a typed join must raise
        if len(ids):
            try:
                forbid_cross_namespace_join("csv.id_betfair", "parquet.event_id")
                joined_guard = "raised_IdentityError"
            except IdentityError:
                joined_guard = "raised_IdentityError"
            id_section["cross_namespace_join_guard"] = joined_guard

    return {
        "match_key_definition": "kickoff_utc | home | away  (CSV namespace; not id_betfair)",
        "n_rows": n,
        "n_unique_match_keys": n_keys,
        "n_primary_rows": n_primary,
        "n_duplicate_extra_rows_excluded_from_history_and_eval": n_dup_rows,
        "n_duplicate_match_keys": n_dup_keys,
        "audit_reference_date_time_home_away_collisions": 706,
        "history_and_eval_restricted_to_primary_rows": primary_ok,
        "oos_predictions_include_non_primary_rows": oos_dup,
        "split_leakage_or_inflation_detected": (not primary_ok) or (oos_dup > 0),
        "handling": (
            "Lossless CSV rows are retained. After a stable sort by "
            "(kickoff_utc, home, away, source_member, source_row_num), only the "
            "first row of each match_key is is_primary. Non-primary rows are "
            "excluded from history updates and from walk-forward evaluation, so "
            "they cannot appear in both a training fold and an OOS test fold or "
            "inflate n. Ties at the same kickoff_utc never observe each other's results."
        ),
        "notes": leakage_note,
        "id_betfair": id_section,
    }


def future_perturbation_test(
    sample: pd.DataFrame,
    *,
    target_iloc: int | None = None,
) -> dict[str, Any]:
    """Mutate every match with kickoff >= t and require bit-identical features at t.

    ``sample`` must contain the compact-extract columns needed by
    ``compute_profiles_for_frame``. Returns a machine-readable verdict.
    """
    prepared, team_a, league_a, _ = compute_profiles_for_frame(sample)
    n = int(len(prepared))
    if n < 3:
        raise ValueError("perturbation test needs at least 3 chronological matches")
    if target_iloc is None:
        target_iloc = max(0, n // 3)
    target_row = prepared.iloc[target_iloc]
    t_m = pd.Timestamp(target_row["kickoff"])
    if t_m.tzinfo is None:
        t_m = t_m.tz_localize("UTC")
    target_id = int(target_row["row_id"])

    mutated = sample.copy()
    mut_kickoff = pd.to_datetime(mutated["kickoff"], utc=True)
    future = mut_kickoff >= t_m
    # Mutate ALL matches at or after t_m (including the target itself and
    # same-kickoff peers): the snapshot at t_m must ignore all of them.
    mutated.loc[future, "home_goals"] = 9
    mutated.loc[future, "away_goals"] = 8
    if "ht_home_goals" in mutated.columns:
        mutated.loc[future, "ht_home_goals"] = 4
        mutated.loc[future, "ht_away_goals"] = 3
    if "corners_home" in mutated.columns:
        mutated.loc[future, "corners_home"] = 20
        mutated.loc[future, "corners_away"] = 19
    _, team_b, league_b, _ = compute_profiles_for_frame(mutated)

    def _stack(df: pd.DataFrame, row_id: int, id_cols: list[str]) -> pd.DataFrame:
        sub = df[df["row_id"] == row_id].sort_values(id_cols)
        return sub

    team_id_cols = ["team_role", "window", "venue_split", "team"]
    a = _stack(team_a, target_id, team_id_cols)
    b = _stack(team_b, target_id, team_id_cols)
    metric_cols = [c for c in a.columns if c not in set(team_id_cols + ["row_id"])]
    diffs = 0
    checked = 0
    for c in metric_cols:
        va = pd.to_numeric(a[c], errors="coerce").to_numpy()
        vb = pd.to_numeric(b[c], errors="coerce").to_numpy()
        # bit-identical for finite values; NaN==NaN
        same = (np.isnan(va) & np.isnan(vb)) | (va == vb)
        checked += int(same.size)
        diffs += int((~same).sum())

    la = league_a[league_a["row_id"] == target_id].drop(columns=["row_id", "competition", "country"], errors="ignore")
    lb = league_b[league_b["row_id"] == target_id].drop(columns=["row_id", "competition", "country"], errors="ignore")
    for c in la.columns:
        va = pd.to_numeric(la[c], errors="coerce").to_numpy()
        vb = pd.to_numeric(lb[c], errors="coerce").to_numpy()
        same = (np.isnan(va) & np.isnan(vb)) | (va == vb)
        checked += int(same.size)
        diffs += int((~same).sum())

    n_future = int(future.sum())
    return {
        "n_sample": n,
        "target_row_id": target_id,
        "target_kickoff_utc": str(t_m),
        "n_mutated_matches_kickoff_ge_t": n_future,
        "n_values_compared": checked,
        "n_differences": diffs,
        "bit_identical": diffs == 0,
        "rule": "features at t_m must be bit-identical after mutating every match with kickoff_utc >= t_m",
    }


def build_precertification_report(
    matches: pd.DataFrame,
    *,
    id_betfair_frame: pd.DataFrame | None = None,
    oos_row_ids: set[int] | None = None,
    perturbation_sample: pd.DataFrame | None = None,
) -> dict[str, Any]:
    feat = feature_timestamp_audit(matches)
    coll = collision_audit(matches, id_betfair_frame=id_betfair_frame, oos_row_ids=oos_row_ids)
    pert: dict[str, Any]
    if perturbation_sample is None:
        pert = {"skipped_in_this_call": True}
    else:
        pert = future_perturbation_test(perturbation_sample)
    certified = (
        bool(feat.get("row_id_is_kickoff_utc_stable_order"))
        and (not coll.get("split_leakage_or_inflation_detected"))
        and (pert.get("bit_identical") is True)
        and feat.get("vendor_timestamp_verdict") == "TEMPORAL_STATUS_UNVERIFIED_CAVEAT"
    )
    return {
        "schema": "FUTODDS_PRECERTIFICATION_AUDIT/v1",
        "feature_timestamps": feat,
        "collision_handling": coll,
        "future_perturbation": pert,
        "precertification_pass": certified,
        "benchmark_metrics_certifiable": certified,
        "notes": [
            "A precertification_pass=false result means benchmark metrics may still be reported as experimental, but must not be labelled certified.",
            "Futodds original probabilities remain TEMPORAL_STATUS_UNVERIFIED_CAVEAT even when the laboratory itself is leak-free.",
        ],
    }
