"""Private, byte-bound receipts for an isolated scientific recovery run."""
import importlib.metadata
import importlib.util
import sys
import time
from pathlib import Path

from .state import Journal, fingerprint, lock, require, resources


class ScienceCheckpoint:
    def __init__(self, path, source, products, implementation):
        self.path = Path(path)
        # Keep names outside GitHub reports. The order is part of the identity.
        self.identity = {
            "version": "science-checkpoint-v1",
            "source": [Path(source).name, fingerprint(source)],
            "products": [[p.name, fingerprint(p)] for p in products],
            "implementation": [[p.name, fingerprint(p)] for p in implementation],
            "versions": {name: importlib.metadata.version(name)
                         for name in ("pyarrow", "duckdb", "orjson")
                         if importlib.util.find_spec(name) is not None},
            "python": list(sys.version_info[:3]),
        }

    def __enter__(self):
        # Acquire before reading or creating any checkpoint state.
        self.guard = lock(self.path.with_suffix(".lock"))
        self.guard.__enter__()
        try:
            self.journal = Journal(self.path, self.identity)
        except BaseException:
            self.guard.__exit__(*sys.exc_info())
            raise
        return self

    def __exit__(self, *exc):
        try:
            if exc[0]:
                self.journal.record("ERROR", kind=exc[0].__name__)
        finally:
            self.guard.__exit__(*exc)

    def receipts(self):
        return [event["receipt"] for event in self.journal.data["events"]
                if event["phase"] == "NESTED_BLOCK_VERIFIED"]

    def append(self, receipt):
        self.journal.record("NESTED_BLOCK_VERIFIED", receipt=receipt,
                            metrics=resources(self.path.parent), monotonic=time.monotonic())

    def stage(self, name, calculate):
        for event in reversed(self.journal.data["events"]):
            if event["phase"] == name:
                return event["result"]
        result = calculate()
        self.journal.record(name, result=result, metrics=resources(self.path.parent))
        return result

    def target_bytes(self):
        stats = resources(self.path.parent)
        mib = 1024**2
        require(stats["disk_free"] >= 512 * mib, "SCIENCE_DISK_HEADROOM")
        limit = min(stats["cgroup_limit"] or 4096 * mib, 4096 * mib)
        rss = stats["rss"]
        require(rss < 3300 * mib, "SCIENCE_RSS_HEADROOM")
        # A shared cgroup may contain unrelated processes: scale conservatively.
        pressure = max(rss / (4096 * mib), (stats["cgroup_memory"] or 0) / limit)
        return mib if pressure >= .65 else (2 * mib if pressure >= .45 else 4 * mib)
