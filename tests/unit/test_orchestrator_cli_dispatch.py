"""FAST: CLI command dispatch for every official stage and run-all."""

from __future__ import annotations

import pytest

from futodds.orchestrator.cli import build_parser, main
from futodds.orchestrator.dag import STAGE_ORDER
from futodds.orchestrator.errors import EXIT_ERROR, EXIT_OK, UnknownStageError


def test_help_and_every_stage_is_registered():
    parser = build_parser()
    # --help on the root parser
    with pytest.raises(SystemExit) as exc:
        parser.parse_args(["--help"])
    assert exc.value.code == 0
    for stage in STAGE_ORDER:
        args = parser.parse_args([stage, "--dry-run", "--work-dir", "var/tmp"])
        assert args.command == stage
        assert args.dry_run is True
    args = parser.parse_args(["run-all", "--from-stage", "reconcile", "--only", "reconcile,build-dw"])
    assert args.command == "run-all"
    assert args.from_stage == "reconcile"
    assert args.only == "reconcile,build-dw"


def test_unknown_command_exits_nonzero():
    parser = build_parser()
    with pytest.raises(SystemExit) as exc:
        parser.parse_args(["not-a-stage"])
    assert exc.value.code != 0


def test_main_dry_run_run_all_exits_zero(tmp_path):
    work = tmp_path / "work"
    mirror = tmp_path / "mirror"
    mirror.mkdir()
    code = main(
        [
            "--work-dir",
            str(work),
            "--mirror-root",
            str(mirror),
            "--dry-run",
            "--json",
            "run-all",
        ]
    )
    assert code == EXIT_OK


def test_main_rejects_unknown_from_stage(tmp_path):
    work = tmp_path / "work"
    mirror = tmp_path / "mirror"
    mirror.mkdir()
    code = main(
        [
            "--work-dir",
            str(work),
            "--mirror-root",
            str(mirror),
            "--dry-run",
            "run-all",
            "--from-stage",
            "not-real",
        ]
    )
    assert code == EXIT_ERROR
