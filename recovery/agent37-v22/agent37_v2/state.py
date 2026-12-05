"""Durable state, budget reservation and Linux process/resource guards."""
import contextlib
import errno
import hashlib
import json
import os
import shutil
import tempfile
import time
import stat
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
    require(os.name != "nt", "DIRECTORY_SYNC_NOT_QUALIFIED_ON_WINDOWS")
    fd = os.open(path, os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _replace_state(source, target):
    if os.name == "nt":
        # State and staged file share a directory. No cross-volume copy fallback.
        import ctypes
        from ctypes import wintypes
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        move = kernel.MoveFileExW
        move.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD]
        move.restype = wintypes.BOOL
        if not move(str(source), str(target), 0x1 | 0x8):  # REPLACE_EXISTING | WRITE_THROUGH
            raise ctypes.WinError(ctypes.get_last_error())
    else:
        os.replace(source, target)
        sync_dir(target.parent)


@contextlib.contextmanager
def atomic_file(path):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as output:
        temporary = Path(output.name)
        try:
            yield output
            output.flush()
            os.fsync(output.fileno())
            output.close()
            _replace_state(temporary, path)
        finally:
            output.close()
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


def _plain_lock_path(path):
    if path.is_symlink():
        return False
    if not path.exists():
        return True
    st = path.lstat()
    attrs = getattr(st,"st_file_attributes",0)
    return stat.S_ISREG(st.st_mode) and not attrs & getattr(stat,"FILE_ATTRIBUTE_REPARSE_POINT",0)


@contextlib.contextmanager
def lock(path):
    require(_plain_lock_path(path), "SYMLINK_LOCK")
    flags = os.O_RDWR | os.O_CREAT | getattr(os,"O_BINARY",0) | getattr(os,"O_NOFOLLOW",0)
    fd = os.open(path, flags, 0o600)
    with os.fdopen(fd,"r+b",buffering=0) as handle:
        require(_plain_lock_path(path) and os.path.samestat(path.stat(),os.fstat(fd)), "LOCK_PATH_CHANGED")
        try:
            if os.name == "nt":
                import msvcrt
                handle.seek(0)
                # A byte-range lock may extend past EOF; don't write or truncate the file.
                msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            if isinstance(exc, BlockingIOError) or exc.errno in {errno.EACCES,errno.EAGAIN,errno.EDEADLK} or getattr(exc,"winerror",None) in {32,33}:
                raise Stop("ALREADY_RUNNING") from None
            raise Stop("LOCK_UNAVAILABLE") from None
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
