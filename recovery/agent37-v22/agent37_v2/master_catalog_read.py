"""Read-only bridge for historical direct products and v2 archived members.

A ZIP segment is never represented as a product ID. The official SQLite,
checkpoint and remote objects are not modified by either route.
"""
from contextlib import closing
import base64
import hashlib
import json
from pathlib import Path
import re
import sqlite3

from . import archive
from .state import fingerprint, matches, read, require
from .transport import identifier
from .worker import restore_contents, verify_manifest

_SHA = re.compile(r"[a-f0-9]{64}")


def _sha(value):
    return type(value) is str and _SHA.fullmatch(value) is not None


def _simple_day(day):
    return type(day) is str and re.fullmatch(r"\d{4}-\d{2}-\d{2}\.parquet", day)


def _fresh_work(workdir):
    location = Path(workdir)
    require(not location.exists() and not location.is_symlink() and location.parent.is_dir(),
            "CATALOG_NEW_WORKSPACE_REQUIRED")
    location.mkdir(mode=0o700)
    return location


def _historical_manifest_entry(remote, manifest_reference, day, category, product, workspace, product_pin):
    """Use a separately pinned official manifest, never a by-name remote search."""
    from .legacy_directory import _bounded_entry
    from .master_transition import _mapping

    ref = _bounded_entry(manifest_reference, 1_000_000)
    require(ref["size"] > 0, "CATALOG_HISTORICAL_MANIFEST_METADATA")
    metadata = workspace / "official-manifest.json"
    remote.download(ref["drive_id"], metadata, ref["size"])
    require(matches(fingerprint(metadata), ref), "CATALOG_HISTORICAL_MANIFEST_HASH")
    manifest = _mapping(metadata.read_bytes())
    row = _historical_manifest_row(manifest, day, category, product, product_pin)
    require(row.get("drive_id") != ref["drive_id"], "CATALOG_HISTORICAL_MANIFEST_PRODUCT")
    return row.get("drive_id"), row.get("sha256"), row.get("bytes")


_LEGACY_GATES = (
    "READ_PASS", "PRESERVATION_PASS", "ROUNDTRIP_PASS", "TRACEABILITY_PASS",
    "NESTED_COMPLETE_PASS", "CROSS_FILE_RECONSTRUCTION_PASS", "QUERY_PASS",
    "TEMPORAL_PASS", "PARTITION_SIZE_PASS", "ANTI_LEAKAGE_PASS",
)


def _zero_loss(record):
    return all(type(record.get(key)) is int and record[key] == 0
               for key in ("information_loss", "unresolved_discrepancies"))


def _all_gates(record, keys):
    gates = record.get("gates")
    return type(gates) is dict and all(gates.get(key) is True for key in keys)


def _rows(record, key):
    rows = record.get(key)
    require(type(rows) is list and all(type(row) is dict for row in rows),
            "CATALOG_HISTORICAL_MANIFEST_METADATA")
    return rows


def _historical_master1(manifest, day, product, product_pin):
    from .state import canonical
    from .master_transition import _mapping, _pinned

    audit = manifest.get("master_audit")
    require(manifest.get("source_file") == day and _sha(manifest.get("source_sha256"))
            and type(audit) is dict and audit.get("status") == "MASTER_PASS"
            and type(audit.get("unresolved_discrepancies")) is int
            and audit["unresolved_discrepancies"] == 0,
            "CATALOG_HISTORICAL_MANIFEST_STATE")
    raw, sha = product_pin
    require(_pinned(raw, sha, 16_384), "CATALOG_MASTER1_PRODUCT_PIN")
    pin = _mapping(raw)
    require(set(pin) == {"source", "role", "name", "drive_id", "size", "sha256"}
            and pin["source"] == day and pin["name"] == product
            and type(pin["role"]) is str
            and pin["role"] in {"match_snapshots", "nested_fields", "residual_payloads"}
            and canonical(pin) == raw, "CATALOG_MASTER1_PRODUCT_PIN")
    products = manifest.get("verified_products")
    row = products.get(pin["role"]) if type(products) is dict else None
    require(type(row) is dict and type(row.get("bytes")) is int and row["bytes"] > 0
            and type(pin["size"]) is int and pin["size"] == row["bytes"]
            and _sha(row.get("sha256")) and pin["sha256"] == row["sha256"]
            and identifier(pin["drive_id"]) != identifier(manifest.get("source_drive_id")),
            "CATALOG_MASTER1_PRODUCT_BINDING")
    return {"drive_id": pin["drive_id"], "sha256": pin["sha256"], "bytes": pin["size"]}


