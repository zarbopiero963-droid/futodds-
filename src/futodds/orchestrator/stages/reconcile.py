"""Stage: deduplication, canonical aliases, cross-source reconciliation.

Enforces the PL9-IDNS-001 namespace split: ``internal_futodds_match_id``
(parquet.event_id / api.fixture_id) is never treated as interchangeable
with ``betfair_event_id`` (csv.id_betfair / api.id_betfair).
"""

from __future__ import annotations

from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from futodds.identity import (
    IdNamespace,
    IdentityError,
    forbid_cross_namespace_join,
)
from futodds.orchestrator.atomic import atomic_write_json, canonicalize_for_product


def _product_json(ctx, path, payload):
    atomic_write_json(path, canonicalize_for_product(payload, ctx.config.work_dir))
    return path

from futodds.orchestrator.errors import StageError
from futodds.orchestrator.stages.base import RunContext, StageResult
from futodds.orchestrator.zstd_partition import write_zstd_table
from futodds.warehouse.aliases import attach_canonical_ids, resolve_leagues, resolve_teams
from futodds.warehouse.collisions import annotate_collisions, certified_extract
from futodds.warehouse.identifiers import assert_legal_verified_exact_link, known_illegal_links

STAGE = "reconcile"


def input_paths(ctx: RunContext) -> list[Path]:
    return [
        Path(ctx.config.work_dir) / "csv_normalized",
        Path(ctx.config.work_dir) / "parquet_isolated",
        Path(ctx.config.incoming_dir),
    ]


def _load_tables(root: Path) -> list[tuple[str, object]]:
    import pandas as pd

    frames: list[tuple[str, object]] = []
    if not root.exists():
        return frames
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if path.suffix.lower() == ".parquet":
            frames.append((str(path), pq.read_table(path).to_pandas()))
        elif path.suffix.lower() in {".csv", ".txt"} and path.stat().st_size > 0:
            frames.append((str(path), pd.read_csv(path)))
    return frames


def _assert_namespace_guards() -> list[str]:
    """Run the identity / dictionary guards and return a confirmation log."""
    notes: list[str] = []
    try:
        forbid_cross_namespace_join(IdNamespace.CSV_ID_BETFAIR, IdNamespace.PARQUET_EVENT_ID)
        raise StageError("forbid_cross_namespace_join must raise on betfair vs event_id")
    except IdentityError:
        notes.append("forbid_cross_namespace_join(csv.id_betfair, parquet.event_id)=REFUSED")
    # Same canonical namespace must be allowed (event_id == fixture_id).
    forbid_cross_namespace_join(IdNamespace.PARQUET_EVENT_ID, IdNamespace.API_FIXTURE_ID)
    notes.append("forbid_cross_namespace_join(parquet.event_id, api.fixture_id)=ALLOWED")
    for left, right in known_illegal_links():
        try:
            assert_legal_verified_exact_link(left, right)
            raise StageError(f"illegal link {left} <-> {right} was not rejected")
        except ValueError:
            notes.append(f"rejected VERIFIED_EXACT {left} <-> {right}")
    return notes


def run(ctx: RunContext) -> StageResult:
    guard_notes = _assert_namespace_guards()
    work = Path(ctx.config.work_dir)
    frames = _load_tables(work / "csv_normalized") + _load_tables(work / "incoming")
    out_dir = work / "reconcile"
    out_dir.mkdir(parents=True, exist_ok=True)
    reports: list[dict] = []
    outputs: list[str] = []
    for source, frame in frames:
        if frame is None or len(frame) == 0:
            continue
        home_col = "home" if "home" in frame.columns else ("home_team" if "home_team" in frame.columns else None)
        away_col = "away" if "away" in frame.columns else ("away_team" if "away_team" in frame.columns else None)
        if home_col and away_col:
            labels = [str(v) for v in list(frame[home_col]) + list(frame[away_col]) if v is not None]
            teams = resolve_teams(labels)
            frame = attach_canonical_ids(frame, teams=teams, home_col=home_col, away_col=away_col)
        else:
            teams = resolve_teams([])
            frame = attach_canonical_ids(frame)
        if "country" in frame.columns and "competition" in frame.columns:
            pairs = list(zip(frame["country"].astype(str), frame["competition"].astype(str)))
            leagues = resolve_leagues(pairs)
        else:
            leagues = resolve_leagues([])

        has_entity = "match_entity_id" in frame.columns or {"kickoff_utc", "home", "away"}.issubset(frame.columns)
        if has_entity:
            annotated = annotate_collisions(frame)
            certified = certified_extract(annotated)
            collision_note = "annotated"
        else:
            annotated = frame
            certified = frame
            collision_note = "skipped_missing_entity_key"

        src_stem = Path(source).stem
        orig_path = out_dir / f"{src_stem}.original.parquet"
        cert_path = out_dir / f"{src_stem}.certified.parquet"
        write_zstd_table(pa.Table.from_pandas(annotated), orig_path)
        write_zstd_table(pa.Table.from_pandas(certified), cert_path)
        reports.append(
            {
                "source": source,
                "n_rows_original": int(len(annotated)),
                "n_rows_certified": int(len(certified)),
                "n_team_labels": len(teams),
                "n_league_pairs": len(leagues),
                "collision_note": collision_note,
                "originals_retained": True,
            }
        )
        outputs.extend([str(orig_path), str(cert_path)])

    report = ctx.product("reconcile", "reconcile_report.json")
    payload = {
        "stage": STAGE,
        "namespace_policy": {
            "internal_futodds_match_id": "parquet.event_id == api.fixture_id",
            "betfair_event_id": "csv.id_betfair == api.id_betfair",
            "cross_namespace_join": "FORBIDDEN",
            "illegal_links_catalogued": [list(pair) for pair in known_illegal_links()],
            "guards": guard_notes,
        },
        "reports": reports,
        "originals_retained": True,
        "codex_master_written": False,
    }
    _product_json(ctx, report, payload)
    outputs.append(str(report))
    return StageResult(stage=STAGE, outputs=outputs, metadata={"n_sources": len(reports)})
