"""Reconcile scientific evidence labels by slot ID without promoting any slot."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess

REGISTRY = "docs/science/MASTER_SCIENTIFIC_FORMULA_REGISTRY.csv"
TRACE = "docs/SCIENTIFIC_TRACEABILITY.csv"
MATRIX = "docs/v6-prematch-evidence/SCIENCE_FIVE_STAGES.csv"
SLOTS = 511
REF = re.compile(r"\btests/[A-Za-z0-9_/-]+\.py\b")


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def keyed(rows):
    by_id = {}
    for row in rows:
        ident = row["slot_id"]
        if not re.fullmatch(r"[A-Za-z0-9]{1,12}", ident) or ident in by_id:
            raise ValueError(f"Invalid or duplicate scientific slot: {ident}")
        by_id[ident] = row
    if len(by_id) != SLOTS:
        raise ValueError("Unexpected scientific denominator")
    return by_id


def crosswalk(registry, trace, matrix, root):
    root = Path(root)
    documented, technical, stages = map(keyed, (registry, trace, matrix))
    if documented.keys() != stages.keys() or documented.keys() != technical.keys():
        raise ValueError("Different scientific slot IDs")
    output = []
    for sid, stage in stages.items():
        doc, tech = documented[sid], technical[sid]
        math = doc["math_equivalence_state"]
        evidence = stage["math_evidence"]
        if evidence != tech["mathematics_verified"]:
            raise ValueError(f"Recorded five-stage math differs from traceability: {sid}")
        if (math not in {"VERIFIED_INDEPENDENT", "SPEC_DOCUMENTED", "UNRESOLVED"}
                or evidence not in {"YES_INDEPENDENT", "YES_SYNTHETIC_UNIT", "NO"}):
            raise ValueError(f"Unknown evidence status: {sid}")
        if (math == "UNRESOLVED") != (stage["code"] == "NO"):
            raise ValueError(f"Unresolved and implementation flags disagree: {sid}")
        recorded = doc["independent_reference_method"].strip()
        stale = not recorded or recorded.upper() in {"NOT_YET_EXECUTED","NOT_RUN","NO"}
        if math == "VERIFIED_INDEPENDENT" and stale:
            result = "REGISTRY_REFERENCE_NOT_EXECUTED"
        elif math == "VERIFIED_INDEPENDENT" and evidence == "YES_INDEPENDENT":
            result = "BOTH_RECORD_INDEPENDENT"
        elif math == "VERIFIED_INDEPENDENT":
            result = "REGISTRY_ONLY_REVIEW_REFERENCE"
        elif evidence == "YES_INDEPENDENT":
            result = "TRACE_ONLY_REVIEW_REFERENCE"
        else:
            result = math
        test_paths = sorted(set(REF.findall(tech["pr9_unit_test_evidence"] + " " + doc["math_max_abs_error"])))
        output.append({"slot_id":sid,"registry_status":math,"trace_status":evidence,
                       "registry_batch":doc["verification_batch"],"crosswalk":result,
                       "test_paths_recorded":";".join(p for p in test_paths if (root/p).is_file()),
                       "test_paths_missing":";".join(p for p in test_paths if not (root/p).is_file()),
                       "hard":stage["software_hard"],"real_data":stage["real_data_exercised"],
                       "oos_certified":stage["predictive_oos_certified"]})
    return output


def emit(root, out, sha):
    paths = [root/p for p in (REGISTRY,TRACE,MATRIX)]
    rows = crosswalk(*(read_csv(path) for path in paths), root)
    out.mkdir(parents=True, exist_ok=True)
    with (out/"V6_MATH_EVIDENCE_CROSSWALK.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    summary = {"kind":"LABEL_CROSSWALK_NOT_CERTIFICATION", "candidate_sha":sha, "slots":len(rows),
               "registry":dict(Counter(r["registry_status"] for r in rows)),
               "trace":dict(Counter(r["trace_status"] for r in rows)),
               "crosswalk":dict(Counter(r["crosswalk"] for r in rows)),
               "input_sha256":{str(p.relative_to(root).as_posix()):hashlib.sha256(p.read_bytes()).hexdigest()
                               for p in paths},
               "certifications_added":0}
    (out/"V6_MATH_EVIDENCE_CROSSWALK.json").write_text(
        json.dumps(summary, sort_keys=True, indent=2)+"\n", encoding="utf-8", newline="\n")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--sha",required=True)
    options = parser.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", options.sha):
        parser.error("Exact candidate SHA required")
    root = Path(__file__).resolve().parents[1]
    actual = subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()
    if actual != options.sha:
        parser.error("Exact candidate SHA does not match the checkout")
    print(json.dumps(emit(root, options.out, options.sha), sort_keys=True))
