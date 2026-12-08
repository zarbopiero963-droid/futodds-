"""E14 synthetic local CPU: persist one checkpoint and restore without fit."""
import argparse
import fcntl
import hmac
import math
import os
from pathlib import Path
import platform
import re
import secrets
import stat
import subprocess
import sys

import e14_local_cpu_receipt as cpu

NAME = "synthetic-temperature.json"


def _open_directory(directory):
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    s = os.fstat(fd)
    if s.st_uid != os.getuid() or stat.S_IMODE(s.st_mode) != 0o700:
        os.close(fd)
        raise ValueError("owner-only checkpoint directory required")
    return fd


def _read(fd):
    f = os.open(NAME, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
    with os.fdopen(f, "rb") as stream:
        props = os.fstat(stream.fileno())
        if (props.st_uid != os.getuid() or not stat.S_ISREG(props.st_mode)
                or stat.S_IMODE(props.st_mode) != 0o600):
            raise ValueError("private regular checkpoint required")
        return stream.read(cpu.MAX_BYTES+1)


def _publish(fd, raw):
    name = ".e14-" + secrets.token_hex(16)
    tmp = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                  0o600, dir_fd=fd)
    try:
        with os.fdopen(tmp, "wb") as stream:
            os.fchmod(stream.fileno(), 0o600)
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(name, NAME, src_dir_fd=fd, dst_dir_fd=fd, follow_symlinks=False)
        os.fsync(fd)
        if _read(fd) != raw:
            raise ValueError("published checkpoint readback differs")
    finally:
        os.unlink(name, dir_fd=fd)


def _oracle(result):
    inv_t = math.log(3)/math.log(4)
    if abs(result["checkpoint"]["model"]["inv_t"]-inv_t) > 2e-6:
        raise ValueError("synthetic model differs from analytic optimum")
    for (_, p), pair in zip(cpu.FIXTURE["predict"], result["predictions"], strict=True):
        expected = 1/(1+((1-p)/p)**inv_t)
        if len(pair) != 2 or abs(pair[0]-expected) > 2e-6 or abs(sum(pair)-1) > 1e-12:
            raise ValueError("synthetic predictions differ from analytic optimum")


def run(directory, *, role, root, expected_sha=None, measure=False):
    """Local Linux lock and exclusive publish; no distributed/crash proof."""
    if platform.system() != "Linux" or role not in ("fit", "restore"):
        raise ValueError("Linux two-role checkpoint only")
    if role == "fit" and expected_sha is not None:
        raise ValueError("fit does not accept a checkpoint")
    if role == "restore" and (not isinstance(expected_sha, str)
                              or not re.fullmatch(r"[a-f0-9]{64}", expected_sha)):
        raise ValueError("caller-pinned checkpoint SHA required")
    root = Path(root).resolve(strict=True)
    worker = Path(cpu.__file__).read_bytes()
    if not 0 < len(worker) <= cpu.MAX_SOURCE:
        raise ValueError("worker source size")
    worker_pin = cpu._sha(worker)
    fd = _open_directory(directory)
    try:
        request = b""
        if role == "fit":
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            # Never rerun fit on an existing checkpoint, even if it is corrupt.
            try:
                os.stat(NAME, dir_fd=fd, follow_symlinks=False)
            except FileNotFoundError:
                pass
            else:
                raise ValueError("checkpoint already exists")
        else:
            raw = _read(fd)
            if not hmac.compare_digest(cpu._sha(raw), expected_sha):
                raise ValueError("checkpoint readback SHA mismatch")
            request = cpu._json({"checkpoint": cpu._decode(raw), "expected_sha256": expected_sha})

        observer = cpu._LocalCPUMeasurement() if measure else None
        def call():
            return cpu._launch(root, worker.decode("utf-8"), role, worker_pin, request)

        result = call() if observer is None else observer.launch(call, role)
        _oracle(result)
        if role == "fit":
            _publish(fd, cpu._json(result["checkpoint"]))
        out = {k: result[k] for k in ("checkpoint_sha256", "model_sha256",
                                       "predictions_sha256", "runtime_sha256")}
        out.update(role=role, fit_processes=int(role == "fit"), certification=False,
                   scope="SYNTHETIC_OFFLINE_ONLY")
        return out, observer.receipt(worker_pin) if observer else None
    finally:
        os.close(fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=("fit", "restore"))
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--expected-sha")
    parser.add_argument("--measure", action="store_true")
    args = parser.parse_args()
    try:
        result, measurements = run(args.directory, role=args.role, root=args.root,
                                   expected_sha=args.expected_sha, measure=args.measure)
    except (ValueError, OSError, subprocess.SubprocessError, ImportError):
        print("Local CPU checkpoint operation refused.", file=sys.stderr)
        return 2
    print(cpu._json(result).decode())
    if measurements is not None:
        print(cpu._json(measurements).decode(), file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
