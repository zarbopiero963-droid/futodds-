"""Adaptive worker-pool sizing for the 15.6 GiB Linux box.

The 7-day isolated benchmark showed 4 workers as the recommended concurrency
(42.56 files/hour compute, 2.57× vs 1 worker). 8 workers added almost no
throughput and raised the OOM risk. This module therefore *targets* 4 workers
and automatically scales down to 2 or 1 when available RAM or a large weekend
file would push peak RSS unsafely close to the 15.6 GiB ceiling (no swap).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

# Measured host envelope and product expansion (7-day isolated benchmark).
HOST_RAM_GIB = 15.6
RESERVE_GIB = 1.6  # leave headroom for OS + prefetch + uploader
EXPANSION_RATIO = 6.76
# Ingest working set is smaller than the on-disk product expansion; use a
# conservative RAM factor derived from the observed 8-worker RSS ceiling.
RAM_FACTOR_PER_SOURCE = 3.5
WORKER_OVERHEAD_GIB = 0.45
DEFAULT_TARGET_WORKERS = 4
MIN_WORKERS = 1

try:
    from futodds.parquet_master.monitor import _mem
except Exception:  # pragma: no cover - monitor is optional on non-Linux
    _mem = None


def available_ram_bytes(override: int | None = None) -> int:
    if override is not None:
        return int(override)
    if _mem is not None:
        info = _mem()
        return int(info["available_kb"]) * 1024
    # Portable fallback: assume the documented 15.6 GiB host with reserve.
    return int((HOST_RAM_GIB - RESERVE_GIB) * (1024 ** 3))


def estimated_rss_bytes(source_bytes: int) -> int:
    """Peak RSS estimate for processing one original daily Parquet."""
    return int(source_bytes * RAM_FACTOR_PER_SOURCE + WORKER_OVERHEAD_GIB * (1024 ** 3))


@dataclass(frozen=True)
class WorkerPlan:
    workers: int
    target: int
    reason: str
    available_ram_bytes: int
    largest_file_bytes: int
    estimated_rss_per_worker: int
    budget_bytes: int

    def to_dict(self) -> dict:
        return {
            "workers": self.workers,
            "target": self.target,
            "reason": self.reason,
            "available_ram_bytes": self.available_ram_bytes,
            "largest_file_bytes": self.largest_file_bytes,
            "estimated_rss_per_worker": self.estimated_rss_per_worker,
            "budget_bytes": self.budget_bytes,
        }


def plan_workers(
    file_sizes: Sequence[int] | Iterable[int] = (),
    *,
    requested: int = DEFAULT_TARGET_WORKERS,
    available_ram: int | None = None,
    reserve_bytes: int | None = None,
) -> WorkerPlan:
    """Return a RAM-safe worker count in ``{1, 2, 4}`` (never above requested).

    The planner never *raises* concurrency above 4: the 8-worker benchmark
    was not materially faster and is not a supported production setting.
    """
    sizes = [int(s) for s in file_sizes]
    largest = max(sizes) if sizes else 0
    avail = available_ram_bytes(available_ram)
    reserve = int(reserve_bytes if reserve_bytes is not None else RESERVE_GIB * (1024 ** 3))
    budget = max(0, avail - reserve)
    per = estimated_rss_bytes(largest) if largest else int(WORKER_OVERHEAD_GIB * (1024 ** 3))
    target = min(int(requested), DEFAULT_TARGET_WORKERS)
    if target < 1:
        target = 1
    # Candidate ladder: requested, then 2, then 1.
    ladder = []
    for n in (target, 2, 1):
        if n not in ladder and n <= target:
            ladder.append(n)
    chosen = 1
    reason = "min-floor"
    for n in ladder:
        if n * per <= budget or n == 1:
            chosen = n
            if n == target and n * per <= budget:
                reason = "target-fits"
            elif n < target:
                reason = "scaled-down-for-ram"
            else:
                reason = "min-floor"
            break
    # If even 2 does not fit but we broke on 1, keep reason.
    if chosen < target and chosen == 1 and 2 * per > budget:
        reason = "scaled-down-for-ram"
    return WorkerPlan(
        workers=chosen,
        target=target,
        reason=reason,
        available_ram_bytes=avail,
        largest_file_bytes=largest,
        estimated_rss_per_worker=per,
        budget_bytes=budget,
    )


def file_sizes_from_paths(paths: Iterable[Path]) -> list[int]:
    out = []
    for p in paths:
        path = Path(p)
        out.append(path.stat().st_size if path.exists() else 0)
    return out
