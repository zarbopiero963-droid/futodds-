"""Read the planned single-record MASTER catalog without promoting QA entries."""
import base64
import hashlib
from pathlib import Path
import re

from . import archive
from .drive_v3 import DriveV3Reads
from .master_catalog_read import restore_historical, _fresh_work
from .master_transition import _mapping, _pinned
from .qa_archive_commit_runner import verify_worker_receipt
from .state import fingerprint, matches, require
from .transport import identifier
from .worker import restore_contents, source_entry

SCHEMA = "FUTODDS_MASTER_ARCHIVE_V3"
BASELINE_COUNT = 13
TOTAL = 437
_SHA = re.compile(r"[a-f0-9]{64}")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def validate_inventory(raw, expected_sha):
    require(_pinned(raw, expected_sha, 4_000_000), "ARCHIVE_CATALOG_INVENTORY_PIN")
    rows = _mapping(raw).get("files")
    require(type(rows) is list and len(rows) == TOTAL, "ARCHIVE_CATALOG_INVENTORY")
    entries = [source_entry(r) for r in rows]
    from datetime import date
    days = [date.fromisoformat(r["name"][:-8]) for r in entries]
    require(len({x["drive_id"] for x in entries}) == TOTAL
            and all((b-a).days == 1 for a,b in zip(days,days[1:])),
            "ARCHIVE_CATALOG_INVENTORY")
    return entries


def inspect_checkpoint(raw, *, checkpoint_sha, baseline_sha, inventory_raw,
                       inventory_sha, destination, predecessor_sha):
    """Fail closed on legacy or QA staging bytes used as a new checkpoint.

    The caller supplies independent pins. This parser is not an authorization
    to write or a substitute for authenticating the remote checkpoint.
    """
    require(_pinned(raw, checkpoint_sha, 8_000_000), "ARCHIVE_CATALOG_CHECKPOINT_PIN")
    data = _mapping(raw)
    require(set(data) == {"checkpoint_version", "baseline", "baseline_sha256",
                          "inventory_sha256", "destination", "epoch", "writer", "commits",
                          "predecessor_sha256"}
            and data["checkpoint_version"] == SCHEMA, "ARCHIVE_CATALOG_CHECKPOINT_SCHEMA")
    require(data["baseline_sha256"] == baseline_sha
            and data["inventory_sha256"] == inventory_sha
            and data["destination"] == identifier(destination)
            and type(predecessor_sha) is str and _SHA.fullmatch(predecessor_sha)
            and data["predecessor_sha256"] == predecessor_sha,
            "ARCHIVE_CATALOG_CHECKPOINT_BINDING")
    try:
        baseline = base64.b64decode(data["baseline"], validate=True)
    except (ValueError, TypeError):
        require(False, "ARCHIVE_CATALOG_BASELINE_PIN")
    require(_pinned(baseline, baseline_sha, 1_048_576), "ARCHIVE_CATALOG_BASELINE_PIN")
    old = _mapping(baseline)
    files = validate_inventory(inventory_raw, inventory_sha)
    require(old.get("checkpoint_version") == "MASTER_UNIFIED_V2"
            and old.get("master_pass_files") == BASELINE_COUNT and old.get("total_files") == TOTAL
            and old.get("last_master_pass") == files[BASELINE_COUNT-1]["name"]
            and old.get("next_file") == files[BASELINE_COUNT]["name"]
            and type(old.get("state_sqlite_sha256")) is str
            and _SHA.fullmatch(old["state_sqlite_sha256"])
            and identifier(old.get("last_manifest_drive_id")),
            "ARCHIVE_CATALOG_BASELINE_SCHEMA")
    require(type(data["epoch"]) is int and data["epoch"] > 0
            and type(data["writer"]) is str and re.fullmatch(r"[a-zA-Z0-9_-]{1,80}", data["writer"]),
            "ARCHIVE_CATALOG_FENCE")
    commits = data["commits"]
    require(type(commits) is list and len(commits) <= TOTAL-BASELINE_COUNT,
            "ARCHIVE_CATALOG_COMMITS")
    used_ids = {row["drive_id"] for row in files}
    prior_ref = None
    marks = ("DRIVE_RESTORE_PASS", "ZIP_MEMBERS_SHA256_PASS",
             "ORIGINAL_SHA256_PASS", "MANIFEST_READBACK_PASS")
    from .state import canonical
    for i, record in enumerate(commits, BASELINE_COUNT):
        require(type(record) is dict and set(record) == {"source", "manifest", "previous",
                                                       "status", "integrity"}
                and record["source"] == files[i] and record["status"] == "MASTER_PASS"
                and type(record["integrity"]) is dict and set(record["integrity"]) == set(marks)
                and all(record["integrity"][g] is True for g in marks),
                "ARCHIVE_CATALOG_COMMIT")
        ref = record["manifest"]
        archive.validate_entry(ref)
        ident = identifier(ref.get("drive_id"))
        require(ident not in used_ids and 0 < ref["size"] <= 8_000_000, "ARCHIVE_CATALOG_MANIFEST")
        used_ids.add(ident)
        previous = record["previous"]
        if prior_ref is None:
            require(type(previous) is dict and previous.get("kind") == "DW2_DIRECTORY"
                    and type(previous.get("official_snapshot_manifest")) is dict
                    and digest(canonical(previous)) == predecessor_sha
                    and type(previous["official_snapshot_manifest"].get("path")) is str
                    and bool(previous["official_snapshot_manifest"]["path"])
                    and type(previous["official_snapshot_manifest"].get("sha256")) is str
                    and _SHA.fullmatch(previous["official_snapshot_manifest"]["sha256"])
                    and type(previous["official_snapshot_manifest"].get("size")) is int
                    and 0 < previous["official_snapshot_manifest"]["size"] <= 8_000_000,
                    "ARCHIVE_CATALOG_FIRST_PREDECESSOR")
        else:
            require(canonical(previous) == canonical(prior_ref), "ARCHIVE_CATALOG_CHAIN")
        prior_ref = ref
    position = BASELINE_COUNT + len(commits)
    return {"historic_checkpoint": baseline, "records": tuple(commits), "master_pass": position,
            "next_file": files[position]["name"] if position < TOTAL else None}


