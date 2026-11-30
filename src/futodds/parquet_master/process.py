#!/usr/bin/env python3
"""Process one original daily Parquet through the full MASTER LOSSLESS pipeline.

Writes only under the isolated work directory. Never touches Codex MASTER,
original archives, BETWATCH, TXODDS, MatchPilot, Pickfair, or the personal VPS.
"""
from __future__ import annotations
import json, sys, time, traceback
from pathlib import Path

from futodds.parquet_master import ingest as ingest
from futodds.parquet_master.hashutil import sha256_file
from futodds.parquet_master.partition import partition_if_needed, LIMIT
from futodds.parquet_master.gates import run_intra_file_gates, specialized_coverage
import pyarrow.parquet as pq

def process_one(source: Path, work_dir: Path, force: bool = True) -> dict:
    source = source.resolve()
    work_dir = work_dir.resolve()
    work_dir.mkdir(parents=True, exist_ok=True)
    day = source.stem  # YYYY-MM-DD
    warehouse = work_dir / "warehouse"
    checkpoints = work_dir / "local_checkpoints"
    t0 = time.perf_counter()
    timings = {}
    t = time.perf_counter()
    source_sha = sha256_file(source)
    timings["sha256_source_sec"] = time.perf_counter() - t
    source_bytes = source.stat().st_size
    pf = pq.ParquetFile(source)
    source_rows = pf.metadata.num_rows
    source_cols = pf.metadata.num_columns

    t = time.perf_counter()
    # Isolated ingest: do not point checkpoints at any Codex path.
    report = ingest.ingest(source, warehouse, checkpoints, force=force)
    timings["ingest_normalize_sec"] = time.perf_counter() - t

    norm = warehouse / "normalized"
    t = time.perf_counter()
    partition_manifests = []
    for p in sorted(norm.glob("*.parquet")):
        if p.stat().st_size > LIMIT or p.name.startswith("nested_fields__") or p.name.startswith("odds_levels__"):
            # Always run the cap check; partition only if needed.
            man = partition_if_needed(p, limit=LIMIT)
            partition_manifests.append(man)
        else:
            # still record size
            partition_manifests.append(partition_if_needed(p, limit=LIMIT))
    timings["partition_sec"] = time.perf_counter() - t

    def logical_parts(prefix: str):
        parts = sorted(norm.glob(f"{prefix}__{day}.part-*.parquet"))
        if parts:
            return parts
        single = norm / f"{prefix}__{source.name}"
        return [single] if single.exists() else []

    match_paths = logical_parts("match_snapshots")
    residual_paths = logical_parts("residual_payloads")
    nested = logical_parts("nested_fields")
    if not match_paths or not residual_paths or not nested:
        raise FileNotFoundError(
            f"missing lossless products in {norm}: match={match_paths} residual={residual_paths} nested={nested}"
        )

    t = time.perf_counter()
    cert = run_intra_file_gates(source, match_paths, nested, residual_paths[0])
    timings["gate_certification_sec"] = time.perf_counter() - t

    t = time.perf_counter()
    coverage = specialized_coverage(source, norm, day)
    timings["specialized_coverage_sec"] = time.perf_counter() - t

    products = []
    total_product_bytes = 0
    for p in sorted(norm.glob("*.parquet")):
        meta = pq.ParquetFile(p).metadata
        item = {
            "name": p.name,
            "bytes": p.stat().st_size,
            "rows": meta.num_rows,
            "sha256": sha256_file(p),
        }
        products.append(item)
        total_product_bytes += item["bytes"]

    official_ok = cert["status"] in {"MASTER_PASS_INTRA", "MASTER_PASS"}
    extra_ok = all(coverage.get(k, False) is True for k in [
        "BACK_LAY_ODDS_PASS", "OPTA_ITEMS_PASS", "PRESSURE_PASS",
        "TIME_WINDOWS_PASS", "DYNAMIC_FIELDS_PASS",
    ])
    timings["total_sec"] = time.perf_counter() - t0
    result = {
        "source_file": source.name,
        "source_path": str(source),
        "source_bytes": source_bytes,
        "source_rows": source_rows,
        "source_columns": source_cols,
        "source_sha256": source_sha,
        "work_dir": str(work_dir),
        "ingest_report_summary": {
            "rows": report.get("rows") if isinstance(report, dict) else None,
            "fixtures": report.get("fixtures") if isinstance(report, dict) else None,
        },
        "timings_sec": timings,
        "snapshots_per_sec": (source_rows / timings["total_sec"]) if timings["total_sec"] else None,
        "expansion_ratio": (total_product_bytes / source_bytes) if source_bytes else None,
        "product_bytes": total_product_bytes,
        "products": products,
        "partition_manifests": partition_manifests,
        "certification": cert,
        "specialized_coverage": coverage,
        "official_intra_file_pass": official_ok,
        "specialized_pass": extra_ok,
        "status": "MASTER_PASS_INTRA" if official_ok else "MASTER_FAIL",
        "codex_master_written": False,
        "originals_modified": False,
    }
    (work_dir / "certification.json").write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")
    return result

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True)
    ap.add_argument("--work-dir", required=True)
    ap.add_argument("--force", action="store_true", default=True)
    a = ap.parse_args()
    try:
        r = process_one(Path(a.source), Path(a.work_dir), force=a.force)
        print(json.dumps({
            "source_file": r["source_file"],
            "status": r["status"],
            "official_intra_file_pass": r["official_intra_file_pass"],
            "source_rows": r["source_rows"],
            "timings_sec": r["timings_sec"],
            "expansion_ratio": r["expansion_ratio"],
            "gates": r["certification"]["gates"],
            "nested": r["certification"]["details"].get("nested_equivalence"),
            "specialized": {k: r["specialized_coverage"].get(k) for k in r["specialized_coverage"] if k.endswith("_PASS") or k in ("odds_levels_by_side", "rolling_windows")},
        }, indent=2, default=str))
        sys.exit(0 if r["official_intra_file_pass"] else 2)
    except Exception:
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
