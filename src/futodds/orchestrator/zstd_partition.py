"""Dynamic ZSTD Parquet partitioning with a 64 MiB cap.

Consolidates the partitioning protocol used by the box-only CSV MASTER
script (``/workspace/futodds/csv_master/scripts/audit_csv_master.py``)
and the isolated Parquet bench (``parquet_master_bench/pipeline/partition.py``)
into a single versioned helper. Does not write Codex MASTER artefacts.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq

from futodds.orchestrator.fingerprints import sha256_file

MAX_PART_BYTES = 64 * 1024 * 1024
DEFAULT_COMPRESSION_LEVEL = 7


def write_zstd_table(
    table: pa.Table,
    path: str | Path,
    *,
    compression_level: int = DEFAULT_COMPRESSION_LEVEL,
) -> dict[str, Any]:
    dest = Path(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(
        table,
        dest,
        compression="zstd",
        compression_level=compression_level,
        use_dictionary=False,
        write_statistics=True,
    )
    return {
        "path": str(dest),
        "name": dest.name,
        "rows": int(table.num_rows),
        "bytes": dest.stat().st_size,
        "sha256": sha256_file(dest),
        "compression": "zstd",
    }


def write_zstd_partitions(
    table: pa.Table,
    out_dir: str | Path,
    stem: str,
    *,
    max_bytes: int = MAX_PART_BYTES,
    compression_level: int = DEFAULT_COMPRESSION_LEVEL,
) -> list[dict[str, Any]]:
    """Write *table* as one or more ZSTD parts, each at most *max_bytes*.

    Source row order is preserved. A single-row part is kept even if it
    still exceeds the cap (the cap cannot be honoured below one row).
    """
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    n_rows = int(table.num_rows)
    if n_rows == 0:
        empty_path = out / f"{stem}.part-0001.parquet"
        return [write_zstd_table(table, empty_path, compression_level=compression_level)]

    parts: list[dict[str, Any]] = []

    def _write_range(start: int, end: int, part_idx: int) -> None:
        sl = table.slice(start, end - start)
        tmp = out / f"{stem}.part-{part_idx:04d}.parquet"
        rec = write_zstd_table(sl, tmp, compression_level=compression_level)
        rec["row_start"] = start
        rec["row_end"] = end
        if rec["bytes"] <= max_bytes or (end - start) <= 1:
            parts.append(rec)
            return
        tmp.unlink(missing_ok=True)
        mid = start + (end - start) // 2
        _write_range(start, mid, part_idx)
        _write_range(mid, end, part_idx + 1000)

    _write_range(0, n_rows, 1)
    parts.sort(key=lambda r: (r["row_start"], r["name"]))
    # Renormalize part numbers to a dense 1..N sequence after bisection.
    renormalized: list[dict[str, Any]] = []
    for i, rec in enumerate(parts, start=1):
        dest = out / f"{stem}.part-{i:04d}.parquet"
        src = Path(rec["path"])
        if src.resolve() != dest.resolve():
            if dest.exists():
                dest.unlink()
            src.rename(dest)
        rec = dict(rec)
        rec["path"] = str(dest)
        rec["name"] = dest.name
        rec["sha256"] = sha256_file(dest)
        rec["bytes"] = dest.stat().st_size
        renormalized.append(rec)
    return renormalized
