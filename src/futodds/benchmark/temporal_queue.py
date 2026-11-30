"""Min-heap temporal update queue ordered by data availability (GATE 1).

Events:

- ``RESULT`` at ``result_available_at_utc`` — ingest the FT result into
  team/league profiles, Elo, Poisson rates, Dixon-Coles / Gamma-Poisson
  buffers, league stats.
- ``PREDICT`` at ``prediction_cutoff_utc`` (kickoff) — issue a pre-match
  forecast from state that only contains results with
  ``result_available_at_utc <= prediction_cutoff_utc``.
- ``REFIT`` is triggered lazily when the prediction month changes, after
  any RESULT events at the same timestamp have been flushed.

At a tied timestamp, RESULT events are processed before PREDICT events
so the documented rule ``result_available_at_utc <= prediction_cutoff_utc``
holds with equality inclusive.
"""

from __future__ import annotations

import heapq
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable, Iterator, Literal

import pandas as pd


EventKind = Literal["RESULT", "PREDICT"]

# Lower number = higher priority at the same timestamp.
_KIND_PRIORITY = {"RESULT": 0, "PREDICT": 1}


@dataclass(order=True, slots=True)
class TemporalEvent:
    when: pd.Timestamp
    priority: int
    seq: int
    kind: str = field(compare=False)
    index: int = field(compare=False)


class TemporalUpdateQueue:
    """Min-heap of RESULT / PREDICT events."""

    def __init__(self) -> None:
        self._heap: list[TemporalEvent] = []
        self._seq = 0

    def __len__(self) -> int:
        return len(self._heap)

    def push(self, when: pd.Timestamp, kind: EventKind, index: int) -> None:
        t = pd.Timestamp(when)
        if t.tzinfo is None:
            t = t.tz_localize("UTC")
        else:
            t = t.tz_convert("UTC")
        ev = TemporalEvent(
            when=t,
            priority=_KIND_PRIORITY[kind],
            seq=self._seq,
            kind=kind,
            index=index,
        )
        self._seq += 1
        heapq.heappush(self._heap, ev)

    def pop(self) -> TemporalEvent:
        return heapq.heappop(self._heap)

    def peek(self) -> TemporalEvent | None:
        return self._heap[0] if self._heap else None

    def drain(self) -> Iterator[TemporalEvent]:
        while self._heap:
            yield heapq.heappop(self._heap)


def build_queue(
    rows: list[MappingOrRow] | Iterable[dict[str, Any]],
    *,
    include_result: Callable[[dict[str, Any]], bool] | None = None,
    include_predict: Callable[[dict[str, Any]], bool] | None = None,
) -> TemporalUpdateQueue:
    """Push PREDICT for every row and RESULT only for ingestible history rows."""
    q = TemporalUpdateQueue()
    for i, row in enumerate(rows):
        rec = dict(row)
        cutoff = rec["prediction_cutoff_utc"]
        if include_predict is None or include_predict(rec):
            q.push(cutoff, "PREDICT", i)
        if include_result is None or include_result(rec):
            q.push(rec["result_available_at_utc"], "RESULT", i)
    return q


# Type alias documented for callers (avoid importing Mapping only for hints).
MappingOrRow = dict[str, Any]
