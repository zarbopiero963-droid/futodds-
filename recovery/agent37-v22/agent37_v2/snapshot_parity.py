"""Compare byte-verified source to an independently pinned recompressed snapshot."""
from hashlib import file_digest

import pyarrow as pa
from futodds.parquet_master.read_profile import open_parquet, serial_batches


def digest(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def verify(source, snapshot, source_sha, snapshot_sha, source_name, rows):
    if digest(source) != source_sha or digest(snapshot) != snapshot_sha:
        raise ValueError("PREDECESSOR_SNAPSHOT_SHA")
    raw, normalized = open_parquet(source), open_parquet(snapshot)
    schema = raw.schema_arrow.append(pa.field("source_row_index", pa.int64())).append(pa.field("source_file", pa.string()))
    if (raw.metadata.num_rows != rows or normalized.metadata.num_rows != rows
            or not normalized.schema_arrow.equals(schema, check_metadata=False)):
        raise ValueError("PREDECESSOR_SNAPSHOT_ROW_OR_SCHEMA")
    originals = iter(serial_batches(raw))
    snapshots = iter(serial_batches(normalized))
    left, right = next(originals, None), next(snapshots, None)
    count = 0
    while left is not None and right is not None:
        n = min(left.num_rows, right.num_rows)
        q = right.slice(0, n)
        baseline = left.slice(0, n).append_column(
            "source_row_index", pa.array(range(count, count+n), type=pa.int64())
        ).append_column("source_file", pa.array([source_name]*n))
        if not q.equals(baseline, check_metadata=False):
            raise ValueError("PREDECESSOR_SNAPSHOT_VALUES")
        count += n
        left = next(originals, None) if n == left.num_rows else left.slice(n)
        right = next(snapshots, None) if n == right.num_rows else right.slice(n)
    if left is not None or right is not None or count != rows:
        raise ValueError("PREDECESSOR_SNAPSHOT_ROW_COVERAGE")
    return count, len(schema)


