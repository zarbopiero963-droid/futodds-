"""Prepare the ID21/22 group pending review; does not issue certification."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

from e08_batch_certificates import group_eval
from collect_e08_group_ci import collect, suite_rows

CI="f490a2c450d5eedda79e68e535942844d79b01d6"
HEAD="dafa0e9779cfc3d8b93591f7d8ac54b972986190"
F="e08-id21-id22-shared-delivery"
H="f2a25505d5b26687e99882aa373ee4c41ef1f2f566b4f725dce703200d3ba4a9"

def _hash(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home",type=Path,required=True)
    parser.add_argument("--original",type=Path,required=True)
    parser.add_argument("--ci-zip",type=Path,required=True)
    parser.add_argument("--ci-sha256",required=True)
    a=parser.parse_args()
    home=a.home.resolve()
    data=home/"private-artifacts"
    data.mkdir(mode=0o700,exist_ok=True)
    if data.is_symlink() or data.stat().st_mode&0o077:raise ValueError("private artefacts directory required")
    def add(p):
        h=_hash(p)
        dest=data/h
        if not dest.exists():
            shutil.copyfile(p,dest)
            dest.chmod(0o600)
        elif _hash(dest)!=h:
            raise ValueError("pre-existing artifact differs")
        return h
    observed=collect(a.ci_zip.read_bytes(),a.ci_sha256,CI)
    archive=add(a.ci_zip)
    raw=a.original/"shared_aggregate.json"
    real=json.loads(raw.read_bytes())
    reuse=json.loads((home/"ID21_22_EXACT_REUSE.json").read_bytes())
    if not (real["receipt_sha256"]==H==reuse["receipt_sha256"]==_hash(a.original/"private/shared_receipt.json")
            and real["pins"]==reuse["pins"] and real["summary"]==reuse["summary"]
            and real["archive_io_this_run"]["shared_parquet_scans"]==1
            and not any(reuse["archive_io_this_run"].values())
            and real["summary"]["shared_chunks"]==3767
            and all(real["summary"]["ID"+i]["status"]=="PASS" for i in ("21","22"))):
        raise ValueError("archival replay/reuse identity changed")
    for p,want in real["pins"]["native_module_blobs"].items():
        local=(home/("exact/src/futodds/science/"+p+".py")).read_bytes()
        if hashlib.sha1(f"blob {len(local)}\0".encode()+local).hexdigest()!=want:raise ValueError("scope blob drift")
    x=add(raw)
    y=add(home/"ID21_22_RUNTIME_TRACE.json")
    rebind={"previous_data_receipt":H,"candidate_sha":CI,"head":HEAD,
            "carried_verified_runtime_blobs":real["pins"]["native_module_blobs"],
            "one_pass_original_aggregate_sha256":x,"reuse_report_sha256":add(home/"ID21_22_EXACT_REUSE.json"),
            "note":"Explicit, reviewer-approved reuse across unchanged executed runtime and pinned receipt; no new archive decode or inferred science gate"}
    reb=home/"ID21_22_DATA_REBIND.json"
    reb.write_text(json.dumps(rebind,indent=2,sort_keys=True)+"\n")
    add(reb)
    with zipfile.ZipFile(a.ci_zip) as z:
        report=json.loads(z.read("v6-science-report.json"))
        if any(v["status"]!="PASS" for v in report["suites"].values()):raise ValueError("incomplete exact CI")
        by_suite={n:suite_rows(z.read(n+".xml")) for n in ("fast","hard","regression","reference")}
    props="tests.scientific.test_e08_score_grid_properties"
    base="tests.unit.test_v6_score_grid_e08_reference"
    def required(suite,module,method,nodes=None):
        hits=by_suite[suite][module,method]
        if nodes is not None:hits=[(node,ok) for node,ok in hits if node in nodes]
        if not hits or not all(ok for _,ok in hits):raise ValueError("missing exact applicable case")
        if nodes is not None and {node for node,ok in hits}!=nodes:raise ValueError("named CI node missing")
    for suite in ("reference","hard","regression"):
        required(suite,base,"test_discrete_projections_against_replicated_atoms")
    for prop in ("test_e08_dyadic_transpose_and_raw_tail_19_22","test_e08_dyadic_grid_numeric_stress_19_22"):
        required("hard",props,prop)
    assignments=[]
    for slot,mut in (("21","reversed-difference"),("22","dropped-tail")):
        v=observed["by_id"][slot]
        if v["reference_status"]!="REFERENCE_VERIFIED" or any(g["status"]!="NAMED_OBSERVED" for g in v["gates"]):
            raise ValueError("new runtime integration case absent from CI")
        required("hard",props,"test_e08_dyadic_grid_rejects_named_mutation",
                 {f"test_e08_dyadic_grid_rejects_named_mutation[{slot}-{mut}]"})
        contract=add(home/("ID"+slot+"_SCOPE.md"))
        common={"id":slot,"candidate_sha":CI,"dependency_fingerprint":v["dependency_fingerprint"],"producer_id":"E08-execution"}
        states={
            "CALCULATION":(archive,"Native finite grid cross-layer named assertions"),
            "MATH_REFERENCE":(archive,"test_discrete_projections_against_replicated_atoms"),
            "FAST":(archive,"Two specific positive/fixture factory boundary FAST observations"),
            "HARD":(archive,"Specific signed or exact point raw and edge HARD cases"),
            "REGRESSION":(archive,"Regression of registered reference and scoped factory routes"),
            "REAL_DATA":(_hash(reb),"Bound unchanged runtime receipt across exact matched blobs, actual historical replay not predictions"),
            "PROPERTY":(archive,"test_e08_dyadic_transpose_and_raw_tail_19_22"),
            "MUTATION":(archive,"Named compiled mutant "+mut),
            "STRESS":(archive,"257-square dyadic grid and exact point/index coverage where applicable"),
            "INTEGRATION":(y,"Exercised native factory and offline QA library route, not app/production"),
            "TOLERANCE_DOMAIN_AND_APPLICABILITY_REVIEW":(contract,"Approved finite-grid scope and 2e-15 arithmetic tolerance"),
        }
        ev=[{**common,"gate":g,"status":"PASS","proof_scope":"CLOSED_GATE","artifact_sha256":pin,"test_or_audit":name}
            for g,(pin,name) in states.items()]
        ev += [{**common,"gate":g,"status":"NOT_APPLICABLE","contract_sha256":contract,
                "reason":"Deterministic finite-grid projection; no fitted predictions or out-of-sample target"}
               for g in ("TRAINING","CALIBRATION","OOS")]
        assignments.append({"profile":{"id":slot,"kind":"ISOLATED_DETERMINISTIC","contract_sha256":contract},
                            "candidate":CI,"fingerprint":v["dependency_fingerprint"],"evidence":ev})
    job={"candidate":CI,"independent_reviewers":["E08-independent-ID21-22"],"assignments":assignments}
    result=group_eval(assignments,CI,job["independent_reviewers"])
    if any(v["open_gates"]!=["INDEPENDENT_GATE_REVIEW"] for v in result.values()):
        raise ValueError("not ready for grouped review")
    for name,payload in (("ID21_22_BATCH_INPUT.json",job),("ID21_22_CI_NAMED.json",observed),
                         ("ID21_22_PENDING_REVIEW.json",result)):
        (home/name).write_text(json.dumps(payload,indent=2,sort_keys=True)+"\n")
    print(json.dumps({i:{"bundle_sha256":r["bundle_sha256"],"dependency_fingerprint":r["dependency_fingerprint"]}
                      for i,r in result.items()},sort_keys=True))

if __name__=="__main__":
    main()
