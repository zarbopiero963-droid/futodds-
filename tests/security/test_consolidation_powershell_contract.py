"""Static fail-closed contract for the Windows consolidation wrapper."""
from __future__ import annotations

from pathlib import Path


def test_powershell_wrapper_defaults_to_dry_run_and_requires_all_apply_gates() -> None:
    repository = Path(__file__).resolve().parents[2]
    wrapper = (repository / "scripts" / "Invoke-FutoddsConsolidation.ps1").read_text(
        encoding="utf-8"
    )
    assert "[string]$Action = 'DryRun'" in wrapper
    for switch in (
        "$AuthorizeApply",
        "$AuthorizedVps",
        "$Pr16Approved",
        "$ValidLock",
    ):
        assert switch in wrapper
    assert "all four authorization switches are required" in wrapper
    assert "Apply requires -FencingToken greater than zero" in wrapper
    assert "--authorize-apply" in wrapper
    assert "--authorized-vps" in wrapper
    assert "--pr16-approved" in wrapper
    assert "--valid-lock" in wrapper


def test_powershell_wrapper_and_runbook_never_embed_official_paths_or_secrets() -> None:
    repository = Path(__file__).resolve().parents[2]
    paths = (
        repository / "scripts" / "Invoke-FutoddsConsolidation.ps1",
        repository / "docs" / "FUTODDS_CONSOLIDATION_WINDOWS_RUNBOOK.md",
    )
    joined = "\n".join(path.read_text(encoding="utf-8") for path in paths)
    assert "MASTER_LOCK.json" not in joined
    assert "FUTODDS_API_KEY=" not in joined
    assert "password=" not in joined.lower()
    assert "official_writes=false" in joined
    assert "HardKillProbe" in joined


def test_runbook_documents_validate_apply_recover_and_rollback() -> None:
    repository = Path(__file__).resolve().parents[2]
    runbook = (
        repository / "docs" / "FUTODDS_CONSOLIDATION_WINDOWS_RUNBOOK.md"
    ).read_text(encoding="utf-8")
    for action in ("ValidatePlan", "Apply", "Recover", "Rollback"):
        assert f"-Action {action}" in runbook
    assert "File presence alone is never PASS" in runbook
    assert "Do not mark the Windows gate PASS" in runbook


def test_windows_qualification_persists_a_hash_bound_transaction_across_reboot() -> None:
    repository = Path(__file__).resolve().parents[2]
    wrapper = (
        repository / "scripts" / "Invoke-FutoddsWindowsQualification.ps1"
    ).read_text(encoding="utf-8")
    assert "run_consolidation_reboot_probe.py', 'prepare'" in wrapper
    assert "run_consolidation_reboot_probe.py', 'verify'" in wrapper
    assert "reboot_probe_descriptor_sha256" in wrapper
    assert "Get-FileHash -Algorithm SHA256" in wrapper
