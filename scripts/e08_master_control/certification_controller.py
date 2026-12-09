"""Noninteractive certification register and bounded E08 evidence worker."""
import argparse
import csv
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
import tempfile
from importlib.metadata import version
import subprocess
import sys

from run_math_batch import CANDIDATE, TREE, anchored, execution_slot, private_state

GATES=("CALCULATION","MATH_REFERENCE","FAST","HARD","REGRESSION","REAL_DATA",
       "PROPERTY","MUTATION","STRESS","INTEGRATION","INDEPENDENT_GATE_REVIEW",
       "TOLERANCE_DOMAIN_AND_APPLICABILITY_REVIEW","TRAINING","CALIBRATION","OOS")
PREDICTIVE=("TRAINING","CALIBRATION","OOS")
STATES={"PASS","FAIL","PENDING","BLOCKED","NOT_APPLICABLE"}
PRE="docs/v6-prematch-evidence/formulas/"
# Intentionally conservative. Pure formula contracts only, not end-to-end gates.
PURE={
    "1":PRE+"POISSON_001_002.md", "2":PRE+"POISSON_001_002.md",
    "8":PRE+"SKELLAM_E08_008.md",
    **{str(i):PRE+"SCORE_GRID_E08_018_023.md" for i in (20,21,22)},
    **{str(i):PRE+"TIMING_E08_024_035.md" for i in (24,25,34)},
    **{str(i):PRE+"LEAGUE_FORM_E08_048_056.md" for i in (48,49,52,53,54,55,56)},
}
@dataclass(frozen=True)
class Job:
    name:str
    ids:tuple[str,...]
    file:str
    scope:str

JOBS=(
    Job("league_form_series_a",("48","49","52","53","54","55","56"),
        "scripts/e08_league_form_real_qa.py","RETROSPECTIVE_SOURCE_DATE_IDENTITIES_NOT_PROVIDER_ASOF"),
    Job("head_to_head_series_a",("57","58","59","60"),
        "scripts/e08_h2h_real_qa.py","RETROSPECTIVE_SOURCE_DAY_57_60_NOT_PROVIDER_ASOF"),
    Job("period_share_series_a",("34",),
        "scripts/e08_period_share_real_qa.py","EMPIRICAL_PERIOD_COUNTS_NOT_FORECAST"),
)
BOOTSTRAP="import runpy,sys; p,script,*args=sys.argv[1:]; sys.path.insert(0,p); sys.argv=[script,*args]; runpy.run_path(script,run_name='__main__')"

def digest(data):
    return hashlib.sha256(data).hexdigest()

def canonical(data):
    return json.dumps(data,sort_keys=True,allow_nan=False,separators=(",",":")).encode()

def strict(data):
    def pairs(xs):
        d=dict(xs)
        if len(d)!=len(xs): raise ValueError("duplicate serialized field")
        return d
    return json.loads(data,object_pairs_hook=pairs,parse_constant=lambda _: (_ for _ in ()).throw(ValueError("nonfinite data")))

def git_blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()

def source_pins(git_repo, root, candidate, tree):
    for pin in (candidate,tree):
        if not re.fullmatch(r"[a-f0-9]{40}",pin) or not int(pin,16):
            raise ValueError("nonzero exact source commit and tree required")
    root=root.resolve()
    sha=subprocess.check_output(["git","-C",str(git_repo),"rev-parse",candidate+"^{tree}"],text=True).strip()
    if sha!=tree: raise ValueError("immutable candidate tree mismatch")
    paths=["src/futodds/","pyproject.toml","requirements.lock",*(j.file for j in JOBS),*(sorted(set(PURE.values())))]
    lines=subprocess.check_output(["git","-C",str(git_repo),"ls-tree","-r",candidate,"--",*paths],text=True)
    expected={}
    for line in lines.splitlines():
        details,path=line.split("\t",1)
        mode,kind,blob=details.split()
        if mode not in ("100644","100755") or kind!="blob": raise ValueError("invalid pinned entry")
        expected[path]=blob
    if not expected or any(p not in expected for p in paths[1:]):
        raise ValueError("pinned candidate missing an approved adapter or policy contract")
    for path, want in expected.items():
        path_on_disk=root/path
        if (path_on_disk.resolve()!=path_on_disk or not path_on_disk.is_file() or
                git_blob(path_on_disk.read_bytes())!=want):
            raise ValueError("pinned entry differs: "+path)
    trusted=set(x for x in expected if x.startswith("src/"))
    actual={x.relative_to(root).as_posix() for x in (root/"src/futodds").rglob("*")
            if x.is_file() and "__pycache__" not in x.parts}
    if trusted!=actual: raise ValueError("additional or missing Python modules")
    return expected

