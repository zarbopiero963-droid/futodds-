"""Plan predecessor read-back for DW-2 manifests with independent products.

A plan is not a receipt. Physical Parquet partitions are not slices of a ZIP
or of the old monolithic product. A caller must download, hash, and scientifically
reconstruct them before trusting the predecessor or promoting any output.
"""
from dataclasses import dataclass
from datetime import date
import re
from pathlib import PurePosixPath

from .archive import safe_name, validate_entry
from .state import require


@dataclass(frozen=True)
class Product:
    name: str
    size: int
    sha256: str
    rows: int


@dataclass(frozen=True)
class DirectoryReadback:
    day: date
    source: Product
    products: tuple[Product, ...]
    logical_product: Product
    partition_ranges: tuple[tuple[int, int], ...]


def _product(name, entry):
    safe_name(name)
    require(PurePosixPath(name).name == name and name.endswith(".parquet"), "LEGACY_PRODUCT_NAME")
    require(type(entry) is dict and type(entry.get("rows")) is int and entry["rows"] >= 0,
            "LEGACY_PRODUCT_ROWS")
    checked = {"size": entry.get("bytes"), "sha256": entry.get("sha256")}
    validate_entry(checked)
    return Product(name, checked["size"], checked["sha256"], entry["rows"])


def plan_directory_readback(reconciliation, partition_manifest, checksums, expected_day):
    """Cross-check two DW-2 inventories without copying the archived PASS flags."""
    require(type(expected_day) is date, "LEGACY_EXPECTED_DAY")
    canonical = expected_day.isoformat()
    source_name = canonical + ".parquet"
    require(type(reconciliation) is dict and reconciliation.get("schema_version") == "dw-2"
            and reconciliation.get("source_file") == source_name, "LEGACY_SOURCE_IDENTITY")
    source = _product(source_name, {"bytes":reconciliation.get("source_bytes"),
                                   "sha256":reconciliation.get("source_sha256"),
                                   "rows":reconciliation.get("rows_metadata")})
    require(source.rows > 0 and reconciliation.get("rows_scanned") == source.rows
            and reconciliation.get("rows_duckdb") == source.rows, "LEGACY_SOURCE_ROW_DISAGREEMENT")

    entries = reconciliation.get("files")
    require(type(entries) is dict and entries, "LEGACY_PRODUCT_MANIFEST_MISSING")
    base = {n:_product(n,e) for n,e in entries.items()}
    require(len({n.casefold() for n in base}) == len(base)
            and all(n.endswith(f"__{canonical}.parquet") for n in base), "LEGACY_PRODUCT_SCOPE")

    require(type(checksums) is str and 0 < len(checksums) <= 128_000, "LEGACY_CHECKSUM_TABLE")
    expected = {}
    for line in checksums.splitlines():
        m = re.fullmatch(r"([a-f0-9]{64}) [ *]([A-Za-z0-9_.-]+[.]parquet)", line)
        require(m and m[2] not in expected, "LEGACY_CHECKSUM_TABLE")
        expected[m[2]] = m[1]
    require(expected == {n:p.sha256 for n,p in base.items()}, "LEGACY_CHECKSUM_DISAGREEMENT")

    expected_logical = f"nested_fields__{canonical}.parquet"
    require(type(partition_manifest) is dict and partition_manifest.get("logical_product") == expected_logical
            and expected_logical in base, "LEGACY_PARTITION_BINDING")
    logical = base.pop(expected_logical)
    parts = partition_manifest.get("parts")
    ceiling = partition_manifest.get("max_part_bytes")
    require(type(ceiling) is int and ceiling > 0 and type(parts) is list and 0 < len(parts) <= 1024
            and partition_manifest.get("logical_rows") == logical.rows, "LEGACY_PARTITION_MANIFEST")
    actual, ranges = [], []
    for index, row in enumerate(parts, 1):
        require(type(row) is dict, "LEGACY_PARTITION_MANIFEST")
        item = _product(row.get("name"),row)
        span = row.get("source_row_range")
        require(item.name == f"nested_fields__{canonical}.part-{index:04d}.parquet" and item.size <= ceiling
                and type(span) is list and len(span) == 2 and all(type(n) is int for n in span)
                and span[0] == (ranges[-1][1]+1 if ranges else 0)
                and span[0] <= span[1] < source.rows, "LEGACY_PARTITION_ORDER")
        actual.append(item)
        ranges.append(tuple(span))
    require(ranges[-1][1] == source.rows-1 and sum(p.rows for p in actual) == logical.rows,
            "LEGACY_PARTITION_ROW_DISAGREEMENT")
    return DirectoryReadback(expected_day, source, tuple(sorted([*base.values(), *actual],key=lambda p:p.name)),
                             logical,tuple(ranges))
