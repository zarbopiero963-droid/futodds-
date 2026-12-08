"""Private, local CPU queue for qualified E13 jobs; no promotion or deployment."""
from dataclasses import dataclass
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import stat

from e13_point_in_time import preflight


@dataclass(frozen=True)
class Job:
    name: str
    dataset: bytes
    receipt: bytes
    dataset_sha256: str
    receipt_sha256: str
    source_namespace: str
    canonical_namespace: str
    required_features: tuple[str, ...]
    mode: str = "observed"


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _fail(condition, description):
    if not condition:
        raise ValueError(description)


def _qualify(jobs, runner_sha256, allow_research):
    _fail(type(allow_research) is bool, "explicit research policy required")
    _fail(isinstance(runner_sha256, str) and re.fullmatch(r"[a-f0-9]{64}", runner_sha256),
          "runner provenance SHA required")
    _fail(isinstance(jobs, (list, tuple)) and 0 < len(jobs) <= 511, "bounded worklist required")
    manifest = []
    names = set()
    for j in jobs:
        _fail(type(j) is Job and isinstance(j.name, str)
              and re.fullmatch(r"[a-z0-9][a-z0-9_.-]{0,87}", j.name) and j.name not in names,
              "invalid or duplicate job ID")
        names.add(j.name)
        _fail(type(j.required_features) is tuple
              and all(type(x) is str for x in j.required_features), "feature tuple required")
        p = preflight(j.dataset, j.receipt, dataset_sha256=j.dataset_sha256,
                      receipt_sha256=j.receipt_sha256, source_namespace=j.source_namespace,
                      canonical_namespace=j.canonical_namespace,
                      required_features=j.required_features, mode=j.mode)
        _fail(p.decision == "OBSERVED_STRUCTURE_VERIFIED" or allow_research,
              "research job blocked unless separately opted in")
        manifest.append((j.name, j.dataset_sha256, j.receipt_sha256,
                         j.source_namespace, j.canonical_namespace,
                         sorted(set(j.required_features)), j.mode))
    return _sha(_canonical(["e13-cpu-queue/v1", runner_sha256, allow_research, sorted(manifest)]))


def run_queue(directory, jobs, *, runner_sha256, run_cpu, allow_research=False,
              max_jobs=1):
    """Run at most max_jobs and persist ordered result bytes on local Linux.

    The caller supplies and controls the pinned, deterministic CPU callback;
    it must be free of external side effects. An action interrupted before
    commit may be run again; committed jobs are verified and never refitted.
    A qualified envelope is structurally verified, not certified genuine.
    """
    _fail(callable(run_cpu) and type(max_jobs) is int and 0 <= max_jobs <= 511,
          "bounded CPU callback required")
    pin = _qualify(jobs, runner_sha256, allow_research)
    ordered = sorted(jobs, key=lambda x: x.name)
    root = Path(directory).absolute()
    s = root.lstat()
    _fail(stat.S_ISDIR(s.st_mode) and s.st_uid == os.getuid()
          and stat.S_IMODE(s.st_mode) == 0o700, "owner-only queue directory required")
    lockfd = os.open(root / "queue.lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW
                     | os.O_NONBLOCK, 0o600)
    try:
        try:
            fcntl.flock(lockfd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise ValueError("queue already running") from exc
        ls = os.fstat(lockfd)
        _fail(stat.S_ISREG(ls.st_mode) and stat.S_IMODE(ls.st_mode) == 0o600
              and ls.st_uid == os.getuid(), "private regular lock required")
        path = root / "queue.sqlite3"
        fd = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
        try:
            st = os.fstat(fd)
            _fail(stat.S_ISREG(st.st_mode) and stat.S_IMODE(st.st_mode) == 0o600
                  and st.st_uid == os.getuid(), "private regular checkpoint required")
        finally:
            os.close(fd)
        conn = sqlite3.connect(path)
        try:
            conn.execute("PRAGMA journal_mode=DELETE")
            conn.execute("PRAGMA synchronous=FULL")
            _fail(conn.execute("PRAGMA quick_check").fetchall() == [("ok",)],
                  "checkpoint integrity failure")
            with conn:
                conn.execute("CREATE TABLE IF NOT EXISTS worklist (singleton INTEGER PRIMARY KEY CHECK(singleton=1), pin TEXT NOT NULL)")
                conn.execute("CREATE TABLE IF NOT EXISTS done (seq INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, result BLOB NOT NULL, sha TEXT NOT NULL)")
                saved = conn.execute("SELECT pin FROM worklist").fetchall()
                prior = conn.execute("SELECT seq,name,result,sha FROM done ORDER BY seq").fetchall()
                if not saved:
                    _fail(not prior, "unbound checkpoint")
                    conn.execute("INSERT INTO worklist VALUES (1,?)", (pin,))
                else:
                    _fail(saved == [(pin,)], "checkpoint worklist binding mismatch")
            _fail(len(prior) <= len(ordered), "checkpoint has unexpected jobs")
            for i, (seq, name, result, sha) in enumerate(prior):
                _fail((seq, name) == (i, ordered[i].name)
                      and type(result) is bytes and 0 < len(result) <= 65_536
                      and _sha(result) == sha, "invalid completed checkpoint")
            newly = []
            for i in range(len(prior), min(len(ordered), len(prior) + max_jobs)):
                j = ordered[i]
                payload = run_cpu(j)
                _fail(type(payload) is bytes and 0 < len(payload) <= 65_536,
                      "invalid bounded CPU result")
                sha = _sha(payload)
                with conn:
                    conn.execute("INSERT INTO done VALUES (?,?,?,?)", (i, j.name, payload, sha))
                newly.append((j.name, sha))
            return {"worklist_sha256": pin, "done": len(prior)+len(newly),
                    "total": len(ordered), "newly_committed": tuple(newly),
                    "status": "CPU_QUEUE_ONLY_NOT_CERTIFIED"}
        finally:
            conn.close()
    finally:
        os.close(lockfd)
