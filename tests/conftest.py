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
