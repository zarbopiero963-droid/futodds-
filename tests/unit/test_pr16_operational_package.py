from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_windows_trial_is_isolated_and_single_worker():
    text = (ROOT / "scripts" / "Invoke-FutoddsVpsIsolatedTrial.ps1").read_text(encoding="utf-8")
    assert "--isolated-root-folder-id" in text
    assert "'--workers', '1'" in text
    assert "'--max-files', '3'" in text
    assert "Stop-Process" in text
    assert "resumed_same_workspace = $true" in text
    assert "--authorize-production" not in text
    assert "--authorize-takeover" not in text


def test_ci_templates_include_linux_and_windows_without_secrets():
    for name in ("ci-fast.yml", "ci-hard.yml"):
        text = (ROOT / "docs" / "ci-workflows" / name).read_text(encoding="utf-8")
        assert "ubuntu-latest" in text
        assert "windows-latest" in text
        assert "${{ secrets." not in text


def test_workflow_installer_is_dry_run_by_default_and_never_pushes():
    text = (ROOT / "scripts" / "Install-FutoddsWorkflows.ps1").read_text(encoding="utf-8")
    assert "if (-not $Apply)" in text
    assert "git push" not in text
    assert "git merge" not in text.lower()
