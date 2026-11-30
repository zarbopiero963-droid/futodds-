"""FAST: autonomy queue state machine, dependencies, retries, BLOCKED, mutex."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from futodds.autonomy.queue import QueueError, Task, TaskQueue


@pytest.fixture
def queue(tmp_path: Path) -> TaskQueue:
    return TaskQueue(tmp_path / "queue.sqlite")


def test_enqueue_and_claim_complete(queue: TaskQueue) -> None:
    queue.enqueue(Task(id="a", name="a"))
    claimed = queue.claim("a", worker_pid=1)
    assert claimed.status == "RUNNING"
    assert claimed.attempt == 1
    done = queue.complete("a", {"ok": True})
    assert done.status == "PASS"
    assert queue.counts()["PASS"] == 1


def test_illegal_transition_rejected(queue: TaskQueue) -> None:
    queue.enqueue(Task(id="a", name="a"))
    queue.claim("a", worker_pid=1)
    queue.complete("a")
    with pytest.raises(QueueError, match="Cannot claim"):
        queue.claim("a", worker_pid=1)


def test_dependency_order(queue: TaskQueue) -> None:
    queue.enqueue(Task(id="a", name="a"))
    queue.enqueue(Task(id="b", name="b", depends_on=("a",)))
    assert [t.id for t in queue.runnable()] == ["a"]
    with pytest.raises(QueueError, match="unmet"):
        queue.claim("b", worker_pid=1)
    queue.claim("a", worker_pid=1)
    queue.complete("a")
    assert [t.id for t in queue.runnable()] == ["b"]
    queue.claim("b", worker_pid=1)
    queue.complete("b")
    assert queue.get("b").status == "PASS"


def test_retries_with_backoff(queue: TaskQueue) -> None:
    queue.enqueue(Task(id="a", name="a", max_attempts=3, backoff_base_seconds=10, backoff_cap_seconds=60))
    queue.claim("a", worker_pid=1)
    again = queue.fail("a", "boom")
    assert again.status == "PENDING"
    assert again.attempt == 1
    assert again.not_before is not None
    assert [t.id for t in queue.runnable()] == []  # backoff not elapsed
    past = datetime.now(timezone.utc) + timedelta(seconds=30)
    assert [t.id for t in queue.runnable(now=past)] == ["a"]


def test_terminal_failure_blocks_dependents_independent_continues(queue: TaskQueue) -> None:
    queue.enqueue(Task(id="a", name="a", max_attempts=1))
    queue.enqueue(Task(id="child", name="child", depends_on=("a",)))
    queue.enqueue(Task(id="sibling", name="sibling"))
    queue.claim("a", worker_pid=1)
    failed = queue.fail("a", "nope")
    assert failed.status == "FAILED"
    child = queue.get("child")
    assert child.status == "BLOCKED"
    assert "a is FAILED" in (child.blocked_reason or "")
    assert [t.id for t in queue.runnable()] == ["sibling"]
    queue.claim("sibling", worker_pid=2)
    queue.complete("sibling")
    assert queue.get("sibling").status == "PASS"
    assert queue.get("child").status == "BLOCKED"


def test_blocked_propagation_chain(queue: TaskQueue) -> None:
    queue.enqueue(Task(id="a", name="a"))
    queue.enqueue(Task(id="b", name="b", depends_on=("a",)))
    queue.enqueue(Task(id="c", name="c", depends_on=("b",)))
    queue.block("a", "missing entrypoint")
    assert queue.get("b").status == "BLOCKED"
    assert queue.get("c").status == "BLOCKED"
    events = queue.events(task_id="b")
    assert any(e["event"] == "status:BLOCKED" for e in events)


def test_mutex_prevents_parallel_heavy(queue: TaskQueue) -> None:
    queue.enqueue(Task(id="p", name="p", mutex_group="heavy", resource_class="heavy"))
    queue.enqueue(Task(id="t", name="t", mutex_group="heavy", resource_class="heavy"))
    queue.claim("p", worker_pid=1)
    assert [t.id for t in queue.runnable()] == []
    with pytest.raises(QueueError, match="Mutex"):
        queue.claim("t", worker_pid=2)
    queue.complete("p")
    assert [t.id for t in queue.runnable()] == ["t"]


def test_recover_stale_running(queue: TaskQueue) -> None:
    queue.enqueue(Task(id="a", name="a"))
    claimed = queue.claim("a", worker_pid=99)
    stale_at = datetime.now(timezone.utc) + timedelta(seconds=200)
    recovered = queue.recover_stale(max_age_seconds=90, now=stale_at)
    assert [t.id for t in recovered] == ["a"]
    assert queue.get("a").status == "PENDING"
    assert queue.get("a").worker_pid is None
    # Fresh claim after recovery.
    assert claimed.status == "RUNNING"
    again = queue.claim("a", worker_pid=100)
    assert again.attempt == 2
    assert again.status == "RUNNING"


def test_heavy_disallowed_not_runnable(queue: TaskQueue) -> None:
    queue.enqueue(Task(id="h", name="h", resource_class="heavy"))
    queue.enqueue(Task(id="l", name="l", resource_class="light"))
    assert [t.id for t in queue.runnable(allow_heavy=False)] == ["l"]
