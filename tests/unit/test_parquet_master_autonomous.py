"""Isolated autonomous supervisor: fail-closed official paths, kill/resume, day-1."""

from __future__ import annotations

import json
import os
import signal
from pathlib import Path

import pytest

from futodds.parquet_master.autonomous import AutonomousConfig, AutonomousSupervisor
from futodds.parquet_master.config import (
    CODEX_MASTER_FOLDER_ID,
    EXPLICIT_RECERTIFY_FILES,
    OFFICIAL_MASTER_LOCK_FILE_ID,
)
from futodds.parquet_master.errors import IsolatedModeError


def _pipeline(days, kill_after=None):
    def _run(sup: AutonomousSupervisor) -> dict:
        state = sup.load_state()
        done = list(state.get("completed_days") or [])
        remaining = [d for d in days if d not in done]
        if not remaining:
            return {
                "committed": [],
                "resume_from": None,
                "verified_products": int(state.get("verified_products") or 0),
                "information_loss": 0,
                "recertify_queue": list(EXPLICIT_RECERTIFY_FILES),
                "errors": [],
            }
        day = remaining[0]
        if kill_after and day == kill_after:
            os.kill(os.getpid(), signal.SIGKILL)
        return {
            "committed": [day],
            "resume_from": remaining[1] if len(remaining) > 1 else None,
            "verified_products": int(state.get("verified_products") or 0) + 4,
            "information_loss": 0,
            "recertify_queue": list(EXPLICIT_RECERTIFY_FILES),
            "errors": [],
        }

    return _run


def test_autonomous_refuses_official_codex_root_and_production(tmp_path: Path):
    with pytest.raises(IsolatedModeError, match="official Codex reserved"):
        AutonomousSupervisor(
            AutonomousConfig(work_dir=tmp_path, isolated_root_folder_id=CODEX_MASTER_FOLDER_ID)
        )
    with pytest.raises(IsolatedModeError, match="official Codex lock/checkpoint"):
        AutonomousSupervisor(
            AutonomousConfig(work_dir=tmp_path, isolated_root_folder_id=OFFICIAL_MASTER_LOCK_FILE_ID)
        )
    with pytest.raises(IsolatedModeError, match="not authorized"):
        AutonomousSupervisor(
            AutonomousConfig(
                work_dir=tmp_path,
                isolated_root_folder_id="iso-root",
                authorize_production=True,
            )
        )
    with pytest.raises(IsolatedModeError, match="requires --isolated-root-folder-id"):
        AutonomousSupervisor(AutonomousConfig(work_dir=tmp_path, isolated_root_folder_id=""))


def test_autonomous_progress_log_and_day1_recertify(tmp_path: Path):
    days = ["2025-09-16.parquet", "2025-09-17.parquet"]
    cfg = AutonomousConfig(
        work_dir=tmp_path,
        isolated_root_folder_id="iso-autorunner",
        poll_sec=0.0,
        max_cycles=8,
        run_pipeline=_pipeline(days),
    )
    ev = AutonomousSupervisor(cfg).supervise(stop_when_idle=True)
    state = json.loads((tmp_path / "AUTONOMOUS_STATE.json").read_text())
    assert state["completed_days"] == days
    assert state["information_loss"] == 0
    assert "2025-09-16.parquet" in state["recertify_queue"]
    lines = (tmp_path / "AUTONOMOUS_PROGRESS.jsonl").read_text().splitlines()
    assert lines
    rec = json.loads(lines[-2] if len(lines) > 1 else lines[-1])
    for key in (
        "speed_files_per_hour",
        "rss_bytes",
        "available_ram_bytes",
        "errors",
        "verified_products",
        "information_loss",
        "day1_recertification_included",
        "workers_planned",
    ):
        assert key in rec
    assert rec["official_codex_written"] is False
    assert rec["day1_recertification_included"] is True
    assert ev["committed"] in ([], ["2025-09-17.parquet"])


def test_autonomous_kill_resume_from_fresh_process(tmp_path: Path):
    days = ["2025-09-16.parquet", "2025-09-17.parquet", "2025-09-18.parquet"]
    work = tmp_path / "work"
    work.mkdir()

    def start(kill_after):
        cfg = AutonomousConfig(
            work_dir=work,
            isolated_root_folder_id="iso-autorunner",
            poll_sec=0.01,
            max_cycles=8,
            run_pipeline=_pipeline(days, kill_after=kill_after),
        )
        AutonomousSupervisor(cfg).supervise(stop_when_idle=True)

    pid = os.fork()
    if pid == 0:
        try:
            start(kill_after="2025-09-17.parquet")
        finally:
            os._exit(0)
    os.waitpid(pid, 0)
    mid = json.loads((work / "AUTONOMOUS_STATE.json").read_text())
    assert "2025-09-16.parquet" in mid["completed_days"]
    assert "2025-09-18.parquet" not in mid["completed_days"]

    # Fresh process, same persisted state (empty pid, new supervisor).
    start(kill_after=None)
    final = json.loads((work / "AUTONOMOUS_STATE.json").read_text())
    assert final["completed_days"] == days
    assert final["information_loss"] == 0
    assert final["verified_products"] >= 12


def test_autonomous_default_pipeline_keeps_archive_runner_controls():
    """Guardrail: production path still instantiates ArchiveRunner / process_one."""
    src = Path(__file__).resolve().parents[2] / "src" / "futodds" / "parquet_master" / "autonomous.py"
    text = src.read_text(encoding="utf-8")
    assert "ArchiveRunner" in text
    assert "authorize_takeover=False" in text
    runner = (Path(__file__).resolve().parents[2] / "src" / "futodds" / "parquet_master" / "runner.py").read_text()
    assert "CROSS_FILE" in runner or "cross_file" in runner
    assert "DRIVE_RESTORE" in runner or "upload_and_verify" in runner
