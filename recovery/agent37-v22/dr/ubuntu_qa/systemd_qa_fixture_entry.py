"""Test-only counter and fixed fixture launcher for transient systemd checks."""
import argparse
import os
from pathlib import Path
import stat
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", required=True, type=Path)
    parser.add_argument("--duration", required=True, choices=[".6", "20"])
    parser.add_argument("--outcome", required=True, choices=["0", "1", "75"])
    args = parser.parse_args()
    state = args.state
    meta = state.stat()
    if (state.resolve(strict=True) != state or not stat.S_ISDIR(meta.st_mode)
            or meta.st_uid != os.getuid() or meta.st_mode & 0o077):
        return 78
    # The counter records an actual ExecStart, not an auto-restart queued then denied.
    fd = os.open(state / "attempts", os.O_WRONLY | os.O_APPEND | os.O_NOFOLLOW
                 | os.O_CLOEXEC | os.O_CREAT | os.O_NONBLOCK, 0o600)
    try:
        info = os.fstat(fd)
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077
                or info.st_nlink != 1 or info.st_size >= 128):
            return 78
        os.write(fd, b"started\n")
        os.fsync(fd)
    finally:
        os.close(fd)
    fixture = str(Path(__file__).resolve().with_name("qa_service_supervisor.py"))
    os.execve(sys.executable, [sys.executable, "-I", "-B", fixture, "fixture",
                             "--state", str(state), "--seconds", args.duration, "--exit", args.outcome],
              {"PATH": "/usr/bin:/bin", "LC_ALL": "C"})


if __name__ == "__main__":
    raise SystemExit(main())
