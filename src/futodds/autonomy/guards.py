"""RAM, disk and CPU guards, plus low process priority.

The supervisor pauses new work when free RAM or disk is below the configured
floor, or when CPU stays above the pause threshold for the sustained window.
On Windows the process is set to BelowNormal or Idle; on POSIX, a positive
nice value is applied. Guards never touch other processes.
"""

from __future__ import annotations

import os
import sys
import time
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Deque

from futodds.autonomy.config import AutonomyConfig


@dataclass(frozen=True)
class ResourceSnapshot:
    total_ram_mb: float
    free_ram_mb: float
    total_disk_mb: float
    free_disk_mb: float
    cpu_percent: float | None
    paused: bool
    reasons: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "total_ram_mb": round(self.total_ram_mb, 1),
            "free_ram_mb": round(self.free_ram_mb, 1),
            "total_disk_mb": round(self.total_disk_mb, 1),
            "free_disk_mb": round(self.free_disk_mb, 1),
            "cpu_percent": None if self.cpu_percent is None else round(self.cpu_percent, 1),
            "paused": self.paused,
            "reasons": list(self.reasons),
        }


def _read_meminfo() -> tuple[float, float]:
    if sys.platform == "win32":
        import ctypes

        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]

        stat = MEMORYSTATUSEX()
        stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):
            raise OSError("GlobalMemoryStatusEx failed")
        return stat.ullTotalPhys / 1048576.0, stat.ullAvailPhys / 1048576.0
    meminfo = Path("/proc/meminfo")
    total = avail = 0.0
    for line in meminfo.read_text(encoding="utf-8").splitlines():
        if line.startswith("MemTotal:"):
            total = int(line.split()[1]) / 1024.0
        elif line.startswith("MemAvailable:"):
            avail = int(line.split()[1]) / 1024.0
    return total, avail


def _read_disk(path: Path) -> tuple[float, float]:
    usage = os.statvfs(path) if hasattr(os, "statvfs") else None
    if usage is not None:
        total = usage.f_frsize * usage.f_blocks / 1048576.0
        free = usage.f_frsize * usage.f_bavail / 1048576.0
        return total, free
    if sys.platform == "win32":
        import ctypes

        free_bytes = ctypes.c_ulonglong(0)
        total_bytes = ctypes.c_ulonglong(0)
        ctypes.windll.kernel32.GetDiskFreeSpaceExW(
            str(path),
            ctypes.byref(free_bytes),
            ctypes.byref(total_bytes),
            None,
        )
        return total_bytes.value / 1048576.0, free_bytes.value / 1048576.0
    return 0.0, 0.0


def _read_cpu_percent() -> float | None:
    """Instantaneous CPU percent from /proc/stat or Windows PDH-less fallback."""
    if sys.platform == "win32":
        try:
            import ctypes
            from ctypes import wintypes

            class FILETIME(ctypes.Structure):
                _fields_ = [("dwLowDateTime", wintypes.DWORD), ("dwHighDateTime", wintypes.DWORD)]

            idle = FILETIME()
            kernel = FILETIME()
            user = FILETIME()
            if not ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)):
                return None

            def _q(ft: FILETIME) -> int:
                return (ft.dwHighDateTime << 32) + ft.dwLowDateTime

            return None  # first sample only; ResourceGuard tracks deltas
        except Exception:
            return None
    try:
        with open("/proc/stat", encoding="utf-8") as fh:
            parts = fh.readline().split()
        values = [int(x) for x in parts[1:]]
        idle = values[3] + (values[4] if len(values) > 4 else 0)
        total = sum(values)
        return float(idle), float(total)  # type: ignore[return-value]
    except Exception:
        return None


def apply_low_priority(priority: str = "below_normal") -> str:
    """Best-effort: never raises, never touches other processes."""
    if sys.platform == "win32":
        try:
            import ctypes

            BELOW_NORMAL = 0x00004000
            IDLE = 0x00000040
            klass = IDLE if priority == "idle" else BELOW_NORMAL
            handle = ctypes.windll.kernel32.GetCurrentProcess()
            if ctypes.windll.kernel32.SetPriorityClass(handle, klass):
                return "idle" if priority == "idle" else "below_normal"
        except Exception:
            return "unchanged"
        return "unchanged"
    try:
        inc = 15 if priority == "idle" else 10
        os.nice(inc)
        return f"nice+{inc}"
    except Exception:
        return "unchanged"


