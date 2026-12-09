"""Read-only, fail-closed LIVE snapshot completeness audit; no raw values emitted."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
import hashlib
from itertools import zip_longest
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


def audit(original, snapshot, source_sha, snapshot_sha, *, batch_size=512,
          expected_source_name=None):
    """Align via the explicit source-file and 0-based row-index provenance contract."""
    import pyarrow.parquet as pq
    if batch_size < 1 or batch_size > 8192:
        raise ValueError("batch size outside bounds")
    if any(not DIGEST.fullmatch(h) for h in (source_sha, snapshot_sha)):
        raise ValueError("two independently supplied SHA-256 pins required")
    if file_digest(original) != source_sha or file_digest(snapshot) != snapshot_sha:
        raise ValueError("file digest mismatch")
    orig, norm = pq.ParquetFile(original), pq.ParquetFile(snapshot)
    orig_schema = orig.schema_arrow
    normalized = norm.schema_arrow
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
    expected = expected_source_name or Path(original).name
    for a,b in zip_longest(orig.iter_batches(batch_size=batch_size, use_threads=False),
                           norm.iter_batches(batch_size=batch_size, use_threads=False, columns=exact_fields+metadata)):
        if a is None or b is None or a.num_rows != b.num_rows:
            raise ValueError("row coverage differs")
        pa,pb=a.to_pydict(),b.to_pydict()
        size = a.num_rows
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
    if offset != orig.metadata.num_rows or offset != norm.metadata.num_rows:
        raise ValueError("metadata and scanned row counts disagree")
    return {"scope": "RAW_MIRROR_ALL_SOURCE_FIELDS", "expanded_tables_compared": False,
            "source_sha256": source_sha, "snapshot_sha256": snapshot_sha, "aligned_rows": offset,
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
    a=p.parse_args()
    start=time.monotonic()
    try:
        result=audit(a.original,a.snapshot,a.source_sha256,a.snapshot_sha256,
                     expected_source_name=a.source_name,batch_size=a.batch_size)
    except (ValueError,OSError) as exc:
        p.exit(2, f"audit rejected: {exc}\n")
    result["seconds"]=time.monotonic()-start
    print(json.dumps(result,sort_keys=True,allow_nan=False))

if __name__=="__main__":
    main()
