"""Stage: strictly point-in-time team/league profiles.

Wraps ``futodds.profiles.incremental`` and annotates availability with
``result_available_at_utc`` / ``feature_available_at_utc`` /
``prediction_cutoff_utc`` (Gate 1, t431u). Historical results are admitted
only when they are actually available at the prediction cutoff — kickoff
alone is not sufficient.
"""

from __future__ import annotations

from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from futodds.orchestrator.atomic import atomic_write_json, canonicalize_for_product


def _product_json(ctx, path, payload):
    atomic_write_json(path, canonicalize_for_product(payload, ctx.config.work_dir))
    return path

from futodds.orchestrator.stages.base import RunContext, StageResult
from futodds.orchestrator.zstd_partition import write_zstd_table
from futodds.warehouse.availability import annotate_availability

STAGE = "build-profiles"


def input_paths(ctx: RunContext) -> list[Path]:
    return [
        Path(ctx.config.work_dir) / "reconcile",
        Path(ctx.config.work_dir) / "warehouse",
        Path(ctx.config.incoming_dir),
    ]


def _candidate_frames(ctx: RunContext):
    import pandas as pd

    roots = [
        Path(ctx.config.work_dir) / "reconcile",
        Path(ctx.config.incoming_dir),
    ]
    for root in roots:
        if not root.exists():
            continue
        for path in sorted(root.rglob("*.parquet")):
            table = pq.read_table(path)
            frame = table.to_pandas()
            yield path, frame
        for path in sorted(root.rglob("*.csv")):
            yield path, pd.read_csv(path)


def run(ctx: RunContext) -> StageResult:
    from futodds.profiles.incremental import compute_profiles_for_frame, prepare_match_frame

    out = Path(ctx.config.work_dir) / "profiles"
    out.mkdir(parents=True, exist_ok=True)
    outputs: list[str] = []
    notes: list[str] = []
    n_rows = 0
    used = None
    for path, frame in _candidate_frames(ctx):
        if frame is None or len(frame) == 0:
            continue
        if "kickoff_utc" not in frame.columns and "kickoff" not in frame.columns:
            notes.append(f"skipped {path}: no kickoff_utc")
            continue
        required = {"home", "away", "status"}
        # Accept home_team/away_team aliases.
        cols = set(frame.columns)
        if "home" not in cols and "home_team" in cols:
            frame = frame.rename(columns={"home_team": "home"})
            cols = set(frame.columns)
        if "away" not in cols and "away_team" in cols:
            frame = frame.rename(columns={"away_team": "away"})
            cols = set(frame.columns)
        if not required.issubset(set(frame.columns)):
            notes.append(
                f"skipped {path}: missing {sorted(required - set(frame.columns))}"
            )
            continue
        used = str(path)
        annotated = annotate_availability(frame)
        # Conservative: if a real result-available timestamp is absent the
        # availability module documents the estimated hypothesis. We never
        # label a merely estimated timestamp as verified.
        work = annotated.copy()
        if "kickoff" not in work.columns and "kickoff_utc" in work.columns:
            work["kickoff"] = work["kickoff_utc"]
        for col, default in (("is_tbc", False), ("source_member", ""), ("source_row_num", 0)):
            if col not in work.columns:
                work[col] = default
        n_rows = int(len(work))
        try:
            prepared, team_prof, league_prof, filter_report = compute_profiles_for_frame(work)
            dest_matches = out / "matches_prepared.parquet"
            dest_team = out / "team_profiles_prematch.parquet"
            dest_league = out / "league_profiles_prematch.parquet"
            write_zstd_table(pa.Table.from_pandas(prepared), dest_matches)
            write_zstd_table(pa.Table.from_pandas(team_prof), dest_team)
            write_zstd_table(pa.Table.from_pandas(league_prof), dest_league)
            outputs.extend([str(dest_matches), str(dest_team), str(dest_league)])
            filt = out / "profile_filter_report.json"
            atomic_write_json(filt, filter_report)
            outputs.append(str(filt))
            n_rows = int(len(prepared))
        except Exception as exc:
            notes.append(
                f"incremental profiles not computed for {path}: {type(exc).__name__}: {exc}"
            )
        avail = out / "matches_with_availability.parquet"
        write_zstd_table(pa.Table.from_pandas(annotated), avail)
        outputs.append(str(avail))
        break

    report = ctx.product("build-profiles", "profiles_report.json")
    _product_json(ctx, report,
        {
            "stage": STAGE,
            "source": used,
            "n_rows": n_rows,
            "notes": notes,
            "availability_rule": (
                "Historical FT results are usable only when "
                "result_available_at_utc < prediction_cutoff_utc. "
                "kickoff_utc < as_of_utc is necessary but not sufficient. "
                "Estimated availability is never labelled temporally verified."
            ),
            "codex_master_written": False,
        },
    )
    outputs.append(str(report))
    return StageResult(stage=STAGE, outputs=outputs, metadata={"n_rows": n_rows, "source": used})
