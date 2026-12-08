"""FUTODDS Ubuntu QA lifecycle scaffold. No archive worker is wired or started."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time

WORKER_COMMIT = "565ee5d3dfb4c200eada0279590f457abece22d2"
SERVICE_SCHEMA = "FUTODDS_UBUNTU_QA_SERVICE_PREP_V1"
HEALTH_SCHEMA = "FUTODDS_UBUNTU_QA_HEALTH_V1"
MAX_INPUT = 256_000
STOP_GRACE_S = 2   # Applies to the local fixture only, not the existing native QA runner.
FIXTURE_CMD = "import sys,time; time.sleep(float(sys.argv[1])); raise SystemExit(int(sys.argv[2]))"
SHA = re.compile(r"[0-9a-f]{64}")
STATUSES = {"BLOCKED", "STARTING_FIXTURE", "RUNNING_FIXTURE", "FIXTURE_COMPLETE",
            "FIXTURE_TRANSIENT", "FIXTURE_STOPPED", "FIXTURE_FAILED"}
SUPPORTED_NATIVE_HANDOVERS = frozenset()  # A nonempty set alone would not implement an adapter.


class Blocked(ValueError):
    """Fixed public diagnostic code."""


def need(ok, code):
    if not ok:
        raise Blocked(code)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _is_sha(value):
    return type(value) is str and SHA.fullmatch(value) and value != "0" * 64


def _parse(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "QA_DUPLICATE_JSON_FIELD")
            result[key] = value
        return result

    def reject_constant(_):
        raise Blocked("QA_INVALID_JSON")

    try:
        result = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=reject_constant)
    except Blocked:
        raise
    except (ValueError, RecursionError):
        raise Blocked("QA_INVALID_JSON") from None
    need(type(result) is dict, "QA_JSON_OBJECT_REQUIRED")
    return result


def _state_path(path):
    resolved = path.resolve(strict=True)
    metadata = resolved.stat()
    need(resolved == path and stat.S_ISDIR(metadata.st_mode) and metadata.st_uid == os.getuid()
         and not metadata.st_mode & 0o077, "QA_PRIVATE_STATE_REQUIRED")
    return resolved


def _read(path, *, owner, pin=None):
    need(type(path) is Path or isinstance(path, Path), "QA_INPUT_PATH")
    need(path.is_absolute() and path.resolve(strict=True) == path, "QA_INPUT_PATH")
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as f:
        meta = os.fstat(f.fileno())
        need(stat.S_ISREG(meta.st_mode) and 0 < meta.st_size <= MAX_INPUT and meta.st_uid == owner
             and not meta.st_mode & 0o022, "QA_UNSAFE_INPUT")
        raw = f.read(MAX_INPUT + 1)
    need(0 < len(raw) <= MAX_INPUT, "QA_INPUT_LIMIT")
    if pin is not None:
        need(_is_sha(pin) and hashlib.sha256(raw).hexdigest() == pin, "QA_INPUT_PIN_MISMATCH")
    return _parse(raw)


def gate(config_path, *, owner=0):
    """Read trusted planning references; deliberately has no native execution path."""
    config = _read(config_path, owner=owner)
    need(set(config) == {"schema", "scope", "worker_commit", "plan_path", "plan_sha256",
                         "handover_path", "handover_sha256"} and config["schema"] == SERVICE_SCHEMA
         and config["scope"] == "ISOLATED_QA_ONLY" and config["worker_commit"] == WORKER_COMMIT,
         "QA_CONFIG_SCHEMA")
    for field in ("plan_path", "handover_path"):
        need(type(config[field]) is str and 0 < len(config[field]) <= 2048, "QA_INPUT_PATH")
    for field in ("plan_sha256", "handover_sha256"):
        need(_is_sha(config[field]), "QA_INPUT_PIN_REQUIRED")
    plan = _read(Path(config["plan_path"]), owner=owner, pin=config["plan_sha256"])
    need(plan.get("scope") == "ISOLATED_QA_ONLY" and plan.get("worker_commit") == WORKER_COMMIT
         and plan.get("safe_to_start") is True and plan.get("master_written") is False
         and plan.get("exclusive_writer_proven") is True, "QA_NO_VERIFIED_RESUME_AUTHORITY")
    handover = _read(Path(config["handover_path"]), owner=owner, pin=config["handover_sha256"])
    name = handover.get("schema")
    need(type(name) is str and name in SUPPORTED_NATIVE_HANDOVERS, "QA_HANDOVER_ADAPTER_NOT_IMPLEMENTED")
    # Keep failing even if someone changes the registry without implementing and
    # independently qualifying the bound adapter. No dynamic module or command.
    raise Blocked("QA_NATIVE_LAUNCH_NOT_IMPLEMENTED")


class Lease:
    """One local driver per private state root. Children inherit the fixture lease."""

    def __init__(self, state):
        self.state = state
        self.fd = None

    def __enter__(self):
        path = self.state / ".qa-driver.lock"
        fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK, 0o600)
        try:
            meta = os.fstat(fd)
            need(stat.S_ISREG(meta.st_mode) and meta.st_uid == os.getuid()
                 and not meta.st_mode & 0o077 and meta.st_nlink == 1, "QA_UNSAFE_LOCAL_LEASE")
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise Blocked("QA_LOCAL_DRIVER_ALREADY_RUNNING") from None
        except BaseException:
            os.close(fd)
            raise
        self.fd = fd
        return self

    def __exit__(self, *_):
        # Do not unlock explicitly: an extant child retains this open-file lock.
        os.close(self.fd)


def _memory_available():
    try:
        with Path("/proc/meminfo").open("rt", encoding="ascii") as f:
            raw = f.read(16_384)
        match = re.search(r"^MemAvailable:\s+([0-9]+)\s+kB$", raw, re.MULTILINE)
        return int(match.group(1)) * 1024 if match else None
    except OSError:
        return None


def _health(state, status, *, reason=None):
    need(status in STATUSES, "QA_HEALTH_STATUS")
    payload = {"schema": HEALTH_SCHEMA, "status": status, "reason": reason,
               "observed_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "free_bytes": shutil.disk_usage(state).free,
               "memory_available_bytes": _memory_available(),
               "scope": "QA_SCAFFOLD_ONLY", "archive_worker_started": False,
               "master_written": False, "safe_to_start": False}
    fd, scratch = tempfile.mkstemp(prefix=".qa-health-", dir=state)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(canonical(payload))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(scratch, state / "health.json")
        directory = os.open(state, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        try:
            os.unlink(scratch)
        except FileNotFoundError:
            pass
    return payload


def show_status(state, max_age):
    need(type(max_age) is int and 1 <= max_age <= 3600, "QA_INVALID_STALE_THRESHOLD")
    record = _read(state / "health.json", owner=os.getuid())
    # Never echo arbitrary payload fields, even if a local user edits state.
    try:
        stamp = datetime.fromisoformat(record["observed_utc"])
        delta = (datetime.now(timezone.utc) - stamp).total_seconds()
    except (KeyError, TypeError, ValueError):
        raise Blocked("QA_HEALTH_TIME") from None
    need(record.get("schema") == HEALTH_SCHEMA and type(record.get("status")) is str
         and record["status"] in STATUSES
         and stamp.utcoffset() is not None and delta >= -1, "QA_HEALTH_SCHEMA")
    metrics = {}
    for key in ("free_bytes", "memory_available_bytes"):
        value = record.get(key)
        metrics[key] = value if type(value) is int and 0 <= value <= 2**63 - 1 else None
    return {"schema": HEALTH_SCHEMA, "state": record["status"], "stale": delta > max_age,
            "observed_utc": stamp.astimezone(timezone.utc).isoformat(timespec="seconds"),
            "age_seconds": max(0, int(delta)), "scope": "QA_SCAFFOLD_ONLY",
            **metrics, "safe_to_start": False}


def _stop_child(child, grace):
    if child.poll() is not None:
        return
    try:
        os.killpg(child.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    try:
        child.wait(timeout=grace)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        child.wait(timeout=grace)


def run_fixture(state, seconds, outcome, minimum_mib=1, *, stopping=lambda: False):
    """Run a bounded no-network subprocess for QA only; no custom executable or args."""
    need(type(seconds) in (float, int) and 0 <= seconds <= 30, "QA_INVALID_FIXTURE_DURATION")
    need(type(outcome) is int and outcome in (0, 1, 75), "QA_INVALID_FIXTURE_EXIT")
    need(type(minimum_mib) is int and 1 <= minimum_mib <= 4096, "QA_INVALID_DISK_LIMIT")
    with Lease(state) as lease:
        if stopping():
            _health(state, "FIXTURE_STOPPED")
            return 0
        if shutil.disk_usage(state).free < minimum_mib * 1024**2:
            _health(state, "BLOCKED", reason="QA_DISK_BELOW_RESERVE")
            return 78
        _health(state, "STARTING_FIXTURE")
        with subprocess.Popen([sys.executable, "-I", "-B", "-c", FIXTURE_CMD, str(seconds), str(outcome)],
                              cwd=state, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"},
                              stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                              start_new_session=True, pass_fds=(lease.fd,), umask=0o077) as child:
            try:
                while child.poll() is None and not stopping():
                    if shutil.disk_usage(state).free < minimum_mib * 1024**2:
                        _stop_child(child, STOP_GRACE_S)
                        _health(state, "BLOCKED", reason="QA_DISK_BELOW_RESERVE")
                        return 78
                    _health(state, "RUNNING_FIXTURE")
                    time.sleep(.20)
                if stopping():
                    _stop_child(child, STOP_GRACE_S)
                    _health(state, "FIXTURE_STOPPED")
                    return 0
                code = child.wait(timeout=STOP_GRACE_S)
            finally:
                _stop_child(child, STOP_GRACE_S)
        if code == 0:
            _health(state, "FIXTURE_COMPLETE")
            return 0
        if code == 75:
            _health(state, "FIXTURE_TRANSIENT", reason="QA_RESTART_BUDGET_MANAGED_EXTERNALLY")
            return 75
        _health(state, "FIXTURE_FAILED", reason="QA_FIXTURE_NON_TRANSIENT")
        return 78


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prep = commands.add_parser("gate", help="check blocked QA-only native service inputs; never spawn worker")
    prep.add_argument("--config", type=Path, required=True)
    fixture = commands.add_parser("fixture", help="explicit local no-network QA subprocess smoke only")
    fixture.add_argument("--seconds", type=float, default=.6)
    fixture.add_argument("--exit", type=int, default=0, dest="outcome")
    fixture.add_argument("--minimum-mib", type=int, default=1)
    status = commands.add_parser("status", help="read redacted health metadata")
    status.add_argument("--max-age", type=int, default=30)
    for sub in (prep, fixture, status):
        sub.add_argument("--state", type=Path, required=True)
    args = parser.parse_args(argv)
    stop = False

    def request_stop(*_):
        nonlocal stop
        stop = True

    signal.signal(signal.SIGTERM, request_stop)
    signal.signal(signal.SIGINT, request_stop)
    state = None
    try:
        need(sys.platform == "linux", "QA_LINUX_REQUIRED")
        state = _state_path(args.state)
        if args.command == "status":
            view = show_status(state, args.max_age)
            print(canonical(view).decode())
            return 75 if view["stale"] else 0
        if args.command == "gate":
            with Lease(state):
                try:
                    gate(args.config)
                except (Blocked, OSError) as exc:
                    code = str(exc) if isinstance(exc, Blocked) else "QA_GATE_INPUT_UNAVAILABLE"
                    print(canonical(_health(state, "BLOCKED", reason=code)).decode())
                    return 78
        return run_fixture(state, args.seconds, args.outcome, args.minimum_mib, stopping=lambda: stop)
    except (Blocked, OSError, subprocess.SubprocessError) as fault:
        code = str(fault) if isinstance(fault, Blocked) else "QA_IO_OR_SUBPROCESS_FAILURE"
        print(canonical({"status": "BLOCKED", "reason": code, "safe_to_start": False}).decode())
        return 77 if code == "QA_LOCAL_DRIVER_ALREADY_RUNNING" else 78


if __name__ == "__main__":
    raise SystemExit(main())
