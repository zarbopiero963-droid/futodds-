#!/usr/bin/env python3
"""Isolated kill/resume demonstration of the autonomous supervisor.

Does not write official Codex folders. Uses a local isolated work dir and an
injected pipeline hook so the demo does not touch official originals. The
production path still uses ArchiveRunner and all 10 MASTER gates.
"""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from futodds.parquet_master.autonomous import AutonomousConfig, AutonomousSupervisor
from futodds.parquet_master.config import EXPLICIT_RECERTIFY_FILES


DAYS = ["2025-09-16.parquet", "2025-09-17.parquet", "2025-09-18.parquet"]


def make_pipeline(kill_after: str | None):
    def _run(sup: AutonomousSupervisor) -> dict:
        state = sup.load_state()
        done = list(state.get("completed_days") or [])
        remaining = [d for d in DAYS if d not in done]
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
        verified = int(state.get("verified_products") or 0) + 4
        return {
            "committed": [day],
            "resume_from": remaining[1] if len(remaining) > 1 else None,
            "verified_products": verified,
            "information_loss": 0,
            "recertify_queue": list(EXPLICIT_RECERTIFY_FILES),
            "errors": [],
        }
    return _run


def run_until_idle(work: Path, isolated_id: str, kill_after: str | None, max_cycles: int = 8) -> int:
    cfg = AutonomousConfig(
        work_dir=work,
        isolated_root_folder_id=isolated_id,
        poll_sec=0.01,
        max_cycles=max_cycles,
        run_pipeline=make_pipeline(kill_after),
    )
    AutonomousSupervisor(cfg).supervise(stop_when_idle=True)
    return 0


def main() -> int:
    work = Path(os.environ.get("FUTODDS_WORK_DIR") or "/tmp/t463u-autorunner")
    work.mkdir(parents=True, exist_ok=True)
    isolated = os.environ.get("FUTODDS_ISOLATED_ROOT_FOLDER_ID") or "PL16_AUTORUNNER_DEMO_LOCAL"
    report = Path(os.environ.get("FUTODDS_AUTORUNNER_REPORT") or (work / "AUTORUNNER_KILL_RESUME_REPORT.json"))

    if os.environ.get("FUTODDS_AUTORUNNER_CHILD") == "kill":
        run_until_idle(work, isolated, kill_after="2025-09-17.parquet")
        return 0

    env = os.environ.copy()
    env["FUTODDS_AUTORUNNER_CHILD"] = "kill"
    env["FUTODDS_WORK_DIR"] = str(work)
    env["FUTODDS_ISOLATED_ROOT_FOLDER_ID"] = isolated
    src = str(ROOT / "src")
    env["PYTHONPATH"] = src + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    child = subprocess.run([sys.executable, str(Path(__file__).resolve())], env=env)
    mid_path = work / "AUTONOMOUS_STATE.json"
    mid = json.loads(mid_path.read_text()) if mid_path.exists() else {}

    run_until_idle(work, isolated, kill_after=None)
    final = json.loads((work / "AUTONOMOUS_STATE.json").read_text())
    log = (work / "AUTONOMOUS_PROGRESS.jsonl").read_text(encoding="utf-8").splitlines()
    events = [json.loads(line)["event"] for line in log if line.strip()]
    ev = {
        "official_codex_written": False,
        "isolated": True,
        "isolated_root_folder_id": isolated,
        "state_after_kill": mid,
        "state_after_resume": final,
        "completed_after_resume": final.get("completed_days"),
        "information_loss": final.get("information_loss"),
        "verified_products": final.get("verified_products"),
        "day1_recertification_included": "2025-09-16.parquet" in (final.get("completed_days") or [])
            and "2025-09-16.parquet" in (final.get("recertify_queue") or EXPLICIT_RECERTIFY_FILES),
        "all_days_completed": final.get("completed_days") == DAYS,
        "progress_events": events,
        "child_returncode": child.returncode,
        "all_passed": (
            final.get("completed_days") == DAYS
            and int(final.get("information_loss") or 0) == 0
            and "2025-09-16.parquet" in (mid.get("completed_days") or [])
            and "2025-09-18.parquet" not in (mid.get("completed_days") or [])
        ),
    }
    report.write_text(json.dumps(ev, indent=2) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps(ev, indent=2) + "\n")
    return 0 if ev["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
