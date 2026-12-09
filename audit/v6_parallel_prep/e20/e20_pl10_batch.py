"""Local sequential bootstrap over the pinned PL-10 source-month inventory."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time

MONTH=re.compile(r"\d{4}-(?:0[1-9]|1[0-2])")
PART=re.compile(r"feature_store_(\d{4}-(?:0[1-9]|1[0-2]))_part\d{3}\.parquet")
HEX=re.compile(r"[a-f0-9]{64}")


def approved_months(path,pin):
    if (not HEX.fullmatch(pin) or path.is_symlink() or not path.is_file()
            or path.stat().st_size>512*1024):
        raise ValueError("invalid bounded PL-10 manifest")
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=pin:
        raise ValueError("PL-10 manifest digest mismatch")
    d=json.loads(raw)
    if (d.get("schema")!="FUTODDS_PL10_REBUILD_PLAN/v1" or d.get("source")!="authorized PL-9 FEATURE_STORE"
            or d.get("mode")!="APPLY" or d.get("verdict")!="PASS" or d.get("uses_futodds_api") is not False
            or d.get("writes_official_master") is not False):
        raise ValueError("not a supported authorized rebuild")
    parts=d.get("source_parts")
    if not isinstance(parts,list) or not 1<=len(parts)<=256:
        raise ValueError("unsupported source partition count")
    days=set(); names=set(); count=0
    for part in parts:
        name=part["name"]; rows=part["rows"]
        m=PART.fullmatch(name)
        if not m or name in names or type(rows) is not int or rows<=0:
            raise ValueError("invalid or duplicate source partition")
        names.add(name);days.add(m.group(1)); count+=rows
    if count!=d.get("source_rows") or len(days)>120:
        raise ValueError("source-coverage tally mismatch")
    return sorted(days)


def isolated_child(argv, *, capture_output, timeout, check):
    # The worker may spawn the formula subprocess. A single-process kill
    # would leave that CPU worker alive after the scheduler releases its lock.
    with subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                          start_new_session=True) as proc:
        try:
            stdout,stderr=proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            try: os.killpg(proc.pid,signal.SIGKILL)
            except ProcessLookupError: pass
            proc.communicate()
            raise
        return subprocess.CompletedProcess(argv,proc.returncode,stdout,stderr)


def bounded_batch(argv, months, max_new, budget_s, timeout_s, *,
                  call=isolated_child, clock=time.monotonic):
    deadline=clock()+budget_s
    new=0
    for month in months:
        if new>=max_new or deadline-clock()<timeout_s:
            break
        t=clock()
        try:
            result=call([*argv,"--pl10-month",month],capture_output=True,timeout=timeout_s,check=False)
            lines=result.stdout.splitlines()
            if len(lines)!=1 or len(lines[0])>64*1024:
                raise ValueError("unexpected child response")
            report=json.loads(lines[0])
            mode=report.get("mode")
            if mode not in {"EXECUTED","REUSED"} or report.get("day")!=month:
                yield {"month":month,"mode":"NOT_VERIFIED"}
                return
            pins=report["result"]["pins"]
            if pins.get("source_month")!=month or pins.get("source_kind")!="PREMATCH_CSV_DERIVED_PL10":
                raise ValueError("wrong child source/month")
            if report["result"]["source_kind"]!="PREMATCH_CSV_DERIVED_PL10":
                raise ValueError("wrong child result source")
            bad=any(x["state"]=="DISCREPANCY" for x in report["result"]["formulas"].values())
            if (result.returncode!=0)!=bad:
                raise ValueError("unexpected child return code")
            new+=mode=="EXECUTED"
            yield {"month":month,"mode":mode,"run_key":report["run_key"],"discrepancy":bad,
                   "elapsed_seconds":round(clock()-t,3)}
        except subprocess.TimeoutExpired:
            yield {"month":month,"mode":"TIMEOUT"}
            return
        except (OSError,ValueError,TypeError,KeyError):
            yield {"month":month,"mode":"NOT_VERIFIED"}
            return


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--audit",type=Path,required=True,help="trusted local e20_archive_audit.py")
    p.add_argument("--repo",type=Path,required=True)
    p.add_argument("--candidate",required=True)
    p.add_argument("--tree",required=True)
    p.add_argument("--ledger",type=Path,required=True)
    p.add_argument("--pl10-manifest",nargs=2,required=True,metavar=("SHA256","FILE"))
    p.add_argument("--from-month")
    p.add_argument("--through-month")
    p.add_argument("--max-new",type=int,default=2)
    p.add_argument("--budget-seconds",type=int,default=240)
    p.add_argument("--month-timeout-seconds",type=int,default=110)
    a=p.parse_args()
    if not (1<=a.max_new<=16 and 1<=a.month_timeout_seconds<=a.budget_seconds<=3600):
        p.error("invalid bounded invocation budget")
    for value in (a.from_month,a.through_month):
        if value is not None and not MONTH.fullmatch(value):
            p.error("month must be YYYY-MM")
    if not a.audit.is_file() or a.audit.is_symlink():
        p.error("a regular audit CLI is required")
    if not a.ledger.parent.is_dir() or a.ledger.parent.stat().st_mode&0o077:
        p.error("ledger directory must be owner-only")
    pin,manifest=a.pl10_manifest
    months=approved_months(Path(manifest),pin)
    months=[m for m in months if (a.from_month is None or m>=a.from_month)
           and (a.through_month is None or m<=a.through_month)]
    if not months:
        p.error("no approved month in requested range")
    os.umask(0o077)
    lock=a.ledger.parent/".pl10-batch.lock"
    with os.fdopen(os.open(lock,os.O_CREAT|os.O_NOFOLLOW|os.O_RDWR,0o600),"r+") as lock_file:
        try:
            fcntl.flock(lock_file,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            print(json.dumps({"mode":"BUSY"},sort_keys=True))
            return 2
        argv=[sys.executable,"-B",str(a.audit),"--repo",str(a.repo),"--candidate",a.candidate,
              "--tree",a.tree,"--ledger",str(a.ledger),"--pl10-manifest",pin,manifest]
        failed=False
        for row in bounded_batch(argv,months,a.max_new,a.budget_seconds,a.month_timeout_seconds):
            print(json.dumps(row,sort_keys=True),flush=True)
            failed |= row["mode"] not in {"EXECUTED","REUSED"} or row.get("discrepancy",False)
        return int(failed)
if __name__=="__main__":
    raise SystemExit(main())
