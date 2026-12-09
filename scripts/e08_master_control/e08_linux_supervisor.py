"""Private Linux supervisor for a pinned E08 offline-gate runner; not a certification."""
from argparse import ArgumentParser
from contextlib import contextmanager, closing
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import sqlite3
import stat
import subprocess
import sys
import tempfile
import time

SHA=re.compile(r"[a-f0-9]{64}")
CANDIDATE=re.compile(r"[a-f0-9]{40}")
SCOPE="E08_LINUX_OFFLINE_SUPERVISOR_NOT_GATE_CLOSURE"
RUNNER="e08_offline_gate_runner.py"
IMPORTS=("run_math_batch.py","evaluate_component_certificate.py")


def encode(x):
    return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


def digest(x):
    return hashlib.sha256(x).hexdigest()


def read_regular(path,bound=2_000_000,private=False):
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    with os.fdopen(fd,"rb") as f:
        mode=os.fstat(f.fileno())
        if not stat.S_ISREG(mode.st_mode) or not 1<=mode.st_size<=bound or (private and mode.st_mode&0o077):
            raise ValueError("unapproved file size or type")
        raw=f.read(bound+1)
        if len(raw)!=mode.st_size:
            raise ValueError("file changed while reading")
        return raw


def pin(path,wanted):
    if not SHA.fullmatch(wanted):
        raise ValueError("exact explicit SHA-256 required")
    raw=read_regular(path)
    if digest(raw)!=wanted:
        raise ValueError("pinned file changed")
    return raw


def owner_dir(path):
    if path.resolve()!=path:
        raise ValueError("directory must not redirect")
    mode=path.lstat()
    if not stat.S_ISDIR(mode.st_mode) or mode.st_uid!=os.geteuid() or mode.st_mode&0o077:
        raise ValueError("state directory must be owner-only")


@contextmanager
def lock(state):
    fd=os.open(state/"linux-supervisor.lock",os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW|os.O_NONBLOCK,0o600)
    try:
        mode=os.fstat(fd)
        if not stat.S_ISREG(mode.st_mode) or mode.st_uid!=os.geteuid() or mode.st_mode&0o077:
            raise ValueError("unapproved lock file")
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        yield fd
    finally:
        # Never explicitly unlock: the child owns the same open-file lock
        # and keeps it if this supervisor suffers SIGKILL.
        os.close(fd)


def sync_dir(path):
    fd=os.open(path,os.O_DIRECTORY|os.O_NOFOLLOW)
    try:os.fsync(fd)
    finally:os.close(fd)


def heartbeat(state,key,candidate,status,attempt=None):
    pulse={"scope":SCOPE,"config_sha256":key,"candidate":candidate,"status":status,
           "pid":os.getpid(),"epoch_ns":time.time_ns(),"attempt":attempt}
    fd,name=tempfile.mkstemp(prefix=".supervisor-heartbeat-",dir=state)
    try:
        with os.fdopen(fd,"wb") as file:
            file.write(encode(pulse));file.flush();os.fsync(file.fileno())
        os.replace(name,state/"supervisor-heartbeat.json")
        sync_dir(state)
    finally:
        if os.path.exists(name):os.unlink(name)


@contextmanager
def ledger(state):
    filename=state/"supervisor-checkpoint.sqlite"
    fd=os.open(filename,os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW|os.O_NONBLOCK,0o600)
    try:
        mode=os.fstat(fd)
        if not stat.S_ISREG(mode.st_mode) or mode.st_uid!=os.geteuid() or mode.st_mode&0o077:
            raise ValueError("unsafe supervisor ledger")
    finally:
        os.close(fd)
    with closing(sqlite3.connect(filename)) as db:
        db.execute("PRAGMA synchronous=FULL")
        db.execute("CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY, config TEXT NOT NULL,"
                   " attempt INTEGER NOT NULL, state TEXT NOT NULL, at INTEGER NOT NULL,"
                   " payload BLOB NOT NULL, sha TEXT NOT NULL, UNIQUE(config,attempt,state))")
        for verb in ("UPDATE","DELETE"):
            db.execute(f"CREATE TRIGGER IF NOT EXISTS event_{verb} BEFORE {verb} ON events "
                       " BEGIN SELECT RAISE(ABORT,'supervisor journal is append-only'); END")
        yield db


def write(db,key,n,status,payload):
    raw=encode(payload)
    with db:
        db.execute("INSERT INTO events(config,attempt,state,at,payload,sha) VALUES (?,?,?,?,?,?)",
                   (key,n,status,time.time_ns(),raw,digest(raw)))


def tip(db,key):
    result=db.execute("SELECT attempt,state,at,payload,sha FROM events WHERE config=? ORDER BY seq DESC LIMIT 1",
                      (key,)).fetchone()
    if result is None:return 0,"NEW",0,{}
    n,state,at,body,sha=result
    if digest(body)!=sha:raise ValueError("checkpoint tip hash mismatch")
    return n,state,at,json.loads(body)


