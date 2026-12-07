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


def vendor_1x2_probability_triplets(values: np.ndarray) -> np.ndarray:
    """Convert a declared, consistent 1X2 scale without clipping bad inputs."""
    x = np.asarray(values, dtype=float)
    if x.ndim != 2 or x.shape[1] != 3 or x.shape[0] == 0:
        raise ValueError("Invalid vendor 1X2 triplet shape")
    if not np.all(np.isfinite(x)) or np.any(x < 0):
        raise ValueError("Invalid vendor 1X2 values")
    totals = x.sum(axis=1)
    # Both exports round each item; allow at most 0.1 percentage point
    # (plus floating-point tolerance). Refuse mixed or undocumented units.
    if np.all(x <= 1) and np.all(np.abs(totals - 1) <= 0.001000001):
        return x
    if np.all(x <= 100) and np.all(np.abs(totals - 100) <= 0.1000001):
        return x / 100
    raise ValueError("Inconsistent vendor 1X2 probability scale")


def load_market_rows(n: int = 4000) -> pd.DataFrame:
    """Chronological primary rows with complete 1X2, O/U 2.5 and BTTS odds (de-vigged
    proportionally per market) plus vendor probabilities and FT goals."""
    if not PREPARED.is_file():
        msg = f"fail-closed: mandatory real dataset absent: {PREPARED}"
        if _strict():
            pytest.fail(msg)
        pytest.skip(msg)
    odds = ["odds_ft_home", "odds_ft_draw", "odds_ft_away", "odds_over_25", "odds_under_25", "odds_btts_yes", "odds_btts_no"]
    cols = ["kickoff", "competition", "country", "home", "away", "home_goals", "away_goals", "prob_home_win", "prob_draw",
            "prob_away_win", "prob_over_25", "prob_btts_yes", "is_primary", "is_eval_eligible", *odds]
    df = pd.read_parquet(PREPARED, columns=cols)
    df = df[df["is_primary"] & df["is_eval_eligible"]].dropna(subset=["home_goals", "away_goals", "prob_over_25", *odds])
    df = df[(df[odds] > 1.0).all(axis=1)]
    df = df.sort_values("kickoff", kind="mergesort").tail(n).reset_index(drop=True)
    if len(df) < 1000:
        pytest.fail("fail-closed: fewer than 1000 usable real rows with full market odds")
    inv = 1.0 / df[odds].to_numpy()
    df["overround_1x2"] = inv[:, :3].sum(axis=1) - 1
    df[["mkt_h", "mkt_d", "mkt_a"]] = inv[:, :3] / inv[:, :3].sum(axis=1, keepdims=True)
    df["mkt_over"] = inv[:, 3] / inv[:, 3:5].sum(axis=1)
    df["mkt_btts"] = inv[:, 5] / inv[:, 5:7].sum(axis=1)
    df["y"] = np.select([df.home_goals > df.away_goals, df.home_goals == df.away_goals], [0, 1], 2)
    return df


def load_htft_rows(n: int = 8000) -> pd.DataFrame:
    """Chronological primary rows with FT + HT goals, corners, vendor goal averages and 1X2 odds."""
    if not PREPARED.is_file():
        msg = f"fail-closed: mandatory real dataset absent: {PREPARED}"
        if _strict():
            pytest.fail(msg)
        pytest.skip(msg)
    cols = ["kickoff", "competition", "home", "away", "home_goals", "away_goals", "ht_home_goals", "ht_away_goals",
            "corners_home", "corners_away", "vendor_home_gf_avg", "vendor_away_gf_avg", "odds_ft_home", "odds_ft_draw",
            "odds_ft_away", "is_primary", "is_eval_eligible"]
    df = pd.read_parquet(PREPARED, columns=cols)
    df = df[df["is_primary"] & df["is_eval_eligible"]].dropna(subset=cols[4:15])
    df = df[(df[["odds_ft_home", "odds_ft_draw", "odds_ft_away"]] > 1.0).all(axis=1)]
    df = df[(df.ht_home_goals <= df.home_goals) & (df.ht_away_goals <= df.away_goals)]
    df = df[(df.vendor_home_gf_avg > 0) & (df.vendor_away_gf_avg > 0)]
    df = df.sort_values("kickoff", kind="mergesort").tail(n).reset_index(drop=True)
    if len(df) < 2000:
        pytest.fail("fail-closed: fewer than 2000 usable real HT/FT rows")
    inv = 1.0 / df[["odds_ft_home", "odds_ft_draw", "odds_ft_away"]].to_numpy()
    df[["mkt_h", "mkt_d", "mkt_a"]] = inv / inv.sum(axis=1, keepdims=True)
    df["y"] = np.select([df.home_goals > df.away_goals, df.home_goals == df.away_goals], [0, 1], 2)
    df["y_ht"] = np.select([df.ht_home_goals > df.ht_away_goals, df.ht_home_goals == df.ht_away_goals], [0, 1], 2)
    return df
