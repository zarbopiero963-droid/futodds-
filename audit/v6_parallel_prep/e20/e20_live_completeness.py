"""Read-only, fail-closed LIVE snapshot completeness audit; no raw values emitted."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
import hashlib
from itertools import chain
import json
from pathlib import Path
import math
import re
import time

JSON_FIELDS = frozenset({
    "scores", "score_summary", "timer", "stats", "opta_data", "pressure_indices",
    "last5min_stats", "last10min_stats", "last15min_stats", "last20min_stats", "last_events", "bf_odds",
})
DIGEST = re.compile(r"[0-9a-f]{64}")
MISSING = {"null", "blank_text", "json_null", "empty_json_object", "empty_json_array"}


def file_digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def classify(value, json_field=False):
    if value is None:
        return "null"
    if type(value) is str:
        value = value.strip()
        if not value:
            return "blank_text"
        if json_field:
            try:
                def reject_invalid_number(_):
                    raise ValueError("nonfinite JSON value")
                obj = json.loads(value, parse_constant=reject_invalid_number)
            except (ValueError, RecursionError):
                return "invalid_json"
            if obj is None:
                return "json_null"
            if type(obj) is dict:
                return "nonempty_json_object" if obj else "empty_json_object"
            if type(obj) is list:
                return "nonempty_json_array" if obj else "empty_json_array"
            if type(obj) in (float, int) and obj == 0:
                return "json_numeric_zero"
            return "json_other_scalar"
    if type(value) is float and not math.isfinite(value):
        return "nonfinite"
    if type(value) in (int, float) and value == 0:
        return "numeric_zero"
    return "nonempty_other"


def temporal(clocks, missing_key, missing_clock):
    deltas = Counter()
    dupes = 0
    events_with_long_delta = 0
    for series in clocks.values():
        instants = sorted(set(series))
        dupes += len(series) - len(instants)
        changed = False
        for a,b in zip(instants, instants[1:]):
            d = (b-a).total_seconds()
            key = "0_to_60s" if d <= 60 else "over_60_to_120s" if d <= 120 else "over_120_to_300s" if d <= 300 else "over_300s"
            deltas[key] += 1
            if d > 120:
                changed = True
        events_with_long_delta += changed
    return {"event_ids_with_readable_clock": len(clocks), "rows_with_missing_event_id": missing_key,
            "rows_with_event_id_but_no_clock": missing_clock,
            "duplicate_clock_observations": dupes, "distinct_consecutive_clock_deltas": dict(deltas),
            "event_ids_with_delta_over_120s": events_with_long_delta,
            "cadence_attested": False, "clock_timezone_attested": False,
            "missing_snapshot_count": None}


def pinned_mirror(snapshot, snapshot_sha, expected, partitioned, pq):
    """Treat the pinned partition manifest as the mirror root of trust."""
    path = Path(snapshot)
    if file_digest(path) != snapshot_sha:
        raise ValueError("file digest mismatch")
    if not partitioned:
        part = pq.ParquetFile(path)
        return [part], part.metadata.num_rows, [snapshot_sha]
    if path.stat().st_size > 1_000_000:
        raise ValueError("partition manifest too large")
    obj = json.loads(path.read_bytes())
    expected_product = f"match_snapshots__{expected.removesuffix('.parquet')}.parquet"
    if (type(obj) is not dict or obj.get("logical_product") != expected_product
            or obj.get("partitioned") is not True or obj.get("ordering") != "exact source order preserved"
            or type(obj.get("logical_rows")) is not int or obj["logical_rows"] < 1
            or type(obj.get("parts")) is not list or not 1 <= len(obj["parts"]) <= 4096):
        raise ValueError("invalid pinned partition manifest")
    parts, pins, count = [], [], 0
    base = expected_product.removesuffix(".parquet")
    for idx, item in enumerate(obj["parts"], 1):
        if (type(item) is not dict or item.get("name") != f"{base}.part-{idx:04d}.parquet"
                or type(item.get("rows")) is not int or item["rows"] < 1
                or item.get("source_row_range") != [count, count + item["rows"] - 1]
                or type(item.get("bytes")) is not int or item["bytes"] < 1
                or type(item.get("sha256")) is not str or not DIGEST.fullmatch(item["sha256"])):
            raise ValueError("partition ordering, ranges or pins invalid")
        member = path.parent / item["name"]
        if member.is_symlink() or member.stat().st_size != item["bytes"] or file_digest(member) != item["sha256"]:
            raise ValueError("partition bytes do not match pin")
        part = pq.ParquetFile(member)
        if part.metadata.num_rows != item["rows"]:
            raise ValueError("partition row count differs from pin")
        if parts and not part.schema_arrow.equals(parts[0].schema_arrow, check_metadata=False):
            raise ValueError("partition Arrow schemas differ")
        parts.append(part)
        pins.append(item["sha256"])
        count += item["rows"]
    if count != obj["logical_rows"]:
        raise ValueError("logical row count differs from pin")
    return parts, count, pins


class BundleCursor:
    """Hold only one mirror batch at a time; don't assume aligned part/batch boundaries."""
    def __init__(self, iterable):
        self.batches = iter(iterable)
        self.batch = None
        self.position = 0

    def take(self, size, columns):
        out = {k: [] for k in columns}
        while size:
            if self.batch is None or self.position == self.batch.num_rows:
                self.batch = next(self.batches, None)
                self.position = 0
                if self.batch is None:
                    raise ValueError("row coverage differs")
                if self.batch.num_rows == 0:
                    continue
            n = min(size, self.batch.num_rows - self.position)
            for k, values in self.batch.slice(self.position,n).to_pydict().items():
                out[k].extend(values)
            self.position += n
            size -= n
        return out

    def has_extra_rows(self):
        return ((self.batch is not None and self.position != self.batch.num_rows)
                or any(batch.num_rows for batch in self.batches))


