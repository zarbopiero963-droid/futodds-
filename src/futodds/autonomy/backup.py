"""Checkpoint and report backup to a local Drive-mirror folder.

No credentials are written. A Google Drive / rclone upload is used only when
the operator has already configured the existing Drive transport; otherwise
files stay in ``work_dir/backups`` and ``work_dir/drive_mirror``.
"""

from __future__ import annotations

import shutil
from datetime import datetime, timezone
from pathlib import Path

from futodds.autonomy.config import AutonomyConfig
from futodds.autonomy.queue import TaskQueue


def sync_checkpoints(config: AutonomyConfig) -> dict[str, object]:
    config.ensure_dirs()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    dest = config.backup_dir / stamp
    dest.mkdir(parents=True, exist_ok=True)
    copied: list[str] = []
    sources = [
        config.queue_path,
        config.heartbeat_path,
        config.work_dir / "state",
        config.report_dir,
        config.work_dir / "pipeline" / "state",
    ]
    for src in sources:
        if not src.exists():
            continue
        target = dest / src.name
        if src.is_dir():
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(src, target, ignore=shutil.ignore_patterns("*.tmp", "*.lock"))
        else:
            shutil.copy2(src, target)
        copied.append(str(target))
    mirror = config.work_dir / "drive_mirror" / "autonomy_backups" / stamp
    if dest.exists():
        mirror.parent.mkdir(parents=True, exist_ok=True)
        if mirror.exists():
            shutil.rmtree(mirror)
        shutil.copytree(dest, mirror)
    return {
        "backup_dir": str(dest),
        "mirror_dir": str(mirror),
        "copied": copied,
        "codex_master_written": False,
        "queue_counts": TaskQueue(config.queue_path).counts() if config.queue_path.exists() else {},
    }
