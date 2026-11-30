"""Persistent SQLite task queue with atomic state transitions.

States: PENDING, RUNNING, PASS, FAILED, BLOCKED.

- A PASS task automatically makes dependents runnable (if their other
  dependencies have also PASSed).
- Terminal FAILED or BLOCKED dependencies propagate BLOCKED to dependents
  while independent tasks continue.
- FAILED tasks below ``max_attempts`` return to PENDING with exponential
  backoff; after the last attempt they stay FAILED and propagate.
- Stale RUNNING rows (dead worker / expired heartbeat) are recovered to
  PENDING so a supervisor restart can resume.
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable

STATES = ("PENDING", "RUNNING", "PASS", "FAILED", "BLOCKED")

VALID_TRANSITIONS: dict[str, frozenset[str]] = {
    "PENDING": frozenset({"RUNNING", "BLOCKED", "PASS"}),
    "RUNNING": frozenset({"PASS", "FAILED", "PENDING", "BLOCKED"}),
    "FAILED": frozenset({"PENDING", "BLOCKED"}),
    "BLOCKED": frozenset({"PENDING"}),
    "PASS": frozenset({"PENDING"}),  # explicit operator reset only
}


class QueueError(Exception):
    """Queue or state-machine error."""


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(ts: datetime | None = None) -> str:
    return (ts or _utc_now()).isoformat()


def _parse(ts: str | None) -> datetime | None:
    if not ts:
        return None
    return datetime.fromisoformat(ts)


def _dumps(value: Any) -> str:
    return json.dumps(value, sort_keys=True, default=str)


def _loads(raw: str | None, default: Any) -> Any:
    if not raw:
        return default
    return json.loads(raw)


@dataclass
class Task:
    id: str
    name: str
    status: str = "PENDING"
    depends_on: tuple[str, ...] = ()
    max_attempts: int = 3
    attempt: int = 0
    backoff_base_seconds: float = 5.0
    backoff_cap_seconds: float = 300.0
    not_before: str | None = None
    mutex_group: str | None = None
    resource_class: str = "light"  # light | heavy
    payload: dict[str, Any] | None = None
    last_error: str | None = None
    blocked_reason: str | None = None
    result: dict[str, Any] | None = None
    created_at: str = ""
    updated_at: str = ""
    started_at: str | None = None
    finished_at: str | None = None
    worker_pid: int | None = None
    heartbeat_at: str | None = None

    def to_row(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "status": self.status,
            "depends_on": _dumps(list(self.depends_on)),
            "max_attempts": int(self.max_attempts),
            "attempt": int(self.attempt),
            "backoff_base_seconds": float(self.backoff_base_seconds),
            "backoff_cap_seconds": float(self.backoff_cap_seconds),
            "not_before": self.not_before,
            "mutex_group": self.mutex_group,
            "resource_class": self.resource_class,
            "payload": _dumps(self.payload or {}),
            "last_error": self.last_error,
            "blocked_reason": self.blocked_reason,
            "result": _dumps(self.result) if self.result is not None else None,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "started_at": self.started_at,
            "finished_at": self.finished_at,
            "worker_pid": self.worker_pid,
            "heartbeat_at": self.heartbeat_at,
        }

    @classmethod
    def from_row(cls, row: sqlite3.Row | dict[str, Any]) -> "Task":
        data = dict(row)
        deps = _loads(data.get("depends_on"), [])
        payload = _loads(data.get("payload"), {})
        result = _loads(data.get("result"), None)
        return cls(
            id=data["id"],
            name=data["name"],
            status=data["status"],
            depends_on=tuple(deps),
            max_attempts=int(data["max_attempts"]),
            attempt=int(data["attempt"]),
            backoff_base_seconds=float(data["backoff_base_seconds"]),
            backoff_cap_seconds=float(data["backoff_cap_seconds"]),
            not_before=data.get("not_before"),
            mutex_group=data.get("mutex_group"),
            resource_class=data.get("resource_class") or "light",
            payload=payload,
            last_error=data.get("last_error"),
            blocked_reason=data.get("blocked_reason"),
            result=result,
            created_at=data.get("created_at") or "",
            updated_at=data.get("updated_at") or "",
            started_at=data.get("started_at"),
            finished_at=data.get("finished_at"),
            worker_pid=data.get("worker_pid"),
            heartbeat_at=data.get("heartbeat_at"),
        )


_SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('PENDING','RUNNING','PASS','FAILED','BLOCKED')),
    depends_on TEXT NOT NULL DEFAULT '[]',
    max_attempts INTEGER NOT NULL DEFAULT 3,
    attempt INTEGER NOT NULL DEFAULT 0,
    backoff_base_seconds REAL NOT NULL DEFAULT 5,
    backoff_cap_seconds REAL NOT NULL DEFAULT 300,
    not_before TEXT,
    mutex_group TEXT,
    resource_class TEXT NOT NULL DEFAULT 'light',
    payload TEXT NOT NULL DEFAULT '{}',
    last_error TEXT,
    blocked_reason TEXT,
    result TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    started_at TEXT,
    finished_at TEXT,
    worker_pid INTEGER,
    heartbeat_at TEXT
);
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts TEXT NOT NULL,
    task_id TEXT,
    event TEXT NOT NULL,
    detail TEXT
);
CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);
CREATE INDEX IF NOT EXISTS idx_events_task ON events(task_id);
"""


