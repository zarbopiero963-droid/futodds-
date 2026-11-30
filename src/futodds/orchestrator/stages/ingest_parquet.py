"""Stage: streaming Parquet lossless reading, parallel workers, chronological commit.

Wraps ``futodds.ingest.parquet_schema`` and the isolated chronological
commit protocol. Never writes Codex Parquet MASTER (locks, checkpoints,
or MASTER folders) unless a later owner mandate explicitly authorises
it — and even then this stage refuses by default.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from futodds.ingest.parquet_schema import count_rows_streaming, inspect_parquet
from futodds.orchestrator.atomic import atomic_write_json, canonicalize_for_product


def _product_json(ctx, path, payload):
    atomic_write_json(path, canonicalize_for_product(payload, ctx.config.work_dir))
    return path

from futodds.orchestrator.chronological import chronological_commit
from futodds.orchestrator.errors import CodexMasterWriteError, StageError
from futodds.orchestrator.fingerprints import sha256_file
from futodds.orchestrator.locks import inspect_codex_lock
from futodds.orchestrator.stages.base import RunContext, StageResult
from futodds.orchestrator.zstd_partition import write_zstd_partitions
from futodds.reconcile.parquet_master_anomalies import refuse_master_write

STAGE = "ingest-parquet"


def _iter_parquets(root: Path) -> list[Path]:
    if not root.exists():
        return []
    return sorted(p for p in root.rglob("*.parquet") if p.is_file() and ".tmp" not in p.name)


def input_paths(ctx: RunContext) -> list[Path]:
    return _iter_parquets(Path(ctx.config.incoming_dir)) or [Path(ctx.config.incoming_dir)]


def _process_one(source: Path, dest_dir: Path) -> dict:
    dest_dir.mkdir(parents=True, exist_ok=True)
    lineage = inspect_parquet(source, compute_file_hash=True)
    n_streamed = count_rows_streaming(source)
    table = pq.read_table(source)
    if n_streamed != table.num_rows:
        raise StageError(
            f"Streaming row count {n_streamed} != table rows {table.num_rows} for {source}."
        )
    # Preserve every column; add a source_row_num only when absent so the
    # original schema stays recoverable.
    if "source_row_num" not in table.column_names:
        table = table.append_column("source_row_num", pa.array(list(range(table.num_rows)), type=pa.int64()))
    parts = write_zstd_partitions(table, dest_dir, source.stem)
    return {
        "source_file": source.name,
        "source_path": str(source),
        "source_sha256": sha256_file(source),
        "status": "ISOLATED_PASS",
        "work_dir": str(dest_dir),
        "lineage": {
            "num_rows": lineage.num_rows,
            "column_names": list(lineage.column_names),
            "file_sha256": lineage.file_sha256,
            "serialized_schema_sha256": lineage.serialized_schema_sha256,
        },
        "parts": parts,
        "codex_master_written": False,
    }


def run(ctx: RunContext) -> StageResult:
    if ctx.config.parquet_target != "isolated" or ctx.config.allow_codex_master_write:
        raise CodexMasterWriteError(
            "ingest-parquet refuses to target Codex Parquet MASTER. "
            "Use the isolated destination and wait for owner confirmation "
            "plus Codex lock release before any MASTER write."
        )
    # Read-only awareness of an optional Codex lock (never written).
    lock_info = None
    if ctx.config.codex_lock_path is not None:
        lock_info = inspect_codex_lock(ctx.config.codex_lock_path)
        if lock_info.get("active"):
            raise StageError(
                f"Codex MASTER lock is active at {ctx.config.codex_lock_path}. "
                "ingest-parquet will not run a MASTER promotion; isolated "
                "processing is also paused until the lock is released so "
                "checkpoint chronology cannot diverge."
            )

    isolated = Path(ctx.config.work_dir) / "parquet_isolated"
    isolated.mkdir(parents=True, exist_ok=True)
    # Never materialise Codex MASTER artefact names in the isolated tree.
    for forbidden in ("MASTER_LOCK.json", "MASTER_CHECKPOINT.json", "ingest_state.json"):
        leftover = isolated / forbidden
        if leftover.exists():
            refuse_master_write(str(leftover))

    sources = _iter_parquets(Path(ctx.config.incoming_dir))
    results: list[dict] = []
    if sources:
        workers = min(ctx.config.workers, len(sources))
        if workers <= 1:
            for src in sources:
                results.append(_process_one(src, isolated / src.stem))
        else:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                futures = {pool.submit(_process_one, src, isolated / src.stem): src for src in sources}
                for fut in as_completed(futures):
                    results.append(fut.result())
        # Promotion is chronological even if processing was parallel.
        results.sort(key=lambda r: r["source_file"])
    state_path = isolated / "isolated_chronological_state.json"
    commit = chronological_commit(results, state_path)
    report = ctx.product("ingest-parquet", "parquet_ingest.json")
    _product_json(ctx, report,
        {
            "stage": STAGE,
            "n_sources": len(sources),
            "results": results,
            "commit": commit,
            "codex_lock": lock_info,
            "codex_master_written": False,
            "target": "isolated",
        },
    )
    return StageResult(
        stage=STAGE,
        outputs=[str(report), str(isolated), str(state_path)],
        metadata={"n_sources": len(sources), "committed": len(commit.get("committed", []))},
    )
