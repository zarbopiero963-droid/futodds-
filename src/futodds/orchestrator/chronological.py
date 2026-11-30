"""Chronological, transactional promotion protocol (isolated destinations only).

Consolidates ``parquet_master_bench/pipeline/promote.py``. Individual files
may be processed in parallel; promotion into a checkpoint must stay in
calendar order and use an atomic write-and-rename. This module never
writes Codex Parquet MASTER files.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping

from futodds.orchestrator.atomic import atomic_write_json
from futodds.orchestrator.checkpoint import assert_not_codex_master_path

PASS_STATUSES = frozenset({"PASS", "MASTER_PASS_INTRA", "ISOLATED_PASS"})

CrossFileGate = Callable[[Mapping[str, Any], Mapping[str, Any]], Mapping[str, Any]]


def chronological_commit(
    results: list[dict[str, Any]],
    isolated_state_path: str | Path,
    *,
    cross_file_gate: CrossFileGate | None = None,
) -> dict[str, Any]:
    """Commit intra-file PASS results in calendar (source_file) order.

    A failed or non-PASS day blocks promotion of every later day, even if
    those later days already have intra-file PASS products sitting in
    worker directories.
    """
    dest = Path(isolated_state_path)
    assert_not_codex_master_path(dest)
    ordered = sorted(results, key=lambda r: str(r.get("source_file", "")))
    committed: list[dict[str, Any]] = []
    blocked: list[dict[str, Any]] = []
    prev: dict[str, Any] | None = None

    def _block_rest(start_index: int, reason: str, current: dict[str, Any] | None = None) -> None:
        if current is not None:
            blocked.append(current)
        for later in ordered[start_index + 1 :]:
            blocked.append(
                {
                    "source_file": later.get("source_file"),
                    "committed": False,
                    "reason": reason,
                }
            )

    for index, item in enumerate(ordered):
        entry: dict[str, Any] = {
            "source_file": item.get("source_file"),
            "intra_status": item.get("status"),
            "source_sha256": item.get("source_sha256"),
            "isolated_only": True,
            "would_update_codex_master": False,
        }
        status = str(item.get("status") or "")
        if status not in PASS_STATUSES:
            entry["committed"] = False
            entry["reason"] = "intra-file gates not PASS"
            _block_rest(index, f"blocked by chronological predecessor {item.get('source_file')}", entry)
            break
        if prev is not None and cross_file_gate is not None:
            gate = dict(cross_file_gate(prev, item))
            entry["cross_file"] = gate
            passed = bool(gate.get("CROSS_FILE_RECONSTRUCTION_PASS") or gate.get("passed"))
            shared = int(gate.get("shared_event_ids") or (gate.get("cross_file") or {}).get("shared_event_ids") or 0)
            if not passed and shared > 0:
                entry["committed"] = False
                entry["reason"] = "CROSS_FILE_RECONSTRUCTION_PASS failed"
                _block_rest(index, f"blocked by chronological predecessor {item.get('source_file')}", entry)
                break
            if shared == 0:
                entry["cross_file_note"] = (
                    "no shared event_ids with immediate predecessor; gate recorded as N/A (not a silent PASS)"
                )
                entry["CROSS_FILE_RECONSTRUCTION_PASS"] = None
            else:
                entry["CROSS_FILE_RECONSTRUCTION_PASS"] = True
        entry["committed"] = True
        committed.append(entry)
        prev = item

    state = {
        "protocol": "ISOLATED_CHRONOLOGICAL_TRANSACTIONAL_V1",
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "codex_master_written": False,
        "committed": committed,
        "blocked": blocked,
    }
    dest.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_json(dest, state)
    return state
