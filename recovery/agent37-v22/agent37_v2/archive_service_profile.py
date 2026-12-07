"""Validate the proposed archive service profile without starting any process."""
import argparse
import json
import os
from pathlib import Path
import re
import stat

from .archive_day_cycle import _check_private
from .archive_master_checkpoint import BASELINE_COUNT, TOTAL, digest, validate_inventory
from .drive_v2_cas import _STRONG_ETAG
from .legacy_directory import _bounded_entry
from .master_transition import _mapping, _pinned
from .narrow_grant_probe import _records
from .production_preflight import _V2, load_config
from .state import Stop, canonical, require
from .transport import identifier

_NAME = re.compile(r"FUTODDS_ARCHIVE_(?:CATALOG|WRITER)_[a-f0-9]{32}\.json")
_SCOPE = "ARCHIVE_SERVICE_PROFILE_V1"


def _private_bytes(path, maximum, expected):
    require(type(path) is str and bool(path), "ARCHIVE_SERVICE_PROFILE_PATH")
    p = Path(path)
    _check_private(p.parent)
    require(p == p.resolve() and p.is_file() and not p.is_symlink(),
            "ARCHIVE_SERVICE_PROFILE_PATH")
    meta = p.stat()
    require(0 < meta.st_size <= maximum and (os.name != "posix" or
            (meta.st_uid == os.geteuid() and stat.S_IMODE(meta.st_mode) == 0o600)),
            "ARCHIVE_SERVICE_PROFILE_PATH")
    with p.open("rb") as f:
        raw = f.read(maximum + 1)
    require(_pinned(raw, expected, maximum), "ARCHIVE_SERVICE_PROFILE_PIN")
    return raw


def bind_profile(profile, profile_sha):
    """Bind all input objects and the split-volume preflight to one exact profile."""
    d = _mapping(_private_bytes(str(profile), 262144, profile_sha))
    require(set(d) == {"schema","preflight","preflight_sha256","inventory","inventory_sha256",
                       "predecessor","predecessor_sha256","legacy_etags","catalog","claim",
                       "segment_bytes"} and d["schema"] == _SCOPE, "ARCHIVE_SERVICE_PROFILE_SCHEMA")
    require(type(d["segment_bytes"]) is int and 0 < d["segment_bytes"] <= 1024**3,
            "ARCHIVE_SERVICE_PROFILE_SEGMENT")
    _private_bytes(d["preflight"],262144,d["preflight_sha256"])
    pre = load_config(d["preflight"],d["preflight_sha256"])
    require(pre["schema"] == _V2, "ARCHIVE_SERVICE_PROFILE_SPLIT_REQUIRED")
    drive = pre["drive"]
    require(type(drive) is dict and set(drive) == {"records","destination","origins"},
            "ARCHIVE_SERVICE_PROFILE_DRIVE")
    records = _records(drive["records"])
    destination = identifier(drive["destination"]["id"])
    originals = identifier(drive["origins"]["folder"])
    previous = d["predecessor"]
    require(type(previous) is dict and set(previous) ==
            {"kind","folder","reconciliation","partition_manifest","checksums","official_snapshot_manifest"}
            and previous["kind"] == "DW2_DIRECTORY"
            and digest(canonical(previous)) == d["predecessor_sha256"],
            "ARCHIVE_SERVICE_PROFILE_PREDECESSOR")
    historical = identifier(previous["folder"])
    artifacts = [_bounded_entry(previous[key], cap)["drive_id"] for key,cap in
                 (("reconciliation",8_000_000),("partition_manifest",8_000_000),("checksums",128_000))]
    official = previous["official_snapshot_manifest"]
    require(type(official) is dict and set(official) == {"path","size","sha256"}
            and type(official["path"]) is str and bool(official["path"])
            and type(official["size"]) is int and 0 < official["size"] <= 1_000_000
            and type(official["sha256"]) is str and re.fullmatch(r"[a-f0-9]{64}",official["sha256"]),
            "ARCHIVE_SERVICE_PROFILE_PREDECESSOR")
    etags = d["legacy_etags"]
    require(type(etags) is list and len(etags) == 2 and
            all(type(t) is str and _STRONG_ETAG.fullmatch(t) for t in etags),
            "ARCHIVE_SERVICE_PROFILE_ETAGS")
    for role, name in (("catalog","CATALOG"),("claim","WRITER")):
        v = d[role]
        require(type(v) is dict and set(v) == {"id","title"} and
                type(v["title"]) is str and _NAME.fullmatch(v["title"]) and
                v["title"].startswith("FUTODDS_ARCHIVE_"+name+"_"), "ARCHIVE_SERVICE_PROFILE_RECORD")
    inventory = _private_bytes(d["inventory"],4_000_000,d["inventory_sha256"])
    files = validate_inventory(inventory,d["inventory_sha256"])
    require(Path(pre["scratch_workspace"]) not in Path(d["inventory"]).parents,
            "ARCHIVE_SERVICE_PROFILE_EPHEMERAL_REFERENCE")
    identities = [originals,historical,destination,identifier(d["catalog"]["id"]),
                  identifier(d["claim"]["id"]),*(record["id"] for record in records.values()),*artifacts]
    require(len(set(identities)) == len(identities)
            and not set(identities).intersection(f["drive_id"] for f in files),
            "ARCHIVE_SERVICE_PROFILE_ALIAS")
    return {"preflight":pre,"proposal":d,
            "pins":{"inventory_raw":inventory,"inventory_sha":d["inventory_sha256"],
                    "baseline_sha":records["checkpoint"]["sha256"],"destination":destination,
                    "predecessor_sha":d["predecessor_sha256"]},
            "first_candidate":files[BASELINE_COUNT]["name"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--sha256", required=True)
    args = parser.parse_args()
    try:
        profile = bind_profile(args.profile,args.sha256)
    except (Stop, OSError, ValueError, TypeError, KeyError) as fault:
        print(json.dumps({"status":"PROFILE_REFUSED","reason":fault.code if isinstance(fault,Stop)
                          else type(fault).__name__}))
        return 2
    print(json.dumps({"status":"PROFILE_BOUND_NO_AUTHORITY","baseline_records":BASELINE_COUNT,
                      "inventory_count":TOTAL,"first_candidate":profile["first_candidate"],
                      "legacy_writer_excluded":False,"production_started":False}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
