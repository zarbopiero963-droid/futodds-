"""Private first/last fixture-row query over a pinned local chronology product."""
from argparse import ArgumentParser
from datetime import datetime, timedelta, timezone
from hashlib import file_digest
import json
import os
from pathlib import Path
import re
import resource
import stat
from time import perf_counter

_MAX_BYTES = 256 * 1024 * 1024
_MAX_ROWS = 2_000_000
_HEX = re.compile(r"[0-9a-f]{64}")
_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
_FRACTIONAL_DIGITS = {"s": 0, "ms": 3, "us": 6, "ns": 9}
_SOURCES = {
    "PREMATCH_CSV_DERIVED_PL10": (
        "kickoff", "DERIVED_SCHEDULED_KICKOFF_NOT_PUBLICATION",
        ("home", "away", "competition"),
    ),
    "LIVE_NORMALIZED_FIXTURES": (
        "first_captured_at", "FIRST_CAPTURE_IN_THIS_ARCHIVE_NOT_KICKOFF",
        ("home_name", "away_name", "league_name"),
    ),
}


def _identity(stream):
    info = os.fstat(stream.fileno())
    return (info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def _clock(ticks, unit, aware):
    digits = _FRACTIONAL_DIGITS[unit]
    seconds, fraction = divmod(ticks, 10**digits)
    stamp = (_EPOCH + timedelta(seconds=seconds)).replace(tzinfo=None).isoformat()
    if digits:
        stamp += f".{fraction:0{digits}d}"
    return stamp + ("Z" if aware else "")


def _labels(batch, ordinal):
    def safe_name(column):
        value = batch.column(column)[ordinal].as_py()
        return value if type(value) is str and 0 < len(value) <= 512 else None
    return dict(zip(("home", "away", "competition"), map(safe_name, (1, 2, 3)), strict=True))


def _scan(stream, *, source, include_labels):
    import pyarrow as pa
    import pyarrow.parquet as pq

    archive = pq.ParquetFile(stream)
    clock_name, clock_meaning, label_cols = _SOURCES[source]
    field = archive.schema_arrow.field(clock_name)
    if not pa.types.is_timestamp(field.type) or field.type.unit not in _FRACTIONAL_DIGITS:
        raise ValueError("archive clock must have a supported Arrow timestamp type")
    rows = archive.metadata.num_rows
    if not 0 <= rows <= _MAX_ROWS:
        raise ValueError("archive row limit exceeded")
    aware = field.type.tz is not None
    # A naive PRE-MATCH kickoff is not a UTC kickoff. For LIVE only, a naive
    # capture clock can order within its source archive, without cross-source use.
    can_order = aware or source == "LIVE_NORMALIZED_FIXTURES"

    result = {
        "source_kind": source, "archived_clock": clock_meaning,
        "clock_zone": ("ENCODED_TIMESTAMP_NORMALIZED_TO_UTC" if aware
                       else "UNATTESTED_NAIVE_WITHIN_ARCHIVE_ONLY"),
        "timezone_authenticated": False, "predictive_availability_attested": False,
        "canonical_fixture_join": False, "private_labels_included": include_labels,
        "rows_scanned": rows, "rows_timestamped": 0, "rows_orderable": 0,
        "first_ties": 0, "last_ties": 0,
        "scope": "FIRST_LAST_ARCHIVED_ROWS_WITH_DETERMINISTIC_TIES",
    }
    first = last = None
    scanned = 0
    columns = [clock_name, *label_cols] if include_labels and can_order else [clock_name]
    if not set(columns) <= set(archive.schema_arrow.names):
        raise ValueError("archive chronology fields missing")
    for batch in archive.iter_batches(batch_size=8192, columns=columns, use_threads=False):
        for index, tick in enumerate(batch.column(0).cast(pa.int64()).to_pylist()):
            if tick is None:
                continue
            result["rows_timestamped"] += 1
            if not can_order:
                continue
            try:
                stamp = _clock(tick, field.type.unit, aware)
            except OverflowError:
                continue
            result["rows_orderable"] += 1
            if first is None or tick < first[0]:
                first = tick, scanned + index, stamp, _labels(batch, index) if include_labels else None
                result["first_ties"] = 1
            elif tick == first[0]:
                result["first_ties"] += 1
            if last is None or tick > last[0]:
                last = tick, scanned + index, stamp, _labels(batch, index) if include_labels else None
                result["last_ties"] = 1
            elif tick == last[0]:
                result["last_ties"] += 1
        scanned += batch.num_rows
    if scanned != rows:
        raise ValueError("archive row count mismatch")

    result["status"] = ("UNATTESTED_NAIVE_KICKOFF" if not can_order else
                        "NO_ORDERABLE_CLOCK" if first is None else "ARCHIVED_CHRONOLOGY_AVAILABLE")
    if include_labels:
        def describe(item):
            return None if item is None else {"row_ordinal": item[1], "timestamp": item[2], **item[3]}
        result["first"] = describe(first)
        result["last"] = describe(last)
    return result


def chronology(path, *, source, expected_sha256, include_labels=False):
    """Use only the configured clock; no clock inference or canonical join."""
    if source not in _SOURCES or not isinstance(expected_sha256, str) or not _HEX.fullmatch(expected_sha256):
        raise ValueError("supported source and independently pinned SHA-256 required")
    start = perf_counter()
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= _MAX_BYTES:
            raise ValueError("invalid bounded archive product")
        before = _identity(stream)
        if file_digest(stream, "sha256").hexdigest() != expected_sha256:
            raise ValueError("archive product SHA-256 mismatch")
        stream.seek(0)
        result = _scan(stream, source=source, include_labels=include_labels)
        if _identity(stream) != before:
            raise ValueError("archive product changed during read")
    return result | {
        "product_sha256": expected_sha256, "seconds": perf_counter() - start,
        "peak_rss_mib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=tuple(_SOURCES), required=True)
    parser.add_argument("--file", type=Path, required=True)
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--private-labels", action="store_true",
                        help="include labels, archived timestamps and ordinals on private stdout")
    args = parser.parse_args()
    try:
        result = chronology(args.file, source=args.source, expected_sha256=args.expected_sha256,
                            include_labels=args.private_labels)
    except (OSError, ValueError, KeyError):
        parser.exit(2, "pinned chronology product unavailable, unqualified or malformed\n")
    print(json.dumps(result, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
