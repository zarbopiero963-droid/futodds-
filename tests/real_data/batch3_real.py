"""Fail-closed loader of the prepared historical CSV matches for Batch 3 REAL_DATA tests."""

from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

PREPARED = Path(os.environ.get("FUTODDS_PREPARED_MATCHES", "/workspace/futodds/science_bench/outputs/matches_prepared.parquet"))


def _strict() -> bool:
    return os.environ.get("FUTODDS_STRICT_DATA") == "1" or os.environ.get("FUTODDS_CERT_MODE", "").upper() in {"FULL", "REAL_DATA", "STRICT"}


def load_1x2_rows(n: int = 6000) -> pd.DataFrame:
    """Chronologically ordered primary FT rows with full 1X2 odds and vendor averages."""
    if not PREPARED.is_file():
        msg = f"fail-closed: mandatory real dataset absent: {PREPARED}"
        if _strict():
            pytest.fail(msg)
        pytest.skip(msg)
    cols = ["kickoff", "competition", "country", "home_goals", "away_goals", "odds_ft_home", "odds_ft_draw", "odds_ft_away",
            "vendor_home_gf_avg", "vendor_away_gf_avg", "prob_home_win", "prob_draw", "prob_away_win", "is_primary", "is_eval_eligible"]
    df = pd.read_parquet(PREPARED, columns=cols)
    df = df[df["is_primary"] & df["is_eval_eligible"]].dropna(subset=cols[3:14])
    df = df[(df[["odds_ft_home", "odds_ft_draw", "odds_ft_away"]] > 1.0).all(axis=1)]
    df = df.sort_values("kickoff", kind="mergesort").tail(n).reset_index(drop=True)
    if len(df) < 1000:
        pytest.fail("fail-closed: fewer than 1000 usable real rows")
    inv = 1.0 / df[["odds_ft_home", "odds_ft_draw", "odds_ft_away"]].to_numpy()
    df[["mkt_h", "mkt_d", "mkt_a"]] = inv / inv.sum(axis=1, keepdims=True)
    v = df[["prob_home_win", "prob_draw", "prob_away_win"]].to_numpy()
    df[["ven_h", "ven_d", "ven_a"]] = v / v.sum(axis=1, keepdims=True)
    df["y"] = np.select([df.home_goals > df.away_goals, df.home_goals == df.away_goals], [0, 1], 2)
    return df
