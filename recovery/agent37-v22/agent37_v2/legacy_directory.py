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


def _bounded_entry(value, limit):
    from .transport import identifier
    require(type(value) is dict and set(value) == {"drive_id", "size", "sha256"}, "LEGACY_REFERENCE_SHAPE")
    validate_entry(value)
    identifier(value["drive_id"])
    require(value["size"] <= limit, "LEGACY_METADATA_TOO_LARGE")
    return value


def resolve_snapshot_recompression(ref, resolved, source, original_id):
    """Only a pinned MASTER manifest may supersede the old snapshot bytes."""
    from pathlib import Path
    from .state import fingerprint, matches, read

    require(type(ref) is dict and set(ref) == {"path", "size", "sha256"},
            "LEGACY_OFFICIAL_MANIFEST_REFERENCE")
    validate_entry(ref)
    path = Path(ref["path"])
    require(path.is_absolute() and not path.is_symlink() and path.is_file()
            and ref["size"] <= 1_000_000 and matches(fingerprint(path), ref),
            "LEGACY_OFFICIAL_MANIFEST_HASH")
    manifest = read(path)
    require(manifest.get("manifest_version") == "FUTODDS_MASTER_UNIFIED_V2"
            and manifest.get("source_file") == source.name
            and manifest.get("source_drive_id") == original_id
            and manifest.get("source_rows") == source.rows
            and manifest.get("status") == "MASTER_PASS"
            and manifest.get("information_loss") == 0
            and manifest.get("unresolved_discrepancies") == 0
            and all(manifest.get("gates", {}).get(k) is True for k in
                    ("PRESERVATION_PASS", "ROUNDTRIP_PASS", "REMOTE_SHA256_PASS")),
            "LEGACY_OFFICIAL_MANIFEST_MISMATCH")
    name = "match_snapshots__" + source.name
    rows = [r for r in manifest.get("artifacts", []) if r.get("name") == name]
    prior = resolved[name]
    require(len(rows) == 1 and rows[0].get("drive_id") == prior["drive_id"]
            and rows[0].get("category") == "LOSSLESS_NORMALIZED"
            and rows[0].get("rows") == prior["rows"] == source.rows
            and rows[0].get("remote_sha256_verified") is True,
            "LEGACY_SNAPSHOT_SUPERSESSION_MISMATCH")
    current = {**prior, "size": rows[0].get("bytes"), "sha256": rows[0].get("sha256")}
    validate_entry(current)
    require(current["sha256"] != prior["sha256"], "LEGACY_SNAPSHOT_SUPERSESSION_NO_CHANGE")
    resolved[name] = current
    return {"name": name, "manifest_sha256": ref["sha256"], "old": prior, "current": current}