def restore_catalog_product(remote, projection, sqlite_snapshot, *, baseline_sha, day,
                            destination, member, workdir, historical_category=None, historical_manifest_reference=None,
                            historical_product_pin=None):
    """Resolve old direct products or archive members using the same read entry point."""
    entries = [row for row in projection["records"] if row["source"]["name"] == day]
    if not entries:
        require(historical_category is not None, "ARCHIVE_CATALOG_NOT_FOUND")
        return restore_historical(remote, sqlite_snapshot, projection["historic_checkpoint"],
                                  checkpoint_sha=baseline_sha, day=day,
                                  category=historical_category, product=member, workdir=workdir,
                                  manifest_reference=historical_manifest_reference,
                                  product_pin=historical_product_pin)
    require(isinstance(remote, DriveV3Reads) and len(entries) == 1 and historical_category is None
            and historical_manifest_reference is None and historical_product_pin is None,
            "ARCHIVE_CATALOG_AMBIGUOUS_PRODUCT")
    record = entries[0]
    receipt = {**record, "status": "VERIFIED"}
    root = _fresh_work(workdir)
    raw = verify_worker_receipt(remote, qa_folder=destination, expected_source=record["source"],
                                receipt=receipt, workspace=root)
    manifest = _mapping(raw)
    require(manifest.get("previous") == record["previous"], "ARCHIVE_CATALOG_MANIFEST_PREDECESSOR")
    wanted = archive.safe_name(member)
    candidates = [m for group in ("members","detached") for m in manifest.get(group, ()) if m["name"] == wanted]
    require(len(candidates) == 1, "ARCHIVE_CATALOG_NOT_FOUND")
    restore_contents(remote, manifest, root, extract=True, selected=lambda n: n == wanted)
    path = Path(root) / "contents" / wanted
    require(matches(fingerprint(path), candidates[0]), "ARCHIVE_CATALOG_PRODUCT_PIN")
    return path
