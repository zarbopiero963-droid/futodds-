"""Read-only comparison on a private Futodds source and exact normalized products."""
import argparse
import hashlib
from pathlib import Path
import json
import os
import resource
import shutil
import stat
import tempfile
import time
import zipfile

import duckdb


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def measure(function):
    wall, cpu = time.perf_counter(), time.process_time()
    value = function()
    return value, {"wall_s": round(time.perf_counter() - wall, 5),
                   "cpu_s": round(time.process_time() - cpu, 5),
                   "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}


def query_pair(source, normalized):
    paths = [str(p) for p in (normalized if isinstance(normalized, list) else [normalized])]
    filters = {"match": "event_id = ?", "team": "(home_id = ? OR away_id = ?)", "league": "league_id = ?"}
    features = """
        count(*), count(distinct event_id), count(distinct home_id),
        count(distinct away_id), sum(try_cast(timer_tm as bigint)), min(captured_at), max(captured_at),
        sum(try_cast(json_extract_string(stats,'$.corners[0]') as decimal(24,8))),
        count(*) filter (where json_extract(bf_odds,'$.markets') is not null),
        sum(try_cast(json_extract_string(pressure_indices,'$.home.pi1') as decimal(24,8)))
    """
    with duckdb.connect() as db:
        db.execute("SET threads=1")
        db.execute("SET memory_limit='1024MB'")
        keys = {}
        for label, column in (("match","event_id"),("team","home_id"),("league","league_id")):
            keys[label] = db.execute(
                f"select {column} from read_parquet(?) where {column} is not null "
                f"group by {column} order by count(*) desc, {column} limit 1", [[str(source)]]
            ).fetchone()[0]
        scope = {"all": "true", **filters}
        summary = {}
        for label, clause in scope.items():
            n = 0 if label == "all" else (2 if label == "team" else 1)
            args = [keys[label]] * n if n else []
            sql = f"select {features} from read_parquet(?) where {clause}"
            timings = {"direct": [], "normalized": []}
            rows = set()
            for attempt in range(4):
                order = (("direct",[str(source)]),("normalized",paths))
                for name, files in (order if attempt % 2 == 0 else order[::-1]):
                    value, mt = measure(lambda: db.execute(sql,[files,*args]).fetchone())
                    timings[name].append(mt)
                    rows.add(value)
            if len(rows) != 1:
                raise ValueError(f"{label} projections diverged")
            summary[label] = {"identical": True, "aggregates": len(rows.pop()), "timings": timings}
        return summary


def inspect_archive(archive, files, extraction=None):
    """Check all expanded members; optionally prove actual materialization."""
    expected = {"normalized/" + f.name: f for f in files}
    byte_count = 0
    with zipfile.ZipFile(archive) as z:
        entries = z.infolist()
        if len(entries) != len(expected) or set(z.namelist()) != set(expected):
            raise ValueError("unexpected archive members")
        for entry in entries:
            local = expected[entry.filename]
            if (local.is_symlink() or entry.is_dir() or stat.S_ISLNK(entry.external_attr >> 16)
                    or local.stat().st_size != entry.file_size):
                raise ValueError("archive size/type mismatch")
            expected_sha = digest(local)
            with z.open(entry) as src:
                if extraction is None:
                    verified = hashlib.file_digest(src, "sha256").hexdigest()
                else:
                    output = extraction / local.name
                    with output.open("xb") as target:
                        shutil.copyfileobj(src, target, 1024**2)
                        target.flush()
                        os.fsync(target.fileno())
                    verified = digest(output)
            if verified != expected_sha:
                raise ValueError("archive member differs")
            byte_count += entry.file_size
    return {"products": len(expected), "verified_bytes":byte_count,
            "temporary_product_bytes":byte_count if extraction is not None else 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--normalized", type=Path, required=True)
    parser.add_argument("--zip", type=Path, required=True)
    parser.add_argument("--scratch", type=Path, required=True)
    parser.add_argument("--mode", choices=("ab","c"), required=True)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
    os.sched_setaffinity(0,sorted(os.sched_getaffinity(0))[:2])
    if args.mode == "ab":
        paths = sorted(p for p in args.normalized.iterdir() if p.is_file())
        required_bytes = sum(p.stat().st_size for p in paths)
        if shutil.disk_usage(args.scratch).free < required_bytes + 512 * 1024**2:
            raise OSError("insufficient scratch headroom for extraction comparison")
        with tempfile.TemporaryDirectory(dir=args.scratch) as root:
            a = measure(lambda: inspect_archive(args.zip,paths,Path(root)))
        b = measure(lambda: inspect_archive(args.zip,paths))
        print(json.dumps({"extract_and_readback":a,"stream_members":b}))
    else:
        matches = [p for p in sorted(args.normalized.iterdir()) if p.name.startswith("match_snapshots__") and p.suffix==".parquet"]
        if not matches:
            raise ValueError("missing normalized snapshots")
        print(json.dumps({"direct_vs_normalized":measure(lambda: query_pair(args.source,matches))}))


if __name__ == "__main__":
    main()
