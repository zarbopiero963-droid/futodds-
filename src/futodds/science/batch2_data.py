"""Fail-closed real-data path helper for PL-15 tests.

Missing mandatory datasets call pytest.fail under FUTODDS_STRICT_DATA=1
or FUTODDS_CERT_MODE=FULL — never pytest.skip.
This helper does not mark a slot TRAINED, CALIBRATED, INTEGRATION_TESTED,
or SCIENTIFICALLY_VALIDATED.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

STRICT_ENV = "FUTODDS_STRICT_DATA"
CERT_ENV = "FUTODDS_CERT_MODE"

_PL9_OUTPUT = Path(os.environ.get("FUTODDS_PL9_OUTPUT", "/workspace/futodds/dw_build/output"))
_SCIENCE_OUTPUTS = Path(os.environ.get("FUTODDS_SCIENCE_OUTPUTS", "/workspace/futodds/science_bench/outputs"))
MANDATORY_REAL_DATA_CANDIDATES = (
    _PL9_OUTPUT / "dw" / "FEATURE_STORE",
    _SCIENCE_OUTPUTS / "matches_prepared.parquet",
    _PL9_OUTPUT,
)


def cert_mode_fail_closed() -> bool:
    if os.environ.get(STRICT_ENV, "") == "1":
        return True
    return os.environ.get(CERT_ENV, "").upper() in {"FULL", "REAL_DATA", "STRICT"}


def require_real_data() -> Path:
    """Return a usable real-data path, or pytest.fail (never skip) in cert mode."""
    for path in MANDATORY_REAL_DATA_CANDIDATES:
        if path.is_file() and path.stat().st_size > 0:
            return path
        if path.is_dir() and any(path.glob("*.parquet")):
            return path
    message = (
        "fail-closed: mandatory real datasets are absent "
        f"(looked in {', '.join(str(p) for p in MANDATORY_REAL_DATA_CANDIDATES)})"
    )
    if cert_mode_fail_closed():
        pytest.fail(message)
    raise FileNotFoundError(message)
