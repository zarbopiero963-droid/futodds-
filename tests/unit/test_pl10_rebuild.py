from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

from futodds.benchmark.pl10_rebuild import PL10RebuildError, rebuild_pl10


def _part(path: Path, kickoff: str, member: str) -> None:
    frame = pd.DataFrame(
        {
            "kickoff": [kickoff],
            "home": ["A"],
            "away": ["B"],
            "status": ["FT"],
            "is_tbc": [False],
            "source_member": [member],
            "source_row_num": [1],
            "home_goals": [1],
            "away_goals": [0],
            "ht_home_goals": [1],
            "ht_away_goals": [0],
            "corners_home": [2],
            "corners_away": [1],
            "competition": ["League"],
            "country": ["IT"],
            "season": ["2026"],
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
    assert len(pd.read_parquet(output / "matches_compact.parquet")) == 2
    manifest = json.loads((output / "pl10_rebuild_manifest.json").read_text())
    assert manifest["writes_official_master"] is False
    with pytest.raises(PL10RebuildError, match="refusing to overwrite"):
        rebuild_pl10(source, output, apply=True, expected_parts=2, expected_rows=2)


def test_missing_column_fails_closed(tmp_path: Path):
    source = tmp_path / "feature"
    source.mkdir()
    pd.DataFrame({"kickoff": ["2026-01-01T10:00:00Z"]}).to_parquet(
        source / "feature_store_2026-01_part000.parquet", index=False
    )
    with pytest.raises(PL10RebuildError, match="missing columns"):
        rebuild_pl10(source, tmp_path / "out", expected_parts=1, expected_rows=1)
