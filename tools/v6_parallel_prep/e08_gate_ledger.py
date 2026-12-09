"""Generate a read-only E08 evidence ledger from one pinned public CI bundle."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
import io
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
import zipfile

@dataclass(frozen=True)
class EvidencePin:
    candidate: str
    pr_head: str
    artifact_sha: str
    registry_blob: str
    plan_blob: str
    artifact_id: int
    origin: str
    tree: str | None = None

    def __post_init__(self):
        for value in (self.candidate, self.pr_head, self.registry_blob, self.plan_blob, *([self.tree] if self.tree is not None else [])):
            if not isinstance(value, str) or not re.fullmatch(r"[a-f0-9]{40}", value):
                raise ValueError("invalid pinned Git identity")
        if not isinstance(self.artifact_sha, str) or not re.fullmatch(r"[a-f0-9]{64}", self.artifact_sha):
            raise ValueError("invalid pinned artifact SHA-256")
        if type(self.artifact_id) is not int or self.artifact_id <= 0 or not isinstance(self.origin, str):
            raise ValueError("invalid pinned artifact provenance")


HISTORICAL_PIN = EvidencePin(
    candidate="cd2fad5a54c91d8d042925c06c06b8cb0ca237fd",
    pr_head="8eeab19290ae39432a5962774087fe02152a9184",
    tree="54d494ac5d6cf0540e35191dac7f56c0b09ec0be",
    artifact_sha="c96d1ca606b60dc39dcffa9e27ed26cc1d2e3f5370b64bc91c87f88cc30fce56",
    registry_blob="7872259488c76df20ad6941b16e8972551e7ea9b",
    plan_blob="9ef8e7294ccb4c352ca528fac86326d11c872047",
    origin="https://github.com/zarbopiero963-droid/futodds-/actions/runs/48114957846",
    artifact_id=16192443401,
)
PORTABLE_GATES = ("FAST", "HARD", "REGRESSION")
OPEN_GATES = ("PROPERTY", "MUTATION", "STRESS", "REAL_DATA", "INTEGRATION",
              "INDEPENDENT_GATE_REVIEW", "TOLERANCE_DOMAIN_AND_APPLICABILITY_REVIEW")
POST_E08 = ("E09", "E10", "E12", "E15")
LEGACY = {"REGISTRY_ONLY_REVIEW_REFERENCE", "REGISTRY_REFERENCE_NOT_EXECUTED"}
NODE_NAME = re.compile(r"(test_[A-Za-z0-9_]+)(?:\[(.*)\])?")
ID = re.compile(r"[A-Z]*[0-9]+")
SHA256 = re.compile(r"[0-9a-f]{64}")


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def strict_items(items):
    values = {}
    for key, value in items:
        need(key not in values, "duplicate JSON field")
        values[key] = value
    return values


def decode(raw):
    return json.loads(raw, object_pairs_hook=strict_items)


def git_blob(raw):
    return hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()


def unique(rows, key):
    index = {}
    for r in rows:
        k = r[key]
        need(type(k) is str and ID.fullmatch(k) and k not in index, "nonunique or invalid ID")
        index[k] = r
    return index


def plan_slots(raw):
    parts = re.split(r"^### V6-(E\d+)[ \t]*\n", raw.decode("utf-8"), flags=re.M)
    phases = {}
    for phase, block in zip(parts[1::2], parts[2::2], strict=True):
        if phase not in {"E08", *POST_E08}:
            continue
        lines = [line for line in block.splitlines() if line.startswith("- **Componenti:**")]
        need(len(lines) == 1, "plan scope marker is missing or ambiguous")
        ids = re.findall(r"`([A-Z]*[0-9]+)`", lines[0])
        need(ids and len(ids) == len(set(ids)) and phase not in phases, "plan ID collision")
        phases[phase] = ids
    need(set(phases) == {"E08", *POST_E08}, "missing required phase")
    return phases


def junction(raw):
    need(len(raw)<2_000_000 and b"<!DOCTYPE" not in raw and b"<!ENTITY" not in raw,
         "unexpected JUnit XML")
    root = ET.fromstring(raw)
    need(root.tag in ("testsuite","testsuites"), "invalid JUnit root")
    records, methods = {}, defaultdict(list)
    for node in root.iter("testcase"):
        module, name = node.get("classname"), node.get("name")
        need(isinstance(module,str) and isinstance(name,str), "JUnit node lacks identity")
        key = (module,name)
        need(key not in records, "duplicate exact JUnit node")
        result = ("FAILED" if any(node.find(tag) is not None for tag in ("error","failure"))
                  else "SKIPPED" if node.find("skipped") is not None else "PASSED")
        records[key] = result
        match = NODE_NAME.fullmatch(name)
        if match:
            methods[(module,match.group(1))].append((name,result))
    return records, methods


def module_name(path):
    need(re.fullmatch(r"tests/(?:[A-Za-z0-9_]+/)*[A-Za-z0-9_]+\.py",path),
         "oracle path not an exact Python test path")
    return path.removesuffix(".py").replace("/",".")


def exact_methods(module, expected, method_index, *, strict=False):
    picked = {}
    for method, count in sorted(expected.items()):
        need(re.fullmatch(r"test_[A-Za-z0-9_]+",method) and type(count) is int and count>0,
             "invalid registry counts")
        nodes = sorted(method_index.get((module,method),()))
        need(len(nodes) <= count, "named case multiplicity exceeds the pinned registry")
        if strict:
            need(len(nodes) == count and all(s=="PASSED" for _,s in nodes),
                 "unproven exact registered reference")
        if nodes:
            picked[method] = [{"node":name,"result":result} for name,result in nodes]
    return picked


def risk_and_reason(slot):
    # Triage only, not a dynamic proof of gate applicability.
    if slot.startswith(("QR","SP","SD")):
        return ("RESEARCH_CONTRACT_REVIEW",
                "Simulation, dependence, inference or experiment; review oracle assumptions and "
                "operational domain before mapping real/integration gates.")
    if slot.startswith("AN") or (slot.isdigit() and int(slot)>=181):
        return ("COMPOSITE_BOUNDARY_REVIEW",
                "Composite mathematical behavior; review independent boundaries, constraints, "
                "end-to-end relevance and source comparability.")
    if slot.isdigit() and 36<=int(slot)<=73:
        return ("PROFILE_OR_STATE_REVIEW",
                "Review profile or estimation state, numerical domain, row identities, and "
                "historical availability where applicable.")
    return ("DISTRIBUTION_OR_TIMING_REVIEW",
            "Review probability mass, tails/discontinuities, and authentic input timing where applicable.")


def historical_routes(raw, phases):
    history=unique(list(csv.DictReader(io.StringIO(raw.decode("utf-8")))),"slot_id")
    need(len(history)==511,"historical crosswalk denominator drift")
    counts=Counter(r["crosswalk"] for r in history.values())
    need(counts=={"BOTH_RECORD_INDEPENDENT":144,"REGISTRY_ONLY_REVIEW_REFERENCE":89,
                  "REGISTRY_REFERENCE_NOT_EXECUTED":33,"SPEC_DOCUMENTED":201,"UNRESOLVED":44},
         "historical crosswalk label totals drift")
    routing={}
    for sid, row in history.items():
        state=row["crosswalk"]
        if state not in LEGACY:
            continue
        # The E08 gate has ownership priority; otherwise require unique future phase.
        candidates=["E08"] if sid in phases["E08"] else [p for p in POST_E08 if sid in phases[p]]
        need(len(candidates)==1,"historical row lacks exactly one owner in pinned plan")
        routing[sid]={"phase":candidates[0],"historical_label":state,
                      "status":"ROUTED_NOT_CLOSED"}
    need(Counter(row["phase"] for row in routing.values()) ==
         {"E08":55,"E09":21,"E10":26,"E12":2,"E15":18}, "historical route totals drift")
    return history,routing


def build(registry_bytes, plan_bytes, artifact, *, pin=HISTORICAL_PIN):
    need(git_blob(registry_bytes)==pin.registry_blob and git_blob(plan_bytes)==pin.plan_blob,
         "candidate registry or plan pin differs")
    need(len(artifact)<=160_000 and sha(artifact)==pin.artifact_sha,"candidate artifact pin differs")
    phases=plan_slots(plan_bytes)
    registry=decode(registry_bytes)
    need(registry["schema"]=="futodds-v6-independent-formula-registry-v1","registry schema drift")
    entries=unique(registry["entries"],"id")
    need(len(entries)==135 and set(entries)==set(phases["E08"]), "135 registry IDs disagree with E08 plan")
    with zipfile.ZipFile(io.BytesIO(artifact)) as archive:
        manifest=decode(archive.read("v6-science-report.json"))
        walk=decode(archive.read("V6_MATH_EVIDENCE_CROSSWALK.json"))
        need(manifest["candidate_sha"]==walk["candidate_sha"]==pin.candidate and
             manifest["evidence_policy"]=="NO_CARRY_OVER_TO_A_DIFFERENT_SHA" and
             walk["certifications_added"]==0 and manifest["software_certified_this_run"]==0,
             "candidate report proof policy drift")
        proof=unique(manifest["proof"],"id")
        need(set(proof)==set(entries),"per-ID proof denominator differs")
        history,routing=historical_routes(archive.read("V6_MATH_EVIDENCE_CROSSWALK.csv"),phases)
        suite_names=("reference",*(g.lower() for g in PORTABLE_GATES))
        suite_xml={g:archive.read(g+".xml") for g in suite_names}
        for g in suite_names:
            need(sha(suite_xml[g])==manifest["suites"][g]["sha256"], "JUnit hash disagrees with report")
        indexes={g:junction(suite_xml[g]) for g in suite_names}
        named_hard=walk["named_hard_evidence"]
        need(named_hard["hard_junit_sha256"]==sha(suite_xml["hard"]),"named HARD pin mismatch")
        need(set(named_hard["slots"])=={"74","75","77"},"unexpected supplemental HARD references")
        output=[]
        for sid in phases["E08"]:
            ref=entries[sid]
            run=proof[sid]
            module=module_name(ref["oracle"])
            expected=ref["case_counts"]
            corroborated=exact_methods(module,expected,indexes["reference"][1],strict=True)
            fingerprint=run["formula_dependency_fingerprint"]
            need(SHA256.fullmatch(fingerprint) and run["id"]==sid and run["sha"]==pin.candidate
                 and run["status"]=="REFERENCE_VERIFIED"
                 and run["formula_version"]==ref["version"] and run["source"]==ref["source"]
                 and run["scope"]==ref["scope"] and run["expected_reference_cases"]==expected
                 and run["passing_reference_cases"]==expected, "named proof disagrees with exact registry")
            gates={}
            for gate in PORTABLE_GATES:
                named=exact_methods(module,expected,indexes[gate.lower()][1])
                supplemental=[]
                if gate=="HARD" and sid in named_hard["slots"]:
                    source=named_hard["slots"][sid]
                    file,node=source["nodeid"].split("::",1)
                    need(source["status"]=="HARD_CASE_PASSED" and
                         indexes["hard"][0].get((module_name(file),node))=="PASSED",
                         "supplemental exact HARD case disagrees")
                    supplemental.append(source)
                gates[gate]={"status":"OPEN_NAMED_CASES_OBSERVED" if named or supplemental
                             else "OPEN_NOT_MAPPED_TO_THIS_ID",
                             "case_module":module, "observed":named,
                             "supplemental":supplemental,
                             "junit_sha256":manifest["suites"][gate.lower()]["sha256"]}
            risk, reason=risk_and_reason(sid)
            gates.update({g:{"status":"OPEN_REVIEW_APPLICABILITY" if g=="REAL_DATA" else "OPEN_NOT_VERIFIED",
                              "reason":reason if g=="REAL_DATA" else "No independent per-ID gate closure verified."}
                          for g in OPEN_GATES})
            output.append({"id":sid,"source":ref["source"],"formula_card":ref["formula"],
                           "scope":ref["scope"],"symbol":ref["symbol"],"risk":risk,
                           "applicability_review_reason":reason,
                           "historical_label":history[sid]["crosswalk"],
                           "historical_residual_status":routing.get(sid,{}).get("status","OUTSIDE_HISTORICAL_RESIDUAL"),
                           "reference":{"status":"VERIFIED_NAMED_SYNTHETIC_AT_CANDIDATE",
                                        "suite_sha256":manifest["suites"]["reference"]["sha256"],
                                        "module":module,"case_counts":expected,"observed":corroborated,
                                        "dependency_fingerprint":fingerprint},
                           "gates":gates,"closure":"OPEN"})
    coverage={}
    for gate in PORTABLE_GATES:
        rows=[i for i in output if i["gates"][gate]["status"]=="OPEN_NAMED_CASES_OBSERVED"]
        nodes=set()
        for row in rows:
            g=row["gates"][gate]
            nodes.update((g["case_module"],node["node"]) for method in g["observed"].values() for node in method)
            nodes.update((module_name(file), node) for file,node in
                         (x["nodeid"].split("::",1) for x in g["supplemental"]))
        coverage[gate]={"ids_with_named_observations":len(rows),"unique_named_nodes":len(nodes),
                        "gates_closed":0}
    reference_nodes={(row["reference"]["module"],node["node"]) for row in output
                     for nodes in row["reference"]["observed"].values() for node in nodes}
    return {"schema":"futodds-e08-gate-ledger-audit-v1","candidate_sha":pin.candidate,
            "pr_head":pin.pr_head,"candidate_tree_pinned":pin.tree,"artifact_sha256":pin.artifact_sha,
            "origin":pin.origin,"artifact_id":pin.artifact_id,"registry_git_blob":pin.registry_blob,
            "plan_git_blob":pin.plan_blob,"scope":"PINNED_NAMED_EVIDENCE_ONLY",
            "per_id_closures":0,"public_artifact_contains_real_data_per_id_proof":False,
            "named_reference_ids":len(output),"unique_named_reference_nodes":len(reference_nodes),
            "reference_id_node_assignments":sum(sum(r["reference"]["case_counts"].values()) for r in output),
            "suite_observations_not_gate_closure":coverage,
            "historical_routing_not_certification":routing,"rows":output}


def write_index(path, ledger):
    """Export only observed/open statuses; the authoritative ledger keeps node IDs."""
    headers=["id", "closure", "reference", "reference_nodes", "risk"]
    for gate in PORTABLE_GATES:
        headers.extend([gate, gate + "_nodes"])
    headers.extend(OPEN_GATES)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer=csv.DictWriter(file, fieldnames=headers, lineterminator="\n")
        writer.writeheader()
        for row in ledger["rows"]:
            one={"id":row["id"], "closure":row["closure"], "reference":row["reference"]["status"],
                 "reference_nodes":sum(row["reference"]["case_counts"].values()), "risk":row["risk"]}
            for gate, result in row["gates"].items():
                one[gate]=result["status"]
                if gate in PORTABLE_GATES:
                    one[gate+"_nodes"]=sum(map(len,result["observed"].values()))+len(result["supplemental"])
            writer.writerow(one)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry",required=True,type=Path)
    parser.add_argument("--plan",required=True,type=Path)
    parser.add_argument("--artifact",required=True,type=Path)
    parser.add_argument("--verify",type=Path)
    parser.add_argument("--pin",type=Path,help="Reviewed immutable artifact and Git pins as JSON")
    parser.add_argument("--index",type=Path,help="Generate a concise per-ID CSV from validated evidence")
    args=parser.parse_args()
    pin=EvidencePin(**decode(args.pin.read_bytes())) if args.pin else HISTORICAL_PIN
    ledger=build(args.registry.read_bytes(),args.plan.read_bytes(),args.artifact.read_bytes(),pin=pin)
    if args.index:
        write_index(args.index, ledger)
    if args.verify:
        need(args.verify.stat().st_size<4_000_000,"ledger too large")
        need(decode(args.verify.read_bytes())==ledger,"ledger is not a reproducible snapshot")
        print(json.dumps({"verified":True,"ids":len(ledger["rows"]),"per_id_closures":0}))
    else:
        print(json.dumps(ledger,sort_keys=True,separators=(",",":")))


if __name__=="__main__":
    main()
