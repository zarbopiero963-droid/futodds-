"""One-shot restart proof. No provider, worker, subprocess or secret access."""
from __future__ import annotations

import fcntl
import json
import os
from pathlib import Path
import re
import stat
import sys
import time


def main() -> None:
    if len(sys.argv) != 3 or not re.fullmatch(r"[a-f0-9]{32}", sys.argv[2]):
        raise SystemExit("INVALID_BOOT_PROBE_ARGUMENTS")
    root = Path(sys.argv[1])
    if not root.is_absolute() or root.is_symlink() or root != root.resolve():
        raise SystemExit("UNSAFE_BOOT_PROBE_PATH")
    meta = root.stat()
    if not stat.S_ISDIR(meta.st_mode) or meta.st_uid != os.getuid() or meta.st_mode & 0o077:
        raise SystemExit("UNSAFE_BOOT_PROBE_DIRECTORY")
    challenge = sys.argv[2]
    fd = os.open(root / "lock", os.O_NOFOLLOW | os.O_CREAT | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "wb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        receipt = root / "receipt.json"
        if receipt.exists():
            raise SystemExit("BOOT_PROBE_ALREADY_RECORDED")
        start = Path("/proc/1/stat").read_text().rsplit(")", 1)[1].split()[19]
        if not start.isdecimal():
            raise SystemExit("BOOT_START_UNAVAILABLE")
        data = {"challenge": challenge, "pid1_start_ticks": int(start),
                "hook_pid": os.getpid(), "uid": os.getuid(),
                "observed_ns": time.time_ns()}
        fd = os.open(root / "receipt.pending", os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_WRONLY, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as out:
            json.dump(data, out, sort_keys=True)
            out.write("\n")
            out.flush()
            os.fsync(out.fileno())
        os.replace(root / "receipt.pending", receipt)
        fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


if __name__ == "__main__":
    main()
