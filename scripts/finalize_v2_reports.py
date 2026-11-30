#!/usr/bin/env python3
"""Merge sensitivity into the existing V2 JSON and write reports + repo docs."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path("/workspace/futodds/science_bench_v2")
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, "/workspace/futodds-repo")
# run_benchmark_v2 lives in repo scripts but imports from ROOT paths
sys.path.insert(0, "/workspace/futodds-repo/scripts")
sys.path.insert(0, "/workspace/futodds-repo/src")

from run_benchmark_v2 import OUTPUTS, _now, sha256_file, write_reports  # type: ignore  # noqa: E402

REPO_DOCS = Path("/workspace/futodds-repo/docs")
POLICIES = ["lag_120m", "lag_150m", "lag_180m", "lag_240m", "next_day_utc"]


def main() -> int:
    t0 = time.time()
    v2_path = OUTPUTS / "benchmark_walkforward_v2.json"
    payload = json.loads(v2_path.read_text(encoding="utf-8"))
    sens = {}
    for name in POLICIES:
        p = OUTPUTS / f"sensitivity_{name}.json"
        if not p.is_file():
            raise SystemExit(f"missing {p}")
        sens[name] = json.loads(p.read_text(encoding="utf-8"))
    payload["sensitivity"] = sens
    payload["generated_at"] = _now()
    payload["resume_note"] = (
        "Primary walk-forward, full OOS / pre-holdout / holdout evaluation, "
        "per-league analysis, V1/V2 comparison and 9-slot delta were reused "
        "from the 15:40 CET (Europe/Rome, UTC+1) artifact. Official perturbation "
        "is bit-identical. Availability-lag sensitivity was recomputed with the "
        "vectorized headline scorer (same expansion/eps as the shared scoring "
        "module; causal walk-forward unchanged)."
    )
    paths = write_reports(payload, OUTPUTS)
    manifest = []
    extra = [
        OUTPUTS / "certified_sample_report_v2.json",
        OUTPUTS / "scientific_traceability_delta_v2.json",
        OUTPUTS / "perturbation_v2.json",
    ]
    for path in list(paths.values()) + extra:
        if path.is_file():
            manifest.append({"file": path.name, "bytes": path.stat().st_size, "sha256": sha256_file(path)})
    man = {"generated_at": _now(), "timezone": "Europe/Rome (CET, UTC+1)", "files": manifest}
    man_path = OUTPUTS / "benchmark_v2_sha256_manifest.json"
    man_path.write_text(json.dumps(man, indent=2), encoding="utf-8")
    REPO_DOCS.mkdir(parents=True, exist_ok=True)
    for path in list(paths.values()) + [man_path]:
        (REPO_DOCS / path.name).write_bytes(path.read_bytes())
    (REPO_DOCS / "pl13_drive_sha256_manifest.json").write_bytes(man_path.read_bytes())
    print(f"[{_now()}] finalized reports in {time.time()-t0:.1f}s")
    for k, v in paths.items():
        print(f"  {k}: {v}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
