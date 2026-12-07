"""Duplicate / collision reconciliation for the certified V2 sample (GATE 4).

V1 picked the first row after a stable sort whenever
``(kickoff, home, away)`` collided. That is deterministic but can keep
the wrong row when scores or statuses disagree, and can drop a genuine
second match that shares a kickoff and team names but belongs to a
different ``(country, competition)`` (the 1,903-pair issue).

V2 classifies every ``(kickoff_utc, home, away)`` group as:

- ``IDENTICAL_DUPLICATE`` — same scores/status (odds may be copied)
- ``COMPLEMENTARY_RECORD`` — same identity and scores, richer/different
  odds or probabilities; one primary is kept (richest non-conflicting)
- ``CONFLICTING_COLLISION`` — disagreeing scores or mutually exclusive
  statuses; **all** members are excluded from certified history and eval
- ``UNRESOLVED`` — cannot be classified cleanly; **excluded**
- ``MULTI_LEG_OR_DIFFERENT_MATCH`` — different ``league_id`` (different
  country and/or competition) at the same kickoff/teams; kept **separate**
  under the canonical league key

All original rows are retained on the frame (``original_rows_retained``).
Exclusion applies only to ``is_history_eligible`` / ``is_certified_eval``.

When the PL-9 anomaly register is available, its
``CONFLICTING_RESULTS`` and ``UNRESOLVED_COLLISION`` groups are also
excluded (union with the local classifier).
"""

from __future__ import annotations

import json
import math
from collections import defaultdict
from typing import Any, Iterable, Mapping

import numpy as np
import pandas as pd

from futodds.identity.canonical_entities import (
    attach_canonical_ids,
    is_placeholder_team,
)
from futodds.profiles.incremental import is_history_eligible as _ft_history_eligible


IDENTITY_FIELDS = ("home_goals", "away_goals", "ht_home_goals", "ht_away_goals", "status")
ODDS_PROB_FIELDS = (
    "odds_ft_home",
    "odds_ft_draw",
    "odds_ft_away",
    "odds_over_25",
    "odds_under_25",
    "odds_btts_yes",
    "odds_btts_no",
    "odds_over_05_ht",
    "odds_under_05_ht",
    "prob_home_win",
    "prob_draw",
    "prob_away_win",
    "prob_over_25",
    "prob_under_25",
    "prob_btts_yes",
    "prob_btts_no",
    "prob_over_05_ht",
)
ANOMALY_EXCLUDE_CLASSES = frozenset({"CONFLICTING_RESULTS", "UNRESOLVED_COLLISION"})


def _num_eq(a: Any, b: Any, tol: float = 1e-12) -> bool:
    if a is None or b is None or (isinstance(a, float) and math.isnan(a)) or (isinstance(b, float) and math.isnan(b)):
        return (a is None or (isinstance(a, float) and math.isnan(a))) and (
            b is None or (isinstance(b, float) and math.isnan(b))
        )
    try:
        fa, fb = float(a), float(b)
        if math.isnan(fa) and math.isnan(fb):
            return True
        return abs(fa - fb) <= tol
    except (TypeError, ValueError):
        return str(a) == str(b)


def _richness(row: Mapping[str, Any]) -> tuple[int, int, int]:
    """Prefer the row with the most finite odds/probs, then earlier source_row_num."""
    n = 0
    for col in ODDS_PROB_FIELDS:
        v = row.get(col)
        try:
            if v is not None and math.isfinite(float(v)):
                n += 1
        except (TypeError, ValueError):
            continue
    # smaller source_row_num wins ties (stable, documented)
    try:
        rnum = int(row.get("source_row_num") or 0)
    except (TypeError, ValueError):
        rnum = 0
    try:
        rid = int(row.get("row_id") if row.get("row_id") is not None else 0)
    except (TypeError, ValueError):
        rid = 0
    return (n, -rnum, -rid)


def _identity_payload(row: Mapping[str, Any]) -> tuple[Any, ...]:
    def _norm(col: str) -> Any:
        v = row.get(col)
        if v is None or (isinstance(v, float) and math.isnan(v)) or pd.isna(v):
            return None
        if col == "status":
            return str(v)
        try:
            return int(v)
        except (TypeError, ValueError):
            return v

    return tuple(_norm(c) for c in IDENTITY_FIELDS)


