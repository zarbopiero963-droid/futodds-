#!/usr/bin/env python3
"""Read-only, deterministic FUTODDS 511-status projection from pinned inputs."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re

MAIN = "3d002e961d9004e39002d60457c148fca3f3bfa9"
CROSSWALK = "ac737a76efc88986317a935a31f76346d2a1a3da"
LAB_PATH = "tests/scientific/test_batch3b_independent_verification.py"
SOURCES = {
    "stages": (MAIN, "docs/v6-prematch-evidence/SCIENCE_FIVE_STAGES.csv", "28207d36c4d5670b4ee911e2fbca1d6c468183f1"),
    "crosswalk": (CROSSWALK, "docs/v6-prematch-evidence/E08_E21_DEPENDENCY_CROSSWALK.json", "1f73a8ec4e787402eb091361b13daf522c45fc3f"),
    "formula_registry": (MAIN, "docs/v6-prematch-evidence/FORMULA_REGISTRY.json", "b74d5a5461a2607b24660ca866a798aade87429a"),
    "lab_oracles": (MAIN, LAB_PATH, "38dfd837d94a612cc4ed95efbf4ed15b3e6bd73d"),
}
QUARANTINE_IDS = frozenset(("I82", "I83"))
LAB_ID = re.compile(r"(?:QR|SP|SD)[0-9]{2}")
SAFE_ID = re.compile(r"(?:[A-Z]{0,4})[0-9]{1,3}")
SAFE_PHASE = re.compile(r"E(?:0[1-9]|1[0-9]|2[01])")
SAFE_UNIT = re.compile(r"RM-PR-[0-9]{2}")
SCOPES = frozenset(("PRE_ONLY", "LIVE_DEFERRED_HISTORICAL_ONLY", "UNRESOLVED"))
MATH = {"YES_INDEPENDENT": "INDEPENDENT_REFERENCE_RECORDED",
        "YES_SYNTHETIC_UNIT": "SYNTHETIC_UNIT_RECORDED", "NO": "NOT_RECORDED", "": "UNKNOWN"}
TEST = {"YES": "TEST_RECORDED", "NO": "NOT_RECORDED", "": "UNKNOWN", "NOT_APPLICABLE": "NOT_APPLICABLE"}
CODE = {"YES": "IMPLEMENTED_RECORDED", "NO": "NOT_IMPLEMENTED_RECORDED",
        "": "UNKNOWN", "NOT_APPLICABLE": "NOT_APPLICABLE"}
OPERATION = {"NOT_ATTESTED_PREMATCH_OPERATION", "DEFERRED_LIVE"}
PREDICTIVE = {
    "predictive_training": ("TRAINED", "NOT_TRAINED"),
    "predictive_calibration": ("CALIBRATED", "NOT_CALIBRATED"),
    "predictive_validation": ("OOS_EVALUATED_PENDING_TEMPORAL_RECERTIFICATION", "NOT_VALIDATED"),
}
FIELDS = {"slot_id", "scope", "roadmap_implementation", "roadmap_validation", "math_evidence",
          "code", "software_unit", "software_hard", "software_integration", "real_data_exercised",
          "predictive_oos_certified", "operational"} | PREDICTIVE.keys()


def git_blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data,
                        usedforsecurity=False).hexdigest()


def _checked(raw, key):
    if git_blob(raw) != SOURCES[key][2]:
        raise ValueError(f"{key}: bytes differ from pinned Git blob")
    return raw.decode("utf-8-sig")


def _indexed(rows, key, kind):
    result = {}
    for row in rows:
        ident = row[key]
        if not isinstance(ident, str) or not SAFE_ID.fullmatch(ident) or ident in result:
            raise ValueError(f"{kind}: invalid or duplicate ID")
        result[ident] = row
    return result


def _mapped(value, mapping):
    if value not in mapping:
        raise ValueError("unrecognized pinned status")
    return mapping[value]


def _predictive(row, name):
    v = row[name]
    if v in ("", "NOT_APPLICABLE"):
        return v or "UNKNOWN"
    if v not in PREDICTIVE[name]:
        raise ValueError("unrecognized predictive status")
    return v


def build(stages, crosswalk, formula_registry, lab_oracles):
    """Return mutually reconciled 511 statuses; never infer a certification."""
    data = csv.DictReader(io.StringIO(_checked(stages, "stages"), newline=""))
    if not FIELDS.issubset(data.fieldnames or ()) or len(set(data.fieldnames)) != len(data.fieldnames):
        raise ValueError("stages: missing or duplicate required CSV columns")
    matrix = _indexed(data, "slot_id", "stages")
    walk = json.loads(_checked(crosswalk, "crosswalk"))
    if (walk["schema"] != "futodds-v6-execution-dependency-crosswalk-v1"
            or walk["audit_main"] != MAIN or walk["counts"]["unique_ids"] != 511):
        raise ValueError("crosswalk: unexpected base/schema/cardinality")
    plans = _indexed(walk["components"], "id", "crosswalk")
    formula = json.loads(_checked(formula_registry, "formula_registry"))
    if formula["schema"] != "futodds-v6-independent-formula-registry-v1":
        raise ValueError("formula_registry: unexpected schema")
    references = _indexed(formula["entries"], "id", "formula registry")
    oracle_text = _checked(lab_oracles, "lab_oracles")
    lab_ids = re.findall(r'^@check\("((?:QR|SP|SD)[0-9]{2})"\)$', oracle_text, re.M)
    if len(lab_ids) != len(set(lab_ids)):
        raise ValueError("lab oracle: duplicate decorator ID")
    if len(matrix) != 511 or matrix.keys() != plans.keys() or not (references.keys() | set(lab_ids)) <= matrix.keys():
        raise ValueError("source IDs do not reconcile to the same 511 catalog IDs")
    records = []
    for ident, row in matrix.items():
        plan = plans[ident]
        if row["scope"] not in SCOPES or not row["operational"] in OPERATION:
            raise ValueError("unrecognized scope or operation status")
        if not all(SAFE_UNIT.fullmatch(row[k]) for k in ("roadmap_implementation", "roadmap_validation")):
            raise ValueError("invalid roadmap unit")
        remaining = plan["remaining_phases"]
        if not isinstance(remaining, list) or not all(SAFE_PHASE.fullmatch(x) for x in remaining):
            raise ValueError("invalid remaining phase")
        quarantined = ident in QUARANTINE_IDS
        if quarantined and (not plan.get("scope_discrepancy") or row["scope"] != "LIVE_DEFERRED_HISTORICAL_ONLY"):
            raise ValueError("pinned I82/I83 deferred/quarantine evidence no longer reconciles")
        math_links = []
        if ident in references:
            math_links.append({"source": "formula_registry", "lookup": ident, "meaning": "REFERENCE_ONLY"})
        if ident in lab_ids:
            math_links.append({"source": "lab_oracles", "lookup": f'@check("{ident}")',
                               "meaning": "SYNTHETIC_REFERENCE_ONLY"})
        records.append({
            "id": ident,
            "declared_data_scope": row["scope"],
            "invocation": "QUARANTINED_BOTH_PENDING_SCOPE_AND_PIT" if quarantined
                          else "NOT_DETERMINED_BY_PROJECTION",
            "implementation": _mapped(row["code"], CODE),
            "test_evidence": {k: _mapped(row[k], TEST) for k in
                              ("software_unit", "software_hard", "software_integration", "real_data_exercised")},
            "mathematical_evidence": _mapped(row["math_evidence"], MATH),
            "math_links": math_links,
            "predictive_evidence": {**{k: _predictive(row, k) for k in PREDICTIVE},
                "oos_certification_source_status": _mapped(row["predictive_oos_certified"],
                    {"NO": "NOT_ATTESTED", "": "UNKNOWN", "NOT_APPLICABLE": "NOT_APPLICABLE"})},
            "full_scientific_certification": "NOT_ATTESTED_BY_THIS_PROJECTION",
            "git_integration": "UNKNOWN_PER_ID_NOT_ESTABLISHED_BY_SOURCES",
            "operational_source_status": row["operational"],
            "roadmap": {"implementation_unit": row["roadmap_implementation"],
                        "validation_unit": row["roadmap_validation"],
                        "remaining_phases_at_crosswalk": remaining},
            "evidence_lookup": {"stages": ident, "crosswalk": ident},
        })
    return {
        "schema": "futodds-v6-status-projection-v1",
        "sources": {key: {"commit": commit, "path": path, "git_blob_sha1": sha}
                    for key, (commit, path, sha) in SOURCES.items()},
        "catalog_rows": len(records),
        "rows": records,
    }


def select(report, selector):
    if selector not in ("all", "qr-sp", "qr-sp-sd", "quarantine"):
        raise ValueError("unknown selector")
    rows = report["rows"]
    if selector == "qr-sp":
        rows = [r for r in rows if LAB_ID.fullmatch(r["id"]) and not r["id"].startswith("SD")]
    elif selector == "qr-sp-sd":
        rows = [r for r in rows if LAB_ID.fullmatch(r["id"])]
    elif selector == "quarantine":
        rows = [r for r in rows if r["id"] in QUARANTINE_IDS]
    return {**report, "selector": selector, "selected_rows": len(rows), "rows": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in SOURCES:
        parser.add_argument("--" + key.replace("_", "-"), required=True, type=Path)
    parser.add_argument("--select", choices=("all", "qr-sp", "qr-sp-sd", "quarantine"), default="all")
    args = parser.parse_args()
    report = build(**{k: getattr(args, k).read_bytes() for k in SOURCES})
    print(json.dumps(select(report, args.select), ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
