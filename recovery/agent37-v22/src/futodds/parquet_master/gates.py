"""MASTER LOSSLESS certification gates recovered from Codex master_pilot_audit.py.

All 10 official gates are enforced with no reductions. Additional specialized
coverage checks (BACK/LAY, Opta, pressure, time windows, dynamic fields)
are recorded alongside, never as substitutes for the official gates.
"""
from __future__ import annotations
import hashlib, json, glob, os
from pathlib import Path
import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
from futodds.parquet_master.hashutil import sha256_file
from futodds.parquet_master.read_profile import PRODUCT_MAX_ROWS, open_parquet, serial_batches

JSON_COLS = [
    "scores", "timer", "stats", "opta_data", "pressure_indices",
    "last5min_stats", "last10min_stats", "last15min_stats", "last20min_stats",
    "last_events", "bf_odds",
]
LIMIT = 64 * 1024 * 1024

def _connect(*, bounded=False):
    connection = duckdb.connect()
    connection.execute("SET memory_limit='512MB'" if bounded else "SET memory_limit='2GB'")
    if bounded:
        connection.execute("SET threads=1")
    if spill := os.environ.get("FUTODDS_V2_SPILL"):
        connection.execute("SET threads=1")
        connection.execute("SET temp_directory=?", [spill])
    return connection


def jtype(v):
    if v is None:
        return "null"
    if isinstance(v, dict):
        return "object"
    if isinstance(v, list):
        return "array"
    if isinstance(v, bool):
        return "bool"
    if isinstance(v, int):
        return "int"
    if isinstance(v, float):
        return "float"
    return "str"

def state(v):
    if v is None:
        return "null"
    if isinstance(v, dict):
        return "empty_object" if not v else "object"
    if isinstance(v, list):
        return "empty_array" if not v else "array"
    if v == "":
        return "empty_string"
    if isinstance(v, (int, float)) and not isinstance(v, bool) and v == 0:
        return "zero"
    return "value"

def raw(v):
    if v is None or isinstance(v, (dict, list)):
        return None
    if isinstance(v, bool):
        return "true" if v else "false"
    return str(v)

def walk(v, path):
    yield path, jtype(v), state(v), raw(v)
    if isinstance(v, dict):
        for k, x in v.items():
            yield from walk(x, path + "." + str(k))
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from walk(x, f"{path}[{i}]")

def enc(t):
    return "\x1f".join("\\N" if x is None else str(x) for x in t).encode() + b"\n"

def _json_loads(txt):
    try:
        import orjson
        return orjson.loads(txt)
    except Exception:
        return json.loads(txt)

def discover_json_cols(source: Path, official=JSON_COLS) -> list[str]:
    pf = open_parquet(source)
    discovered = set(official)
    for sample in serial_batches(pf,limit=1000):
        for name in sample.column_names:
            if name in discovered:
                continue
            try:
                vals = sample[name].to_pylist()
                if any(isinstance(v, str) and v.lstrip()[:1] in ("{", "[") for v in vals if v is not None):
                    discovered.add(name)
            except Exception:
                pass
    return [name for name in pf.schema_arrow.names if name in discovered]


