"""Persistent isolated-only autonomous Parquet MASTER supervisor.

Wraps the existing 10-gate ArchiveRunner. It does not reduce MASTER
controls, does not write official Codex folders, and refuses production
/ takeover until a later explicit owner authorization after PR #16 is
approved and an independent review is positive. This module does not
perform that transfer.

See docs/PARQUET_MASTER_AUTONOMOUS_RUNNER.md and
docs/PARQUET_MASTER_PHASE2_RUNBOOK.md.
"""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from futodds.parquet_master.config import (
    EXPLICIT_RECERTIFY_FILES,
    CODEX_RESERVED_FOLDER_IDS,
    OFFICIAL_MASTER_CHECKPOINT_FILE_ID,
    OFFICIAL_MASTER_LOCK_FILE_ID,
    ORIGINAL_PARQUET_FOLDER_ID,
)
from futodds.parquet_master.errors import IsolatedModeError
from futodds.parquet_master.monitor import _mem
from futodds.parquet_master.workers import DEFAULT_TARGET_WORKERS, plan_workers

PROGRESS_LOG_NAME = "AUTONOMOUS_PROGRESS.jsonl"
PID_FILE_NAME = "autonomous.pid"
STATE_FILE_NAME = "AUTONOMOUS_STATE.json"


def _utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def rss_bytes() -> int:
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes

        class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]
        counters = PROCESS_MEMORY_COUNTERS(); counters.cb = ctypes.sizeof(counters)
        handle = ctypes.windll.kernel32.GetCurrentProcess()
        if ctypes.windll.psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
            return int(counters.WorkingSetSize)
        return 0
    status = Path("/proc/self/status")
    if not status.exists():
        return 0
    for line in status.read_text().splitlines():
        if line.startswith("VmRSS:"):
            return int(line.split()[1]) * 1024
    return 0


def resource_snapshot() -> dict[str, Any]:
    mem = _mem()
    return {
        "rss_bytes": rss_bytes(),
        "available_ram_bytes": int(mem["available_kb"]) * 1024,
        "available_ram_gb": round(float(mem["available_gb"]), 3),
        "used_ram_gb": round(float(mem["used_gb"]), 3),
    }


@dataclass
class AutonomousConfig:
    work_dir: Path
    isolated_root_folder_id: str
    originals_folder_id: str = ORIGINAL_PARQUET_FOLDER_ID
    workers: int = DEFAULT_TARGET_WORKERS
    resume: bool = True
    poll_sec: float = 15.0
    max_cycles: int | None = None
    max_restarts: int = 32
    isolated_lease_seconds: int | None = None
    authorize_production: bool = False
    progress_log: Path | None = None
    pid_file: Path | None = None
    selected_days: list[str] | None = None
    max_files: int | None = None
    successor_run_id: str | None = None
    handover_path: str | Path | None = None
    handover_ledger_path: str | Path | None = None
    receipt_folder_id: str | None = None
    run_pipeline: Callable[["AutonomousSupervisor"], dict[str, Any]] | None = None


