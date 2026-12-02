"""Strictly leak-free incremental team and league PRE-MATCH profiles.

Zero-leakage rule
-----------------
For a match ``m`` with kickoff ``t_m``, every profile feature is computed
exclusively from finished matches whose kickoff is **strictly earlier**
than ``t_m`` (``kickoff < t_m``). Matches that share the same kickoff
timestamp never see each other's results. The current match's own
FT/HT scores, corners or any other post-kickoff statistic are never
used as inputs to that match's features.

Identifier namespaces: the match key used here is ``kickoff_utc|home|away`` (CSV). CSV ``id_betfair`` is never used as a join key and must not be equated with Parquet ``event_id`` or API ``fixture_id``.

History updates happen *after* the snapshot is taken, and only for
valid finished 90-minute FT matches (see ``is_history_eligible``).
"""

from __future__ import annotations

import json
import math
from collections import defaultdict, deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Mapping

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq


WINDOWS: tuple[str, ...] = ("3", "5", "10", "15", "20", "30", "season", "full_history")
WINDOW_INT: dict[str, int | None] = {
    "3": 3,
    "5": 5,
    "10": 10,
    "15": 15,
    "20": 20,
    "30": 30,
    "season": None,
    "full_history": None,
}
VENUE_SPLITS: tuple[str, ...] = ("home", "away", "overall")
PROFILE_METRICS: tuple[str, ...] = (
    "n",
    "gf_mean",
    "ga_mean",
    "win_rate",
    "draw_rate",
    "loss_rate",
    "o25_rate",
    "btts_rate",
    "ht_gf_mean",
    "ht_ga_mean",
    "corners_for_mean",
    "corners_against_mean",
    "cv_gf",
    "cv_ga",
    "cv_total",
    "shots_for_mean",  # always NaN: no match-level shots in CSV_MASTER
    "xg_for_mean",  # always NaN: no match-level xG in CSV_MASTER
)

# Keep a slightly longer deque than the largest rolling window.
_MAX_ROLL = 30
_EPS = 1e-15

FINISHED_HISTORY_STATUS = frozenset({"FT"})
# Official 90-minute results only. AET / FT_PEN / AWARDED are documented
# and excluded because the stored goal columns may include extra time.


def _cv(sum_x: float, sum_sq: float, n: int) -> float:
    if n < 2:
        return float("nan")
    mean = sum_x / n
    if abs(mean) < _EPS:
        return float("nan")
    var = (sum_sq - (sum_x * sum_x) / n) / (n - 1)
    if var < 0 and var > -1e-9:
        var = 0.0
    if var < 0:
        return float("nan")
    return math.sqrt(var) / abs(mean)


def _mean(total: float, n: int) -> float:
    if n <= 0:
        return float("nan")
    return total / n


def _rate(total: float, n: int) -> float:
    return _mean(total, n)


@dataclass
class _Accum:
    n: int = 0
    gf: float = 0.0
    ga: float = 0.0
    gf2: float = 0.0
    ga2: float = 0.0
    tot2: float = 0.0
    win: float = 0.0
    draw: float = 0.0
    loss: float = 0.0
    o25: float = 0.0
    btts: float = 0.0
    n_ht: int = 0
    ht_gf: float = 0.0
    ht_ga: float = 0.0
    n_corners: int = 0
    corners_for: float = 0.0
    corners_against: float = 0.0

    def add(self, rec: "_Rec") -> None:
        self.n += 1
        self.gf += rec.gf
        self.ga += rec.ga
        self.gf2 += rec.gf * rec.gf
        self.ga2 += rec.ga * rec.ga
        tot = rec.gf + rec.ga
        self.tot2 += tot * tot
        self.win += rec.win
        self.draw += rec.draw
        self.loss += rec.loss
        self.o25 += rec.o25
        self.btts += rec.btts
        if rec.ht_gf is not None:
            self.n_ht += 1
            self.ht_gf += rec.ht_gf
            self.ht_ga += rec.ht_ga  # type: ignore[operator]
        if rec.corners_for is not None:
            self.n_corners += 1
            self.corners_for += rec.corners_for
            self.corners_against += rec.corners_against  # type: ignore[operator]

    def as_metrics(self) -> dict[str, float]:
        n = self.n
        tot_sum = self.gf + self.ga
        return {
            "n": float(n),
            "gf_mean": _mean(self.gf, n),
            "ga_mean": _mean(self.ga, n),
            "win_rate": _rate(self.win, n),
            "draw_rate": _rate(self.draw, n),
            "loss_rate": _rate(self.loss, n),
            "o25_rate": _rate(self.o25, n),
            "btts_rate": _rate(self.btts, n),
            "ht_gf_mean": _mean(self.ht_gf, self.n_ht),
            "ht_ga_mean": _mean(self.ht_ga, self.n_ht),
            "corners_for_mean": _mean(self.corners_for, self.n_corners),
            "corners_against_mean": _mean(self.corners_against, self.n_corners),
            "cv_gf": _cv(self.gf, self.gf2, n),
            "cv_ga": _cv(self.ga, self.ga2, n),
            "cv_total": _cv(tot_sum, self.tot2, n),
            "shots_for_mean": float("nan"),
            "xg_for_mean": float("nan"),
        }


