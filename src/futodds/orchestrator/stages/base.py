"""Shared stage context and result types."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from futodds.orchestrator.atomic import atomic_write_json, canonicalize_for_product
from futodds.orchestrator.checkpoint import CheckpointStore
from futodds.orchestrator.config import OrchestratorConfig
from futodds.orchestrator.drive_sync import DriveTransport, RemoteFile


@dataclass
class StageResult:
    stage: str
    outputs: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    skipped: bool = False
    skip_reason: str | None = None

    @property
    def output_paths(self) -> list[Path]:
        return [Path(p) for p in self.outputs]


@dataclass
class RunContext:
    config: OrchestratorConfig
    store: CheckpointStore
    transport: DriveTransport
    # Test hooks. Never used in production CLI unless explicitly passed.
    after_outputs: Callable[[str, StageResult], None] | None = None
    mcp_call: Callable[..., Any] | None = None

    drive_listing: list[RemoteFile] | None = None

    def product(self, *parts: str) -> Path:
        path = self.config.products_dir.joinpath(*parts)
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def write_product_json(self, *parts: str, payload: dict) -> Path:
        path = self.product(*parts)
        atomic_write_json(path, canonicalize_for_product(payload, self.config.work_dir))
        return path