def classify_duplicate_group(rows: list[Mapping[str, Any]]) -> dict[str, Any]:
    """Classify a group that shares (kickoff, home, away)."""
    if len(rows) <= 1:
        return {
            "class": "SINGLETON",
            "exclude_from_certified": False,
            "keep_separate": False,
            "n_rows": len(rows),
        }
    league_ids = {str(r.get("league_id") or make_missing(r)) for r in rows}
    countries = {str(r.get("country") or "") for r in rows}
    competitions = {str(r.get("competition") or "") for r in rows}
    if len(league_ids) > 1 or (len(countries) > 1 or len(competitions) > 1):
        return {
            "class": "MULTI_LEG_OR_DIFFERENT_MATCH",
            "exclude_from_certified": False,
            "keep_separate": True,
            "n_rows": len(rows),
            "n_league_ids": len(league_ids),
        }
    payloads = [_identity_payload(r) for r in rows]
    unique_payloads = set(payloads)
    if len(unique_payloads) == 1:
        # Same scores/status. Odds may still differ.
        odds_differ = False
        first = rows[0]
        for r in rows[1:]:
            for col in ODDS_PROB_FIELDS:
                if not _num_eq(first.get(col), r.get(col)):
                    odds_differ = True
                    break
            if odds_differ:
                break
        return {
            "class": "COMPLEMENTARY_RECORD" if odds_differ else "IDENTICAL_DUPLICATE",
            "exclude_from_certified": False,
            "keep_separate": False,
            "n_rows": len(rows),
        }
    # Conflicting identity payloads. If one is incomplete (NS vs FT) and
    # scores of the unfinished row are missing, treat as complementary
    # (odds/status update) only when the unfinished row has no opposing score.
    statuses = {str(r.get("status") or "") for r in rows}
    finished = [r for r in rows if str(r.get("status") or "") == "FT" and _has_goals(r)]
    unfinished = [r for r in rows if r not in finished]
    if len(finished) == 1 and unfinished and all(not _has_goals(r) or str(r.get("status")) != "FT" for r in unfinished):
        # One finished score, other rows are pre-match / postponed copies.
        return {
            "class": "COMPLEMENTARY_RECORD",
            "exclude_from_certified": False,
            "keep_separate": False,
            "n_rows": len(rows),
            "note": "single_ft_plus_unfinished_copies",
        }
    finished_payloads = {_identity_payload(r) for r in finished}
    if len(finished) >= 2 and len(finished_payloads) > 1:
        return {
            "class": "CONFLICTING_COLLISION",
            "exclude_from_certified": True,
            "keep_separate": False,
            "n_rows": len(rows),
            "n_distinct_finished_payloads": len(finished_payloads),
        }
    if len(finished) >= 2 and len(finished_payloads) == 1:
        return {
            "class": "COMPLEMENTARY_RECORD",
            "exclude_from_certified": False,
            "keep_separate": False,
            "n_rows": len(rows),
        }
    return {
        "class": "UNRESOLVED",
        "exclude_from_certified": True,
        "keep_separate": False,
        "n_rows": len(rows),
        "statuses": sorted(statuses),
    }


def _has_goals(row: Mapping[str, Any]) -> bool:
    hg, ag = row.get("home_goals"), row.get("away_goals")
    try:
        return hg is not None and ag is not None and math.isfinite(float(hg)) and math.isfinite(float(ag))
    except (TypeError, ValueError):
        return False


def make_missing(row: Mapping[str, Any]) -> str:
    return f"MISSING|{row.get('country')}|{row.get('competition')}"


def _group_key(row: Mapping[str, Any]) -> tuple[Any, str, str]:
    kick = row["kickoff"]
    if hasattr(kick, "value"):
        kick = pd.Timestamp(kick).tz_convert("UTC") if pd.Timestamp(kick).tzinfo else pd.Timestamp(kick).tz_localize("UTC")
        kick = kick.value
    return kick, str(row.get("home") or ""), str(row.get("away") or "")


def _entity_key(row: Mapping[str, Any]) -> tuple[Any, str, str, str]:
    k = _group_key(row)
    return (*k, str(row.get("league_id") or ""))


def _anomaly_exclusion_keys(anomalies: pd.DataFrame) -> set[tuple[str, str, str, str]]:
    """Return (iso_kickoff_or_date, home, away, competition) keys to exclude."""
    out: set[tuple[str, str, str, str]] = set()
    if anomalies is None or len(anomalies) == 0:
        return out
    cls_col = "collision_class" if "collision_class" in anomalies.columns else None
    if cls_col is None:
        return out
    for rec in anomalies.itertuples(index=False):
        cls = str(getattr(rec, cls_col, "") or "")
        if cls not in ANOMALY_EXCLUDE_CLASSES:
            continue
        date_raw = str(getattr(rec, "date_raw", "") or "")
        home = str(getattr(rec, "home", "") or "")
        away = str(getattr(rec, "away", "") or "")
        competition = str(getattr(rec, "competition", "") or "")
        # competition may be a comma-joined list
        for comp in [c.strip() for c in competition.split(",") if c.strip()] or [competition]:
            out.add((date_raw, home, away, comp))
            # also date-only (first 10 chars) fallback
            out.add((date_raw[:10], home, away, comp))
        out.add((date_raw, home, away, ""))
    return out