def verify_receipts(state,jobs):
    dbpath=state/"offline-gate-receipts.sqlite"
    mode=dbpath.lstat()
    if not stat.S_ISREG(mode.st_mode) or mode.st_uid!=os.geteuid() or mode.st_mode&0o077:
        raise ValueError("unapproved underlying receipt ledger")
    with closing(sqlite3.connect(dbpath.as_uri()+"?mode=ro",uri=True)) as db:
        for j in jobs:
            stored=db.execute("SELECT digest,data FROM receipt WHERE fingerprint=?",(j["pin"],)).fetchone()
            if stored is None or digest(stored[1].encode())!=stored[0]:
                raise ValueError("underlying receipt missing or changed")
            match=json.loads(stored[1])
            if (match["state"],match["junit_sha256"])!=("PASS_NAMED_OBSERVATIONS",j["junit_sha256"]):
                raise ValueError("underlying receipt does not match supervisor")
            raw=read_regular(state/("junit-"+j["junit_sha256"]+".xml"),1_000_000,private=True)
            if digest(raw)!=j["junit_sha256"]:
                raise ValueError("underlying JUnit artefact changed")


def parse_result(raw,candidate,expected_jobs):
    run=json.loads(raw)
    if run["candidate_sha"]!=candidate or run["scope"]!="OFFLINE_NAMED_TESTS_ONLY_NOT_GATE_CLOSURE":
        raise ValueError("runner scope/candidate mismatch")
    jobs=run["jobs"]
    if sorted(j["name"] for j in jobs)!=sorted(expected_jobs) or not jobs:
        raise ValueError("runner jobs differ from the approved offline plan")
    if any(j["state"]!="PASS_NAMED_OBSERVATIONS" for j in jobs):
        return None
    final=[]
    for j in jobs:
        if not SHA.fullmatch(j["pin"]) or not SHA.fullmatch(j["junit_sha256"]):
            raise ValueError("invalid pinned runner receipt")
        final.append({"name":j["name"],"pin":j["pin"],"junit_sha256":j["junit_sha256"]})
    return final


def stop_group(p):
    for sig in (signal.SIGTERM,signal.SIGKILL):
        try:os.killpg(p.pid,sig)
        except ProcessLookupError:return
        try:p.wait(timeout=2)
        except subprocess.TimeoutExpired:pass
    p.wait(timeout=3)


def child(state,key,candidate,attempt,fd,argv,pulse_s,timeout_s):
    # The runner keeps the same open-file lock across supervisor death; its
    # own execution lock also rules out duplicate direct invocations.
    with tempfile.TemporaryFile(dir=state) as stdout:
        p=subprocess.Popen(argv,start_new_session=True,pass_fds=(fd,),
                           stdout=stdout,stderr=subprocess.DEVNULL)
        started=time.monotonic()
        try:
            while p.poll() is None:
                heartbeat(state,key,candidate,"RUNNING",attempt)
                remaining=timeout_s-(time.monotonic()-started)
                if remaining<=0:
                    stop_group(p)
                    return -signal.SIGTERM,b""
                try:p.wait(timeout=min(remaining,pulse_s))
                except subprocess.TimeoutExpired:continue
            if p.returncode<0:stop_group(p)
            stdout.seek(0)
            raw=stdout.read(2_000_001)
            if len(raw)>2_000_000:raise ValueError("runner summary too large")
            return p.returncode,raw
        except BaseException:
            if p.poll() is None:stop_group(p)
            raise


