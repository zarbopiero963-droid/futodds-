"""Private, read-only-from-Drive manifest inventory for the research laboratory.

No MASTER or worker interfaces. The only write is an independent SQLite index.
Manifest/receipt pins must come from the verified staging inventory, not from
the indexed JSON. Counts are declared metadata, not fresh measurements.
"""
from contextlib import closing
from datetime import date
import os
from pathlib import Path
import re
import sqlite3

from .archive import validate_entry
from .archive_stage_queue import _MARKS
from .master_transition import _mapping, _pinned
from .state import canonical, require
from .worker import verify_manifest


_SCHEMA = """
CREATE TABLE IF NOT EXISTS research_archive(
    day TEXT PRIMARY KEY NOT NULL,
    source_id TEXT UNIQUE NOT NULL,
    source_sha TEXT UNIQUE NOT NULL,
    receipt_sha TEXT UNIQUE NOT NULL,
    manifest_id TEXT UNIQUE NOT NULL,
    manifest_sha TEXT UNIQUE NOT NULL,
    archive_sha TEXT UNIQUE NOT NULL,
    archive_size INTEGER NOT NULL,
    segment_count INTEGER NOT NULL,
    normalized_members INTEGER NOT NULL
)
"""
_DAY = re.compile(r"\d{4}-\d{2}-\d{2}\.parquet")
_ID = re.compile(r"[A-Za-z0-9_-]{1,256}")


def qualify_archive(receipt_raw, receipt_sha, manifest_raw, manifest_sha, *, staging_folder):
    """Check independent pins and binding before publishing one row of metadata."""
    require(_pinned(receipt_raw, receipt_sha, 262144)
            and _pinned(manifest_raw, manifest_sha, 8_000_000), "RESEARCH_INPUT_PIN")
    receipt, manifest = _mapping(receipt_raw), _mapping(manifest_raw)
    require(canonical(receipt) == receipt_raw and receipt.get("status") == "VERIFIED"
            and type(receipt.get("integrity")) is dict
            and set(receipt["integrity"]) == _MARKS
            and all(v is True for v in receipt["integrity"].values()), "RESEARCH_RECEIPT_GATES")
    require(type(staging_folder) is str and _ID.fullmatch(staging_folder)
            and manifest.get("destination") == staging_folder, "RESEARCH_STAGING_SCOPE")
    source, ref = receipt.get("source"), receipt.get("manifest")
    require(type(source) is dict and source == manifest.get("source") and type(ref) is dict
            and ref.get("sha256") == manifest_sha and ref.get("size") == len(manifest_raw),
            "RESEARCH_MANIFEST_BINDING")
    for item in (source, ref):
        require(type(item.get("drive_id")) is str and _ID.fullmatch(item["drive_id"]),
                "RESEARCH_BAD_ID")
    name = source.get("name")
    require(type(name) is str and _DAY.fullmatch(name), "RESEARCH_BAD_DAY")
    day = date.fromisoformat(name[:-8]).isoformat()
    verify_manifest(manifest)
    arc = manifest["archive"]
    validate_entry(arc)
    segments = arc.get("segments")
    require(type(segments) is list and 0 < len(segments) <= 8192, "RESEARCH_BAD_SEGMENTS")
    offset, seen = 0, set()
    for i, segment in enumerate(segments):
        validate_entry(segment)
        identifier = segment.get("drive_id")
        require(type(identifier) is str and _ID.fullmatch(identifier) and identifier not in seen
                and type(segment.get("index")) is int and segment["index"] == i
                and type(segment.get("offset")) is int and segment["offset"] == offset,
                "RESEARCH_BAD_SEGMENTS")
        seen.add(identifier)
        offset += segment["size"]
    require(offset == arc["size"], "RESEARCH_BAD_SEGMENTS")
    n = 0
    for m in manifest["members"]:
        parts = m["name"].split("/")
        n += int(parts[:2] == ["warehouse","normalized"] and len(parts) > 2
                 and not any(p.startswith(".") for p in parts[2:]) and parts[-1].endswith(".parquet"))
    require(n > 0, "RESEARCH_NO_NORMALIZED_MEMBER")
    return (day, source["drive_id"], source["sha256"], receipt_sha, ref["drive_id"],
            manifest_sha, arc["sha256"], arc["size"], len(segments), n)


def _path(private_root):
    root = Path(private_root)
    require(root.is_dir() and not root.is_symlink() and (os.name != "posix" or
            (root.stat().st_uid == os.geteuid() and root.stat().st_mode & 0o077 == 0)),
            "RESEARCH_INDEX_ROOT_NOT_PRIVATE")
    path = root / "research-manifest-index-v1.sqlite"
    require(not path.is_symlink() and (not path.exists() or
            (path.is_file() and path.stat().st_nlink == 1 and (os.name != "posix" or
             (path.stat().st_uid == os.geteuid() and path.stat().st_mode & 0o077 == 0)))),
            "RESEARCH_INDEX_PATH")
    return path