def prepare_certified_frame(
    df: pd.DataFrame,
    *,
    anomalies: pd.DataFrame | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Attach canonical IDs, classify duplicates, flag certified rows.

    Original rows are never dropped. History/eval flags are computed on
    the flagged frame.
    """
    out = df.copy()
    out["kickoff"] = pd.to_datetime(out["kickoff"], utc=True)
    if "is_tbc" in out.columns:
        out["is_tbc"] = out["is_tbc"].fillna(False).astype(bool)
    else:
        out["is_tbc"] = False
    out["home_key"] = out["home"].astype(str)
    out["away_key"] = out["away"].astype(str)

    # Canonical IDs first (league_id needed for keep-separate).
    league_ids: list[str] = []
    team_h: list[str] = []
    team_a: list[str] = []
    identity_columns = {"kickoff", "kickoff_utc", "home", "away", "country", "competition",
                        "is_tbc", "source_member", "source_row_num"}
    # Only materialize fields read by row-level logic. The original, wide
    # frame stays intact on the output; hundreds of raw columns otherwise
    # get copied into several whole-frame lists of Python dictionaries.
    def records(fields):
        return out.loc[:, out.columns.isin(fields)].to_dict("records")

    for raw in records(identity_columns):
        row = attach_canonical_ids(raw)
        league_ids.append(row["league_id"])
        team_h.append(row["team_id_home"])
        team_a.append(row["team_id_away"])
    out["league_id"] = league_ids
    out["team_id_home"] = team_h
    out["team_id_away"] = team_a
    grouping = {"kickoff", "home", "away", "country", "competition", "league_id"}
    recs = records(grouping | set(IDENTITY_FIELDS) | set(ODDS_PROB_FIELDS))

    groups: dict[tuple[Any, str, str], list[int]] = defaultdict(list)
    for i, r in enumerate(recs):
        groups[_group_key(r)].append(i)

    class_labels = [""] * len(recs)
    exclude = np.zeros(len(recs), dtype=bool)
    keep_separate = np.zeros(len(recs), dtype=bool)
    counts: dict[str, int] = defaultdict(int)
    excluded_groups: dict[str, int] = defaultdict(int)
    excluded_rows: dict[str, int] = defaultdict(int)

    for _key, idxs in groups.items():
        grp = [recs[i] for i in idxs]
        info = classify_duplicate_group(grp)
        cls = str(info["class"])
        counts[cls] += 1
        for i in idxs:
            class_labels[i] = cls
            if info.get("keep_separate"):
                keep_separate[i] = True
            if info.get("exclude_from_certified"):
                exclude[i] = True
        if info.get("exclude_from_certified"):
            excluded_groups[cls] += 1
            excluded_rows[cls] += len(idxs)

    # PL-9 anomaly union
    anomaly_excluded_rows = 0
    if anomalies is not None and len(anomalies) > 0:
        keys = _anomaly_exclusion_keys(anomalies)
        for i, r in enumerate(recs):
            kick = pd.Timestamp(r["kickoff"])
            if kick.tzinfo is None:
                kick = kick.tz_localize("UTC")
            else:
                kick = kick.tz_convert("UTC")
            iso = kick.isoformat()
            date = kick.strftime("%Y-%m-%d")
            home, away = str(r.get("home") or ""), str(r.get("away") or "")
            comp = str(r.get("competition") or "")
            candidates = {
                (iso, home, away, comp),
                (date, home, away, comp),
                (iso, home, away, ""),
                (date, home, away, ""),
            }
            # date_raw in the register uses +00:00
            iso_z = kick.strftime("%Y-%m-%dT%H:%M:%S%z")
            if iso_z.endswith("0000"):
                iso_colon = kick.strftime("%Y-%m-%dT%H:%M:%S+00:00")
                candidates.add((iso_colon, home, away, comp))
                candidates.add((iso_colon, home, away, ""))
            if candidates & keys:
                if not exclude[i]:
                    anomaly_excluded_rows += 1
                exclude[i] = True
                if not class_labels[i] or class_labels[i] in {"SINGLETON", "IDENTICAL_DUPLICATE", "COMPLEMENTARY_RECORD"}:
                    class_labels[i] = "ANOMALY_" + (
                        "UNRESOLVED_OR_CONFLICTING"
                    )

    out["duplicate_class"] = class_labels
    out["keep_separate_entity"] = keep_separate
    out["excluded_unresolved_or_conflict"] = exclude

    del recs, groups

    # Primary selection: for keep-separate groups, primary is first of each
    # (kickoff, home, away, league_id). Otherwise first/richest of the group.
    out = out.sort_values(
        ["kickoff", "home_key", "away_key", "league_id", "source_member", "source_row_num"]
        if "source_member" in out.columns
        else ["kickoff", "home_key", "away_key", "league_id"],
        kind="mergesort",
    ).reset_index(drop=True)
    # Recompute richness-based primary for merged groups.
    recs = records(grouping | set(ODDS_PROB_FIELDS) | {
        "keep_separate_entity", "source_row_num", "row_id"
    })
    is_primary = np.zeros(len(recs), dtype=bool)
    groups2: dict[tuple, list[int]] = defaultdict(list)
    for i, r in enumerate(recs):
        if r.get("keep_separate_entity"):
            groups2[_entity_key(r)].append(i)
        else:
            groups2[_group_key(r)].append(i)
    for idxs in groups2.values():
        # pick richest row among non-excluded if any, else richest
        candidates = [i for i in idxs if not bool(out.loc[i, "excluded_unresolved_or_conflict"])] or list(idxs)
        best = max(candidates, key=lambda i: _richness(recs[i]))
        is_primary[best] = True
    out["is_certified_primary"] = is_primary
    out["is_duplicate_row"] = ~out["is_certified_primary"]
    # Back-compat alias used by V1 helpers
    out["is_primary"] = out["is_certified_primary"]
    if "row_id" not in out.columns or out["row_id"].isna().any():
        out["row_id"] = np.arange(len(out), dtype=np.int64)

    del recs, groups2

    # History / eval eligibility
    hist = []
    reasons = []
    for rec in records({
        "is_primary", "is_tbc", "status", "home_goals", "away_goals",
        "home", "away", "excluded_unresolved_or_conflict", "duplicate_class",
        "is_certified_primary",
    }):
        reason = None
        if rec.get("excluded_unresolved_or_conflict"):
            ok = False
            reason = f"excluded:{rec.get('duplicate_class')}"
        elif not rec.get("is_certified_primary"):
            ok = False
            reason = "non_primary_duplicate"
        else:
            ok = _ft_history_eligible(rec)
            if not ok:
                if rec.get("is_tbc") or is_placeholder_team(rec.get("home")) or is_placeholder_team(rec.get("away")):
                    reason = "placeholder_or_tbc"
                elif str(rec.get("status") or "") != "FT":
                    reason = f"status:{rec.get('status')}"
                else:
                    reason = "missing_or_invalid_goals"
        hist.append(bool(ok))
        reasons.append(reason)
    out["is_history_eligible"] = hist
    out["is_eval_eligible"] = hist
    out["exclusion_reason"] = reasons
    # Certified eval is history-eligible (primary FT, non-conflict).
    out["is_certified_eval"] = out["is_history_eligible"]

    # Remap V1-style keys used by LabState to canonical IDs.
    out["home_key"] = out["team_id_home"]
    out["away_key"] = out["team_id_away"]
    # Keep raw names
    n = int(len(out))
    n_excl = int(out["excluded_unresolved_or_conflict"].sum())
    n_cert = int(out["is_certified_eval"].sum())
    report = {
        "schema": "FUTODDS_CERTIFIED_SAMPLE/v2",
        "timezone": "Europe/Rome (CET, UTC+1) for reporting; kickoff timestamps stored in UTC",
        "original_rows_retained": n,
        "rows_deleted": 0,
        "groups_by_class": {k: int(v) for k, v in sorted(counts.items())},
        "excluded_groups_by_class": {k: int(v) for k, v in sorted(excluded_groups.items())},
        "excluded_rows_by_local_class": {k: int(v) for k, v in sorted(excluded_rows.items())},
        "rows_excluded_unresolved_or_conflict": n_excl,
        "additional_rows_excluded_via_pl9_anomaly_union": int(anomaly_excluded_rows),
        "certified_primary_rows": int(out["is_certified_primary"].sum()),
        "certified_history_and_eval_rows": n_cert,
        "notes": [
            "All original warehouse / compact rows are retained on this frame.",
            "CONFLICTING_COLLISION and UNRESOLVED groups are excluded from certified history and evaluation.",
            "IDENTICAL_DUPLICATE and COMPLEMENTARY_RECORD groups contribute a single richest primary row.",
            "MULTI_LEG_OR_DIFFERENT_MATCH groups are kept as separate entities keyed by league_id=(country, competition).",
            "Placeholder/TBC sides are never history-eligible and have unique per-appearance team_id values.",
        ],
    }
    return out, report