def audit(original, snapshot, source_sha, snapshot_sha, *, batch_size=512,
          expected_source_name=None, partitioned=False):
    """Align via the explicit source-file and 0-based row-index provenance contract."""
    import pyarrow.parquet as pq
    if batch_size < 1 or batch_size > 8192:
        raise ValueError("batch size outside bounds")
    if any(not DIGEST.fullmatch(h) for h in (source_sha, snapshot_sha)):
        raise ValueError("two independently supplied SHA-256 pins required")
    if file_digest(original) != source_sha:
        raise ValueError("file digest mismatch")
    expected = expected_source_name or Path(original).name
    orig = pq.ParquetFile(original)
    mirror, mirror_rows, mirror_pins = pinned_mirror(snapshot, snapshot_sha, expected, partitioned, pq)
    orig_schema = orig.schema_arrow
    normalized = mirror[0].schema_arrow
    columns = orig_schema.names
    if len(set(columns))!=len(columns) or len(set(normalized.names))!=len(normalized.names):
        raise ValueError("duplicate schema names")
    if any(k not in columns for k in ("id", "event_id", "captured_at")):
        raise ValueError("missing source identity or clock")
    metadata = ["source_row_index", "source_file"]
    if any(k not in normalized.names or k in columns for k in metadata):
        raise ValueError("missing or ambiguous provenance columns")
    common = [k for k in columns if k in normalized.names]
    missing_columns = sorted(set(columns)-set(common))
    different_types = [k for k in common if orig_schema.field(k).type != normalized.field(k).type]
    exact_fields = [k for k in common if k not in different_types]
    source_counts = defaultdict(Counter)
    comp = defaultdict(Counter)
    clocks = defaultdict(list)
    offset = missing_key = missing_clock = 0
    mirror_columns = exact_fields + metadata
    cursor = BundleCursor(chain.from_iterable(part.iter_batches(
        batch_size=batch_size, use_threads=False, columns=mirror_columns) for part in mirror))
    for a in orig.iter_batches(batch_size=batch_size, use_threads=False):
        size = a.num_rows
        pa,pb=a.to_pydict(),cursor.take(size, mirror_columns)
        if pb["source_row_index"] != list(range(offset,offset+size)) or pb["source_file"] != [expected]*size:
            raise ValueError("source positional mapping unproven")
        for field in columns:
            sa = pa[field]
            sb = pb.get(field)
            for i,left in enumerate(sa):
                kind = classify(left, field in JSON_FIELDS)
                source_counts[field][kind] += 1
                if sb is None:
                    continue
                right = sb[i]
                if (left == right or (type(left) is float and type(right) is float and math.isnan(left) and math.isnan(right))):
                    comp[field]["same"] += 1
                    continue
                other = classify(right, field in JSON_FIELDS)
                tag = ("available_to_missing" if kind not in MISSING and other in MISSING
                       else "missing_to_available" if kind in MISSING and other not in MISSING
                       else "different_other")
                comp[field][tag] += 1
        for event, clock in zip(pa["event_id"],pa["captured_at"]):
            if event is None:
                missing_key += 1
            elif not isinstance(clock,datetime):
                missing_clock += 1
            else:
                clocks[event].append(clock)
        offset += size
    if cursor.has_extra_rows() or offset != orig.metadata.num_rows or offset != mirror_rows:
        raise ValueError("metadata and scanned row counts disagree")
    return {"scope": "RAW_MIRROR_ALL_SOURCE_FIELDS", "expanded_tables_compared": False,
            "source_sha256": source_sha, "snapshot_sha256": snapshot_sha, "aligned_rows": offset,
            "partitioned_mirror": partitioned, "mirror_part_sha256": mirror_pins,
            "source_fields":len(columns),"compared_fields":len(exact_fields),
            "compared_cells": offset*len(exact_fields), "missing_columns_unassessed": missing_columns,
            "type_mismatches_unassessed": different_types,
            "source_field_counts": dict(source_counts), "comparison_counts": dict(comp),
            "temporal": temporal(clocks,missing_key,missing_clock),
            "missing_fields_reason": "Null or empty was observed in the original file, not attributed to the provider or collection cause.",
            "different_fields_reason": "Only proven aligned raw-mirror cells; applies neither to expanded products nor to temporal prediction eligibility."}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("original"); p.add_argument("snapshot")
    p.add_argument("--source-sha256",required=True); p.add_argument("--snapshot-sha256",required=True)
    p.add_argument("--source-name"); p.add_argument("--batch-size",type=int,default=512)
    p.add_argument("--partitioned",action="store_true",help="snapshot is an independently pinned partition manifest")
    a=p.parse_args()
    start=time.monotonic()
    try:
        result=audit(a.original,a.snapshot,a.source_sha256,a.snapshot_sha256,
                     expected_source_name=a.source_name,batch_size=a.batch_size,partitioned=a.partitioned)
    except (ValueError,OSError) as exc:
        p.exit(2, f"audit rejected: {exc}\n")
    result["seconds"]=time.monotonic()-start
    print(json.dumps(result,sort_keys=True,allow_nan=False))

if __name__=="__main__":
    main()
