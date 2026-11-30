"""FAST: PRE-MATCH training script is wired into the autonomy catalog and handler."""

from __future__ import annotations

from pathlib import Path

from futodds.autonomy.config import AutonomyConfig
from futodds.autonomy.queue import Task, TaskQueue
from futodds.autonomy.tasks import (
    TRAIN_COVERED_REASON,
    TRAIN_SCRIPT,
    default_catalog,
    dispatch,
    seed_queue,
)


def _cfg(tmp_path: Path, *, with_script: bool) -> AutonomyConfig:
    repo = tmp_path / "repo"
    work = tmp_path / "work"
    repo.mkdir()
    if with_script:
        script = repo / TRAIN_SCRIPT
        script.parent.mkdir(parents=True)
        script.write_text("import json,sys\njson.dump({'ok': True}, sys.stdout)\n", encoding="utf-8")
    return AutonomyConfig(
        work_dir=work,
        repo_root=repo,
        allow_heavy=True,
        cpu_pause_percent=100,
        min_free_ram_mb=0,
        min_free_disk_mb=0,
    )


def test_catalog_blocks_training_when_script_missing(tmp_path: Path) -> None:
    tasks = {t.id: t for t in default_catalog(_cfg(tmp_path, with_script=False))}
    assert tasks["prematch_engine_training"].status == "BLOCKED"
    assert "not present" in (tasks["prematch_engine_training"].blocked_reason or "")
    for tid in ("prematch_walkforward", "prematch_calibration", "prematch_comparison"):
        assert tasks[tid].status == "BLOCKED"


def test_catalog_wires_training_script_and_blocks_satellites(tmp_path: Path) -> None:
    tasks = {t.id: t for t in default_catalog(_cfg(tmp_path, with_script=True))}
    train = tasks["prematch_engine_training"]
    assert train.status == "PENDING"
    assert train.resource_class == "heavy"
    assert train.mutex_group == "heavy"
    assert train.payload and train.payload.get("entrypoint") == TRAIN_SCRIPT
    for tid in ("prematch_walkforward", "prematch_calibration", "prematch_comparison"):
        assert tasks[tid].status == "BLOCKED"
        assert TRAIN_COVERED_REASON in (tasks[tid].blocked_reason or "")


def test_handler_runs_training_script(tmp_path: Path, monkeypatch) -> None:
    cfg = _cfg(tmp_path, with_script=True)
    cfg.ensure_dirs()
    task = Task(
        id="prematch_engine_training",
        name="prematch_engine_training",
        resource_class="heavy",
        payload={"entrypoint": TRAIN_SCRIPT, "timeout_seconds": 30},
    )
    result = dispatch(task, cfg)
    assert result["returncode"] == 0
    assert result["entrypoint"] == TRAIN_SCRIPT
    assert result["codex_master_written"] is False


def test_seed_reblocks_satellite_tasks_from_older_seed(tmp_path: Path) -> None:
    cfg = _cfg(tmp_path, with_script=True)
    cfg.ensure_dirs()
    queue = TaskQueue(cfg.queue_path)
    queue.enqueue(Task(id="prematch_walkforward", name="prematch_walkforward", status="PENDING"))
    seed_queue(queue, cfg)
    assert queue.get("prematch_walkforward").status == "BLOCKED"
    assert TRAIN_COVERED_REASON in (queue.get("prematch_walkforward").blocked_reason or "")
    assert queue.get("prematch_engine_training").status == "PENDING"
