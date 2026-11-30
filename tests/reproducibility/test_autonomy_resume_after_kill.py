"""HARD-adjacent but unmarked so it stays in FAST: resume after a killed worker."""

from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

from futodds.autonomy.config import AutonomyConfig
from futodds.autonomy.engine import Engine
from futodds.autonomy.queue import Task, TaskQueue


def test_engine_recovers_killed_running_task(tmp_path: Path) -> None:
    work = tmp_path / "work"
    repo = tmp_path / "repo"
    repo.mkdir()
    cfg = AutonomyConfig(work_dir=work, repo_root=repo, allow_heavy=False, stale_heartbeat_seconds=1, workers=1, cpu_pause_percent=100, min_free_ram_mb=0, min_free_disk_mb=0)
    cfg.ensure_dirs()
    queue = TaskQueue(cfg.queue_path)
    queue.enqueue(Task(id="solo", name="daily_progress_report", resource_class="light"))
    queue.claim("solo", worker_pid=999999)
    # Pretend the worker died and the heartbeat aged out.
    future = datetime.now(timezone.utc) + timedelta(seconds=30)
    recovered = queue.recover_stale(max_age_seconds=1, now=future)
    assert recovered and recovered[0].id == "solo"
    assert queue.get("solo").status == "PENDING"
    engine = Engine(cfg, queue=queue)
    # Engine also seeds the default catalog; run enough ticks for "solo" to PASS.
    statuses = []
    for _ in range(30):
        result = engine.tick()
        statuses.append(result.get("action"))
        if queue.get("solo").status == "PASS":
            break
    assert queue.get("solo").status == "PASS", statuses


def test_supervisor_pid_file_roundtrip(tmp_path: Path) -> None:
    from futodds.autonomy.supervisor import Supervisor

    work = tmp_path / "work"
    repo = tmp_path / "repo"
    repo.mkdir()
    cfg = AutonomyConfig(work_dir=work, repo_root=repo, tick_seconds=0.01, allow_heavy=False, cpu_pause_percent=100, min_free_ram_mb=0, min_free_disk_mb=0)
    supervisor = Supervisor(cfg)
    rc = supervisor.run(max_ticks=2)
    assert rc == 0
    # PID file is removed on a clean exit.
    assert not cfg.pid_path.exists() or cfg.pid_path.read_text(encoding="utf-8").strip() != str(os.getpid())
