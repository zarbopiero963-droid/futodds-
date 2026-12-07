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

MANDATORY_REAL_DATA_CANDIDATES = (
    Path("/workspace/futodds/dw_build/output/dw/FEATURE_STORE"),
    Path("/workspace/futodds/science_bench/outputs/matches_prepared.parquet"),
    Path("/workspace/futodds/dw_build/output"),
)


def cert_mode_fail_closed() -> bool:
    if os.environ.get(STRICT_ENV, "") == "1":
        return True
    return os.environ.get(CERT_ENV, "").upper() in {"FULL", "REAL_DATA", "STRICT"}


def require_real_data() -> Path:
    """Return a usable real-data path, or pytest.fail (never skip) in cert mode."""
    configured = []
    warehouse = os.environ.get("FUTODDS_PL9_OUTPUT")
    prepared = os.environ.get("FUTODDS_PREPARED_MATCHES")
    if warehouse:
        configured.append(Path(warehouse) / "dw" / "FEATURE_STORE")
    if prepared:
        configured.append(Path(prepared))
    candidates = tuple(configured) if configured else MANDATORY_REAL_DATA_CANDIDATES
    for path in candidates:
        if path.is_file() and path.stat().st_size > 0:
            return path
        if path.is_dir() and any(path.glob("*.parquet")):
            return path
    message = (
        "fail-closed: mandatory real datasets are absent "
        f"(looked in {', '.join(str(p) for p in candidates)})"
    )
    if cert_mode_fail_closed():
        pytest.fail(message)
    raise FileNotFoundError(message)
