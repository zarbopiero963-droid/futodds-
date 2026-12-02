"""Adaptive multiprocessing worker pool with RAM, CPU and disk safety.

Targets 4 workers (7-day isolated benchmark: 42.56 files/hour, 2.57× vs 1
worker) and scales down to 2 or 1 under load. If available RAM *or* free
disk is below the safe minimum for even one worker, the pool does **not**
force a worker: it suspends scheduling with a clear status and backoff
until resources recover (or the caller checkpoints and exits).
"""

from __future__ import annotations

import os
import shutil
import time
from concurrent.futures import Future, ProcessPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterable, Sequence

from futodds.parquet_master.errors import ResourceSuspended

HOST_RAM_GIB = 15.6
RESERVE_GIB = 1.6
RAM_FACTOR_PER_SOURCE = 3.5
WORKER_OVERHEAD_GIB = 0.45
DEFAULT_TARGET_WORKERS = 4
MIN_FREE_DISK_GIB = 4.0
SUSPEND_BACKOFF_SEC = 15.0

try:
    from futodds.parquet_master.monitor import _mem
except Exception:  # pragma: no cover
    _mem = None


def default_reserve_bytes() -> int:
    """1.6 GiB reserve is for ~16 GiB hosts. On a 4 GiB dedicated VPS keep 700 MiB."""
    if _mem is not None:
        try:
            total = int(_mem()["total_kb"]) * 1024
        except Exception:
            total = 0
        if 0 < total <= 8 * (1024 ** 3):
            return 700 * 1024 * 1024
    return int(RESERVE_GIB * (1024 ** 3))


def available_ram_bytes(override: int | None = None) -> int:
    if override is not None:
        return int(override)
    if _mem is not None:
        info = _mem()
        return int(info["available_kb"]) * 1024
    return int((HOST_RAM_GIB - RESERVE_GIB) * (1024 ** 3))


def free_disk_bytes(path: str | Path = ".", override: int | None = None) -> int:
    if override is not None:
        return int(override)
    usage = shutil.disk_usage(path)
    return int(usage.free)


def estimated_rss_bytes(source_bytes: int) -> int:
    return int(source_bytes * RAM_FACTOR_PER_SOURCE + WORKER_OVERHEAD_GIB * (1024 ** 3))


@dataclass(frozen=True)
class WorkerPlan:
    workers: int
    target: int
    reason: str
    available_ram_bytes: int
    free_disk_bytes: int
    largest_file_bytes: int
    estimated_rss_per_worker: int
    budget_bytes: int
    suspended: bool = False

    def to_dict(self) -> dict:
        return {
            "workers": self.workers,
            "target": self.target,
            "reason": self.reason,
            "available_ram_bytes": self.available_ram_bytes,
            "free_disk_bytes": self.free_disk_bytes,
            "largest_file_bytes": self.largest_file_bytes,
            "estimated_rss_per_worker": self.estimated_rss_per_worker,
            "budget_bytes": self.budget_bytes,
            "suspended": self.suspended,
        }


