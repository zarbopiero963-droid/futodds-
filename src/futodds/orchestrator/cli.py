"""Command-line entrypoint: ``python -m futodds.orchestrator``."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from futodds.orchestrator import dag
from futodds.orchestrator.config import OrchestratorConfig
from futodds.orchestrator.errors import (
    EXIT_ERROR,
    EXIT_INTEGRITY,
    EXIT_LOCK,
    EXIT_OK,
    IntegrityError,
    LockError,
    OrchestratorError,
)
from futodds.orchestrator.runner import PipelineReport, run_pipeline, run_single_stage


def _add_global_flags(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--work-dir", type=Path, default=Path("var/orchestrator"), help="Working directory (isolated; never a Codex MASTER path).")
    parser.add_argument("--state-dir", type=Path, default=None, help="Override state/checkpoint/lock directory.")
    parser.add_argument(
        "--drive-mode",
        choices=("local-mirror", "google-drive", "mcp"),
        default="local-mirror",
    )
    parser.add_argument("--mirror-root", type=Path, default=None, help="Local Drive mirror root (local-mirror mode).")
    parser.add_argument("--codex-lock-path", type=Path, default=None, help="Optional Codex MASTER_LOCK.json for read-only inspection.")
    parser.add_argument("--science-outputs", type=Path, default=None, help="Directory of mandatory REAL_DATA artefacts for the verify stage.")
    parser.add_argument("--workers", type=int, default=1, help="Parallel workers for ingest-parquet (commit stays chronological).")
    parser.add_argument("--stale-lock-seconds", type=int, default=3600)
    parser.add_argument("--resume", action="store_true", help="Skip completed stages whose input fingerprints are unchanged.")
    parser.add_argument("--dry-run", action="store_true", help="Print the plan without writing artefacts or checkpoints.")
    parser.add_argument("--strict-data", action="store_true", help="Fail-closed verify if mandatory REAL_DATA datasets are missing.")
    parser.add_argument("--json", action="store_true", help="Write the pipeline report as JSON on stdout.")


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    _add_global_flags(common)
    parser = argparse.ArgumentParser(
        prog="python -m futodds.orchestrator",
        description=(
            "FUTODDS central PRE-MATCH pipeline orchestrator. "
            "Idempotent, incremental, crash-resumable. Never writes Codex Parquet MASTER."
        ),
        parents=[common],
    )
    sub = parser.add_subparsers(dest="command", required=True)

    for name in dag.STAGE_ORDER:
        sub.add_parser(name, help=f"Run the '{name}' stage only.", parents=[common])

    run_all = sub.add_parser(
        "run-all",
        help="Run the official DAG-ordered PRE-MATCH pipeline.",
        parents=[common],
    )
    run_all.add_argument("--from-stage", dest="from_stage", default=None, help="Start at this stage (inclusive).")
    run_all.add_argument(
        "--only",
        default=None,
        help="Comma-separated subset of stages (official DAG order is preserved).",
    )
    return parser


def _config_from_args(args: argparse.Namespace) -> OrchestratorConfig:
    return OrchestratorConfig(
        work_dir=args.work_dir,
        drive_mode=args.drive_mode,
        mirror_root=args.mirror_root,
        state_dir=args.state_dir,
        workers=args.workers,
        stale_lock_seconds=args.stale_lock_seconds,
        dry_run=bool(args.dry_run),
        resume=bool(args.resume),
        from_stage=getattr(args, "from_stage", None),
        only_stages=tuple(s.strip() for s in (getattr(args, "only", None) or "").split(",") if s.strip()),
        strict_data=bool(args.strict_data),
        science_outputs_dir=args.science_outputs,
        codex_lock_path=args.codex_lock_path,
    )


def _print_report(report: PipelineReport, *, as_json: bool) -> None:
    if as_json:
        print(json.dumps(report.to_dict(), indent=2, sort_keys=True, default=str))
        return
    status = "OK" if report.success else "FAILED"
    mode = "DRY-RUN" if report.dry_run else ("RESUME" if report.resumed else "RUN")
    print(f"FUTODDS orchestrator [{mode}] {status}")
    for item in report.stages:
        extra = f" ({item.reason})" if item.reason else ""
        print(f"  - {item.stage}: {item.action}{extra}")
    if report.manifest_digest:
        print(f"product manifest SHA-256: {report.manifest_digest}")
    if report.error:
        print(f"error: {report.error}", file=sys.stderr)


def dispatch(args: argparse.Namespace) -> PipelineReport:
    config = _config_from_args(args)
    command = args.command
    if command == "run-all":
        only = [s.strip() for s in (args.only or "").split(",") if s.strip()] or None
        return run_pipeline(config, from_stage=args.from_stage, only=only, resume=config.resume, dry_run=config.dry_run)
    return run_single_stage(config, command, resume=config.resume, dry_run=config.dry_run)


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    try:
        report = dispatch(args)
    except LockError as exc:
        print(f"lock error: {exc}", file=sys.stderr)
        return EXIT_LOCK
    except IntegrityError as exc:
        print(f"integrity error: {exc}", file=sys.stderr)
        return EXIT_INTEGRITY
    except OrchestratorError as exc:
        print(f"orchestrator error: {exc}", file=sys.stderr)
        return EXIT_ERROR
    _print_report(report, as_json=bool(args.json))
    if not report.success:
        if report.error and "IntegrityError" in report.error:
            return EXIT_INTEGRITY
        if report.error and "LockError" in report.error:
            return EXIT_LOCK
        return EXIT_ERROR
    return EXIT_OK


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
