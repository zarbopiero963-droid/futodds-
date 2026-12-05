"""Tiny synthetic daily Parquets for MASTER LOSSLESS gate tests."""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq


def _json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False)


def write_daily_parquet(
    path: Path,
    *,
    day: str,
    event_ids: list[int],
    rows_per_event: int = 3,
    hour: int = 15,
) -> Path:
    """Write a minimal Futodds-like daily snapshot file that can pass all 10 gates."""
    y, m, d = (int(p) for p in day.split("-"))
    base = datetime(y, m, d, hour, 10, 0)
    records = []
    seq = 0
    for ev_i, ev in enumerate(event_ids):
        for k in range(rows_per_event):
            seq += 1
            cap = base + timedelta(minutes=5 * k, hours=ev_i)
            tm = 18 + k
            records.append({
                "id": ev * 1000 + k + 1,
                "event_id": ev,
                "captured_at": cap,
                "calculated_at": cap,
                "moved_at": cap,
                "score_summary": "0-0",
                "home_id": 1,
                "away_id": 2,
                "home_name": "Home",
                "away_name": "Away",
                "league_id": 10,
                "league_name": "Serie A",
                "league_cc": "IT",
                "time": 1_000_000 + seq,
                "timer_tm": tm,
                "scores": _json({"ft": {"home": 0, "away": 0}}),
                "timer": _json({"md": 1, "ta": 0, "tm": tm, "ts": 0, "tt": "1H"}),
                "stats": _json({"on_target": [4, 1], "corners": [2, 0]}),
                "opta_data": _json({
                    "DATA": [{
                        "GROUPS": [{
                            "ITEMS": [{
                                "INCIDENT_NAME": "GOAL",
                                "VALUE_HOME": "0",
                                "VALUE_AWAY": "0",
                            }]
                        }]
                    }]
                }),
                "pressure_indices": _json({"home": {"pi1": 1.2}, "away": {"pi1": 0.4}}),
                "last5min_stats": _json({"home": {"shots": 1}, "away": {"shots": 0}}),
                "last10min_stats": _json({"home": {"shots": 2}, "away": {"shots": 0}}),
                "last15min_stats": _json({"home": {"shots": 3}, "away": {"shots": 1}}),
                "last20min_stats": _json({"home": {"shots": 4}, "away": {"shots": 1}}),
                "last_events": _json({"home": {"last": "shot"}, "away": {"last": "save"}}),
                "bf_odds": _json({
                    "markets": [{
                        "id": "1",
                        "name": "Match Odds",
                        "type": "MATCH_ODDS",
                        "status": "OPEN",
                        "total_matched": 10,
                        "runners": [{
                            "id": "h",
                            "name": "Home",
                            "status": "ACTIVE",
                            "total_matched": 5,
                            "last_price_traded": 1.9,
                            "odds": {
                                "back": [{"price": 1.9, "size": 10}],
                                "lay": [{"price": 2.0, "size": 12}],
                            },
                        }],
                    }]
                }),
            })
    table = pa.Table.from_pylist(
        records,
        schema=pa.schema([
            ("id", pa.int64()),
            ("event_id", pa.int64()),
            ("captured_at", pa.timestamp("us")),
            ("calculated_at", pa.timestamp("us")),
            ("moved_at", pa.timestamp("us")),
            ("score_summary", pa.string()),
            ("home_id", pa.int64()),
            ("away_id", pa.int64()),
            ("home_name", pa.string()),
            ("away_name", pa.string()),
            ("league_id", pa.int64()),
            ("league_name", pa.string()),
            ("league_cc", pa.string()),
            ("time", pa.int64()),
            ("timer_tm", pa.int64()),
            ("scores", pa.string()),
            ("timer", pa.string()),
            ("stats", pa.string()),
            ("opta_data", pa.string()),
            ("pressure_indices", pa.string()),
            ("last5min_stats", pa.string()),
            ("last10min_stats", pa.string()),
            ("last15min_stats", pa.string()),
            ("last20min_stats", pa.string()),
            ("last_events", pa.string()),
            ("bf_odds", pa.string()),
        ]),
    )
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(table, path, compression="zstd")
    return path
