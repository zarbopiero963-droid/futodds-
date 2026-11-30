"""Point-in-time PRE-MATCH Feature Store query engine.

RM-PR-17. Queries monthly ZSTD FEATURE_STORE partitions. ``as_of_utc`` is
the ``prediction_cutoff_utc``. Historical *results* are admitted only when
``result_available_at_utc < prediction_cutoff_utc``. A match kicking off at
15:00 is therefore not usable as a result at 15:30. ``kickoff_utc < as_of_utc``
remains a necessary same-kickoff / future guard, but it is not sufficient
for outcomes (Gate 1, review t431u).

When the archive has no result-publication timestamp the engine uses a
conservative ``result_lag_minutes`` (default 180) and flags the estimate
``AVAILABILITY_ESTIMATED_CONSERVATIVE``. Estimated timestamps are never
claimed to be verified.

Outcome / status columns are never returned as features unless the caller
asks for them as a *separate* evaluation-target frame.

Vendor ``prob_*`` and average columns are served when requested as
PRE-MATCH candidates, but are always flagged
``TEMPORAL_STATUS_UNVERIFIED_CAVEAT``: their as-of timestamp relative to
kickoff has not been independently proven.

Identifier discipline (PL9-IDNS-001):

- The laboratory match key is ``kickoff_utc|home|away`` (or
  ``match_entity_id`` when present).
- ``csv.id_betfair`` is a distinct Betfair namespace and is **never** used
  as a join, partition or deduplication key.
- ``parquet.event_id`` / ``api.fixture_id`` are not join keys of this CSV
  Feature Store.

This module never writes to the Codex Parquet MASTER and never calls the
Futodds API.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

import duckdb
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from futodds.identity import IdentityError
from futodds.warehouse.aliases import attach_canonical_ids
from futodds.warehouse.availability import (
    AVAILABILITY_ESTIMATED_CONSERVATIVE,
    AVAILABILITY_MODES,
    AVAILABILITY_UNAVAILABLE,
    AVAILABILITY_VERIFIED,
    DEFAULT_RESULT_LAG_MINUTES,
    annotate_availability,
    filter_available,
    prediction_cutoff_utc,
)
from futodds.warehouse.collisions import (
    annotate_collisions,
    certified_extract,
)
from futodds.warehouse.counts import (
    DEFAULT_OUTPUT,
    FEATURE_STORE_PARTITIONS,
    pl9_output_dir,
)
from futodds.warehouse.identifiers import BETFAIR_EVENT_ID, namespace_of


TEMPORAL_STATUS_UNVERIFIED_CAVEAT = "TEMPORAL_STATUS_UNVERIFIED_CAVEAT"

# This-match outcomes / status. Must not appear in a PRE-MATCH feature matrix.
DEFAULT_TARGET_COLUMNS: frozenset[str] = frozenset(
    {
        "status",
        "home_goals",
        "away_goals",
        "ht_score",
        "corners_home",
        "corners_away",
        "yellow_cards_home",
        "yellow_cards_away",
        "red_cards_home",
        "red_cards_away",
    }
)

# Identity / lineage columns carried in the metadata frame, not the feature matrix.
DEFAULT_METADATA_COLUMNS: tuple[str, ...] = (
    "kickoff_utc",
    "match_entity_id",
    "entity_confidence",
    "entity_class",
    "date_raw",
    "calendar_date",
    "date",
    "time",
    "home",
    "away",
    "country",
    "competition",
    "competition_type",
    "season",
    "venue",
    "is_cup",
    "is_friendly",
    "is_betfair",
    "id_betfair",
    "is_primary",
    "source_zip",
    "source_member",
    "source_row_num",
    "source_month",
    "source_file_date",
    "feature_available_at_utc",
    "result_available_at_utc",
    "feature_availability_flag",
    "result_availability_flag",
    "result_lag_minutes_applied",
    "prediction_cutoff_utc",
    "collision_class",
    "collision_group_size",
    "is_certified_primary",
    "certified_exclusion_reason",
    "league_id",
    "league_key",
    "home_canonical_team_id",
    "away_canonical_team_id",
    "home_team_string_id",
    "away_team_string_id",
)

VENUE_SPLITS = ("home", "away", "overall")
_PARTITION_NAME = re.compile(r"feature_store_(\d{4}-\d{2})_part\d+\.parquet$")

# Join / partition keys that belong to the Betfair namespace. Using them as
# a PIT join key is a hard error (PL9-IDNS-001).
_FORBIDDEN_JOIN_KEYS = frozenset(
    {
        "id_betfair",
        "csv.id_betfair",
        "api.id_betfair",
        "betfair_event_id",
    }
)


class PitQueryError(ValueError):
    """Illegal point-in-time query (leakage, target leakage, or bad arguments)."""


def assert_legal_join_key(column: str) -> None:
    """Refuse any join/dedup key in the Betfair identifier namespace."""
    name = str(column).strip()
    if name in _FORBIDDEN_JOIN_KEYS or namespace_of(name) == BETFAIR_EVENT_ID:
        raise IdentityError(
            f"forbidden PIT join/dedup key {name!r}: csv.id_betfair belongs to "
            "the betfair_event_id namespace and must never be used as a join, "
            "partition or primary-key. Use match_entity_id or "
            "kickoff_utc|home|away."
        )
    # Also reject an explicit attempt to join betfair with an internal id.
    if name in {"event_id", "parquet.event_id", "fixture_id", "api.fixture_id"}:
        raise IdentityError(
            f"forbidden PIT join/dedup key {name!r}: parquet.event_id and "
            "api.fixture_id belong to internal_futodds_match_id and are not "
            "Feature Store join keys. Use match_entity_id or kickoff_utc|home|away. "
            "Never join them to csv.id_betfair."
        )


def is_vendor_unverified_column(name: str) -> bool:
    """Vendor probability / average columns with unverified as-of timestamps."""
    col = name.strip()
    lower = col.lower()
    if lower.startswith("prob_"):
        return True
    if lower.endswith("_avg") or lower.endswith("_average"):
        return True
    if "_avg_" in lower or "_average_" in lower:
        return True
    if lower.endswith("_media") or "_media_" in lower:
        # Portuguese "média" columns in the vendor index block (ASCII form).
        return True
    if lower.startswith("index_") and "media" in lower:
        return True
    return False


def load_target_columns(schema_path: Path | None) -> frozenset[str]:
    if schema_path is not None and schema_path.is_file():
        import json

        doc = json.loads(schema_path.read_text())
        listed = doc.get("target_or_status_columns") or doc.get("target_columns")
        if listed:
            return frozenset(str(c) for c in listed)
    return DEFAULT_TARGET_COLUMNS


def discover_feature_store_dir(
    feature_store_dir: Path | str | None = None,
    output_dir: Path | str | None = None,
) -> Path | None:
    """Locate monthly FEATURE_STORE partitions (case-insensitive dirname)."""
    if feature_store_dir is not None:
        path = Path(feature_store_dir)
        return path if path.is_dir() else None
    env = os.environ.get("FUTODDS_FEATURE_STORE_DIR")
    if env:
        path = Path(env)
        if path.is_dir():
            return path
    roots: list[Path] = []
    if output_dir is not None:
        roots.append(Path(output_dir))
    found = pl9_output_dir()
    if found is not None:
        roots.append(found)
    env_out = os.environ.get("FUTODDS_PL9_OUTPUT")
    if env_out:
        roots.append(Path(env_out))
    roots.append(Path(DEFAULT_OUTPUT))
    seen: set[Path] = set()
    for root in roots:
        root = root.resolve() if root.exists() else root
        if root in seen:
            continue
        seen.add(root)
        for name in ("FEATURE_STORE", "feature_store"):
            candidate = root / "dw" / name
            if candidate.is_dir() and any(candidate.glob("feature_store_*.parquet")):
                return candidate
    return None


def list_partition_paths(store_dir: Path) -> list[Path]:
    paths = sorted(store_dir.glob("feature_store_*.parquet"))
    return [p for p in paths if _PARTITION_NAME.search(p.name)]


def _month_of(ts: pd.Timestamp) -> str:
    ts = pd.Timestamp(ts)
    if ts.tzinfo is None:
        ts = ts.tz_localize("UTC")
    else:
        ts = ts.tz_convert("UTC")
    return f"{ts.year:04d}-{ts.month:02d}"


def _to_utc_timestamp(value: Any) -> pd.Timestamp:
    ts = pd.Timestamp(value)
    if ts.tzinfo is None:
        return ts.tz_localize("UTC")
    return ts.tz_convert("UTC")


def prune_partitions(
    paths: Sequence[Path],
    as_of_utc: Any,
    lookback_days: int | None = None,
) -> list[Path]:
    """Keep partitions that can contain rows with ``kickoff_utc < as_of_utc``."""
    as_of = _to_utc_timestamp(as_of_utc)
    as_of_month = _month_of(as_of)
    min_month = None
    if lookback_days is not None:
        min_month = _month_of(as_of - pd.Timedelta(days=int(lookback_days)))
    kept: list[Path] = []
    for path in paths:
        match = _PARTITION_NAME.search(path.name)
        if not match:
            continue
        month = match.group(1)
        if month > as_of_month:
            continue
        if min_month is not None and month < min_month:
            continue
        kept.append(path)
    return kept


def _quote_path(path: Path) -> str:
    return str(path.resolve()).replace("'", "''")


@dataclass
class PitQueryResult:
    """Aligned PRE-MATCH feature matrix, metadata, and optional targets."""

    features: pd.DataFrame
    metadata: pd.DataFrame
    targets: pd.DataFrame | None
    column_flags: dict[str, str]
    query: dict[str, Any] = field(default_factory=dict)

    @property
    def n_rows(self) -> int:
        return int(len(self.features))

    def assert_no_target_leak(self, target_columns: Iterable[str] | None = None) -> None:
        banned = frozenset(target_columns) if target_columns is not None else DEFAULT_TARGET_COLUMNS
        leaked = [c for c in self.features.columns if c in banned]
        if leaked:
            raise PitQueryError(
                f"outcome / status columns leaked into the feature matrix: {leaked}"
            )

    def assert_strictly_before(self, as_of_utc: Any) -> None:
        as_of = _to_utc_timestamp(as_of_utc)
        if "kickoff_utc" not in self.metadata.columns:
            raise PitQueryError("metadata is missing kickoff_utc")
        kickoff = pd.to_datetime(self.metadata["kickoff_utc"], utc=True)
        if (kickoff >= as_of).any():
            n = int((kickoff >= as_of).sum())
            raise PitQueryError(
                f"{n} row(s) have kickoff_utc >= as_of_utc ({as_of.isoformat()}); "
                "same-kickoff and future matches must be excluded"
            )

    def assert_available_before(self, as_of_utc: Any, *, mode: str = "results") -> None:
        """Gate 1: results must be available strictly before the prediction cutoff."""
        self.assert_strictly_before(as_of_utc)
        as_of = _to_utc_timestamp(as_of_utc)
        if mode == "results":
            col, flag_col = "result_available_at_utc", "result_availability_flag"
        elif mode == "prematch_features":
            col, flag_col = "feature_available_at_utc", "feature_availability_flag"
        else:
            raise PitQueryError(f"unknown availability mode {mode!r}")
        if self.n_rows == 0:
            return
        if col not in self.metadata.columns:
            raise PitQueryError(f"metadata is missing {col}")
        ts = pd.to_datetime(self.metadata[col], utc=True)
        if ts.isna().any() or bool((ts >= as_of).any()):
            n = int(ts.isna().sum() + (ts >= as_of).sum())
            raise PitQueryError(
                f"{n} row(s) have {col} missing or >= prediction_cutoff_utc "
                f"({as_of.isoformat()}); kickoff_utc alone is not a sufficient "
                "availability guard for historical results"
            )
        if flag_col in self.metadata.columns:
            flags = self.metadata[flag_col].astype(str)
            # Estimated rows must never be labelled verified.
            bad = flags.eq(AVAILABILITY_VERIFIED) & self.metadata.get(
                "result_lag_minutes_applied", pd.Series([-1] * len(flags))
            ).ge(0)
            # A verified flag is legal only with an explicit timestamp source;
            # the default path never produces it. We only reject mixed claims
            # when the query itself recorded estimated lags on those rows.
            if flag_col == "result_availability_flag" and "result_lag_minutes_applied" in self.metadata.columns:
                estimated_but_verified = flags.eq(AVAILABILITY_VERIFIED) & self.metadata[
                    "result_lag_minutes_applied"
                ].ge(0)
                if bool(estimated_but_verified.any()):
                    raise PitQueryError(
                        "estimated result timestamps were claimed AVAILABILITY_VERIFIED"
                    )


class PitQueryEngine:
    """DuckDB / PyArrow reader over monthly FEATURE_STORE partitions."""

    def __init__(
        self,
        feature_store_dir: Path | str | None = None,
        *,
        partition_paths: Sequence[Path] | None = None,
        output_dir: Path | str | None = None,
        target_columns: Iterable[str] | None = None,
    ) -> None:
        if partition_paths is not None:
            self.partition_paths = [Path(p) for p in partition_paths]
            self.store_dir = (
                self.partition_paths[0].parent if self.partition_paths else None
            )
        else:
            store = discover_feature_store_dir(feature_store_dir, output_dir)
            if store is None:
                raise PitQueryError(
                    "FEATURE_STORE directory not found. Pass feature_store_dir "
                    "or set FUTODDS_FEATURE_STORE_DIR / FUTODDS_PL9_OUTPUT."
                )
            self.store_dir = Path(store)
            self.partition_paths = list_partition_paths(self.store_dir)
        if not self.partition_paths:
            raise PitQueryError("no feature_store_YYYY-MM_part*.parquet partitions found")
        schema_path = None
        if self.store_dir is not None:
            candidate = self.store_dir / "feature_store_schema.json"
            if candidate.is_file():
                schema_path = candidate
        self.target_columns = (
            frozenset(target_columns)
            if target_columns is not None
            else load_target_columns(schema_path)
        )
        # Peek at one partition for the full column list (cheap: metadata only).
        self._schema_names = list(pq.ParquetFile(self.partition_paths[0]).schema_arrow.names)

    @classmethod
    def from_paths(cls, paths: Sequence[Path | str], **kwargs: Any) -> "PitQueryEngine":
        return cls(partition_paths=[Path(p) for p in paths], **kwargs)

    def available_columns(self) -> list[str]:
        return list(self._schema_names)

    def feature_columns(self) -> list[str]:
        """PRE-MATCH candidate columns: everything except targets and metadata."""
        meta = set(DEFAULT_METADATA_COLUMNS)
        banned = set(self.target_columns) | meta
        return [c for c in self._schema_names if c not in banned]

    def column_flags(self, columns: Iterable[str] | None = None) -> dict[str, str]:
        cols = list(columns) if columns is not None else self.feature_columns()
        return {
            c: TEMPORAL_STATUS_UNVERIFIED_CAVEAT
            for c in cols
            if is_vendor_unverified_column(c)
        }

    def _select_columns(
        self,
        requested: Sequence[str] | None,
        *,
        include_targets: bool,
    ) -> tuple[list[str], list[str], list[str]]:
        """Return (feature_cols, metadata_cols, target_cols)."""
        available = set(self._schema_names)
        # Always derive kickoff_utc from date_raw or date.
        meta_cols = [c for c in DEFAULT_METADATA_COLUMNS if c in available or c == "kickoff_utc" or c == "is_primary"]
        # is_primary / kickoff_utc may be computed, not stored.
        stored_meta = [c for c in meta_cols if c in available]
        if requested:
            unknown = [c for c in requested if c not in available and c not in {"kickoff_utc", "is_primary"}]
            if unknown:
                raise PitQueryError(f"unknown FEATURE_STORE columns: {unknown}")
            leaked = [c for c in requested if c in self.target_columns]
            if leaked:
                raise PitQueryError(
                    "refusing to return outcome / status columns as features: "
                    f"{leaked}. Pass include_targets=True to receive them in a "
                    "separate evaluation-target frame."
                )
            feature_cols = [c for c in requested if c not in self.target_columns]
        else:
            feature_cols = self.feature_columns()
        target_cols = sorted(self.target_columns & available) if include_targets else []
        # Ensure required identity fields are read even if not stored under those names.
        for needed in ("date_raw", "date", "home", "away", "match_entity_id", "source_member", "source_row_num", "source_zip"):
            if needed in available and needed not in stored_meta:
                stored_meta.append(needed)
        return feature_cols, stored_meta, target_cols

    def _compute_kickoff_and_primary(self, frame: pd.DataFrame) -> pd.DataFrame:
        out = frame.copy()
        if "kickoff_utc" in out.columns and out["kickoff_utc"].notna().any():
            out["kickoff_utc"] = pd.to_datetime(out["kickoff_utc"], utc=True)
        elif "date_raw" in out.columns:
            out["kickoff_utc"] = pd.to_datetime(out["date_raw"], utc=True)
        elif "date" in out.columns:
            out["kickoff_utc"] = pd.to_datetime(out["date"], utc=True)
        else:
            raise PitQueryError(
                "cannot derive kickoff_utc: need kickoff_utc, date_raw or date"
            )
        # Legacy first-row flag. Certified extracts use collision taxonomy
        # (Gate 4) and do not blindly honour this flag on CONFLICTING groups.
        sort_cols: list[str] = ["kickoff_utc"]
        for extra in ("home", "away", "source_member", "source_row_num", "source_zip"):
            if extra in out.columns:
                sort_cols.append(extra)
        out = out.sort_values(sort_cols, kind="mergesort").reset_index(drop=True)
        if "match_entity_id" in out.columns and out["match_entity_id"].notna().any():
            key = out["match_entity_id"].astype(str)
        else:
            key = (
                out["kickoff_utc"].astype("int64").astype(str)
                + "|"
                + out["home"].astype(str)
                + "|"
                + out["away"].astype(str)
            )
        out["is_primary"] = ~key.duplicated(keep="first")
        return out

    def _read(
        self,
        *,
        as_of_utc: Any,
        columns: Sequence[str],
        lookback_days: int | None,
        paths: Sequence[Path] | None = None,
        result_lag_minutes: int | None = None,
        availability: str = "results",
    ) -> pd.DataFrame:
        as_of = _to_utc_timestamp(as_of_utc)
        source = list(paths) if paths is not None else prune_partitions(
            self.partition_paths, as_of, lookback_days
        )
        if not source:
            return pd.DataFrame(columns=list(columns))
        stored = [c for c in columns if c in self._schema_names]
        if not stored:
            raise PitQueryError("no stored columns to project from FEATURE_STORE")
        quoted = ", ".join(f'"{c}"' for c in stored)
        file_list = ", ".join(f"'{_quote_path(p)}'" for p in source)
        if "date_raw" in stored:
            time_expr = "CAST(date_raw AS TIMESTAMPTZ)"
        elif "date" in stored:
            time_expr = "CAST(date AS TIMESTAMPTZ)"
        elif "kickoff_utc" in stored:
            time_expr = "CAST(kickoff_utc AS TIMESTAMPTZ)"
        else:
            raise PitQueryError("partitions lack date_raw / date / kickoff_utc")
        # Necessary kickoff guard (future / same-kickoff). Results mode also
        # pushes kickoff + lag < cutoff so late-finishing matches are dropped
        # in SQL before materialisation. Postponements are filtered later.
        sql = (
            f"SELECT {quoted}, {time_expr} AS kickoff_utc "
            f"FROM read_parquet([{file_list}], union_by_name=true, hive_partitioning=false) "
            f"WHERE {time_expr} < TIMESTAMPTZ '{as_of.isoformat()}'"
        )
        # Do not push result_lag into SQL: an explicit verified
        # result_available_at_utc may be earlier than kickoff + default lag,
        # and postponed rows must be classified after status is read.
        if lookback_days is not None:
            start = as_of - pd.Timedelta(days=int(lookback_days))
            sql += f" AND {time_expr} >= TIMESTAMPTZ '{start.isoformat()}'"
        con = duckdb.connect(database=":memory:")
        try:
            frame = con.execute(sql).fetchdf()
        finally:
            con.close()
        if frame.empty:
            if "kickoff_utc" not in frame.columns:
                frame["kickoff_utc"] = pd.Series(dtype="datetime64[ns, UTC]")
            return frame
        frame["kickoff_utc"] = pd.to_datetime(frame["kickoff_utc"], utc=True)
        return frame

    def query_history(
        self,
        as_of_utc: Any,
        *,
        team: str | None = None,
        venue_split: str = "overall",
        last_n_matches: int | None = None,
        lookback_days: int | None = None,
        season: str | None = None,
        country: str | None = None,
        competition: str | None = None,
        is_primary: bool = True,
        columns: Sequence[str] | None = None,
        include_targets: bool = False,
        partition_paths: Sequence[Path] | None = None,
        join_key: str | None = None,
        availability: str = "results",
        result_lag_minutes: int | None = None,
        exclude_unresolved_collisions: bool = True,
        team_aliases=None,
        attach_ids: bool = True,
    ) -> PitQueryResult:
        """Return history available at ``prediction_cutoff_utc`` (``as_of_utc``).

        Parameters
        ----------
        availability:
            ``results`` (default) keeps a row only when
            ``result_available_at_utc < as_of_utc``. ``prematch_features``
            uses ``feature_available_at_utc < as_of_utc`` (estimated as the
            kickoff) and still never returns outcomes as features.
        result_lag_minutes:
            Conservative lag used when no explicit result-publication
            timestamp exists. Default 180. The estimate is flagged
            ``AVAILABILITY_ESTIMATED_CONSERVATIVE``.
        is_primary:
            When True (default), return the *certified* extract: identical
            duplicates keep one row, complementary groups are coalesced,
            conflicting / unresolved groups are excluded (Gate 4). When
            False, every original row is returned with a collision class
            and nothing is dropped for conflicts.
        exclude_unresolved_collisions:
            Honoured when ``is_primary=True``. Default True.
        venue_split:
            ``overall`` (default), ``home`` or ``away``. Home/away splits
            require ``team`` and refer to the team's venue role, not the
            stadium name column.
        include_targets:
            When True, this-match outcomes are returned in ``result.targets``,
            never inside ``result.features``.
        join_key:
            Optional explicit join-key guard. Passing ``id_betfair`` raises
            ``IdentityError``.
        """
        if join_key is not None:
            assert_legal_join_key(join_key)
        if venue_split not in VENUE_SPLITS:
            raise PitQueryError(f"venue_split must be one of {VENUE_SPLITS}, got {venue_split!r}")
        if venue_split != "overall" and not team:
            raise PitQueryError("venue_split home/away requires a team name")
        if last_n_matches is not None and int(last_n_matches) < 0:
            raise PitQueryError("last_n_matches must be >= 0")
        if lookback_days is not None and int(lookback_days) < 0:
            raise PitQueryError("lookback_days must be >= 0")
        if availability not in AVAILABILITY_MODES:
            raise PitQueryError(f"availability must be one of {AVAILABILITY_MODES}, got {availability!r}")
        if result_lag_minutes is not None and int(result_lag_minutes) < 0:
            raise PitQueryError("result_lag_minutes must be >= 0")

        as_of = prediction_cutoff_utc(as_of_utc)
        feature_cols, meta_cols, target_cols = self._select_columns(
            columns, include_targets=include_targets
        )
        needed = list(dict.fromkeys(feature_cols + meta_cols + target_cols))
        for extra in (
            "home", "away", "season", "country", "competition",
            "date_raw", "date", "status", "is_cup",
            "result_available_at_utc", "feature_available_at_utc",
            # Conflict-classification fields must be read even when the
            # caller did not request them as features (Gate 4).
            "home_goals", "away_goals", "ht_score",
            "corners_home", "corners_away",
            "yellow_cards_home", "yellow_cards_away",
            "red_cards_home", "red_cards_away",
        ):
            if extra in self._schema_names and extra not in needed:
                needed.append(extra)

        frame = self._read(
            as_of_utc=as_of,
            columns=needed,
            lookback_days=lookback_days,
            paths=partition_paths,
            result_lag_minutes=result_lag_minutes,
            availability=availability,
        )
        query_meta = _query_meta(
            as_of, team, venue_split, last_n_matches, lookback_days, season,
            country, competition, is_primary, include_targets,
            availability=availability,
            result_lag_minutes=result_lag_minutes,
            exclude_unresolved_collisions=exclude_unresolved_collisions,
        )
        if frame.empty:
            features = pd.DataFrame(columns=feature_cols)
            metadata = pd.DataFrame(columns=["kickoff_utc", "is_primary"] + [c for c in meta_cols if c in self._schema_names])
            targets = pd.DataFrame(columns=target_cols) if include_targets else None
            result = PitQueryResult(
                features=features,
                metadata=metadata,
                targets=targets,
                column_flags=self.column_flags(feature_cols),
                query=query_meta,
            )
            result.assert_no_target_leak(self.target_columns)
            return result

        frame = self._compute_kickoff_and_primary(frame)
        frame = frame.loc[frame["kickoff_utc"] < as_of].copy()
        frame = annotate_availability(frame, result_lag_minutes=result_lag_minutes)
        frame["prediction_cutoff_utc"] = as_of
        frame = filter_available(frame, as_of, mode=availability)

        if team is not None and not frame.empty:
            if venue_split == "home":
                frame = frame.loc[frame["home"].astype(str) == str(team)].copy()
            elif venue_split == "away":
                frame = frame.loc[frame["away"].astype(str) == str(team)].copy()
            else:
                mask = (frame["home"].astype(str) == str(team)) | (
                    frame["away"].astype(str) == str(team)
                )
                frame = frame.loc[mask].copy()
        if season is not None and "season" in frame.columns and not frame.empty:
            frame = frame.loc[frame["season"].astype(str) == str(season)].copy()
        if country is not None and "country" in frame.columns and not frame.empty:
            frame = frame.loc[frame["country"].astype(str) == str(country)].copy()
        if competition is not None and "competition" in frame.columns and not frame.empty:
            frame = frame.loc[frame["competition"].astype(str) == str(competition)].copy()

        if not frame.empty:
            frame = frame.sort_values(
                ["kickoff_utc"] + [c for c in ("home", "away", "source_row_num") if c in frame.columns],
                kind="mergesort",
            ).reset_index(drop=True)
            if is_primary:
                frame = certified_extract(
                    frame, exclude_unresolved_collisions=exclude_unresolved_collisions
                )
            else:
                frame = annotate_collisions(frame)
            if last_n_matches is not None and not frame.empty:
                frame = frame.tail(int(last_n_matches)).reset_index(drop=True)
            if attach_ids and not frame.empty:
                frame = attach_canonical_ids(frame, teams=team_aliases)

        present_features = [c for c in feature_cols if c in frame.columns]
        features = frame[present_features].copy() if present_features else pd.DataFrame(index=frame.index)
        leak = [c for c in features.columns if c in self.target_columns]
        if leak:
            raise PitQueryError(f"internal target leak: {leak}")
        computed_meta = [
            "kickoff_utc", "is_primary",
            "feature_available_at_utc", "result_available_at_utc",
            "feature_availability_flag", "result_availability_flag",
            "result_lag_minutes_applied", "prediction_cutoff_utc",
            "collision_class", "collision_group_size",
            "is_certified_primary", "certified_exclusion_reason",
            "league_id", "league_key",
            "home_canonical_team_id", "away_canonical_team_id",
            "home_team_string_id", "away_team_string_id",
        ]
        meta_present = [c for c in [*computed_meta, *meta_cols] if c in frame.columns]
        meta_present = list(dict.fromkeys(meta_present))
        metadata = frame[meta_present].copy() if meta_present else pd.DataFrame(index=frame.index)
        targets = frame[target_cols].copy() if include_targets and target_cols else (
            pd.DataFrame(index=frame.index) if include_targets else None
        )
        result = PitQueryResult(
            features=features.reset_index(drop=True),
            metadata=metadata.reset_index(drop=True),
            targets=None if targets is None else targets.reset_index(drop=True),
            column_flags=self.column_flags(present_features),
            query=query_meta,
        )
        result.assert_no_target_leak(self.target_columns)
        if result.n_rows:
            result.assert_available_before(as_of, mode=availability)
        return result

    def features_for_match(
        self,
        *,
        kickoff_utc: Any,
        home: str | None = None,
        away: str | None = None,
        lead_minutes: int = 0,
        **kwargs: Any,
    ) -> PitQueryResult:
        """History available at this match's prediction cutoff (default: kickoff).

        Default ``availability='results'``: a prior match is included only
        when its estimated (or verified) result-available timestamp is
        strictly before this cutoff. Same-kickoff matches are excluded.
        """
        cutoff = prediction_cutoff_utc(kickoff_utc, lead_minutes=lead_minutes)
        return self.query_history(cutoff, **kwargs)


def _query_meta(
    as_of,
    team,
    venue_split,
    last_n_matches,
    lookback_days,
    season,
    country,
    competition,
    is_primary,
    include_targets,
    *,
    availability: str = "results",
    result_lag_minutes: int | None = None,
    exclude_unresolved_collisions: bool = True,
) -> dict[str, Any]:
    lag = DEFAULT_RESULT_LAG_MINUTES if result_lag_minutes is None else int(result_lag_minutes)
    return {
        "as_of_utc": pd.Timestamp(as_of).isoformat(),
        "prediction_cutoff_utc": pd.Timestamp(as_of).isoformat(),
        "cutoff_rule": (
            "result_available_at_utc < prediction_cutoff_utc"
            if availability == "results"
            else "feature_available_at_utc < prediction_cutoff_utc"
        ),
        "kickoff_guard": "kickoff_utc < prediction_cutoff_utc (necessary, not sufficient for results)",
        "availability": availability,
        "result_lag_minutes": lag if availability == "results" else None,
        "availability_flag_policy": (
            "AVAILABILITY_ESTIMATED_CONSERVATIVE when no explicit timestamp; "
            "never claimed AVAILABILITY_VERIFIED"
        ),
        "team": team,
        "venue_split": venue_split,
        "last_n_matches": last_n_matches,
        "lookback_days": lookback_days,
        "season": season,
        "country": country,
        "competition": competition,
        "is_primary": is_primary,
        "exclude_unresolved_collisions": exclude_unresolved_collisions,
        "include_targets": include_targets,
        "join_key_policy": "match_entity_id or kickoff_utc|home|away; never id_betfair",
        "vendor_unverified_flag": TEMPORAL_STATUS_UNVERIFIED_CAVEAT,
        "canonical_id_policy": "league_id=(country, competition); typographic canonical_team_id; never raw competition alone",
    }


def write_partition(path: Path, table: pa.Table | pd.DataFrame, *, compression: str = "zstd") -> Path:
    """Write a FEATURE_STORE-shaped partition (tests / overlays only)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(table, pd.DataFrame):
        table = pa.Table.from_pandas(table, preserve_index=False)
    pq.write_table(table, path, compression=compression)
    return path


