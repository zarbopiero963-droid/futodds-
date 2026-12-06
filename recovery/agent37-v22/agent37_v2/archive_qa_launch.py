"""Run the chronological archive service against an explicitly authorized QA clone."""
import argparse
from contextlib import ExitStack
from pathlib import Path
import re
import sys

from .archive_day_cycle import _check_private, run_one_day
from .archive_master_checkpoint import BASELINE_COUNT, digest, inspect_checkpoint, validate_inventory
from .archive_service import run_foreground
from .drive_v2_cas import PinnedRecordCAS
from .drive_v3 import DriveV3Reads, _API
from .drive_v3_oauth import GoogleOAuth
from .drive_v3_upload import DriveV3Uploads
from .master_transition import _mapping, _pinned
from .state import Stop, canonical, read, require
from .transport import identifier

_NAME = re.compile(r"FUTODDS_QA_ARCHIVE_V3_[a-f0-9]{32}\.json")
_SHA = re.compile(r"[a-f0-9]{64}")


def load_profile(workspace, config, config_sha):
    root, path = Path(workspace), Path(config)
    _check_private(root)
    require(path.is_file() and not path.is_symlink() and path.stat().st_size <= 262144,
            "ARCHIVE_QA_PROFILE_PATH")
    payload=path.read_bytes()
    require(_pinned(payload,config_sha,262144),"ARCHIVE_QA_PROFILE_PIN")
    d=_mapping(payload)
    require(set(d)=={"schema","record_id","title","qa_folder","originals_folder",
                      "inventory","inventory_sha","baseline_sha","predecessor_sha",
                      "first_previous","epoch","writer","grant","receipt_root"}
            and d["schema"]=="ARCHIVE_QA_SERVICE_V1" and type(d["title"]) is str
            and _NAME.fullmatch(d["title"]), "ARCHIVE_QA_PROFILE_SCHEMA")
    require(identifier(d["qa_folder"]) != identifier(d["originals_folder"])
            and identifier(d["record_id"]) not in {d["qa_folder"], d["originals_folder"]}
            and d["epoch"]==1 and type(d["epoch"]) is int
            and type(d["writer"]) is str and re.fullmatch(r"qa-cycle-[a-f0-9]{32}",d["writer"]),
            "ARCHIVE_QA_PROFILE_IDENTITY")
    consent=root/"ARCHIVE_QA_SERVICE_AUTHORIZED.json"
    require(not consent.is_symlink() and consent.is_file()
            and read(consent)=={"scope":"ARCHIVE_QA_ONLY","profile_sha256":config_sha},
            "ARCHIVE_QA_PROFILE_NOT_AUTHORIZED")
    require(type(d["baseline_sha"]) is str and _SHA.fullmatch(d["baseline_sha"])
            and digest(canonical(d["first_previous"])) == d["predecessor_sha"],
            "ARCHIVE_QA_BASELINE_PIN")
    for field in ("inventory","grant","receipt_root"):
        p=Path(d[field])
        require(p.is_absolute() and p==p.resolve() and not p.is_symlink(),"ARCHIVE_QA_ARTIFACT_PATH")
    inv=Path(d["inventory"])
    require(inv.is_file() and inv.stat().st_size <= 4_000_000,"ARCHIVE_QA_INVENTORY_PATH")
    inventory_raw=inv.read_bytes()
    files=validate_inventory(inventory_raw,d["inventory_sha"])
    return root,d,files,inventory_raw


def run_qa(workspace, config, config_sha):
    root,d,files,inventory_raw=load_profile(workspace,config,config_sha)
    pins={"baseline_sha":d["baseline_sha"],"inventory_raw":inventory_raw,
          "inventory_sha":d["inventory_sha"],"destination":d["qa_folder"],
          "predecessor_sha":d["predecessor_sha"]}
    with ExitStack() as stack:
        auth=GoogleOAuth(d["grant"])
        stack.callback(auth.close)
        reader=DriveV3Reads(auth,folders=[d["originals_folder"],d["qa_folder"]])
        stack.callback(reader.close)
        uploader=DriveV3Uploads(auth,folders=[d["originals_folder"]],write_folder=d["qa_folder"])
        stack.callback(uploader.close)
        cas=PinnedRecordCAS(file_id=d["record_id"],folder_id=d["qa_folder"],
                            title=d["title"],access_token=auth)
        stack.callback(cas.close)

        folder=reader._get_json(_API+"/"+d["qa_folder"],{
            "fields":"id,mimeType,trashed,shared,permissions(type,role)",
            "supportsAllDrives":"true",
        })
        require(folder=={"id":d["qa_folder"],"mimeType":"application/vnd.google-apps.folder",
                         "trashed":False,"shared":False,"permissions":[{"type":"user","role":"owner"}]},
                "ARCHIVE_QA_FOLDER_NOT_ISOLATED")

        def lease(snapshot, epoch, writer):
            parsed=_mapping(snapshot.body)
            return (snapshot.record_id==d["record_id"] and parsed.get("destination")==d["qa_folder"]
                    and (parsed.get("epoch"),parsed.get("writer"))==(epoch,writer)==(d["epoch"],d["writer"]))

        def existing_receipt(_uploader,_workspace,source,_segment,_previous,_first,_expected):
            require(source in files[BASELINE_COUNT:BASELINE_COUNT+3],"ARCHIVE_QA_RECEIPT_LIMIT")
            receipt=Path(d["receipt_root"])/("job-"+identifier(source["drive_id"]))/"receipt.json"
            require(receipt.is_file() and not receipt.is_symlink() and receipt==receipt.resolve()
                    and receipt.stat().st_size<=262144,"ARCHIVE_QA_RECEIPT_PIN")
            return read(receipt)

        def step(recovery_only=False):
            snap=cas.snapshot()
            view=inspect_checkpoint(snap.body,checkpoint_sha=digest(snap.body),**pins)
            require(view["master_pass"] <= BASELINE_COUNT+3,"ARCHIVE_QA_LIMIT")
            if view["master_pass"]==BASELINE_COUNT+3 and not (root/"archive-cycle.json").exists():
                return "APPEND_HOLD_ABSENT" if recovery_only else "ARCHIVE_COMPLETE"
            return run_one_day(workspace=root,cas=cas,reader=reader,uploader=uploader,segment_bytes=1024**2,
                               lease_probe=lease,epoch=d["epoch"],writer=d["writer"],pins=pins,
                               first_previous=d["first_previous"],run_worker=existing_receipt,
                               recovery_only=recovery_only)

        return run_foreground(workspace=root,service_pin=config_sha,step=step,
                              recover_only=lambda:step(True))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace",required=True)
    parser.add_argument("--profile",required=True)
    parser.add_argument("--sha256",required=True)
    args=parser.parse_args()
    try:
        result=run_qa(args.workspace,args.profile,args.sha256)
    except Stop as exc:
        print(exc.code,file=sys.stderr)
        return 2
    print("QA_SERVICE_"+result)
    return 0 if result in {"COMPLETE","STOPPED"} else 2


if __name__=="__main__":
    sys.exit(main())
