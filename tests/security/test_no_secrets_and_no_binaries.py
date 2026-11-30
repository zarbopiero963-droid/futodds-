"""FAST: no committed secrets, parquet payloads, or workflow token leaks."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

SUSPICIOUS = (
    "BEGIN PRIVATE KEY",
    "AKIA",
    "ghp_",
    "github_pat_",
)


def _env_example_has_populated_api_key(text: str) -> bool:
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("FUTODDS_API_KEY="):
            value = stripped.split("=", 1)[1].strip().strip("\"'")
            if value:
                return True
    return False


def test_gitignore_excludes_parquet_and_env():
    gi = (ROOT / ".gitignore").read_text()
    assert "*.parquet" in gi
    assert ".env" in gi


def test_git_index_has_no_parquet_or_env():
    import subprocess

    out = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True)
    files = out.splitlines()
    assert not any(f.endswith(".parquet") for f in files)
    assert ".env" not in files
    assert not any(f.endswith(".zip") and "futodds_games" in f for f in files)


def test_tracked_text_has_no_obvious_secret_markers():
    import subprocess

    out = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True)
    offenders = []
    for rel in out.splitlines():
        path = ROOT / rel
        if not path.is_file():
            continue
        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".woff", ".woff2", ".pdf"}:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if rel == ".env.example":
            if _env_example_has_populated_api_key(text):
                offenders.append((rel, "FUTODDS_API_KEY populated"))
            continue
        # These test files list the markers as literals / regex prefixes;
        # they are not leaks.
        if Path(rel).as_posix() in {
            "tests/security/test_no_secrets_and_no_binaries.py",
            "tests/security/test_orchestrator_secrets.py",
            "tests/security/test_batch2_no_secrets.py",
            "tests/security/test_autonomy_secrets.py",
        }:
            continue
        for marker in SUSPICIOUS:
            if marker in text:
                offenders.append((rel, marker))
    assert offenders == []
