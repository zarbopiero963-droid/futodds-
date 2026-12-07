"""Publish the first residual archive to an isolated lane, never to MASTER."""
import argparse
import json
from pathlib import Path
import signal

import httpx

from . import worker
from .archive import validate_entry
from .archive_day_cycle import _check_private
from .archive_drive_split import archive_drive_split
from .archive_service_profile import _private_bytes
from .drive_v3 import _API
from .legacy_directory import _bounded_entry
from .master_transition import _mapping
from .production_preflight import MIN_FREE, MIN_SPLIT_STATE_FREE
from .state import Stop, lock, require, resources
from .transport import identifier

_NAME = "FUTODDS_NATIVE_PRODUCTION_ARCHIVES_APP"
_FIELDS = {"schema","workspace","scratch","reader","writer","destination","destination_parent",
           "originals","source","prior_source","prior","official_manifest_sha"}


def _plan(path, sha):
    require(type(path) is str, "ARCHIVE_STAGE_PROFILE")
    d = _mapping(_private_bytes(path, 262144, sha))
    require(set(d) == _FIELDS and d["schema"] == "FUTODDS_FIRST_ARCHIVE_STAGE_V1",
            "ARCHIVE_STAGE_PROFILE")
    state, scratch = Path(d["workspace"]), Path(d["scratch"])
    _check_private(state)
    _check_private(scratch)
    require(not (state == scratch or state in scratch.parents or scratch in state.parents)
            and state.stat().st_dev != scratch.stat().st_dev,
            "ARCHIVE_STAGE_SPLIT_REQUIRED")
    require(all(scratch not in Path(d[k]).parents and Path(d[k]).is_absolute()
                and Path(d[k]) == Path(d[k]).resolve()
                for k in ("reader","writer")) and scratch not in Path(path).parents,
            "ARCHIVE_STAGE_EPHEMERAL_REFERENCE")
    for key, day in (("source","2025-09-29"),("prior_source","2025-09-28")):
        entry=d[key]
        require(type(entry) is dict and set(entry)=={"name","size","sha256","drive_id"}
                and entry["name"]==day+".parquet","ARCHIVE_STAGE_DAY")
        validate_entry(entry)
    previous = d["prior"]
    require(type(previous) is dict and set(previous)=={"kind","folder","reconciliation",
            "partition_manifest","checksums","official_snapshot_manifest"}
            and previous["kind"]=="DW2_DIRECTORY","ARCHIVE_STAGE_PREDECESSOR")
    ref = previous["official_snapshot_manifest"]
    require(type(ref) is dict and set(ref)=={"path","size","sha256"},
            "ARCHIVE_STAGE_PREDECESSOR")
    validate_entry({"name":ref["path"],"size":ref["size"],"sha256":ref["sha256"]})
    require(ref["sha256"]==d["official_manifest_sha"],"ARCHIVE_STAGE_PREDECESSOR")
    artifacts = [_bounded_entry(previous[key], cap)["drive_id"] for key,cap in
                 (("reconciliation",8_000_000),("partition_manifest",8_000_000),("checksums",128_000))]
    ids = list(map(identifier,[d["destination"],d["destination_parent"],d["originals"],
         previous["folder"],d["source"]["drive_id"],d["prior_source"]["drive_id"],*artifacts]))
    require(len(set(ids))==len(ids),"ARCHIVE_STAGE_OBJECT_ALIAS")
    return d,state,scratch


def _check_drive(reader, uploader, config, *, source_pair=None):
    dest = config["destination"]
    meta = uploader._get_json(_API+"/"+dest,{
        "fields":"id,name,parents,mimeType,trashed,ownedByMe,shared,permissions(type,role),isAppAuthorized,capabilities(canAddChildren)"})
    require(meta=={"id":dest,"name":_NAME,"parents":[config["destination_parent"]],
             "mimeType":"application/vnd.google-apps.folder","trashed":False,"ownedByMe":True,
             "shared":False,"permissions":[{"type":"user","role":"owner"}],
             "isAppAuthorized":True,"capabilities":{"canAddChildren":True}},"ARCHIVE_STAGE_DESTINATION")
    for ref in ((config["source"],config["prior_source"]) if source_pair is None else source_pair):
        source=reader._metadata(ref["drive_id"])
        require(source["folder"]==config["originals"] and
                all(source[k]==ref[k] for k in ("name","size","sha256")),"ARCHIVE_STAGE_ORIGINAL_DRIFT")


def stage(path, sha, *, transport=None, token_transport=None):
    config, state, scratch = _plan(path,sha)
    with lock(state/"staging-first.lock"), archive_drive_split(
        read_grant=config["reader"],write_grant=config["writer"],
        originals_folder=config["originals"],legacy_folder=config["prior"]["folder"],
        destination=config["destination"],transport=transport,token_transport=token_transport,
    ) as (reader,uploader,_):
        def before_publication():
            _check_drive(reader,uploader,config)

        require(resources(state)["disk_free"] >= MIN_SPLIT_STATE_FREE and
                resources(scratch)["disk_free"] >= MIN_FREE,"ARCHIVE_STAGE_DISK_RESERVE")
        before_publication()
        result=worker.process(uploader,state/"2025-09-29",config["source"],32*1024**2,
            config["prior"],False,config["prior_source"],scratch_directory=scratch/"2025-09-29",
            before_remote_publication=before_publication)
        marks={"DRIVE_RESTORE_PASS","ZIP_MEMBERS_SHA256_PASS","ORIGINAL_SHA256_PASS","MANIFEST_READBACK_PASS"}
        require(result.get("status")=="VERIFIED" and result.get("source")==config["source"]
                and type(result.get("integrity")) is dict and set(result["integrity"])==marks
                and all(result["integrity"][k] is True for k in marks),"ARCHIVE_STAGE_MISSING_GATE")
        return {"status":"FIRST_ARCHIVE_STAGED_NOT_MASTER","day":"2025-09-29",
                "integrity":result["integrity"],"master_written":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile",required=True)
    parser.add_argument("--sha256",required=True)
    args=parser.parse_args()
    signal.signal(signal.SIGTERM,worker.stop_handler)
    signal.signal(signal.SIGINT,worker.stop_handler)
    try:
        result=stage(args.profile,args.sha256)
    except (Stop,httpx.HTTPError,OSError,ValueError,TypeError,KeyError) as fault:
        print(json.dumps({"status":"STAGE_STOPPED_NOT_MASTER",
                          "reason":fault.code if isinstance(fault,Stop) else type(fault).__name__,
                          "master_written":False}),flush=True)
        return 2
    print(json.dumps(result,sort_keys=True),flush=True)
    return 0


if __name__=="__main__":
    raise SystemExit(main())
