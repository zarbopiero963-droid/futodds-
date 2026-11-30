"""FAST: crash mid-pipeline + --resume recovers without losing completed work."""

from __future__ import annotations

from pathlib import Path

import pytest

from futodds.orchestrator.checkpoint import CheckpointStore
from futodds.orchestrator.runner import run_pipeline


def test_resume_reruns_failed_stage_and_continues(seeded_env):
    def boom(stage, result):
        if stage == "build-dw":
            raise RuntimeError("simulated crash after outputs")

    first = run_pipeline(seeded_env, after_outputs=boom)
    assert first.success is False
    assert "simulated crash" in (first.error or "")
    completed = [s.stage for s in first.stages if s.action == "ran"]
    failed = [s.stage for s in first.stages if s.action == "failed"]
    assert "reconcile" in completed
    assert failed == ["build-dw"]
    # The hook fires after outputs are written, before the checkpoint is
    # marked completed, so resume must re-run build-dw then finish the DAG.
    second = run_pipeline(seeded_env, resume=True)
    assert second.success, second.error
    by_name = {s.stage: s for s in second.stages}
    # Already-completed prefixes should be skipped.
    assert by_name["sync-drive"].action == "skipped"
    assert by_name["reconcile"].action == "skipped"
    assert by_name["build-dw"].action == "ran"
    assert by_name["verify"].action == "ran"
    store = CheckpointStore(seeded_env.checkpoint_path)
    assert store.get("build-dw").status == "completed"
    assert store.get("verify").status == "completed"
    assert (Path(seeded_env.products_dir) / "verify" / "verify_report.json").is_file()