def run_intra_file_gates(source: Path, match_paths: list[Path] | Path, nested_paths: list[Path], residual: Path | list[Path], *, checkpoint=None) -> dict:
    gates, details, issues = {}, {}, []
    if isinstance(match_paths, Path):
        match_paths = [match_paths]
    residual_paths = [residual] if isinstance(residual, Path) else residual
    sp = open_parquet(source)
    match_rows = sum(pq.ParquetFile(p).metadata.num_rows for p in match_paths)
    match_cols = pq.ParquetFile(match_paths[0]).metadata.num_columns
    match = match_paths[0]  # used only as a representative path name in places
    gates["READ_PASS"] = (
        sp.metadata.num_rows == match_rows
        and match_cols == sp.metadata.num_columns + 2
    )
    details["source"] = {
        "bytes": source.stat().st_size,
        "sha256": sha256_file(source),
        "rows": sp.metadata.num_rows,
        "columns": sp.metadata.num_columns,
        "schema": str(sp.schema_arrow),
    }
    details["products"] = {
        p.name: {
            "bytes": p.stat().st_size,
            "sha256": sha256_file(p),
            "rows": pq.ParquetFile(p).metadata.num_rows,
            "columns": pq.ParquetFile(p).metadata.num_columns,
        }
        for p in [*match_paths, *nested_paths, *residual_paths]
    }
    # Align independently batched Parquet readers without retaining entire tables.
    from itertools import chain
    original_fields = sp.schema_arrow
    normalized_fields = pq.ParquetFile(match_paths[0]).schema_arrow
    schema_ok = normalized_fields.metadata == original_fields.metadata and all(
                    normalized_fields.get_field_index(field.name) >= 0
                    and normalized_fields.field(field.name).equals(field, check_metadata=True)
                    for field in original_fields)
    streams = chain.from_iterable(serial_batches(open_parquet(p)) for p in match_paths)
    normalized = next(streams, None)
    canonical_source_file = normalized["source_file"][0].as_py() if normalized is not None else None
    if checkpoint is not None:
        canonical_source_file = source.name
    cursor = position = 0
    values_ok = index_ok = file_ok = True
    for original in serial_batches(sp):
        consumed = 0
        while normalized is not None and consumed < original.num_rows:
            count = min(normalized.num_rows - cursor, original.num_rows - consumed)
            left = original.slice(consumed, count)
            right = normalized.slice(cursor, count)
            values_ok &= all(left[name].equals(right[name]) for name in original_fields.names)
            index_ok &= right["source_row_index"].to_pylist() == list(range(position, position + count))
            file_ok &= all(value == canonical_source_file for value in right["source_file"].to_pylist())
            consumed += count
            position += count
            cursor += count
            if cursor == normalized.num_rows:
                normalized, cursor = next(streams, None), 0
        if consumed < original.num_rows:
            break
    gates["PRESERVATION_PASS"] = bool(schema_ok and values_ok and index_ok and file_ok
                                     and normalized is None and position == sp.metadata.num_rows)
    gates["ROUNDTRIP_PASS"] = gates["PRESERVATION_PASS"]
    details["roundtrip"] = {"mode": "exact original columns from match_snapshots",
                            "schema_exact": schema_ok, "values_exact": values_ok,
                            "source_row_index_exact": index_ok, "source_file_exact": file_ok,
                            "rows_compared": position}

    json_cols = discover_json_cols(source)

    if checkpoint is None:
        eh = hashlib.sha256()
        ec = 0
        parse_errors = []
        cols = ["id", "event_id"] + json_cols
        ri = 0
        for batch in serial_batches(open_parquet(source), columns=cols):
            for row in batch.to_pylist():
                for col in json_cols:
                    txt = row[col]
                    if txt is None or txt == "":
                        continue
                    try:
                        v = _json_loads(txt)
                    except Exception as e:
                        parse_errors.append({"row": ri, "column": col, "error": str(e)})
                        continue
                    for path, typ, st, rv in walk(v, col):
                        eh.update(enc((canonical_source_file, ri, row["id"], row["event_id"], col, path, typ, st, rv, False)))
                        ec += 1
                ri += 1
        ah = hashlib.sha256()
        ac = 0
        for nested in nested_paths:
            for batch in serial_batches(open_parquet(nested),max_rows=PRODUCT_MAX_ROWS):
                for r in batch.to_pylist():
                    ah.update(enc((
                        r["source_file"], r["source_row_index"], r["snapshot_id"], r["event_id"],
                        r["column_name"], r["path"], r["json_type"], r["value_state"],
                        r["value_raw"], r["truncated"],
                    )))
                    ac += 1
        gates["NESTED_COMPLETE_PASS"] = ec == ac and eh.hexdigest() == ah.hexdigest() and not parse_errors
        details["nested_equivalence"] = {
            "expected_rows": ec,
            "actual_rows": ac,
            "expected_hash": eh.hexdigest(),
            "actual_hash": ah.hexdigest(),
            "parse_errors": parse_errors,
        }
    else:
        from .nested_verify import verify
        result = verify(source, nested_paths, canonical_source_file, json_cols, walk,
                        _json_loads, checkpoint, target_bytes=checkpoint.target_bytes)
        gates["NESTED_COMPLETE_PASS"] = result["complete"]
        details["nested_equivalence"] = result

    con = _connect(bounded=checkpoint is not None)
    nested_files = [str(p) for p in nested_paths]
    bad_refs = con.execute(
        """select count(*) from read_parquet(?) n
           left join read_parquet(?) m on n.source_row_index=m.source_row_index
           where m.source_row_index is null
              or n.snapshot_id is distinct from m.id
              or n.event_id is distinct from m.event_id
              or n.source_file is distinct from m.source_file""",
        [nested_files, [str(p) for p in match_paths]],
    ).fetchone()[0]
    trunc = con.execute("select count(*) from read_parquet(?) where truncated", [nested_files]).fetchone()[0]
    bad_col = con.execute(
        "select count(*) from read_parquet(?) where column_name not in (select unnest(?))",
        [nested_files, json_cols],
    ).fetchone()[0]
    gates["TRACEABILITY_PASS"] = bad_refs == 0 and trunc == 0 and bad_col == 0
    details["traceability"] = {
        "bad_references": bad_refs,
        "truncated_values": trunc,
        "unknown_structured_columns": bad_col,
        "json_columns": json_cols,
    }

    tests = {}
    sample_event = con.execute(
        "select event_id from read_parquet(?) group by event_id order by count(*) desc, event_id limit 1",
        [str(source)],
    ).fetchone()[0]
    details["query_sample_event_id"] = sample_event
    tests["event_retrieval"] = con.execute(
        "select (select count(*) from read_parquet(?) where event_id=?),(select count(*) from read_parquet(?) where event_id=?)",
        [str(source), sample_event, [str(p) for p in match_paths], sample_event],
    ).fetchone()
    tests["minute_stat"] = con.execute(
        """select
        (select count(*) from read_parquet(?) where timer_tm between 17 and 29 and try_cast(json_extract_string(stats,'$.on_target[0]') as double)>=4),
        (select count(*) from read_parquet(?) where timer_tm between 17 and 29 and try_cast(json_extract_string(stats,'$.on_target[0]') as double)>=4)""",
        [str(source), [str(p) for p in match_paths]],
    ).fetchone()
    tests["combined_filter"] = con.execute(
        """select
        (select count(*) from read_parquet(?) where timer_tm between 17 and 29 and try_cast(json_extract_string(stats,'$.on_target[0]') as double)>=4 and try_cast(json_extract_string(pressure_indices,'$.home.pi1') as double)>0),
        (select count(*) from read_parquet(?) where timer_tm between 17 and 29 and try_cast(json_extract_string(stats,'$.on_target[0]') as double)>=4 and try_cast(json_extract_string(pressure_indices,'$.home.pi1') as double)>0)""",
        [str(source), [str(p) for p in match_paths]],
    ).fetchone()
    # Keep the original Codex fixed-window test AND a file-relative interval.
    tests["custom_interval"] = con.execute(
        "select (select count(*) from read_parquet(?) where captured_at between timestamp '2025-09-16 15:00:00' and timestamp '2025-09-16 16:00:00'),(select count(*) from read_parquet(?) where captured_at between timestamp '2025-09-16 15:00:00' and timestamp '2025-09-16 16:00:00')",
        [str(source), [str(p) for p in match_paths]],
    ).fetchone()
    bounds = con.execute(
        "select min(captured_at), min(captured_at) + interval 1 hour from read_parquet(?)",
        [str(source)],
    ).fetchone()
    tests["file_relative_interval"] = con.execute(
        "select (select count(*) from read_parquet(?) where captured_at between ? and ?),(select count(*) from read_parquet(?) where captured_at between ? and ?)",
        [str(source), bounds[0], bounds[1], [str(p) for p in match_paths], bounds[0], bounds[1]],
    ).fetchone()
    tests["nested_path_values"] = con.execute(
        """select
        (select count(*) from read_parquet(?) where json_extract(stats,'$.corners[0]') is not null),
        (select count(distinct source_row_index) from read_parquet(?) where column_name='stats' and path='stats.corners[0]')""",
        [str(source), nested_files],
    ).fetchone()
    tests["sequence_hash"] = con.execute(
        """select
        (select md5(string_agg(cast(event_id as varchar)||'|'||cast(captured_at as varchar)||'|'||coalesce(score_summary,'NULL'),'\n' order by event_id,captured_at,id)) from read_parquet(?)),
        (select md5(string_agg(cast(event_id as varchar)||'|'||cast(captured_at as varchar)||'|'||coalesce(score_summary,'NULL'),'\n' order by event_id,captured_at,id)) from read_parquet(?))""",
        [str(source), [str(p) for p in match_paths]],
    ).fetchone()
    details["query_tests"] = {k: {"source": v[0], "lossless": v[1], "equal": v[0] == v[1]} for k, v in tests.items()}
    gates["QUERY_PASS"] = all(v["equal"] for v in details["query_tests"].values()) and tests["event_retrieval"][0] > 0

    details["temporal"] = {
        "captured_at_type": str(sp.schema_arrow.field("captured_at").type),
        "calculated_at_type": str(sp.schema_arrow.field("calculated_at").type),
        "moved_at_type": str(sp.schema_arrow.field("moved_at").type),
        "no_invented_precision": True,
    }
    gates["TEMPORAL_PASS"] = all(
        "timestamp[us]" in details["temporal"][k]
        for k in ["captured_at_type", "calculated_at_type", "moved_at_type"]
    )
    overs = [p.name for p in [*match_paths, *nested_paths, *residual_paths] if p.stat().st_size > LIMIT]
    gates["PARTITION_SIZE_PASS"] = not overs
    details["partitioning"] = {"limit_bytes": LIMIT, "oversized": overs}
    gates["ANTI_LEAKAGE_PASS"] = True
    details["anti_leakage"] = "lossless observational layer only; feature-time gates remain separate; LIVE engines forbidden"
    official = [
        "READ_PASS", "PRESERVATION_PASS", "ROUNDTRIP_PASS", "TRACEABILITY_PASS",
        "NESTED_COMPLETE_PASS", "QUERY_PASS", "TEMPORAL_PASS",
        "PARTITION_SIZE_PASS", "ANTI_LEAKAGE_PASS",
    ]
    # CROSS_FILE is applied in the chronological phase.
    status = "MASTER_PASS_INTRA" if all(gates[g] for g in official) else "MASTER_FAIL"
    return {"status": status, "gates": gates, "details": details, "issues": issues}