def restore_predecessor_directory(remote, reference, directory, expected_predecessor):
    """Check all independent product bytes against trusted DW-2 manifests.

    This routine downloads only and does not change certification. The caller
    runs the original cross-file science gate on the returned inputs.
    """
    from dataclasses import asdict
    import os
    from uuid import uuid4

    from .state import fingerprint, guard, matches, read, save, sync_dir
    from .transport import identifier

    fields = {"kind", "folder", "reconciliation", "partition_manifest", "checksums"}
    require(type(reference) is dict and set(reference) in (fields, fields | {"official_snapshot_manifest"})
            and reference["kind"] == "DW2_DIRECTORY", "LEGACY_PREDECESSOR_REFERENCE")
    folder = identifier(reference["folder"])
    caps = {"reconciliation": 8_000_000, "partition_manifest": 8_000_000, "checksums": 128_000}
    refs = {k: _bounded_entry(reference[k], v) for k,v in caps.items()}
    require(len({x["drive_id"] for x in refs.values()}) == len(refs), "LEGACY_DUPLICATE_OBJECT")
    require(type(expected_predecessor) is dict and set(expected_predecessor) == {"name","size","sha256","drive_id"},
            "LEGACY_EXPECTED_PREDECESSOR")
    validate_entry(expected_predecessor)
    original_id = identifier(expected_predecessor["drive_id"])
    name = safe_name(expected_predecessor["name"])
    require(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}[.]parquet",name), "LEGACY_SOURCE_IDENTITY")
    try:
        day = date.fromisoformat(name.removesuffix(".parquet"))
    except ValueError:
        require(False,"LEGACY_SOURCE_IDENTITY")

    def subdir(path):
        require(not path.is_symlink() and (not path.exists() or path.is_dir()), "LEGACY_UNSAFE_LOCAL_DIRECTORY")
        path.mkdir(mode=0o700,parents=True,exist_ok=True)
        return path

    def ensure(path, item):
        require(not path.is_symlink() and (not path.exists() or path.is_file()), "LEGACY_UNSAFE_LOCAL_OBJECT")
        if path.exists():
            require(matches(fingerprint(path),item), "LEGACY_CACHE_BYTES_MISMATCH")
            return
        guard(path.parent,item["size"])
        scratch = path.with_name(".dw2-"+uuid4().hex)
        try:
            remote.download(item["drive_id"],scratch,item["size"])
            require(not scratch.is_symlink() and scratch.is_file()
                    and matches(fingerprint(scratch),item), "LEGACY_DOWNLOAD_BYTES_MISMATCH")
            os.replace(scratch,path)
            sync_dir(path.parent)
        finally:
            scratch.unlink(missing_ok=True)

    def bind(path, identity):
        require(not path.is_symlink() and (not path.exists() or path.is_file()), "LEGACY_UNSAFE_LOCAL_OBJECT")
        if path.exists():
            require(read(path) == identity,"LEGACY_PREDECESSOR_BINDING_CHANGED")
        else:
            save(path,identity)

    subdir(directory)
    bind(directory/"dw2-input.json", {"reference":reference,"original":expected_predecessor})
    for key,item in refs.items():
        ensure(directory/(key+".metadata"),item)
    plan = plan_directory_readback(read(directory/"reconciliation.metadata"),
                                   read(directory/"partition_manifest.metadata"),
                                   (directory/"checksums.metadata").read_text(encoding="utf-8"),day)
    require(matches(asdict(plan.source),expected_predecessor),"LEGACY_SOURCE_HASH_DISAGREEMENT")
    snapshots = "match_snapshots__"+name
    require(any(product.name == snapshots for product in plan.products), "PREDECESSOR_MATCH_SNAPSHOTS_MISSING")
    resolved = {}
    seen = {original_id,*(x["drive_id"] for x in refs.values())}
    require(len(seen) == len(refs)+1,"LEGACY_DUPLICATE_OBJECT")
    for item in plan.products:
        ids = remote.find_drive(item.name,folder)
        require(type(ids) is list and len(ids) == 1, "LEGACY_OBJECT_MISSING_OR_AMBIGUOUS")
        object_id = identifier(ids[0])
        require(object_id not in seen,"LEGACY_DUPLICATE_OBJECT")
        seen.add(object_id)
        resolved[item.name] = {**asdict(item),"drive_id":object_id}
    supersession = None
    if "official_snapshot_manifest" in reference:
        supersession = resolve_snapshot_recompression(
            reference["official_snapshot_manifest"], resolved, plan.source, original_id)
    plan_record = {"objects": resolved, "original": expected_predecessor}
    if supersession is not None:
        plan_record["snapshot_supersession"] = supersession
    bind(directory/"dw2-readback-plan.json", plan_record)

    contents = subdir(directory/"contents")
    warehouse = subdir(contents/"warehouse")
    normalized = subdir(warehouse/"normalized")
    original = contents/name
    ensure(original,expected_predecessor)
    for filename,item in resolved.items():
        ensure(normalized/filename,item)
    if supersession is not None:
        from .snapshot_parity import verify
        from .state import Stop
        try:
            rows, columns = verify(original, normalized/snapshots, plan.source.sha256,
                                   supersession["current"]["sha256"], name, plan.source.rows)
        except ValueError as exc:
            raise Stop("LEGACY_SNAPSHOT_SEMANTIC_PARITY_FAILED") from exc
        bind(directory/"dw2-snapshot-parity.json", {"snapshot": supersession,
             "source_sha256": plan.source.sha256, "rows": rows, "columns": columns,
             "status": "EXACT_RAW_ROW_PARITY", "science_certified": False})
    bind(directory/"dw2-byte-evidence.json", {"format":"DW2_DIRECTORY","original_sha256":plan.source.sha256,
           "objects":len(resolved),"phase":"BYTES_ONLY","science_certified":False})
    return original, normalized