def entry(state="PENDING",reason="No complete per-ID gate proof reviewed.",observed=False):
    if state not in STATES: raise ValueError("invalid state")
    return dict(status=state,reason=reason,observed=observed)

def validate_ledger_pin(ledger, candidate, head):
    for pin,key in ((candidate,"candidate_sha"),(head,"pr_head")):
        if not re.fullmatch(r"[a-f0-9]{40}",pin) or pin=="0"*40 or ledger.get(key)!=pin:
            raise ValueError("unapproved ledger Git identity")


def load_observations(path, expected_hash, dataset, candidate):
    if path is None:
        if expected_hash is not None: raise ValueError("missing observations file")
        return set()
    observations=strict(anchored(path,expected_hash or "").read_bytes())
    if (observations["dataset"]!=dataset or observations["scientific_source"]!=candidate
            or observations["status"]!="REVIEWED_SCOPED_EVIDENCE_FOR_ROUTING_ONLY"):
        raise ValueError("observation evidence pin differs")
    obs={}
    for r in observations["rows"]:
        sid=r["id"]
        if sid in obs or not re.fullmatch(r"[a-f0-9]{64}",r["artifact_sha256"]):
            raise ValueError("invalid or duplicate observation")
        obs[sid]=r["artifact_sha256"]
    return set(obs)


def inventory(ownership, ledg, real_ids, contracts, *, pr="43", size=135, catalog_size=511):
    ids=set()
    scope=set()
    for r in ownership:
        i=r["slot_id"]
        if i in ids: raise ValueError("duplicate ownership ID")
        ids.add(i)
        if r["primary_pr"]==pr: scope.add(i)
    proof={}
    for r in ledg["rows"]:
        sid=r["id"]
        if sid in proof: raise ValueError("duplicate evidence ID")
        proof[sid]=r
    if len(ids)!=catalog_size or len(scope)!=size or set(proof)!=scope or ledg["scope"]!="PINNED_NAMED_EVIDENCE_ONLY":
        raise ValueError("unexpected PR scope")
    if not set(real_ids)<=scope: raise ValueError("evidence outside PR scope")
    rows={}
    for sid,found in proof.items():
        r={g:entry() for g in GATES}
        ref=found["reference"]
        if ref["status"]=="VERIFIED_NAMED_SYNTHETIC_AT_CANDIDATE":
            r["MATH_REFERENCE"]=entry("PASS","Registered independent reference and exact named cases corroborated at "+ledg["candidate_sha"]+".",True)
            r["CALCULATION"]=entry(reason="A named reference exercised the registered symbol; complete domain coverage is not attested.",observed=True)
        for g in ("FAST","HARD","REGRESSION"):
            if found["gates"][g]["status"]=="OPEN_NAMED_CASES_OBSERVED":
                r[g]=entry(reason="Exact named observations; full gate not closed.",observed=True)
        if sid in real_ids:
            r["REAL_DATA"]=entry(reason="Scoped retrospective arithmetic observed; full applicable HARD REAL not certified.",observed=True)
        else:
            r["REAL_DATA"]=entry(reason="No scoped real receipt in the nominated evidence set.")
        if sid in PURE and PURE[sid] in contracts:
            for g in PREDICTIVE:
                r[g]=entry("NOT_APPLICABLE","Standalone deterministic contract; no fitted predictions. Spec: "+PURE[sid]+" @ "+contracts[PURE[sid]])
        rows[sid]={"gates":r,"certified":all(x["status"] in {"PASS","NOT_APPLICABLE"} for x in r.values())}
    return rows

def job_order(jobs,rows):
    return sorted(jobs,key=lambda j:(-sum(not rows[i]["gates"]["REAL_DATA"]["observed"] for i in j.ids),j.name))

