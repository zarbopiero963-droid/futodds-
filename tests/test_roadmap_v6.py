"""Consistency tests for ROADMAP MASTER V6 (PRE-MATCH ONLY)."""
from __future__ import annotations

import csv
import json
from collections import defaultdict, deque
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
CATALOG = ROOT / "src/futodds/science/data/catalog_511.json"

MANDATORY_FIELDS = [
    "roadmap_id",
    "github_pr",
    "title",
    "objective",
    "technical_description",
    "dependencies",
    "scientific_components",
    "inputs_and_sources",
    "expected_outputs",
    "files_and_modules",
    "required_tests",
    "acceptance_criteria",
    "security_requirements",
    "required_evidence",
    "merge_conditions",
    "actual_status",
]
ALLOWED_STATUS = {
    "COMPLETED",
    "PARTIALLY_COMPLETED",
    "IN_PROGRESS",
    "NOT_STARTED",
    "CODEX_OWNED_IN_PROGRESS",
}
CERT_STATES = {
    "UNRESOLVED",
    "CATALOGUED",
    "COMPUTABLE",
    "IMPLEMENTED",
    "UNIT_TESTED",
    "HARD_TESTED",
    "REAL_DATA_TESTED",
    "INTEGRATION_TESTED",
    "SCIENTIFICALLY_VALIDATED",
    "OOS_EVALUATED_PENDING_TEMPORAL_RECERTIFICATION",
}
POLICY_UNRESOLVED = {
    "108", "110", "111", "112", "114", "116",
    "128", "129", "130", "131", "132", "133", "134", "135", "136", "137", "138",
    "145", "146", "147", "148", "149", "150",
    "176", "192", "193",
    "233", "234", "235", "236", "237", "238", "239", "240", "241", "242", "243",
    "244", "245", "246", "247", "248", "249", "250",
}


def _load_matrix():
    return json.loads((DOCS / "PR_MATRIX.json").read_text(encoding="utf-8"))


def _load_graph():
    return json.loads((DOCS / "DEPENDENCY_GRAPH.json").read_text(encoding="utf-8"))


def _load_trace():
    with (DOCS / "SCIENTIFIC_TRACEABILITY.csv").open(newline="") as f:
        return list(csv.DictReader(f))


def _load_catalog():
    return json.loads(CATALOG.read_text(encoding="utf-8"))


def test_pr_matrix_has_fifty_prs_and_mandatory_fields():
    matrix = _load_matrix()
    prs = matrix["pull_requests"]
    assert len(prs) == 50
    ids = [p["roadmap_id"] for p in prs]
    assert ids == [f"RM-PR-{i:02d}" for i in range(1, 51)]
    assert matrix["mandatory_fields"] == MANDATORY_FIELDS
    for p in prs:
        for field in MANDATORY_FIELDS:
            assert field in p, f"{p.get('roadmap_id')} missing {field}"
            value = p[field]
            if field == "github_pr":
                assert value is None or (isinstance(value, str) and value.startswith("#") and value[1:].isdigit())
                continue
            if field in {"dependencies", "scientific_components"}:
                assert isinstance(value, list), f"{p['roadmap_id']}.{field} must be a list"
                continue
            assert isinstance(value, str) and value.strip(), f"{p['roadmap_id']}.{field} is empty"
        assert p["actual_status"] in ALLOWED_STATUS
        for dep in p["dependencies"]:
            assert dep in ids and dep != p["roadmap_id"]


def test_dependency_graph_is_valid_dag():
    graph = _load_graph()
    matrix = _load_matrix()
    prs = matrix["pull_requests"]
    node_ids = [n["id"] for n in graph["nodes"]]
    assert len(node_ids) == 50
    assert node_ids == [f"RM-PR-{i:02d}" for i in range(1, 51)]
    assert graph["acyclic"] is True
    expected_edges = {(d, p["roadmap_id"]) for p in prs for d in p["dependencies"]}
    actual_edges = {(e["from"], e["to"]) for e in graph["edges"]}
    assert actual_edges == expected_edges
    for src, dst in actual_edges:
        assert src in node_ids and dst in node_ids

    children = defaultdict(list)
    indeg = {i: 0 for i in node_ids}
    for src, dst in actual_edges:
        children[src].append(dst)
        indeg[dst] += 1
    q = deque([i for i in node_ids if indeg[i] == 0])
    order = []
    remaining = dict(indeg)
    while q:
        u = q.popleft()
        order.append(u)
        for v in children[u]:
            remaining[v] -= 1
            if remaining[v] == 0:
                q.append(v)
    assert len(order) == 50, f"cycle detected, only {len(order)} nodes ordered"
    assert set(graph["topological_order"]) == set(node_ids)
    assert len(graph["critical_path"]) >= 2
    assert graph["critical_path"][0] in node_ids
    assert graph["critical_path"][-1] == "RM-PR-50"