class AutonomousSupervisor:
    """Long-running isolated supervisor: run, log, auto-resume, auto-advance."""

    def __init__(self, cfg: AutonomousConfig) -> None:
        self.cfg = cfg
        self.work_dir = Path(cfg.work_dir)
        self.work_dir.mkdir(parents=True, exist_ok=True)
        self.progress_log = Path(cfg.progress_log or (self.work_dir / PROGRESS_LOG_NAME))
        self.pid_file = Path(cfg.pid_file or (self.work_dir / PID_FILE_NAME))
        self.state_path = self.work_dir / STATE_FILE_NAME
        self.started_at = time.time()
        self.cycles = 0
        self.restarts = 0
        self._assert_isolated_only()

    def _assert_isolated_only(self) -> None:
        if self.cfg.authorize_production:
            raise IsolatedModeError(
                "productive Codex transfer is not authorized; the autonomous "
                "runner stays isolated until PR #16 is approved, an independent "
                "review is positive, and the owner explicitly authorizes Phase 2"
            )
        root = (self.cfg.isolated_root_folder_id or "").strip()
        if not root:
            raise IsolatedModeError("autonomous runner requires --isolated-root-folder-id")
        if root in CODEX_RESERVED_FOLDER_IDS:
            raise IsolatedModeError("refusing official Codex reserved folder as isolated root")
        if root in {OFFICIAL_MASTER_LOCK_FILE_ID, OFFICIAL_MASTER_CHECKPOINT_FILE_ID}:
            raise IsolatedModeError("refusing official Codex lock/checkpoint file id as isolated root")

    def _write_pid(self) -> None:
        self.pid_file.write_text(str(os.getpid()) + "\n", encoding="utf-8")

    def _clear_pid(self) -> None:
        try:
            if self.pid_file.exists() and self.pid_file.read_text().strip() == str(os.getpid()):
                self.pid_file.unlink()
        except OSError:
            pass

    def load_state(self) -> dict[str, Any]:
        if not self.state_path.exists():
            return {
                "completed_days": [],
                "verified_products": 0,
                "information_loss": 0,
                "errors": [],
                "recertify_queue": list(EXPLICIT_RECERTIFY_FILES),
            }
        return json.loads(self.state_path.read_text(encoding="utf-8"))

    def save_state(self, state: dict[str, Any]) -> None:
        tmp = self.state_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(state, indent=2, default=str) + "\n", encoding="utf-8")
        os.replace(tmp, self.state_path)

    def append_progress(self, event: str, **fields: Any) -> dict[str, Any]:
        elapsed = max(time.time() - self.started_at, 1e-6)
        state = self.load_state()
        completed = list(state.get("completed_days") or [])
        rec = {
            "ts": _utc(),
            "event": event,
            "isolated_root_folder_id": self.cfg.isolated_root_folder_id,
            "official_codex_written": False,
            "productive_transfer_authorized": False,
            "workers_target": self.cfg.workers,
            "speed_files_per_hour": round(len(completed) / (elapsed / 3600.0), 4),
            "verified_products": int(state.get("verified_products") or 0),
            "information_loss": int(state.get("information_loss") or 0),
            "errors": list(state.get("errors") or []),
            "completed_days": completed,
            "next_file": state.get("next_file"),
            "recertify_queue": state.get("recertify_queue") or list(EXPLICIT_RECERTIFY_FILES),
            "day1_recertification_included": "2025-09-16.parquet" in (
                state.get("recertify_queue") or list(EXPLICIT_RECERTIFY_FILES)
            ),
            "cycles": self.cycles,
            "restarts": self.restarts,
            **resource_snapshot(),
            **fields,
        }
        plan = plan_workers(requested=self.cfg.workers, file_sizes=fields.get("file_sizes") or [1])
        rec["workers_planned"] = plan.workers
        rec["workers_suspended"] = plan.suspended
        rec["worker_plan_reason"] = plan.reason
        with self.progress_log.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, default=str) + "\n")
        return rec

    def _default_pipeline(self) -> dict[str, Any]:
        from futodds.parquet_master.drive import GoogleDriveStore
        from futodds.parquet_master.runner import ArchiveRunner, RunConfig

        store = GoogleDriveStore.from_env(
            self.cfg.isolated_root_folder_id, isolated=True, authorize_codex=False
        )
        cfg = RunConfig(
            store=store,
            work_dir=self.work_dir,
            originals_folder_id=self.cfg.originals_folder_id,
            isolated_root_folder_id=self.cfg.isolated_root_folder_id,
            authorize_takeover=False,
            resume=self.cfg.resume,
            workers=self.cfg.workers,
            selected_days=self.cfg.selected_days,
            max_files=self.cfg.max_files,
            mode="isolated",
            lease_seconds=self.cfg.isolated_lease_seconds or 7200,
            successor_run_id=self.cfg.successor_run_id,
            handover_path=self.cfg.handover_path,
            handover_ledger_path=self.cfg.handover_ledger_path,
            receipt_folder_id=self.cfg.receipt_folder_id,
        )
        return ArchiveRunner(cfg).run()

    def run_cycle(self) -> dict[str, Any]:
        self.cycles += 1
        fn = self.cfg.run_pipeline or (lambda _self: self._default_pipeline())
        try:
            result = fn(self)
        except IsolatedModeError:
            raise
        except Exception as exc:
            state = self.load_state()
            errors = list(state.get("errors") or [])
            errors.append({"ts": _utc(), "error": str(exc)})
            state["errors"] = errors[-50:]
            self.save_state(state)
            self.append_progress("cycle_error", error=str(exc))
            raise
        state = self.load_state()
        committed = list(result.get("committed") or state.get("completed_days") or [])
        # Merge without dropping earlier completed days (resume).
        seen = list(state.get("completed_days") or [])
        for name in committed:
            if name not in seen:
                seen.append(name)
        state["completed_days"] = seen
        if "resume_from" in result or "next_file" in result:
            state["next_file"] = result.get("resume_from") or result.get("next_file")
        # else keep previously persisted next_file
        if result.get("verified_products") is not None:
            state["verified_products"] = int(result["verified_products"])
        if result.get("information_loss") is not None:
            state["information_loss"] = int(result["information_loss"])
        if result.get("recertify_queue"):
            state["recertify_queue"] = list(result["recertify_queue"])
        if result.get("errors"):
            state.setdefault("errors", []).extend(result["errors"])
        self.save_state(state)
        self.append_progress(
            "cycle_complete",
            committed=committed,
            resume_from=state.get("next_file"),
            pipeline_errors=result.get("errors") or [],
        )
        return result

    def supervise(self, *, stop_when_idle: bool = True) -> dict[str, Any]:
        """Persistent loop: run a cycle, auto-resume after failure, auto-advance when idle."""
        self._write_pid()
        self.append_progress("supervisor_start")
        last: dict[str, Any] | None = None
        try:
            while True:
                if self.cfg.max_cycles is not None and self.cycles >= self.cfg.max_cycles:
                    self.append_progress("supervisor_max_cycles")
                    break
                try:
                    last = self.run_cycle()
                except IsolatedModeError:
                    raise
                except Exception:
                    self.restarts += 1
                    if self.restarts > self.cfg.max_restarts:
                        self.append_progress("supervisor_too_many_restarts")
                        raise
                    time.sleep(max(0.05, float(self.cfg.poll_sec)))
                    self.append_progress("supervisor_auto_resume")
                    continue
                errors = (last or {}).get("errors") or []
                idle = not (last or {}).get("committed") and not any(
                    e.get("reason") == "suspended" for e in errors if isinstance(e, dict)
                )
                if stop_when_idle and idle:
                    self.append_progress("supervisor_idle_complete")
                    break
                time.sleep(max(0.0, float(self.cfg.poll_sec)))
        finally:
            self._clear_pid()
            self.append_progress("supervisor_stop")
        return last or self.load_state()
