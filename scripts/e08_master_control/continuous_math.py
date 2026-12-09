"""Portable one-host E08 queue: new batches follow immediately, then exit when drained."""
import argparse
from contextlib import contextmanager, closing
import fcntl
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import time

from run_math_batch import CANDIDATE,TREE,FILES,MONTH,anchored,execution_slot,private_state,record
IDS={"1","2","8","QR04"}

def canonical(v):
    return json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(",",":"))

def done_evidence(key,raw,digest):
    x=json.loads(raw);p=x["pins"];m=p["source_month"]
    expected={"candidate":CANDIDATE,"tree":TREE,"kernel_sha256":FILES["e20_archive_probability_kernel.py"],
              "runner_sha256":FILES["e20_archive_audit.py"],"manifest_sha256":digest,"qa_checkpoint_sha256":None,
              "source_kind":"PREMATCH_CSV_DERIVED_PL10","python":sys.version.split()[0],
              "packages":{k:importlib.metadata.version(k) for k in ("numpy","pyarrow","scipy")}}
    if {k:p.get(k) for k in expected}!=expected:
        raise ValueError("evidence pins changed")
    if not MONTH.fullmatch(m) or hashlib.sha256(canonical(p).encode()).hexdigest()!=key:
        raise ValueError("invalid run key")
    if x["source_kind"]!="PREMATCH_CSV_DERIVED_PL10" or (type(x["certified"]) not in (int,bool) or x["certified"]!=0):
        raise ValueError("incorrect scientific scope")
    if set(x["formulas"])!=IDS or not all(
            v["state"]=="VERIFIED_REAL_ARITHMETIC" and type(v["comparisons"]) is int and v["comparisons"]>0
            and v["failed"]==0 for v in x["formulas"].values()):
        raise ValueError("incomplete or discrepant formula evidence")
    return m,{"comparison_count":sum(v["comparisons"] for v in x["formulas"].values()),
              "records_in_slice":x["records_in_slice"],"score_matches":x["score_matches"],
              "peak_mib_kernel":x["peak_mib_kernel"],"seconds_kernel":x["seconds_kernel"]}

def import_approved(state,digest,sources):
    if not sources:return
    ledger=state/"math.sqlite"
    with execution_slot(state),closing(sqlite3.connect(ledger)) as target,target:
        target.execute("CREATE TABLE IF NOT EXISTS evidence(run_key TEXT PRIMARY KEY,payload TEXT NOT NULL)")
        for source in sources:
            if source.is_symlink() or not source.is_file() or source.stat().st_mode&0o077:
                raise ValueError("unapproved source ledger")
            with closing(sqlite3.connect(source.resolve().as_uri()+"?mode=ro",uri=True)) as src:
                for key,body in src.execute("select run_key,payload from evidence"):
                    done_evidence(key,body,digest)
                    seen=target.execute("select payload from evidence where run_key=?",(key,)).fetchone()
                    if seen and seen[0]!=body:
                        # Two independently produced matching logical receipts can have different runtimes,
                        # but they may not disagree about conclusions or counts.
                        def core(text):return json.loads(text)["formulas"]
                        if core(seen[0])!=core(body):raise ValueError("conflicting scientific receipts")
                    if not seen:target.execute("insert into evidence values (?,?)",(key,body))

@contextmanager
def supervisor_slot(state):
    fd=os.open(state/"master-control-pr43-supervisor.lock",os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,"w") as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        yield

def month_list(file):
    d=json.loads(file.read_bytes())
    months=set()
    for part in d["source_parts"]:
        m=re.fullmatch(r"feature_store_(\d{4}-\d{2})_part\d+\.parquet",part["name"])
        if not m or not MONTH.fullmatch(m[1]):raise ValueError("invalid authorised month")
        months.add(m[1])
    if not months or len(months)>72:raise ValueError("invalid period count")
    return sorted(months)

