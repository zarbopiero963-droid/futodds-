"""Non-production crash test: kill only the matching child of a private QA copy."""
import argparse
import json
import os
from pathlib import Path
import signal
import sqlite3
import subprocess
import sys
import tempfile
import time

from run_math_batch import execution_slot, private_state

def receipts(p):
    with sqlite3.connect(p.resolve().as_uri()+"?mode=ro",uri=True) as db:
        data=db.execute("select run_key,payload from evidence order by run_key").fetchall()
    return data

def is_child(pid,root):
    for _ in range(10):
        if pid==root:return True
        if pid<=1:return False
        fields=(Path("/proc")/str(pid)/"status").read_text().splitlines()
        pid=int(next(x.split()[-1] for x in fields if x.startswith("PPid:")))
    return False

def wait_exact_child(proc,ledger,month):
    deadline=time.monotonic()+12
    while proc.poll() is None and time.monotonic()<deadline:
        for path in Path("/proc").glob("[0-9]*/cmdline"):
            try:
                env=path.read_bytes().strip(b"\0").split(b"\0")
                if not any(x.endswith(b"/e20_archive_audit.py") for x in env):continue
                if b"--pl10-month" not in env or env[env.index(b"--pl10-month")+1]!=month.encode():continue
                if b"--ledger" not in env or env[env.index(b"--ledger")+1]!=os.fsencode(ledger):continue
                ix=int(path.parent.name)
                if is_child(ix,proc.pid):return ix
            except (OSError,ValueError,StopIteration,IndexError):
                continue
        time.sleep(.04)
    raise RuntimeError("no exactly matching controlled audit subprocess")

def main():
    arg=argparse.ArgumentParser(description=__doc__)
    for k in ("state","repo","reader","manifest"):arg.add_argument("--"+k,type=Path,required=True)
    arg.add_argument("--manifest-sha",required=True)
    a=arg.parse_args();os.umask(0o077)
    state=private_state(a.state)
    # Own the normal execution slot while our explicitly isolated copy tests a crash.
    with execution_slot(state), tempfile.TemporaryDirectory(prefix="futodds-e08-faultqa-") as tmp:
        qa=Path(tmp); ledger=qa/"math.sqlite"
        seed=[row for row in receipts(state/"math.sqlite")
              if json.loads(row[1]).get("pins",{}).get("source_month")=="2025-10"]
        if len(seed)!=1:raise RuntimeError("missing exact completed October baseline")
        with sqlite3.connect(ledger) as db:
            db.execute("create table evidence(run_key text primary key,payload text not null)")
            db.executemany("insert into evidence values (?,?)",seed)
        argv=[sys.executable,"-B",str(Path(__file__).with_name("run_math_batch.py")),
              "--repo",str(a.repo),"--reader",str(a.reader),"--manifest",str(a.manifest),
              "--manifest-sha",a.manifest_sha,"--state",str(qa),"--start","2025-10","--end","2025-11","--max-new","1"]
        proc=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        killed=wait_exact_child(proc,ledger,"2025-11")
        os.kill(killed,signal.SIGKILL)
        stdout,_=proc.communicate(timeout=90)
        outcome=json.loads(stdout)
        if proc.returncode==0 or outcome["state"]!="NOT_VERIFIED" or receipts(ledger)!=seed:
            raise RuntimeError("failure changed committed evidence")
        recovered=subprocess.run(argv,check=True,capture_output=True,timeout=185,text=True)
        outcome=json.loads(recovered.stdout)
        observed=[(m["month"],m["mode"],m["discrepancy"]) for m in outcome["months"]]
        if observed!=[("2025-10","REUSED",False),("2025-11","EXECUTED",False)]:
            raise RuntimeError("wrong checkpoint recovery")
        final=receipts(ledger)
        if len(final)!=2 or seed[0] not in final:raise RuntimeError("lost or duplicated receipt")
        out={"checks":"PASS","forced_kill":"SIGKILL_MATCHED_REAL_AUDIT","retained_receipts":1,
             "final_receipts":2,"recovery_order":observed,"new_run_key":outcome["months"][1]["run_key"]}
        print(json.dumps(out,sort_keys=True))
if __name__=="__main__":
    main()
