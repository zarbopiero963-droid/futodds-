"""Non-mutating preflight for an explicitly selected FUTODDS service host.

This command cannot certify a release, grant write access, or start a worker.
Its report is aggregate only: it never prints IDs, pins, tokens or endpoints.
"""
import argparse
import json
import platform
from pathlib import Path
import re
import shutil
import sys

import httpx

from .drive_v3_oauth import GoogleOAuth
from .state import Stop, require
from .transport import identifier

_URL = "https://www.googleapis.com/drive/v3"
_GIB = 1024**3
_ROLES = ("checkpoint", "lock", "state_db")
_SHA = re.compile(r"[0-9a-f]{64}")


def _small_json(client, url, token, params):
    with client.stream("GET", url, headers={"Authorization":"Bearer "+token()}, params=params) as r:
        if r.status_code != 200:
            return None
        raw=bytearray()
        for b in r.iter_bytes(chunk_size=8192):
            require(len(raw)+len(b)<=32768,"PREFLIGHT_RESPONSE_TOO_LARGE")
            raw.extend(b)
    result=json.loads(raw)
    require(type(result) is dict,"PREFLIGHT_RESPONSE_SCHEMA")
    return result


def _integer(raw):
    return int(raw) if type(raw) is str and re.fullmatch(r"[0-9]{1,24}",raw) else None


def drive_checks(config, token, *, transport=None):
    """Report read, object pin, narrow app grant, and free bytes independently."""
    require(type(config) is dict and type(config.get("records")) is dict
            and set(config["records"])==set(_ROLES), "PREFLIGHT_CONFIG")
    ids=set()
    bindings={}
    for role in _ROLES:
        p=config["records"][role]
        require(type(p) is dict and isinstance(p.get("sha256"),str)
                and _SHA.fullmatch(p["sha256"]) and isinstance(p.get("name"),str)
                and 0<len(p["name"])<=128, "PREFLIGHT_PINS")
        i,parent=identifier(p.get("id")),identifier(p.get("folder"))
        require(i!=parent and i not in ids, "PREFLIGHT_PINS")
        ids.add(i)
        bindings[role]=(i,parent,p)
    with httpx.Client(transport=transport, follow_redirects=False, trust_env=False, timeout=15) as c:
        checks={}
        for role,(i,parent,p) in bindings.items():
            f=_small_json(c,_URL+"/files/"+i,token,
                    {"fields":"id,name,parents,trashed,ownedByMe,isAppAuthorized,capabilities(canEdit),sha256Checksum"})
            pin=bool(f and f.get("id")==i and f.get("name")==p["name"]
                and f.get("parents")==[parent] and f.get("trashed") is False
                and f.get("ownedByMe") is True and f.get("sha256Checksum")==p["sha256"])
            cap=(f.get("capabilities") or {}) if f else {}
            checks[role]={"readable":f is not None, "matches_pin":pin,
                          "account_can_edit":cap.get("canEdit") is True,
                          "app_authorized":bool(f and f.get("isAppAuthorized") is True)}
        about=_small_json(c,_URL+"/about",token,{"fields":"storageQuota(limit,usage)"})
        q=(about.get("storageQuota") or {}) if about else {}
        limit,usage=_integer(q.get("limit")),_integer(q.get("usage"))
        free=None if limit is None or usage is None else max(0,limit-usage)
    return {"records":checks,"drive_free_bytes":free}


def local_checks(work_parent):
    p=Path(work_parent)
    require(p.is_absolute() and p.is_dir() and not p.is_symlink(),"PREFLIGHT_WORK_ROOT")
    pid1=None
    try:
        if platform.system()=="Linux":
            pid1=Path("/proc/1/comm").read_text().strip()
    except OSError:
        pass
    return {"runtime_linux":platform.system()=="Linux", "runtime_python312":sys.version_info[:2]==(3,12),
            "systemd_pid1":pid1=="systemd","free_disk_bytes":shutil.disk_usage(p).free}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--private-config",type=Path,required=True)
    opt=parser.parse_args()
    oauth=None
    try:
        config=opt.private_config
        require(not config.is_symlink() and config.is_file() and config.stat().st_size<=65536,
                "PREFLIGHT_CONFIG")
        config=json.loads(config.read_bytes())
        oauth=GoogleOAuth(config["drive_oauth_file"])
        result={**local_checks(config["work_parent"]),**drive_checks(config,oauth)}
        reasons=[]
        if not all(x["readable"] and x["matches_pin"] for x in result["records"].values()):
            reasons.append("OFFICIAL_STATE_PIN_UNCONFIRMED")
        if not all(result["records"][k]["account_can_edit"] and result["records"][k]["app_authorized"]
                   for k in ("checkpoint", "lock")):
            reasons.append("APP_WRITE_SCOPE_UNCONFIRMED")
        if result["drive_free_bytes"] is None:
            reasons.append("DRIVE_HEADROOM_UNKNOWN")
        elif result["drive_free_bytes"] < 2*_GIB:
            reasons.append("DRIVE_HEADROOM_LOW")
        if result["free_disk_bytes"] < 2*_GIB:
            reasons.append("HOST_DISK_HEADROOM_LOW")
        if not (result["runtime_linux"] and result["runtime_python312"] and result["systemd_pid1"]):
            reasons.append("RELEASE_HOST_NOT_QUALIFIED")
        result["blocking_findings"]=reasons
        result["status"]="READ_ONLY_PREFLIGHT"
        result["production_started"]=False
        print(json.dumps(result,sort_keys=True))
        return 2 if reasons else 0
    except Exception as exc:
        print(json.dumps({"status":"PREFLIGHT_FAILED","code":exc.code if isinstance(exc,Stop)
                          else type(exc).__name__,"production_started":False}))
        return 2
    finally:
        if oauth is not None:
            oauth.close()


if __name__=="__main__":
    raise SystemExit(main())
