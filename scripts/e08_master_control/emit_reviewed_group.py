"""Reproduce the exact group review receipt and append events after valid evaluator output."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil

from e08_batch_certificates import group_eval, persist
from evaluate_component_certificate import check_artifact
from run_math_batch import private_state

def store(root,path):
    raw=path.read_bytes()
    h=hashlib.sha256(raw).hexdigest()
    d=root/h
    if not d.exists():
        with d.open("xb") as f:f.write(raw)
        d.chmod(0o600)
    elif hashlib.sha256(d.read_bytes()).hexdigest()!=h:
        raise ValueError("artifact already differs")
    return h

def paper(time,decision):
    if decision.get("decision")!="APPROVED":
        raise ValueError("independent decision required")
    if set(x["id"] for x in decision["approved_bundles"])!={"21","22"}:
        raise ValueError("incorrect group coverage")
    return {**decision,"approved_utc":time,
            "approval_kind":"INDEPENDENT_VERIFICATION_AGENT",
            "scope":"DETERMINISTIC_FINITE_GRID_LIBRARY_AND_OFFLINE_QA",
            "excluded":["PIT","production","provider validation","predictions","other IDs","PR merge"]}
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home",type=Path,required=True)
    parser.add_argument("--decision",type=Path,required=True)
    parser.add_argument("--source-events",type=Path,required=True)
    args=parser.parse_args()
    home=args.home.resolve()
    job=json.loads((home/"ID21_22_BATCH_INPUT.json").read_bytes())
    db=home/"group-cert-state"; db.mkdir(mode=0o700,exist_ok=True)
    d=json.loads(args.decision.read_bytes())
    stamp=datetime.now(timezone.utc).isoformat(timespec="seconds")
    approval=paper(stamp,d)
    f=home/"ID21_22_INDEPENDENT_APPROVAL.json"
    f.write_text(json.dumps(approval,indent=2,sort_keys=True)+"\n")
    root=private_state(home/"private-artifacts")
    pin=store(root,f)
    out=group_eval(job["assignments"],job["candidate"],job["independent_reviewers"],
                   approval,pin,lambda values:[check_artifact(root,x) for x in values])
    if not all(r["outcome"]=="COMPLETE_FOR_REVIEWED_SCOPE" for r in out.values()):
        raise ValueError("incomplete grouped review: no certificates registered")
    first=persist(private_state(db),out)
    reused=persist(private_state(db),out)
    if reused!=0:raise ValueError("duplicate receipt was added")
    batch={"candidate_sha":job["candidate"],"by_id":out,"added_in_first_run":first,
           "identical_repeat_added":reused,"approval_artifact_sha256":pin}
    (home/"ID21_22_CERTIFIED.json").write_text(json.dumps(batch,indent=2,sort_keys=True)+"\n")
    events=[]
    for i,res in sorted(out.items()):
        row={k:res[k] for k in ("id","outcome","candidate_sha","dependency_fingerprint","bundle_sha256")}
        row.update(scope=approval["scope"],approved_utc=stamp,reviewer_id=approval["reviewer_id"],
                   status="CERTIFIED_FOR_REVIEWED_SCOPE")
        events.append(row)
    old=args.source_events.read_text()
    events_out=home/"E08_CERTIFICATION_EVENTS.jsonl"
    past={(r["id"],r["candidate_sha"],r["bundle_sha256"]) for r in
          (json.loads(l) for l in old.splitlines() if l)}
    if past&{(r["id"],r["candidate_sha"],r["bundle_sha256"]) for r in events}:
        raise ValueError("events already registered")
    events_out.write_text(old.rstrip()+"\n"+"\n".join(json.dumps(r,sort_keys=True) for r in events)+"\n")
    print(json.dumps({"approved":sorted(out),"new":first,"reuse":reused,"approval_artifact":pin},sort_keys=True))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
