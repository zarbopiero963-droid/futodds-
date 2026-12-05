"""Read-only retrieval of original inventory and chronological manifest candidates."""
from pathlib import Path

from .archive import validate_entry
from .state import fingerprint, matches, read, require, save
from .transport import identifier
from .worker import init_dir, inventory, predecessor, source_entry, verify_manifest

FIELDS = "id,name,size,sha256Checksum,parents,trashed,mimeType,version"


def list_files(remote, folder, extra):
    folder = identifier(folder)
    args = {"q": f"'{folder}' in parents and trashed = false and {extra}",
            "fields": f"nextPageToken,files({FIELDS})", "pageSize": 1000,
            "supportsAllDrives": True, "includeItemsFromAllDrives": True}
    seen = set()
    for _ in range(20):
        data = remote.action("GOOGLEDRIVE_LIST_FILES", args)
        require(isinstance(data.get("files"), list), "CONNECTOR_LIST_SCHEMA")
        for file in data["files"]:
            require(file.get("trashed") is False and folder in file.get("parents", []), "DRIVE_LIST_SCOPE_MISMATCH")
            yield file
        token = data.get("nextPageToken")
        if not token:
            return
        require(isinstance(token, str) and token not in seen, "DRIVE_PAGINATION_INVALID")
        seen.add(token)
        args["pageToken"] = token
    require(False, "DRIVE_PAGINATION_LIMIT")


def blob_reference(file):
    require(str(file.get("size", "")).isdigit(), "DRIVE_SIZE_UNAVAILABLE")
    entry = {"drive_id": identifier(file.get("id")), "size": int(file["size"]), "sha256": file.get("sha256Checksum")}
    validate_entry(entry)
    return entry


def recover_inventory(remote, output, folder):
    folder = identifier(folder)
    rows = []
    native_listing=getattr(remote,"list_originals",None)
    items=native_listing(folder) if callable(native_listing) else list_files(remote, folder, "name contains '.parquet'")
    for file in items:
        reference = blob_reference(file)
        row = {"file_id": reference["drive_id"], "name": file["name"],
               "size": reference["size"], "expected_sha256": reference["sha256"]}
        source_entry(row)
        rows.append(row)
    require(len(rows) == len({row["file_id"] for row in rows}) == len({row["name"] for row in rows}) == 437,
            "AUTHORITATIVE_INVENTORY_NOT_437_UNIQUE")
    save(output, {"files": sorted(rows, key=lambda row: row["name"]), "folder": folder,
                  "hash_source": "Drive SHA-256 metadata of the original immutable blobs"})
    print(fingerprint(output)["sha256"])


def recover_predecessor(remote, root, config):
    originals = inventory(config)
    target = next(source for source in originals if source["name"] == "2025-10-02.parquet")
    expected = predecessor(originals, target)
    folder = identifier(config.get("chronological_manifest_folder"))
    name = config.get("chronological_manifest_name")
    if name:
        identifier(name.replace(".", "_"))
    query = f"name = '{name}'" if name else "name contains '.manifest.json'"
    candidates = list(list_files(remote, folder, query))
    limit = config.get("chronological_candidate_limit", 8)
    require(type(limit) is int and 1 <= limit <= 20, "INVALID_MANIFEST_CANDIDATE_LIMIT")
    require(len(candidates) <= limit, "MANIFEST_SCOPE_TOO_BROAD")
    cache = init_dir(root / "chronological-evidence")
    found = []
    for file in candidates:
        reference = blob_reference(file)
        require(reference["size"] <= 8_000_000, "MANIFEST_TOO_LARGE")
        path = cache / (reference["drive_id"] + ".json")
        if not path.exists() or not matches(fingerprint(path), reference):
            remote.download(reference["drive_id"], path, reference["size"])
        require(matches(fingerprint(path), reference), "PREDECESSOR_MANIFEST_HASH")
        manifest = read(path)
        if manifest.get("source") == expected:
            verify_manifest(manifest)
            found.append(reference)
    require(len(found) == 1, "PREDECESSOR_MANIFEST_MISSING_OR_AMBIGUOUS")
    save(root / "predecessor-candidate.json", {"predecessor_source": expected, "previous": found[0], "folder": folder})
