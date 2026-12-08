"""Suggest reuse of existing FAST/HARD cases. Never closes a gate."""
import argparse
from collections import Counter
import io
import json
from pathlib import Path
import re
import zipfile

from e08_gate_ledger import decode, junction, module_name, need, sha

SHA = re.compile(r"[a-f0-9]{64}")
COMMIT = re.compile(r"[a-f0-9]{40}")
SLOT = re.compile(r"[A-Z]*[0-9]+")
MARKER = re.compile(r"^test_slot_([A-Za-z]*[0-9]+)_")
GATES = ("fast", "hard")
MAX_REGISTRY = 2_000_000
MAX_ARTIFACT = 2_000_000
MAX_MEMBER = 1_999_999


def _pinned(raw, expected, limit):
    need(type(raw) is bytes and 0 < len(raw) <= limit and SHA.fullmatch(expected)
         and sha(raw) == expected, "external evidence pin mismatch")


def _member(archive, name):
    matches = [i for i in archive.infolist() if i.filename == name]
    need(len(matches) == 1 and not matches[0].is_dir()
         and 0 < matches[0].file_size <= MAX_MEMBER, "invalid required artifact member")
    with archive.open(matches[0]) as stream:
        raw = stream.read(MAX_MEMBER + 1)
    need(len(raw) == matches[0].file_size, "artifact member size mismatch")
    return raw


def _inputs(registry, manifest, candidate):
    need(registry["schema"] == "futodds-v6-independent-formula-registry-v1",
         "unknown registry schema")
    need(manifest["candidate_sha"] == candidate
         and manifest["evidence_policy"] == "NO_CARRY_OVER_TO_A_DIFFERENT_SHA",
         "CI candidate/proof policy does not match")
    rows = registry["entries"]
    need(type(rows) is list and 0 < len(rows) <= 511
         and manifest["registered_formulas_in_this_gate"] == len(rows), "registry denominator mismatch")
    proof = {}
    for entry in manifest["proof"]:
        ident = entry["id"]
        need(type(ident) is str and SLOT.fullmatch(ident) and ident not in proof
             and entry["sha"] == candidate, "invalid or stale per-ID proof")
        proof[ident] = entry
    registered = {}
    for row in rows:
        ident = row["id"]
        need(type(ident) is str and SLOT.fullmatch(ident) and ident not in registered
             and ident in proof, "wrong or repeated registered ID")
        p = proof[ident]
        cases = row["case_counts"]
        need(p["formula_version"] == row["version"] and p["source"] == row["source"]
             and p["scope"] == row["scope"] and p["expected_reference_cases"] == cases
             and p["status"] == "REFERENCE_VERIFIED" and p["passing_reference_cases"] == cases
             and type(cases) is dict and cases
             and all(re.fullmatch(r"test_[A-Za-z0-9_]+", n)
                     and type(count) is int and count > 0 for n, count in cases.items()),
             "per-ID proof does not bind registry")
        registered[ident] = (module_name(row["oracle"]), cases)
    need(set(proof) == set(registered), "per-ID proof denominator differs")
    return registered


def suggest(registry_bytes, artifact_bytes, *, registry_sha256, artifact_sha256, candidate_sha):
    """External pins must already be obtained from the independently verified candidate."""
    need(type(candidate_sha) is str and COMMIT.fullmatch(candidate_sha), "expected exact candidate SHA")
    _pinned(registry_bytes, registry_sha256, MAX_REGISTRY)
    _pinned(artifact_bytes, artifact_sha256, MAX_ARTIFACT)
    registry = decode(registry_bytes)
    result = []
    with zipfile.ZipFile(io.BytesIO(artifact_bytes)) as archive:
        manifest = decode(_member(archive, "v6-science-report.json"))
        registered = _inputs(registry, manifest, candidate_sha)
        for gate in GATES:
            xml = _member(archive, gate + ".xml")
            suite = manifest["suites"][gate]
            require_counts = ("tests", "errors", "failures", "skipped")
            need(suite["status"] == "PASS" and
                 all(type(suite[k]) is int and suite[k] >= 0 for k in require_counts),
                 "unqualified suite metadata")
            _pinned(xml, suite["sha256"], MAX_MEMBER)
            nodes, methods = junction(xml)
            statuses = Counter(nodes.values())
            need(suite["tests"] == len(nodes) > 0 and
                 suite["errors"] == suite["failures"] == 0 and statuses["FAILED"] == 0
                 and suite["skipped"] == statuses["SKIPPED"], "suite counts do not match")
            for ident, (module, case_counts) in registered.items():
                accepted = []
                for method, count in case_counts.items():
                    observed = methods.get((module, method), ())
                    need(len(observed) <= count, "named case multiplicity exceeds registry")
                    accepted.extend((module, name) for name, state in observed if state == "PASSED")
                proposed = []
                for (other_module, name), status in nodes.items():
                    marker = MARKER.match(name)
                    if status == "PASSED" and marker and marker[1].upper() == ident and (
                            other_module, name) not in accepted:
                        proposed.append((other_module, name))
                result.append({"id": ident, "suite": gate.upper(), "junit_sha256": sha(xml),
                    "accepted_exact_observations": sorted(accepted),
                    "proposed_name_only_review": sorted(proposed), "gate_status": "OPEN"})
    priority = sorted(result, key=lambda x: (not bool(x["accepted_exact_observations"]),
                                            not bool(x["proposed_name_only_review"]),
                                            x["suite"], x["id"]))
    return {"candidate_sha": candidate_sha, "registry_sha256": registry_sha256,
            "artifact_sha256": artifact_sha256, "scope":"CASE_OBSERVATIONS_NOT_CERTIFICATION",
            "certifications_added": 0, "rows": priority}


def _local(path, bound):
    with Path(path).open("rb") as stream:
        raw = stream.read(bound + 1)
    need(len(raw) <= bound, "input exceeds byte limit")
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("registry", "artifact", "registry-sha256", "artifact-sha256", "candidate-sha"):
        parser.add_argument("--"+key, required=True)
    opt = parser.parse_args()
    result = suggest(_local(opt.registry, MAX_REGISTRY), _local(opt.artifact, MAX_ARTIFACT),
                     registry_sha256=opt.registry_sha256, artifact_sha256=opt.artifact_sha256,
                     candidate_sha=opt.candidate_sha)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
