from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

from futodds.benchmark.pl10_rebuild import PL10RebuildError, rebuild_pl10


def _part(path: Path, kickoff: str, member: str) -> None:
    frame = pd.DataFrame(
        {
            "date_raw": [kickoff],
            "home": ["A"],
            "away": ["B"],
            "status": ["FT"],
            "source_member": [member],
            "source_row_num": [1],
            "home_goals": [1],
            "away_goals": [0],
            "ht_score": ["1-0"],
            "corners_home": [2],
            "corners_away": [1],
            "competition": ["League"],
            "country": ["IT"],
            "season": ["2026"],
            "odds_over_2.5": [1.9],
            "odds_under_2.5": [1.9],
            "prob_over_2.5": [0.5],
            "prob_under_2.5": [0.5],
            "prob_over_0.5_ht": [0.7],
            "home_games_used": [10],
            "away_games_used": [11],
            "home_goals_scored_ft_avg": [1.4],
            "away_goals_scored_ft_avg": [1.2],
        }
    )
    frame.to_parquet(path, index=False)


def test_dry_run_is_read_only_and_deterministic(tmp_path: Path):
    source = tmp_path / "feature"
    source.mkdir()
    _part(source / "feature_store_2026-01_part000.parquet", "2026-01-01T10:00:00Z", "a.csv")
    _part(source / "feature_store_2026-02_part000.parquet", "2026-02-01T10:00:00Z", "b.csv")
    output = tmp_path / "pl10"
    first = rebuild_pl10(source, output, expected_parts=2, expected_rows=2)
    second = rebuild_pl10(source, output, expected_parts=2, expected_rows=2)
    assert first == second
    assert first["mode"] == "DRY_RUN"
    assert not output.exists()


def test_apply_builds_all_core_products_and_refuses_overwrite(tmp_path: Path):
    source = tmp_path / "feature"
    source.mkdir()
    _part(source / "feature_store_2026-01_part000.parquet", "2026-01-01T10:00:00Z", "a.csv")
    _part(source / "feature_store_2026-02_part000.parquet", "2026-02-01T10:00:00Z", "b.csv")
    output = tmp_path / "pl10"
    result = rebuild_pl10(source, output, apply=True, expected_parts=2, expected_rows=2)
    assert result["mode"] == "APPLY"
    for name in (
        "matches_compact.parquet",
        "matches_prepared.parquet",
        "team_profiles_prematch.parquet",
        "league_profiles_prematch.parquet",
        "profile_filter_report.json",
        "pl10_rebuild_manifest.json",
    ):
        assert (output / name).is_file()
    compact = pd.read_parquet(output / "matches_compact.parquet")
    assert len(compact) == 2
    assert str(compact["kickoff"].dt.tz) == "UTC"
    assert compact["ht_home_goals"].tolist() == [1, 1]
    assert compact["ht_away_goals"].tolist() == [0, 0]
    assert compact["is_tbc"].tolist() == [False, False]
    assert compact["vendor_home_gf_avg"].tolist() == [1.4, 1.4]
    assert compact["odds_over_25"].tolist() == [1.9, 1.9]
    manifest = json.loads((output / "pl10_rebuild_manifest.json").read_text())
    assert manifest["writes_official_master"] is False
    with pytest.raises(PL10RebuildError, match="refusing to overwrite"):
        rebuild_pl10(source, output, apply=True, expected_parts=2, expected_rows=2)


def test_missing_column_fails_closed(tmp_path: Path):
    source = tmp_path / "feature"
    source.mkdir()
    pd.DataFrame({"date_raw": ["2026-01-01T10:00:00Z"]}).to_parquet(
        source / "feature_store_2026-01_part000.parquet", index=False
    )
    with pytest.raises(PL10RebuildError, match="missing columns"):
        rebuild_pl10(source, tmp_path / "out", expected_parts=1, expected_rows=1)
