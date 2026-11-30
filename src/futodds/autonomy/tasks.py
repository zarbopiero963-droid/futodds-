"""Task catalog wired to existing repo entrypoints.

Heavy tasks (isolated Parquet ingest, train-eval) share the ``heavy`` mutex so
they never run at the same time. Production Parquet is enqueued as BLOCKED
until the PR #16 handover gate passes. Entry points that are not on main
(for example ``scripts/train_prematch_engines.py``) are marked BLOCKED.
No AI/LLM subprocess is ever defined here.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any, Callable

from futodds.autonomy.config import HEAVY_MUTEX, AutonomyConfig
from futodds.autonomy.gates import assess_parquet_production
from futodds.autonomy.queue import Task, TaskQueue

Handler = Callable[[Task, AutonomyConfig], dict[str, Any]]

FORBIDDEN_SUBSTRINGS = (
    "openrouter",
    "openai",
    "anthropic",
    "betwatch",
    "chatgpt",
)


def _python() -> str:
    return sys.executable


def _run(argv: list[str], *, cwd: Path, timeout: int = 3600, extra_env: dict[str, str] | None = None) -> dict[str, Any]:
    import subprocess

    joined = " ".join(argv).lower()
    for token in FORBIDDEN_SUBSTRINGS:
        if token in joined:
            raise RuntimeError(f"refusing to invoke command containing {token!r}")
    env = os.environ.copy()
    if extra_env:
        env.update(extra_env)
    # Fail closed: never allow a child to target Codex MASTER.
    env.setdefault("FUTODDS_PARQUET_MODE", "isolated")
    env.pop("FUTODDS_ALLOW_CODEX_MASTER_WRITE", None)
    proc = subprocess.run(
        argv,
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )
    if proc.returncode != 0:
        tail = (proc.stderr or proc.stdout or "")[-4000:]
        raise RuntimeError(f"command failed rc={proc.returncode}: {tail}")
    return {
        "argv": argv,
        "returncode": proc.returncode,
        "stdout_tail": (proc.stdout or "")[-2000:],
        "codex_master_written": False,
    }


def _orch(config: AutonomyConfig, *stage: str, extra: list[str] | None = None) -> list[str]:
    args = [
        _python(),
        "-m",
        "futodds.orchestrator",
        "--work-dir",
        str(config.work_dir / "pipeline"),
        "--drive-mode",
        config.drive_mode,
        *stage,
    ]
    if extra:
        args.extend(extra)
    return args


def handle_orchestrator_stage(task: Task, config: AutonomyConfig) -> dict[str, Any]:
    stage = str((task.payload or {}).get("stage") or task.id)
    return _run(_orch(config, stage, "--resume"), cwd=config.repo_root)


def handle_daily_report(task: Task, config: AutonomyConfig) -> dict[str, Any]:
    from futodds.autonomy.reports import write_progress_report

    paths = write_progress_report(config)
    return {"outputs": [str(p) for p in paths], "codex_master_written": False}


def handle_backup_sync(task: Task, config: AutonomyConfig) -> dict[str, Any]:
    from futodds.autonomy.backup import sync_checkpoints

    return sync_checkpoints(config)


def handle_parquet_isolated(task: Task, config: AutonomyConfig) -> dict[str, Any]:
    """Isolated Parquet only. Uses the official orchestrator stage on main."""
    if config.parquet_mode == "production":
        gate = assess_parquet_production()
        if not gate.allowed:
            raise RuntimeError(f"refusing production parquet path: {gate.reason}")
    return _run(_orch(config, "ingest-parquet", "--resume"), cwd=config.repo_root)


def handle_parquet_production(task: Task, config: AutonomyConfig) -> dict[str, Any]:
    gate = assess_parquet_production()
    if not gate.allowed:
        raise _Blocked(gate.reason)
    runner_mod = "futodds.parquet_master"
    argv = [
        _python(),
        "-m",
        runner_mod,
        "run",
        "--authorize-takeover",
    ]
    # Still never reached unless the gate passed (PR #16 + handover record).
    return _run(argv, cwd=config.repo_root)


TRAIN_SCRIPT = "scripts/train_prematch_engines.py"
TRAIN_COVERED_REASON = (
    "walk-forward, calibration and same-sample comparison are performed by "
    "scripts/train_prematch_engines.py; there is no separate CLI"
)


def handle_prematch_engine_training(task: Task, config: AutonomyConfig) -> dict[str, Any]:
    """Run the official PRE-MATCH training script when it is present on this checkout."""
    entry = str((task.payload or {}).get("entrypoint") or TRAIN_SCRIPT)
    script = config.repo_root / entry
    if not script.is_file():
        raise _Blocked(f"entrypoint {entry} is not present on this checkout (not yet merged to main)")
    timeout = int((task.payload or {}).get("timeout_seconds") or 6 * 3600)
    result = _run([_python(), str(script)], cwd=config.repo_root, timeout=timeout)
    result["entrypoint"] = entry
    return result


def handle_missing_entrypoint(task: Task, config: AutonomyConfig) -> dict[str, Any]:
    payload = task.payload or {}
    entry = payload.get("entrypoint") or task.name
    script = config.repo_root / str(entry)
    if Path(str(entry)).as_posix() == TRAIN_SCRIPT or entry == TRAIN_SCRIPT:
        return handle_prematch_engine_training(task, config)
    if script.is_file() and entry.endswith(".py") and "scripts/" in str(entry).replace("\\", "/"):
        return handle_prematch_engine_training(task, config)
    if script.is_file():
        raise _Blocked(TRAIN_COVERED_REASON)
    raise _Blocked(f"entrypoint {entry} is not present on this checkout (not yet merged to main)")


class _Blocked(RuntimeError):
    """Handler requests a persistent BLOCKED state rather than a retryable fail."""


HANDLERS: dict[str, Handler] = {
    "orch_sync_drive": handle_orchestrator_stage,
    "orch_ingest_csv": handle_orchestrator_stage,
    "orch_build_dw": handle_orchestrator_stage,
    "orch_build_profiles": handle_orchestrator_stage,
    "orch_train_eval": handle_orchestrator_stage,
    "parquet_isolated": handle_parquet_isolated,
    "parquet_production": handle_parquet_production,
    "prematch_engine_training": handle_prematch_engine_training,
    "prematch_walkforward": handle_missing_entrypoint,
    "prematch_calibration": handle_missing_entrypoint,
    "prematch_comparison": handle_missing_entrypoint,
    "daily_progress_report": handle_daily_report,
    "checkpoint_backup": handle_backup_sync,
}


def dispatch(task: Task, config: AutonomyConfig) -> dict[str, Any]:
    handler = HANDLERS.get(task.name)
    if handler is None:
        raise RuntimeError(f"no handler for task name {task.name!r}")
    return handler(task, config)


def _exists_on_main(repo_root: Path, rel: str) -> bool:
    return (repo_root / rel).is_file()


def default_catalog(config: AutonomyConfig) -> list[Task]:
    """Build the default DAG for this checkout and host profile."""
    max_a = config.max_attempts
    base = config.backoff_base_seconds
    cap = config.backoff_cap_seconds
    tasks: list[Task] = [
        Task(
            id="daily_progress_report",
            name="daily_progress_report",
            resource_class="light",
            max_attempts=max_a,
            backoff_base_seconds=base,
            backoff_cap_seconds=cap,
        ),
        Task(
            id="checkpoint_backup",
            name="checkpoint_backup",
            resource_class="light",
            depends_on=("daily_progress_report",),
            max_attempts=max_a,
            backoff_base_seconds=base,
            backoff_cap_seconds=cap,
        ),
    ]

    # Safe, existing PRE-MATCH stages (on main since PR #14).
    light_stages = [
        ("orch_sync_drive", "sync-drive", ()),
        ("orch_ingest_csv", "ingest-csv", ("orch_sync_drive",)),
        ("orch_build_dw", "build-dw", ("orch_ingest_csv",)),
        ("orch_build_profiles", "build-profiles", ("orch_build_dw",)),
    ]
    for tid, stage, deps in light_stages:
        tasks.append(
            Task(
                id=tid,
                name=tid,
                depends_on=deps,
                resource_class="light",
                payload={"stage": stage},
                max_attempts=max_a,
                backoff_base_seconds=base,
                backoff_cap_seconds=cap,
            )
        )

    # Heavy work is mutexed: isolated parquet XOR train-eval.
    if config.allow_heavy and not (config.host_profile in {"shared-vps"} and config.safe_only):
        tasks.append(
            Task(
                id="parquet_isolated",
                name="parquet_isolated",
                depends_on=("orch_sync_drive",),
                resource_class="heavy",
                mutex_group=HEAVY_MUTEX,
                max_attempts=max_a,
                backoff_base_seconds=base,
                backoff_cap_seconds=cap,
            )
        )
        tasks.append(
            Task(
                id="orch_train_eval",
                name="orch_train_eval",
                depends_on=("orch_build_profiles",),
                resource_class="heavy",
                mutex_group=HEAVY_MUTEX,
                payload={"stage": "train-eval"},
                max_attempts=max_a,
                backoff_base_seconds=base,
                backoff_cap_seconds=cap,
            )
        )

    # Production parquet: visible and BLOCKED until the handover gate passes.
    tasks.append(
        Task(
            id="parquet_production",
            name="parquet_production",
            status="BLOCKED",
            resource_class="heavy",
            mutex_group=HEAVY_MUTEX,
            blocked_reason="production Parquet is gated on PR #16 merge and a valid handover record",
            max_attempts=1,
        )
    )

    # Official training CLI (PR #27). Walk-forward / calibration / comparison
    # live inside that script; satellite tasks stay BLOCKED so they are not run twice.
    train_script = config.repo_root / TRAIN_SCRIPT
    if train_script.is_file():
        tasks.append(
            Task(
                id="prematch_engine_training",
                name="prematch_engine_training",
                depends_on=("orch_ingest_csv",),
                resource_class="heavy",
                mutex_group=HEAVY_MUTEX,
                payload={"entrypoint": TRAIN_SCRIPT},
                max_attempts=max_a,
                backoff_base_seconds=base,
                backoff_cap_seconds=cap,
            )
        )
        covered_reason = TRAIN_COVERED_REASON
    else:
        tasks.append(
            Task(
                id="prematch_engine_training",
                name="prematch_engine_training",
                status="BLOCKED",
                resource_class="heavy",
                mutex_group=HEAVY_MUTEX,
                payload={"entrypoint": TRAIN_SCRIPT},
                blocked_reason=f"entrypoint {TRAIN_SCRIPT} is not present on this checkout (not yet merged to main)",
                max_attempts=1,
            )
        )
        covered_reason = f"entrypoint {TRAIN_SCRIPT} is not present on this checkout (not yet merged to main)"
    for tid, rel in (
        ("prematch_walkforward", "src/futodds/engines/league_walkforward.py"),
        ("prematch_calibration", "src/futodds/engines/calibration.py"),
        ("prematch_comparison", TRAIN_SCRIPT),
    ):
        tasks.append(
            Task(
                id=tid,
                name=tid,
                status="BLOCKED",
                resource_class="heavy",
                mutex_group=HEAVY_MUTEX,
                payload={"entrypoint": rel},
                blocked_reason=covered_reason,
                max_attempts=1,
            )
        )
    return tasks


def seed_queue(queue: TaskQueue, config: AutonomyConfig) -> list[Task]:
    seeded: list[Task] = []
    for task in default_catalog(config):
        if queue.get(task.id) is None:
            queue.enqueue(task)
            seeded.append(task)
    # Re-assert the production gate if a previous seed left it PENDING.
    gate = assess_parquet_production()
    prod = queue.get("parquet_production")
    if prod is not None and prod.status != "PASS":
        if not gate.allowed and prod.status != "BLOCKED":
            queue.block(prod.id, gate.reason)
    # Re-assert satellite training tasks so an older seed cannot run the script four times.
    for tid in ("prematch_walkforward", "prematch_calibration", "prematch_comparison"):
        existing = queue.get(tid)
        if existing is not None and existing.status not in {"PASS", "BLOCKED"}:
            queue.block(tid, TRAIN_COVERED_REASON if (config.repo_root / TRAIN_SCRIPT).is_file() else existing.blocked_reason or TRAIN_COVERED_REASON)
    return seeded
