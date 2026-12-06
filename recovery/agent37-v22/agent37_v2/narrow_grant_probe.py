"""Read-only qualification of separately provisioned Drive reader and writer.

This does not change file grants, test an actual mutation, or attest OAuth
project audience, recovery, release status or production readiness.
"""
import argparse
import json
from pathlib import Path
import re

import httpx

from .drive_v3_oauth import GoogleOAuth
from .state import Stop, require

DRIVE_FILE = "https://www.googleapis.com/auth/drive.file"
DRIVE_READ = "https://www.googleapis.com/auth/drive.readonly"
_BASE = "https://www.googleapis.com/drive/v3/files/"
_ID = re.compile(r"[A-Za-z0-9_-]{1,256}")
_SHA = re.compile(r"[a-f0-9]{64}")


def _records(config):
    require(type(config) is dict and set(config) == {"checkpoint","lock","historic_snapshot"},
            "GRANT_RECORDS")
    ids=set()
    for p in config.values():
        require(type(p) is dict and set(p)=={"id","parent","sha256"}
                and type(p["id"]) is str and _ID.fullmatch(p["id"])
                and type(p["parent"]) is str and _ID.fullmatch(p["parent"])
                and p["id"]!=p["parent"] and p["id"] not in ids
                and type(p["sha256"]) is str and _SHA.fullmatch(p["sha256"]), "GRANT_PIN")
        ids.add(p["id"])
    return config


def _get(client, token, pin):
    with client.stream("GET",_BASE+pin["id"],params={
        "fields":"id,parents,trashed,ownedByMe,isAppAuthorized,sha256Checksum,capabilities(canEdit)"
    },headers={"Authorization":"Bearer "+token}) as response:
        if response.status_code != 200:
            return response.status_code,None
        raw=bytearray()
        for b in response.iter_bytes(8192):
            require(len(raw)+len(b)<=32768,"GRANT_RESPONSE_LIMIT")
            raw.extend(b)
    value=json.loads(raw)
    require(type(value) is dict,"GRANT_RESPONSE")
    return 200,value


def _pin(value, p):
    return (bool(value) and value.get("id")==p["id"] and value.get("parents")==[p["parent"]]
            and value.get("sha256Checksum")==p["sha256"] and value.get("trashed") is False
            and value.get("ownedByMe") is True)


def compare_views(records, reader_token, writer_token, *, transport=None):
    records=_records(records)
    require(type(reader_token) is str and type(writer_token) is str and bool(reader_token)
            and bool(writer_token) and reader_token!=writer_token,"GRANT_SEPARATE_TOKENS")
    with httpx.Client(transport=transport,follow_redirects=False,trust_env=False,timeout=15) as c:
        reads={}; writes={}
        for role, p in records.items():
            _,r=_get(c,reader_token,p)
            reads[role]=_pin(r,p)
            code,w=_get(c,writer_token,p)
            if role=="historic_snapshot":
                writes[role]=code==404
            else:
                writes[role]=bool(_pin(w,p) and w.get("isAppAuthorized") is True
                                  and type(w.get("capabilities")) is dict
                                  and w["capabilities"].get("canEdit") is True)
    ready=all(reads.values()) and all(writes.values())
    return {"status":"PREFLIGHT_METADATA_ONLY","reader_pins_match":reads,
            "writer_metadata_attested":{k:writes[k] for k in ("checkpoint","lock")},
            "historic_snapshot_hidden_to_writer":writes["historic_snapshot"],
            "narrow_metadata_preflight":ready,"write_test_executed":False,
            "production_started":False}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--private-config",required=True,type=Path)
    opt=parser.parse_args()
    reader=writer=None
    try:
        p=opt.private_config
        require(not p.is_symlink() and p.is_file() and 0<p.stat().st_size<=65536,"GRANT_CONFIG")
        config=json.loads(p.read_bytes())
        require(type(config) is dict and set(config)=={"records","reader_grant","writer_grant"},
                "GRANT_CONFIG")
        _records(config["records"])
        reader=GoogleOAuth(config["reader_grant"],required_scopes={DRIVE_READ})
        writer=GoogleOAuth(config["writer_grant"],required_scopes={DRIVE_FILE})
        result=compare_views(config["records"],reader(),writer())
        print(json.dumps(result,sort_keys=True))
        return 0 if result["narrow_metadata_preflight"] else 2
    except Exception as exc:
        print(json.dumps({"status":"GRANT_PREFLIGHT_REFUSED","code":exc.code if isinstance(exc,Stop)
                          else type(exc).__name__,"production_started":False}))
        return 2
    finally:
        for obj in (reader,writer):
            if obj is not None:
                obj.close()


if __name__=="__main__":
    raise SystemExit(main())
