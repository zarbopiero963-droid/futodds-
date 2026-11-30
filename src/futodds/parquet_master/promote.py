"""Chronological, transactional promotion design (isolated only).

Individual files may be processed in parallel. Promotion into a MASTER
checkpoint (when later authorised) MUST remain strictly chronological
and transactional. This module implements that commit protocol against
an isolated local/Drive bench area only. It never writes Codex MASTER
files (MASTER_LOCK.json, MASTER_CHECKPOINT.json, or MASTER folders).
"""
from __future__ import annotations
import json, os
from pathlib import Path
from datetime import datetime, timezone
from futodds.parquet_master.gates import run_cross_file_gate

def match_snapshot_paths(work_dir, source_file):
    day = Path(source_file).stem
    norm = Path(work_dir) / "warehouse" / "normalized"
    parts = sorted(norm.glob(f"match_snapshots__{day}.part-*.parquet"))
    if parts:
        return parts
    return [norm / f"match_snapshots__{source_file}"]

def chronological_commit(results: list[dict], isolated_state_path: Path) -> dict:
    """Commit intra-file PASS results in calendar order after cross-file gates.

    Transaction: write a temp state then os.replace. A failed day blocks
    promotion of later days (chronological integrity), even if they already
    have intra-file PASS products sitting in worker directories.
    """
    ordered = sorted(results, key=lambda r: r["source_file"])
    committed = []
    blocked = []
    prev = None
    for r in ordered:
        entry = {
            "source_file": r["source_file"],
            "intra_status": r.get("status"),
            "source_sha256": r.get("source_sha256"),
        }
        if r.get("status") != "MASTER_PASS_INTRA":
            entry["committed"] = False
            entry["reason"] = "intra-file gates not PASS"
            blocked.append(entry)
            # later days cannot promote
            for later in ordered[ordered.index(r) + 1:]:
                blocked.append({
                    "source_file": later["source_file"],
                    "committed": False,
                    "reason": f"blocked by chronological predecessor {r['source_file']}",
                })
            break
        if prev is not None:
            cf = run_cross_file_gate(
                Path(prev["source_path"]),
                match_snapshot_paths(prev["work_dir"], prev["source_file"]),
                Path(r["source_path"]),
                match_snapshot_paths(r["work_dir"], r["source_file"]),
            )
            entry["cross_file"] = cf
            if not cf["CROSS_FILE_RECONSTRUCTION_PASS"] and cf["cross_file"]["shared_event_ids"] > 0:
                entry["committed"] = False
                entry["reason"] = "CROSS_FILE_RECONSTRUCTION_PASS failed"
                blocked.append(entry)
                for later in ordered[ordered.index(r) + 1:]:
                    blocked.append({
                        "source_file": later["source_file"],
                        "committed": False,
                        "reason": f"blocked by chronological predecessor {r['source_file']}",
                    })
                break
            if cf["cross_file"]["shared_event_ids"] == 0:
                entry["cross_file_note"] = "no shared event_ids with immediate predecessor in this isolated sample; gate recorded as N/A (not a silent PASS)"
                entry["CROSS_FILE_RECONSTRUCTION_PASS"] = None
            else:
                entry["CROSS_FILE_RECONSTRUCTION_PASS"] = True
        entry["committed"] = True
        entry["isolated_only"] = True
        entry["would_update_codex_master"] = False
        committed.append(entry)
        prev = r
    state = {
        "protocol": "ISOLATED_CHRONOLOGICAL_TRANSACTIONAL_V1",
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "codex_master_written": False,
        "committed": committed,
        "blocked": blocked,
    }
    isolated_state_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = isolated_state_path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2, default=str), encoding="utf-8")
    os.replace(tmp, isolated_state_path)
    return state
