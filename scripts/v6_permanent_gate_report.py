"""Generate exact-SHA math evidence from CI without carrying historical PASS."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
import re
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET


def test_result(path):
    if not path.is_file():
        return {"status":"NOT_RUN","tests":0,"failures":0,"errors":0,"skipped":0}
    xml=ET.parse(path).getroot()
    suites=[xml] if xml.tag=="testsuite" else list(xml.iter("testsuite"))
    counts={key:sum(int(x.attrib.get(key,"0")) for x in suites)
            for key in ("tests","failures","errors","skipped")}
    status="FAILED" if counts["failures"] or counts["errors"] else (
        "PASS" if counts["tests"] and not counts["skipped"] else "INCOMPLETE")
    return {"status":status,**counts,"sha256":sha256(path.read_bytes()).hexdigest()}


def expected_cases(entry):
    """The test module alone does not identify a reference check."""
    cases = entry.get("case_counts")
    if (type(cases) is not dict or not cases or
            any(not re.fullmatch(r"test_[a-zA-Z0-9_]+", name) or type(count) is not int
                or not 1 <= count <= 10000 for name, count in cases.items())):
        raise ValueError("Missing or invalid per-formula reference case counts")
    return cases


def reference_case_counts(entry, root):
    """Count distinct passing JUnit case identities for each nominated test."""
    expected = expected_cases(entry)
    stem = Path(entry["oracle"]).stem
    counts, names = Counter(), set()
    for case in (() if root is None else root.iter("testcase")):
        cls = case.attrib.get("classname", "").rsplit(".", 1)[-1]
        name = case.attrib.get("name", "")
        test = name.split("[", 1)[0]
        if cls != stem or test not in expected:
            continue
        if name in names:
            raise ValueError("Duplicate reference testcase evidence")
        names.add(name)
        if all(case.find(flag) is None for flag in ("skipped", "failure", "error")):
            counts[test] += 1
    return {name: counts[name] for name in expected}


def formula_dependencies(entries):
    """Dependency closure including each slot itself; a bad graph cannot pass."""
    cache, visiting = {}, set()

    def visit(slot):
        if slot in visiting:
            raise ValueError("Circular formula dependency")
        if slot in cache:
            return cache[slot]
        if slot not in entries:
            raise ValueError("Unregistered formula dependency")
        parents = entries[slot]["dependencies"]
        if (type(parents) is not list or any(type(p) is not str for p in parents)
                or len(parents) != len(set(parents))):
            raise ValueError("Invalid formula dependency declaration")
        visiting.add(slot)
        result = {slot}
        for parent in parents:
            result.update(visit(parent))
        visiting.remove(slot)
        cache[slot] = frozenset(result)
        return cache[slot]

    return {slot: visit(slot) for slot in entries}


def formula_provenance(root, entries):
    closures = formula_dependencies(entries)
    shared = {"pyproject.toml", "requirements.lock", "scripts/v6_permanent_gate_report.py"}
    hashes = {}
    paths = {}
    for slot, entry in entries.items():
        filenames = {entry["formula"], entry["oracle"], entry["symbol"].split("::", 1)[0]}
        paths[slot] = filenames
        for filename in filenames | shared:
            if filename not in hashes:
                p = (root / filename).resolve()
                if not p.is_relative_to(root) or not p.is_file():
                    raise ValueError("Invalid formula provenance path")
                hashes[filename] = sha256(p.read_bytes()).hexdigest()
    proof = {}
    for slot, closure in closures.items():
        filenames = shared.union(*(paths[parent] for parent in closure))
        files = {path: hashes[path] for path in sorted(filenames)}
        references = {parent: entries[parent] for parent in sorted(closure)}
        encoded = json.dumps({"files": files, "references": references}, sort_keys=True,
                             separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        proof[slot] = {"dependency_closure": sorted(closure - {slot}), "input_hashes": files,
                       "formula_dependency_fingerprint": sha256(encoded).hexdigest()}
    return proof


def emit(root,evidence,expected_sha):
    sha=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip()
    if sha!=expected_sha:
        raise ValueError("CI did not test the nominated Git SHA")
    registry=json.loads((root/"docs/v6-prematch-evidence/FORMULA_REGISTRY.json").read_bytes())
    with (root/"docs/v6-prematch-evidence/SCIENCE_FIVE_STAGES.csv").open(newline="",encoding="utf-8") as file:
        slots=list(csv.DictReader(file))
    with (root/"docs/v6-prematch-evidence/V6_UNITS_EVIDENCE.csv").open(newline="",encoding="utf-8") as file:
        roadmap=list(csv.DictReader(file))
    all_ids={s["slot_id"] for s in slots}
    entries={x["id"]:x for x in registry["entries"]}
    if (len(all_ids)!=511 or len(slots)!=511 or len(roadmap)!=50
            or len(entries)!=len(registry["entries"]) or not entries.keys()<=all_ids):
        raise ValueError("Invalid certification inventory")
    suites={name:test_result(evidence/f"{name}.xml") for name in ("reference","fast","hard","regression")}
    xml=evidence/"reference.xml"
    reference_xml=ET.parse(xml).getroot() if xml.is_file() else None
    proof=[]
    provenance = formula_provenance(root, entries)
    for key,entry in entries.items():
        expected = expected_cases(entry)
        observed = reference_case_counts(entry, reference_xml)
        status=("REFERENCE_VERIFIED" if suites["reference"]["status"]=="PASS" and
                observed == expected else "NOT_VERIFIED")
        proof.append({"id":key,"formula_version":entry["version"],"status":status,
                      "scope":entry["scope"],"source":entry["source"],"sha":sha,**provenance[key],
                      "expected_reference_cases":expected,"passing_reference_cases":observed})
    return {"candidate_sha":sha,"evidence_policy":"NO_CARRY_OVER_TO_A_DIFFERENT_SHA",
            "slots":511,"units":50,"historical_code_implemented":sum(r["code"]=="YES" for r in slots),
            "registered_formulas_in_this_gate":len(entries),
            "independent_reference_verified_this_run":sum(r["status"]=="REFERENCE_VERIFIED" for r in proof),
            "software_certified_this_run":0,
            "historical_real_data_exercised":sum(r["real_data_exercised"]=="YES" for r in slots),
            "historical_predictive_certified":sum(r["predictive_oos_certified"]=="YES" for r in slots),
            "historical_units_completed":sum(r["actual_status"]=="COMPLETED" for r in roadmap),
            "unresolved_slots":[{"id":r["slot_id"],"reason":r["unresolved_reason"]} for r in slots if r["unresolved_reason"]],
            "operational_state_counts":dict(Counter(r["operational"] for r in slots)),
            "regression_failures":suites["regression"]["failures"]+suites["regression"]["errors"],
            "suites":suites,"proof":proof}


def reference_paths(root):
    registry = json.loads((root / "docs/v6-prematch-evidence/FORMULA_REGISTRY.json").read_bytes())
    for entry in registry["entries"]:
        expected_cases(entry)
    paths = sorted({entry["oracle"] for entry in registry["entries"]})
    if not paths or any(
        not (root / path).resolve().is_relative_to(root / "tests")
        or not path.startswith("tests/")
        or not path.endswith(".py")
        or not (root / path).is_file()
        for path in paths
    ):
        raise ValueError("Invalid or empty mathematical reference suite")
    return paths


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence",type=Path,required=True)
    parser.add_argument("--sha",required=True)
    parser.add_argument("--run-reference",action="store_true")
    opts=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    if opts.run_reference:
        sha=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip()
        if sha!=opts.sha:
            raise ValueError("Reference suite must examine the nominated Git SHA")
        opts.evidence.mkdir(parents=True,exist_ok=True)
        raise SystemExit(subprocess.call([
            sys.executable,"-m","pytest","-q",
            f"--junitxml={opts.evidence.resolve() / 'reference.xml'}",*reference_paths(root),
        ],cwd=root))
    result=emit(root,opts.evidence,opts.sha)
    opts.evidence.mkdir(parents=True,exist_ok=True)
    (opts.evidence/"v6-science-report.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    # Keep the byte-pinned workflow unchanged. Its existing artifact step
    # already verifies the checkout and runs regardless of the suite outcomes.
    from v6_math_evidence_crosswalk import emit as emit_historical_crosswalk
    emit_historical_crosswalk(root, opts.evidence, result["candidate_sha"])
    if (any(s["status"]!="PASS" for s in result["suites"].values()) or
            result["independent_reference_verified_this_run"] != result["registered_formulas_in_this_gate"]):
        raise SystemExit("Required evidence missing, incomplete, or failing")


if __name__=="__main__":
    main()
