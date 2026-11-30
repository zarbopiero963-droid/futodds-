"""CSV in-month collision classification (CERTAIN / PROBABLE / UNRESOLVED).

Original rows are never deleted. This module only classifies groups and
proposes an entity policy (MERGE, KEEP_SEPARATE, RETAIN_FLAG, FOLLOW_DTHA).
"""
from __future__ import annotations

import hashlib
import re
from collections import defaultdict
from typing import Any, Iterable, Mapping

LINEAGE_COLS = ("source_zip", "source_member", "source_row_num")
ANOMALOUS_SEASON_PHASE = frozenset(
    {
        "3. Liga: Promotion Group",
        "CONMEBOL Women's Nations",
        "Play-offs 1/2",
        "2025 Kenya - Tanzania - Uganda",
    }
)
UNUSUAL_SEASON_YEARS = frozenset({"2027", "2028"})
PLACEHOLDER_EXACT = frozenset({"TBC", "TBD", "TBA"})
PLACEHOLDER_RE = re.compile(
    r"^(TBC|TBD|TBA|To Be (Confirmed|Announced|Decided)|Winner .+|Loser .+)$",
    re.I,
)
CONFIDENCE_LEVELS = frozenset({"CERTAIN", "PROBABLE", "UNRESOLVED"})
ENTITY_POLICIES = frozenset({"MERGE", "KEEP_SEPARATE", "RETAIN_FLAG", "FOLLOW_DTHA"})


def is_placeholder_team(name: str | None) -> bool:
    if name is None:
        return False
    t = str(name).strip()
    if t.upper() in PLACEHOLDER_EXACT:
        return True
    return bool(PLACEHOLDER_RE.match(t))


def season_flag(value: str | None) -> str:
    if value in ANOMALOUS_SEASON_PHASE:
        return "COMPETITION_PHASE_LABEL"
    if value in UNUSUAL_SEASON_YEARS:
        return "UNUSUAL_SEASON_YEAR"
    return "CANONICAL_YEAR_LABEL"


def payload_fingerprint(row: Mapping[str, Any], columns: Iterable[str]) -> str:
    h = hashlib.sha256()
    for c in columns:
        if c in LINEAGE_COLS:
            continue
        v = row.get(c)
        h.update(("" if v is None else str(v)).encode("utf-8"))
        h.update(b"\x1f")
    return h.hexdigest()


def field_diffs(rows: list[Mapping[str, Any]], columns: Iterable[str]) -> list[str]:
    diffs: list[str] = []
    for c in columns:
        if c in LINEAGE_COLS:
            continue
        vals = {("" if r.get(c) is None else str(r.get(c))) for r in rows}
        if len(vals) > 1:
            diffs.append(c)
    return diffs


