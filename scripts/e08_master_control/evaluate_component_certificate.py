"""Per-component evaluator; approved evidence/review authentication is external."""
import argparse
import hashlib
import json
from pathlib import Path
import re

GATES=("CALCULATION","MATH_REFERENCE","FAST","HARD","REGRESSION","REAL_DATA",
       "PROPERTY","MUTATION","STRESS","INTEGRATION",
       "TOLERANCE_DOMAIN_AND_APPLICABILITY_REVIEW","TRAINING","CALIBRATION","OOS")
PREDICTIVE=frozenset(("TRAINING","CALIBRATION","OOS"))
STATIC_ID=re.compile(r"[A-Z]*[0-9]+")
SHA=re.compile(r"[a-f0-9]{64}")
COMMIT=re.compile(r"[a-f0-9]{40}")
STATUSES={"PASS","FAIL","PENDING","BLOCKED","NOT_APPLICABLE"}

def hex_id(value,rex):
    return isinstance(value,str) and bool(rex.fullmatch(value)) and any(c!="0" for c in value)

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()

def sha(data):
    return hashlib.sha256(data).hexdigest()

def verified_identity(value,commit,fingerprint,slot):
    return (value["candidate_sha"]==commit and value["dependency_fingerprint"]==fingerprint
            and value["id"]==slot)

def evaluate(*,profile,evidence,review,candidate,fingerprint,reviewer_ids):
    slot=profile["id"]
    if (not isinstance(slot,str) or not STATIC_ID.fullmatch(slot)
            or not hex_id(candidate,COMMIT) or not hex_id(fingerprint,SHA)
            or profile["kind"] not in {"ISOLATED_DETERMINISTIC","PREDICTIVE","UNCLASSIFIED"}):
        raise ValueError("invalid scope/pinned identity")
    results={g:"PENDING" for g in GATES}
    by_gate={}
    for item in evidence:
        g=item["gate"]
        if g not in results or g in by_gate:raise ValueError("invalid or duplicate gate")
        if not verified_identity(item,candidate,fingerprint,slot):raise ValueError("gate identity differs")
        state=item["status"]
        if state not in STATUSES:raise ValueError("invalid gate state")
        if state=="NOT_APPLICABLE":
            # Never grant N/A to real-data/integration/control gates here.
            if (g not in PREDICTIVE or profile["kind"]!="ISOLATED_DETERMINISTIC"
                    or not hex_id(profile.get("contract_sha256"),SHA)
                    or item.get("contract_sha256")!=profile["contract_sha256"]
                    or not item.get("reason","").strip()):
                raise ValueError("unsupported not-applicable claim")
        elif state in {"PASS","FAIL"}:
            if (item.get("proof_scope")!="CLOSED_GATE" or
                    not hex_id(item.get("artifact_sha256"),SHA)
                    or not item.get("test_or_audit","").strip()):
                raise ValueError("partial, unidentified or unbound gate evidence")
        results[g]=state
        by_gate[g]=item
    package={"profile":profile,"gates":[by_gate[g] for g in sorted(by_gate)],
             "candidate_sha":candidate,"dependency_fingerprint":fingerprint}
    bundle_digest=sha(canonical(package))
    review_ok=False
    if review:
        if not verified_identity(review,candidate,fingerprint,slot):
            raise ValueError("review identity differs")
        if review["bundle_sha256"]!=bundle_digest:raise ValueError("review does not cover this bundle")
        # Caller must independently authorize the receipt and reviewer; this
        # program validates consistency and separation, not third-party identity.
        reviewer=review["reviewer_id"]
        producers={i.get("producer_id") for i in by_gate.values()}
        if (reviewer not in reviewer_ids or reviewer in producers
                or any(not p for p in producers) or not hex_id(review.get("approval_artifact_sha256"),SHA)):
            raise ValueError("independent reviewed identity required")
        review_ok=review["decision"]=="APPROVED"
    if profile["kind"]=="UNCLASSIFIED":review_ok=False
    open_gates=[g for g,v in results.items() if v not in {"PASS","NOT_APPLICABLE"}]
    if not review_ok:open_gates.append("INDEPENDENT_GATE_REVIEW")
    return {"id":slot,"candidate_sha":candidate,"dependency_fingerprint":fingerprint,
            "states":results,"open_gates":open_gates,"bundle_sha256":bundle_digest,
            "outcome":"COMPLETE_FOR_REVIEWED_SCOPE" if not open_gates else "OPEN"}

def check_artifact(root,want):
    if not hex_id(want,SHA): raise ValueError("unapproved artifact identity")
    file=root/want
    if not file.is_file() or file.resolve()!=file:
        raise ValueError("evidence artifact missing or redirected")
    with file.open("rb") as stream:
        if hashlib.file_digest(stream,"sha256").hexdigest()!=want:
            raise ValueError("evidence artifact changed")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reviewed-input",type=Path,required=True)
    parser.add_argument("--input-sha256",required=True,
                        help="Independently nominated SHA-256 of the approved input")
    parser.add_argument("--artifact-dir",type=Path,required=True,help="Owner-reviewed local SHA-named evidence")
    args=parser.parse_args()
    raw=args.reviewed_input.read_bytes()
    if sha(raw)!=args.input_sha256:raise ValueError("unapproved input digest")
    job=json.loads(raw)
    root=args.artifact_dir.resolve()
    for gate in job["evidence"]:
        if gate["status"] in {"PASS","FAIL"}:
            check_artifact(root,gate.get("artifact_sha256"))
        if gate["status"]=="NOT_APPLICABLE":
            check_artifact(root,gate.get("contract_sha256"))
    if job["review"]:
        check_artifact(root,job["review"].get("approval_artifact_sha256"))
    print(json.dumps(evaluate(**job),sort_keys=True))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