def plan_workers(
    file_sizes: Sequence[int] | Iterable[int] = (),
    *,
    requested: int = DEFAULT_TARGET_WORKERS,
    available_ram: int | None = None,
    reserve_bytes: int | None = None,
    free_disk: int | None = None,
    disk_path: str | Path = ".",
    min_free_disk_bytes: int | None = None,
) -> WorkerPlan:
    """Return a RAM- and disk-safe worker count in ``{0, 1, 2, 4}``.

    ``0`` means *suspend* — never force one worker when the box is unsafe.
    """
    sizes = [int(s) for s in file_sizes]
    largest = max(sizes) if sizes else 0
    avail = available_ram_bytes(available_ram)
    reserve = int(reserve_bytes if reserve_bytes is not None else default_reserve_bytes())
    budget = max(0, avail - reserve)
    disk = free_disk_bytes(disk_path, free_disk)
    min_disk = int(min_free_disk_bytes if min_free_disk_bytes is not None else MIN_FREE_DISK_GIB * (1024 ** 3))
    # Products expand ~6.76×; keep one file of headroom on disk plus the min floor.
    needed_disk = max(min_disk, int(largest * 8 + 512 * 1024 * 1024))
    per = estimated_rss_bytes(largest) if largest else int(WORKER_OVERHEAD_GIB * (1024 ** 3))
    target = min(int(requested), DEFAULT_TARGET_WORKERS)
    if target < 1:
        target = 1
    if disk < needed_disk or budget < per:
        reason = "suspend-insufficient-disk" if disk < needed_disk else "suspend-insufficient-ram"
        return WorkerPlan(
            workers=0, target=target, reason=reason, available_ram_bytes=avail,
            free_disk_bytes=disk, largest_file_bytes=largest,
            estimated_rss_per_worker=per, budget_bytes=budget, suspended=True,
        )
    ladder: list[int] = []
    for n in (target, 2, 1):
        if n not in ladder and n <= target:
            ladder.append(n)
    chosen = 0
    reason = "min-floor"
    for n in ladder:
        if n * per <= budget:
            chosen = n
            reason = "target-fits" if n == target else "scaled-down-for-ram"
            break
    if chosen == 0:
        return WorkerPlan(
            workers=0, target=target, reason="suspend-insufficient-ram",
            available_ram_bytes=avail, free_disk_bytes=disk, largest_file_bytes=largest,
            estimated_rss_per_worker=per, budget_bytes=budget, suspended=True,
        )
    return WorkerPlan(
        workers=chosen, target=target, reason=reason, available_ram_bytes=avail,
        free_disk_bytes=disk, largest_file_bytes=largest,
        estimated_rss_per_worker=per, budget_bytes=budget, suspended=False,
    )


def file_sizes_from_paths(paths: Iterable[Path]) -> list[int]:
    out = []
    for p in paths:
        path = Path(p)
        out.append(path.stat().st_size if path.exists() else 0)
    return out


@dataclass
class AdaptiveWorkerPool:
    """Process pool that resizes and can suspend when the host is unsafe."""

    process_fn: Callable[..., Any]
    requested: int = DEFAULT_TARGET_WORKERS
    work_dir: Path = field(default_factory=lambda: Path("."))
    max_suspend_waits: int = 12
    backoff_sec: float = SUSPEND_BACKOFF_SEC
    _executor: ProcessPoolExecutor | None = field(default=None, init=False, repr=False)
    _size: int = field(default=0, init=False)
    last_plan: WorkerPlan | None = field(default=None, init=False)

    def current_plan(self, file_sizes: Sequence[int] = ()) -> WorkerPlan:
        return plan_workers(file_sizes, requested=self.requested, disk_path=self.work_dir)

    def _ensure_executor(self, n: int) -> ProcessPoolExecutor:
        if self._executor is not None and self._size == n:
            return self._executor
        self.shutdown()
        self._executor = ProcessPoolExecutor(max_workers=n)
        self._size = n
        return self._executor

    def wait_for_capacity(self, file_sizes: Sequence[int] = ()) -> WorkerPlan:
        """Block with backoff while suspended; raise if resources never recover."""
        waits = 0
        while True:
            plan = self.current_plan(file_sizes)
            self.last_plan = plan
            if not plan.suspended and plan.workers >= 1:
                return plan
            waits += 1
            if waits > self.max_suspend_waits:
                raise ResourceSuspended(
                    f"host unschedulable after {waits} checks ({plan.reason}): "
                    f"available_ram={plan.available_ram_bytes} free_disk={plan.free_disk_bytes} "
                    f"need_rss={plan.estimated_rss_per_worker}. "
                    "Leaving a clean checkpoint; no worker was forced."
                )
            time.sleep(self.backoff_sec)

    def submit(self, *args: Any, file_sizes: Sequence[int] = (), **kwargs: Any) -> Future:
        plan = self.wait_for_capacity(file_sizes)
        ex = self._ensure_executor(plan.workers)
        return ex.submit(self.process_fn, *args, **kwargs)

    def shutdown(self, wait: bool = True) -> None:
        if self._executor is not None:
            self._executor.shutdown(wait=wait, cancel_futures=not wait)
            self._executor = None
            self._size = 0

    def __enter__(self) -> "AdaptiveWorkerPool":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.shutdown()
