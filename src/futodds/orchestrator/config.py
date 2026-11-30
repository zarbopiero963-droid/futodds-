"""Orchestrator configuration (paths, drive transport, isolation flags)."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from futodds.orchestrator.errors import CodexMasterWriteError, ConfigurationError

DEFAULT_DRIVE_MODE = "local-mirror"
ALLOWED_DRIVE_MODES = ("local-mirror", "google-drive", "mcp")
ALLOWED_PARQUET_TARGETS = ("isolated", "codex-master")


@dataclass
class OrchestratorConfig:
    work_dir: Path
    drive_mode: str = DEFAULT_DRIVE_MODE
    mirror_root: Path | None = None
    state_dir: Path | None = None
    checkpoint_path: Path | None = None
    lock_path: Path | None = None
    incoming_dir: Path | None = None
    science_outputs_dir: Path | None = None
    workers: int = 1
    stale_lock_seconds: int = 3600
    dry_run: bool = False
    resume: bool = False
    from_stage: str | None = None
    only_stages: tuple[str, ...] = ()
    parquet_target: str = "isolated"
    allow_codex_master_write: bool = False
    codex_lock_path: Path | None = None
    strict_data: bool = False
    extra: dict[str, object] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.work_dir = Path(self.work_dir)
        if self.state_dir is None:
            self.state_dir = self.work_dir / "state"
        else:
            self.state_dir = Path(self.state_dir)
        if self.checkpoint_path is None:
            self.checkpoint_path = self.state_dir / "checkpoint.json"
        else:
            self.checkpoint_path = Path(self.checkpoint_path)
        if self.lock_path is None:
            self.lock_path = self.state_dir / "orchestrator.lock"
        else:
            self.lock_path = Path(self.lock_path)
        if self.incoming_dir is None:
            self.incoming_dir = self.work_dir / "incoming"
        else:
            self.incoming_dir = Path(self.incoming_dir)
        if self.mirror_root is not None:
            self.mirror_root = Path(self.mirror_root)
        if self.science_outputs_dir is not None:
            self.science_outputs_dir = Path(self.science_outputs_dir)
        if self.codex_lock_path is not None:
            self.codex_lock_path = Path(self.codex_lock_path)
        self.drive_mode = (self.drive_mode or DEFAULT_DRIVE_MODE).strip().lower()
        if self.drive_mode not in ALLOWED_DRIVE_MODES:
            raise ConfigurationError(
                f"Unknown drive mode {self.drive_mode!r}. Expected one of {ALLOWED_DRIVE_MODES}."
            )
        self.parquet_target = (self.parquet_target or "isolated").strip().lower()
        if self.parquet_target not in ALLOWED_PARQUET_TARGETS:
            raise ConfigurationError(
                f"Unknown parquet target {self.parquet_target!r}. "
                f"Expected one of {ALLOWED_PARQUET_TARGETS}."
            )
        if self.parquet_target == "codex-master" or self.allow_codex_master_write:
            # Permanent isolation: this orchestrator never writes Codex MASTER
            # unless a later owner mandate explicitly flips a separate, audited
            # code path. The flag is accepted so the refusal stays explicit.
            raise CodexMasterWriteError(
                "Codex Parquet MASTER writes are not authorised for this "
                "orchestrator (t430u/t432u: isolated preparation only; wait for "
                "Codex lock release and owner confirmation before any MASTER write)."
            )
        self.workers = max(1, int(self.workers))

    @property
    def products_dir(self) -> Path:
        return self.work_dir / "products"

    def ensure_dirs(self) -> None:
        for path in (
            self.work_dir,
            self.state_dir,
            self.incoming_dir,
            self.products_dir,
            self.work_dir / "csv_normalized",
            self.work_dir / "parquet_isolated",
            self.work_dir / "reconcile",
            self.work_dir / "warehouse",
            self.work_dir / "profiles",
            self.work_dir / "science",
            self.work_dir / "benchmark",
            self.work_dir / "predictions",
        ):
            Path(path).mkdir(parents=True, exist_ok=True)

    @classmethod
    def from_env(cls, work_dir: str | Path, **overrides: object) -> "OrchestratorConfig":
        kwargs: dict[str, object] = {
            "work_dir": Path(work_dir),
            "drive_mode": os.environ.get("FUTODDS_ORCH_DRIVE_MODE", DEFAULT_DRIVE_MODE),
            "workers": int(os.environ.get("FUTODDS_ORCH_WORKERS", "1")),
            "stale_lock_seconds": int(os.environ.get("FUTODDS_ORCH_STALE_LOCK_SECONDS", "3600")),
            "strict_data": os.environ.get("FUTODDS_STRICT_DATA", "").strip().lower() in {"1", "true", "yes", "on"},
        }
        mirror = os.environ.get("FUTODDS_ORCH_MIRROR_ROOT")
        if mirror:
            kwargs["mirror_root"] = Path(mirror)
        science = os.environ.get("FUTODDS_SCIENCE_OUTPUTS")
        if science:
            kwargs["science_outputs_dir"] = Path(science)
        lock = os.environ.get("FUTODDS_CODEX_LOCK_PATH")
        if lock:
            kwargs["codex_lock_path"] = Path(lock)
        kwargs.update(overrides)
        return cls(**kwargs)  # type: ignore[arg-type]
