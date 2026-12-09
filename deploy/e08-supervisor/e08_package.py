"""Stage or explicitly run the reviewed E08 offline QA supervisor. No installer autostart."""
from argparse import ArgumentParser
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

SCOPE="E08_PORTABLE_LINUX_PACKAGE_OFFLINE_ONLY"
MODULES=("e08_linux_supervisor.py","e08_offline_gate_runner.py",
         "run_math_batch.py","evaluate_component_certificate.py")
HEX=re.compile(r"[0-9a-f]{64}")
GIT_SHA=re.compile(r"[0-9a-f]{40}")
UNIT_PATH=re.compile(r"/[A-Za-z0-9._/-]+")
CAP=2_000_000


def fail(reason):
    raise ValueError(reason)


def json_bytes(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()+b"\n"


def read(path,*,private=False):
    fd=os.open(path,os.O_NOFOLLOW|os.O_NONBLOCK|os.O_RDONLY)
    with os.fdopen(fd,"rb") as f:
        st=os.fstat(f.fileno())
        if not stat.S_ISREG(st.st_mode) or not 1<=st.st_size<=CAP:
            fail("Invalid bounded regular file")
        if private and (st.st_uid!=os.geteuid() or st.st_mode&0o077):
            fail("Owner-only file required")
        data=f.read(CAP+1)
        if len(data)!=st.st_size:
            fail("Unexpected input length")
    return data


def pinned(path,want,*,private=False):
    if not isinstance(want,str) or not HEX.fullmatch(want):
        fail("Explicit SHA-256 required")
    raw=read(path,private=private)
    if hashlib.sha256(raw).hexdigest()!=want:
        fail("Pinned bytes do not match")
    return raw


def exact_dir(path,*,private=False):
    if not path.is_absolute() or path!=path.resolve():
        fail("Absolute nonredirected directory required")
    st=path.lstat()
    if not stat.S_ISDIR(st.st_mode) or (private and (st.st_uid!=os.geteuid() or st.st_mode&0o077)):
        fail("Owner-only state directory required")
    return path


def put(path,data,mode):
    fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_WRONLY,mode)
    with os.fdopen(fd,"wb") as f:
        f.write(data);f.flush();os.fsync(f.fileno())


def fsync_dir(path):
    fd=os.open(path,os.O_DIRECTORY|os.O_NOFOLLOW)
    try:os.fsync(fd)
    finally:os.close(fd)


def inputs_match(checkout,plan):
    # Reject redirected runtime paths and verify the actual reviewed source
    # bytes; the exact runner repeats its own complete selector checks.
    for rel,want in plan["input_sha256"].items():
        if not isinstance(rel,str) or not rel or not HEX.fullmatch(want):
            fail("Invalid reviewed dependency pin")
        candidate=Path(rel)
        if candidate.is_absolute() or ".." in candidate.parts or "." in candidate.parts:
            fail("Invalid reviewed dependency path")
        item=checkout/candidate
        fd=os.open(item,os.O_NOFOLLOW|os.O_NONBLOCK|os.O_RDONLY)
        with os.fdopen(fd,"rb") as f:
            if (item.resolve()!=item or not stat.S_ISREG(os.fstat(f.fileno()).st_mode) or
                    hashlib.file_digest(f,"sha256").hexdigest()!=want):
                fail("Reviewed checkout dependency changed")


def preflight(a):
    if sys.platform!="linux" or os.geteuid()==0:
        fail("Non-root Linux packaging and launch required")
    checkout=exact_dir(a.checkout)
    prefix=a.prefix
    exact_dir(prefix.parent)
    if (prefix.exists() or prefix.is_symlink() or not UNIT_PATH.fullmatch(str(prefix))
            or prefix!=prefix.resolve()):
        fail("Use a new absolute systemd-safe prefix")
    python=a.python
    if not UNIT_PATH.fullmatch(str(python)) or not python.is_file() or not os.access(python,os.X_OK):
        fail("Existing executable Python absolute path required")
    path=exact_dir(checkout/"scripts"/"e08_master_control")
    pins=dict(zip(MODULES,(a.supervisor_sha256,a.runner_sha256,a.batch_sha256,
                         a.certificate_sha256),strict=True))
    files={name:pinned(path/name,pins[name]) for name in MODULES}
    plan=pinned(a.plan,a.plan_sha256)
    proposal=json.loads(plan)
    candidate=proposal["candidate"]
    if (not GIT_SHA.fullmatch(candidate) or int(candidate,16)==0 or not proposal["jobs"]
            or not isinstance(proposal["input_sha256"],dict)):
        fail("Reviewed exact candidate offline plan required")
    inputs_match(checkout,proposal)
    return checkout,prefix,python,pins,files,plan,candidate