def supervise(a):
    own=Path(__file__).parent.resolve()
    runner=own/RUNNER
    state=a.state.absolute()
    owner_dir(state)
    files={runner:a.runner_sha256,own/IMPORTS[0]:a.batch_sha256,own/IMPORTS[1]:a.certificate_sha256}
    for path,sha in files.items():pin(path,sha)
    pinned=pin(a.plan,a.plan_sha256)
    proposal=json.loads(pinned)
    candidate=proposal["candidate"]
    expected=[j["name"] for j in proposal["jobs"]]
    if not CANDIDATE.fullmatch(candidate) or not expected or len(expected)>256 or len(set(expected))!=len(expected):
        raise ValueError("invalid exact offline plan")
    # Imports are fixed adjacent paths and their bytes were pinned above. Use
    # the exact upstream validation and dependency signature even on dry reuse.
    from e08_offline_gate_runner import environment_signature, verify_plan
    dependencies=verify_plan(a.root.resolve(),proposal)
    key=digest(encode([SCOPE,a.plan_sha256,list(files.values()),str(a.root.resolve()),
                       dependencies,environment_signature(),a.attempts,a.backoff,a.timeout,a.max_workers]))
    with lock(state) as fd, ledger(state) as db:
        n,phase,then,data=tip(db,key)
        def output(status,**kw):
            heartbeat(state,key,candidate,status,n)
            return {"scope":SCOPE,"config_sha256":key,"candidate":candidate,"state":status,
                    "attempts":n,"gate_closed":False,**kw}
        if phase=="DONE":
            verify_receipts(state,data["jobs"])
            return output("REUSED_VERIFIED_OFFLINE_RECEIPTS",jobs=len(data["jobs"])),0
        if phase in {"BLOCKED","EXHAUSTED"}:
            return output(phase,reason=data["reason"]),2
        if phase=="RUNNING":
            # The prior owner and inherited child lock are gone. Whatever
            # job receipts already committed are still reusable by the runner.
            write(db,key,n,"RETRY",{"reason":"PRIOR_OWNER_INTERRUPTED"})
            phase="RETRY";then=time.time_ns()
        while True:
            if phase=="RETRY":
                if n>=a.attempts:
                    write(db,key,n,"EXHAUSTED",{"reason":"BOUNDED_RETRY_EXHAUSTED"})
                    return output("EXHAUSTED",reason="BOUNDED_RETRY_EXHAUSTED"),2
                delay=min(3600,a.backoff*2**(n-1))
                due=then+delay*10**9
                while time.time_ns()<due:
                    heartbeat(state,key,candidate,"BACKOFF",n)
                    time.sleep(min(a.heartbeat,max(0,(due-time.time_ns())/10**9)))
            n+=1
            for path,sha in files.items():pin(path,sha)
            pin(a.plan,a.plan_sha256)
            write(db,key,n,"RUNNING",{})
            argv=[sys.executable,"-B",str(runner),"--root",str(a.root),"--state",str(state),
                  "--plan",str(a.plan),"--plan-sha256",a.plan_sha256,"--max-workers",str(a.max_workers)]
            rc,raw=child(state,key,candidate,n,fd,argv,a.heartbeat,a.timeout)
            if rc==0:
                try:
                    jobs=parse_result(raw,candidate,expected)
                    if jobs is not None:verify_receipts(state,jobs)
                except (OSError,ValueError,TypeError,KeyError,sqlite3.Error):
                    write(db,key,n,"BLOCKED",{"reason":"RUNNER_RECEIPT_INVALID"})
                    return output("BLOCKED",reason="RUNNER_RECEIPT_INVALID"),2
                if jobs is None:
                    write(db,key,n,"BLOCKED",{"reason":"SCIENTIFIC_TEST_NOT_ALL_PASSED"})
                    return output("BLOCKED",reason="SCIENTIFIC_TEST_NOT_ALL_PASSED"),2
                write(db,key,n,"DONE",{"jobs":jobs})
                return output("OFFLINE_NAMED_RUN_COMPLETE",jobs=len(jobs)),0
            if rc==75:
                # A direct runner owner may be active. A future invocation
                # is allowed to try again, but this invocation never loops.
                write(db,key,n,"RETRY",{"reason":"INNER_RUNNER_BUSY"})
                return output("BUSY_NO_DUPLICATE"),75
            if rc not in {-signal.SIGTERM,-signal.SIGKILL,-signal.SIGINT}:
                write(db,key,n,"BLOCKED",{"reason":"NONTRANSIENT_RUNNER_FAILURE","code":rc})
                return output("BLOCKED",reason="NONTRANSIENT_RUNNER_FAILURE"),2
            write(db,key,n,"RETRY",{"reason":"CONTROLLED_INTERRUPTION","code":rc})
            phase="RETRY";then=time.time_ns()


def main():
    parser=ArgumentParser(description=__doc__)
    for name in ("root","plan","state"):parser.add_argument("--"+name,type=Path,required=True)
    for name in ("plan","runner","batch","certificate"):parser.add_argument("--"+name+"-sha256",required=True)
    parser.add_argument("--attempts",type=int,choices=(1,2,3),default=3)
    parser.add_argument("--backoff",type=int,default=10)
    parser.add_argument("--heartbeat",type=int,default=5)
    parser.add_argument("--timeout",type=int,default=1800)
    parser.add_argument("--max-workers",type=int,choices=(1,2),default=1)
    a=parser.parse_args()
    if not 1<=a.heartbeat<=60 or not 1<=a.backoff<=600 or not a.heartbeat<=a.timeout<=7200:
        parser.error("unapproved timing policy")
    os.umask(0o077)
    try:
        result,rc=supervise(a)
    except BlockingIOError:
        result,rc={"scope":SCOPE,"state":"BUSY_NO_DUPLICATE","gate_closed":False},75
    except (OSError,ValueError,TypeError,KeyError,sqlite3.Error,subprocess.SubprocessError):
        result,rc={"scope":SCOPE,"state":"INVALID_OR_NOT_VERIFIED","gate_closed":False},2
    print(encode(result).decode(),flush=True)
    return rc


if __name__=="__main__":
    raise SystemExit(main())
