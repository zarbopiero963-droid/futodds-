"""Independent subprocess tests for the isolated cross-reboot probe."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "run_consolidation_reboot_probe.py"


def _run(phase: str, workspace: Path, descriptor: Path, report: Path):
    return subprocess.run(
        [sys.executable, str(SCRIPT), phase, "--workspace", str(workspace),
         "--descriptor", str(descriptor), "--report", str(report)],
        cwd=ROOT, text=True, capture_output=True, check=False,
    )


def test_staged_transaction_survives_fresh_process_and_commits(tmp_path):
    workspace = tmp_path / "isolated"
    descriptor = tmp_path / "descriptor.json"
    prepare_report = tmp_path / "prepare.json"
    verify_report = tmp_path / "verify.json"
    prepared = _run("prepare", workspace, descriptor, prepare_report)
    assert prepared.returncode == 0, prepared.stderr
    assert json.loads(prepare_report.read_text())["recovery"]["status"] == "STAGED"
    verified = _run("verify", workspace, descriptor, verify_report)
    assert verified.returncode == 0, verified.stderr
    evidence = json.loads(verify_report.read_text())
    assert evidence["verdict"] == "PASS"
    assert evidence["after_recovery"]["status"] == "COMMITTED"
    assert evidence["manifest_count"] == 3
    assert evidence["artifact_commit_count"] == 18
    assert evidence["official_master_written"] is False
    assert evidence["master_lock_acquired"] is False


def test_descriptor_tamper_fails_closed_without_commit(tmp_path):
    workspace = tmp_path / "isolated"
    descriptor = tmp_path / "descriptor.json"
    assert _run("prepare", workspace, descriptor, tmp_path / "prepare.json").returncode == 0
    payload = json.loads(descriptor.read_text())
    payload["successor_run_id"] = "tampered"
    descriptor.write_text(json.dumps(payload), encoding="utf-8")
    blocked = _run("verify", workspace, descriptor, tmp_path / "verify.json")
    assert blocked.returncode == 2
    assert "descriptor mismatch" in blocked.stderr
    state = json.loads((workspace / "STATE.json").read_text())
    assert state["value"]["status"] == "BEFORE_REBOOT"
