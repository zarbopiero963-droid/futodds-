"""Continue the real archive queue in a private lane. Never write MASTER."""
import argparse
import json
from pathlib import Path
import signal

import httpx

from . import worker
from .archive_drive_split import archive_drive_split
from .archive_master_checkpoint import BASELINE_COUNT, digest, validate_inventory
from .archive_service_profile import _private_bytes
from .archive_stage_first import _check_drive, _plan
from .master_transition import _mapping
from .production_preflight import MIN_FREE, MIN_SPLIT_STATE_FREE
from .qa_archive_commit_runner import verify_worker_receipt
from .state import Stop, canonical, lock, require, resources, save

_START = BASELINE_COUNT + 1
_MARKS = {"DRIVE_RESTORE_PASS","ZIP_MEMBERS_SHA256_PASS","ORIGINAL_SHA256_PASS","MANIFEST_READBACK_PASS"}


def _receipt(path, expected=None):
    require(path.is_file() and not path.is_symlink() and 0 < path.stat().st_size <= 262144,
            "ARCHIVE_QUEUE_RECEIPT_PATH")
    with path.open("rb") as file:
        raw = file.read(262145)
    require(len(raw)<=262144 and (expected is None or digest(raw)==expected),
            "ARCHIVE_QUEUE_RECEIPT_PIN")
    d = _mapping(raw)
    require(raw==canonical(d) and type(d.get("integrity")) is dict
            and set(d["integrity"])==_MARKS and all(v is True for v in d["integrity"].values())
            and d.get("status")=="VERIFIED", "ARCHIVE_QUEUE_RECEIPT_GATES")
    return d,digest(raw)


def _next(path, bind, seed, length):
    require(not path.is_symlink() and (not path.exists() or path.is_file()),"ARCHIVE_QUEUE_CURSOR_PATH")
    if not path.exists():
        return _START,seed
    with path.open("rb") as handle:
        raw=handle.read(8193)
    require(0<len(raw)<=8192,"ARCHIVE_QUEUE_CURSOR_PATH")
    wrapper=_mapping(raw)
    require(set(wrapper)=={"payload","sha256"} and digest(canonical(wrapper["payload"]))==wrapper["sha256"],
            "ARCHIVE_QUEUE_CURSOR_DIGEST")
    data=wrapper["payload"]
    require(type(data) is dict and set(data)=={"binding","next","predecessor_receipt"}
            and data["binding"]==bind and type(data["next"]) is int and _START<=data["next"]<=length
            and type(data["predecessor_receipt"]) is str and len(data["predecessor_receipt"])==64
            and (data["next"]!=_START or data["predecessor_receipt"]==seed),
            "ARCHIVE_QUEUE_CURSOR_BINDING")
    return data["next"],data["predecessor_receipt"]


def _receipt_path(state, source):
    day=state/source["name"].removesuffix(".parquet")
    require(not day.is_symlink() and (not day.exists() or day.is_dir()),"ARCHIVE_QUEUE_DAY_PATH")
    return day/"receipt.json"


def run_archive_queue(*, profile, profile_sha, inventory, inventory_sha, seed_receipt_sha,
                      limit, progress=lambda status: None):
    config,state,scratch=_plan(profile,profile_sha)
    raw=_private_bytes(inventory,4_000_000,inventory_sha)
    require(scratch not in Path(inventory).parents,"ARCHIVE_QUEUE_EPHEMERAL_INVENTORY")
    files=validate_inventory(raw,inventory_sha)
    require(files[BASELINE_COUNT]==config["source"] and files[BASELINE_COUNT-1]==config["prior_source"]
            and type(limit) is int and 1<=limit<=len(files)-_START,"ARCHIVE_QUEUE_START")
    cursor=state/"staged-queue-cursor.json"
    bind=digest(canonical({"profile":profile_sha,"inventory":inventory_sha,"seed_receipt":seed_receipt_sha}))
    with lock(state/"staging-first.lock"),archive_drive_split(
        read_grant=config["reader"],write_grant=config["writer"],
        originals_folder=config["originals"],legacy_folder=config["prior"]["folder"],
        destination=config["destination"],
    ) as (reader,uploader,_):
        _receipt(_receipt_path(state,files[BASELINE_COUNT]),seed_receipt_sha)
        index,previous_pin=_next(cursor,bind,seed_receipt_sha,len(files))
        newly=0
        while index<len(files) and newly<limit:
            require(not worker.stopped,"STOP_REQUESTED")
            require(resources(state)["disk_free"] >= MIN_SPLIT_STATE_FREE and
                    resources(scratch)["disk_free"] >= MIN_FREE,"ARCHIVE_QUEUE_DISK_RESERVE")
            prior,source=files[index-1],files[index]
            prev,_=_receipt(_receipt_path(state,prior),previous_pin)
            verify_worker_receipt(reader,qa_folder=config["destination"],expected_source=prior,
                                  receipt=prev,workspace=scratch)
            def before():
                _check_drive(reader,uploader,config,source_pair=(source,prior))
            before()
            p=_receipt_path(state,source)
            progress({"status":"STAGE_QUEUE_PROCESSING_NOT_MASTER","day":source["name"],"staged":index-BASELINE_COUNT})
            result=worker.process(uploader,p.parent,source,32*1024**2,prev["manifest"],False,prior,
                       scratch_directory=scratch/p.parent.name,before_remote_publication=before)
            checked,prior_pin=_receipt(p)
            require(result==checked,"ARCHIVE_QUEUE_WORKER_RECEIPT_DRIFT")
            verify_worker_receipt(reader,qa_folder=config["destination"],expected_source=source,
                                  receipt=checked,workspace=scratch)
            index+=1
            newly+=1
            previous_pin=prior_pin
            payload={"binding":bind,"next":index,"predecessor_receipt":prior_pin}
            save(cursor,{"payload":payload,"sha256":digest(canonical(payload))})
            progress({"status":"STAGE_QUEUE_DAY_VERIFIED_NOT_MASTER","day":source["name"],"staged":index-BASELINE_COUNT})
        return {"status":"STAGE_QUEUE_WINDOW_COMPLETE_NOT_MASTER","newly_verified":newly,
                "staged":index-BASELINE_COUNT,"next":None if index==len(files) else files[index]["name"],
                "master_written":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("profile","profile-sha","inventory","inventory-sha","seed-receipt-sha"):
        parser.add_argument("--"+key,required=True)
    parser.add_argument("--limit",required=True,type=int)
    args=parser.parse_args()
    signal.signal(signal.SIGTERM,worker.stop_handler)
    signal.signal(signal.SIGINT,worker.stop_handler)
    def report(d):
        print(json.dumps(d,sort_keys=True),flush=True)
    try:
        report(run_archive_queue(**vars(args),progress=report))
    except (Stop,httpx.HTTPError,OSError,ValueError,TypeError,KeyError) as fault:
        report({"status":"STAGE_QUEUE_STOPPED_NOT_MASTER",
                "reason":fault.code if isinstance(fault,Stop) else type(fault).__name__,"master_written":False})
        return 2
    return 0


if __name__=="__main__":
    raise SystemExit(main())
