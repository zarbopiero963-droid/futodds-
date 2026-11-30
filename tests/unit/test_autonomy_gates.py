"""FAST: production Parquet gate refuses until PR #16 handover is valid."""

from __future__ import annotations

from pathlib import Path

from futodds.autonomy.gates import assess_parquet_production, pr16_modules_present


def test_production_refused_without_pr16_or_authorization(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.delenv("FUTODDS_PARQUET_PRODUCTION_AUTHORIZED", raising=False)
    monkeypatch.delenv("FUTODDS_HANDOVER_RECORD", raising=False)
    monkeypatch.setenv("FUTODDS_PARQUET_MODE", "isolated")
    result = assess_parquet_production()
    assert result.allowed is False
    # On current main, PR #16 modules are absent.
    if not pr16_modules_present():
        assert "PR #16 is not present" in result.reason


def test_production_refused_even_when_mode_is_forced(monkeypatch) -> None:
    monkeypatch.setenv("FUTODDS_PARQUET_MODE", "production")
    monkeypatch.setenv("FUTODDS_PARQUET_PRODUCTION_AUTHORIZED", "1")
    monkeypatch.delenv("FUTODDS_HANDOVER_RECORD", raising=False)
    result = assess_parquet_production()
    assert result.allowed is False
    assert "refused" in result.reason.lower() or "not present" in result.reason.lower() or "handover" in result.reason.lower()


def test_isolated_is_default(monkeypatch) -> None:
    monkeypatch.delenv("FUTODDS_PARQUET_MODE", raising=False)
    result = assess_parquet_production()
    assert result.allowed is False