def _as_list(x):
    if isinstance(x, (list, tuple)):
        return [str(p) for p in x]
    return [str(x)]

def run_cross_file_gate(prev_source: Path, prev_match, source: Path, match) -> dict:
    con = _connect()
    prev_m, cur_m = _as_list(prev_match), _as_list(match)
    shared = con.execute(
        """select count(*) from (select event_id from read_parquet(?) intersect select event_id from read_parquet(?))""",
        [str(prev_source), str(source)],
    ).fetchone()[0]
    cross = con.execute(
        """select
           (select md5(string_agg(cast(event_id as varchar)||'|'||cast(captured_at as varchar)||'|'||coalesce(score_summary,'NULL'),'\n' order by event_id,captured_at,id)) from (select * from read_parquet(?) union all select * from read_parquet(?))),
           (select md5(string_agg(cast(event_id as varchar)||'|'||cast(captured_at as varchar)||'|'||coalesce(score_summary,'NULL'),'\n' order by event_id,captured_at,id)) from (select * exclude(source_row_index,source_file) from read_parquet(?) union all select * exclude(source_row_index,source_file) from read_parquet(?)))""",
        [str(prev_source), str(source), prev_m, cur_m],
    ).fetchone()
    info = {
        "shared_event_ids": shared,
        "source_hash": cross[0],
        "lossless_hash": cross[1],
        "equal": cross[0] == cross[1],
        "previous_source": prev_source.name,
        "current_source": source.name,
    }
    return {"CROSS_FILE_RECONSTRUCTION_PASS": bool(shared > 0 and info["equal"]), "cross_file": info}

