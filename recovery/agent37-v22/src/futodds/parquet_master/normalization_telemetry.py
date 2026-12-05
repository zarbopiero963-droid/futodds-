"""Persistent science progress and pressure-controlled Arrow batch budget."""
from pathlib import Path
import shutil
import threading
import time

from .normalized_checkpoint import atomic_json
from .read_profile import DEFAULT_BATCH_BYTES


def current_rss():
    try:
        for line in Path("/proc/self/status").read_text().splitlines():
            if line.startswith("VmRSS:"):
                return int(line.split()[1])*1024
    except (OSError,ValueError,IndexError):
        return None
    return None


class Progress:
    def __init__(self,path,interval=2):
        self.path=path
        self.interval=interval
        self.start=time.monotonic()
        self.stop=threading.Event()
        self.info={"phase":"OPEN_SOURCE","last_verified_row":0,"error":None}
        self.lock=threading.Lock()
        self.thread=threading.Thread(target=self._sample,daemon=True)
        self.thread.start()

    def update(self,phase,**details):
        with self.lock:
            self.info.update(phase=phase,**details)
            self._write()

    def _write(self):
        atomic_json(self.path,{**self.info,"cpu_seconds":round(time.process_time(),3),
                     "elapsed_seconds":round(time.monotonic()-self.start,3),
                     "rss_bytes":current_rss(),"free_bytes":shutil.disk_usage(self.path.parent).free})

    def _sample(self):
        while not self.stop.wait(self.interval):
            with self.lock:
                try:
                    self._write()
                except OSError:
                    # An unwriteable monitor does not alter scientific checks.
                    # The next foreground progress update will fail closed.
                    continue

    def close(self):
        self.stop.set()
        self.thread.join()


def pressure_budget():
    rss=current_rss()
    if rss is None or rss<1536*1024**2:
        return DEFAULT_BATCH_BYTES
    if rss<2304*1024**2:
        return DEFAULT_BATCH_BYTES//2
    return DEFAULT_BATCH_BYTES//4
