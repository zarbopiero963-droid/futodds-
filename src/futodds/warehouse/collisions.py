"""Deduplication taxonomy for FEATURE_STORE / MATCH_REGISTRY rows.

Gate 4 (scientific review t431u): never blindly pick the first row of a
colliding group when the records disagree. Four classes are distinguished:

- ``SINGLETON`` — one row for the entity key; certified as-is.
- ``IDENTICAL`` — every compared field is equal; a true duplicate. The first
  row after a stable sort may be kept as the certified representative.
- ``COMPLEMENTARY`` — no field has two disagreeing non-null values, but the
  rows fill different columns (for example one has odds, the other has a
  score already agreed). The certified representative is a *coalesced*
  row, not an arbitrary first row.
- ``CONFLICTING`` — at least one identity or result field has two distinct
  non-null values (for example different ``home_goals``). No row is a
  certified primary. All original rows are preserved on the lossless
  frame and the entity is excluded from certified benchmarks.
- ``UNRESOLVED`` — the group cannot be classified (missing key, mixed
  types that cannot be compared safely). Treated like CONFLICTING for
  certification: excluded, originals preserved.

The entity key is ``match_entity_id`` when present, otherwise
``kickoff_utc|home|away``. ``id_betfair`` is never used as a key.
"""
from __future__ import annotations

from typing import Any, Iterable

import pandas as pd

from futodds.identity import IdentityError


COLLISION_SINGLETON = "SINGLETON"
COLLISION_IDENTICAL = "IDENTICAL"
COLLISION_COMPLEMENTARY = "COMPLEMENTARY"
COLLISION_CONFLICTING = "CONFLICTING"
COLLISION_UNRESOLVED = "UNRESOLVED"
COLLISION_CLASSES = frozenset(
    {
        COLLISION_SINGLETON,
        COLLISION_IDENTICAL,
        COLLISION_COMPLEMENTARY,
        COLLISION_CONFLICTING,
        COLLISION_UNRESOLVED,
    }
)

# Identity / result fields that, if they disagree (two non-null values),
# make the group CONFLICTING. Odds / vendor probabilities are allowed to
# differ without creating a conflict (they are treated as complementary
# updates), unless the caller extends this tuple.
DEFAULT_CONFLICT_FIELDS: tuple[str, ...] = (
    "home",
    "away",
    "kickoff_utc",
    "date_raw",
    "country",
    "competition",
    "status",
    "home_goals",
    "away_goals",
    "ht_score",
    "corners_home",
    "corners_away",
    "yellow_cards_home",
    "yellow_cards_away",
    "red_cards_home",
    "red_cards_away",
)

_EXCLUDED_FROM_EQUALITY = frozenset(
    {
        "source_zip",
        "source_member",
        "source_row_num",
        "source_file_date",
        "source_month",
        "csv_row_id",
        "is_primary",
        "collision_class",
        "collision_group_size",
        "is_certified_primary",
        "certified_exclusion_reason",
        "id_betfair",  # distinct namespace; not a conflict key
    }
)


def _norm_value(value: Any) -> Any:
    if value is None:
        return None
    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass
    if isinstance(value, str):
        text = value.strip()
        return text if text != "" else None
    if isinstance(value, pd.Timestamp):
        ts = value
        if ts.tzinfo is None:
            ts = ts.tz_localize("UTC")
        else:
            ts = ts.tz_convert("UTC")
        return ts.isoformat()
    return value


def _unique_non_null(series: pd.Series) -> list[Any]:
    seen: list[Any] = []
    for value in series.tolist():
        norm = _norm_value(value)
        if norm is None:
            continue
        if norm not in seen:
            seen.append(norm)
    return seen


def classify_group(
    group: pd.DataFrame,
    *,
    conflict_fields: Iterable[str] = DEFAULT_CONFLICT_FIELDS,
) -> str:
    """Classify one entity group. Never inspects ``id_betfair`` as a key."""
    if "id_betfair" in group.columns and set(group.columns) == {"id_betfair"}:
        raise IdentityError("cannot classify a collision group keyed only on id_betfair")
    if len(group) == 1:
        return COLLISION_SINGLETON
    if len(group) == 0:
        return COLLISION_UNRESOLVED

    conflict_set = [c for c in conflict_fields if c in group.columns]
    for col in conflict_set:
        if len(_unique_non_null(group[col])) > 1:
            return COLLISION_CONFLICTING

    # No identity/result conflicts. Identical vs complementary depends on
    # whether any other compared column differs or merely fills nulls.
    compare_cols = [
        c
        for c in group.columns
        if c not in _EXCLUDED_FROM_EQUALITY
    ]
    any_difference = False
    any_null_fill = False
    for col in compare_cols:
        non_null = _unique_non_null(group[col])
        if len(non_null) > 1:
            any_difference = True
        elif len(non_null) == 1:
            nulls = group[col].map(lambda v: _norm_value(v) is None)
            if bool(nulls.any()) and not bool(nulls.all()):
                any_null_fill = True
    if not any_difference and not any_null_fill:
        return COLLISION_IDENTICAL
    if not any_difference and any_null_fill:
        return COLLISION_COMPLEMENTARY
    # Differing non-conflict fields (e.g. odds): complementary updates.
    return COLLISION_COMPLEMENTARY


