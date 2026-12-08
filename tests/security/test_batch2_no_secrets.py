"""FAST: PL-15 additions have no secrets, no large binaries, and do not edit workflows."""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path

import pytest

pytestmark = pytest.mark.fast

ROOT = Path(__file__).resolve().parents[2]
BASE = "62d242f2927efa7f6440f2e0b78de6e66c6edca3"
PL15_END = "b1b376306bacdf36a9f9f28cf456cc7276edf8e9"
V6_BASE = "ae86708e16c6f2129f392b443efd0da9327fbc68"
V6_WORKFLOW = ".github/workflows/futodds-v6-prematch-pilot.yml"
E01_MERGE = "9f0dcb6465b31624fe735d51af2657fa4c950686"
E01_WORKFLOW = ".github/workflows/futodds-v6-e01-oracles.yml"
E03_WORKFLOW = ".github/workflows/futodds-training-center.yml"
E03_WORKFLOW_BLOB = "96257b6eea9813e847ee7b19a27a2c7070d6d1a0"
# Explicitly reviewed bytes (LF-normalized) for this candidate only. Future
# permissions, trigger, checkout or step changes must also update this approval.
E02_MERGE = "ee38af9b9cc714cbd834e9ae2b83e44940fdd925"
E04_V6_WORKFLOW_SHA256 = "05121d6a891809d8b1def548b929f62f779f3970882e20253ba949d220db199a"
E07_V6_WORKFLOW_SHA256 = "97a6e7caf9dc9cd532135c502986ddbc0f6777f076bc774b9173f0612c007f1b"
V6_WORKFLOW_SHA256 = "d0266446b9f86a48f00bbb5776fa9ec26cbe8ed5b6d874edddbd5e01a6e3a409"

SUSPICIOUS = (
    "BEGIN PRIVATE KEY",
    "AKIA",
    "ghp_",
    "github_pat_",
)

FORBIDDEN_SUFFIXES = {".parquet", ".zip", ".pkl", ".pt", ".h5", ".sqlite"}

# These test files list the markers as literals; they are not leaks.
_MARKER_ALLOWLIST = {
    "tests/security/test_batch2_no_secrets.py",
    "tests/security/test_no_secrets_and_no_binaries.py",
    "tests/security/test_orchestrator_secrets.py",
    "tests/security/test_autonomy_secrets.py",
}


def _changed_paths() -> list[Path]:
    """Files added or modified on this branch relative to Benchmark V2 main."""
    out = subprocess.check_output(
        ["git", "diff", "--name-only", "--diff-filter=ACMR", BASE],
        cwd=ROOT,
        text=True,
    )
    untracked = subprocess.check_output(
        ["git", "ls-files", "--others", "--exclude-standard"],
        cwd=ROOT,
        text=True,
    )
    paths = []
    for rel in (out + untracked).splitlines():
        rel = rel.strip()
        if not rel:
            continue
        path = ROOT / rel
        if path.is_file():
            paths.append(path)
    return paths


def test_no_obvious_secret_markers_in_payload():
    offenders = []
    for path in _changed_paths():
        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".woff", ".woff2", ".pdf"}:
            continue
        rel = path.relative_to(ROOT).as_posix()
        if rel in _MARKER_ALLOWLIST:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for marker in SUSPICIOUS:
            if marker in text:
                offenders.append((rel, marker))
    assert offenders == []


def test_no_large_binaries_or_parquet_in_payload():
    offenders = []
    for path in _changed_paths():
        rel = path.relative_to(ROOT).as_posix()
        if path.suffix.lower() in FORBIDDEN_SUFFIXES:
            offenders.append(rel)
        elif path.stat().st_size > 1_000_000 and path.suffix not in {".py", ".md", ".json", ".csv", ".txt"}:
            offenders.append(rel)
    assert offenders == []


def _git_paths(*args: str) -> set[str]:
    return set(filter(None, subprocess.check_output(
        ["git", *args], cwd=ROOT, text=True, encoding="utf-8",
    ).split("\0")))


def test_no_github_workflow_edits():
    """The historical PL-15 unit was not authorized to change workflows."""
    assert not _git_paths("diff", "--name-only", "-z", BASE, PL15_END, "--", ".github/workflows")


def test_v6_only_exact_approved_workflow_is_changed():
    """Do not waive unrelated changes or drift in the newly authorized workflow."""
    workflow_dir = ".github/workflows"
    changed = _git_paths("diff", "--name-only", "-z", V6_BASE, "--", workflow_dir)
    untracked = _git_paths("ls-files", "-z", "--others", "--exclude-standard", "--", workflow_dir)
    assert changed == {V6_WORKFLOW, E01_WORKFLOW, E03_WORKFLOW}
    assert not untracked
    e01 = ROOT / E01_WORKFLOW
    assert e01.is_file() and not e01.is_symlink()
    approved_e01 = subprocess.check_output(
        ["git", "show", f"{E01_MERGE}:{E01_WORKFLOW}"], cwd=ROOT,
    )
    assert e01.read_bytes() == approved_e01
    e03 = ROOT / E03_WORKFLOW
    assert e03.is_file() and not e03.is_symlink()
    e03_blob = subprocess.check_output(
        ["git", "hash-object", "--no-filters", E03_WORKFLOW], cwd=ROOT, text=True,
    ).strip()
    assert e03_blob == E03_WORKFLOW_BLOB
    workflow = ROOT / V6_WORKFLOW
    assert workflow.is_file() and not workflow.is_symlink()
    current = workflow.read_bytes()
    assert hashlib.sha256(current).hexdigest() == E07_V6_WORKFLOW_SHA256
    # E07 authorizes only the new independent QA step. Keep the prior
    # workflow digest as a second check of all other lines.
    e07 = b"      - name: E07 exact catalog join and independent oracles\n"
    fast = b"      - name: FAST\n"
    assert current.count(e07) == current.count(fast) == 1
    start, end = current.index(e07), current.index(fast)
    assert start < end
    assert hashlib.sha256(current[:start] + current[end:]).hexdigest() == E04_V6_WORKFLOW_SHA256
    text = subprocess.check_output(
        ["git", "show", f"{E02_MERGE}:{V6_WORKFLOW}"], cwd=ROOT, text=True,
    )
    # Linux-only and the exact GitHub merge SHA are the two scoped changes.
    # Restore the historical literals before checking the original approval.
    linux = "        os: [ubuntu-latest]\n"
    assert text.count(linux) == 1
    baseline = text.replace(linux, "        os: [ubuntu-latest, windows-latest]\n", 1)
    candidate = "      FUTODDS_CANDIDATE_SHA: ${{ github.sha }}\n"
    assert baseline.count(candidate) == 1
    baseline = baseline.replace(candidate, "      FUTODDS_CANDIDATE_SHA: ${{ github.event.pull_request.head.sha || github.sha }}\n", 1)
    assert hashlib.sha256(baseline.encode("utf-8")).hexdigest() == V6_WORKFLOW_SHA256
