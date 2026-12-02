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

import pyarrow.parquet as pq

from futodds.profiles.incremental import build_prematch_profiles


EXPECTED_PARTS = 25
EXPECTED_ROWS = 272_119
REQUIRED_COMPACT_COLUMNS = frozenset(
    {
        "kickoff",
        "home",
        "away",
        "status",
        "is_tbc",
        "source_member",
        "source_row_num",
        "home_goals",
        "away_goals",
        "ht_home_goals",
        "ht_away_goals",
        "corners_home",
        "corners_away",
        "competition",
        "country",
        "season",
    }
)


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
            missing = sorted(REQUIRED_COMPACT_COLUMNS - set(schema.names))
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
    return inspected, canonical_schema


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
            for batch in source.iter_batches(batch_size=50_000):
                writer.write_batch(batch)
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
        profile_report = build_prematch_profiles(compact, stage)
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