def test_scientific_traceability_matches_catalog_511():
    catalog = _load_catalog()
    rows = _load_trace()
    matrix = _load_matrix()
    pr_ids = {p["roadmap_id"] for p in matrix["pull_requests"]}

    assert len(rows) == 511
    catalog_ids = [s["slot_id"] for s in catalog["slots"]]
    row_ids = [r["slot_id"] for r in rows]
    assert row_ids == catalog_ids

    unresolved_rows = [r for r in rows if r["technical_status"] == "UNRESOLVED"]
    unresolved_ids = {r["slot_id"] for r in unresolved_rows}
    assert unresolved_ids == POLICY_UNRESOLVED
    assert len(unresolved_rows) == 44
    for r in unresolved_rows:
        assert not (r.get("name") or "").strip()
        assert r["certification_state"] == "UNRESOLVED"
        assert r["unresolved_reason"].strip()
        assert "invent" in r["unresolved_reason"].lower() or "inventare" in r["unresolved_reason"].lower()
        assert r["implementation_roadmap_id"] in pr_ids
        assert r["validation_roadmap_id"] in pr_ids
        assert r["scientifically_validated_oos"] == "NO"
        assert r["training_status"] == "NOT_TRAINED"

    for r in rows:
        assert r["certification_state"] in CERT_STATES
        assert r["implementation_roadmap_id"] in pr_ids
        assert r["validation_roadmap_id"] in pr_ids
        if r["technical_status"] != "UNRESOLVED":
            assert r["implementation_roadmap_id"]
            assert r["validation_roadmap_id"]
        # Honest certification: implementation is not scientific validation.
        # TRAINED / VALIDATED is allowed only with an explicit walk-forward
        # artifact pointer. VALIDATED means OOS metrics were *measured*, not
        # that the lab is certified superior to Futodds.
        if r["technical_status"] == "IMPLEMENTED":
            evidence = (r.get("pr9_unit_test_evidence") or "") + " " + (r.get("unresolved_reason") or "")
            trained = r["training_status"] == "TRAINED"
            pending = "OOS_EVALUATED_PENDING_TEMPORAL_RECERTIFICATION"
            validated = r["validation_status"] in {"VALIDATED", pending}
            if trained or validated:
                assert (
                    "benchmark_walkforward_v1.json" in evidence
                    or "benchmark_walkforward_v2.json" in evidence
                    or "benchmark_artifact:" in evidence
                ), r["slot_id"]
                if validated:
                    assert r["training_status"] == "TRAINED", r["slot_id"]
                # Measured OOS is not a scientific-superiority certification.
                assert r["scientifically_validated_oos"] == "NO", r["slot_id"]
                assert r["certification_state"] in {
                    "IMPLEMENTED",
                    "UNIT_TESTED",
                    "REAL_DATA_TESTED",
                    pending,
                }, r["slot_id"]
            else:
                # Untrained slots may carry independent unit / HARD / real-data
                # *test evidence*. That is not training, calibration,
                # integration, or scientific OOS certification (t436u, t450u).
                assert r["validation_status"] == "NOT_VALIDATED"
                assert r["training_status"] == "NOT_TRAINED"
                assert r["scientifically_validated_oos"] == "NO"
                assert r["integration_tested"] == "NO"
                assert r["hard_tested"] in {"YES", "NO"}
                assert r["real_data_tested"] in {"YES", "NO"}
                assert r["certification_state"] in {
                    "IMPLEMENTED",
                    "UNIT_TESTED",
                    "HARD_TESTED",
                    "REAL_DATA_TESTED",
                }, r["slot_id"]
                # certification_state may record the highest *test evidence*,
                # never SCIENTIFICALLY_VALIDATED or INTEGRATION_TESTED here.
                if r["certification_state"] == "HARD_TESTED":
                    assert r["hard_tested"] == "YES", r["slot_id"]
                if r["certification_state"] == "REAL_DATA_TESTED":
                    assert r["real_data_tested"] == "YES", r["slot_id"]


