"""Fail-closed FULL / REAL_DATA certification helpers.

In FULL or REAL_DATA mode a missing mandatory dataset is a test failure
(``pytest.fail`` / ``CertificationError``), never a skip that would
make the suite exit 0.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest


class CertificationError(RuntimeError):
    """Mandatory certification input is missing or invalid."""


STRICT_MODES = frozenset({"FULL", "REAL_DATA", "STRICT"})

MANDATORY_DATASETS = {
    "matches_compact": "matches_compact.parquet",
    "matches_prepared": "matches_prepared.parquet",
    "team_profiles_prematch": "team_profiles_prematch.parquet",
    "league_profiles_prematch": "league_profiles_prematch.parquet",
    "profile_filter_report": "profile_filter_report.json",
    "futodds_temporal_audit": "futodds_temporal_audit_v1.json",
    "benchmark_walkforward_json": "benchmark_walkforward_v1.json",
    "benchmark_walkforward_md": "benchmark_walkforward_v1.md",
}


def cert_mode() -> str:
    return os.environ.get("FUTODDS_CERT_MODE", "UNIT").strip().upper() or "UNIT"


def env_strict_data() -> bool:
    return os.environ.get("FUTODDS_STRICT_DATA", "").strip().lower() in {"1", "true", "yes", "on"}


def is_strict_mode(mode: str | None = None) -> bool:
    """Return whether *mode* is a fail-closed certification mode.

    An explicit mode argument is judged on its own (so unit tests can pass
    mode="UNIT" even when FUTODDS_STRICT_DATA=1 is set for a FULL run).
    When mode is omitted, FUTODDS_STRICT_DATA=1 or FUTODDS_CERT_MODE in
    FULL/REAL_DATA/STRICT makes the helper fail closed.
    """
    if mode is not None:
        return str(mode).upper() in STRICT_MODES
    return cert_mode() in STRICT_MODES or env_strict_data()


def default_outputs_dir() -> Path:
    override = os.environ.get("FUTODDS_SCIENCE_OUTPUTS")
    if override:
        return Path(override)
    # Prefer the science_bench outputs on this box; fall back to a
    # repo-local path so the check is still fail-closed in FULL mode.
    candidates = [
        Path("/workspace/futodds/science_bench/outputs"),
        Path(__file__).resolve().parents[4] / "outputs",
        Path.cwd() / "outputs",
    ]
    for c in candidates:
        if c.is_dir():
            return c
    return candidates[0]


def require_dataset(name: str, *, mode: str | None = None, outputs_dir: Path | None = None) -> Path:
    """Return the path of a mandatory dataset or fail closed in strict modes.

    UNIT mode also returns the path if the file exists; it must not be used to skip a FULL/REAL_DATA suite.
    """
    explicit = mode is not None
    mode_u = (mode or cert_mode()).upper()
    outputs = Path(outputs_dir) if outputs_dir is not None else default_outputs_dir()
    filename = MANDATORY_DATASETS.get(name, name)
    path = outputs / filename
    if path.is_file() and path.stat().st_size > 0:
        return path
    message = (
        f"MANDATORY dataset {name!r} is missing or empty at {path} "
        f"(FUTODDS_CERT_MODE={mode_u}, FUTODDS_STRICT_DATA={int(env_strict_data())}). "
        "FULL/REAL_DATA certification is fail-closed."
    )
    # Explicit mode="UNIT" never fail-closes (unit tests). Otherwise honor
    # STRICT_DATA and FULL/REAL_DATA/STRICT.
    if is_strict_mode(mode_u) or (not explicit and env_strict_data()):
        # Never skip: this would make pytest exit 0.
        pytest.fail(message)
    raise CertificationError(message)


def require_all_mandatory(*, mode: str | None = None, outputs_dir: Path | None = None) -> dict[str, Path]:
    found: dict[str, Path] = {}
    missing: list[str] = []
    explicit = mode is not None
    mode_u = (mode or cert_mode()).upper()
    outputs = Path(outputs_dir) if outputs_dir is not None else default_outputs_dir()
    for name, filename in MANDATORY_DATASETS.items():
        path = outputs / filename
        if path.is_file() and path.stat().st_size > 0:
            found[name] = path
        else:
            missing.append(f"{name} ({path})")
    if missing:
        message = (
            "MANDATORY datasets missing or empty:\n- "
            + "\n- ".join(missing)
            + f"\nFUTODDS_CERT_MODE={mode_u}, FUTODDS_STRICT_DATA={int(env_strict_data())}. "
            "FULL/REAL_DATA certification is fail-closed."
        )
        if is_strict_mode(mode_u) or (not explicit and env_strict_data()):
            pytest.fail(message)
        raise CertificationError(message)
    return found
