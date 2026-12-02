"""Deterministic PL-10 reconstruction from the authorized PL-9 FEATURE_STORE.

The builder is deliberately fail-closed.  It never reads FUTODDS Parquet
MASTER, never contacts the API and never overwrites an existing output
directory.  A dry-run validates the complete input contract without writing.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

import duckdb
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from futodds.profiles.incremental import build_prematch_profiles


EXPECTED_PARTS = 25
EXPECTED_ROWS = 272_119
REQUIRED_SOURCE_COLUMNS = frozenset(
    {
        "date_raw",
        "home",
        "away",
        "status",
        "source_member",
        "source_row_num",
        "home_goals",
        "away_goals",
        "ht_score",
        "corners_home",
        "corners_away",
        "competition",
        "country",
        "season",
        "odds_over_2.5",
        "odds_under_2.5",
        "prob_over_2.5",
        "prob_under_2.5",
        "prob_over_0.5_ht",
        "home_games_used",
        "away_games_used",
        "home_goals_scored_ft_avg",
        "away_goals_scored_ft_avg",
    }
)

DERIVED_COMPACT_FIELDS = (
    pa.field("kickoff", pa.timestamp("ns", tz="UTC"), nullable=False),
    pa.field("is_tbc", pa.bool_(), nullable=False),
    pa.field("ht_home_goals", pa.int64()),
    pa.field("ht_away_goals", pa.int64()),
    pa.field("odds_over_25", pa.float64()),
    pa.field("odds_under_25", pa.float64()),
    pa.field("prob_over_25", pa.float64()),
    pa.field("prob_under_25", pa.float64()),
    pa.field("prob_over_05_ht", pa.float64()),
    pa.field("vendor_home_games_used", pa.int64()),
    pa.field("vendor_away_games_used", pa.int64()),
    pa.field("vendor_home_gf_avg", pa.float64()),
    pa.field("vendor_away_gf_avg", pa.float64()),
)

PL10_ALIAS_SOURCES = {
    "odds_over_25": "odds_over_2.5",
    "odds_under_25": "odds_under_2.5",
    "prob_over_25": "prob_over_2.5",
    "prob_under_25": "prob_under_2.5",
    "prob_over_05_ht": "prob_over_0.5_ht",
    "vendor_home_games_used": "home_games_used",
    "vendor_away_games_used": "away_games_used",
    "vendor_home_gf_avg": "home_goals_scored_ft_avg",
    "vendor_away_gf_avg": "away_goals_scored_ft_avg",
}


class PL10RebuildError(RuntimeError):
    """The authorized source set cannot support a certified rebuild."""


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


@dataclass(frozen=True)
class SourcePart:
    path: Path
    rows: int
    size: int
    sha256: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "name": self.path.name,
            "path": str(self.path),
            "rows": self.rows,
            "bytes": self.size,
            "sha256": self.sha256,
        }


def inspect_pl9_feature_store(
    feature_store: Path,
    *,
    expected_parts: int = EXPECTED_PARTS,
    expected_rows: int = EXPECTED_ROWS,
) -> tuple[list[SourcePart], Any]:
    """Validate the complete monthly PL-9 source set and return its schema."""
    feature_store = Path(feature_store)
    parts = sorted(feature_store.glob("feature_store_????-??_part000.parquet"))
    if len(parts) != expected_parts:
        raise PL10RebuildError(
            f"expected {expected_parts} PL-9 FEATURE_STORE parts, found {len(parts)}"
        )
    inspected: list[SourcePart] = []
    canonical_schema = None
    total_rows = 0
    for path in parts:
        parquet = pq.ParquetFile(path)
        schema = parquet.schema_arrow.remove_metadata()
        if canonical_schema is None:
            canonical_schema = schema
            missing = sorted(REQUIRED_SOURCE_COLUMNS - set(schema.names))
            if missing:
                raise PL10RebuildError(
                    "PL-9 FEATURE_STORE cannot generate PL-10; missing columns: "
                    + ", ".join(missing)
                )
        elif schema != canonical_schema:
            raise PL10RebuildError(f"schema mismatch in {path.name}")
        rows = int(parquet.metadata.num_rows)
        if rows <= 0:
            raise PL10RebuildError(f"empty source part: {path.name}")
        total_rows += rows
        inspected.append(SourcePart(path, rows, path.stat().st_size, sha256_file(path)))
    if total_rows != expected_rows:
        raise PL10RebuildError(
            f"expected {expected_rows} PL-9 rows, found {total_rows}"
        )
    compact_schema = canonical_schema
    for field in DERIVED_COMPACT_FIELDS:
        if field.name not in compact_schema.names:
            compact_schema = compact_schema.append(field)
    return inspected, compact_schema


def _derive_compact_batch(batch: pa.RecordBatch, schema: pa.Schema) -> pa.RecordBatch:
    """Materialize typed PL-10 fields from the lossless PL-9 source columns."""
    frame = batch.select(["date_raw", "home", "away", "ht_score"]).to_pandas()
    kickoff = pd.to_datetime(frame["date_raw"], utc=True, errors="coerce")
    if kickoff.isna().any():
        raise PL10RebuildError("date_raw contains an unparseable UTC kickoff")
    ht = frame["ht_score"].astype("string").str.extract(r"^\s*(\d+)\s*-\s*(\d+)\s*$")
    home = frame["home"].astype("string").str.strip().str.upper()
    away = frame["away"].astype("string").str.strip().str.upper()
    arrays = list(batch.columns)
    names = list(batch.schema.names)
    derived = {
        "kickoff": pa.Array.from_pandas(kickoff, type=pa.timestamp("ns", tz="UTC")),
        "is_tbc": pa.array((home.eq("TBC") | away.eq("TBC")).fillna(False), type=pa.bool_()),
        "ht_home_goals": pa.Array.from_pandas(pd.to_numeric(ht[0], errors="coerce"), type=pa.int64()),
        "ht_away_goals": pa.Array.from_pandas(pd.to_numeric(ht[1], errors="coerce"), type=pa.int64()),
    }
    for alias, source in PL10_ALIAS_SOURCES.items():
        derived[alias] = batch.column(batch.schema.get_field_index(source))
    for field in DERIVED_COMPACT_FIELDS:
        if field.name not in names:
            names.append(field.name)
            arrays.append(derived[field.name])
    return pa.RecordBatch.from_arrays(arrays, schema=schema)


def _write_compact(parts: Iterable[SourcePart], destination: Path, schema: Any) -> None:
    writer = pq.ParquetWriter(
        destination,
        schema,
        compression="zstd",
        compression_level=6,
        use_dictionary=True,
    )
    try:
        for part in parts:
            source = pq.ParquetFile(part.path)
            for batch in source.iter_batches(batch_size=25_000):
                writer.write_batch(_derive_compact_batch(batch, schema))
    finally:
        writer.close()


def _artifact(path: Path) -> dict[str, Any]:
    parquet_rows = None
    if path.suffix == ".parquet":
        parquet_rows = int(pq.ParquetFile(path).metadata.num_rows)
    return {
        "name": path.name,
        "bytes": path.stat().st_size,
        "rows": parquet_rows,
        "sha256": sha256_file(path),
    }


def _write_prepared_lossless(compact: Path, destination: Path, temp_dir: Path) -> None:
    """Prepare the full-width extract with bounded memory and disk spill."""
    temp_dir.mkdir(parents=True, exist_ok=True)
    connection = duckdb.connect()
    try:
        connection.execute("SET memory_limit='4GB'")
        connection.execute("SET threads=1")
        connection.execute("SET preserve_insertion_order=false")
        connection.execute(f"SET temp_directory='{str(temp_dir).replace(chr(39), chr(39)*2)}'")
        source = str(compact).replace("'", "''")
        target = str(destination).replace("'", "''")
        connection.execute(
            f"""
            COPY (
              WITH ranked AS (
                SELECT *, row_number() OVER (
                  PARTITION BY kickoff, CAST(home AS VARCHAR), CAST(away AS VARCHAR)
                  ORDER BY kickoff, CAST(home AS VARCHAR), CAST(away AS VARCHAR),
                           source_member, source_row_num
                ) AS _entity_rank
                FROM read_parquet('{source}')
              ), prepared AS (
                SELECT * EXCLUDE (_entity_rank),
                  CAST(home AS VARCHAR) AS home_key,
                  CAST(away AS VARCHAR) AS away_key,
                  CAST(epoch_ns(kickoff) AS VARCHAR) || '|' || CAST(home AS VARCHAR)
                    || '|' || CAST(away AS VARCHAR) AS match_key,
                  row_number() OVER (
                    ORDER BY kickoff, CAST(home AS VARCHAR), CAST(away AS VARCHAR),
                             source_member, source_row_num
                  ) - 1 AS row_id,
                  (_entity_rank = 1) AS is_primary,
                  (_entity_rank <> 1) AS is_duplicate_row,
                  ((_entity_rank = 1) AND NOT is_tbc AND status = 'FT'
                    AND home_goals IS NOT NULL AND away_goals IS NOT NULL
                    AND home_goals >= 0 AND away_goals >= 0) AS is_history_eligible,
                  ((_entity_rank = 1) AND NOT is_tbc AND status = 'FT'
                    AND home_goals IS NOT NULL AND away_goals IS NOT NULL
                    AND home_goals >= 0 AND away_goals >= 0) AS is_eval_eligible
                FROM ranked
              )
              SELECT * FROM prepared
              ORDER BY kickoff, home_key, away_key, source_member, source_row_num
            ) TO '{target}' (FORMAT PARQUET, COMPRESSION ZSTD, COMPRESSION_LEVEL 6)
            """
        )
    finally:
        connection.close()


def rebuild_pl10(
    feature_store: Path,
    output_dir: Path,
    *,
    apply: bool = False,
    expected_parts: int = EXPECTED_PARTS,
    expected_rows: int = EXPECTED_ROWS,
) -> dict[str, Any]:
    """Plan or atomically create PL-10 without overwriting prior outputs."""
    parts, schema = inspect_pl9_feature_store(
        feature_store, expected_parts=expected_parts, expected_rows=expected_rows
    )
    plan: dict[str, Any] = {
        "schema": "FUTODDS_PL10_REBUILD_PLAN/v1",
        "verdict": "PASS",
        "mode": "APPLY" if apply else "DRY_RUN",
        "source": "authorized PL-9 FEATURE_STORE",
        "source_parts": [part.as_dict() for part in parts],
        "source_rows": sum(part.rows for part in parts),
        "source_schema": str(schema),
        "output_dir": str(Path(output_dir)),
        "writes_official_master": False,
        "uses_futodds_api": False,
    }
    if not apply:
        return plan

    output_dir = Path(output_dir)
    if output_dir.exists():
        raise PL10RebuildError(f"refusing to overwrite existing output: {output_dir}")
    output_dir.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".pl10-stage-", dir=output_dir.parent))
    try:
        compact = stage / "matches_compact.parquet"
        _write_compact(parts, compact, schema)
        if int(pq.ParquetFile(compact).metadata.num_rows) != expected_rows:
            raise PL10RebuildError("compact readback row count mismatch")
        prepared = stage / "matches_prepared.parquet"
        _write_prepared_lossless(compact, prepared, stage / "duckdb-spill")
        if int(pq.ParquetFile(prepared).metadata.num_rows) != expected_rows:
            raise PL10RebuildError("prepared readback row count mismatch")
        profile_report = build_prematch_profiles(
            compact, stage, write_matches_prepared=False
        )
        artifacts = sorted(
            (_artifact(path) for path in stage.iterdir() if path.is_file()),
            key=lambda item: item["name"],
        )
        plan.update(
            {
                "generated_at_utc": datetime.now(timezone.utc).isoformat(),
                "artifacts": artifacts,
                "profile_report": profile_report,
            }
        )
        manifest_path = stage / "pl10_rebuild_manifest.json"
        manifest_path.write_text(
            json.dumps(plan, indent=2, sort_keys=True, default=str) + "\n",
            encoding="utf-8",
        )
        os.replace(stage, output_dir)
    except Exception:
        shutil.rmtree(stage, ignore_errors=True)
        raise
    return plan
