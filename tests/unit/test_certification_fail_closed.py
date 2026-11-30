"""FULL / REAL_DATA certification must fail closed, never pytest.skip."""

from __future__ import annotations

from pathlib import Path

import pytest

from futodds.benchmark.certification import (
    CertificationError,
    MANDATORY_DATASETS,
    is_strict_mode,
    require_all_mandatory,
    require_dataset,
)


def test_strict_modes_recognized():
    assert is_strict_mode("FULL")
    assert is_strict_mode("REAL_DATA")
    assert is_strict_mode("STRICT")
    assert not is_strict_mode("UNIT")


def test_missing_dataset_in_full_mode_calls_pytest_fail(tmp_path: Path):
    with pytest.raises(pytest.fail.Exception, match="fail-closed"):
        require_dataset("matches_prepared", mode="FULL", outputs_dir=tmp_path)
    with pytest.raises(pytest.fail.Exception, match="fail-closed"):
        require_all_mandatory(mode="REAL_DATA", outputs_dir=tmp_path)


def test_missing_dataset_in_unit_mode_raises_not_skips(tmp_path: Path):
    with pytest.raises(CertificationError, match="missing"):
        require_dataset("team_profiles_prematch", mode="UNIT", outputs_dir=tmp_path)


def test_certification_helper_source_never_skips():
    import inspect
    from futodds.benchmark import certification as mod

    src = inspect.getsource(mod)
    assert "pytest.skip(" not in src
    assert "pytest.skip (" not in src
    assert "pytest.fail" in src
    assert "MANDATORY" in src
    assert set(MANDATORY_DATASETS)  # non-empty contract


def test_present_dataset_is_returned(tmp_path: Path):
    p = tmp_path / "matches_prepared.parquet"
    p.write_bytes(b"PK\x00\x00not-a-real-parquet-but-nonempty")
    got = require_dataset("matches_prepared", mode="FULL", outputs_dir=tmp_path)
    assert got == p


def test_strict_data_env_fail_closes_when_mode_omitted(tmp_path, monkeypatch):
    monkeypatch.setenv("FUTODDS_STRICT_DATA", "1")
    monkeypatch.delenv("FUTODDS_CERT_MODE", raising=False)
    with pytest.raises(pytest.fail.Exception, match="fail-closed"):
        require_dataset("matches_prepared", outputs_dir=tmp_path)
    # Explicit UNIT still raises CertificationError (unit-test helper path).
    with pytest.raises(CertificationError, match="missing"):
        require_dataset("matches_prepared", mode="UNIT", outputs_dir=tmp_path)
