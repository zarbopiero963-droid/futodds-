"""Fail-closed behaviour of the PL-15 real-data helper (never pytest.skip)."""

from __future__ import annotations

import inspect
from pathlib import Path

import pytest

from futodds.science import batch2_data as conf


def test_fail_closed_when_strict_and_datasets_absent(monkeypatch, tmp_path):
    monkeypatch.setenv("FUTODDS_STRICT_DATA", "1")
    monkeypatch.delenv("FUTODDS_CERT_MODE", raising=False)
    monkeypatch.delenv("FUTODDS_PL9_OUTPUT", raising=False)
    monkeypatch.delenv("FUTODDS_PREPARED_MATCHES", raising=False)
    monkeypatch.setattr(conf, "MANDATORY_REAL_DATA_CANDIDATES", (tmp_path / "missing",))
    with pytest.raises(pytest.fail.Exception, match="fail-closed"):
        conf.require_real_data()


def test_fail_closed_under_cert_mode_full(monkeypatch, tmp_path):
    monkeypatch.delenv("FUTODDS_STRICT_DATA", raising=False)
    monkeypatch.setenv("FUTODDS_CERT_MODE", "FULL")
    monkeypatch.delenv("FUTODDS_PL9_OUTPUT", raising=False)
    monkeypatch.delenv("FUTODDS_PREPARED_MATCHES", raising=False)
    monkeypatch.setattr(conf, "MANDATORY_REAL_DATA_CANDIDATES", (tmp_path / "missing",))
    with pytest.raises(pytest.fail.Exception, match="fail-closed"):
        conf.require_real_data()


def test_helper_source_never_skips():
    src = inspect.getsource(conf)
    assert "pytest.skip(" not in src
    assert "pytest.skip (" not in src
    assert "pytest.fail" in src


def test_real_data_module_never_skips():
    path = Path(__file__).resolve().parents[1] / "real_data" / "test_batch2_real_data.py"
    src = path.read_text(encoding="utf-8")
    assert "pytest.skip(" not in src
    assert "pytest.skip (" not in src

def test_configured_real_data_is_explicit_and_never_uses_implicit_fallback(monkeypatch, tmp_path):
    old = tmp_path / "legacy.parquet"
    old.write_bytes(b"fixture")
    configured = tmp_path / "configured.parquet"
    monkeypatch.setattr(conf, "MANDATORY_REAL_DATA_CANDIDATES", (old,))
    monkeypatch.setenv("FUTODDS_STRICT_DATA", "1")
    monkeypatch.delenv("FUTODDS_PL9_OUTPUT", raising=False)
    monkeypatch.setenv("FUTODDS_PREPARED_MATCHES", str(configured))
    with pytest.raises(pytest.fail.Exception, match="configured.parquet"):
        conf.require_real_data()
    configured.write_bytes(b"fixture")
    assert conf.require_real_data() == configured
