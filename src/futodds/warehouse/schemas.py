"""Registry schemas for the FUTODDS universal, restorable warehouse.

These contracts describe future tables / files. They do not write data
and they never touch Codex Parquet MASTER destinations.
"""

from __future__ import annotations

from typing import Any, Literal, Mapping

RegistryName = Literal[
    "MATCH",
    "TEAM",
    "LEAGUE",
    "COUNTRY",
    "SEASON",
    "MARKET",
    "SELECTION",
    "FIELD_DICTIONARY",
    "SOURCE_LINEAGE",
    "DATA_QUALITY",
    "PARTITION_MANIFEST",
]

REQUIRED_FIELDS: dict[str, tuple[str, ...]] = {
    "MATCH": (
        "match_id",
        "source",
        "source_match_id",
        "kickoff_utc",
        "home_team_id",
        "away_team_id",
        "league_id",
        "season_id",
        "country_id",
        "status",
    ),
    "TEAM": ("team_id", "source", "source_team_id", "name", "country_id"),
    "LEAGUE": ("league_id", "source", "source_league_id", "name", "country_id"),
    "COUNTRY": ("country_id", "name", "iso_code"),
    "SEASON": ("season_id", "league_id", "name", "start_date", "end_date"),
    "MARKET": ("market_id", "match_id", "market_type", "period", "line", "as_of_utc", "source"),
    "SELECTION": ("selection_id", "market_id", "name", "decimal_odds", "as_of_utc", "source"),
    "FIELD_DICTIONARY": (
        "field_id",
        "original_name",
        "source",  # CSV | PARQUET | API_PREMIUM | TOKEN
        "verified_meaning",
        "data_type",
        "unit",
        "coverage",
        "temporal_availability",
        "null_rate",
        "anomalies",
        "possible_cross_source_matches",
        "usable_prematch",
        "usable_live",
        "equivalence_demonstrated",
    ),
    "SOURCE_LINEAGE": (
        "lineage_id",
        "source",
        "source_uri_or_drive_id",
        "sha256",
        "captured_at_utc",
        "row_count",
        "schema_fingerprint",
        "parent_lineage_id",
    ),
    "DATA_QUALITY": (
        "check_id",
        "target",
        "rule",
        "status",  # PASS | FAIL | PARTIAL | NOT_PROCESSED
        "n_checked",
        "n_failed",
        "evidence_uri",
        "checked_at_utc",
    ),
    "PARTITION_MANIFEST": (
        "partition_id",
        "dataset",
        "partition_key",
        "path_or_drive_id",
        "sha256",
        "n_rows",
        "n_columns",
        "created_at_utc",
        "pipeline",  # CSV_MASTER | PARQUET_MASTER | OTHER
    ),
}

# Field-dictionary sources must stay separate until equivalences are proven.
FIELD_DICTIONARY_SOURCES = ("CSV", "PARQUET", "API_PREMIUM", "TOKEN")


class SchemaError(ValueError):
    """Record does not satisfy the declared warehouse contract."""


def required_fields(name: RegistryName) -> tuple[str, ...]:
    if name not in REQUIRED_FIELDS:
        raise SchemaError(f"unknown registry {name!r}")
    return REQUIRED_FIELDS[name]


def validate_record(name: RegistryName, record: Mapping[str, Any]) -> list[str]:
    """Return field-level errors (empty list = valid). Does not invent values."""
    errors: list[str] = []
    for field in required_fields(name):
        if field not in record:
            errors.append(f"missing field {field}")
        elif record[field] is None:
            errors.append(f"field {field} is null")
    if name == "FIELD_DICTIONARY":
        source = record.get("source")
        if source not in FIELD_DICTIONARY_SOURCES:
            errors.append(
                f"FIELD_DICTIONARY.source must be one of {FIELD_DICTIONARY_SOURCES}, got {source!r}"
            )
        if record.get("equivalence_demonstrated") not in (True, False):
            errors.append("equivalence_demonstrated must be an explicit boolean (never assumed)")
        if record.get("equivalence_demonstrated") is True and not record.get(
            "possible_cross_source_matches"
        ):
            errors.append("demonstrated equivalence requires documented cross-source matches")
    if name == "PARTITION_MANIFEST":
        pipeline = record.get("pipeline")
        if pipeline not in {"CSV_MASTER", "PARQUET_MASTER", "OTHER"}:
            errors.append(f"unknown pipeline {pipeline!r}")
    return errors


def assert_record(name: RegistryName, record: Mapping[str, Any]) -> None:
    errors = validate_record(name, record)
    if errors:
        raise SchemaError(f"{name}: " + "; ".join(errors))


def empty_template(name: RegistryName) -> dict[str, Any]:
    """Return a template with all required keys set to None (not a valid record)."""
    return {field: None for field in required_fields(name)}
