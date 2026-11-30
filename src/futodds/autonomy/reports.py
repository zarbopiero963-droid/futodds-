"""Daily progress reports (Markdown + JSON) with secret redaction."""

from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

from futodds.autonomy.atomic_io import atomic_write_json, atomic_write_text
from futodds.autonomy.config import AutonomyConfig
from futodds.autonomy.guards import ResourceGuard
from futodds.autonomy.queue import TaskQueue

_SECRET_KEY = re.compile(
    r"(api[_-]?key|password|passwd|secret|token|authorization|private[_-]?key|session)",
    re.IGNORECASE,
)
_SECRET_VALUE = re.compile(
    r"(?i)(api[_-]?key|password|secret|token|authorization)\s*[:=]\s*\S+"
)


def redact(value: object) -> object:
    if isinstance(value, dict):
        out = {}
        for k, v in value.items():
            if _SECRET_KEY.search(str(k)):
                out[k] = "***"
            else:
                out[k] = redact(v)
        return out
    if isinstance(value, list):
        return [redact(v) for v in value]
    if isinstance(value, str):
        return _SECRET_VALUE.sub(lambda m: m.group(1) + "=***", value)
    return value


def _now_local_label() -> str:
    # Reports are written with a UTC timestamp; humans may convert to Europe/Rome.
    now = datetime.now(timezone.utc)
    return now.strftime("%Y-%m-%dT%H:%M:%SZ")


def write_progress_report(config: AutonomyConfig) -> list[Path]:
    config.ensure_dirs()
    queue = TaskQueue(config.queue_path)
    guard = ResourceGuard(config)
    snap = guard.snapshot(pause_flag=config.pause_flag.exists())
    counts = queue.counts()
    tasks = [
        {
            "id": t.id,
            "name": t.name,
            "status": t.status,
            "attempt": t.attempt,
            "resource_class": t.resource_class,
            "mutex_group": t.mutex_group,
            "blocked_reason": t.blocked_reason,
            "last_error": t.last_error,
            "depends_on": list(t.depends_on),
        }
        for t in queue.list()
    ]
    payload = redact(
        {
            "generated_at_utc": _now_local_label(),
            "host_profile": config.host_profile,
            "parquet_mode": config.parquet_mode,
            "allow_heavy": config.allow_heavy,
            "workers": config.workers,
            "codex_master_written": False,
            "openrouter_spend": "unchanged_not_called",
            "counts": counts,
            "resources": snap.to_dict(),
            "tasks": tasks,
        }
    )
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    json_path = config.report_dir / f"progress_{stamp}.json"
    md_path = config.report_dir / f"progress_{stamp}.md"
    latest_json = config.report_dir / "progress_latest.json"
    latest_md = config.report_dir / "progress_latest.md"
    atomic_write_json(json_path, payload)
    atomic_write_json(latest_json, payload)
    lines = [
        f"# FUTODDS autonomy progress — {payload['generated_at_utc']}",
        "",
        f"- Host profile: `{config.host_profile}`",
        f"- Parquet mode: `{config.parquet_mode}` (production remains gated on PR #16)",
        f"- Heavy work allowed: `{config.allow_heavy}`",
        f"- Workers: `{config.workers}`",
        f"- Queue: PENDING={counts.get('PENDING', 0)} RUNNING={counts.get('RUNNING', 0)} "
        f"PASS={counts.get('PASS', 0)} FAILED={counts.get('FAILED', 0)} BLOCKED={counts.get('BLOCKED', 0)}",
        f"- Resources: free RAM {snap.free_ram_mb:.0f} MB / {snap.total_ram_mb:.0f} MB, "
        f"free disk {snap.free_disk_mb:.0f} MB, paused={snap.paused}",
        "- Codex MASTER written: no",
        "- OpenRouter: not called",
        "",
        "## Tasks",
        "",
        "| id | status | class | reason |",
        "|---|---|---|---|",
    ]
    for t in tasks:
        reason = t.get("blocked_reason") or t.get("last_error") or ""
        reason = str(reason).replace("|", "/")[:180]
        lines.append(f"| {t['id']} | {t['status']} | {t['resource_class']} | {reason} |")
    lines.append("")
    atomic_write_text(md_path, "\n".join(lines) + "\n")
    atomic_write_text(latest_md, "\n".join(lines) + "\n")
    # Best-effort local Drive mirror (no secrets, no credentials required).
    mirror = config.work_dir / "drive_mirror" / "reports"
    mirror.mkdir(parents=True, exist_ok=True)
    atomic_write_json(mirror / "progress_latest.json", payload)
    atomic_write_text(mirror / "progress_latest.md", "\n".join(lines) + "\n")
    return [json_path, md_path, latest_json, latest_md]
