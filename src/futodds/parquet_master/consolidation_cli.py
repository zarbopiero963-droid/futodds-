"""Fail-closed CLI for the isolated 2025-09-16..18 consolidator.

Apply and rollback operate only on a marked isolated filesystem workspace.
No command discovers Drive or official MASTER paths.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Sequence

from futodds.parquet_master.consolidation import (
    authorize_apply,
    build_dry_run_plan,
    validate_plan,
)
from futodds.parquet_master.consolidation_persistent import PersistentIsolatedBackend
from futodds.parquet_master.consolidation_transaction import (
    IsolatedConsolidationTransaction,
    TransactionConflict,
)


def _read(path: str) -> dict[str, Any]:
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def _write(path: str | None, value: dict[str, Any]) -> None:
    rendered = json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    if path:
        target = Path(path)
        if target.exists():
            raise FileExistsError(f"refusing to overwrite existing output: {target}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered, encoding="utf-8")
    print(rendered, end="")


def cmd_dry_run(args: argparse.Namespace) -> int:
    plan = build_dry_run_plan(
        _read(args.snapshot),
        as_of_utc=args.as_of_utc,
        clock_skew_tolerance_seconds=args.clock_skew_tolerance_seconds,
    )
    _write(args.output, plan)
    return 0 if plan["verdict"] == "PASS" else 2


def cmd_validate(args: argparse.Namespace) -> int:
    current = _read(args.current_preconditions) if args.current_preconditions else None
    result = validate_plan(_read(args.plan), current_preconditions=current)
    _write(args.output, result)
    return 0 if result["verdict"] == "PASS" else 2


def _transaction(args: argparse.Namespace) -> tuple[dict[str, Any], IsolatedConsolidationTransaction]:
    plan = _read(args.plan)
    backend = PersistentIsolatedBackend(args.workspace)
    transaction = IsolatedConsolidationTransaction(
        plan=plan,
        backend=backend,
        fencing_token=args.fencing_token,
        timestamp_utc=args.timestamp_utc,
    )
    return plan, transaction


def cmd_apply(args: argparse.Namespace) -> int:
    plan, transaction = _transaction(args)
    current = _read(args.current_preconditions)
    gate = authorize_apply(
        plan,
        current_preconditions=current,
        explicit_authorization=args.authorize_apply,
        authorised_vps=args.authorized_vps,
        pr16_approved=args.pr16_approved,
        valid_lock=args.valid_lock,
        fencing_token=args.fencing_token,
    )
    if gate["verdict"] != "PASS":
        _write(args.output, {**gate, "status": "BLOCKED", "apply_performed": False})
        return 3
    stage = transaction.stage(current_preconditions=current)
    result = transaction.commit()
    payload = {
        "schema": "FUTODDS_MASTER_CONSOLIDATION_CLI_APPLY_V1",
        "verdict": "PASS",
        "status": result["status"],
        "stage_sha256": stage["stage_sha256"],
        "etag": result["etag"],
        "workspace_mode": "isolated",
        "official_writes": False,
    }
    _write(args.output, payload)
    return 0


def cmd_rollback(args: argparse.Namespace) -> int:
    _, transaction = _transaction(args)
    if not args.authorize_rollback:
        payload = {
            "schema": "FUTODDS_MASTER_CONSOLIDATION_CLI_ROLLBACK_V1",
            "verdict": "BLOCKED",
            "errors": ["missing-rollback-authorization"],
            "rollback_performed": False,
            "official_writes": False,
        }
        _write(args.output, payload)
        return 3
    result = transaction.rollback()
    payload = {
        "schema": "FUTODDS_MASTER_CONSOLIDATION_CLI_ROLLBACK_V1",
        "verdict": "PASS",
        "status": result["status"],
        "etag": result["etag"],
        "workspace_mode": "isolated",
        "official_writes": False,
    }
    _write(args.output, payload)
    return 0


def cmd_recover(args: argparse.Namespace) -> int:
    _, transaction = _transaction(args)
    result = transaction.recover()
    payload = {
        "schema": "FUTODDS_MASTER_CONSOLIDATION_CLI_RECOVERY_V1",
        **result,
        "workspace_mode": "isolated",
        "official_writes": False,
    }
    _write(args.output, payload)
    return 3 if result["status"] == "BLOCKED" else 0


def cmd_init(args: argparse.Namespace) -> int:
    initial = _read(args.initial_state)
    backend = PersistentIsolatedBackend(
        args.workspace, create=True, initial_state=initial
    )
    payload = {
        "schema": "FUTODDS_MASTER_CONSOLIDATION_CLI_INIT_V1",
        "verdict": "PASS",
        "workspace": str(Path(args.workspace).resolve()),
        "etag": backend.read_state().etag,
        "workspace_mode": "isolated",
        "official_writes": False,
    }
    _write(args.output, payload)
    return 0


def _common_transaction(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--plan", required=True)
    parser.add_argument("--workspace", required=True)
    parser.add_argument("--fencing-token", required=True, type=int)
    parser.add_argument("--timestamp-utc", required=True)
    parser.add_argument("--output")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m futodds.parquet_master.consolidation_cli",
        description="Fail-closed 16-18 September consolidation CLI; isolated by default.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    command = commands.add_parser("dry-run")
    command.add_argument("--snapshot", required=True)
    command.add_argument("--as-of-utc", required=True)
    command.add_argument("--clock-skew-tolerance-seconds", type=int, default=300)
    command.add_argument("--output")
    command.set_defaults(func=cmd_dry_run)

    command = commands.add_parser("validate-plan")
    command.add_argument("--plan", required=True)
    command.add_argument("--current-preconditions")
    command.add_argument("--output")
    command.set_defaults(func=cmd_validate)

    command = commands.add_parser("init-isolated")
    command.add_argument("--workspace", required=True)
    command.add_argument("--initial-state", required=True)
    command.add_argument("--output")
    command.set_defaults(func=cmd_init)

    command = commands.add_parser("apply")
    _common_transaction(command)
    command.add_argument("--current-preconditions", required=True)
    command.add_argument("--authorize-apply", action="store_true")
    command.add_argument("--authorized-vps", action="store_true")
    command.add_argument("--pr16-approved", action="store_true")
    command.add_argument("--valid-lock", action="store_true")
    command.set_defaults(func=cmd_apply)

    command = commands.add_parser("rollback")
    _common_transaction(command)
    command.add_argument("--authorize-rollback", action="store_true")
    command.set_defaults(func=cmd_rollback)

    command = commands.add_parser("recover")
    _common_transaction(command)
    command.set_defaults(func=cmd_recover)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    try:
        args = build_parser().parse_args(argv)
        return int(args.func(args))
    except (
        FileExistsError,
        FileNotFoundError,
        json.JSONDecodeError,
        TransactionConflict,
        ValueError,
    ) as exc:
        print(
            json.dumps(
                {
                    "schema": "FUTODDS_MASTER_CONSOLIDATION_CLI_ERROR_V1",
                    "verdict": "FAIL",
                    "error": str(exc),
                    "official_writes": False,
                },
                sort_keys=True,
            ),
            file=sys.stderr,
        )
        return 4


if __name__ == "__main__":
    raise SystemExit(main())
