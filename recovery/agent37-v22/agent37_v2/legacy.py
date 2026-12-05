"""Reconcile legacy ZIP and detached products using independently trusted hashes."""
from . import archive, science
from .state import Journal, fingerprint, matches, read, require, save
from .worker import VERSION, init_dir, prior_from_manifest, publish, purge_certified, run_science, signature


def recertify(remote, run_root, config):
    from pathlib import Path
    from time import time
    from .worker import inventory, predecessor, source_entry

    spec = read(Path(config["legacy_inventory"]))
    source = source_entry(spec["source"])
    require(source["name"] in {"2025-10-02.parquet", "2025-10-03.parquet", "2025-10-04.parquet"},
            "LEGACY_TARGET_OUTSIDE_MANDATE")
    expected_previous = predecessor(inventory(config), source)
    require(expected_previous == spec.get("predecessor_source"), "LEGACY_PREDECESSOR_MISMATCH")
    directory = init_dir(run_root / ("legacy-" + source["drive_id"]))
    receipts = init_dir(run_root / "recertified")
    receipt = receipts / (source["drive_id"] + ".json")
    journal = Journal(directory / "checkpoint.json", {"inventory_sha256": signature(spec), "folder": remote.folder})
    if journal.data.get("receipt"):
        require(journal.data["receipt"] == read(receipt), "RECEIPT_CHANGED")
        purge_certified(remote, journal, directory, staged_manifest_only=True)
        return
    if "legacy_objects_checked" not in journal.data:
        from .transport import identifier as validate_id
        folder = validate_id(spec["legacy_folder"])
        seen = set()
        for artifact in [spec["archive"], *spec.get("detached", [])]:
            for segment in artifact["segments"]:
                ids = remote.find_drive(segment["name"], folder)
                if ids != [segment["drive_id"]] or segment["drive_id"] in seen:
                    journal.record("LEGACY_ANOMALY", object=segment["name"], candidates=ids)
                    require(False, "LEGACY_MISSING_DUPLICATE_OR_WRONG_FOLDER")
                seen.add(segment["drive_id"])
        journal.data["legacy_objects_checked"] = True
        journal.record("LEGACY_OBJECTS_RECONCILED")
    contents = init_dir(directory / "contents")
    if "gates" not in journal.data:
        from .worker import restore_contents
        restore_contents(remote, spec, directory, extract=True)
        reference, predecessor = spec.get("previous"), spec.get("predecessor_source")
        prev, prev_norm = prior_from_manifest(remote, reference, directory / "predecessor", predecessor)
        local_source = contents / source["name"]
        require(matches(fingerprint(local_source), source), "LEGACY_ORIGINAL_HASH")
        gates = run_science("certify", local_source, contents, {"previous_source": str(prev),
                            "previous_norm": str(prev_norm)})
        save(directory / "gates.json", gates)
        journal.record("LEGACY_SCIENTIFIC_RESULTS")
        science.check(gates)
        journal.data["gates"] = gates
        journal.record("LEGACY_SCIENTIFIC_PASS")
    manifest = {"schema": VERSION, "source": source, "gates": journal.data["gates"], "members": spec["members"],
                "archive": spec["archive"], "detached": spec.get("detached", []),
                "previous": spec["previous"], "destination": remote.folder, "provenance": "legacy-recertification",
                "integrity": {"DRIVE_RESTORE_PASS": True, "ZIP_MEMBERS_SHA256_PASS": True,
                              "ORIGINAL_SHA256_PASS": True}}
    manifest_path = directory / "manifest.json"
    save(manifest_path, manifest)
    raw = fingerprint(manifest_path)
    identifier = publish(remote, journal, manifest_path, raw, f"futodds-v2-legacy-{raw['sha256'][:30]}.manifest.json")
    readback = directory / "manifest.readback.json"
    remote.download(identifier, readback, raw["size"])
    require(matches(fingerprint(readback), raw), "LEGACY_MANIFEST_READBACK")
    final = {"status": "VERIFIED", "source": source, "manifest": {**raw, "drive_id": identifier}, "certified_at": time(),
             "integrity": {**manifest["integrity"], "MANIFEST_READBACK_PASS": True}}
    save(receipt, final)
    journal.data["receipt"] = final
    journal.record("FINAL_RECEIPT")
    purge_certified(remote, journal, directory, staged_manifest_only=True)
    # Keep reconciliation evidence, including the original receipts and segment inventory.
