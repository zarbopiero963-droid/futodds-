"""Anti-leakage tests: mutating any future match must not change past features."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
import pytest

from futodds.profiles.incremental import (
    WINDOWS,
    VENUE_SPLITS,
    compute_profiles_for_frame,
    prepare_match_frame,
)


def _synth(n: int = 16) -> pd.DataFrame:
    """A tiny chronological league with known results."""
    rows = []
    teams = ["A", "B", "C", "D"]
    # kickoffs every day starting 2025-01-01 15:00 UTC
    base = pd.Timestamp("2025-01-01T15:00:00Z")
    rng = np.random.default_rng(0)
    for i in range(n):
        home = teams[i % 4]
        away = teams[(i + 1 + (i // 4)) % 4]
        if home == away:
            away = teams[(i + 2) % 4]
        hg, ag = int(rng.integers(0, 4)), int(rng.integers(0, 4))
        ht_h, ht_a = min(hg, int(rng.integers(0, 3))), min(ag, int(rng.integers(0, 3)))
        rows.append(
            {
                "kickoff": base + pd.Timedelta(days=i, hours=i % 3),
                "home": home,
                "away": away,
                "country": "X",
                "competition": "Test League",
                "season": "2025",
                "status": "FT",
                "home_goals": hg,
                "away_goals": ag,
                "ht_home_goals": ht_h,
                "ht_away_goals": ht_a,
                "corners_home": int(rng.integers(0, 10)),
                "corners_away": int(rng.integers(0, 10)),
                "is_tbc": False,
                "source_member": "synth.csv",
                "source_row_num": i + 1,
            }
        )
    return pd.DataFrame(rows)


def _feature_map(team_df: pd.DataFrame, row_id: int) -> dict[tuple, float]:
    sub = team_df[team_df["row_id"] == row_id]
    out = {}
    for rec in sub.itertuples(index=False):
        for col in sub.columns:
            if col in {"row_id", "team", "team_role", "window", "venue_split"}:
                continue
            key = (rec.team_role, rec.window, rec.venue_split, col)
            val = getattr(rec, col)
            out[key] = float(val) if pd.notna(val) else float("nan")
    return out


def _same(a: dict, b: dict) -> None:
    assert a.keys() == b.keys()
    for k in a:
        va, vb = a[k], b[k]
        if math.isnan(va) and math.isnan(vb):
            continue
        assert va == vb, f"feature {k} changed: {va} vs {vb}"


def test_future_mutation_has_exact_zero_effect_on_past_match():
    df = _synth(16)
    _, team_a, league_a, _ = compute_profiles_for_frame(df)
    # Mutate the LAST match (strictly after match 5)
    df2 = df.copy()
    df2.loc[df2.index[-1], "home_goals"] = 9
    df2.loc[df2.index[-1], "away_goals"] = 8
    df2.loc[df2.index[-1], "ht_home_goals"] = 4
    df2.loc[df2.index[-1], "corners_home"] = 20
    _, team_b, league_b, _ = compute_profiles_for_frame(df2)

    # Target match m is index 5 (kickoff < last)
    mid = 5
    _same(_feature_map(team_a, mid), _feature_map(team_b, mid))
    # league profile for mid must also be identical
    la = league_a[league_a["row_id"] == mid].drop(columns=["row_id"])
    lb = league_b[league_b["row_id"] == mid].drop(columns=["row_id"])
    for c in la.columns:
        va, vb = la.iloc[0][c], lb.iloc[0][c]
        if c in {"competition", "country"}:
            assert va == vb
            continue
        if pd.isna(va) and pd.isna(vb):
            continue
        assert va == vb, f"league {c} changed: {va} vs {vb}"


def test_past_mutation_does_change_later_match():
    df = _synth(16)
    _, team_a, _, _ = compute_profiles_for_frame(df)
    df2 = df.copy()
    df2.loc[df2.index[0], "home_goals"] = 7
    df2.loc[df2.index[0], "away_goals"] = 0
    _, team_b, _, _ = compute_profiles_for_frame(df2)
    later = 10
    fa, fb = _feature_map(team_a, later), _feature_map(team_b, later)
    diffs = [k for k in fa if not (math.isnan(fa[k]) and math.isnan(fb[k])) and fa[k] != fb[k]]
    assert diffs, "mutating a past result must change later pre-match features"


def test_same_kickoff_group_does_not_see_each_other():
    base = pd.Timestamp("2025-03-01T16:00:00Z")
    rows = []
    # two matches at the exact same kickoff, then a later one
    specs = [
        ("A", "B", 2, 0, base),
        ("C", "D", 0, 3, base),
        ("A", "C", 1, 1, base + pd.Timedelta(days=1)),
    ]
    for i, (h, a, hg, ag, t) in enumerate(specs):
        rows.append(
            {
                "kickoff": t,
                "home": h,
                "away": a,
                "country": "X",
                "competition": "L",
                "season": "2025",
                "status": "FT",
                "home_goals": hg,
                "away_goals": ag,
                "ht_home_goals": 0,
                "ht_away_goals": 0,
                "corners_home": 4,
                "corners_away": 4,
                "is_tbc": False,
                "source_member": "s.csv",
                "source_row_num": i + 1,
            }
        )
    df = pd.DataFrame(rows)
    prepared, team_df, _, _ = compute_profiles_for_frame(df)
    # First two matches must have n=0 everywhere (no prior history)
    for rid in (0, 1):
        sub = team_df[(team_df["row_id"] == rid) & (team_df["window"] == "full_history") & (team_df["venue_split"] == "overall")]
        assert (sub["n"] == 0).all()
    # Third match: A has one prior game (vs B), C has one prior (vs D)
    sub = team_df[(team_df["row_id"] == 2) & (team_df["window"] == "full_history") & (team_df["venue_split"] == "overall")]
    home = sub[sub["team_role"] == "home"].iloc[0]
    away = sub[sub["team_role"] == "away"].iloc[0]
    assert home["n"] == 1
    assert away["n"] == 1
    assert home["gf_mean"] == 2  # A scored 2 at home vs B
    assert away["gf_mean"] == 0  # C scored 0 at home vs D, now playing away


def test_tbc_and_non_ft_excluded_from_history():
    base = pd.Timestamp("2025-04-01T12:00:00Z")
    rows = []
    configs = [
        ("A", "B", "FT", 1, 0, False),
        ("A", "C", "NS", 2, 2, False),  # unplayed, must not enter history
        ("TBC", "D", "FT", 5, 0, True),
        ("A", "D", "FT", 0, 0, False),
    ]
    for i, (h, a, st, hg, ag, tbc) in enumerate(configs):
        rows.append(
            {
                "kickoff": base + pd.Timedelta(days=i),
                "home": h,
                "away": a,
                "country": "X",
                "competition": "L",
                "season": "2025",
                "status": st,
                "home_goals": hg,
                "away_goals": ag,
                "ht_home_goals": 0,
                "ht_away_goals": 0,
                "corners_home": 3,
                "corners_away": 1,
                "is_tbc": tbc,
                "source_member": "s.csv",
                "source_row_num": i + 1,
            }
        )
    df = pd.DataFrame(rows)
    prepared, team_df, _, report = compute_profiles_for_frame(df)
    assert report["history_and_eval_eligible_primary_ft"] == 2  # first and last
    last = team_df[(team_df["row_id"] == 3) & (team_df["team_role"] == "home") & (team_df["window"] == "full_history") & (team_df["venue_split"] == "overall")].iloc[0]
    assert last["n"] == 1
    assert last["gf_mean"] == 1