def classify_dtha_group(rows: list[Mapping[str, Any]], columns: Iterable[str]) -> dict[str, Any]:
    """Classify rows that share an in-month (date, time, home, away) key."""
    cols = list(columns)
    n = len(rows)
    fps = [payload_fingerprint(r, cols) for r in rows]
    diffs = field_diffs(rows, cols)
    odds_only = bool(diffs) and all(d.startswith("odds_") for d in diffs)
    odds_and_minor = bool(diffs) and all(
        d.startswith(("odds_", "prob_", "index_", "extra_", "match_")) for d in diffs
    )
    comps = {r.get("competition") or "" for r in rows}
    countries = {r.get("country") or "" for r in rows}
    scores = {(r.get("home_goals") or "", r.get("away_goals") or "", r.get("ht_score") or "") for r in rows}
    scores_nonempty = {s for s in scores if s[0] != "" or s[1] != ""}
    bfs = {str(r.get("id_betfair") or "") for r in rows}
    bfs_nonempty = {b for b in bfs if b}
    placeholder = any(is_placeholder_team(r.get("home")) or is_placeholder_team(r.get("away")) for r in rows)

    collision_class = "UNCLASSIFIED"
    confidence = "UNRESOLVED"
    entity_policy = "KEEP_SEPARATE"
    note = ""

    if len(set(fps)) == 1:
        collision_class, confidence, entity_policy = "EXACT_DUPLICATE", "CERTAIN", "MERGE"
        note = "All original payload fields are identical; only lineage differs."
    elif placeholder:
        collision_class, confidence, entity_policy = "PLACEHOLDER_OR_TBC", "UNRESOLVED", "KEEP_SEPARATE"
        note = "At least one side is a placeholder team. Not merged."
    elif len(comps) > 1 or len(countries) > 1:
        collision_class, confidence, entity_policy = "MULTI_LEG_OR_DIFFERENT_MATCH", "UNRESOLVED", "KEEP_SEPARATE"
        note = "Same identity key but different competition and/or country. Not merged."
    elif len(scores_nonempty) > 1:
        collision_class, confidence, entity_policy = "CONFLICTING_RESULTS", "UNRESOLVED", "KEEP_SEPARATE"
        note = "Same identity key but conflicting FT/HT scores. Not merged."
    elif odds_only or odds_and_minor:
        if len(bfs_nonempty) <= 1:
            collision_class = "ODDS_UPDATED_DUPLICATE"
            confidence = "CERTAIN" if odds_only and len(comps) == 1 else "PROBABLE"
            entity_policy = "MERGE"
            note = "Same teams, kickoff and competition; differing fields are odds or related pre-match features."
            if not odds_only:
                confidence = "PROBABLE"
        else:
            collision_class, confidence, entity_policy = (
                "ODDS_UPDATED_DUPLICATE_DIVERGENT_BETFAIR_ID",
                "PROBABLE",
                "MERGE",
            )
            note = "Odds/feature updates of the same identity key with more than one non-empty id_betfair."
    elif len(bfs_nonempty) > 1 and len(comps) == 1 and len(scores_nonempty) <= 1:
        collision_class, confidence, entity_policy = (
            "SAME_IDENTITY_DIVERGENT_BETFAIR_ID",
            "PROBABLE",
            "MERGE",
        )
        note = "Same identity and competition with different id_betfair values."
    else:
        collision_class, confidence, entity_policy = "UNRESOLVED_COLLISION", "UNRESOLVED", "KEEP_SEPARATE"
        note = f"Could not classify cleanly. Differing fields ({len(diffs)})."

    return {
        "n_rows": n,
        "n_distinct_payloads": len(set(fps)),
        "differing_fields": diffs,
        "n_differing_fields": len(diffs),
        "placeholder_team": placeholder,
        "collision_class": collision_class,
        "confidence": confidence,
        "entity_policy": entity_policy,
        "note": note,
        "rows_dropped": 0,
    }


def classify_idbf_group(rows: list[Mapping[str, Any]]) -> dict[str, Any]:
    dates = {r.get("date_raw") or r.get("date") for r in rows}
    homes = {r.get("home") for r in rows}
    aways = {r.get("away") for r in rows}
    dtha = {
        (
            r.get("date_raw") or r.get("date"),
            r.get("time_label") or r.get("time"),
            r.get("home"),
            r.get("away"),
        )
        for r in rows
    }
    placeholder = any(is_placeholder_team(r.get("home")) or is_placeholder_team(r.get("away")) for r in rows)
    if len(dtha) == 1:
        collision_class, confidence, policy = "SAME_DTHA_AND_ID_BETFAIR", "CERTAIN", "FOLLOW_DTHA"
        note = "id_betfair collision is the same (date, time, home, away) group."
    elif len(homes) == 1 and len(aways) == 1 and len(dates) == 1:
        collision_class, confidence, policy = "SAME_TEAMS_AND_DATE_TIME_VARIANT", "PROBABLE", "MERGE"
        note = "Same id_betfair, teams and date; time label or other fields may differ."
    elif len(homes) == 1 and len(aways) == 1:
        collision_class, confidence, policy = "SAME_TEAMS_DIVERGENT_KICKOFF", "UNRESOLVED", "KEEP_SEPARATE"
        note = "Same id_betfair and teams but different kickoff timestamps. Not merged."
    else:
        collision_class, confidence, policy = "ID_BETFAIR_REUSED_DIFFERENT_TEAMS", "UNRESOLVED", "KEEP_SEPARATE"
        note = "Same id_betfair attached to different team pairs. Not merged."
    if placeholder and confidence == "CERTAIN":
        confidence = "PROBABLE"
    return {
        "n_rows": len(rows),
        "n_distinct_dtha": len(dtha),
        "placeholder_team": placeholder,
        "collision_class": collision_class,
        "confidence": confidence,
        "entity_policy": policy,
        "note": note,
        "rows_dropped": 0,
    }


def assert_no_drops(records: Iterable[Mapping[str, Any]]) -> None:
    for rec in records:
        if rec.get("rows_dropped", 0) not in (0, None, False):
            raise AssertionError("reconciliation must never drop original rows")
        if rec.get("original_rows_retained") is False:
            raise AssertionError("original_rows_retained must remain true")