def stage(a):
    checkout,prefix,python,pins,files,plan,candidate=preflight(a)
    source=Path(__file__).parent.resolve()
    launcher=read(source/"e08_package.py")
    template=read(source/"futodds-e08-offline.service.in").decode()
    service=template.replace("@PYTHON@",str(python)).replace("@PREFIX@",str(prefix))
    prefix.mkdir(mode=0o700,exist_ok=False)
    (prefix/"state").mkdir(mode=0o700)
    (prefix/"runtime").mkdir(mode=0o700)
    for name,payload in files.items():
        put(prefix/"runtime"/name,payload,0o400)
    put(prefix/"plan.json",plan,0o400)
    put(prefix/"e08_package.py",launcher,0o400)
    put(prefix/"futodds-e08-offline.service",service.encode(),0o400)
    fsync_dir(prefix/"state")
    fsync_dir(prefix/"runtime")
    # Final ready marker. An interrupted stage is never auto-deleted or reused.
    manifest={"scope":SCOPE,"candidate":candidate,"source_checkout":str(checkout),"python":str(python),
              "plan_sha256":a.plan_sha256,"files":pins,
              "launcher_sha256":hashlib.sha256(launcher).hexdigest()}
    put(prefix/"PACKAGE.json",json_bytes(manifest),0o400)
    fsync_dir(prefix);fsync_dir(prefix.parent)
    return {"scope":SCOPE,"state":"STAGED_NOT_EXECUTED","candidate":candidate,
            "service_installed":False,"service_started":False}


def check(a):
    if sys.platform!="linux" or os.geteuid()==0:
        fail("Non-root Linux launch required")
    prefix=exact_dir(a.prefix,private=True)
    state=exact_dir(prefix/"state",private=True)
    runtime=exact_dir(prefix/"runtime",private=True)
    m=json.loads(read(prefix/"PACKAGE.json",private=True))
    if (set(m)!={"scope","candidate","source_checkout","python","plan_sha256","files","launcher_sha256"}
            or m["scope"]!=SCOPE or not GIT_SHA.fullmatch(m["candidate"]) or set(m["files"])!=set(MODULES)):
        fail("Invalid staged package")
    pinned(prefix/"e08_package.py",m["launcher_sha256"],private=True)
    plan=json.loads(pinned(prefix/"plan.json",m["plan_sha256"],private=True))
    if plan["candidate"]!=m["candidate"]:
        fail("Candidate changed")
    for name in MODULES:
        pinned(runtime/name,m["files"][name],private=True)
    checkout=exact_dir(Path(m["source_checkout"]))
    inputs_match(checkout,plan)
    return prefix,state,runtime,m


def run(a):
    prefix,state,runtime,m=check(a)
    python=(a.python or Path(m["python"]))
    if not python.is_absolute() or not python.is_file() or not os.access(python,os.X_OK):
        fail("Existing executable Python required")
    pins=m["files"]
    argv=[str(python),"-B",str(runtime/MODULES[0]),"--root",m["source_checkout"],
          "--state",str(state),"--plan",str(prefix/"plan.json"),"--plan-sha256",m["plan_sha256"],
          "--runner-sha256",pins[MODULES[1]],"--batch-sha256",pins[MODULES[2]],
          "--certificate-sha256",pins[MODULES[3]],"--attempts","3","--backoff","10",
          "--heartbeat","5","--timeout","1800","--max-workers","1"]
    os.execv(python,argv)


def main():
    parser=ArgumentParser(description=__doc__)
    ops=parser.add_subparsers(dest="action",required=True)
    st=ops.add_parser("stage")
    for name in ("checkout","prefix","python","plan"):
        st.add_argument("--"+name,type=Path,required=True)
    for name in ("plan","supervisor","runner","batch","certificate"):
        st.add_argument("--"+name+"-sha256",required=True)
    for name in ("check","run"):
        op=ops.add_parser(name)
        op.add_argument("--prefix",type=Path,required=True)
        if name=="run":op.add_argument("--python",type=Path,help="Explicit alternate interpreter for offline container")
    a=parser.parse_args()
    os.umask(0o077)
    try:
        if a.action=="stage":answer=stage(a)
        elif a.action=="check":
            *_,m=check(a)
            answer={"scope":SCOPE,"state":"LOCAL_PINS_VERIFIED_NOT_RUNNING","candidate":m["candidate"]}
        else:run(a)
    except (OSError,ValueError,TypeError,KeyError) as exc:
        # Keep private file paths and payloads out of standard service logs.
        parser.exit(2,f"Offline package refused unapproved, incomplete or changed input ({type(exc).__name__}).\n")
    print(json_bytes(answer).decode(),end="")


if __name__=="__main__":
    main()
