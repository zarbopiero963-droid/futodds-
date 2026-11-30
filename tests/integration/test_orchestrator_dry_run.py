"""FAST: dry-run prints a plan and writes no artefacts or checkpoints."""

from __future__ import annotations

from pathlib import Path

from futodds.orchestrator.dag import STAGE_ORDER
from futodds.orchestrator.runner import run_pipeline


def test_dry_run_writes_nothing(seeded_env):
    report = run_pipeline(seeded_env, dry_run=True)
    assert report.success is True
    assert report.dry_run is True
    assert [s.stage for s in report.stages] == list(STAGE_ORDER)
    assert all(s.action == "planned" for s in report.stages)
    work = Path(seeded_env.work_dir)
    # ensure_dirs is skipped in dry-run; at most nothing exists.
    assert not (work / "state" / "checkpoint.json").exists()
    assert not (work / "state" / "orchestrator.lock").exists()
    assert not (work / "products").exists()
    assert not (work / "incoming").exists() or not any((work / "incoming").rglob("*"))
