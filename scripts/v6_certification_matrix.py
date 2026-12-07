"""Generate the five-stage ledger without promoting tests into certifications."""
import argparse
import csv
import json
from pathlib import Path


def generate(root):
    root=Path(root)
    with (root/"docs/SCIENTIFIC_TRACEABILITY.csv").open(newline="",encoding="utf-8") as file:
        trace=list(csv.DictReader(file))
    matrix=json.loads((root/"docs/PR_MATRIX.json").read_bytes())["pull_requests"]
    catalog_data=json.loads((root/"src/futodds/science/data/catalog_511.json").read_bytes())
    catalog=catalog_data["slots"]
    resolution=catalog_data.get("policy",{}).get("unresolved_resolution")
    ids=[] if resolution is None else resolution["authorized_slot_ids"]
    authorized={str(sid) for sid in ids}
    if resolution is not None and (len(ids)!=44 or len(authorized)!=44):
        raise ValueError("Invalid authorized resolution inventory")
    order={str(row["slot_id"]):idx for idx,row in enumerate(catalog)}
    expected=set(order)
    if not authorized <= expected:
        raise ValueError("Resolution authority points outside the 511-slot catalog")
    units={f"RM-PR-{k:02d}" for k in range(1,51)}
    if ({r["slot_id"] for r in trace}!=expected or {str(r["slot_id"]) for r in catalog}!=expected
            or "" in expected or len(expected)!=511 or len(trace)!=511 or len(catalog)!=511 or len(matrix)!=50
            or {r["roadmap_id"] for r in matrix}!=units):
        raise ValueError("Catalog, traceability or V6 roadmap denominator drift")
    e01=json.loads((root/"docs/science/verification/E01_SYNTHETIC_EVIDENCE.json").read_bytes())
    if (e01.get("schema")!="E01_SYNTHETIC_EVIDENCE_V1"
            or set(e01.get("batches",{}))!={"3A","3B","3C"}
            or e01.get("overlap_with_concordant_historical")!=0
            or e01.get("certification_promotions")!=0):
        raise ValueError("Invalid E01 evidence manifest")
    e01_ids=[sid for group in e01["batches"].values() for sid in group]
    e01_slots=set(e01_ids)
    if len(e01_ids)!=23 or len(e01_slots)!=23 or not e01_slots <= expected:
        raise ValueError("E01 synthetic evidence inventory drift")
    by_id={row["slot_id"]:row for row in trace}
    if any(by_id[sid]["mathematics_verified"]!="YES_SYNTHETIC_UNIT" for sid in e01_slots):
        raise ValueError("E01 fixture evidence must not change the math certification ledger")
    out=[]
    for r in sorted(trace,key=lambda row:order[row["slot_id"]]):
        pr_impl,pr_validation=r["implementation_roadmap_id"],r["validation_roadmap_id"]
        if pr_impl not in units or pr_validation not in units:
            raise ValueError("Unassigned science slot")
        scope=r["live_scope"]
        operational=("DEFERRED_LIVE" if scope.startswith("LIVE") else "NOT_ATTESTED_PREMATCH_OPERATION")
        out.append({
            "slot_id":r["slot_id"], "scope":scope, "roadmap_implementation":pr_impl, "roadmap_validation":pr_validation,
            "math_evidence":r["mathematics_verified"],"code":r["code_implemented"],
            "software_unit":r["unit_tested"],"software_hard":r["hard_tested"],"software_integration":r["integration_tested"],
            "real_data_exercised":r["real_data_tested"],
            "predictive_training":r["training_status"],"predictive_calibration":r["calibration_status"],
            "predictive_oos_certified":r["scientifically_validated_oos"],"predictive_validation":r["validation_status"],
            "operational":operational,"unresolved_reason":r["unresolved_reason"],
            "resolution_authority":"SEARCH_THEN_REPLACE_IF_UNRECOVERABLE" if r["slot_id"] in authorized else "",
            "e01_reference":"SYNTHETIC_REFERENCE_ONLY" if r["slot_id"] in e01_slots else "",
        })
    return out, sorted(matrix,key=lambda row:row["roadmap_id"])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument("--out",type=Path,required=True)
    opt=parser.parse_args()
    slots,units=generate(opt.root)
    opt.out.mkdir(parents=True,exist_ok=True)
    for filename, rows in (("SCIENCE_FIVE_STAGES.csv",slots),("V6_UNITS_EVIDENCE.csv",[
        {k:u[k] for k in ("roadmap_id","github_pr","actual_status","title","dependencies","required_evidence")}
        for u in units])):
        with (opt.out/filename).open("w",newline="",encoding="utf-8") as file:
            writer=csv.DictWriter(file,fieldnames=list(rows[0]),lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__=="__main__":
    main()
