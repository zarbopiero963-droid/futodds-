"""Host-aware configuration. Environment variable *names* only; no secrets."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

# Conservative defaults. shared-vps is used only when the operator sets the
# profile; a dedicated 4 GiB host still keeps an OS safety margin.
DEFAULT_MIN_FREE_RAM_MB = 700
DEFAULT_CPU_PAUSE_PERCENT = 70.0
DEFAULT_CPU_WINDOW_SECONDS = 30
DEFAULT_MIN_FREE_DISK_MB = 2048
DEFAULT_WORKERS = 1
HEAVY_MUTEX = "heavy"


def _env(name: str, default: str | None = None) -> str | None:
    value = os.environ.get(name)
    if value is None or value.strip() == "":
        return default
    return value.strip()


def _env_int(name: str, default: int) -> int:
    raw = _env(name)
    return default if raw is None else int(raw)


def _env_float(name: str, default: float) -> float:
    raw = _env(name)
    return default if raw is None else float(raw)


def _env_bool(name: str, default: bool = False) -> bool:
    raw = _env(name)
    if raw is None:
        return default
    return raw.lower() in {"1", "true", "yes", "on"}


def detect_host_profile() -> str:
    explicit = _env("FUTODDS_HOST_PROFILE")
    if explicit:
        return explicit.lower()
    return "box"


@dataclass
class AutonomyConfig:
    work_dir: Path
    repo_root: Path
    host_profile: str = "box"
    workers: int = DEFAULT_WORKERS
    min_free_ram_mb: int = DEFAULT_MIN_FREE_RAM_MB
    min_free_disk_mb: int = DEFAULT_MIN_FREE_DISK_MB
    cpu_pause_percent: float = DEFAULT_CPU_PAUSE_PERCENT
    cpu_window_seconds: int = DEFAULT_CPU_WINDOW_SECONDS
    process_priority: str = "below_normal"  # below_normal | idle
    allow_heavy: bool = False
    parquet_mode: str = "isolated"  # isolated | production
    safe_only: bool = True
    stale_heartbeat_seconds: int = 90
    tick_seconds: float = 2.0
    max_attempts: int = 3
    backoff_base_seconds: float = 5.0
    backoff_cap_seconds: float = 300.0
    drive_mode: str = "local-mirror"

    def __post_init__(self) -> None:
        self.work_dir = Path(self.work_dir)
        self.repo_root = Path(self.repo_root)
        self.host_profile = (self.host_profile or "box").lower()
        self.parquet_mode = (self.parquet_mode or "isolated").lower()
        if self.parquet_mode not in {"isolated", "production"}:
            self.parquet_mode = "isolated"
        self.workers = max(1, int(self.workers))
        # A 4 GiB class host must not start more than two workers; default is 1.
        if self.host_profile in {"shared-vps", "dedicated-vps", "windows-vps"}:
            self.workers = min(self.workers, 2)
        self.process_priority = (self.process_priority or "below_normal").lower()
        if self.process_priority not in {"below_normal", "idle"}:
            self.process_priority = "below_normal"

    @property
    def queue_path(self) -> Path:
        return self.work_dir / "state" / "queue.sqlite"

    @property
    def pid_path(self) -> Path:
        return self.work_dir / "state" / "supervisor.pid"

    @property
    def heartbeat_path(self) -> Path:
        return self.work_dir / "state" / "heartbeat.json"

    @property
    def log_dir(self) -> Path:
        return self.work_dir / "logs"

    @property
    def report_dir(self) -> Path:
        return self.work_dir / "reports"

    @property
    def backup_dir(self) -> Path:
        return self.work_dir / "backups"

    @property
    def pause_flag(self) -> Path:
        return self.work_dir / "state" / "PAUSE"

    def ensure_dirs(self) -> None:
        for path in (
            self.work_dir,
            self.work_dir / "state",
            self.log_dir,
            self.report_dir,
            self.backup_dir,
            self.work_dir / "drive_mirror",
        ):
            path.mkdir(parents=True, exist_ok=True)

    @classmethod
    def from_env(cls, *, work_dir: str | Path, repo_root: str | Path, **overrides: object) -> "AutonomyConfig":
        profile = detect_host_profile()
        allow_heavy_default = profile == "box"
        kwargs: dict[str, object] = {
            "work_dir": Path(work_dir),
            "repo_root": Path(repo_root),
            "host_profile": profile,
            "workers": _env_int("FUTODDS_AUTONOMY_WORKERS", DEFAULT_WORKERS),
            "min_free_ram_mb": _env_int("FUTODDS_MIN_FREE_RAM_MB", DEFAULT_MIN_FREE_RAM_MB),
            "min_free_disk_mb": _env_int("FUTODDS_MIN_FREE_DISK_MB", DEFAULT_MIN_FREE_DISK_MB),
            "cpu_pause_percent": _env_float("FUTODDS_CPU_PAUSE_PERCENT", DEFAULT_CPU_PAUSE_PERCENT),
            "cpu_window_seconds": _env_int("FUTODDS_CPU_WINDOW_SECONDS", DEFAULT_CPU_WINDOW_SECONDS),
            "process_priority": _env("FUTODDS_PROCESS_PRIORITY", "below_normal") or "below_normal",
            "allow_heavy": _env_bool("FUTODDS_ALLOW_HEAVY", allow_heavy_default),
            "parquet_mode": _env("FUTODDS_PARQUET_MODE", "isolated") or "isolated",
            "safe_only": _env_bool("FUTODDS_SAFE_ONLY", True),
            "stale_heartbeat_seconds": _env_int("FUTODDS_STALE_HEARTBEAT_SECONDS", 90),
            "drive_mode": _env("FUTODDS_ORCH_DRIVE_MODE", "local-mirror") or "local-mirror",
        }
        kwargs.update(overrides)
        return cls(**kwargs)  # type: ignore[arg-type]