def test_pr9_audit_does_not_overclaim_scientific_validation():
    matrix = _load_matrix()
    audit = matrix["pr9_retroactive_audit"]
    assert audit["pr9_merged_sha"].startswith("7e2a8357")
    assert audit["pr9_pytest_count"] == 54
    assert audit["implemented_slots"] == 53
    assert audit["hard_tested"] == 0
    assert audit["real_data_tested"] == 0
    assert audit["integration_tested_per_slot"] == 0
    assert audit["scientifically_validated"] == 0
    assert audit["trained"] == 0
    assert audit["calibrated"] == 0
    assert audit["unresolved"] == 44
    assert audit["implemented_with_independent_synthetic_unit_tests"] + audit[
        "implemented_without_dedicated_unit_tests"
    ] == 53


def test_roadmap_identifiers_are_not_confused_with_github_pr_numbers():
    matrix = _load_matrix()
    # Roadmap IDs stay RM-PR-NN; GitHub PR #9 is recorded only in github_pr.
    for p in matrix["pull_requests"]:
        assert p["roadmap_id"].startswith("RM-PR-")
        if p["github_pr"] == "#9":
            assert p["roadmap_id"] != "RM-PR-09" or p["title"].lower().startswith("dizionario")
    # RM-PR-09 (dictionary) may also list #9 because the schema landed there; that is a mapping, not identity.
    rm09 = next(p for p in matrix["pull_requests"] if p["roadmap_id"] == "RM-PR-09")
    assert "Dizionario" in rm09["title"]
    assert rm09["github_pr"] in {"#9", None}


def test_authorization_and_handover_docs_exist():
    for rel in [
        "docs/ROADMAP_PREMATCH_V6.md",
        "docs/PR_MATRIX.json",
        "docs/DEPENDENCY_GRAPH.json",
        "docs/SCIENTIFIC_TRACEABILITY.csv",
        "docs/ACCEPTANCE_CRITERIA.md",
        "docs/PROJECT_STATUS.md",
        "docs/TESTING.md",
        "docs/REPRODUCIBILITY.md",
        "docs/AGENT_HANDOVER.md",
        "AGENTS.md",
        "README.md",
        "Makefile",
    ]:
        assert (ROOT / rel).is_file(), rel
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    roadmap = (ROOT / "docs/ROADMAP_PREMATCH_V6.md").read_text(encoding="utf-8")
    handover = (ROOT / "docs/AGENT_HANDOVER.md").read_text(encoding="utf-8")
    for text, label in [(agents, "AGENTS.md"), (roadmap, "ROADMAP"), (handover, "HANDOVER")]:
        assert "autorizzazione" in text.lower() or "authorization" in text.lower(), label
        assert "VPS" in text, label
        assert "PRE-MATCH" in text, label
        assert "MASTER" in text, label
    # Token workflow scope note lives in testing/roadmap, not in secrets.
    testing = (ROOT / "docs/TESTING.md").read_text(encoding="utf-8")
    assert "workflow" in testing.lower()
    assert "gist" in testing and "read:org" in testing and "repo" in testing
    ci_dir = ROOT / "docs/ci-workflows"
    assert (ci_dir / "ci-fast.yml").is_file()
    assert (ci_dir / "ci-hard.yml").is_file()
    assert (ci_dir / "ci-full.yml").is_file()
    # Historical workflow drafts remain required. The owner additionally
    # authorized exactly the live V6 gate on this candidate; no other real
    # workflow is implied by the handover.
    workflow_dir = ROOT / ".github/workflows"
    if workflow_dir.exists():
        contents = {entry.name for entry in workflow_dir.iterdir()}
        assert contents == {"futodds-v6-prematch-pilot.yml", "futodds-v6-e01-oracles.yml",
                            "futodds-training-center.yml"}
        for name in contents:
            workflow = workflow_dir / name
            assert workflow.is_file() and not workflow.is_symlink()