def _metrics_from_recs(recs: list["_Rec"]) -> dict[str, float]:
    acc = _Accum()
    for r in recs:
        acc.add(r)
    return acc.as_metrics()


def _empty_metrics() -> dict[str, float]:
    return {k: (0.0 if k == "n" else float("nan")) for k in PROFILE_METRICS}


@dataclass(slots=True)
class _Rec:
    gf: float
    ga: float
    win: float
    draw: float
    loss: float
    o25: float
    btts: float
    ht_gf: float | None
    ht_ga: float | None
    corners_for: float | None
    corners_against: float | None
    season: str
    is_home: bool


class TeamHistory:
    """Per-team history with O(1) full/season updates and O(window) snapshots."""

    __slots__ = ("home", "away", "overall", "season", "acc_home", "acc_away", "acc_overall", "acc_season")

    def __init__(self) -> None:
        self.home: deque[_Rec] = deque(maxlen=_MAX_ROLL)
        self.away: deque[_Rec] = deque(maxlen=_MAX_ROLL)
        self.overall: deque[_Rec] = deque(maxlen=_MAX_ROLL)
        self.season: dict[str, deque[_Rec]] = defaultdict(lambda: deque(maxlen=512))
        self.acc_home = _Accum()
        self.acc_away = _Accum()
        self.acc_overall = _Accum()
        self.acc_season: dict[str, _Accum] = defaultdict(_Accum)

    def snapshot(self, current_season: str) -> dict[str, dict[str, dict[str, float]]]:
        out: dict[str, dict[str, dict[str, float]]] = {}
        pools = {
            "home": (list(self.home), self.acc_home),
            "away": (list(self.away), self.acc_away),
            "overall": (list(self.overall), self.acc_overall),
        }
        for split, (rec_list, acc) in pools.items():
            split_out: dict[str, dict[str, float]] = {}
            for w_name, w_n in WINDOW_INT.items():
                if w_name == "full_history":
                    split_out[w_name] = acc.as_metrics() if acc.n else _empty_metrics()
                elif w_name == "season":
                    s_acc = self.acc_season.get(current_season)
                    split_out[w_name] = (
                        # Season split is overall-within-season; for home/away
                        # filter the season deque.
                        _metrics_from_recs([r for r in self.season.get(current_season, ()) if _split_ok(r, split)])
                        if current_season in self.season
                        else _empty_metrics()
                    )
                    if split == "overall" and s_acc is not None:
                        split_out[w_name] = s_acc.as_metrics() if s_acc.n else _empty_metrics()
                else:
                    assert w_n is not None
                    split_out[w_name] = _metrics_from_recs(rec_list[-w_n:]) if rec_list else _empty_metrics()
            out[split] = split_out
        return out

    def update(self, rec: _Rec) -> None:
        if rec.is_home:
            self.home.append(rec)
            self.acc_home.add(rec)
        else:
            self.away.append(rec)
            self.acc_away.add(rec)
        self.overall.append(rec)
        self.acc_overall.add(rec)
        self.season[rec.season].append(rec)
        self.acc_season[rec.season].add(rec)


