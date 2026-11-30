"""CLI: ``python -m futodds.autonomy``."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from futodds.autonomy.config import AutonomyConfig
from futodds.autonomy.engine import Engine
from futodds.autonomy.gates import assess_parquet_production
from futodds.autonomy.guards import ResourceGuard, apply_low_priority
from futodds.autonomy.queue import TaskQueue
from futodds.autonomy.reports import write_progress_report
from futodds.autonomy.supervisor import Supervisor, start_detached
from futodds.autonomy.tasks import seed_queue


def _add_common(p: argparse.ArgumentParser) -> None:
    p.add_argument("--work-dir", type=Path, default=Path("var/autonomy"))
    p.add_argument("--repo-root", type=Path, default=Path("."))
    p.add_argument("--host-profile", default=None)
    p.add_argument("--workers", type=int, default=None)
    p.add_argument("--allow-heavy", action="store_true", default=None)
    p.add_argument("--no-heavy", action="store_true")
    p.add_argument("--safe-only", action="store_true", default=True)
    p.add_argument("--parquet-mode", choices=("isolated", "production"), default=None)


def _config(args: argparse.Namespace) -> AutonomyConfig:
    overrides: dict = {}
    if args.host_profile:
        overrides["host_profile"] = args.host_profile
    if args.workers is not None:
        overrides["workers"] = args.workers
    if args.no_heavy:
        overrides["allow_heavy"] = False
    elif args.allow_heavy:
        overrides["allow_heavy"] = True
    if args.parquet_mode:
        overrides["parquet_mode"] = args.parquet_mode
    if getattr(args, "safe_only", True):
        overrides["safe_only"] = True
    cfg = AutonomyConfig.from_env(work_dir=args.work_dir, repo_root=args.repo_root, **overrides)
    cfg.ensure_dirs()
    return cfg


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m futodds.autonomy",
        description="FUTODDS autonomous orchestrator. No AI calls. Isolated Parquet only until PR #16 handover.",
    )
    _add_common(parser)
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("status", help="Print queue counts, resources and the production gate.")
    sub.add_parser("seed", help="Enqueue the default catalog (idempotent).")
    sub.add_parser("run-once", help="Execute a single engine tick.")
    sub.add_parser("report", help="Write the Markdown+JSON progress report.")
    p = sub.add_parser("supervise", help="Run the persistent supervisor loop in the foreground.")
    p.add_argument("--max-ticks", type=int, default=None)
    sub.add_parser("start", help="Detach a supervisor (setsid / Windows detached process).")
    sub.add_parser("pause", help="Set the operator pause flag (no new work).")
    sub.add_parser("resume", help="Clear the operator pause flag.")
    return parser


def _print(payload: object) -> None:
    print(json.dumps(payload, indent=2, sort_keys=True, default=str))


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    cfg = _config(args)
    if args.command == "status":
        queue = TaskQueue(cfg.queue_path)
        snap = ResourceGuard(cfg).snapshot(pause_flag=cfg.pause_flag.exists())
        _print(
            {
                "pid_path": str(cfg.pid_path),
                "queue": str(cfg.queue_path),
                "counts": queue.counts() if cfg.queue_path.exists() else {},
                "resources": snap.to_dict(),
                "priority": apply_low_priority(cfg.process_priority),
                "parquet_gate": assess_parquet_production().to_dict(),
                "host_profile": cfg.host_profile,
                "allow_heavy": cfg.allow_heavy,
                "workers": cfg.workers,
            }
        )
        return 0
    if args.command == "seed":
        seeded = seed_queue(TaskQueue(cfg.queue_path), cfg)
        _print({"seeded": [t.id for t in seeded], "counts": TaskQueue(cfg.queue_path).counts()})
        return 0
    if args.command == "run-once":
        result = Engine(cfg).tick()
        _print(result)
        return 0
    if args.command == "report":
        seed_queue(TaskQueue(cfg.queue_path), cfg)
        paths = write_progress_report(cfg)
        _print({"outputs": [str(p) for p in paths]})
        return 0
    if args.command == "supervise":
        return Supervisor(cfg).run(max_ticks=args.max_ticks)
    if args.command == "start":
        pid = start_detached(cfg)
        _print({"detached_pid": pid, "pid_file": str(cfg.pid_path), "log": str(cfg.log_dir / "supervisor.stdout.log")})
        return 0
    if args.command == "pause":
        cfg.pause_flag.write_text("paused\n", encoding="utf-8")
        _print({"paused": True, "flag": str(cfg.pause_flag)})
        return 0
    if args.command == "resume":
        if cfg.pause_flag.exists():
            cfg.pause_flag.unlink()
        _print({"paused": False})
        return 0
    parser.error(f"unknown command {args.command}")
    return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
