"""Long-running supervisor: PID file, heartbeat, log rotation, restart loop.

Works without systemd (the box uses tini as PID 1 and has no cron). On
Windows the same loop is registered with Task Scheduler. Killing this
process is the supported auto-restart test; do not reboot the host.
"""

from __future__ import annotations

import json
import os
import signal
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from futodds.autonomy.config import AutonomyConfig
from futodds.autonomy.engine import Engine
from futodds.autonomy.guards import apply_low_priority
from futodds.autonomy.atomic_io import atomic_write_json, atomic_write_text

LOG_MAX_BYTES = 10 * 1024 * 1024
LOG_KEEP = 5


class Supervisor:
    def __init__(self, config: AutonomyConfig):
        self.config = config
        self._stop = False

    def _log(self, message: str) -> None:
        self.config.ensure_dirs()
        line = f"{datetime.now(timezone.utc).isoformat()} {message}\n"
        path = self.config.log_dir / "supervisor.log"
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(line)
            fh.flush()
        self._rotate(path)
        try:
            sys.stderr.write(line)
        except Exception:
            pass

    def _rotate(self, path: Path) -> None:
        try:
            if not path.is_file() or path.stat().st_size < LOG_MAX_BYTES:
                return
        except OSError:
            return
        for idx in range(LOG_KEEP - 1, 0, -1):
            src = path.with_name(f"{path.name}.{idx}")
            dest = path.with_name(f"{path.name}.{idx + 1}")
            if src.exists():
                dest.unlink(missing_ok=True)
                src.rename(dest)
        last = path.with_name(f"{path.name}.1")
        last.unlink(missing_ok=True)
        path.rename(last)

    def _write_pid(self) -> None:
        self.config.ensure_dirs()
        pid_path = self.config.pid_path
        if pid_path.exists():
            try:
                old = int(pid_path.read_text(encoding="utf-8").strip().splitlines()[0])
            except ValueError:
                old = None
            if old and _pid_alive(old) and old != os.getpid():
                raise SystemExit(f"supervisor already running with pid {old}")
        atomic_write_text(pid_path, f"{os.getpid()}\n")

    def _heartbeat(self, extra: dict | None = None) -> None:
        payload = {
            "pid": os.getpid(),
            "updated_at_utc": datetime.now(timezone.utc).isoformat(),
            "host_profile": self.config.host_profile,
            "parquet_mode": self.config.parquet_mode,
            "allow_heavy": self.config.allow_heavy,
        }
        if extra:
            payload.update(extra)
        atomic_write_json(self.config.heartbeat_path, payload)

    def _cleanup(self) -> None:
        try:
            if self.config.pid_path.exists():
                current = self.config.pid_path.read_text(encoding="utf-8").strip()
                if current == str(os.getpid()):
                    self.config.pid_path.unlink()
        except OSError:
            pass

    def request_stop(self, *_args) -> None:
        self._stop = True
        self._log("stop requested")

    def run(self, *, max_ticks: int | None = None) -> int:
        self.config.ensure_dirs()
        applied = apply_low_priority(self.config.process_priority)
        self._write_pid()
        self._log(f"supervisor start pid={os.getpid()} priority={applied} profile={self.config.host_profile}")
        signal.signal(signal.SIGTERM, self.request_stop)
        signal.signal(signal.SIGINT, self.request_stop)
        if hasattr(signal, "SIGBREAK"):
            signal.signal(signal.SIGBREAK, self.request_stop)  # type: ignore[attr-defined]
        engine = Engine(self.config)
        ticks = 0
        try:
            while not self._stop:
                try:
                    result = engine.tick()
                    self._heartbeat({"last_tick": result})
                    if result.get("action") not in {"idle", "busy", "paused"}:
                        self._log(f"tick {result}")
                    elif ticks % 15 == 0:
                        self._log(f"tick {result.get('action')} counts={result.get('counts') or ''}")
                except Exception as exc:
                    self._log(f"tick error {type(exc).__name__}: {exc}")
                    self._heartbeat({"last_error": f"{type(exc).__name__}: {exc}"})
                ticks += 1
                if max_ticks is not None and ticks >= max_ticks:
                    break
                # Sleep in small slices so SIGTERM is noticed promptly.
                end = time.time() + self.config.tick_seconds
                while not self._stop and time.time() < end:
                    time.sleep(0.2)
        finally:
            self._cleanup()
            self._log("supervisor exit")
        return 0


def _pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    if sys.platform == "win32":
        try:
            import ctypes

            SYNCHRONIZE = 0x00100000
            handle = ctypes.windll.kernel32.OpenProcess(SYNCHRONIZE, False, pid)
            if handle:
                ctypes.windll.kernel32.CloseHandle(handle)
                return True
            return False
        except Exception:
            return False
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def start_detached(config: AutonomyConfig) -> int:
    """Spawn a detached supervisor and return its PID (best effort)."""
    config.ensure_dirs()
    log = config.log_dir / "supervisor.stdout.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    argv = [
        sys.executable,
        "-m",
        "futodds.autonomy",
        "--work-dir",
        str(config.work_dir),
        "--repo-root",
        str(config.repo_root),
        "supervise",
    ]
    log_fh = open(log, "a", encoding="utf-8")
    if sys.platform == "win32":
        flags = 0x00000008 | 0x00000200  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
        import subprocess

        proc = subprocess.Popen(argv, stdout=log_fh, stderr=subprocess.STDOUT, creationflags=flags, close_fds=True)
    else:
        import subprocess

        proc = subprocess.Popen(
            argv,
            stdout=log_fh,
            stderr=subprocess.STDOUT,
            start_new_session=True,
            close_fds=True,
        )
    return int(proc.pid)