def novel_jobs(jobs,rows):
    return [j for j in job_order(jobs,rows)
            if any(rows[i]["gates"]["REAL_DATA"]["status"]=="PENDING" for i in j.ids)]


def database(path):
    if path.is_symlink(): raise ValueError("ambiguous receipt database")
    fd=os.open(path,os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
    try:
        s=os.fstat(fd)
        if not stat.S_ISREG(s.st_mode) or stat.S_IMODE(s.st_mode)&0o077:
            raise ValueError("receipt file not owner only")
    finally: os.close(fd)
    db=sqlite3.connect(path)
    db.execute("PRAGMA synchronous=FULL")
    db.execute("CREATE TABLE IF NOT EXISTS jobs (pin TEXT PRIMARY KEY, digest TEXT NOT NULL, payload TEXT NOT NULL)")
    return db

def validate_metrics(job, metrics):
    if metrics.get("scope")!=job.scope:
        raise ValueError("unexpected evidence scope")
    for field in {
        "league_form_series_a":("fixtures","history_eligible","home_away_eligible"),
        "head_to_head_series_a":("fixtures","prior_h2h","prior_momentum"),
        "period_share_series_a":("rows","first_half_goals","second_half_goals"),
    }[job.name]:
        if type(metrics.get(field)) is not int or metrics[field]<=0:
            raise ValueError("missing positive evidence field")
    return metrics


def checked_receipt(db,key,job,data_pin):
    item=db.execute("SELECT digest,payload FROM jobs WHERE pin=?",(key,)).fetchone()
    if item is None:return None
    h,p=item
    if h!=digest(p.encode()): raise ValueError("receipt digest mismatch")
    d=strict(p)
    if (d["pin"]!=key or d["dataset_sha256"]!=data_pin or d["name"]!=job.name
            or tuple(d["ids"])!=job.ids): raise ValueError("receipt key inconsistent")
    if d["status"]=="SCOPED_ARITHMETIC_ONLY":
        validate_metrics(job,d["metrics"])
    if d["status"] not in {"SCOPED_ARITHMETIC_ONLY","FAIL"}: raise ValueError("unexpected receipt state")
    return d

def run_job(db,job,key,root,data,data_pin):
    if (previous:=checked_receipt(db,key,job,data_pin)) is not None:
        return previous,"REUSED"
    try:
        # Force reads away from any preexisting bytecode cache.
        with tempfile.TemporaryDirectory(prefix="futodds-no-bytecode-") as cache:
            p=subprocess.run([sys.executable,"-I","-B","-X","pycache_prefix="+cache,
                              "-c",BOOTSTRAP,str(root/"src"),str(root/job.file),
                              "--parquet",str(data),"--sha256",data_pin],capture_output=True,timeout=240,
                             cwd=root,env={**os.environ,"OPENBLAS_NUM_THREADS":"1","OMP_NUM_THREADS":"1"})
    except subprocess.TimeoutExpired:
        return {"pin":key,"name":job.name,"ids":job.ids,"status":"BLOCKED","reason":"bounded verification timed out"},"NOT_COMMITTED_RETRYABLE"
    if p.returncode:
        # Logs can contain input rows or private paths. Do not retain or print stdout/stderr.
        out={"status":"FAIL","exit_code":p.returncode}
    else:
        metrics=validate_metrics(job,strict(p.stdout))
        out={"status":"SCOPED_ARITHMETIC_ONLY","metrics":metrics}
    receipt={"pin":key,"name":job.name,"ids":job.ids,"dataset_sha256":data_pin,**out}
    payload=canonical(receipt)
    with db:
        db.execute("INSERT INTO jobs VALUES (?,?,?)",(key,digest(payload),payload.decode()))
    return receipt,"EXECUTED"

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("ledger","owners","git-repo","immutable-source","parquet","state"):
        parser.add_argument("--"+key,type=Path,required=True)
    parser.add_argument("--ledger-sha256",required=True)
    parser.add_argument("--owners-sha256",required=True)
    parser.add_argument("--data-sha256",required=True)
    parser.add_argument("--ci-candidate",required=True)
    parser.add_argument("--ci-pr-head",required=True)
    parser.add_argument("--scientific-tree",
                        help="independently verified tree of the exact CI candidate")
    parser.add_argument("--historical-routing-only",action="store_true",
                        help="load the legacy donor as historical observations without executing jobs")
    parser.add_argument("--observations",type=Path)
    parser.add_argument("--observations-sha256")
    parser.add_argument("--max-jobs",type=int,choices=(0,1,2,3),default=0)
    args=parser.parse_args()
    root=args.immutable_source.resolve()
    ledg=strict(anchored(args.ledger,args.ledger_sha256).read_bytes())
    validate_ledger_pin(ledg,args.ci_candidate,args.ci_pr_head)
    if args.historical_routing_only:
        if args.scientific_tree or args.max_jobs:
            parser.error("historical routing cannot execute or nominate a different tree")
        candidate,tree=CANDIDATE,TREE
    else:
        if args.scientific_tree is None:
            parser.error("the exact candidate tree is required for current scientific routing")
        candidate,tree=args.ci_candidate,args.scientific_tree
    source=source_pins(args.git_repo,root,candidate,tree)
    owners=anchored(args.owners,args.owners_sha256)
    with owners.open(newline="") as stream:
        ownership=list(csv.DictReader(stream))
    data=anchored(args.parquet,args.data_sha256)
    state=private_state(args.state)
    runtime={"python":list(sys.version_info[:3]),"interpreter":os.path.basename(sys.executable),
             "packages":{name:version(name) for name in ("numpy","pyarrow","scipy")}}
    observed=load_observations(args.observations,args.observations_sha256,args.data_sha256,candidate)
    rows=inventory(ownership,ledg,observed,source)
    keys={j.name:digest(canonical([candidate,tree,j.name,j.ids,j.scope,args.data_sha256,source,digest(Path(__file__).read_bytes()),runtime])) for j in JOBS}
    with execution_slot(state):
        db=database(state/"certification-jobs.sqlite")
        try:
            prior={j.name:checked_receipt(db,keys[j.name],j,args.data_sha256) for j in JOBS}
            for j in JOBS:
                if prior[j.name] and prior[j.name]["status"]=="SCOPED_ARITHMETIC_ONLY":
                    observed.update(j.ids)
            rows=inventory(ownership,ledg,observed,source)
            queue=novel_jobs([j for j in JOBS if prior[j.name] is None],rows)
            temporary_blocks={}
            for job in queue[:args.max_jobs]:
                result,mode=run_job(db,job,keys[job.name],root,data,args.data_sha256)
                print(json.dumps({"job_result":result,"mode":mode},sort_keys=True),flush=True)
                if result["status"]=="SCOPED_ARITHMETIC_ONLY": observed.update(job.ids)
                if result["status"]=="BLOCKED":
                    temporary_blocks.update({sid:result["reason"] for sid in job.ids})
            rows=inventory(ownership,ledg,observed,source)
            last={j.name:checked_receipt(db,keys[j.name],j,args.data_sha256) for j in JOBS}
            for j in JOBS:
                if last[j.name] and last[j.name]["status"]=="FAIL":
                    for sid in j.ids:
                        rows[sid]["gates"]["REAL_DATA"]=entry("FAIL","The pinned family verifier exited with an error; inspect authorized logs.")
                        rows[sid]["certified"]=False
            for sid,reason in temporary_blocks.items():
                rows[sid]["gates"]["REAL_DATA"]=entry("BLOCKED",reason)
            tally={g:{s:sum(r["gates"][g]["status"]==s for r in rows.values()) for s in sorted(STATES)} for g in GATES}
            print(json.dumps({"registry":rows,"totals":tally,"scope":len(rows),
                              "scientific_source":candidate,"scientific_tree":tree,
                              "historical_routing_only":args.historical_routing_only,
                              "certified":sum(r["certified"] for r in rows.values()),
                              "next_jobs":[j.name for j in novel_jobs([j for j in JOBS if last[j.name] is None],rows)],
                              "registered_jobs":{k:(v["status"] if v else "PENDING") for k,v in last.items()}},
                             sort_keys=True))
        finally: db.close()
    return 0

if __name__=="__main__":
    try: raise SystemExit(main())
    except BlockingIOError:
        print('{"state":"BUSY_NO_DUPLICATE"}')
        raise SystemExit(75)
