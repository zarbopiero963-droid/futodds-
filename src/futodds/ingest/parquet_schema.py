"""Parquet schema and lineage helpers.

Streaming / low-memory readers inspired by Drive Data Warehouse scripts
(analyze_stream.py, analyze_lowmem.py) but rewritten as a library with
no MASTER checkpoint writes.

Provenance: ideas taken from
  Drive FUTODDS DATA WAREHOUSE/SCRIPTS (id 1YdJQbDJx255G8z4ibQT2Q51JAai2cJUd)
  — analyze_stream.py, analyze_lowmem.py
Those scripts remain the historical source; this module is the versioned
GitHub implementation and does not mutate Codex MASTER artefacts.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterator

import pyarrow as pa
import pyarrow.parquet as pq


# Columns observed on 2025-09-26.parquet in the Phase 1 reconnaissance
# (46,320 rows, 35 columns). This is a lineage hint, not a 437-file audit.
OBSERVED_2025_09_26_COLUMNS = (
    "event_id",
    "event_name",
    "league_id",
    "league_name",
    "home_id",
    "home_name",
    "away_id",
    "away_name",
    "timestamps",
    "scores",
    "timer",
    "stats",
    "opta_data",
    "pressure_indices",
    "rolling_windows",
    "last_events",
    "bf_odds",
    "cleanup_reason",
    "algorithm_version",
)


@dataclass
class ParquetLineage:
    path: str
    num_rows: int
    num_row_groups: int
    num_columns: int
    column_names: list[str]
    column_types: dict[str, str]
    serialized_schema_sha256: str
    file_sha256: str | None
    metadata: dict[str, str] = field(default_factory=dict)
    provenance_note: str = (
        "Schema/lineage helper only. Does not certify MASTER PASS and does "
        "not write MASTER checkpoints or locks."
    )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def sha256_file(path: str | Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as fh:
        while True:
            chunk = fh.read(chunk_size)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def schema_fingerprint(schema: pa.Schema) -> str:
    encoded = schema.serialize().to_pybytes()
    return hashlib.sha256(encoded).hexdigest()


def inspect_parquet(path: str | Path, *, compute_file_hash: bool = False) -> ParquetLineage:
    """Read Parquet metadata (and optionally a full-file SHA-256) without
    loading the table into memory.
    """
    location = Path(path)
    pf = pq.ParquetFile(location)
    schema = pf.schema_arrow
    types = {field.name: str(field.type) for field in schema}
    metadata = {}
    if schema.metadata:
        metadata = {
            (k.decode("utf-8", "replace") if isinstance(k, bytes) else str(k)): (
                v.decode("utf-8", "replace") if isinstance(v, bytes) else str(v)
            )
            for k, v in schema.metadata.items()
        }
    return ParquetLineage(
        path=str(location),
        num_rows=int(pf.metadata.num_rows),
        num_row_groups=int(pf.metadata.num_row_groups),
        num_columns=int(len(schema)),
        column_names=list(schema.names),
        column_types=types,
        serialized_schema_sha256=schema_fingerprint(schema),
        file_sha256=sha256_file(location) if compute_file_hash else None,
        metadata=metadata,
    )


def iter_record_batches(
    path: str | Path,
    *,
    batch_size: int = 65_536,
    columns: list[str] | None = None,
) -> Iterator[pa.RecordBatch]:
    """Stream a Parquet file as RecordBatches (PyArrow), one batch at a time."""
    pf = pq.ParquetFile(path)
    for batch in pf.iter_batches(batch_size=batch_size, columns=columns):
        yield batch


def count_rows_streaming(path: str | Path, *, batch_size: int = 65_536) -> int:
    return sum(batch.num_rows for batch in iter_record_batches(path, batch_size=batch_size))
