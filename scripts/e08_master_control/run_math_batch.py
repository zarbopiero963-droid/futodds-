"""One owner-only E08 CPU slot; uses the independently pinned arithmetic harness.

Exit 75 means another local executor owns the slot. This is not a distributed
lock; do not activate a second execution host. Output is arithmetic evidence,
not prediction, real-world forecast certification or a merge authorization.
"""
import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import time

FILES={
 "e20_pl10_batch.py":"cf82ec2b5bed279e12543c41ce60cb6ea737e90c74cf9336dba2e9feb96ad56a",
 "e20_archive_audit.py":"ed46a5f3c04929ef30aeb762a58c564d81860f99537369cfc53ab10a5caea856",
 "e20_archive_probability_kernel.py":"7d361d16c3df3692fe709563c721fbfdabe44e24d2f281e2a105bab81807f2e8",
}
CANDIDATE="1bf69fc3cc6ac306c6d7e86df875cb4d6bdde18a"
TREE="798dfbd75cbbd79d5fe9dac02d6e0d313e8e78aa"
MONTH=re.compile(r"\d{4}-(0[1-9]|1[0-2])")
HASH=re.compile(r"[a-f0-9]{64}")

def anchored(path,pin):
    if not HASH.fullmatch(pin) or path.is_symlink() or not path.is_file():
        raise ValueError("invalid pinned input")
    with path.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=pin:
            raise ValueError("pinned input changed")
    return path.resolve()

def private_state(path):
    if path.is_symlink() or not path.is_dir() or stat.S_IMODE(path.stat().st_mode)&0o077:
        raise ValueError("existing owner-only state required")
    if hasattr(os,"getuid") and path.stat().st_uid!=os.getuid():
        raise ValueError("state owner changed")
    return path.resolve()

@contextmanager
def execution_slot(state):
    fd=os.open(state/"master-control-pr43.lock",os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,"r+") as lock:
        if not stat.S_ISREG(os.fstat(lock.fileno()).st_mode) or stat.S_IMODE(os.fstat(lock.fileno()).st_mode)&0o077:
            raise ValueError("owner-only lock required")
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        yield

def record(state,payload):
    fd,path=tempfile.mkstemp(prefix=".e08-",dir=state)
    try:
        with os.fdopen(fd,"w") as f:
            json.dump(payload,f,sort_keys=True)
            f.flush();os.fsync(f.fileno())
        os.replace(path,state/"last-math-run.json")
        d=os.open(state,os.O_DIRECTORY)
        try:os.fsync(d)
        finally:os.close(d)
    finally:
        if os.path.exists(path):os.unlink(path)

def run(args):
    if not (MONTH.fullmatch(args.start) and MONTH.fullmatch(args.end) and args.start<=args.end and 1<=args.max_new<=2):
        raise ValueError("invalid bounded month range")
    state=private_state(args.state)
    proof_paths={k:anchored(args.reader/k,v) for k,v in FILES.items()}
    manifest=anchored(args.manifest,args.manifest_sha)
    tree=subprocess.check_output(["git","-C",str(args.repo),"rev-parse","--verify",CANDIDATE+"^{tree}"],text=True,timeout=10).strip()
    if tree!=TREE:raise ValueError("scientific runtime tree mismatch")
    ledger=state/"math.sqlite"
    if ledger.exists() and (ledger.is_symlink() or not ledger.is_file() or stat.S_IMODE(ledger.stat().st_mode)&0o077):
        raise ValueError("unqualified ledger")
    with execution_slot(state):
        meta={"pr":43,"scope":"ARCHIVED_REAL_ARITHMETIC_ONLY","candidate":CANDIDATE,"tree":TREE,
              "from":args.start,"through":args.end,"started_utc_epoch":int(time.time())}
        record(state,{**meta,"state":"RUNNING"})
        env={**os.environ,"OPENBLAS_NUM_THREADS":"1","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1"}
        argv=[sys.executable,"-B",str(proof_paths["e20_pl10_batch.py"]),
            "--audit",str(proof_paths["e20_archive_audit.py"]),"--repo",str(args.repo.resolve()),
            "--candidate",CANDIDATE,"--tree",TREE,"--ledger",str(ledger),
            "--pl10-manifest",args.manifest_sha,str(manifest),"--from-month",args.start,
            "--through-month",args.end,"--max-new",str(args.max_new),"--budget-seconds","170","--month-timeout-seconds","75"]
        try:
            # Preserve the ledger's atomic receipts even if the bounded parent is interrupted.
            proc=subprocess.run(argv,env=env,capture_output=True,text=True,timeout=185,check=False)
        except subprocess.TimeoutExpired:
            record(state,{**meta,"state":"TIMEOUT"})
            return 2
        try:
            records=[json.loads(line) for line in proc.stdout.splitlines()]
            if any(not isinstance(row,dict) or not MONTH.fullmatch(row.get("month",""))
                   or not args.start<=row["month"]<=args.end for row in records):
                raise ValueError("unexpected child result")
            if len({r["month"] for r in records})!=len(records):
                raise ValueError("duplicate activity receipt")
        except (ValueError,TypeError):
            records=[]
        success=proc.returncode==0 and bool(records) and all(
            r.get("mode") in {"EXECUTED","REUSED"} and r.get("discrepancy") is False
            and HASH.fullmatch(r.get("run_key","")) for r in records)
        result={**meta,"state":"VERIFIED_ARITHMETIC_BATCH" if success else "NOT_VERIFIED",
                "completed_utc_epoch":int(time.time()),"months":records}
        record(state,result)
        print(json.dumps(result,sort_keys=True))
        return 0 if success else 2

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("repo","reader","manifest","state"):
        parser.add_argument("--"+name,type=Path,required=True)
    for name in ("manifest-sha","start","end"):
        parser.add_argument("--"+name,required=True)
    parser.add_argument("--max-new",type=int,default=1)
    args=parser.parse_args()
    os.umask(0o077)
    try:return run(args)
    except BlockingIOError:
        print(json.dumps({"pr":43,"state":"BUSY_NO_WORK"}))
        return 75
    except (ValueError,OSError,subprocess.SubprocessError) as exc:
        # Keep local locations/command outputs out of public evidence.
        print(json.dumps({"pr":43,"state":"NOT_VERIFIED","reason":type(exc).__name__}))
        return 2

if __name__=="__main__":
    raise SystemExit(main())
