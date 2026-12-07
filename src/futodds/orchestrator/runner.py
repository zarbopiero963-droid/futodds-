"""Pipeline execution engine: idempotent, incremental, crash-resumable."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

from futodds.orchestrator.checkpoint import CheckpointStore, fingerprint_stage_inputs
from futodds.orchestrator.config import OrchestratorConfig
from futodds.orchestrator.dag import resolve_plan
from futodds.orchestrator.drive_sync import DriveTransport, list_source_files, make_transport
from futodds.orchestrator.errors import IntegrityError, LockError, OrchestratorError, StageError
from futodds.orchestrator.fingerprints import manifest_for_paths
from futodds.orchestrator.locks import PipelineLock
from futodds.orchestrator.stages import STAGE_INPUTS, STAGE_RUNNERS
from futodds.orchestrator.stages.base import RunContext, StageResult


@dataclass
class StageOutcome:
    stage: str
    action: str  # ran | skipped | planned | failed
    reason: str | None = None
    outputs: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class PipelineReport:
    stages: list[StageOutcome]
    dry_run: bool
    resumed: bool
    success: bool
    error: str | None = None
    manifest_digest: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "stages": [
                {
                    "stage": s.stage,
                    "action": s.action,
                    "reason": s.reason,
                    "outputs": s.outputs,
                    "metadata": s.metadata,
                }
                for s in self.stages
            ],
            "dry_run": self.dry_run,
            "resumed": self.resumed,
            "success": self.success,
            "error": self.error,
            "manifest_digest": self.manifest_digest,
            "codex_master_written": False,
        }


def build_context(
    config: OrchestratorConfig,
    *,
    transport: DriveTransport | None = None,
    store: CheckpointStore | None = None,
    after_outputs=None,
    mcp_call=None,
) -> RunContext:
    if transport is None:
        mirror = config.mirror_root
        if config.drive_mode == "local-mirror" and mirror is None:
            mirror = Path(config.work_dir) / "drive_mirror"
            mirror.mkdir(parents=True, exist_ok=True)
        transport = make_transport(config.drive_mode, mirror_root=mirror, mcp_call=mcp_call)
    if store is None:
        store = CheckpointStore(config.checkpoint_path)
    return RunContext(config=config, store=store, transport=transport, after_outputs=after_outputs, mcp_call=mcp_call)


def _fingerprint(ctx: RunContext, stage: str) -> str:
    paths = list(STAGE_INPUTS[stage](ctx))
    extra: dict[str, Any] = {"stage": stage, "parquet_target": ctx.config.parquet_target}
    if stage == "sync-drive":
        listing = list_source_files(ctx.transport)
        ctx.drive_listing = listing
        extra["verified_restore_version"] = 1
        extra["remote"] = sorted(
            ((item.path, item.size, item.sha256, item.file_id) for item in listing),
            key=repr,
        )
    return fingerprint_stage_inputs(paths, extra=extra)


def run_pipeline(
    config: OrchestratorConfig,
    *,
    from_stage: str | None = None,
    only: Iterable[str] | None = None,
    resume: bool | None = None,
    dry_run: bool | None = None,
    transport: DriveTransport | None = None,
    after_outputs=None,
    mcp_call=None,
    acquire_lock: bool = True,
) -> PipelineReport:
    """Execute the official DAG (or a subset) with skip / resume semantics."""
    resume = config.resume if resume is None else bool(resume)
    dry_run = config.dry_run if dry_run is None else bool(dry_run)
    planned = resolve_plan(from_stage=from_stage or config.from_stage, only=list(only) if only is not None else (config.only_stages or None))
    if not dry_run:
        config.ensure_dirs()
    ctx = build_context(config, transport=transport, after_outputs=after_outputs, mcp_call=mcp_call)
    outcomes: list[StageOutcome] = []

    if dry_run:
        for name in planned:
            fp = _fingerprint(ctx, name)
            will_skip = resume and ctx.store.should_skip(name, fp)
            outcomes.append(
                StageOutcome(
                    stage=name,
                    action="planned",
                    reason="skip_unchanged" if will_skip else "would_run",
                )
            )
        return PipelineReport(stages=outcomes, dry_run=True, resumed=resume, success=True)

    lock = PipelineLock(config.lock_path, stale_seconds=config.stale_lock_seconds) if acquire_lock else None
    if lock is not None:
        lock.acquire(stage=planned[0] if planned else "run-all")
    try:
        for name in planned:
            fp = _fingerprint(ctx, name)
            if ctx.store.should_skip(name, fp):
                record = ctx.store.get(name)
                ctx.store.mark_skipped(name, "unchanged_inputs_and_verified_outputs", input_fingerprint=fp)
                # Keep status semantics: should_skip requires completed; we record a skip
                # event but restore completed so a later resume still sees the artefacts.
                ctx.store.mark_completed(
                    name,
                    outputs=list(record.outputs) if record else [],
                    output_fingerprint=record.output_fingerprint if record else None,
                )
                # Re-stamp input fingerprint (mark_completed does not clear it).
                rec = ctx.store.get(name)
                if rec is not None:
                    rec.input_fingerprint = fp
                    rec.skip_reason = "unchanged_inputs_and_verified_outputs"
                    ctx.store._put(rec)
                outcomes.append(
                    StageOutcome(
                        stage=name,
                        action="skipped",
                        reason="unchanged_inputs_and_verified_outputs",
                        outputs=list(record.outputs) if record else [],
                    )
                )
                continue
            ctx.store.mark_running(name, fp)
            try:
                result: StageResult = STAGE_RUNNERS[name](ctx)
                if ctx.after_outputs is not None:
                    ctx.after_outputs(name, result)
                ctx.store.mark_completed(name, outputs=list(result.outputs))
                # Persist the input fingerprint after completion.
                rec = ctx.store.get(name)
                if rec is not None:
                    rec.input_fingerprint = fp
                    rec.status = "completed"
                    ctx.store._put(rec)
                outcomes.append(
                    StageOutcome(
                        stage=name,
                        action="ran",
                        outputs=list(result.outputs),
                        metadata=dict(result.metadata),
                    )
                )
            except Exception as exc:
                ctx.store.mark_failed(name, f"{type(exc).__name__}: {exc}")
                outcomes.append(StageOutcome(stage=name, action="failed", reason=str(exc)))
                digest = _products_digest(config)
                return PipelineReport(
                    stages=outcomes,
                    dry_run=False,
                    resumed=resume,
                    success=False,
                    error=f"{type(exc).__name__}: {exc}",
                    manifest_digest=digest,
                )
        digest = _products_digest(config)
        return PipelineReport(stages=outcomes, dry_run=False, resumed=resume, success=True, manifest_digest=digest)
    finally:
        if lock is not None:
            lock.release()


def _products_digest(config: OrchestratorConfig) -> str | None:
    products = Path(config.products_dir)
    if not products.exists():
        return None
    return manifest_for_paths([products], root=products)["digest"]


def run_single_stage(config: OrchestratorConfig, stage: str, **kwargs: Any) -> PipelineReport:
    return run_pipeline(config, only=[stage], **kwargs)