def perturb_partition_targets(
    source: Path,
    dest: Path,
    *,
    target_columns: Iterable[str] | None = None,
    seed: int = 20261130,
    as_of_utc: Any | None = None,
) -> Path:
    """Copy a partition, mutating outcome and vendor columns of future rows.

    Kickoff timestamps are left intact. When ``as_of_utc`` is given, only
    rows with ``kickoff_utc >= as_of_utc`` are changed, so a PIT query with
    that cutoff must be bit-identical before and after the perturbation.
    The original Arrow schema is preserved so dtypes do not drift.
    """
    import numpy as np

    tbl = pq.read_table(source)
    schema = tbl.schema
    frame = tbl.to_pandas()
    if "kickoff_utc" in frame.columns:
        kickoff = pd.to_datetime(frame["kickoff_utc"], utc=True)
    elif "date_raw" in frame.columns:
        kickoff = pd.to_datetime(frame["date_raw"], utc=True)
    elif "date" in frame.columns:
        kickoff = pd.to_datetime(frame["date"], utc=True)
    else:
        kickoff = None
    if as_of_utc is not None and kickoff is not None:
        future = kickoff >= _to_utc_timestamp(as_of_utc)
    else:
        future = pd.Series(True, index=frame.index)
    if not bool(future.any()):
        return write_partition(dest, pa.Table.from_pandas(frame, schema=schema, preserve_index=False))

    rng = np.random.default_rng(seed)
    cols = list(target_columns) if target_columns is not None else [
        c for c in DEFAULT_TARGET_COLUMNS if c in frame.columns
    ]
    n_future = int(future.sum())
    for col in cols:
        if col not in frame.columns:
            continue
        if col == "status":
            frame.loc[future, col] = "PERTURBED"
            continue
        if col == "ht_score":
            frame.loc[future, col] = "9-9"
            continue
        series = pd.to_numeric(frame[col], errors="coerce")
        noise = 17 + rng.integers(0, 5, size=n_future)
        frame.loc[future, col] = (series.loc[future].fillna(0).astype("int64") + noise).astype("int64")
    for col in frame.columns:
        if is_vendor_unverified_column(col) and pd.api.types.is_numeric_dtype(frame[col]):
            frame.loc[future, col] = frame.loc[future, col].astype("float64") + 0.17
    table = pa.Table.from_pandas(frame, schema=schema, preserve_index=False, safe=False)
    return write_partition(dest, table)


__all__ = [
    "DEFAULT_METADATA_COLUMNS",
    "DEFAULT_TARGET_COLUMNS",
    "FEATURE_STORE_PARTITIONS",
    "TEMPORAL_STATUS_UNVERIFIED_CAVEAT",
    "VENUE_SPLITS",
    "PitQueryEngine",
    "PitQueryError",
    "PitQueryResult",
    "assert_legal_join_key",
    "discover_feature_store_dir",
    "is_vendor_unverified_column",
    "list_partition_paths",
    "load_target_columns",
    "perturb_partition_targets",
    "prune_partitions",
    "write_partition",
]
