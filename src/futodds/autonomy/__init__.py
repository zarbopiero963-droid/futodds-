"""Autonomous, environment-agnostic FUTODDS task orchestrator.

Persistent queue, dependency DAG, bounded retries, host guards and a
cross-platform supervisor. This package never calls an AI/LLM API, never
writes Codex Parquet MASTER, never talks to BETWATCH, and never enables LIVE.
"""

from futodds.autonomy.queue import STATES, TaskQueue

__all__ = ["STATES", "TaskQueue"]
