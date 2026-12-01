from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "Invoke-FutoddsWindowsQualification.ps1"


def test_windows_qualification_is_pinned_isolated_and_two_phase():
    text = SCRIPT.read_text(encoding="utf-8")
    assert "PreReboot" in text and "PostReboot" in text
    assert "ExpectedGitSha" in text
    assert "test_production_cli_processes_consecutive_days_with_four_workers" in text
    assert "test_watchdog_restarts_killed_production_cli_and_recovers_checkpoint" in text
    assert "run_consolidation_sigkill_probe.py" in text
    assert "run_isolated_handover_transfer_sim.py" in text
    assert "successor_run_id is empty" in text
    assert "official_master_written = $false" in text
    assert "master_lock_acquired = $false" in text


def test_windows_qualification_contains_no_apply_or_official_paths():
    text = SCRIPT.read_text(encoding="utf-8").lower()
    assert "authorizeapply" not in text
    assert "master_lock.json" not in text
    assert "lossless_products" not in text
