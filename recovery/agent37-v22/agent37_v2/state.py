"""Durable state, budget reservation and Linux process/resource guards."""
import contextlib
import fcntl
import hashlib
import json
import os
import shutil
import tempfile
import time
from pathlib import Path

CAP = 5_000_000
BLOCK = 1024 * 1024


class Stop(RuntimeError):
    def __init__(self, code, transient=False):
        super().__init__(code)
        self.code = code
        self.transient = transient


def require(condition, code):
    if not condition:
        raise Stop(code)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sync_dir(path):
    fd = os.open(path, os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


@contextlib.contextmanager
def atomic_file(path):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as output:
        temporary = Path(output.name)
        try:
            yield output
            output.flush()
            os.fsync(output.fileno())
            output.close()
            os.replace(temporary, path)
            sync_dir(path.parent)
        finally:
            temporary.unlink(missing_ok=True)


def save(path, value):
    with atomic_file(path) as output:
        output.write(canonical(value))


def read(path):
    try:
        value = json.loads(path.read_bytes())
        require(isinstance(value, dict), "INVALID_JSON_OBJECT")
        return value
    except (OSError, ValueError):
        raise Stop("STATE_MISSING_OR_CORRUPT") from None


@contextlib.contextmanager
def lock(path):
    require(not path.is_symlink(), "SYMLINK_LOCK")
    with path.open("a+b") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Stop("ALREADY_RUNNING") from None
        yield


def budget(path, unit=None, cap=CAP):
    with lock(path.parent / ".futodds-budget.lock"):
        data = read(path)
        calls, spent = data.get("calls"), data.get("micros_spent")
        require(data.get("label") == "composio" and type(calls) is int
                and type(spent) is int and calls >= 0 and calls * 114 <= spent <= CAP
                and (calls > 0 or spent == 0), "BUDGET_INCOHERENT")
        if unit is not None:
            require(type(unit) is int and unit >= 114, "UNKNOWN_MCP_COST")
            require(spent + unit <= min(cap, CAP), "BUDGET_EXHAUSTED")
            data.update(calls=calls + 1, micros_spent=spent + unit)
            save(path, data)
        return data


def chunks(stream):
    while block := stream.read(BLOCK):
        yield block


def measure(stream):
    digest = hashlib.sha256()
    size = 0
    for block in chunks(stream):
        digest.update(block)
        size += len(block)
    return {"size": size, "sha256": digest.hexdigest()}


def fingerprint(path):
    with path.open("rb") as stream:
        return measure(stream)


def matches(actual, expected):
    return all(actual[key] == expected[key] for key in ("size", "sha256"))


def integer_file(path):
    try:
        value = path.read_text().strip()
        return int(value) if value != "max" else None
    except (ValueError, OSError):
        return None


def memory_cgroup(cgroup):
    current = cgroup / "memory.current"
    if current.is_file():
        return integer_file(current), integer_file(cgroup / "memory.max"), 2
    current = cgroup / "memory" / "memory.usage_in_bytes"
    if current.is_file():
        limit = integer_file(cgroup / "memory" / "memory.limit_in_bytes")
        return integer_file(current), limit if limit is not None and limit < 2**60 else None, 1
    return None, None, None


def resources(root):
    cgroup = Path("/sys/fs/cgroup")
    memory, limit, version = memory_cgroup(cgroup)
    rss = int(Path("/proc/self/statm").read_text().split()[1]) * os.sysconf("SC_PAGE_SIZE")
    cpu = {}
    if (cgroup / "cpu.stat").is_file():
        cpu = dict(line.split() for line in (cgroup / "cpu.stat").read_text().splitlines())
    return {"disk_free": shutil.disk_usage(root).free, "rss": rss, "cgroup_memory": memory,
            "cgroup_limit": limit, "cgroup_memory_version": version, "cgroup_cpu_usec": int(cpu.get("usage_usec", 0))}


def guard(root, additional=0):
    stats = resources(root)
    require(stats["disk_free"] >= additional + 256 * BLOCK, "DISK_HEADROOM")
    used, limit = stats["cgroup_memory"], stats["cgroup_limit"]
    if used is not None:
        require(used < min(limit or 4 * 1024 * BLOCK, 4 * 1024 * BLOCK) * .9, "MEMORY_HEADROOM")
    require(stats["rss"] < 3 * 1024 * BLOCK, "RSS_HEADROOM")


class Journal:
    def __init__(self, path, identity):
        self.path = path
        self.identity = identity
        if not path.exists():
            self.data = {"identity": identity, "events": [], "objects": {}}
            self.flush()
        else:
            envelope = read(path)
            self.data = envelope.get("data")
            require(isinstance(self.data, dict) and envelope.get("sha256") ==
                    hashlib.sha256(canonical(self.data)).hexdigest()
                    and self.data.get("identity") == identity, "CHECKPOINT_INVALID")

    def flush(self):
        save(self.path, {"data": self.data, "sha256": hashlib.sha256(canonical(self.data)).hexdigest()})

    def record(self, phase, **details):
        self.data["events"].append({"phase": phase, "time": time.time(), **details})
        self.flush()