def _split_ok(rec: _Rec, split: str) -> bool:
    if split == "overall":
        return True
    if split == "home":
        return rec.is_home
    return not rec.is_home


@dataclass
class LeagueHistory:
    overall: deque[_Rec] = field(default_factory=lambda: deque(maxlen=4000))
    acc: _Accum = field(default_factory=_Accum)
    # last totals for temporal stability
    totals: deque[float] = field(default_factory=lambda: deque(maxlen=60))

    def snapshot(self) -> dict[str, float]:
        n = self.acc.n
        gf = _mean(self.acc.gf, n)
        ga = _mean(self.acc.ga, n)
        tot = (gf + ga) if n else float("nan")
        # variance of per-match totals
        if n >= 2:
            # E[(gf+ga)^2] from tot2, mean total = (gf+ga sums)/n
            sum_tot = self.acc.gf + self.acc.ga
            var = (self.acc.tot2 - (sum_tot * sum_tot) / n) / (n - 1)
            var = max(var, 0.0)
        else:
            var = float("nan")
        overdisp = (var / tot) if (n >= 2 and math.isfinite(tot) and tot > _EPS) else float("nan")
        ht_n = self.acc.n_ht
        ht_tot_mean = _mean(self.acc.ht_gf + self.acc.ht_ga, ht_n)
        # HT over 0.5 rate is not stored directly; recompute from recent buffer if needed.
        ht_o05 = float("nan")
        if self.overall:
            ht_vals = [1.0 if (r.ht_gf is not None and (r.ht_gf + r.ht_ga) > 0) else (0.0 if r.ht_gf is not None else None) for r in self.overall]
            ht_obs = [v for v in ht_vals if v is not None]
            if ht_obs:
                # The deque is capped; use accumulator quality for rates and the
                # capped window only as a fallback. We also keep a dedicated counter.
                pass
        # Use a running HT O0.5 accumulator encoded in... we didn't store it.
        # Compute from the (possibly capped) deque AND accept that full-history
        # HT O0.5 uses the full deque if we also keep a dedicated counter.
        ht_o05 = self._ht_o05
        # temporal stability: CV of the last <=60 match totals
        stab = float("nan")
        if len(self.totals) >= 5:
            arr = np.fromiter(self.totals, dtype=float)
            mu = float(arr.mean())
            if abs(mu) > _EPS:
                stab = float(arr.std(ddof=1) / abs(mu))
        return {
            "n": float(n),
            "goals_mean": tot,
            "home_goals_mean": gf,
            "away_goals_mean": ga,
            "goals_variance": var,
            "overdispersion": overdisp,
            "home_advantage": (gf - ga) if n else float("nan"),
            "home_win_rate": _rate(self.acc.win, n),
            "draw_rate": _rate(self.acc.draw, n),
            "away_win_rate": _rate(self.acc.loss, n),  # from home team view, loss = away win
            "btts_rate": _rate(self.acc.btts, n),
            "o25_rate": _rate(self.acc.o25, n),
            "ht_o05_rate": ht_o05,
            "ht_goals_mean": ht_tot_mean,
            "temporal_stability_cv": stab,
            "sample_size": float(n),
        }

    def __post_init__(self) -> None:
        self._ht_o05_n = 0
        self._ht_o05_s = 0.0
        self._ht_o05 = float("nan")

    def update(self, rec: _Rec) -> None:
        self.overall.append(rec)
        self.acc.add(rec)
        self.totals.append(rec.gf + rec.ga)
        if rec.ht_gf is not None:
            self._ht_o05_n += 1
            self._ht_o05_s += 1.0 if (rec.ht_gf + rec.ht_ga) > 0 else 0.0  # type: ignore[operator]
            self._ht_o05 = self._ht_o05_s / self._ht_o05_n


def is_history_eligible(row: Mapping[str, Any]) -> bool:
    """Finished official 90-minute FT row usable as a historical observation."""
    if not bool(row.get("is_primary", True)):
        return False
    if bool(row.get("is_tbc", False)):
        return False
    if str(row.get("status", "")) != "FT":
        return False
    hg, ag = row.get("home_goals"), row.get("away_goals")
    if hg is None or ag is None or (isinstance(hg, float) and math.isnan(hg)) or (isinstance(ag, float) and math.isnan(ag)):
        return False
    if int(hg) < 0 or int(ag) < 0:
        return False
    return True