def refresh(private_root, inputs, *, staging_folder):
    """Transactionally add a batch of pinned inputs, never updating an existing day."""
    path = _path(private_root)
    rows = [qualify_archive(*item, staging_folder=staging_folder) for item in inputs]
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        pass
    else:
        os.close(fd)
    path = _path(private_root)
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True)) as db:
        with db:
            db.execute("BEGIN IMMEDIATE")
            db.execute(_SCHEMA)
            inserted = 0
            for row in rows:
                existing = db.execute("SELECT * FROM research_archive WHERE day=?", (row[0],)).fetchone()
                if existing is None:
                    db.execute("INSERT INTO research_archive VALUES (?,?,?,?,?,?,?,?,?,?)", row)
                    inserted += 1
                else:
                    require(existing == row, "RESEARCH_EXISTING_DAY_CONFLICT")
    return inserted


def coverage(private_root):
    """Report contiguous calendar coverage without exposing IDs or credentials."""
    path = _path(private_root)
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        rows = db.execute("SELECT day,archive_size,segment_count,normalized_members "
                          "FROM research_archive ORDER BY day").fetchall()
    holes = sum((date.fromisoformat(b[0]) - date.fromisoformat(a[0])).days-1
                for a,b in zip(rows, rows[1:]))
    return {"days":len(rows), "first":rows[0][0] if rows else None,
            "last":rows[-1][0] if rows else None, "missing_between":holes,
            "archive_bytes":sum(r[1] for r in rows), "segments":sum(r[2] for r in rows),
            "normalized_members":sum(r[3] for r in rows),
            "master_written":False, "fresh_full_archive_verified":False}


def refresh_verified_queue(*, worker_state, profile_sha, inventory_sha, seed_receipt_sha,
                           private_root):
    """Refresh on demand from a fixed, SHA-bound snapshot of the worker cursor.

    Read only already-published receipt and manifest files. The worker does not
    import this module. The cursor may advance during the run: only the pinned
    prefix is read, and the next invocation will see the larger prefix.
    """
    from .archive_master_checkpoint import BASELINE_COUNT, digest, validate_inventory
    from .archive_stage_queue import _next, _receipt_path
    from .archive_service_profile import _private_bytes

    state, research = Path(worker_state), Path(private_root)
    require(state.is_dir() and not state.is_symlink() and research.is_dir()
            and not research.resolve().is_relative_to(state.resolve())
            and not state.resolve().is_relative_to(research.resolve()), "RESEARCH_INDEX_STATE_OVERLAP")
    profile = _mapping(_private_bytes(str(state/"profile.json"), 65536, profile_sha))
    inventory = _private_bytes(str(state/"queue-inventory.json"), 4_000_000, inventory_sha)
    sources = validate_inventory(inventory, inventory_sha)
    require(sources[BASELINE_COUNT] == profile["source"], "RESEARCH_PROFILE_SOURCE")
    binding = digest(canonical({"profile":profile_sha,"inventory":inventory_sha,
                                "seed_receipt":seed_receipt_sha}))
    end, last_pin = _next(state/"staged-queue-cursor.json", binding, seed_receipt_sha, len(sources))
    records = []
    previous_manifest = None
    bytes_read = 0
    for idx in range(BASELINE_COUNT,end):
        source = sources[idx]
        path = _receipt_path(state,source)
        require(path.is_file() and not path.is_symlink(), "RESEARCH_BAD_STAGED_RECEIPT_PATH")
        with path.open("rb") as f:
            rec = f.read(262145)
        require(0 < len(rec) <= 262144, "RESEARCH_BAD_STAGED_RECEIPT_SIZE")
        pin = digest(rec)
        require((idx != BASELINE_COUNT or pin == seed_receipt_sha)
                and (idx != end-1 or pin == last_pin), "RESEARCH_CURSOR_RECEIPT_PIN")
        receipt = _mapping(rec)
        require(receipt.get("source") == source and type(receipt.get("manifest")) is dict,
                "RESEARCH_QUEUE_SOURCE_MISMATCH")
        mref = receipt["manifest"]
        evidence = path.parent/"evidence"
        require(evidence.is_dir() and not evidence.is_symlink(), "RESEARCH_STAGED_EVIDENCE_PATH")
        mbytes = _private_bytes(str(evidence/"manifest.readback.json"), 8_000_000, mref["sha256"])
        bytes_read += len(mbytes) + len(rec)
        require(bytes_read <= 64*1024**2, "RESEARCH_QUEUE_METADATA_BUDGET")
        m = _mapping(mbytes)
        if previous_manifest is not None:
            require(m.get("previous") == previous_manifest, "RESEARCH_MANIFEST_CHAIN")
        previous_manifest = mref
        records.append((rec,pin,mbytes,mref["sha256"]))
    dbpath = _path(research)
    if dbpath.exists():
        require(coverage(research)["days"] <= len(records), "RESEARCH_CURSOR_ROLLBACK")
    inserted = refresh(research, records, staging_folder=profile["destination"])
    return {"cursor":end, "inserted":inserted, **coverage(research)}