def _historical_manifest_row(manifest, day, category, product, product_pin=None):
    if manifest.get("schema_version") == "master-1":
        require(category == "HISTORICAL_MASTER1_PRODUCT" and product_pin is not None,
                "CATALOG_MASTER1_PRODUCT_PIN")
        return _historical_master1(manifest, day, product, product_pin)
    require(product_pin is None, "CATALOG_MASTER1_PRODUCT_PIN")
    version = manifest.get("manifest_version")
    if version == "FUTODDS_MASTER_UNIFIED_V2":
        require(manifest.get("source_file") == day and manifest.get("status") == "MASTER_PASS"
                and _zero_loss(manifest)
                and _all_gates(manifest, ("PRESERVATION_PASS", "ROUNDTRIP_PASS", "REMOTE_SHA256_PASS")),
                "CATALOG_HISTORICAL_MANIFEST_STATE")
        rows = [row for row in _rows(manifest, "artifacts")
                if row.get("name") == product and row.get("category") == category]
        require(len(rows) == 1 and rows[0].get("remote_sha256_verified") is True,
                "CATALOG_HISTORICAL_MANIFEST_PRODUCT")
        return rows[0]

    require(version in ("MASTER_AUTONOMOUS_V1", "MASTER_UNIFIED_V2"),
            "CATALOG_HISTORICAL_MANIFEST_UNSUPPORTED")
    source, verification = manifest.get("source"), manifest.get("verification")
    require(type(source) is dict and source.get("name") == day
            and type(verification) is dict
            and verification.get("master_status") == "MASTER_PASS"
            and _zero_loss(verification) and _all_gates(verification, _LEGACY_GATES),
            "CATALOG_HISTORICAL_MANIFEST_STATE")
    if version == "MASTER_AUTONOMOUS_V1":
        require(category == "HISTORICAL_VERIFIED_PRODUCT", "CATALOG_HISTORICAL_MANIFEST_CATEGORY")
        options = _rows(manifest, "products")
        counts = [verification.get(k) for k in ("remote_products_verified", "remote_products_total")]
        require(bool(options) and all(type(c) is int and c == len(options) for c in counts)
                and all(o.get("status") == "VERIFIED" and o.get("remote_readback_verified") is True
                        for o in options), "CATALOG_HISTORICAL_MANIFEST_STATE")
    else:
        require(category == "HISTORICAL_VERIFIED_INDEX", "CATALOG_HISTORICAL_MANIFEST_CATEGORY")
        require(verification.get("remote_readback") == "PASS", "CATALOG_HISTORICAL_MANIFEST_STATE")
        # No guessing identities for anonymous partitions or reused product references.
        options = _rows(manifest, "indices")
    rows = [row for row in options if row.get("name") == product]
    require(len(rows) == 1 and rows[0].get("remote_readback_verified") is True
            and rows[0].get("drive_id") != source.get("drive_id"), "CATALOG_HISTORICAL_MANIFEST_PRODUCT")
    return rows[0]