def is_eval_eligible(row: Mapping[str, Any]) -> bool:
    """Same as history eligibility: a valid finished 90-minute FT primary row."""
    return is_history_eligible(row)


def prepare_match_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Sort, flag TBC / primary duplicates, and add eligibility columns.

    The input is not mutated. Kickoff ties are ordered by home, away,
    source_member, source_row_num, but a match only uses history with
    ``kickoff < t_m`` so the tie-break never leaks same-kickoff results.
    """
    out = df.copy()
    out["kickoff"] = pd.to_datetime(out["kickoff"], utc=True)
    out["is_tbc"] = out["is_tbc"].fillna(False).astype(bool)
    out["home_key"] = out["home"].astype(str)
    out["away_key"] = out["away"].astype(str)
    out["match_key"] = (
        out["kickoff"].astype("int64").astype(str)
        + "|"
        + out["home_key"]
        + "|"
        + out["away_key"]
    )
    out = out.sort_values(
        ["kickoff", "home_key", "away_key", "source_member", "source_row_num"],
        kind="mergesort",
    ).reset_index(drop=True)
    out["row_id"] = np.arange(len(out), dtype=np.int64)
    # Primary = first row of each match_key after the sort.
    out["is_primary"] = ~out["match_key"].duplicated(keep="first")
    out["is_duplicate_row"] = ~out["is_primary"]
    out["is_history_eligible"] = [
        is_history_eligible(rec) for rec in out.to_dict("records")
    ]
    out["is_eval_eligible"] = out["is_history_eligible"]
    return out


def filter_report_from_frame(df: pd.DataFrame) -> dict[str, Any]:
    """Document exact row filtering applied to the 272,119 CSV rows."""
    status_counts = df["status"].value_counts(dropna=False).to_dict()
    status_counts = {str(k): int(v) for k, v in status_counts.items()}
    n = int(len(df))
    n_tbc = int(df["is_tbc"].sum())
    n_dup = int((~df["is_primary"]).sum())
    n_dup_keys = int(df.loc[~df["is_primary"], "match_key"].nunique())
    n_hist = int(df["is_history_eligible"].sum())
    n_ft = int((df["status"] == "FT").sum())
    n_ft_goals = int(((df["status"] == "FT") & df["home_goals"].notna() & df["away_goals"].notna()).sum())
    n_aet = int((df["status"] == "AET").sum())
    n_pen = int((df["status"] == "FT_PEN").sum())
    n_awarded = int((df["status"] == "AWARDED").sum())
    return {
        "schema": "FUTODDS_PROFILE_FILTER_REPORT/v1",
        "timezone": "Europe/Rome (CET, UTC+1) for reporting; kickoff timestamps stored in UTC",
        "total_rows": n,
        "unique_match_keys_kickoff_home_away": int(df["match_key"].nunique()),
        "duplicate_extra_rows_excluded_from_history_and_eval": n_dup,
        "duplicate_match_keys": n_dup_keys,
        "tbc_rows": n_tbc,
        "tbc_rows_excluded_from_history_and_eval": n_tbc,
        "status_counts": status_counts,
        "finished_ft_rows": n_ft,
        "finished_ft_with_integer_goals": n_ft_goals,
        "history_and_eval_eligible_primary_ft": n_hist,
        "excluded_aet_from_history_and_eval": n_aet,
        "excluded_ft_pen_from_history_and_eval": n_pen,
        "excluded_awarded_from_history_and_eval": n_awarded,
        "notes": [
            "History and evaluation use only status==FT primary rows with non-negative integer goals and non-TBC team names.",
            "AET, FT_PEN and AWARDED are excluded because stored goals may include extra time or official awards, which would distort 90-minute markets.",
            "NS, POSTPONED, CANCELLED, HT, LIVE and other incomplete statuses are excluded from history updates and from target evaluation.",
            "Duplicate (kickoff, home, away) rows (same score, different odds) are retained in the lossless compact extract; only the first row after a stable sort is used for history and evaluation.",
            "Match-level shots and xG are not present in CSV_MASTER result columns; profile shot/xG means are therefore NaN (documented, not imputed).",
            "Zero-leakage rule: features for match m use only kickoff < t_m.",
        ],
    }


def _make_rec(row: Mapping[str, Any], *, for_home: bool) -> _Rec:
    hg = int(row["home_goals"])
    ag = int(row["away_goals"])
    if for_home:
        gf, ga = hg, ag
        ht_gf = None if pd.isna(row.get("ht_home_goals")) else int(row["ht_home_goals"])
        ht_ga = None if pd.isna(row.get("ht_away_goals")) else int(row["ht_away_goals"])
        cf = None if pd.isna(row.get("corners_home")) else int(row["corners_home"])
        ca = None if pd.isna(row.get("corners_away")) else int(row["corners_away"])
        is_home = True
    else:
        gf, ga = ag, hg
        ht_gf = None if pd.isna(row.get("ht_away_goals")) else int(row["ht_away_goals"])
        ht_ga = None if pd.isna(row.get("ht_home_goals")) else int(row["ht_home_goals"])
        cf = None if pd.isna(row.get("corners_away")) else int(row["corners_away"])
        ca = None if pd.isna(row.get("corners_home")) else int(row["corners_home"])
        is_home = False
    if (ht_gf is None) != (ht_ga is None):
        ht_gf = ht_ga = None
    win = 1.0 if gf > ga else 0.0
    draw = 1.0 if gf == ga else 0.0
    loss = 1.0 if gf < ga else 0.0
    return _Rec(
        gf=float(gf),
        ga=float(ga),
        win=win,
        draw=draw,
        loss=loss,
        o25=1.0 if (hg + ag) > 2 else 0.0,
        btts=1.0 if (hg > 0 and ag > 0) else 0.0,
        ht_gf=None if ht_gf is None else float(ht_gf),
        ht_ga=None if ht_ga is None else float(ht_ga),
        corners_for=None if cf is None else float(cf),
        corners_against=None if ca is None else float(ca),
        season=str(row.get("season") or ""),
        is_home=is_home,
    )


def compute_profiles_for_frame(
    df: pd.DataFrame,
    *,
    already_prepared: bool = False,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Return (prepared_matches, team_profiles_long, league_profiles, filter_report).

    ``team_profiles_long`` has one row per (row_id, team_role, window, venue_split).
    ``league_profiles`` has one row per match ``row_id``.
    """
    prepared = df if already_prepared else prepare_match_frame(df)
    report = filter_report_from_frame(prepared)

    teams: dict[str, TeamHistory] = defaultdict(TeamHistory)
    leagues: dict[str, LeagueHistory] = defaultdict(LeagueHistory)

    team_records: list[dict[str, Any]] = []
    league_records: list[dict[str, Any]] = []

    # Iterate in kickoff order (already sorted). Same-kickoff matches must
    # all snapshot *before* any of them is written to history. We therefore
    # process in kickoff groups.
    kickoffs = prepared["kickoff"].to_numpy()
    records = prepared.to_dict("records")
    n = len(records)
    i = 0
    while i < n:
        j = i + 1
        while j < n and kickoffs[j] == kickoffs[i]:
            j += 1
        # Snapshot every match in the group first.
        snapshots: list[tuple[dict[str, Any], dict, dict, dict]] = []
        for k in range(i, j):
            row = records[k]
            home, away = str(row["home_key"]), str(row["away_key"])
            season = str(row.get("season") or "")
            comp = str(row.get("competition") or "")
            home_snap = teams[home].snapshot(season)
            away_snap = teams[away].snapshot(season)
            league_snap = leagues[comp].snapshot()
            snapshots.append((row, home_snap, away_snap, league_snap))
        # Emit rows
        for row, home_snap, away_snap, league_snap in snapshots:
            rid = int(row["row_id"])
            for role, snap, team_name in (
                ("home", home_snap, str(row["home_key"])),
                ("away", away_snap, str(row["away_key"])),
            ):
                for split in VENUE_SPLITS:
                    for window in WINDOWS:
                        metrics = snap[split][window]
                        rec = {
                            "row_id": rid,
                            "team": team_name,
                            "team_role": role,
                            "window": window,
                            "venue_split": split,
                        }
                        rec.update(metrics)
                        team_records.append(rec)
            lrec = {
                "row_id": rid,
                "competition": str(row.get("competition") or ""),
                "country": str(row.get("country") or ""),
            }
            lrec.update(league_snap)
            league_records.append(lrec)
        # Then update history for eligible matches in the group (order inside
        # the group does not matter: they share the same kickoff and will
        # only become visible to later kickoffs).
        for k in range(i, j):
            row = records[k]
            if not row["is_history_eligible"]:
                continue
            home, away = str(row["home_key"]), str(row["away_key"])
            teams[home].update(_make_rec(row, for_home=True))
            teams[away].update(_make_rec(row, for_home=False))
            leagues[str(row.get("competition") or "")].update(_make_rec(row, for_home=True))
        i = j

    team_df = pd.DataFrame.from_records(team_records)
    league_df = pd.DataFrame.from_records(league_records)
    return prepared, team_df, league_df, report


