"""Drain a reviewed, exact-candidate queue of independent offline pytest jobs."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
from importlib.metadata import PackageNotFoundError, version
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tempfile
from time import perf_counter
import xml.etree.ElementTree as ET

from run_math_batch import execution_slot, private_state
from evaluate_component_certificate import canonical

SEL=re.compile(r"tests/(?:[A-Za-z0-9_]+/)*[A-Za-z0-9_]+\.py(?:::[A-Za-z0-9_]+)?")
NAME=re.compile(r"[A-Za-z0-9_]{1,48}")

def read_pin(path,want):
    content=path.read_bytes()
    if sha256(content).hexdigest()!=want:
        raise ValueError("reviewed manifest changed")
    return json.loads(content)

def open_path(root,relative):
    if (not isinstance(relative,str) or not re.fullmatch(r"[A-Za-z0-9_./-]+",relative)
            or relative.startswith("/") or ".." in relative.split("/")):
        raise ValueError("unapproved file path")
    path=root/relative
    if not path.is_file() or path.resolve()!=path:
        raise ValueError("missing or redirected file")
    return path

def verify_plan(root,plan):
    candidate=plan["candidate"]
    if not re.fullmatch(r"[a-f0-9]{40}",candidate) or not int(candidate,16):
        raise ValueError("valid exact candidate required")
    inputs=plan["input_sha256"]
    if not inputs or not {"pyproject.toml","requirements.lock"}<=inputs.keys():
        raise ValueError("insufficient dependency pins")
    for p,want in inputs.items():
        if sha256(open_path(root,p).read_bytes()).hexdigest()!=want:
            raise ValueError("dependency changed: "+p)
    actual={p.relative_to(root).as_posix() for p in (root/"src/futodds").rglob("*")
            if p.is_file() and "__pycache__" not in p.parts}
    if not actual or not actual<=inputs.keys():
        raise ValueError("runtime sources not fully pinned")
    test_inputs={p.relative_to(root).as_posix() for p in (root/"tests").rglob("conftest.py")}
    test_inputs.update(p.relative_to(root).as_posix() for p in (root/"tests").rglob("__init__.py"))
    if not test_inputs<=inputs.keys(): raise ValueError("pytest initialization not pinned")
    names=set()
    selectors=set()
    for j in plan["jobs"]:
        if (not NAME.fullmatch(j["name"]) or j["name"] in names or not j["selectors"]
                or len(j["selectors"])!=len(set(j["selectors"]))):
            raise ValueError("invalid or duplicate job")
        for selector in j["selectors"]:
            if (not SEL.fullmatch(selector) or selector in selectors
                    or selector.split("::")[0] not in inputs):
                raise ValueError("unapproved or duplicate test selector")
            selectors.add(selector)
        names.add(j["name"])
    return sha256(canonical(inputs)).hexdigest()

def worker_cap(requested):
    cpu=len(os.sched_getaffinity(0)) if hasattr(os,"sched_getaffinity") else (os.cpu_count() or 1)
    try:
        cap=int(Path("/sys/fs/cgroup/memory.max").read_text())
        used=int(Path("/sys/fs/cgroup/memory.current").read_text())
        memory=cap-used
    except (OSError,ValueError):
        return 1
    return max(1,min(requested,cpu,memory//(512*1024**2)))

def archive_junit(state,data):
    pin=sha256(data).hexdigest()
    dest=state/("junit-"+pin+".xml")
    fd,temporary=tempfile.mkstemp(prefix=".junit-",dir=state)
    try:
        with os.fdopen(fd,"wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        try:os.link(temporary,dest)
        except FileExistsError:pass
        if dest.is_symlink() or dest.stat().st_mode&0o077 or sha256(dest.read_bytes()).hexdigest()!=pin:
            raise ValueError("JUnit artefact changed")
        fd=os.open(state,os.O_DIRECTORY)
        try:os.fsync(fd)
        finally:os.close(fd)
    finally:os.unlink(temporary)
    return pin

def run_one(job,root,state,key):
    started=perf_counter()
    with tempfile.TemporaryDirectory(prefix=job["name"]+"-",dir=state) as d:
        artifact=Path(d)/"result.xml"
        environment={**os.environ,"PYTHONDONTWRITEBYTECODE":"1","OPENBLAS_NUM_THREADS":"1",
                     "OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","PYTHONPATH":str(root/"src")}
        try:
            ret=subprocess.run([sys.executable,"-B","-m","pytest","-q","-m","not real_data and not full",
                                "--basetemp="+str(Path(d)/"pytest-tmp"),"--junitxml="+str(artifact),
                                *job["selectors"]],env=environment,cwd=root,
                              stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=240)
        except subprocess.TimeoutExpired:
            return {"name":job["name"],"state":"BLOCKED_TIMEOUT","pin":key}
        if not artifact.is_file():return {"name":job["name"],"state":"ERROR_NO_JUNIT","pin":key,"exit":ret.returncode}
        raw=artifact.read_bytes()
        if len(raw)>1_000_000 or b"<!DOCTYPE" in raw or b"<!ENTITY" in raw:
            raise ValueError("unapproved JUnit output")
        suites=list(ET.fromstring(raw).iter("testsuite"))
        counts={k:sum(int(s.attrib.get(k,0)) for s in suites) for k in ("tests","failures","errors","skipped")}
        ok=ret.returncode==0 and counts["tests"] and not any(counts[k] for k in ("failures","errors","skipped"))
        return {"name":job["name"],"state":"PASS_NAMED_OBSERVATIONS" if ok else "NOT_ALL_PASSED",
                "pin":key,"tests":counts,"junit_sha256":archive_junit(state,raw),
                "seconds":round(perf_counter()-started,3),"exit":ret.returncode}

def environment_signature():
    packages={}
    for name in ("numpy","scipy","pytest","hypothesis","pyarrow"):
        try:packages[name]=version(name)
        except PackageNotFoundError:packages[name]=None
    return {"python":list(sys.version_info[:3]),"packages":packages,
            "runner_sha256":sha256(Path(__file__).read_bytes()).hexdigest()}


def run(root,state,plan,max_workers):
    fingerprint=verify_plan(root,plan)
    cap=worker_cap(max_workers)
    deps=environment_signature()
    with execution_slot(state):
        dbpath=state/"offline-gate-receipts.sqlite"
        if dbpath.is_symlink():raise ValueError("unsafe ledger")
        fd=os.open(dbpath,os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
        try:
            if os.fstat(fd).st_mode&0o077:raise ValueError("ledger must be private")
        finally:os.close(fd)
        db=sqlite3.connect(dbpath)
        db.execute("PRAGMA synchronous=FULL")
        db.execute("CREATE TABLE IF NOT EXISTS receipt (fingerprint TEXT PRIMARY KEY, digest TEXT, data TEXT)")
        pending=[]
        history=[]
        for j in plan["jobs"]:
            key=sha256(canonical([plan["candidate"],fingerprint,j,deps])).hexdigest()
            row=db.execute("SELECT digest,data FROM receipt WHERE fingerprint=?",(key,)).fetchone()
            if row:
                if sha256(row[1].encode()).hexdigest()!=row[0]:raise ValueError("checkpoint altered")
                previous=json.loads(row[1])
                evidence=state/("junit-"+previous["junit_sha256"]+".xml")
                if not evidence.is_file() or evidence.is_symlink() or sha256(evidence.read_bytes()).hexdigest()!=previous["junit_sha256"]:
                    raise ValueError("checkpoint JUnit artefact changed or missing")
                history.append({**previous,"mode":"REUSED"})
            else:pending.append((j,key))
        with ThreadPoolExecutor(max_workers=cap) as pool:
            jobs={pool.submit(run_one,j,root,state,key):(j,key) for j,key in pending}
            for f in as_completed(jobs):
                j,key=jobs[f]
                result=f.result()
                payload=canonical(result)
                if result["state"]=="PASS_NAMED_OBSERVATIONS":
                    with db:
                        db.execute("INSERT INTO receipt VALUES (?,?,?)",(key,sha256(payload).hexdigest(),payload.decode()))
                history.append({**result,"mode":"EXECUTED"})
        db.close()
    return {"candidate_sha":plan["candidate"],"dependency_inputs_sha256":fingerprint,
            "workers":cap,"runtime":deps,"jobs":sorted(history,key=lambda r:r["name"]),
            "scope":"OFFLINE_NAMED_TESTS_ONLY_NOT_GATE_CLOSURE"}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,required=True)
    parser.add_argument("--state",type=Path,required=True)
    parser.add_argument("--plan",type=Path,required=True)
    parser.add_argument("--plan-sha256",required=True)
    parser.add_argument("--max-workers",type=int,choices=(1,2),default=2)
    a=parser.parse_args()
    print(json.dumps(run(a.root.resolve(),private_state(a.state),read_pin(a.plan,a.plan_sha256),a.max_workers),sort_keys=True))
    return 0
if __name__=="__main__":
    try:raise SystemExit(main())
    except BlockingIOError:
        print('{"state":"BUSY_NO_DUPLICATE"}')
        raise SystemExit(75)