def restore_historical(remote, sqlite_snapshot, checkpoint_bytes, *, checkpoint_sha,
                       day, category, product, workdir, manifest_reference=None,
                       product_pin=None):
    """Resolve and hash an exact historic product; optional pinned fallback for index gaps."""
    require(_sha(checkpoint_sha) and hashlib.sha256(checkpoint_bytes).hexdigest() == checkpoint_sha
            and _simple_day(day), "CATALOG_CHECKPOINT_PIN")
    require(product_pin is None or (type(product_pin) is tuple and len(product_pin) == 2
            and manifest_reference is not None and category == "HISTORICAL_MASTER1_PRODUCT"),
            "CATALOG_MASTER1_PRODUCT_PIN")
    checkpoint = json.loads(checkpoint_bytes)
    state = Path(sqlite_snapshot)
    expected = checkpoint["state_sqlite_sha256"]
    require(_sha(expected) and not state.is_symlink() and state.is_file()
            and fingerprint(state)["sha256"] == expected, "CATALOG_SQLITE_PIN")
    with closing(sqlite3.connect(state.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
        require(db.execute("PRAGMA quick_check").fetchone() == ("ok",), "CATALOG_SQLITE_INVALID")
        rows = db.execute(
            """SELECT a.drive_id,a.sha256,a.bytes FROM artifact_commits a JOIN master_files m
               ON a.source_file=m.source_file WHERE a.source_file=? AND a.category=?
               AND a.name=? AND m.status='MASTER_PASS'
               AND m.information_loss=0 AND m.unresolved_discrepancies=0""",
            (day, category, product)).fetchall()
        certified = db.execute(
            """SELECT manifest_drive_id FROM master_files WHERE source_file=? AND status='MASTER_PASS'
               AND information_loss=0 AND unresolved_discrepancies=0""", (day,)).fetchall() if not rows and manifest_reference is not None else []
    name = archive.safe_name(product)
    require("/" not in name, "CATALOG_DIRECT_METADATA")
    if manifest_reference is not None:
        # Never use the fallback to conceal a duplicate or conflicting direct entry.
        require(not rows and type(manifest_reference) is dict and len(certified) == 1
                and identifier(certified[0][0]) == manifest_reference.get("drive_id"),
                "CATALOG_HISTORICAL_MANIFEST_BINDING")
        root = _fresh_work(workdir)
        require(name != "official-manifest.json", "CATALOG_DIRECT_METADATA")
        remote_id, sha, size = _historical_manifest_entry(remote, manifest_reference, day, category, name, root, product_pin)
    else:
        require(len(rows) == 1, "CATALOG_DIRECT_NOT_UNIQUE")
        remote_id, sha, size = rows[0]
        root = _fresh_work(workdir)
    require(_sha(sha) and type(size) is int and size > 0, "CATALOG_DIRECT_METADATA")
    location = root / name
    remote.download(identifier(remote_id), location, size)
    require(matches(fingerprint(location), {"size":size,"sha256":sha}), "CATALOG_DIRECT_HASH_MISMATCH")
    return location


def restore_staged_member(remote, clone_bytes, *, clone_sha, baseline_sha,
                          day, member, folder, workdir):
    """Resolve a QA-only record and verify the whole package before extracting one member."""
    require(_sha(clone_sha) and hashlib.sha256(clone_bytes).hexdigest() == clone_sha
            and _sha(baseline_sha) and _simple_day(day), "CATALOG_CLONE_PIN")
    clone = json.loads(clone_bytes)
    require(clone.get("schema") == "FUTODDS_MASTER_TX_QA_V1"
            and clone.get("base_sha256") == baseline_sha
            and hashlib.sha256(base64.b64decode(clone["base"], validate=True)).hexdigest() == baseline_sha,
            "CATALOG_BASE_PIN")
    rows = [e for e in clone["pending_commits"] if e["source"] == day]
    require(len(rows)==1 and rows[0]["status"] == "CLONE_STAGED", "CATALOG_NOT_QA_STAGED")
    reference = rows[0]
    ident = identifier(reference["manifest_id"])
    described = remote.describe(ident)
    require(described["drive_id"] == ident and described["sha256"] == reference["manifest_sha256"]
            and _sha(described["sha256"]) and type(described["size"]) is int
            and 0 < described["size"] <= 8_000_000, "CATALOG_MANIFEST_METADATA")
    root = _fresh_work(workdir)
    path = root / "pinned-manifest.json"
    remote.download(ident, path, described["size"])
    require(matches(fingerprint(path), described), "CATALOG_MANIFEST_HASH")
    manifest = read(path)
    verify_manifest(manifest)
    require(manifest["source"]["name"] == day and manifest["destination"] == identifier(folder),
            "CATALOG_WRONG_MANIFEST")
    name = archive.safe_name(member)
    matches_member = [obj for group in ("members","detached") for obj in manifest.get(group, ())
                      if obj["name"] == name]
    require(len(matches_member)==1, "CATALOG_MEMBER_NOT_UNIQUE")
    restore_contents(remote, manifest, root, extract=True, selected=lambda n:n==name)
    output = root / "contents" / name
    require(matches(fingerprint(output), matches_member[0]), "CATALOG_MEMBER_HASH")
    return output