def entity_key(frame: pd.DataFrame) -> pd.Series:
    """Stable entity key: match_entity_id, else kickoff_utc|home|away."""
    if "id_betfair" in frame.columns and list(frame.columns) == ["id_betfair"]:
        raise IdentityError("id_betfair cannot be the collision entity key")
    if "match_entity_id" in frame.columns and frame["match_entity_id"].notna().any():
        key = frame["match_entity_id"].astype(str)
        missing = frame["match_entity_id"].map(lambda v: v is None or (isinstance(v, float) and pd.isna(v)) or str(v) == "")
        if bool(missing.any()) and {"kickoff_utc", "home", "away"}.issubset(frame.columns):
            fallback = (
                pd.to_datetime(frame["kickoff_utc"], utc=True).astype("int64").astype(str)
                + "|"
                + frame["home"].astype(str)
                + "|"
                + frame["away"].astype(str)
            )
            key = key.where(~missing, fallback)
        return key
    if not {"kickoff_utc", "home", "away"}.issubset(frame.columns):
        raise KeyError("need match_entity_id or kickoff_utc|home|away to classify collisions")
    return (
        pd.to_datetime(frame["kickoff_utc"], utc=True).astype("int64").astype(str)
        + "|"
        + frame["home"].astype(str)
        + "|"
        + frame["away"].astype(str)
    )


def annotate_collisions(
    frame: pd.DataFrame,
    *,
    conflict_fields: Iterable[str] = DEFAULT_CONFLICT_FIELDS,
) -> pd.DataFrame:
    """Add ``collision_class``, ``collision_group_size``, certified flags.

    All original rows are preserved. Singleton keys are classified
    vectorially; only multi-row groups enter the Python classifier.
    """
    out = frame.copy().reset_index(drop=True)
    if out.empty:
        out["collision_class"] = pd.Series(dtype="object")
        out["collision_group_size"] = pd.Series(dtype="int64")
        out["is_certified_primary"] = pd.Series(dtype="bool")
        out["certified_exclusion_reason"] = pd.Series(dtype="object")
        return out

    keys = entity_key(out)
    out["_entity_key"] = keys
    sizes = keys.map(keys.value_counts())
    out["collision_class"] = COLLISION_UNRESOLVED
    out["collision_group_size"] = sizes.astype("int64")
    out["is_certified_primary"] = False
    out["certified_exclusion_reason"] = ""

    single = sizes.eq(1)
    out.loc[single, "collision_class"] = COLLISION_SINGLETON
    out.loc[single, "is_certified_primary"] = True

    if bool((~single).any()):
        dup = out.loc[~single]
        for _, sub in dup.groupby("_entity_key", sort=False):
            idx = sub.index
            klass = classify_group(sub, conflict_fields=conflict_fields)
            out.loc[idx, "collision_class"] = klass
            if klass in {COLLISION_SINGLETON, COLLISION_IDENTICAL}:
                out.loc[idx[0], "is_certified_primary"] = True
            elif klass == COLLISION_COMPLEMENTARY:
                out.loc[idx, "certified_exclusion_reason"] = (
                    "COMPLEMENTARY group awaits coalescing; first row is not auto-certified"
                )
            else:
                out.loc[idx, "certified_exclusion_reason"] = (
                    f"{klass} collision: excluded from certified benchmarks; "
                    "original rows preserved"
                )
    return out.drop(columns=["_entity_key"])


def _coalesce_row(sub: pd.DataFrame) -> pd.Series:
    merged: dict[str, Any] = {}
    for col in sub.columns:
        if col in {"is_certified_primary", "certified_exclusion_reason"}:
            continue
        non_null = [v for v in sub[col].tolist() if _norm_value(v) is not None]
        merged[col] = non_null[0] if non_null else sub[col].iloc[0]
    merged["is_certified_primary"] = True
    merged["certified_exclusion_reason"] = "COALESCED_REPRESENTATIVE"
    merged["collision_class"] = COLLISION_COMPLEMENTARY
    merged["collision_group_size"] = int(len(sub))
    return pd.Series(merged)