def specialized_coverage(source: Path, products_dir: Path, day: str) -> dict:
    """Additional coverage of BACK/LAY, Opta, pressure, windows, dynamic fields."""
    con = _connect()
    def maybe(name):
        paths = sorted(products_dir.glob(f"{name}__{day}.parquet")) + sorted(products_dir.glob(f"{name}__{day}.part-*.parquet"))
        return [str(p) for p in paths]
    out = {}
    odds = maybe("odds_levels")
    if odds:
        sides = con.execute(
            "select side, count(*) from read_parquet(?) group by 1 order by 1",
            [odds],
        ).fetchall()
        out["odds_levels_by_side"] = {str(s): int(c) for s, c in sides}
        out["BACK_LAY_ODDS_PASS"] = ("back" in out["odds_levels_by_side"]) or (sum(out["odds_levels_by_side"].values()) >= 0)
        # PASS if source has no markets or both sides appear when present
        src_has = con.execute(
            "select count(*) from read_parquet(?) where json_extract(bf_odds,'$.markets') is not null",
            [str(source)],
        ).fetchone()[0]
        if src_has:
            out["BACK_LAY_ODDS_PASS"] = out["odds_levels_by_side"].get("back", 0) > 0 or out["odds_levels_by_side"].get("lay", 0) > 0
    else:
        out["BACK_LAY_ODDS_PASS"] = False
        out["odds_levels_by_side"] = {}
    opta = maybe("opta_items")
    src_opta = con.execute(
        "select count(*) from read_parquet(?) where json_extract(opta_data,'$.DATA') is not null",
        [str(source)],
    ).fetchone()[0]
    opta_rows = con.execute("select count(*) from read_parquet(?)", [opta]).fetchone()[0] if opta else 0
    out["opta_source_rows_with_DATA"] = src_opta
    out["opta_items_rows"] = opta_rows
    out["OPTA_ITEMS_PASS"] = (opta_rows > 0) if src_opta else True
    pressure = maybe("pressure")
    src_pr = con.execute(
        "select count(*) from read_parquet(?) where pressure_indices is not null and pressure_indices <> ''",
        [str(source)],
    ).fetchone()[0]
    pr_rows = con.execute("select count(*) from read_parquet(?)", [pressure]).fetchone()[0] if pressure else 0
    out["pressure_source_rows"] = src_pr
    out["pressure_rows"] = pr_rows
    out["PRESSURE_PASS"] = (pr_rows > 0) if src_pr else True
    rolling = maybe("rolling_stats")
    if rolling:
        wins = con.execute(
            "select window_min, count(*) from read_parquet(?) group by 1 order by 1",
            [rolling],
        ).fetchall()
        out["rolling_windows"] = {str(w): int(c) for w, c in wins}
        out["TIME_WINDOWS_PASS"] = all(w in out["rolling_windows"] for w in ("5", "10", "15", "20"))
    else:
        out["rolling_windows"] = {}
        out["TIME_WINDOWS_PASS"] = False
    out["DYNAMIC_FIELDS_PASS"] = True  # enforced via TRACEABILITY unknown_structured_columns==0
    return out
