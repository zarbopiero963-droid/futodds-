"""HARD: missing mandatory REAL_DATA datasets fail closed (never skip)."""

from __future__ import annotations

from pathlib import Path

import pytest

from futodds.benchmark.certification import require_all_mandatory
from futodds.orchestrator.errors import StageError
from futodds.orchestrator.runner import run_pipeline
from futodds.orchestrator.stages.base import RunContext
from futodds.orchestrator.stages.verify import run as run_verify

pytestmark = pytest.mark.hard


def test_verify_stage_fail_closes_when_mandatory_datasets_missing(seeded_env, tmp_path):
    empty = tmp_path / "empty_science"
    empty.mkdir()
    seeded_env.science_outputs_dir = empty
    seeded_env.strict_data = True
    report = run_pipeline(seeded_env, only=["sync-drive", "verify"])
    # sync-drive succeeds; verify must fail closed, not skip.
    assert report.success is False
    assert report.stages[-1].stage == "verify"
    assert report.stages[-1].action == "failed"
    assert "fail-closed" in (report.error or "").lower() or "mandatory" in (report.error or "").lower()
    # Confirm the underlying helper uses pytest.fail, never skip.
    with pytest.raises(pytest.fail.Exception, match="fail-closed"):
        require_all_mandatory(mode="FULL", outputs_dir=empty)


def test_strict_mode_does_not_skip_when_datasets_present_but_empty(seeded_env, tmp_path):
    folder = tmp_path / "empty_files"
    folder.mkdir()
    (folder / "matches_prepared.parquet").write_bytes(b"")  # empty file is not acceptable
    seeded_env.science_outputs_dir = folder
    seeded_env.strict_data = True
    report = run_pipeline(seeded_env, only=["verify"])
    assert report.success is False
    assert report.stages[-1].action == "failed"
    assert "fail-closed" in (report.error or "").lower() or "mandatory" in (report.error or "").lower()
