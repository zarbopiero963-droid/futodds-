"""One exact-SHA group review; evaluate and commit IDs independently."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import sqlite3
import stat

from evaluate_component_certificate import (check_artifact, evaluate, hex_id, COMMIT,
                                             SHA, canonical, sha)
from run_math_batch import execution_slot, private_state

def group_eval(assignments, candidate, reviewers, group_review=None,
               group_artifact=None, verify_many=lambda _: None):
    if not hex_id(candidate,COMMIT) or not assignments:
        raise ValueError("exact candidate and at least one assignment required")
    if len(reviewers)!=len(set(reviewers)):
        raise ValueError("duplicate authorized reviewer")
    index={}
    hashes=set()
    for item in assignments:
        name=item["profile"]["id"]
        if name in index or item["candidate"]!=candidate:
            raise ValueError("mixed candidate or duplicate component")
        if item.get("review"):
            raise ValueError("use the single reviewed envelope for this batch")
        args={k:item[k] for k in ("profile","evidence","candidate","fingerprint")}
        preliminary=evaluate(**args,review=None,reviewer_ids=reviewers)
        index[name]=(preliminary,args)
        for proof in item["evidence"]:
            if proof["status"] in {"PASS","FAIL"}:
                hashes.add(proof["artifact_sha256"])
            if proof["status"]=="NOT_APPLICABLE":
                hashes.add(proof["contract_sha256"])
    selected={}
    if group_review:
        if (group_review["candidate_sha"]!=candidate or group_review["reviewer_id"] not in reviewers
                or group_review["decision"]!="APPROVED" or not hex_id(group_artifact,SHA)):
            raise ValueError("group approval is not bound to authorized candidate and reviewer")
        for p in group_review["approved_bundles"]:
            name=p["id"]
            if name in selected or name not in index:
                raise ValueError("duplicate/out-of-scope reviewed component")
            base,_=index[name]
            if (base["bundle_sha256"]!=p["bundle_sha256"]
                    or base["dependency_fingerprint"]!=p["dependency_fingerprint"]):
                raise ValueError("review covers a different component bundle")
            if base["open_gates"]!=["INDEPENDENT_GATE_REVIEW"]:
                raise ValueError("group approval cannot override open scientific gate")
            selected[name]={"reviewer_id":group_review["reviewer_id"],"id":name,"candidate_sha":candidate,
                            "dependency_fingerprint":p["dependency_fingerprint"],"decision":"APPROVED",
                            "bundle_sha256":p["bundle_sha256"],"approval_artifact_sha256":group_artifact}
        hashes.add(group_artifact)
    verify_many(sorted(hashes))
    return {name:evaluate(**args,review=selected.get(name),reviewer_ids=reviewers)
            for name,(_,args) in index.items()}

def persist(state,results):
    target=state/"reviewed-component-batches.sqlite"
    if target.is_symlink():raise ValueError("unsafe ledger path")
    # Same nonblocking single-writer slot as the existing #43 workers.
    with execution_slot(state):
        fd=os.open(target,os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
        try:
            proof=os.fstat(fd)
            if (not stat.S_ISREG(proof.st_mode) or proof.st_mode&0o077
                    or proof.st_uid!=os.getuid() or proof.st_nlink!=1):
                raise ValueError("ledger must be owner-only")
        finally:os.close(fd)
        db=sqlite3.connect(target)
        db.execute("PRAGMA synchronous=FULL")
        db.execute("CREATE TABLE IF NOT EXISTS reviewed (id TEXT,candidate TEXT,bundle TEXT,result TEXT,PRIMARY KEY(id,candidate,bundle))")
        added=0
        with db:
            for i,one in sorted(results.items()):
                if one["outcome"]!="COMPLETE_FOR_REVIEWED_SCOPE":
                    continue
                key=(i,one["candidate_sha"],one["bundle_sha256"])
                value=canonical(one).decode()
                if (old:=db.execute("SELECT result FROM reviewed WHERE id=? AND candidate=? AND bundle=?",key).fetchone()):
                    if old[0]!=value:raise ValueError("certification ledger conflict")
                else:
                    db.execute("INSERT INTO reviewed VALUES (?,?,?,?)",(*key,value));added+=1
        db.close()
        return added

def verified_file(path,wanted):
    raw=path.read_bytes()
    if sha(raw)!=wanted:raise ValueError("unapproved manifest")
    return json.loads(raw)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch",type=Path,required=True)
    parser.add_argument("--batch-sha256",required=True)
    parser.add_argument("--artifact-dir",type=Path,required=True)
    parser.add_argument("--review",type=Path)
    parser.add_argument("--review-sha256")
    parser.add_argument("--state",type=Path)
    parser.add_argument("--io-workers",type=int,choices=(1,2),default=1)
    args=parser.parse_args()
    raw=verified_file(args.batch,args.batch_sha256)
    if bool(args.review)!=bool(args.review_sha256):raise ValueError("review and its independently nominated pin required together")
    approval=verified_file(args.review,args.review_sha256) if args.review else None
    root=args.artifact_dir.resolve()
    def verify_many(digests):
        if args.io_workers==1:
            for d in digests:check_artifact(root,d)
        else:
            with ThreadPoolExecutor(max_workers=args.io_workers) as pool:
                list(pool.map(lambda d:check_artifact(root,d),digests))
    results=group_eval(raw["assignments"],raw["candidate"],raw["independent_reviewers"],
                       approval,args.review_sha256,verify_many)
    n=persist(private_state(args.state),results) if args.state else 0
    print(json.dumps({"candidate_sha":raw["candidate"],"by_id":results,"added":n},sort_keys=True))
    return 0
if __name__=="__main__":
    try:raise SystemExit(main())
    except BlockingIOError:
        print('{"state":"BUSY_NO_DUPLICATE"}')
        raise SystemExit(75)
