"""Single-worker tick: recover, propagate, pause, claim, run, complete."""

from __future__ import annotations

import os
import traceback

from futodds.autonomy.config import AutonomyConfig
from futodds.autonomy.guards import ResourceGuard, recommended_workers
from futodds.autonomy.queue import QueueError, TaskQueue
from futodds.autonomy.tasks import _Blocked, dispatch, seed_queue


class Engine:
    def __init__(self, config: AutonomyConfig, queue: TaskQueue | None = None):
        self.config = config
        self.queue = queue or TaskQueue(config.queue_path)
        self.guard = ResourceGuard(config)
        seed_queue(self.queue, config)

    def tick(self) -> dict:
        self.config.ensure_dirs()
        recovered = self.queue.recover_stale(max_age_seconds=self.config.stale_heartbeat_seconds)
        blocked = self.queue.propagate_blocked()
        pause_flag = self.config.pause_flag.exists()
        snap = self.guard.snapshot(pause_flag=pause_flag)
        if snap.paused:
            return {
                "action": "paused",
                "resources": snap.to_dict(),
                "recovered": [t.id for t in recovered],
                "newly_blocked": [t.id for t in blocked],
            }
        workers = recommended_workers(
            snap, configured=self.config.workers, min_free_ram_mb=self.config.min_free_ram_mb
        )
        running = self.queue.list(status="RUNNING")
        if len(running) >= workers:
            return {
                "action": "busy",
                "running": [t.id for t in running],
                "resources": snap.to_dict(),
            }
        ready = self.queue.runnable(allow_heavy=self.config.allow_heavy)
        if not ready:
            return {
                "action": "idle",
                "resources": snap.to_dict(),
                "counts": self.queue.counts(),
                "recovered": [t.id for t in recovered],
            }
        task = ready[0]
        pid = os.getpid()
        try:
            claimed = self.queue.claim(task.id, worker_pid=pid, allow_heavy=self.config.allow_heavy)
        except QueueError as exc:
            return {"action": "claim_skipped", "task": task.id, "reason": str(exc)}
        try:
            result = dispatch(claimed, self.config)
        except _Blocked as exc:
            updated = self.queue.block(claimed.id, str(exc))
            return {"action": "blocked", "task": updated.id, "reason": str(exc)}
        except Exception as exc:
            err = f"{type(exc).__name__}: {exc}"
            updated = self.queue.fail(claimed.id, err + "\n" + traceback.format_exc()[-1500:])
            return {"action": "failed" if updated.status == "FAILED" else "retry", "task": updated.id, "error": err}
        updated = self.queue.complete(claimed.id, result if isinstance(result, dict) else {"result": result})
        return {"action": "pass", "task": updated.id, "result_keys": list((result or {}).keys())}
