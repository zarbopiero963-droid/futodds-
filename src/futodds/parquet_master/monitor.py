"""Sample host CPU and RAM while a benchmark is running."""
from __future__ import annotations
import os, sys, threading, time
from pathlib import Path

def _mem():
    if sys.platform == "win32":
        import ctypes
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
        stat = MEMORYSTATUSEX(); stat.dwLength = ctypes.sizeof(stat)
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):
            raise OSError("GlobalMemoryStatusEx failed")
        total, avail = int(stat.ullTotalPhys), int(stat.ullAvailPhys)
        used = total - avail
        return {"total_kb": total // 1024, "available_kb": avail // 1024,
                "used_kb": used // 1024, "used_mb": used / 1024**2,
                "used_gb": used / 1024**3, "available_gb": avail / 1024**3}
    info = {}
    for line in Path("/proc/meminfo").read_text().splitlines():
        k, v = line.split(":", 1)
        info[k] = int(v.strip().split()[0])  # kB
    used = info["MemTotal"] - info["MemAvailable"]
    return {
        "total_kb": info["MemTotal"],
        "available_kb": info["MemAvailable"],
        "used_kb": used,
        "used_mb": used / 1024,
        "used_gb": used / (1024 * 1024),
        "available_gb": info["MemAvailable"] / (1024 * 1024),
    }

def _cpu_times():
    if sys.platform == "win32":
        import ctypes
        class FILETIME(ctypes.Structure):
            _fields_ = [("dwLowDateTime", ctypes.c_ulong), ("dwHighDateTime", ctypes.c_ulong)]
        idle, kernel, user = FILETIME(), FILETIME(), FILETIME()
        if not ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)):
            raise OSError("GetSystemTimes failed")
        q = lambda ft: (int(ft.dwHighDateTime) << 32) + int(ft.dwLowDateTime)
        return q(kernel) + q(user), q(idle)
    parts = Path("/proc/stat").read_text().splitlines()[0].split()
    nums = list(map(int, parts[1:]))
    idle = nums[3] + (nums[4] if len(nums) > 4 else 0)
    total = sum(nums)
    return total, idle

class ResourceMonitor:
    def __init__(self, interval=0.25):
        self.interval = interval
        self.samples = []
        self.peak_used_mb = 0.0
        self.peak_cpu_pct = 0.0
        self._stop = threading.Event()
        self._thread = None

    def start(self):
        self._stop.clear()
        self.samples = []
        self.peak_used_mb = 0.0
        self.peak_cpu_pct = 0.0
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _run(self):
        prev = _cpu_times()
        while not self._stop.is_set():
            time.sleep(self.interval)
            cur = _cpu_times()
            dt, di = cur[0] - prev[0], cur[1] - prev[1]
            cpu = 0.0 if dt <= 0 else max(0.0, min(100.0, 100.0 * (1.0 - di / dt)))
            prev = cur
            mem = _mem()
            rec = {"t": time.time(), "cpu_pct": cpu, "used_mb": mem["used_mb"], "available_gb": mem["available_gb"]}
            self.samples.append(rec)
            if mem["used_mb"] > self.peak_used_mb:
                self.peak_used_mb = mem["used_mb"]
            if cpu > self.peak_cpu_pct:
                self.peak_cpu_pct = cpu

    def stop(self) -> dict:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=2)
        n = len(self.samples)
        avg_cpu = sum(s["cpu_pct"] for s in self.samples) / n if n else 0.0
        avg_mb = sum(s["used_mb"] for s in self.samples) / n if n else 0.0
        return {
            "samples": n,
            "peak_cpu_pct": round(self.peak_cpu_pct, 2),
            "avg_cpu_pct": round(avg_cpu, 2),
            "peak_ram_mb": round(self.peak_used_mb, 1),
            "peak_ram_gb": round(self.peak_used_mb / 1024, 3),
            "avg_ram_mb": round(avg_mb, 1),
            "mem_total_gb": round(_mem()["total_kb"] / (1024 * 1024), 3),
        }