def main():
    a=argparse.ArgumentParser(description=__doc__)
    for x in ("repo","reader","manifest","state"):a.add_argument("--"+x,type=Path,required=True)
    a.add_argument("--manifest-sha",required=True)
    a.add_argument("--import-ledger",type=Path,action="append",default=[])
    args=a.parse_args();os.umask(0o077)
    state=private_state(args.state);manifest=anchored(args.manifest,args.manifest_sha)
    months=month_list(manifest)
    ledger=state/"math.sqlite"
    if ledger.exists() and (ledger.is_symlink() or ledger.stat().st_mode&0o077):
        raise ValueError("non-private ledger")
    def say(result):
        p={"pr":43,"scope":"ARCHIVED_REAL_ARITHMETIC_ONLY","pid":os.getpid(),"at_epoch":int(time.time()),**result}
        print(canonical(p),flush=True)
        fd=os.open(state/"queue-events.jsonl",os.O_WRONLY|os.O_CREAT|os.O_APPEND|os.O_NOFOLLOW,0o600)
        with os.fdopen(fd,"a") as out:
            out.write(canonical(p)+"\n");out.flush();os.fsync(out.fileno())
    try:
        with supervisor_slot(state):
            import_approved(state,args.manifest_sha,args.import_ledger)
            done,blocked={},{}
            if ledger.exists():
                with closing(sqlite3.connect(ledger.resolve().as_uri()+"?mode=ro",uri=True)) as db:
                    for k,v in db.execute("select * from evidence"):
                        try:
                            period,metrics=done_evidence(k,v,args.manifest_sha)
                            done[period]=metrics
                        except (ValueError, KeyError, TypeError):continue # no reuse of other scientific scope
            qpath=state/"queue-quarantine.json"
            if qpath.is_file() and not qpath.is_symlink():
                q=json.loads(qpath.read_text())
                if q.get("candidate")==CANDIDATE and q.get("manifest")==args.manifest_sha:blocked=q["periods"]
            say({"state":"QUEUE_STARTED","available_periods":len(months),"restored_periods":len(done),"available_operators":len(IDS)})
            base=[sys.executable,"-B",str(Path(__file__).with_name("run_math_batch.py")),"--repo",str(args.repo),
                  "--reader",str(args.reader),"--manifest",str(manifest),"--manifest-sha",args.manifest_sha,"--state",str(state)]
            for month in months:
                if month in done or month in blocked:continue
                start=time.monotonic()
                say({"state":"BATCH_STARTED","month":month,"verified_periods":len(done)})
                run=subprocess.run(base+["--start",month,"--end",month],text=True,capture_output=True,check=False)
                if run.returncode==75:
                    say({"state":"BUSY_NO_DUPLICATE","month":month})
                    return 75
                if run.returncode!=0:
                    blocked[month]={"state":"NOT_VERIFIED","reason":"see_private_month_receipt"}
                    # Preserve a sealed-by-owner quarantine summary; independent months still run.
                    one={"candidate":CANDIDATE,"manifest":args.manifest_sha,"periods":blocked}
                    qtmp=state/".queue-quarantine.tmp"
                    fd=os.open(qtmp,os.O_WRONLY|os.O_CREAT|os.O_TRUNC|os.O_NOFOLLOW,0o600)
                    with os.fdopen(fd,"w") as f:
                        f.write(canonical(one));f.flush();os.fsync(f.fileno())
                    os.replace(qtmp,qpath)
                    say({"state":"BATCH_QUARANTINED","month":month})
                    continue
                r=json.loads(run.stdout); result=r["months"][0]
                with closing(sqlite3.connect(ledger.resolve().as_uri()+"?mode=ro",uri=True)) as db:
                    (raw,)=db.execute("select payload from evidence where run_key=?",(result["run_key"],)).fetchone()
                p,metrics=done_evidence(result["run_key"],raw,args.manifest_sha)
                if p!=month:raise ValueError("receipt assigned to another month")
                done[p]=metrics
                say({"state":"BATCH_VERIFIED","month":month,"mode":result["mode"],"elapsed_seconds":round(time.monotonic()-start,3),
                     "verified_periods":len(done),"available_periods":len(months),"operator_ids":sorted(IDS),**metrics})
            say({"state":"QUEUE_DRAINED","verified_periods":len(done),"available_periods":len(months),
                 "quarantined_periods":sorted(blocked),"comparison_count":sum(x["comparison_count"] for x in done.values())})
            return 0 if not blocked else 2
    except BlockingIOError:
        print(canonical({"pr":43,"state":"BUSY_NO_DUPLICATE"}))
        return 75

if __name__=="__main__":
    raise SystemExit(main())
