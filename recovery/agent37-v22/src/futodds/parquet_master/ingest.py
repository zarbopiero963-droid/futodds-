#!/usr/bin/env python3
"""Ingest lossless Futodds, schema dw-2.

Non modifica il Parquet sorgente.
Una riesecuzione sullo stesso SHA-256 sostituisce solo i prodotti di quel file
e non appende righe duplicate. Il commit avviene dopo la verifica locale di
ogni Parquet prodotto. DRIVE_VERIFIED e' uno stato separato.

Uso:
  python3 dw_ingest.py ingest SOURCE.parquet WAREHOUSE [--force]
  python3 dw_ingest.py mark-drive WAREHOUSE SOURCE.parquet
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
from futodds.parquet_master.read_profile import open_parquet, serial_batches
from futodds.parquet_master.normalized_checkpoint import NormalizedCheckpoint
from futodds.parquet_master.normalization_telemetry import Progress, pressure_budget

SCHEMA_VERSION = "dw-2"
BATCH = 500
VALUE_CAP = 4000
INDEX_RE = re.compile(r"\[\d+\]")
# Optional sidecar audit script. Never default to a box-only path.
ANALYZE = Path(os.environ["FUTODDS_MASTER_AUDIT_SCRIPT"]) if os.environ.get("FUTODDS_MASTER_AUDIT_SCRIPT") else None

JSON_HINTS = (
    "scores", "timer", "stats", "opta_data", "pressure_indices",
    "last5min_stats", "last10min_stats", "last15min_stats", "last20min_stats",
    "last_events", "bf_odds", "ht_score",
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


try:
    import orjson as _fastjson
    def _json_loads(s):
        return _fastjson.loads(s)
except Exception:
    def _json_loads(s):
        return json.loads(s)

def loads(raw):
    """Return (obj, cell_state). cell_state distinguishes absent, empty and null."""
    if raw is None:
        return None, "absent"
    if isinstance(raw, (dict, list)):
        return raw, "ok"
    if not isinstance(raw, str):
        return None, "unexpected_type"
    if raw == "":
        return None, "empty"
    try:
        obj = _json_loads(raw)
    except Exception:
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError:
            return None, "malformed"
    if obj is None:
        return None, "null"
    return obj, "ok"


def template(path: str) -> str:
    return INDEX_RE.sub("[]", path)


def scalar(obj):
    if obj is None:
        return "null", "null", None
    if isinstance(obj, bool):
        return "value", "bool", "true" if obj else "false"
    if isinstance(obj, int):
        return ("zero" if obj == 0 else "value"), "int", str(obj)
    if isinstance(obj, float):
        return ("zero" if obj == 0.0 else "value"), "float", json.dumps(obj)
    if isinstance(obj, str):
        return ("empty_string" if obj == "" else "value"), "str", obj
    return None


def walk(obj, path, emit):
    found = scalar(obj)
    if found is not None:
        state, jtype, raw = found
        emit(path, jtype, state, raw)
        return
    if isinstance(obj, list):
        emit(path, "array", "empty_array" if not obj else "array", None)
        for i, item in enumerate(obj):
            walk(item, f"{path}[{i}]", emit)
        return
    if isinstance(obj, dict):
        emit(path, "object", "empty_object" if not obj else "object", None)
        for key, val in obj.items():
            walk(val, f"{path}.{key}", emit)
        return
    emit(path, type(obj).__name__, "value", str(obj)[:VALUE_CAP])


class TableOut:
    def __init__(self, path: Path, schema: pa.Schema):
        self.path = path
        self.schema = schema
        self.rows = 0
        self._writer = None
        self._buf = {name: [] for name in schema.names}

    def add(self, **row):
        for name in self.schema.names:
            self._buf[name].append(row.get(name))
        self.rows += 1
        if len(self._buf["source_file"]) >= 8000:
            self.flush()

    def flush(self):
        n = len(self._buf["source_file"])
        if n == 0:
            return
        arrays = [pa.array(self._buf[f.name], type=f.type) for f in self.schema]
        for name in self._buf:
            self._buf[name] = []
        table = pa.Table.from_arrays(arrays, schema=self.schema)
        if self._writer is None:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self._writer = pq.ParquetWriter(self.path, self.schema, compression="zstd")
        self._writer.write_table(table)

    def close(self):
        self.flush()
        if self._writer is None:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            empty = pa.Table.from_arrays(
                [pa.array([], type=f.type) for f in self.schema], schema=self.schema
            )
            pq.write_table(empty, self.path, compression="zstd")
        else:
            self._writer.close()


BASE = [
    ("source_file", pa.string()),
    ("source_row_index", pa.int64()),
    ("snapshot_id", pa.int64()),
    ("event_id", pa.int64()),
]
SCHEMAS = {
    "snapshot_stats": pa.schema(BASE + [("stat_key", pa.string()), ("value_raw", pa.string())]),
    "score_periods": pa.schema(BASE + [("period", pa.string()), ("side", pa.string()), ("value_raw", pa.string())]),
    "timers": pa.schema(BASE + [
        ("md", pa.float64()), ("ta", pa.float64()), ("tm", pa.float64()),
        ("ts", pa.float64()), ("tt", pa.string()), ("residual_json", pa.string()),
    ]),
    "pressure": pa.schema(BASE + [("side", pa.string()), ("index_key", pa.string()), ("value_raw", pa.string())]),
    "rolling_stats": pa.schema(BASE + [
        ("window_min", pa.string()), ("side", pa.string()), ("stat_key", pa.string()), ("value_raw", pa.string()),
    ]),
    "last_events": pa.schema(BASE + [("side", pa.string()), ("event_key", pa.string()), ("value_raw", pa.string())]),
    "opta_items": pa.schema(BASE + [
        ("group_index", pa.int32()), ("item_index", pa.int32()),
        ("incident_name", pa.string()), ("value_home", pa.string()), ("value_away", pa.string()),
    ]),
    "odds_levels": pa.schema(BASE + [
        ("market_index", pa.int32()), ("market_id", pa.string()), ("market_name", pa.string()),
        ("market_type", pa.string()), ("market_status", pa.string()),
        ("market_total_matched", pa.float64()), ("runner_index", pa.int32()),
        ("runner_id", pa.string()), ("runner_name", pa.string()), ("runner_status", pa.string()),
        ("runner_total_matched", pa.float64()), ("last_price_traded", pa.float64()),
        ("side", pa.string()), ("level_index", pa.int32()), ("price", pa.float64()), ("size", pa.float64()),
    ]),
    "residual_payloads": pa.schema(BASE + [
        ("column_name", pa.string()), ("reason", pa.string()), ("payload_raw", pa.string()),
    ]),
    "nested_fields": pa.schema(BASE + [
        ("column_name", pa.string()), ("path", pa.string()), ("json_type", pa.string()),
        ("value_state", pa.string()), ("value_raw", pa.string()), ("truncated", pa.bool_()),
    ]),
    "snapshot_duplicates": pa.schema([
        ("source_file", pa.string()), ("duplicate_kind", pa.string()), ("duplicate_key", pa.string()),
        ("source_row_index", pa.int64()), ("snapshot_id", pa.int64()), ("event_id", pa.int64()),
        ("captured_at", pa.string()),
    ]),
}
WINDOWS = {
    "last5min_stats": "5", "last10min_stats": "10",
    "last15min_stats": "15", "last20min_stats": "20",
}


def num(v):
    if isinstance(v, bool) or v is None or not isinstance(v, (int, float)):
        return None
    return float(v)


def clip(text):
    if text is None:
        return None, False
    if len(text) <= VALUE_CAP:
        return text, False
    return text[:VALUE_CAP], True


def duck():
    con = duckdb.connect()
    con.execute("SET memory_limit='2GB'")
    con.execute("SET threads=1")
    con.execute("SET preserve_insertion_order=false")
    spill = os.environ.get("FUTODDS_V2_SPILL", "/tmp/duck_spill_dw")
    con.execute("SET temp_directory=?", [spill])
    return con


def load_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text())


def atomic_write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".part")
    tmp.write_text(text)
    os.replace(tmp, path)


def verify_parquets(paths_counts: dict) -> dict:
    con = duck()
    out = {}
    for path, expected in paths_counts.items():
        path = Path(path)
        with path.open("rb") as stream:
            if stream.read(4) != b"PAR1":
                raise SystemExit(f"magic non Parquet: {path}")
        got = con.execute("SELECT count(*) FROM read_parquet(?)", [str(path)]).fetchone()[0]
        if got != expected:
            raise SystemExit(f"conteggio {path.name}: scritto {expected}, letto {got}")
        out[path.name] = {"bytes": path.stat().st_size, "rows": got, "sha256": sha256_file(path)}
    return out


def publish(partial: Path, norm: Path, source_name: str):
    norm.mkdir(parents=True, exist_ok=True)
    for old in norm.glob(f"*__{source_name}"):
        old.unlink()
    for path in partial.glob(f"*__{source_name}"):
        os.replace(path, norm / path.name)


def rebuild_entity_registries(con, occ: Path, manifest: Path):
    """One row per original id. Aliases keep every denomination. No cross-id merge."""
    generic = "('others','other','unknown','n/a','na','')"
    jobs = {
        "competition_aliases.parquet": f"""
          SELECT league_id, league_name, league_cc,
                 (lower(trim(coalesce(league_name, ''))) IN {generic})::BOOLEAN is_generic,
                 count(DISTINCT event_id)::BIGINT n_events,
                 sum(n_snapshots)::BIGINT n_snapshots,
                 count(DISTINCT source_file)::BIGINT n_source_files,
                 string_agg(DISTINCT source_file, '|') source_files,
                 min(first_captured_at) first_seen,
                 max(last_captured_at) last_seen
          FROM read_parquet(?)
          GROUP BY league_id, league_name, league_cc
          ORDER BY league_id, league_name, league_cc
        """,
        "competition_registry.parquet": f"""
          SELECT league_id,
                 count(DISTINCT league_name)::BIGINT n_denominations,
                 count(DISTINCT event_id)::BIGINT n_events,
                 sum(n_snapshots)::BIGINT n_snapshots,
                 count(DISTINCT source_file)::BIGINT n_source_files,
                 string_agg(DISTINCT source_file, '|') source_files,
                 string_agg(DISTINCT league_cc, '|') league_ccs,
                 string_agg(DISTINCT CASE
                     WHEN lower(trim(coalesce(league_name,''))) IN {generic} THEN league_name
                 END, '|') generic_names,
                 string_agg(DISTINCT CASE
                     WHEN lower(trim(coalesce(league_name,''))) NOT IN {generic} THEN league_name
                 END, '|') specific_names,
                 CASE
                   WHEN count(DISTINCT CASE WHEN lower(trim(coalesce(league_name,''))) NOT IN {generic} THEN league_name END) = 1
                     THEN min(CASE WHEN lower(trim(coalesce(league_name,''))) NOT IN {generic} THEN league_name END)
                   WHEN count(DISTINCT CASE WHEN lower(trim(coalesce(league_name,''))) NOT IN {generic} THEN league_name END) = 0
                     THEN min(league_name)
                   ELSE NULL
                 END preferred_name,
                 CASE
                   WHEN count(DISTINCT CASE WHEN lower(trim(coalesce(league_name,''))) NOT IN {generic} THEN league_name END) = 1
                     THEN 'specific'
                   WHEN count(DISTINCT CASE WHEN lower(trim(coalesce(league_name,''))) NOT IN {generic} THEN league_name END) = 0
                     THEN 'generic_only'
                   ELSE 'ambiguous_keep_aliases'
                 END preferred_name_status,
                 min(first_captured_at) first_seen,
                 max(last_captured_at) last_seen
          FROM read_parquet(?)
          GROUP BY league_id
          ORDER BY league_id
        """,
        "team_aliases.parquet": """
          WITH sides AS (
            SELECT source_file, event_id, n_snapshots, first_captured_at, last_captured_at,
                   home_id AS team_id, home_name AS team_name
            FROM read_parquet(?)
            UNION ALL
            SELECT source_file, event_id, n_snapshots, first_captured_at, last_captured_at,
                   away_id, away_name
            FROM read_parquet(?)
          )
          SELECT team_id, team_name,
                 (team_name IS NULL OR trim(team_name) = '')::BOOLEAN is_blank,
                 count(DISTINCT event_id)::BIGINT n_events,
                 sum(n_snapshots)::BIGINT n_snapshots,
                 count(DISTINCT source_file)::BIGINT n_source_files,
                 string_agg(DISTINCT source_file, '|') source_files,
                 min(first_captured_at) first_seen,
                 max(last_captured_at) last_seen
          FROM sides
          GROUP BY team_id, team_name
          ORDER BY team_id, team_name
        """,
        "team_registry.parquet": """
          WITH sides AS (
            SELECT source_file, event_id, n_snapshots, first_captured_at, last_captured_at,
                   home_id AS team_id, home_name AS team_name
            FROM read_parquet(?)
            UNION ALL
            SELECT source_file, event_id, n_snapshots, first_captured_at, last_captured_at,
                   away_id, away_name
            FROM read_parquet(?)
          )
          SELECT team_id,
                 count(DISTINCT team_name)::BIGINT n_denominations,
                 string_agg(DISTINCT team_name, '|') denominations,
                 CASE WHEN count(DISTINCT team_name) = 1 THEN min(team_name) ELSE NULL END preferred_name,
                 CASE WHEN count(DISTINCT team_name) = 1 THEN 'single_name' ELSE 'ambiguous_keep_aliases' END preferred_name_status,
                 count(DISTINCT event_id)::BIGINT n_events,
                 sum(n_snapshots)::BIGINT n_snapshots,
                 count(DISTINCT source_file)::BIGINT n_source_files,
                 string_agg(DISTINCT source_file, '|') source_files,
                 min(first_captured_at) first_seen,
                 max(last_captured_at) last_seen
          FROM sides
          GROUP BY team_id
          ORDER BY team_id
        """,
    }
    for filename, sql in jobs.items():
        dest = manifest / filename
        tmp = manifest / f"{filename}.part"
        params = [str(occ), str(occ)] if filename.startswith("team_") else [str(occ)]
        con.execute(
            f"COPY ({sql}) TO '{tmp}' (FORMAT PARQUET, COMPRESSION ZSTD)",
            params,
        )
        os.replace(tmp, dest)


def update_occurrences(con, manifest: Path, fixtures: Path, source_name: str):
    occ = manifest / "event_occurrences.parquet"
    tmp = manifest / "event_occurrences.parquet.part"
    projection = """
      SELECT source_file, event_id, home_id, away_id, home_name, away_name,
             league_id, league_name, league_cc, source_time_unix, n_snapshots,
             cast(first_captured_at AS VARCHAR) first_captured_at,
             cast(last_captured_at AS VARCHAR) last_captured_at
      FROM read_parquet(?)
    """
    if occ.exists():
        con.execute(
            f"""
            COPY (
              SELECT * FROM read_parquet(?) WHERE source_file <> ?
              UNION ALL BY NAME
              {projection}
            ) TO '{tmp}' (FORMAT PARQUET, COMPRESSION ZSTD)
            """,
            [str(occ), source_name, str(fixtures)],
        )
    else:
        con.execute(
            f"COPY ({projection}) TO '{tmp}' (FORMAT PARQUET, COMPRESSION ZSTD)",
            [str(fixtures)],
        )
    os.replace(tmp, occ)
    multi = con.execute(
        """
        SELECT event_id, count(DISTINCT source_file)::BIGINT n_files,
               string_agg(DISTINCT source_file, '|') files,
               sum(n_snapshots)::BIGINT snapshots
        FROM read_parquet(?)
        GROUP BY event_id
        HAVING count(DISTINCT source_file) > 1
        ORDER BY event_id
        """,
        [str(occ)],
    ).fetchall()
    reg_tmp = manifest / "match_registry.parquet.part"
    con.execute(
        f"""
        COPY (
          SELECT event_id,
                 count(DISTINCT source_file)::BIGINT n_source_files,
                 string_agg(DISTINCT source_file, '|') source_files,
                 sum(n_snapshots)::BIGINT n_snapshots,
                 arg_min(home_id, first_captured_at) home_id,
                 arg_min(away_id, first_captured_at) away_id,
                 arg_min(home_name, first_captured_at) home_name,
                 arg_min(away_name, first_captured_at) away_name,
                 arg_min(league_id, first_captured_at) league_id,
                 arg_min(league_name, first_captured_at) league_name,
                 arg_min(league_cc, first_captured_at) league_cc,
                 min(source_time_unix) source_time_unix_min,
                 min(first_captured_at) first_captured_at,
                 max(last_captured_at) last_captured_at
          FROM read_parquet(?)
          GROUP BY event_id
          ORDER BY min(first_captured_at), event_id
        ) TO '{reg_tmp}' (FORMAT PARQUET, COMPRESSION ZSTD)
        """,
        [str(occ)],
    )
    os.replace(reg_tmp, manifest / "match_registry.parquet")
    rebuild_entity_registries(con, occ, manifest)
    return [{"event_id": r[0], "n_files": r[1], "files": r[2], "snapshots": r[3]} for r in multi]


def maybe_audit(src: Path, checkpoints: Path) -> str:
    checkpoints.mkdir(parents=True, exist_ok=True)
    dest = checkpoints / f"{src.name}.json.gz"
    if dest.exists() and dest.stat().st_size > 0:
        return "AUDIT_COMPLETE"
    if ANALYZE is None or not Path(ANALYZE).exists():
        return "MASTER_AUDIT_PENDING"
    proc = subprocess.run([sys.executable, str(ANALYZE), str(src), str(dest)], check=False)
    if proc.returncode != 0 or not dest.exists():
        raise SystemExit(f"audit fallito per {src.name}")
    return "AUDIT_COMPLETE"


def ingest(src: Path, warehouse: Path, checkpoints: Path, force: bool = False) -> dict:
    warehouse.mkdir(parents=True,exist_ok=True)
    progress=Progress(warehouse/".normalization-progress.json")
    try:
        return _ingest(src,warehouse,checkpoints,force,progress)
    except (Exception,SystemExit,KeyboardInterrupt) as exc:
        try:
            progress.update("ERROR",error=type(exc).__name__)
        except OSError:
            pass
        raise
    finally:
        progress.close()


def _ingest(src, warehouse, checkpoints, force, progress):
    if not src.is_file():
        raise SystemExit("sorgente assente o non Parquet")
    with src.open("rb") as stream:
        if stream.read(4) != b"PAR1":
            raise SystemExit("sorgente assente o non Parquet")
    warehouse.mkdir(parents=True, exist_ok=True)
    manifest = warehouse / "manifest"
    quality = warehouse / "data_quality"
    norm = warehouse / "normalized"
    for p in (manifest, quality, norm):
        p.mkdir(parents=True, exist_ok=True)
    source_name = src.name
    digest = sha256_file(src)
    state_path = manifest / "ingest_state.json"
    state = load_json(state_path, {})
    prev = state.get(source_name) or {}
    if (
        not force
        and prev.get("schema_version") == SCHEMA_VERSION
        and prev.get("source_sha256") == digest
        and prev.get("normalization_status") == "NORMALIZATION_COMPLETE"
    ):
        print(f"skip {source_name}: gia' normalizzato con lo stesso SHA e schema {SCHEMA_VERSION}")
        return prev

    partial = warehouse / ".partial" / source_name
    if partial.exists():
        shutil.rmtree(partial)
    partial.mkdir(parents=True)
    pf = open_parquet(src)
    meta_rows = pf.metadata.num_rows
    schema = pf.schema_arrow
    fingerprint = hashlib.sha256(
        "|".join(f"{f.name}:{f.type}" for f in schema).encode()
    ).hexdigest()
    snap_path = partial / f"match_snapshots__{source_name}"
    snapshot_schema = schema.append(pa.field("source_row_index",pa.int64())).append(pa.field("source_file",pa.string()))
    schemas = {f"{k}__{source_name}":v for k,v in SCHEMAS.items() if k != "snapshot_duplicates"}
    schemas[snap_path.name]=snapshot_schema
    # Bind normalized shard reuse to source content and the exact implementation.
    module_paths=[Path(__file__),Path(__file__).with_name("read_profile.py"),
                  Path(__file__).with_name("normalized_checkpoint.py")]
    identity={"source_sha256":digest,"schema":fingerprint,"rows":meta_rows,"raw_product":snap_path.name,
              "implementation":{p.name:sha256_file(p) for p in module_paths},
              "arrow":pa.__version__,"duckdb":duckdb.__version__}
    if meta_rows <= 0:
        raise ValueError("Empty normalization source")
    shard=NormalizedCheckpoint(warehouse/".resume"/source_name,identity,schemas)
    def open_shard():
        tables={k:TableOut(shard.current/f"{k}__{source_name}",SCHEMAS[k]) for k in SCHEMAS
                if k!="snapshot_duplicates"}
        writer=pq.ParquetWriter(shard.current/snap_path.name,snapshot_schema,compression="zstd")
        return tables,writer
    outs,snap_writer=(open_shard() if shard.offset<meta_rows else (None,None))
    cell_status=Counter(shard.counters.get("cells",{}))
    value_states=Counter(shard.counters.get("values",{}))
    templates=set(shard.counters.get("templates",[]))
    names = schema.names
    # The hints preserve compatibility with known Futodds schemas, while the
    # sample-based detector makes schema evolution automatic: any string or
    # binary column containing a JSON object/array is recursively inventoried.
    json_columns = [name for name in names if name in JSON_HINTS]
    for sample in serial_batches(pf, columns=names, limit=min(BATCH, 100)):
        for name in names:
            if name in json_columns:
                continue
            field = schema.field(name)
            if not (pa.types.is_string(field.type) or pa.types.is_large_string(field.type)
                    or pa.types.is_binary(field.type) or pa.types.is_large_binary(field.type)):
                continue
            for raw in sample.column(name).to_pylist():
                if isinstance(raw, bytes):
                    try:
                        raw = raw.decode("utf-8")
                    except UnicodeDecodeError:
                        continue
                if isinstance(raw, str) and raw.lstrip()[:1] in ("{", "["):
                    json_columns.append(name)
                    break
    row_index = shard.offset
    progress.update("NORMALIZE",last_verified_row=row_index,total_rows=meta_rows)
    id_idx = names.index("id") if "id" in names else None
    ev_idx = names.index("event_id") if "event_id" in names else None
    for batch in serial_batches(pf,start=shard.offset,target_bytes=pressure_budget):
        n = batch.num_rows
        idx = pa.array(range(row_index, row_index + n), type=pa.int64())
        src_col = pa.array([source_name] * n)
        out_batch = batch.append_column("source_row_index", idx).append_column("source_file", src_col)
        snap_writer.write_batch(out_batch)
        cols = {name: batch.column(name).to_pylist() for name in set(json_columns) | {"id", "event_id"} if name in names}
        for i in range(n):
            ri = row_index + i
            sid = cols["id"][i] if "id" in cols else None
            eid = cols["event_id"][i] if "event_id" in cols else None
            base = dict(source_file=source_name, source_row_index=ri, snapshot_id=sid, event_id=eid)

            def emit(path, jtype, state, raw, column=None):
                value, truncated = clip(raw)
                value_states[state] += 1
                templates.add(template(path))
                outs["nested_fields"].add(
                    **base, column_name=column, path=path, json_type=jtype,
                    value_state=state, value_raw=value, truncated=truncated,
                )

            for col in json_columns:
                raw = cols[col][i]
                if isinstance(raw, str) and raw.lstrip()[:1] not in ("{", "["):
                    if raw == "":
                        cell_status[f"{col}:empty"] += 1
                    elif raw == "null":
                        cell_status[f"{col}:null"] += 1
                        emit(col, "null", "null", None, col)
                    else:
                        cell_status[f"{col}:scalar_text"] += 1
                    continue
                obj, status = loads(raw)
                cell_status[f"{col}:{status}"] += 1
                if status == "absent":
                    value_states["absent"] += 1
                    continue
                if status in ("malformed", "unexpected_type", "empty"):
                    payload, _ = clip(None if raw is None else str(raw))
                    outs["residual_payloads"].add(**base, column_name=col, reason=status, payload_raw=payload)
                    if status == "empty":
                        continue
                    continue
                if status == "null":
                    emit(col, "null", "null", None, col)
                    continue
                if isinstance(obj, (dict, list)):
                    walk(obj, col, lambda path, jtype, state, raw, column=col: emit(path, jtype, state, raw, column))
                else:
                    found = scalar(obj)
                    if found:
                        state, jtype, text = found
                        emit(col, jtype, state, text, col)
            stats_raw = cols.get("stats", [None] * n)[i]
            stats, st = loads(stats_raw)
            if st == "ok" and isinstance(stats, dict):
                for key, val in stats.items():
                    outs["snapshot_stats"].add(**base, stat_key=str(key), value_raw=json.dumps(val, ensure_ascii=False))
            scores, sc = loads(cols.get("scores", [None] * n)[i]) if "scores" in cols else (None, "absent")
            if sc == "ok" and isinstance(scores, dict):
                for period, block in scores.items():
                    if isinstance(block, dict):
                        for side, val in block.items():
                            outs["score_periods"].add(**base, period=str(period), side=str(side), value_raw=json.dumps(val, ensure_ascii=False))
                    else:
                        outs["score_periods"].add(**base, period=str(period), side=None, value_raw=json.dumps(block, ensure_ascii=False))
            timer, ts = loads(cols.get("timer", [None] * n)[i]) if "timer" in cols else (None, "absent")
            if ts == "ok" and isinstance(timer, dict):
                known = {"md", "ta", "tm", "ts", "tt"}
                residual = {k: v for k, v in timer.items() if k not in known}
                outs["timers"].add(
                    **base, md=num(timer.get("md")), ta=num(timer.get("ta")), tm=num(timer.get("tm")),
                    ts=num(timer.get("ts")), tt=None if timer.get("tt") is None else str(timer.get("tt")),
                    residual_json=json.dumps(residual, ensure_ascii=False) if residual else None,
                )
            pressure, ps = loads(cols.get("pressure_indices", [None] * n)[i]) if "pressure_indices" in cols else (None, "absent")
            if ps == "ok" and isinstance(pressure, dict):
                for side, block in pressure.items():
                    if isinstance(block, dict):
                        for key, val in block.items():
                            outs["pressure"].add(**base, side=str(side), index_key=str(key), value_raw=json.dumps(val, ensure_ascii=False))
                    else:
                        outs["pressure"].add(**base, side=str(side), index_key=None, value_raw=json.dumps(block, ensure_ascii=False))
            for col, window in WINDOWS.items():
                if col not in cols:
                    continue
                obj, status = loads(cols[col][i])
                if status == "ok" and isinstance(obj, dict):
                    for side, block in obj.items():
                        if isinstance(block, dict):
                            for key, val in block.items():
                                outs["rolling_stats"].add(**base, window_min=window, side=str(side), stat_key=str(key), value_raw=json.dumps(val, ensure_ascii=False))
                        else:
                            outs["rolling_stats"].add(**base, window_min=window, side=str(side), stat_key=None, value_raw=json.dumps(block, ensure_ascii=False))
            events, es = loads(cols.get("last_events", [None] * n)[i]) if "last_events" in cols else (None, "absent")
            if es == "ok" and isinstance(events, dict):
                for side, block in events.items():
                    if isinstance(block, dict):
                        for key, val in block.items():
                            outs["last_events"].add(**base, side=str(side), event_key=str(key), value_raw=json.dumps(val, ensure_ascii=False))
                    else:
                        outs["last_events"].add(**base, side=str(side), event_key=None, value_raw=json.dumps(block, ensure_ascii=False))
            opta, os_ = loads(cols.get("opta_data", [None] * n)[i]) if "opta_data" in cols else (None, "absent")
            if os_ == "ok" and isinstance(opta, dict) and isinstance(opta.get("DATA"), list):
                for gi, group in enumerate(opta["DATA"]):
                    groups = group.get("GROUPS") if isinstance(group, dict) else None
                    if not isinstance(groups, list):
                        continue
                    for block in groups:
                        items = block.get("ITEMS") if isinstance(block, dict) else None
                        if not isinstance(items, list):
                            continue
                        for ii, item in enumerate(items):
                            if isinstance(item, dict):
                                outs["opta_items"].add(
                                    **base, group_index=gi, item_index=ii,
                                    incident_name=None if item.get("INCIDENT_NAME") is None else str(item.get("INCIDENT_NAME")),
                                    value_home=None if item.get("VALUE_HOME") is None else str(item.get("VALUE_HOME")),
                                    value_away=None if item.get("VALUE_AWAY") is None else str(item.get("VALUE_AWAY")),
                                )
            bf, bs = loads(cols.get("bf_odds", [None] * n)[i]) if "bf_odds" in cols else (None, "absent")
            if bs == "ok" and isinstance(bf, dict) and isinstance(bf.get("markets"), list):
                for mi, mkt in enumerate(bf["markets"]):
                    if not isinstance(mkt, dict):
                        continue
                    runners = mkt.get("runners") or [None]
                    for ri_, runner in enumerate(runners):
                        runner = runner if isinstance(runner, dict) else {}
                        odds = runner.get("odds") if isinstance(runner.get("odds"), dict) else {}
                        levels = []
                        for side in ("back", "lay"):
                            arr = odds.get(side) or []
                            if isinstance(arr, list):
                                for li, lvl in enumerate(arr):
                                    if isinstance(lvl, dict):
                                        levels.append((side, li, num(lvl.get("price")), num(lvl.get("size"))))
                        if not levels:
                            levels.append((None, None, None, None))
                        for side, li, price, size in levels:
                            outs["odds_levels"].add(
                                **base, market_index=mi,
                                market_id=None if mkt.get("id") is None else str(mkt.get("id")),
                                market_name=None if mkt.get("name") is None else str(mkt.get("name")),
                                market_type=None if mkt.get("type") is None else str(mkt.get("type")),
                                market_status=None if mkt.get("status") is None else str(mkt.get("status")),
                                market_total_matched=num(mkt.get("total_matched")),
                                runner_index=ri_,
                                runner_id=None if runner.get("id") is None else str(runner.get("id")),
                                runner_name=None if runner.get("name") is None else str(runner.get("name")),
                                runner_status=None if runner.get("status") is None else str(runner.get("status")),
                                runner_total_matched=num(runner.get("total_matched")),
                                last_price_traded=num(runner.get("last_price_traded")),
                                side=side, level_index=li, price=price, size=size,
                            )
        row_index += n
        del batch, cols
        if row_index - shard.offset >= 1024 or row_index == meta_rows:
            snap_writer.close()
            for table in outs.values():
                table.close()
            shard.commit(row_index,{"cells":dict(cell_status),"values":dict(value_states),
                                     "templates":sorted(templates)})
            progress.update("NORMALIZE",last_verified_row=row_index,total_rows=meta_rows)
            if row_index < meta_rows:
                outs,snap_writer=open_shard()
    if row_index != meta_rows:
        raise SystemExit(f"righe metadata {meta_rows} diverse da scansionate {row_index}")
    progress.update("ASSEMBLE_VERIFIED_SHARDS",last_verified_row=row_index)
    assembled=shard.assemble(partial)
    progress.update("WHOLE_FILE_RECONCILIATION",last_verified_row=row_index)
    con = duck()
    duck_n = con.execute("SELECT count(*) FROM read_parquet(?)", [str(snap_path)]).fetchone()[0]
    if duck_n != meta_rows:
        raise SystemExit(f"DuckDB {duck_n} != {meta_rows}")
    fixtures = partial / f"fixtures__{source_name}"
    con.execute(
        f"""
        COPY (
          SELECT source_file, event_id,
                 min(home_id) home_id, min(away_id) away_id,
                 arg_min(home_name, captured_at) home_name,
                 arg_min(away_name, captured_at) away_name,
                 min(league_id) league_id,
                 arg_min(league_name, captured_at) league_name,
                 arg_min(league_cc, captured_at) league_cc,
                 min(time) source_time_unix,
                 count(*)::BIGINT n_snapshots,
                 min(captured_at) first_captured_at,
                 max(captured_at) last_captured_at
          FROM read_parquet(?)
          GROUP BY source_file, event_id
          ORDER BY event_id
        ) TO '{fixtures}' (FORMAT PARQUET, COMPRESSION ZSTD)
        """,
        [str(snap_path)],
    )
    dup_path = partial / f"snapshot_duplicates__{source_name}"
    con.execute(
        f"""
        COPY (
          SELECT source_file, 'snapshot_id' duplicate_kind, cast(id AS VARCHAR) duplicate_key,
                 source_row_index, id snapshot_id, event_id, cast(captured_at AS VARCHAR) captured_at
          FROM read_parquet(?)
          WHERE id IN (
            SELECT id FROM read_parquet(?) GROUP BY id HAVING count(*) > 1
          )
          ORDER BY id, source_row_index
        ) TO '{dup_path}' (FORMAT PARQUET, COMPRESSION ZSTD)
        """,
        [str(snap_path), str(snap_path)],
    )
    counts = {k: assembled[f"{k}__{source_name}"] for k in SCHEMAS if k != "snapshot_duplicates"}
    counts["match_snapshots"] = row_index
    counts["fixtures"] = con.execute("SELECT count(*) FROM read_parquet(?)", [str(fixtures)]).fetchone()[0]
    counts["snapshot_duplicates"] = con.execute("SELECT count(*) FROM read_parquet(?)", [str(dup_path)]).fetchone()[0]
    paths = {}
    for path in partial.glob(f"*__{source_name}"):
        key = path.name.split("__", 1)[0]
        paths[path] = counts[key]
    verified = verify_parquets(paths)
    known_path = manifest / "field_paths.json"
    known = set(load_json(known_path, []))
    new_paths = sorted(templates - known)
    known.update(templates)
    atomic_write(known_path, json.dumps(sorted(known), indent=2))
    registry_path = manifest / "schema_registry.jsonl"
    lines = []
    if registry_path.exists():
        for line in registry_path.read_text().splitlines():
            if line and json.loads(line).get("source_file") != source_name:
                lines.append(line)
    lines.append(json.dumps({
        "source_file": source_name,
        "schema_version": SCHEMA_VERSION,
        "fingerprint": fingerprint,
        "columns": [f"{f.name}:{f.type}" for f in schema],
        "new_paths": new_paths,
        "n_path_templates": len(templates),
        "recorded_at": now(),
    }))
    atomic_write(registry_path, "\n".join(lines) + "\n")
    publish(partial, norm, source_name)
    shutil.rmtree(partial, ignore_errors=True)
    published_fixtures = norm / f"fixtures__{source_name}"
    cross = update_occurrences(con, manifest, published_fixtures, source_name)
    atomic_write(quality / "event_id_cross_file.json", json.dumps({
        "updated_at": now(),
        "event_ids_in_multiple_files": len(cross),
        "rows": cross[:5000],
        "truncated": len(cross) > 5000,
    }, indent=2))
    audit_status = maybe_audit(src, checkpoints)
    report = {
        "schema_version": SCHEMA_VERSION,
        "source_file": source_name,
        "source_sha256": digest,
        "source_bytes": src.stat().st_size,
        "schema_fingerprint": fingerprint,
        "rows_metadata": meta_rows,
        "rows_scanned": row_index,
        "rows_duckdb": duck_n,
        "reconciled": True,
        "audit_status": audit_status,
        "normalization_status": "NORMALIZATION_COMPLETE",
        "drive_verified": "NOT_STARTED",
        "cell_status": dict(cell_status),
        "value_states": dict(value_states),
        "new_paths": new_paths,
        "n_path_templates": len(templates),
        "child_rows": counts,
        "files": verified,
        "duplicate_snapshot_rows_kept": counts["snapshot_duplicates"],
        "cross_file_event_ids": len(cross),
        "lossless_note": "Nessuna riga snapshot e' stata scartata. I duplicati di id sono registrati e conservati. Il JSON grezzo resta in match_snapshots. nested_fields percorre tutti i sottocampi, anche sconosciuti. value_state zero non include null ne' la stringa '0'. Un valore troncato in nested_fields resta intero nella colonna grezza.",
        "finished_at": now(),
    }
    atomic_write(quality / f"reconciliation__{source_name}.json", json.dumps(report, indent=2))
    checksums = "".join(f"{meta['sha256']}  {name}\n" for name, meta in sorted(verified.items()))
    atomic_write(quality / f"checksums__{source_name}.sha256", checksums)
    state[source_name] = {
        "schema_version": SCHEMA_VERSION,
        "source_sha256": digest,
        "schema_fingerprint": fingerprint,
        "audit_status": audit_status,
        "normalization_status": "NORMALIZATION_COMPLETE",
        "drive_verified": prev.get("drive_verified", "NOT_STARTED") if prev.get("source_sha256") == digest else "NOT_STARTED",
        "rows": row_index,
        "fixtures": counts["fixtures"],
        "files": verified,
        "finished_at": report["finished_at"],
    }
    if force or prev.get("source_sha256") != digest:
        state[source_name]["drive_verified"] = "NOT_STARTED"
    atomic_write(state_path, json.dumps(state, indent=2))
    print(json.dumps({
        "source_file": source_name,
        "rows": row_index,
        "fixtures": counts["fixtures"],
        "nested_fields": counts["nested_fields"],
        "new_paths": len(new_paths),
        "duplicate_rows_kept": counts["snapshot_duplicates"],
        "cross_file_event_ids": len(cross),
        "files_verified_local": len(verified),
        "audit_status": audit_status,
    }, indent=2))
    progress.update("NORMALIZATION_COMPLETE",last_verified_row=row_index)
    return report


def mark_drive(warehouse: Path, source_name: str):
    state_path = warehouse / "manifest" / "ingest_state.json"
    state = load_json(state_path, {})
    if source_name not in state:
        raise SystemExit("file non normalizzato")
    state[source_name]["drive_verified"] = "DRIVE_VERIFIED"
    state[source_name]["drive_verified_at"] = now()
    atomic_write(state_path, json.dumps(state, indent=2))
    print(source_name, "DRIVE_VERIFIED")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    cmd = sys.argv[1]
    if cmd == "ingest":
        force = "--force" in sys.argv
        args = [a for a in sys.argv[2:] if a != "--force"]
        if len(args) != 2:
            sys.exit("usage: dw_ingest.py ingest SOURCE.parquet WAREHOUSE [--force]")
        checkpoints = Path(args[1]) / "local_checkpoints"
        ingest(Path(args[0]), Path(args[1]), checkpoints, force=force)
    elif cmd == "mark-drive":
        mark_drive(Path(sys.argv[2]), sys.argv[3])
    else:
        sys.exit("comandi: ingest, mark-drive")


if __name__ == "__main__":
    main()