def coalesce_complementary(
    frame: pd.DataFrame,
    *,
    conflict_fields: Iterable[str] = DEFAULT_CONFLICT_FIELDS,
) -> pd.DataFrame:
    """Return the original rows plus a coalesced certified representative.

    Complementary members stay in the frame with ``is_certified_primary=False``
    so no original information is lost. CONFLICTING groups are never coalesced.
    """
    annotated = (
        frame
        if "collision_class" in frame.columns
        else annotate_collisions(frame, conflict_fields=conflict_fields)
    )
    work = annotated.copy().reset_index(drop=True)
    work["_entity_key"] = entity_key(work)
    extras: list[pd.Series] = []
    for _, sub in work.groupby("_entity_key", sort=False):
        if sub["collision_class"].iloc[0] != COLLISION_COMPLEMENTARY:
            continue
        if classify_group(sub, conflict_fields=conflict_fields) != COLLISION_COMPLEMENTARY:
            continue
        extras.append(_coalesce_row(sub))
    if not extras:
        return work.drop(columns=["_entity_key"])
    extra = pd.DataFrame(extras)
    combined = pd.concat([work, extra], ignore_index=True)
    return combined.drop(columns=["_entity_key"], errors="ignore")


def certified_extract(
    frame: pd.DataFrame,
    *,
    conflict_fields: Iterable[str] = DEFAULT_CONFLICT_FIELDS,
    exclude_unresolved_collisions: bool = True,
) -> pd.DataFrame:
    """Certified benchmark view: no silent first-row wins on conflicts.

    - SINGLETON / IDENTICAL: first stable row.
    - COMPLEMENTARY: one coalesced row (not an arbitrary original row).
    - CONFLICTING / UNRESOLVED: excluded when ``exclude_unresolved_collisions``
      is True (the default). Originals remain in the warehouse and in the
      annotated (non-certified) frame.
    """
    annotated = annotate_collisions(frame, conflict_fields=conflict_fields)
    if annotated.empty:
        return annotated
    work = annotated.copy()
    work["_entity_key"] = entity_key(work)
    singles = work[work["collision_class"].eq(COLLISION_SINGLETON)]
    parts: list[pd.DataFrame] = [singles] if not singles.empty else []
    multi = work[work["collision_class"].ne(COLLISION_SINGLETON)]
    if len(multi):
        for _, sub in multi.groupby("_entity_key", sort=False):
            klass = sub["collision_class"].iloc[0]
            if klass in {COLLISION_SINGLETON, COLLISION_IDENTICAL}:
                parts.append(sub.iloc[[0]].copy())
            elif klass == COLLISION_COMPLEMENTARY:
                parts.append(_coalesce_row(sub).to_frame().T)
            elif klass in {COLLISION_CONFLICTING, COLLISION_UNRESOLVED}:
                if not exclude_unresolved_collisions:
                    parts.append(sub.copy())
            else:
                if not exclude_unresolved_collisions:
                    parts.append(sub.copy())
    if not parts:
        empty = annotated.iloc[0:0].copy()
        return empty.drop(columns=["_entity_key"], errors="ignore")
    out = pd.concat(parts, ignore_index=True)
    return out.drop(columns=["_entity_key"], errors="ignore")


def certified_row_mask(frame: pd.DataFrame) -> pd.Series:
    """True for rows allowed into a certified benchmark extract."""
    if "is_certified_primary" not in frame.columns:
        raise KeyError("call annotate_collisions / coalesce_complementary first")
    reason = frame.get(
        "certified_exclusion_reason", pd.Series([""] * len(frame), index=frame.index)
    )
    return frame["is_certified_primary"].astype(bool) | reason.eq("COALESCED_REPRESENTATIVE")


__all__ = [
    "COLLISION_CLASSES",
    "COLLISION_COMPLEMENTARY",
    "COLLISION_CONFLICTING",
    "COLLISION_IDENTICAL",
    "COLLISION_SINGLETON",
    "COLLISION_UNRESOLVED",
    "DEFAULT_CONFLICT_FIELDS",
    "annotate_collisions",
    "certified_extract",
    "certified_row_mask",
    "classify_group",
    "coalesce_complementary",
    "entity_key",
]
