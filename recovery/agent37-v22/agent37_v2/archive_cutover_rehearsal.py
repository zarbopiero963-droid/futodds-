"""Build the empty archive baseline in memory, without acquiring any write authority."""
import base64

from .archive_master_checkpoint import SCHEMA, digest, inspect_checkpoint, validate_inventory
from .drive_v2_cas import Snapshot
from .legacy_directory import _bounded_entry
from .legacy_handoff_gate import inspect_handoff
from .master_transition import _mapping, _pinned
from .state import canonical, require
from .transport import identifier


def rehearse_seed(*, checkpoint_reader, lock_reader, checkpoint_sha, lock_sha,
                  inventory_raw, inventory_sha, destination, catalog_id,
                  predecessor, predecessor_sha, predecessor_snapshot, epoch, writer):
    """Project the first cursor without publishing it or treating pause as a fence."""
    def observe(reader, observations):
        value = reader()
        observations.append(value)
        return value

    cp, lk = [], []
    inspect_handoff(lambda: observe(checkpoint_reader, cp), lambda: observe(lock_reader, lk),
                    checkpoint_sha=checkpoint_sha, lock_sha=lock_sha)
    legacy = _mapping(cp[0].body)
    files = validate_inventory(inventory_raw, inventory_sha)
    prior = files[12]
    require(type(predecessor) is dict and set(predecessor) ==
            {"kind", "folder", "reconciliation", "partition_manifest", "checksums",
             "official_snapshot_manifest"} and predecessor["kind"] == "DW2_DIRECTORY",
            "SEED_PREDECESSOR_REFERENCE")
    metadata = [_bounded_entry(predecessor[key], cap)["drive_id"] for key, cap in
                (("reconciliation", 8_000_000), ("partition_manifest", 8_000_000), ("checksums", 128_000))]
    manifest_id = identifier(legacy.get("last_manifest_drive_id"))
    destination, catalog_id = identifier(destination), identifier(catalog_id)
    reserved = {row["drive_id"] for row in files}
    distinct = [cp[0].record_id, lk[0].record_id, identifier(predecessor["folder"]),
                manifest_id, destination, catalog_id, *metadata]
    require(len(set(distinct)) == len(distinct) and not reserved.intersection(distinct),
            "SEED_OBJECT_ALIAS")
    ref = predecessor["official_snapshot_manifest"]
    require(type(ref) is dict and set(ref) == {"path", "size", "sha256"}
            and type(ref["path"]) is str and bool(ref["path"])
            and type(ref["size"]) is int and type(predecessor_snapshot) is Snapshot
            and predecessor_snapshot.record_id == manifest_id
            and _pinned(predecessor_snapshot.body, ref["sha256"], 1_000_000)
            and len(predecessor_snapshot.body) == ref["size"]
            and _pinned(canonical(predecessor), predecessor_sha, 1_000_000),
            "SEED_PREDECESSOR_PIN")
    manifest = _mapping(predecessor_snapshot.body)
    require(manifest.get("manifest_version") == "FUTODDS_MASTER_UNIFIED_V2"
            and manifest.get("source_file") == prior["name"]
            and manifest.get("source_drive_id") == prior["drive_id"]
            and manifest.get("status") == "MASTER_PASS"
            and type(manifest.get("information_loss")) is int and manifest["information_loss"] == 0
            and type(manifest.get("unresolved_discrepancies")) is int and manifest["unresolved_discrepancies"] == 0
            and type(manifest.get("gates")) is dict
            and all(manifest["gates"].get(key) is True for key in
                    ("PRESERVATION_PASS", "ROUNDTRIP_PASS", "REMOTE_SHA256_PASS")),
            "SEED_PREDECESSOR_CERTIFICATION")
    body = canonical({"checkpoint_version": SCHEMA, "baseline": base64.b64encode(cp[0].body).decode(),
                      "baseline_sha256": checkpoint_sha, "inventory_sha256": inventory_sha,
                      "destination": destination, "epoch": epoch, "writer": writer,
                      "commits": [], "predecessor_sha256": predecessor_sha})
    result = inspect_checkpoint(body, checkpoint_sha=digest(body), baseline_sha=checkpoint_sha,
                                inventory_raw=inventory_raw, inventory_sha=inventory_sha,
                                destination=destination, predecessor_sha=predecessor_sha)
    return {"status": "UNPUBLISHED_REHEARSAL", "seed_sha256": digest(body), "catalog_id": catalog_id,
            "master_pass": result["master_pass"], "next_file": result["next_file"],
            "legacy_writer_excluded": False, "production_write_authorized_by_report": False}