class ResourceGuard:
    """Stateful CPU window + pause decision."""

    def __init__(self, config: AutonomyConfig):
        self.config = config
        self._cpu_samples: Deque[tuple[float, float]] = deque(maxlen=64)
        self._last_proc: tuple[float, float] | None = None  # idle, total or windows ticks

    def snapshot(self, *, pause_flag: bool = False) -> ResourceSnapshot:
        total_ram, free_ram = _read_meminfo()
        total_disk, free_disk = _read_disk(self.config.work_dir)
        cpu = self._cpu_window_percent()
        reasons: list[str] = []
        if pause_flag:
            reasons.append("operator pause flag is set")
        if free_ram < self.config.min_free_ram_mb:
            reasons.append(
                f"free RAM {free_ram:.0f} MB < floor {self.config.min_free_ram_mb} MB"
            )
        if free_disk < self.config.min_free_disk_mb:
            reasons.append(
                f"free disk {free_disk:.0f} MB < floor {self.config.min_free_disk_mb} MB"
            )
        if cpu is not None and cpu > self.config.cpu_pause_percent:
            reasons.append(
                f"CPU {cpu:.0f}% > {self.config.cpu_pause_percent:.0f}% sustained"
            )
        return ResourceSnapshot(
            total_ram_mb=total_ram,
            free_ram_mb=free_ram,
            total_disk_mb=total_disk,
            free_disk_mb=free_disk,
            cpu_percent=cpu,
            paused=bool(reasons),
            reasons=tuple(reasons),
        )

    def _cpu_window_percent(self) -> float | None:
        now = time.monotonic()
        sample = self._sample_cpu_counters()
        if sample is None:
            return None
        idle, total = sample
        if self._last_proc is not None:
            d_idle = idle - self._last_proc[0]
            d_total = total - self._last_proc[1]
            if d_total > 0:
                used = max(0.0, 1.0 - (d_idle / d_total)) * 100.0
                self._cpu_samples.append((now, used))
        self._last_proc = (idle, total)
        window = self.config.cpu_window_seconds
        recent = [pct for ts, pct in self._cpu_samples if now - ts <= window]
        if len(recent) < 2:
            return None  # not yet a sustained reading
        return sum(recent) / len(recent)

    def _sample_cpu_counters(self) -> tuple[float, float] | None:
        if sys.platform == "win32":
            try:
                import ctypes
                from ctypes import wintypes

                class FILETIME(ctypes.Structure):
                    _fields_ = [("dwLowDateTime", wintypes.DWORD), ("dwHighDateTime", wintypes.DWORD)]

                idle = FILETIME()
                kernel = FILETIME()
                user = FILETIME()
                if not ctypes.windll.kernel32.GetSystemTimes(
                    ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)
                ):
                    return None

                def _q(ft: FILETIME) -> int:
                    return (ft.dwHighDateTime << 32) + ft.dwLowDateTime

                idle_q = _q(idle)
                total_q = _q(kernel) + _q(user)
                return float(idle_q), float(total_q)
            except Exception:
                return None
        try:
            with open("/proc/stat", encoding="utf-8") as fh:
                parts = fh.readline().split()
            values = [int(x) for x in parts[1:]]
            idle = values[3] + (values[4] if len(values) > 4 else 0)
            total = sum(values)
            return float(idle), float(total)
        except Exception:
            return None


def recommended_workers(snapshot: ResourceSnapshot, *, configured: int, min_free_ram_mb: int) -> int:
    """Adaptive cap: never exceed configured, shrink when headroom is tight."""
    headroom = snapshot.free_ram_mb - min_free_ram_mb
    if headroom < 256:
        return 1
    by_ram = max(1, int(headroom // 512))
    return max(1, min(configured, by_ram))
