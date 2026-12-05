"""Resumable, exhaustive comparison of ordered nested-field products."""
from hashlib import sha256
from itertools import chain
import json

from .read_profile import PRODUCT_MAX_ROWS, open_parquet, serial_batches


def _records(paths, start, target):
    for path in paths:
        parquet = open_parquet(path)
        size = parquet.metadata.num_rows
        if start >= size:
            start -= size
            continue
        for batch in serial_batches(parquet, start=start, max_rows=PRODUCT_MAX_ROWS,
                                    target_bytes=target):
            yield from batch.to_pylist()
        start = 0


FIELDS = ("source_file", "source_row_index", "snapshot_id", "event_id", "column_name",
          "path", "json_type", "value_state", "value_raw", "truncated")
VERSION = "nested-typed-blocks-v1"


def _encode(record):
    return json.dumps(record, sort_keys=True, ensure_ascii=True, separators=(",", ":"), allow_nan=False).encode() + b"\n"


def verify(source, paths, name, columns, walk, loads, checkpoint, *, target_bytes, block_rows=256):
    """Compare every record, leaving an atomic receipt for each verified block."""
    if type(block_rows) is not int or block_rows < 1:
        raise ValueError("Invalid nested verification block size")
    paths = list(paths)
    if not paths or len(set(paths)) != len(paths):
        raise ValueError("Nested product paths must be nonempty and unique")
    parquet = open_parquet(source)
    total = parquet.metadata.num_rows
    product_total = sum(open_parquet(path).metadata.num_rows for path in paths)

    position = count = 0
    manifest = sha256()
    for receipt in checkpoint.receipts():
        if (set(receipt) != {"start", "end", "count", "digest"}
                or receipt["start"] != position
                or not position < receipt["end"] == min(position + block_rows, total)
                or type(receipt["count"]) is not int or receipt["count"] < count
                or receipt["count"] > product_total
                or not isinstance(receipt["digest"], str) or len(receipt["digest"]) != 64):
            raise ValueError("Invalid nested verification receipt")
        bytes.fromhex(receipt["digest"])
        manifest.update(_encode(receipt))
        position, count = receipt["end"], receipt["count"]

    start = position
    records = _records(paths, count, target_bytes)
    actual = next(records, None)
    batches = serial_batches(parquet, start=position, columns=["id", "event_id", *columns],
                             target_bytes=target_bytes)
    digest = sha256()
    for row in chain.from_iterable(batch.to_pylist() for batch in batches):
        for column in columns:
            raw = row[column]
            if raw is None or raw == "":
                continue
            try:
                contents = loads(raw)
            except ValueError:
                return {"complete": False, "reason": "INVALID_SOURCE_JSON", "source_row": position}
            for path, kind, state, value in walk(contents, column):
                expected = (name, position, row["id"], row["event_id"], column,
                            path, kind, state, value, False)
                if actual is None or tuple(actual[key] for key in FIELDS) != expected or type(actual["truncated"]) is not bool or type(actual["source_row_index"]) is not int:
                    return {"complete": False, "reason": "NESTED_VALUE_MISMATCH", "source_row": position}
                digest.update(_encode(expected))
                count += 1
                actual = next(records, None)
        position += 1
        if position == total or position - start == block_rows:
            if actual is not None and actual["source_row_index"] < position:
                return {"complete": False, "reason": "EXTRA_NESTED_VALUE", "source_row": position - 1}
            receipt = {"start": start, "end": position, "count": count, "digest": digest.hexdigest()}
            checkpoint.append(receipt)
            manifest.update(_encode(receipt))
            start, digest = position, sha256()

    if actual is not None or count != product_total or position != total:
        return {"complete": False, "reason": "NESTED_LENGTH_MISMATCH", "source_row": position}
    return {"complete": True, "mode": VERSION, "expected_rows": count, "actual_rows": count,
            "source_rows": position, "verified_block_manifest_sha256": manifest.hexdigest()}
