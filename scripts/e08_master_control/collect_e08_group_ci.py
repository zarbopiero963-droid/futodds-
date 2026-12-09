"""One authoritative CI read for multiple slots; produce named observations only."""
import argparse
from collections import defaultdict
import hashlib
import io
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
import zipfile

KNOWN={"reference","fast","hard","regression"}
# Exact class and exact method (parameterization is handled structurally).
GROUP={
    "21":[("FAST","fast","tests.scientific.test_e08_id21_22_pipeline","test_id21_factory_routes_signed_difference_with_zeros",2),
          ("HARD","hard","tests.scientific.test_e08_id21_22_pipeline","test_id21_transpose_raw_support_and_tail",5)],
    "22":[("FAST","fast","tests.scientific.test_e08_id21_22_pipeline","test_id22_factory_bulk_order_and_native_point",2),
          ("HARD","hard","tests.scientific.test_e08_id21_22_pipeline","test_id22_raw_tail_and_outside_grid_point_placeholder",4)],
}
def digest(x):
    return hashlib.sha256(x).hexdigest()

def suite_rows(raw):
    if b"<!DOCTYPE" in raw or b"<!ENTITY" in raw or len(raw)>2_000_000:raise ValueError("unexpected XML")
    root=ET.fromstring(raw); groups=defaultdict(list); seen=set()
    for x in root.iter("testcase"):
        module=x.get("classname"); node=x.get("name")
        if not module or not node or (module,node) in seen:raise ValueError("invalid or duplicate test identity")
        seen.add((module,node))
        method=node.split("[",1)[0]
        groups[module,method].append((node,not any(x.find(k) is not None for k in ("failure","error","skipped"))))
    return groups

def collect(archive,expected_sha,candidate,rules=GROUP):
    if not re.fullmatch(r"[a-f0-9]{40}",candidate) or candidate=="0"*40:
        raise ValueError("exact current CI candidate required")
    if len(archive)>1_000_000 or digest(archive)!=expected_sha:raise ValueError("unapproved archive")
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        if len(set(z.namelist()))!=len(z.namelist()):raise ValueError("duplicate archive paths")
        report=json.loads(z.read("v6-science-report.json"))
        if report["candidate_sha"]!=candidate:raise ValueError("wrong CI candidate")
        indexes={}
        for suite in KNOWN:
            p=suite+".xml"
            if z.getinfo(p).file_size>2_000_000:raise ValueError("oversized JUnit")
            raw=z.read(p)
            expected=report["suites"][suite]
            if digest(raw)!=expected["sha256"]:raise ValueError("JUnit hash mismatch")
            indexes[suite]=suite_rows(raw)
        reference={}
        for slot in report["proof"]:
            i=slot["id"]
            if i in reference:raise ValueError("duplicate proof ID")
            reference[i]=slot
    results={}
    for i,rs in rules.items():
        ref=reference[i]
        if ref["sha"]!=candidate:raise ValueError("stale per-ID proof")
        out=[]
        for gate,suite,module,method,n in rs:
            cases=indexes[suite].get((module,method),[])
            exact=len(cases)==n and all(ok for _,ok in cases)
            out.append({"gate":gate,"suite":suite,"module":module,"method":method,
                        "expected_cases":n,"case_names":sorted(x for x,_ in cases),
                        "status":"NAMED_OBSERVED" if exact else "MISSING_OR_NONPASS"})
        results[i]={"dependency_fingerprint":ref["formula_dependency_fingerprint"],
                    "reference_status":ref["status"],"gates":out}
    return {"candidate_sha":candidate,"artifact_sha256":expected_sha,
            "source":"EXACT_NAMED_OBSERVATIONS_NOT_GATE_CLOSURE","by_id":results}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive",required=True,type=Path)
    parser.add_argument("--archive-sha256",required=True)
    parser.add_argument("--candidate",required=True)
    args=parser.parse_args()
    print(json.dumps(collect(args.archive.read_bytes(),args.archive_sha256,args.candidate),sort_keys=True))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
