"""Read-only, bounded QA recovery audit of a pinned full TAR + ordered delta chain."""
import argparse
import hashlib
import json
import os
import re
import stat
import tarfile
from pathlib import Path

from dr_remote_tip_qa import _checked_tip
import snapshot_delta as delta

HEX = re.compile(r"[0-9a-f]{64}")
OIDS = re.compile(r"[A-Za-z0-9_-]{1,200}")
MAX_DELTAS = 32
MAX_TOTAL = 32 * 1024**2
MAX_PLAN = 32768
MAX_TIP = 2048
TIP_SCHEMA = "FUTODDS_DR_REMOTE_TIP_V1"
TIP_SCOPE = "ISOLATED_BACKUP_QA_ONLY"


def need(ok):
    if not ok:
        raise ValueError("unverified QA restore evidence")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(value):
    return type(value) is str and HEX.fullmatch(value) and value != "0"*64


def descriptor(d):
    need(type(d) is dict and set(d) == {"object_id","sha256","size"})
    need(type(d["object_id"]) is str and OIDS.fullmatch(d["object_id"])
         and pin(d["sha256"]) and type(d["size"]) is int and 0 < d["size"] <= MAX_TOTAL)


def verify(plan, read):
    """read(fixed_name, limit) must provide the authentic bytes for caller-pinned objects.

    Plan is externally retained and trusted. Matching bytes prove reconstruction,
    not live tip freshness, ACL, supervisor readiness, permission, or a writer fence.
    """
    need(type(plan) is dict and set(plan) == {"base","deltas","tip","chain",
              "expected_tar_sha256","expected_cursor_sha256","expected_generation","worker_commit"})
    need(type(plan["deltas"]) is list and 1 <= len(plan["deltas"]) <= MAX_DELTAS)
    need(type(plan["expected_generation"]) is int and 1 <= plan["expected_generation"] <= 424)
    need(all(pin(plan[k]) for k in ("chain","expected_tar_sha256","expected_cursor_sha256")))
    need(type(plan["worker_commit"]) is str and re.fullmatch(r"[a-f0-9]{40}",plan["worker_commit"]))
    descs = [plan["base"],*plan["deltas"],plan["tip"]]
    for d in descs:
        descriptor(d)
    need(len({d["object_id"] for d in descs}) == len(descs)
         and sum(d["size"] for d in descs) <= MAX_TOTAL and plan["tip"]["size"] <= MAX_TIP)

    def get(name, d):
        raw = read(name,d["size"])
        need(type(raw) is bytes and len(raw)==d["size"] and sha(raw)==d["sha256"])
        return raw

    tip_raw = get("tip.json",plan["tip"])
    envelope = json.loads(tip_raw)
    need(type(envelope) is dict and set(envelope)=={"schema","scope","chain","tip"}
         and envelope["schema"]==TIP_SCHEMA and envelope["scope"]==TIP_SCOPE
         and envelope["chain"]==plan["chain"] and delta.canonical(envelope)==tip_raw)
    tip = _checked_tip(envelope["tip"])
    last = plan["deltas"][-1]
    need(all(tip[k]==last[k] for k in ("object_id","size"))
         and tip["artifact_sha256"]==last["sha256"]
         and tip["generation"]==plan["expected_generation"]
         and tip["cursor_sha256"]==plan["expected_cursor_sha256"])

    raw = get("base.tar",plan["base"])
    raw_pin = plan["base"]["sha256"]
    index,_ = delta.decode_snapshot(raw,raw_pin)
    first = index["sealed_staging_days"]
    need(first+len(plan["deltas"])==tip["generation"])
    need(index["deployed_commit"]==plan["worker_commit"])
    parent_cursor = None
    for i, d in enumerate(plan["deltas"],1):
        parent_cursor=index["cursor_sha256"]
        raw=delta.apply(raw,get(f"delta-{i:03}.json",d),previous_pin=raw_pin,delta_pin=d["sha256"])
        need(len(raw)<=MAX_TOTAL)
        raw_pin=sha(raw)
        index,files=delta.decode_snapshot(raw,raw_pin)
    need(tip["previous_cursor_sha256"]==parent_cursor and raw_pin==plan["expected_tar_sha256"]
         and sha(files[delta.CURSOR])==plan["expected_cursor_sha256"]
         and index["sealed_staging_days"]==plan["expected_generation"]
         and index["next_inventory_index"]==plan["expected_generation"]+13)
    return {"status":"QA_DESCRIPTOR_CHAIN_VERIFIED", "base_generation":first,
            "verified_generation":index["sealed_staging_days"],
            "next_inventory_index":index["next_inventory_index"],
            "last_sealed_source":index["last_sealed_source"], "next_source":index["next_source"],
            "tar_sha256":raw_pin, "cursor_sha256":index["cursor_sha256"],
            "safe_to_start":False, "master_written":False}


def bounded(root_fd,name,limit):
    fd=os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=root_fd)
    with os.fdopen(fd,"rb") as f:
        before=os.fstat(f.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_uid==os.geteuid()
             and not before.st_mode&0o077 and 0 < before.st_size <= limit)
        raw=f.read(limit+1)
        after=os.fstat(f.fileno())
    need(len(raw)==before.st_size==after.st_size and before.st_mtime_ns==after.st_mtime_ns
         and before.st_ctime_ns==after.st_ctime_ns)
    return raw


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private-directory",type=Path,required=True)
    parser.add_argument("--expected-plan-sha256",required=True)
    args=parser.parse_args()
    try:
        p=args.private_directory
        need(p.is_absolute() and p==p.resolve() and pin(args.expected_plan_sha256))
        fd=os.open(p,os.O_DIRECTORY|os.O_NOFOLLOW|os.O_RDONLY)
        try:
            st=os.fstat(fd)
            need(st.st_uid==os.geteuid() and not st.st_mode&0o077)
            raw=bounded(fd,"plan.json",MAX_PLAN)
            need(sha(raw)==args.expected_plan_sha256)
            plan=json.loads(raw)
            need(raw==delta.canonical(plan))
            print(json.dumps(verify(plan,lambda name,cap:bounded(fd,name,cap)),sort_keys=True))
        finally:
            os.close(fd)
    except (ValueError,TypeError,KeyError,OSError,RecursionError,tarfile.TarError):
        print('{"status":"QA_DESCRIPTOR_CHAIN_REFUSED","safe_to_start":false,"master_written":false}')
        return 2
    return 0


if __name__=="__main__":
    raise SystemExit(main())