class TaskQueue:
    """SQLite-backed queue. Every mutation uses a single IMMEDIATE transaction."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.path), timeout=30, isolation_level=None)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=FULL")
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA busy_timeout=30000")
        return conn

    def _init(self) -> None:
        with self._connect() as conn:
            conn.executescript(_SCHEMA)

    def _log(self, conn: sqlite3.Connection, task_id: str | None, event: str, detail: str | None = None) -> None:
        conn.execute(
            "INSERT INTO events(ts, task_id, event, detail) VALUES (?,?,?,?)",
            (_iso(), task_id, event, detail),
        )

    def enqueue(self, task: Task) -> Task:
        if task.status not in STATES:
            raise QueueError(f"Invalid status {task.status!r}")
        now = _iso()
        if not task.created_at:
            task.created_at = now
        task.updated_at = now
        row = task.to_row()
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            existing = conn.execute("SELECT id FROM tasks WHERE id=?", (task.id,)).fetchone()
            if existing:
                conn.execute("ROLLBACK")
                raise QueueError(f"Task {task.id!r} already exists")
            cols = ", ".join(row)
            placeholders = ", ".join("?" for _ in row)
            conn.execute(f"INSERT INTO tasks ({cols}) VALUES ({placeholders})", list(row.values()))
            self._log(conn, task.id, "enqueued", task.status)
            conn.execute("COMMIT")
        return task

    def get(self, task_id: str) -> Task | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
        return Task.from_row(row) if row else None

    def list(self, status: str | None = None) -> list[Task]:
        with self._connect() as conn:
            if status:
                rows = conn.execute("SELECT * FROM tasks WHERE status=? ORDER BY id", (status,)).fetchall()
            else:
                rows = conn.execute("SELECT * FROM tasks ORDER BY id").fetchall()
        return [Task.from_row(r) for r in rows]

    def events(self, task_id: str | None = None, limit: int = 200) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if task_id:
                rows = conn.execute(
                    "SELECT * FROM events WHERE task_id=? ORDER BY id DESC LIMIT ?",
                    (task_id, limit),
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM events ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) for r in rows]

    def _fetch(self, conn: sqlite3.Connection, task_id: str) -> Task:
        row = conn.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
        if row is None:
            raise QueueError(f"Unknown task {task_id!r}")
        return Task.from_row(row)

    def _transition(self, conn: sqlite3.Connection, task: Task, new_status: str, **fields: Any) -> Task:
        if new_status not in VALID_TRANSITIONS.get(task.status, frozenset()):
            raise QueueError(f"Illegal transition {task.status} -> {new_status} for {task.id}")
        now = _iso()
        fields.setdefault("status", new_status)
        fields.setdefault("updated_at", now)
        assignments = ", ".join(f"{k}=?" for k in fields)
        values = list(fields.values()) + [task.id]
        conn.execute(f"UPDATE tasks SET {assignments} WHERE id=?", values)
        self._log(conn, task.id, f"status:{new_status}", fields.get("blocked_reason") or fields.get("last_error"))
        return self._fetch(conn, task.id)

    def _deps(self, conn: sqlite3.Connection, task: Task) -> list[Task]:
        out: list[Task] = []
        for dep_id in task.depends_on:
            row = conn.execute("SELECT * FROM tasks WHERE id=?", (dep_id,)).fetchone()
            if row is None:
                raise QueueError(f"Task {task.id!r} depends on missing {dep_id!r}")
            out.append(Task.from_row(row))
        return out

    def _mutex_busy(self, conn: sqlite3.Connection, mutex_group: str | None, exclude_id: str | None = None) -> bool:
        if not mutex_group:
            return False
        rows = conn.execute(
            "SELECT id FROM tasks WHERE mutex_group=? AND status='RUNNING' AND id!=?",
            (mutex_group, exclude_id or ""),
        ).fetchall()
        return bool(rows)

    def runnable(self, *, allow_heavy: bool = True, now: datetime | None = None) -> list[Task]:
        """PENDING tasks whose dependencies have PASSed, backoff elapsed, mutex free."""
        moment = now or _utc_now()
        ready: list[Task] = []
        with self._connect() as conn:
            pending = [Task.from_row(r) for r in conn.execute("SELECT * FROM tasks WHERE status='PENDING' ORDER BY id")]
            for task in pending:
                if task.resource_class == "heavy" and not allow_heavy:
                    continue
                if task.not_before and _parse(task.not_before) and _parse(task.not_before) > moment:
                    continue
                deps = self._deps(conn, task)
                if any(d.status in {"FAILED", "BLOCKED"} for d in deps):
                    continue
                if any(d.status != "PASS" for d in deps):
                    continue
                if self._mutex_busy(conn, task.mutex_group, task.id):
                    continue
                ready.append(task)
        return ready

    def claim(self, task_id: str, *, worker_pid: int, allow_heavy: bool = True, now: datetime | None = None) -> Task:
        moment = now or _utc_now()
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            task = self._fetch(conn, task_id)
            if task.status != "PENDING":
                conn.execute("ROLLBACK")
                raise QueueError(f"Cannot claim {task_id} from {task.status}")
            if task.resource_class == "heavy" and not allow_heavy:
                conn.execute("ROLLBACK")
                raise QueueError(f"Heavy task {task_id} is not allowed on this host")
            if task.not_before and _parse(task.not_before) and _parse(task.not_before) > moment:
                conn.execute("ROLLBACK")
                raise QueueError(f"Task {task_id} is waiting until {task.not_before}")
            deps = self._deps(conn, task)
            blocked = [d for d in deps if d.status in {"FAILED", "BLOCKED"}]
            if blocked:
                reasons = "; ".join(f"{d.id} is {d.status}: {d.blocked_reason or d.last_error or d.status}" for d in blocked)
                self._transition(
                    conn,
                    task,
                    "BLOCKED",
                    blocked_reason=f"dependency {reasons}",
                    finished_at=_iso(moment),
                )
                conn.execute("COMMIT")
                raise QueueError(f"Task {task_id} blocked by failed/blocked dependencies")
            if any(d.status != "PASS" for d in deps):
                conn.execute("ROLLBACK")
                raise QueueError(f"Task {task_id} has unmet dependencies")
            if self._mutex_busy(conn, task.mutex_group, task.id):
                conn.execute("ROLLBACK")
                raise QueueError(f"Mutex {task.mutex_group!r} is held")
            updated = self._transition(
                conn,
                task,
                "RUNNING",
                attempt=task.attempt + 1,
                started_at=_iso(moment),
                worker_pid=worker_pid,
                heartbeat_at=_iso(moment),
                last_error=None,
                blocked_reason=None,
                finished_at=None,
            )
            conn.execute("COMMIT")
            return updated

    def heartbeat(self, task_id: str, *, worker_pid: int | None = None) -> Task:
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            task = self._fetch(conn, task_id)
            if task.status != "RUNNING":
                conn.execute("ROLLBACK")
                raise QueueError(f"Cannot heartbeat {task_id} in {task.status}")
            fields: dict[str, Any] = {"heartbeat_at": _iso(), "updated_at": _iso()}
            if worker_pid is not None:
                fields["worker_pid"] = worker_pid
            assignments = ", ".join(f"{k}=?" for k in fields)
            conn.execute(f"UPDATE tasks SET {assignments} WHERE id=?", list(fields.values()) + [task_id])
            conn.execute("COMMIT")
            return self._fetch(conn, task_id)

    def complete(self, task_id: str, result: dict[str, Any] | None = None) -> Task:
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            task = self._fetch(conn, task_id)
            updated = self._transition(
                conn,
                task,
                "PASS",
                result=_dumps(result or {}),
                finished_at=_iso(),
                worker_pid=None,
                heartbeat_at=None,
                last_error=None,
                blocked_reason=None,
            )
            conn.execute("COMMIT")
            return updated

    def fail(self, task_id: str, error: str, *, now: datetime | None = None) -> Task:
        """Record a failure. Retry with backoff, or mark FAILED and propagate."""
        moment = now or _utc_now()
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            task = self._fetch(conn, task_id)
            if task.attempt < task.max_attempts:
                delay = min(
                    task.backoff_cap_seconds,
                    task.backoff_base_seconds * (2 ** max(task.attempt - 1, 0)),
                )
                not_before = _iso(moment + timedelta(seconds=delay))
                updated = self._transition(
                    conn,
                    task,
                    "PENDING",
                    last_error=error,
                    not_before=not_before,
                    worker_pid=None,
                    heartbeat_at=None,
                    finished_at=_iso(moment),
                )
                self._log(conn, task.id, "retry_scheduled", f"attempt={task.attempt}/{task.max_attempts} not_before={not_before}")
                conn.execute("COMMIT")
                return updated
            updated = self._transition(
                conn,
                task,
                "FAILED",
                last_error=error,
                finished_at=_iso(moment),
                worker_pid=None,
                heartbeat_at=None,
            )
            self._propagate_blocked(conn, task.id, f"dependency {task.id} is FAILED: {error}")
            conn.execute("COMMIT")
            return updated

    def block(self, task_id: str, reason: str) -> Task:
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            task = self._fetch(conn, task_id)
            if task.status == "BLOCKED" and task.blocked_reason == reason:
                conn.execute("COMMIT")
                return task
            updated = self._transition(
                conn,
                task,
                "BLOCKED",
                blocked_reason=reason,
                finished_at=_iso(),
                worker_pid=None,
                heartbeat_at=None,
            )
            self._propagate_blocked(conn, task.id, f"dependency {task.id} is BLOCKED: {reason}")
            conn.execute("COMMIT")
            return updated

    def reset(self, task_id: str) -> Task:
        """Operator reset of PASS/FAILED/BLOCKED back to PENDING."""
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            task = self._fetch(conn, task_id)
            updated = self._transition(
                conn,
                task,
                "PENDING",
                blocked_reason=None,
                last_error=None,
                not_before=None,
                finished_at=None,
                worker_pid=None,
                heartbeat_at=None,
            )
            conn.execute("COMMIT")
            return updated

    def _propagate_blocked(self, conn: sqlite3.Connection, source_id: str, reason: str) -> None:
        """Mark PENDING/RUNNING dependents BLOCKED. Independent tasks are untouched."""
        rows = conn.execute("SELECT * FROM tasks").fetchall()
        tasks = [Task.from_row(r) for r in rows]
        changed = True
        blocked_ids = {source_id}
        while changed:
            changed = False
            for task in tasks:
                if task.id in blocked_ids:
                    continue
                if task.status in {"PASS", "FAILED", "BLOCKED"}:
                    continue
                if any(dep in blocked_ids for dep in task.depends_on):
                    self._transition(conn, task, "BLOCKED", blocked_reason=reason, finished_at=_iso(), worker_pid=None, heartbeat_at=None)
                    blocked_ids.add(task.id)
                    changed = True
            tasks = [Task.from_row(r) for r in conn.execute("SELECT * FROM tasks").fetchall()]

    def propagate_blocked(self) -> list[Task]:
        """Recompute BLOCKED for any PENDING task whose deps are FAILED/BLOCKED."""
        blocked: list[Task] = []
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            for task in [Task.from_row(r) for r in conn.execute("SELECT * FROM tasks WHERE status='PENDING'")]:
                deps = self._deps(conn, task)
                bad = [d for d in deps if d.status in {"FAILED", "BLOCKED"}]
                if bad:
                    reasons = "; ".join(f"{d.id} is {d.status}: {d.blocked_reason or d.last_error or d.status}" for d in bad)
                    updated = self._transition(
                        conn,
                        task,
                        "BLOCKED",
                        blocked_reason=f"dependency {reasons}",
                        finished_at=_iso(),
                    )
                    self._propagate_blocked(conn, task.id, updated.blocked_reason or reasons)
                    blocked.append(updated)
            conn.execute("COMMIT")
        return blocked

    def recover_stale(self, *, max_age_seconds: int, now: datetime | None = None) -> list[Task]:
        """Return stale RUNNING tasks to PENDING so the supervisor can resume."""
        moment = now or _utc_now()
        recovered: list[Task] = []
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            running = [Task.from_row(r) for r in conn.execute("SELECT * FROM tasks WHERE status='RUNNING'")]
            for task in running:
                hb = _parse(task.heartbeat_at or task.started_at or task.updated_at)
                if hb is None or (moment - hb).total_seconds() >= max_age_seconds:
                    updated = self._transition(
                        conn,
                        task,
                        "PENDING",
                        last_error=f"recovered stale RUNNING (last heartbeat {task.heartbeat_at})",
                        worker_pid=None,
                        heartbeat_at=None,
                        not_before=None,
                    )
                    self._log(conn, task.id, "recovered_stale", updated.last_error)
                    recovered.append(updated)
            conn.execute("COMMIT")
        return recovered

    def running_mutexes(self) -> set[str]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT DISTINCT mutex_group FROM tasks WHERE status='RUNNING' AND mutex_group IS NOT NULL"
            ).fetchall()
        return {r[0] for r in rows if r[0]}

    def counts(self) -> dict[str, int]:
        with self._connect() as conn:
            rows = conn.execute("SELECT status, COUNT(*) AS n FROM tasks GROUP BY status").fetchall()
        out = {s: 0 for s in STATES}
        for r in rows:
            out[r["status"]] = int(r["n"])
        return out
