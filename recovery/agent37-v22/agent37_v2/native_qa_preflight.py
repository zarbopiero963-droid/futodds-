"""Read-only readiness check for the owner-authorized Drive QA canary."""
import argparse
import json
from pathlib import Path
import sys

from .drive_v3 import DriveV3Reads, _API
from .drive_v3_oauth import GoogleOAuth
from .native_qa_supervisor import preflight
from .state import Stop, matches, read, require
from .transport import identifier
from .worker import inventory, selection

DAYS = ("2025-09-29.parquet", "2025-09-30.parquet", "2025-10-01.parquet")
PRIOR_REFS = ("reconciliation", "partition_manifest", "checksums")


def check_readiness(remote, config, sources, previous):
    destination = identifier(config.get("drive_folder"))
    folders = {identifier(config.get("originals_folder")),
               identifier(config.get("predecessor_read_folder"))}
    require(destination not in folders, "QA_DESTINATION_NOT_ISOLATED")
    require(tuple(s["name"] for s in sources) == DAYS and previous
            and previous["name"] == "2025-09-28.parquet", "NATIVE_CANARY_SEQUENCE_NOT_AUTHORIZED")
    prior = config.get("predecessor_manifest")
    require(type(prior) is dict and set(prior) in (
                {"kind", "folder", *PRIOR_REFS},
                {"kind", "folder", *PRIOR_REFS, "official_snapshot_manifest"})
            and prior["kind"] == "DW2_DIRECTORY"
            and prior["folder"] == config["predecessor_read_folder"], "QA_PREDECESSOR_REFERENCE")
    folder = remote._get_json(_API + "/" + destination, {
        "fields": "id,mimeType,trashed,shared,permissions(type,role),capabilities(canAddChildren)",
        "supportsAllDrives": "true",
    })
    require(folder.get("id") == destination and folder.get("trashed") is False
            and folder.get("mimeType") == "application/vnd.google-apps.folder"
            and folder.get("shared") is False
            and folder.get("permissions") == [{"type": "user", "role": "owner"}]
            and folder.get("capabilities") == {"canAddChildren": True}, "QA_FOLDER_ACCESS_NOT_PRIVATE_WRITABLE")
    for item in [previous, *sources]:
        observed = remote._metadata(item["drive_id"])
        require(observed["folder"] == config["originals_folder"] and observed["name"] == item["name"]
                and matches(observed, item), "QA_ORIGINAL_METADATA_MISMATCH")
    for name in PRIOR_REFS:
        ref = prior[name]
        observed = remote._metadata(ref["drive_id"])
        require(observed["folder"] == prior["folder"] and matches(observed, ref),
                "QA_PREDECESSOR_METADATA_MISMATCH")
    return {"readiness": "DRIVE_NATIVE_METADATA_VERIFIED",
            "source_metadata_checked": len(sources) + 1,
            "predecessor_metadata_checked": len(PRIOR_REFS),
            "owner_only_qa_folder": True, "drive_upload_tested": False, "lossless_tested": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--config", type=Path, required=True)
    opt = parser.parse_args()
    try:
        preflight(opt.root, opt.config)
        cfg = read(opt.config)
        files, prior = selection(cfg, inventory(cfg))
        grant = cfg.get("drive_oauth_file")
        require(type(grant) is str and Path(grant).is_absolute(), "NATIVE_OAUTH_FILE_REQUIRED")
        oauth = GoogleOAuth(grant)
        try:
            remote = DriveV3Reads(oauth, folders=[cfg["originals_folder"], cfg["predecessor_read_folder"]])
            try:
                print(json.dumps(check_readiness(remote, cfg, files, prior), sort_keys=True))
            finally:
                remote.close()
        finally:
            oauth.close()
        return 0
    except Stop as exc:
        print(exc.code, file=sys.stderr)
        return 75 if exc.transient else 2
    except (OSError, KeyError, TypeError, ValueError):
        print("QA_PREFLIGHT_CONFIG_INVALID", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
