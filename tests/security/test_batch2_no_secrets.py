"""FAST: PL-15 additions have no secrets, no large binaries, and do not edit workflows."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

pytestmark = pytest.mark.fast

ROOT = Path(__file__).resolve().parents[2]
BASE = "62d242f2927efa7f6440f2e0b78de6e66c6edca3"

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


def test_no_github_workflow_edits():
    """This PR must not add, modify, or delete GitHub Actions workflows."""
    out = subprocess.check_output(
        ["git", "diff", "--name-only", BASE, "--", ".github/workflows"],
        cwd=ROOT,
        text=True,
    )
    untracked = subprocess.check_output(
        ["git", "ls-files", "--others", "--exclude-standard", "--", ".github/workflows"],
        cwd=ROOT,
        text=True,
    )
    changed = [l for l in (out + untracked).splitlines() if l.strip()]
    assert changed == []
