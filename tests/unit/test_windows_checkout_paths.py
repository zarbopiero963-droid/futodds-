"""Full-checkout regression for PR #16's D1, independent of host OS."""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

import pytest

from futodds.scientific_lab.documentation import ScienceTree, consultation_filename
from scripts.check_windows_checkout_paths import validate_paths

pytestmark = pytest.mark.fast
ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize(
    "paths",
    [
        ["docs/science/artifacts/pass1__batch:1__reference.json"],
        ["docs/COM¹.txt"],
        ["docs/bad./reference.json"],
        ["docs/bad /reference.json"],
        [r"docs/wrong\namespace"],
        ["docs/Upper/report.json", "docs/upper/another.json"],
        ["docs/Makefile", "docs/makefile/data"],
        ["docs/e\u0301.json", "docs/é.json"],
        ["docs/" + "a" * 250 + ".json"],
    ],
)
def test_windows_validator_rejects_bad_names_and_collisions(paths):
    assert validate_paths(paths)


def test_git_index_has_only_windows_compatible_paths():
    if not (ROOT / ".git").exists():
        pytest.skip("Git metadata is unavailable in this source archive")
    output = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    indexed = output.decode("utf-8").split("\0")[:-1]
    assert indexed
    assert validate_paths(indexed) == []


@pytest.mark.parametrize("cid", ["pass1__batch:1", "pass1__batch_1", "NUL", "../outside", "a" * 1024, "Ä/É"])
def test_science_tree_uses_a_portable_filename(tmp_path, cid):
    tree = ScienceTree(tmp_path)
    filename = f"consultation-{hashlib.sha256(cid.encode('utf-8')).hexdigest()}.json"
    assert consultation_filename(cid) == filename
    assert tree.consultation_path(cid).name == filename
    assert validate_paths([filename]) == []
    if cid.lower() != cid:
        assert consultation_filename(cid.lower()) != filename


def test_published_consultation_addresses_and_spend_references():
    science = ROOT / "docs" / "science"
    records = {}
    files = sorted((science / "openrouter_consultations").glob("*.json"))
    assert files
    for path in files:
        cid = json.loads(path.read_text(encoding="utf-8"))["consultation_id"]
        assert cid not in records
        assert path.name == consultation_filename(cid)
        records[cid] = path

    spend = science / "consultations" / "SPEND_RECONCILIATION.json"
    assert spend.exists()
    rows = json.loads(spend.read_text(encoding="utf-8"))["requests"]
    assert rows
    for row in rows:
        cid = row.get("consultation_id")
        if cid:
            assert ROOT / row["evidence_consultation_path"] == records[cid]