def _write_parquet(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    table = pa.Table.from_pandas(df, preserve_index=False)
    pq.write_table(table, path, compression="zstd", compression_level=6)


def _team_profile_schema() -> pa.Schema:
    fields = [
        pa.field("row_id", pa.int64()),
        pa.field("team", pa.string()),
        pa.field("team_role", pa.string()),
        pa.field("window", pa.string()),
        pa.field("venue_split", pa.string()),
    ]
    for m in PROFILE_METRICS:
        fields.append(pa.field(m, pa.float32()))
    return pa.schema(fields)


def _league_profile_schema() -> pa.Schema:
    return pa.schema(
        [
            pa.field("row_id", pa.int64()),
            pa.field("competition", pa.string()),
            pa.field("country", pa.string()),
            pa.field("n", pa.float32()),
            pa.field("goals_mean", pa.float32()),
            pa.field("home_goals_mean", pa.float32()),
            pa.field("away_goals_mean", pa.float32()),
            pa.field("goals_variance", pa.float32()),
            pa.field("overdispersion", pa.float32()),
            pa.field("home_advantage", pa.float32()),
            pa.field("home_win_rate", pa.float32()),
            pa.field("draw_rate", pa.float32()),
            pa.field("away_win_rate", pa.float32()),
            pa.field("btts_rate", pa.float32()),
            pa.field("o25_rate", pa.float32()),
            pa.field("ht_o05_rate", pa.float32()),
            pa.field("ht_goals_mean", pa.float32()),
            pa.field("temporal_stability_cv", pa.float32()),
            pa.field("sample_size", pa.float32()),
        ]
    )


def _flush_team_batch(buffer: dict[str, list], writer: pq.ParquetWriter) -> int:
    n = len(buffer["row_id"])
    if n == 0:
        return 0
    arrays = []
    schema = _team_profile_schema()
    for field in schema:
        if field.name in {"row_id"}:
            arrays.append(pa.array(buffer[field.name], type=field.type))
        elif field.type == pa.string():
            arrays.append(pa.array(buffer[field.name], type=pa.string()))
        else:
            arrays.append(pa.array(np.asarray(buffer[field.name], dtype=np.float32), type=pa.float32()))
        buffer[field.name].clear()
    writer.write_table(pa.Table.from_arrays(arrays, schema=schema))
    return n


def build_prematch_profiles(
    compact_parquet: str | Path,
    output_dir: str | Path,
    *,
    batch_matches: int = 2000,
    write_matches_prepared: bool = True,
) -> dict[str, Any]:
    """Load the compact extract, build leak-free profiles, stream-write ZSTD parquets."""
    compact_parquet = Path(compact_parquet)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    profile_columns = [
        "kickoff", "home", "away", "status", "is_tbc", "source_member",
        "source_row_num", "home_goals", "away_goals", "ht_home_goals",
        "ht_away_goals", "corners_home", "corners_away", "competition",
        "country", "season",
    ]
    df = pd.read_parquet(compact_parquet, columns=profile_columns)
    prepared = prepare_match_frame(df)
    report = filter_report_from_frame(prepared)

    matches_path = output_dir / "matches_prepared.parquet"
    team_path = output_dir / "team_profiles_prematch.parquet"
    league_path = output_dir / "league_profiles_prematch.parquet"
    report_path = output_dir / "profile_filter_report.json"
    if write_matches_prepared:
        _write_parquet(prepared, matches_path)

    teams: dict[str, TeamHistory] = defaultdict(TeamHistory)
    leagues: dict[str, LeagueHistory] = defaultdict(LeagueHistory)

    team_schema = _team_profile_schema()
    league_schema = _league_profile_schema()
    team_writer = pq.ParquetWriter(team_path, team_schema, compression="zstd", compression_level=6)
    league_writer = pq.ParquetWriter(league_path, league_schema, compression="zstd", compression_level=6)

    team_buf: dict[str, list] = {f.name: [] for f in team_schema}
    league_rows: list[dict[str, Any]] = []
    team_rows = 0
    league_rows_n = 0

    kickoffs = prepared["kickoff"].to_numpy()
    records = prepared.to_dict("records")
    n = len(records)
    i = 0
    matches_in_buf = 0
    try:
        while i < n:
            j = i + 1
            while j < n and kickoffs[j] == kickoffs[i]:
                j += 1
            snapshots: list[tuple[dict[str, Any], dict, dict, dict]] = []
            for k in range(i, j):
                row = records[k]
                home, away = str(row["home_key"]), str(row["away_key"])
                season = str(row.get("season") or "")
                comp = str(row.get("competition") or "")
                snapshots.append((row, teams[home].snapshot(season), teams[away].snapshot(season), leagues[comp].snapshot()))
            for row, home_snap, away_snap, league_snap in snapshots:
                rid = int(row["row_id"])
                for role, snap, team_name in (
                    ("home", home_snap, str(row["home_key"])),
                    ("away", away_snap, str(row["away_key"])),
                ):
                    for split in VENUE_SPLITS:
                        for window in WINDOWS:
                            metrics = snap[split][window]
                            team_buf["row_id"].append(rid)
                            team_buf["team"].append(team_name)
                            team_buf["team_role"].append(role)
                            team_buf["window"].append(window)
                            team_buf["venue_split"].append(split)
                            for m in PROFILE_METRICS:
                                team_buf[m].append(metrics[m])
                lrec = {
                    "row_id": rid,
                    "competition": str(row.get("competition") or ""),
                    "country": str(row.get("country") or ""),
                }
                lrec.update(league_snap)
                league_rows.append(lrec)
                league_rows_n += 1
                matches_in_buf += 1
            for k in range(i, j):
                row = records[k]
                if not row["is_history_eligible"]:
                    continue
                teams[row["home_key"]].update(_make_rec(row, for_home=True))
                teams[row["away_key"]].update(_make_rec(row, for_home=False))
                leagues[str(row.get("competition") or "")].update(_make_rec(row, for_home=True))
            if matches_in_buf >= batch_matches:
                team_rows += _flush_team_batch(team_buf, team_writer)
                matches_in_buf = 0
            i = j
        team_rows += _flush_team_batch(team_buf, team_writer)
        if league_rows:
            league_df = pd.DataFrame.from_records(league_rows)
            # cast floats
            for c in league_df.columns:
                if c not in {"row_id", "competition", "country"}:
                    league_df[c] = league_df[c].astype(np.float32)
            league_writer.write_table(pa.Table.from_pandas(league_df, schema=league_schema, preserve_index=False))
    finally:
        team_writer.close()
        league_writer.close()

    report["artifacts"] = {
        "matches_prepared": str(matches_path) if write_matches_prepared else None,
        "team_profiles_prematch": str(team_path),
        "league_profiles_prematch": str(league_path),
        "team_rows": int(team_rows),
        "league_rows": int(league_rows_n),
        "team_bytes": int(team_path.stat().st_size),
        "league_bytes": int(league_path.stat().st_size),
        "expected_team_rows": int(n * 2 * len(WINDOWS) * len(VENUE_SPLITS)),
    }
    report_path.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    return report
