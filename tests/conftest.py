"""Shared pytest hooks for FUTODDS test tiers.

FAST stays self-contained on synthetic data.

Certification mode (FUTODDS_STRICT_DATA=1, set by `make test-real-data`
and `make test-full`) is fail-closed: missing mandatory real datasets
cause pytest.fail, not a skip that would let the run exit 0.
"""
from __future__ import annotations

import os

import pytest

STRICT_ENV = "FUTODDS_STRICT_DATA"

_skipped_real_data: list[str] = []


def strict_data_enabled() -> bool:
    return os.environ.get(STRICT_ENV, "") == "1"


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if call.when in {"setup", "call"} and getattr(rep, "skipped", False) and "real_data" in item.keywords:
        _skipped_real_data.append(item.nodeid)


def pytest_sessionfinish(session, exitstatus):
    if not strict_data_enabled():
        return
    if _skipped_real_data and exitstatus == 0:
        session.exitstatus = 1
        reporter = session.config.pluginmanager.get_plugin("terminalreporter")
        if reporter is not None:
            reporter.write_line(
                "FUTODDS_STRICT_DATA=1: certification run cannot exit 0 with skipped real_data tests: "
                + ", ".join(_skipped_real_data),
                red=True,
            )


# ---------------------------------------------------------------------------
# Orchestrator fixtures (PL-14 / t432u). Synthetic data only; FAST-safe.
# ---------------------------------------------------------------------------
import zipfile
from pathlib import Path as _Path

import pyarrow as pa
import pyarrow.parquet as pq


def seed_mirror(mirror: _Path) -> _Path:
    """Create a tiny, lossless-auditable Drive mirror for orchestrator tests."""
    mirror.mkdir(parents=True, exist_ok=True)
    csv = (
        "kickoff_utc,home,away,country,competition,status,home_goals,away_goals,is_tbc,id_betfair\n"
        "2025-06-01T13:00:00+00:00,Alpha,Beta,Testland,Test League,FT,2,1,0,1001\n"
        "2025-06-01T15:00:00+00:00,Gamma,Delta,Testland,Test League,FT,0,0,0,1002\n"
        "2025-06-01T15:30:00+00:00,Alpha,Gamma,Otherland,Test League,FT,1,0,0,1003\n"
    ).encode("utf-8")
    archive = mirror / "sample_2025-06.zip"
    with zipfile.ZipFile(archive, "w") as zf:
        zf.writestr("sample.csv", csv)

    table = pa.table(
        {
            "event_id": pa.array([9568409, 9568410], type=pa.int64()),
            "kickoff_utc": pa.array(
                ["2025-09-26T00:30:00+00:00", "2025-09-26T19:00:00+00:00"]
            ),
            "home": pa.array(["Atletico GO", "Home FC"]),
            "away": pa.array(["America MG", "Away FC"]),
            "country": pa.array(["Brazil", "Testland"]),
            "competition": pa.array(["Serie B", "Test League"]),
        }
    )
    pq.write_table(table, mirror / "2025-09-26.parquet", compression="zstd")
    (mirror / "upcoming_matches.json").write_text(
        '[{"match_id": "lab-1", "lambda_home": 1.5, "lambda_away": 1.1}]\n',
        encoding="utf-8",
    )
    return mirror


@pytest.fixture
def seeded_env(tmp_path: _Path):
    from futodds.orchestrator.config import OrchestratorConfig

    work = tmp_path / "work"
    mirror = seed_mirror(tmp_path / "mirror")
    return OrchestratorConfig(
        work_dir=work,
        drive_mode="local-mirror",
        mirror_root=mirror,
        workers=2,
    )


# PL-15 fixture wrapper. Implementation lives in futodds.science.batch2_data
# so tests can import it without a `tests` package.
from futodds.science.batch2_data import (  # noqa: E402
    MANDATORY_REAL_DATA_CANDIDATES,
    cert_mode_fail_closed,
    require_real_data,
)


@pytest.fixture
def real_data_path():
    return require_real_data()
