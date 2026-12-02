"""Dynamic ZSTD partitioning with a hard 64 MiB cap, preserving source order."""
from __future__ import annotations
import gc
import hashlib, json, math, os, shutil, time
from pathlib import Path
import pyarrow.compute as pc
import pyarrow.parquet as pq


def _close_parquet(pf) -> None:
    close = getattr(pf, "close", None)
    if close is not None:
        try:
            close()
        except Exception:
            pass


def _replace_with_retry(src: Path, dest: Path, attempts: int = 24) -> None:
    """Rename/replace that survives Windows file locks (WinError 32).

    Linux rename can succeed while a ParquetFile still holds a descriptor;
    Windows cannot. Close callers must release handles first; this retries
    and falls back to copy+unlink.
    """
    dest.parent.mkdir(parents=True, exist_ok=True)
    last: OSError | None = None
    for i in range(attempts):
        gc.collect()
        try:
            os.replace(src, dest)
            return
        except OSError as e:
            last = e
            time.sleep(0.2 + 0.15 * i)
    shutil.copy2(src, dest)
    for i in range(12):
        gc.collect()
        try:
            src.unlink()
            return
        except OSError as e:
            last = e
            time.sleep(0.3 + 0.2 * i)
    raise last

LIMIT = 64 * 1024 * 1024

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def _write_ranges(src: Path, dest_dir: Path, stem: Path, ranges, schema) -> list[dict]:
    dest_dir.mkdir(parents=True, exist_ok=True)
    paths = [dest_dir / f"{stem}.part-{i:04d}.parquet" for i in range(1, len(ranges) + 1)]
    writers = [pq.ParquetWriter(p, schema, compression="zstd") for p in paths]
    counts = [0] * len(writers)
    pf = pq.ParquetFile(src)
    try:
        for batch in pf.iter_batches(batch_size=131072):
            idx = batch.column(batch.schema.get_field_index("source_row_index"))
            for i, (lo, hi) in enumerate(ranges):
                q = batch.filter(pc.and_(pc.greater_equal(idx, lo), pc.less_equal(idx, hi)))
                if q.num_rows:
                    writers[i].write_batch(q)
                    counts[i] += q.num_rows
    finally:
        for w in writers:
            w.close()
        _close_parquet(pf)
        del pf
        gc.collect()
    parts = []
    for p, rg, nr in zip(paths, ranges, counts):
        parts.append({
            "name": p.name,
            "source_row_range": [int(rg[0]), int(rg[1])],
            "bytes": p.stat().st_size,
            "rows": int(nr),
            "sha256": sha256_file(p),
        })
    return parts

def partition_if_needed(src: Path, limit: int = LIMIT, safety: float = 0.72) -> dict:
    """If src exceeds `limit`, split by source_row_index into dest parts next to the file.

    Returns a partition manifest. The original oversized file is moved to
    `.unpartitioned/` and replaced by parts. Exact source order is preserved.
    """
    size = src.stat().st_size
    if size <= limit:
        pf = pq.ParquetFile(src)
        try:
            n_rows = pf.metadata.num_rows
        finally:
            _close_parquet(pf)
            del pf
            gc.collect()
        return {
            "logical_product": src.name,
            "partitioned": False,
            "logical_rows": n_rows,
            "max_part_bytes": limit,
            "parts": [{
                "name": src.name,
                "bytes": size,
                "rows": n_rows,
                "sha256": sha256_file(src),
            }],
        }
    pf = pq.ParquetFile(src)
    try:
        total = pf.metadata.num_rows
        schema = pf.schema_arrow
        lo = hi = None
        for b in pf.iter_batches(batch_size=131072, columns=["source_row_index"]):
            vals = b.column(0)
            x, y = pc.min(vals).as_py(), pc.max(vals).as_py()
            lo = x if lo is None else min(lo, x)
            hi = y if hi is None else max(hi, y)
    finally:
        _close_parquet(pf)
        del pf
        gc.collect()
    dest = src.parent / f"{src.stem}_parts"
    if dest.exists():
        shutil.rmtree(dest)
    n = max(2, math.ceil(size / (limit * safety)))
    for attempt in range(6):
        span = math.ceil((hi - lo + 1) / n)
        ranges = [(s, min(hi, s + span - 1)) for s in range(lo, hi + 1, span)]
        if dest.exists():
            shutil.rmtree(dest)
        parts = _write_ranges(src, dest, Path(src.stem), ranges, schema)
        if sum(p["rows"] for p in parts) != total:
            raise RuntimeError(f"partition row mismatch for {src.name}")
        if all(p["bytes"] <= limit for p in parts):
            hold = src.parent / ".unpartitioned"
            hold.mkdir(exist_ok=True)
            _replace_with_retry(src, hold / src.name)
            for p in dest.glob("*.parquet"):
                shutil.move(str(p), src.parent / p.name)
            shutil.rmtree(dest, ignore_errors=True)
            manifest = {
                "logical_product": src.name,
                "partitioned": True,
                "logical_rows": total,
                "max_part_bytes": limit,
                "ordering": "exact source order preserved",
                "parts": parts,
            }
            (src.parent / f"partition_manifest__{src.stem}.json").write_text(
                json.dumps(manifest, indent=2), encoding="utf-8"
            )
            return manifest
        n = max(n + 1, math.ceil(n * max(p["bytes"] for p in parts) / (limit * safety)))
    raise RuntimeError(f"unable to partition {src.name} under {limit} bytes")
