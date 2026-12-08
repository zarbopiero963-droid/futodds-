"""Synthetic E20 release-candidate crosswalk. Never signs or certifies a release."""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import re
import sys

GATES = frozenset({"FAST", "HARD", "REGRESSION", "REAL_DATA", "FULL_STRICT_DATA",
                   "INTEGRATION", "E2E", "INSTALL_RESTORE", "INDEPENDENT_REVIEW"})
PLAN_FIELDS = {"scope", "gate_criteria"}
AUDIT_FIELDS = {"scope", "candidate_commit", "candidate_tree", "artifact_sha256", "entries"}
ENTRY_FIELDS = {"gate", "candidate_commit", "candidate_tree", "criteria_sha256",
                "evidence_sha256", "synthetic_outcome"}
SHA256 = re.compile(r"[0-9a-f]{64}")
GIT_SHA = re.compile(r"[0-9a-f]{40}")
MAX_BYTES = 16_384


class CrosswalkError(ValueError):
    """Invalid crosswalk or pin."""


def _digest(value, pattern):
    return type(value) is str and pattern.fullmatch(value) and any(c != "0" for c in value)


def _closed(record, fields):
    if type(record) is not dict or set(record) != fields:
        raise CrosswalkError("unexpected evidence fields")


def plan_digest(plan):
    return hashlib.sha256(json.dumps(plan, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=True, allow_nan=False).encode()).hexdigest()


def reconcile(plan, audit, *, expected_commit, expected_tree, expected_plan_sha256,
              expected_artifact_sha256):
    """Cross-reference immutable identifiers supplied by the caller, not a local tree scan."""
    _closed(plan, PLAN_FIELDS)
    _closed(audit, AUDIT_FIELDS)
    if plan["scope"] != "SYNTHETIC_E20_PLAN" or audit["scope"] != "SYNTHETIC_E20_AUDIT":
        raise CrosswalkError("synthetic evidence only")
    for value, regex in ((expected_commit, GIT_SHA), (expected_tree, GIT_SHA),
                         (expected_plan_sha256, SHA256), (expected_artifact_sha256, SHA256)):
        if not _digest(value, regex):
            raise CrosswalkError("invalid expected pin")
    if not hmac.compare_digest(expected_plan_sha256, plan_digest(plan)):
        raise CrosswalkError("criteria plan pin mismatch")
    if (audit["candidate_commit"] != expected_commit or audit["candidate_tree"] != expected_tree
            or audit["artifact_sha256"] != expected_artifact_sha256):
        raise CrosswalkError("candidate identity or release artifact mismatch")
    criteria = plan["gate_criteria"]
    _closed(criteria, GATES)
    if not all(_digest(pin, SHA256) for pin in criteria.values()):
        raise CrosswalkError("criterion pin")
    if len(set(criteria.values())) != len(GATES):
        raise CrosswalkError("each gate needs a distinct criterion pin")
    rows = audit["entries"]
    if type(rows) is not list or len(rows) > len(GATES):
        raise CrosswalkError("entry count")
    indexed, evidence_pins = {}, set()
    for row in rows:
        _closed(row, ENTRY_FIELDS)
        gate = row["gate"]
        if type(gate) is not str or gate not in GATES or gate in indexed:
            raise CrosswalkError("unknown or duplicate gate")
        if (row["candidate_commit"] != expected_commit or row["candidate_tree"] != expected_tree
                or row["criteria_sha256"] != criteria[gate]):
            raise CrosswalkError("stale candidate or wrong criterion")
        outcome, evidence = row["synthetic_outcome"], row["evidence_sha256"]
        if outcome not in ("FIXTURE_MATCHED", "FIXTURE_FINDING", "NOT_RUN"):
            raise CrosswalkError("synthetic outcomes only")
        if outcome == "NOT_RUN":
            if evidence is not None:
                raise CrosswalkError("unexecuted gate cannot assert an evidence pin")
        elif not _digest(evidence, SHA256) or evidence in evidence_pins:
            raise CrosswalkError("missing or reused evidence pin")
        else:
            evidence_pins.add(evidence)
        indexed[gate] = outcome
    statuses = {gate: indexed.get(gate, "NOT_REPORTED") for gate in sorted(GATES)}
    open_gates = [gate for gate, status in statuses.items() if status != "FIXTURE_MATCHED"]
    return {"scope": "SYNTHETIC_CROSSWALK_ONLY", "gate_statuses": statuses, "open_gates": open_gates,
            "independent_review_verified": False, "artifact_bytes_verified": False,
            "release_authorized": False, "publication_gate": "E21_REQUIRED"}


def demo():
    def pin(value):
        return hashlib.sha256(("SYNTHETIC:" + value).encode()).hexdigest()
    plan = {"scope": "SYNTHETIC_E20_PLAN",
            "gate_criteria": {gate: pin("criteria/" + gate) for gate in sorted(GATES)}}
    commit, tree = "a" * 40, "b" * 40
    artifact = pin("bundle")
    audit = {"scope": "SYNTHETIC_E20_AUDIT", "candidate_commit": commit,
             "candidate_tree": tree, "artifact_sha256": artifact, "entries": [
        {"gate": gate, "candidate_commit": commit, "candidate_tree": tree,
         "criteria_sha256": plan["gate_criteria"][gate],
         "evidence_sha256": pin("evidence/" + gate) if gate != "INDEPENDENT_REVIEW" else None,
         "synthetic_outcome": "FIXTURE_MATCHED" if gate != "INDEPENDENT_REVIEW" else "NOT_RUN"}
        for gate in sorted(GATES)
    ]}
    return plan, audit, {"expected_commit": commit, "expected_tree": tree,
                         "expected_plan_sha256": plan_digest(plan),
                         "expected_artifact_sha256": artifact}


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise CrosswalkError("duplicate JSON field")
        result[key] = value
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--demo", action="store_true")
    source.add_argument("--stdin", action="store_true")
    for flag in ("commit", "tree", "plan-sha256", "artifact-sha256"):
        parser.add_argument("--expected-" + flag)
    args = parser.parse_args(argv)
    try:
        if args.demo:
            plan, audit, pins = demo()
        else:
            body = sys.stdin.buffer.read(MAX_BYTES + 1)
            if len(body) > MAX_BYTES:
                raise CrosswalkError("input byte limit")
            raw = json.loads(body.decode("utf-8"), object_pairs_hook=_pairs)
            _closed(raw, {"plan", "audit"})
            plan, audit = raw["plan"], raw["audit"]
            pins = {k: v for k, v in vars(args).items() if k.startswith("expected_")}
        print(json.dumps(reconcile(plan, audit, **pins), sort_keys=True))
    except (ValueError, RecursionError):
        print("Invalid offline audit crosswalk.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
