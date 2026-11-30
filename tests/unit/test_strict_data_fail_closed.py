"""FAST: certification mode fails closed when mandatory datasets are missing."""
from __future__ import annotations

import os
from pathlib import Path

import pytest

from futodds.warehouse.counts import pl9_output_dir, require_pl9_output


def test_missing_output_skips_without_strict(monkeypatch, tmp_path):
    monkeypatch.delenv("FUTODDS_STRICT_DATA", raising=False)
    monkeypatch.delenv("FUTODDS_CERT_MODE", raising=False)
    monkeypatch.setenv("FUTODDS_PL9_OUTPUT", str(tmp_path / "absent"))
    assert pl9_output_dir() is None
    with pytest.raises(pytest.skip.Exception):
        require_pl9_output()


def test_missing_output_fails_when_strict(monkeypatch, tmp_path):
    monkeypatch.setenv("FUTODDS_STRICT_DATA", "1")
    monkeypatch.setenv("FUTODDS_PL9_OUTPUT", str(tmp_path / "absent"))
    with pytest.raises(pytest.fail.Exception, match="fail closed"):
        require_pl9_output()


def test_present_markers_are_detected(tmp_path, monkeypatch):
    ddir = tmp_path / "dictionary"
    adir = tmp_path / "anomalies"
    ddir.mkdir()
    adir.mkdir()
    (ddir / "universal_field_dictionary.parquet").write_bytes(b"x")
    (adir / "csv_anomaly_reconciliation.parquet").write_bytes(b"x")
    monkeypatch.setenv("FUTODDS_PL9_OUTPUT", str(tmp_path))
    monkeypatch.delenv("FUTODDS_STRICT_DATA", raising=False)
    assert pl9_output_dir() == Path(tmp_path)
    assert require_pl9_output() == Path(tmp_path)


def test_missing_output_fails_when_cert_mode_full(monkeypatch, tmp_path):
    monkeypatch.delenv("FUTODDS_STRICT_DATA", raising=False)
    monkeypatch.setenv("FUTODDS_CERT_MODE", "FULL")
    monkeypatch.setenv("FUTODDS_PL9_OUTPUT", str(tmp_path / "absent"))
    with pytest.raises(pytest.fail.Exception, match="fail closed"):
        require_pl9_output()
