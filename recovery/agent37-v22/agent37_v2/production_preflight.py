"""Read-only FUTODDS production preflight. It cannot start a service or mutate Drive."""
import argparse
from contextlib import ExitStack
import json
from pathlib import Path
import re
import sys

from .archive_day_cycle import _check_private
from .drive_v2_cas import PinnedRecordCAS
from .drive_v3_oauth import GoogleOAuth
from .legacy_handoff_gate import inspect_handoff
from .master_transition import _mapping, _pinned
from .narrow_grant_probe import DRIVE_FILE, DRIVE_READ
from .production_drive_admission import probe_destination
from .state import Stop, require, resources

_TITLE = re.compile(r"[A-Za-z0-9._-]{1,128}")
MIN_FREE = 2 * 1024**3
MIN_SPLIT_STATE_FREE = 256 * 1024**2
_FIELDS = {"schema", "drive", "reader_grant", "writer_grant", "titles", "workspace"}
_V1 = "ARCHIVE_PRODUCTION_PREFLIGHT_V1"
_V2 = "ARCHIVE_PRODUCTION_PREFLIGHT_V2"


def load_config(path, sha):
    p=Path(path)
    _check_private(p.parent)
    require(p.is_file() and not p.is_symlink() and p.stat().st_size<=262144,
            "ARCHIVE_PRODUCTION_PREFLIGHT_PATH")
    raw=p.read_bytes()
    require(_pinned(raw,sha,262144),"ARCHIVE_PRODUCTION_PREFLIGHT_PIN")
    d=_mapping(raw)
    schema=d.get("schema")
    require((schema==_V1 and set(d)==_FIELDS)
            or (schema==_V2 and set(d)==_FIELDS|{"scratch_workspace"}),
            "ARCHIVE_PRODUCTION_PREFLIGHT_SCHEMA")
    require(type(d["titles"]) is dict and set(d["titles"])=={"checkpoint","lock"}
            and all(type(t) is str and _TITLE.fullmatch(t) and not t.startswith("FUTODDS_QA_")
                    for t in d["titles"].values()),"ARCHIVE_PRODUCTION_PREFLIGHT_TITLE")
    for field in ("reader_grant","writer_grant"):
        grant=Path(d[field])
        _check_private(grant.parent)
        require(grant.is_file() and not grant.is_symlink(),"ARCHIVE_PRODUCTION_PREFLIGHT_GRANT")
    r,w=Path(d["reader_grant"]),Path(d["writer_grant"])
    require(not r.samefile(w),"ARCHIVE_PRODUCTION_PREFLIGHT_SAME_GRANT")
    state=Path(d["workspace"])
    _check_private(state)
    if schema==_V2:
        scratch=Path(d["scratch_workspace"])
        _check_private(scratch)
        require(not (state==scratch or state in scratch.parents or scratch in state.parents),
                "ARCHIVE_PRODUCTION_PREFLIGHT_OVERLAP")
        for grant in (r,w):
            require(scratch not in grant.resolve().parents,
                    "ARCHIVE_PRODUCTION_PREFLIGHT_GRANT_IN_SCRATCH")
        require(state.stat().st_dev!=scratch.stat().st_dev,
                "ARCHIVE_PRODUCTION_PREFLIGHT_SAME_DEVICE")
    return d


def _disk_report(config):
    state=Path(config["workspace"])
    state_free=resources(state)["disk_free"]
    if config["schema"]==_V1:
        return {"free_bytes":state_free,"initial_disk_reserve_ok":state_free>=MIN_FREE}
    scratch=Path(config["scratch_workspace"])
    scratch_free=resources(scratch)["disk_free"]
    return {"free_bytes":state_free,"scratch_free_bytes":scratch_free,
            "state_reserve_ok":state_free>=MIN_SPLIT_STATE_FREE,
            "scratch_reserve_ok":scratch_free>=MIN_FREE,
            "initial_disk_reserve_ok":state_free>=MIN_SPLIT_STATE_FREE and scratch_free>=MIN_FREE,
            "split_volume_observed":True,"scratch_recovery_admitted":False}


def run_preflight(config, sha):
    d=load_config(config,sha)
    with ExitStack() as stack:
        reader=GoogleOAuth(d["reader_grant"], required_scopes={DRIVE_READ})
        stack.callback(reader.close)
        writer=GoogleOAuth(d["writer_grant"], required_scopes={DRIVE_FILE})
        stack.callback(writer.close)
        grant_info=probe_destination(d["drive"],reader(),writer())
        records=d["drive"]["records"]
        holders=[]
        for role in ("checkpoint","lock"):
            record=records[role]
            cas=PinnedRecordCAS(file_id=record["id"],folder_id=record["parent"],
                                title=d["titles"][role],access_token=reader)
            stack.callback(cas.close)
            holders.append(cas)
        observed=inspect_handoff(*(cas.snapshot for cas in holders),
                                checkpoint_sha=records["checkpoint"]["sha256"],
                                lock_sha=records["lock"]["sha256"])
    return {"status":"PREFLIGHT_NO_WRITES",
            "drive_metadata_admitted":grant_info["drive_metadata_admitted"],
            "legacy_pause_pair_observed":observed["status"]=="LEGACY_PAUSE_PAIR_OBSERVED",
            "legacy_writer_excluded":False,
            "master_pass":observed["master_pass"],"total":observed["total"],
            **_disk_report(d),
            "release_or_cutover_admitted":False,"production_started":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config",required=True)
    parser.add_argument("--sha256",required=True)
    args=parser.parse_args()
    try:
        result=run_preflight(args.config,args.sha256)
    except (Stop,OSError,ValueError,TypeError,KeyError) as e:
        print(json.dumps({"status":"PRODUCTION_PREFLIGHT_REFUSED_NO_WRITES",
                          "reason":e.code if isinstance(e,Stop) else type(e).__name__}))
        return 2
    print(json.dumps(result,sort_keys=True))
    return 0 if all(result[k] for k in ("drive_metadata_admitted","legacy_pause_pair_observed",
                                         "initial_disk_reserve_ok")) else 2


if __name__=="__main__":
    sys.exit(main())
