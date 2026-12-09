"""Plan missing component gates against a pinned candidate, without promoting observations."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re

P={"TRAINING","CALIBRATION","OOS"}
KNOWN={"PASS","FAIL","PENDING","BLOCKED","NOT_APPLICABLE"}
FIELDS={"CALCULATION","MATH_REFERENCE","FAST","HARD","REGRESSION","REAL_DATA","PROPERTY",
        "MUTATION","STRESS","INTEGRATION","TOLERANCE_DOMAIN_AND_APPLICABILITY_REVIEW",
        "INDEPENDENT_GATE_REVIEW",*P}

def checked(path,want):
    raw=path.read_bytes()
    if not re.fullmatch(r"[a-f0-9]{64}",want) or hashlib.sha256(raw).hexdigest()!=want:
        raise ValueError("pinned input changed")
    return raw

def choose(rows, exact_candidate, register_candidate, priority_ids=None):
    if (not re.fullmatch(r"[a-f0-9]{40}",exact_candidate)
            or exact_candidate=="0"*40 or register_candidate!=exact_candidate):
        raise ValueError("register is stale or points to a different candidate")
    out=[];seen=set()
    for r in rows:
        i=r["id"]
        if not re.fullmatch(r"[A-Z]*[0-9]+",i) or i in seen: raise ValueError("duplicate or invalid ID")
        seen.add(i)
        if any(r[g] not in KNOWN for g in FIELDS):raise ValueError("unrecognized gate")
        if any(r[g]=="NOT_APPLICABLE" for g in FIELDS-P) or (
            any(r[g]=="NOT_APPLICABLE" for g in P) and not r["training_na_reason"].strip()
        ):
            raise ValueError("unsupported N/A")
        observed=set(r["named_or_scoped_observations"].split(";"))-{""}
        if not observed<=FIELDS:raise ValueError("unknown observation gate")
        open_gates={g:r[g] for g in FIELDS if r[g] not in {"PASS","NOT_APPLICABLE"}}
        if r["certified"]=="True" and open_gates:raise ValueError("certificate contradicts open gates")
        if not open_gates and r["certified"]=="True":continue
        if not open_gates:open_gates={"INDEPENDENT_GATE_REVIEW":"PENDING"}
        runnable=[g for g,v in open_gates.items() if v in {"FAIL","PENDING"} and g!="INDEPENDENT_GATE_REVIEW"]
        out.append({"id":i,"isolated_priority":all(r[g]=="NOT_APPLICABLE" for g in P),
                    "explicit_priority":i in (priority_ids or set()),"open_gates":dict(sorted(open_gates.items())),
                    "runnable":sorted(runnable),"known_observations_not_gate_passes":sorted(observed&open_gates.keys())})
    if priority_ids and not priority_ids<=seen:
        raise ValueError("priority ID outside pinned register")
    def key(row):
        return (not row["isolated_priority"], not row["explicit_priority"],
                not bool(row["runnable"]),len(row["open_gates"]),
                -len(row["known_observations_not_gate_passes"]),row["id"].zfill(8))
    return sorted(out,key=key)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--register",type=Path,required=True)
    parser.add_argument("--register-sha256",required=True)
    parser.add_argument("--candidate",required=True)
    parser.add_argument("--register-candidate",required=True,
                        help="independently attested SHA the register was generated from")
    parser.add_argument("--prioritize-id",action="append",default=[])
    args=parser.parse_args()
    rows=list(csv.DictReader(io.StringIO(checked(args.register,args.register_sha256).decode())))
    if not rows:raise ValueError("empty register")
    planned=choose(rows,args.candidate,args.register_candidate,set(args.prioritize_id))
    print(json.dumps({"sha":args.candidate,"scope":len(rows),"queue":planned,
                      "source":"PINNED_COMPONENT_REGISTER_NOT_NEW_CERTIFICATION"},sort_keys=True))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
