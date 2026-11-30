"""Production Parquet handover gate.

Production mode is refused unless PR #16 is present in this checkout *and* a
valid handover record can be verified. Isolated mode is always the default.
This module never authorises a Codex MASTER write by itself.
"""

from __future__ import annotations

import importlib
import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class GateResult:
    allowed: bool
    reason: str
    pr16_present: bool
    handover_valid: bool

    def to_dict(self) -> dict[str, object]:
        return {
            "allowed": self.allowed,
            "reason": self.reason,
            "pr16_present": self.pr16_present,
            "handover_valid": self.handover_valid,
        }


def pr16_modules_present() -> bool:
    """True when the PR #16 handover/runner modules import in this checkout."""
    try:
        importlib.import_module("futodds.parquet_master.handover")
        importlib.import_module("futodds.parquet_master.runner")
        return True
    except Exception:
        return False


def _validate_handover_record(path: Path) -> tuple[bool, str]:
    if not path.is_file():
        return False, f"handover record not found: {path}"
    try:
        handover = importlib.import_module("futodds.parquet_master.handover")
    except Exception as exc:
        return False, f"PR #16 handover module is not importable: {type(exc).__name__}"
    for name in (
        "validate_handover_record",
        "verify_handover_record",
        "load_and_validate",
        "assess_handover",
    ):
        fn = getattr(handover, name, None)
        if callable(fn):
            try:
                result = fn(path)
            except TypeError:
                try:
                    result = fn(str(path))
                except Exception as exc:  # noqa: BLE001
                    return False, f"{name} failed: {type(exc).__name__}: {exc}"
            except Exception as exc:  # noqa: BLE001
                return False, f"{name} failed: {type(exc).__name__}: {exc}"
            if result is True:
                return True, f"{name} accepted {path.name}"
            if result is False:
                return False, f"{name} rejected {path.name}"
            if isinstance(result, tuple) and result:
                ok = bool(result[0])
                detail = result[1] if len(result) > 1 else path.name
                return ok, str(detail)
            if hasattr(result, "ok"):
                return bool(result.ok), str(getattr(result, "reason", name))
            if isinstance(result, dict) and "ok" in result:
                return bool(result["ok"]), str(result.get("reason") or name)
            return False, f"{name} returned unrecognised result"
    return False, "handover module has no recognised validator"


def assess_parquet_production(*, handover_record: str | Path | None = None) -> GateResult:
    """Return whether production Parquet writes may start.

    All of the following must hold: PR #16 modules are importable, a handover
    record validates, ``FUTODDS_PARQUET_MODE=production``, and
    ``FUTODDS_PARQUET_PRODUCTION_AUTHORIZED=1``. Missing any one of them
    refuses production. Isolated processing remains available separately.
    """
    present = pr16_modules_present()
    mode = (os.environ.get("FUTODDS_PARQUET_MODE") or "isolated").strip().lower()
    authorized = (os.environ.get("FUTODDS_PARQUET_PRODUCTION_AUTHORIZED") or "").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }
    record_path = Path(handover_record) if handover_record else None
    env_record = os.environ.get("FUTODDS_HANDOVER_RECORD")
    if record_path is None and env_record:
        record_path = Path(env_record)

    if not present:
        return GateResult(False, "PR #16 is not present in this checkout; production refused", False, False)
    if mode != "production":
        return GateResult(False, "FUTODDS_PARQUET_MODE is not production; isolated only", True, False)
    if not authorized:
        return GateResult(False, "FUTODDS_PARQUET_PRODUCTION_AUTHORIZED is not set; production refused", True, False)
    if record_path is None:
        return GateResult(False, "no handover record path configured; production refused", True, False)
    ok, reason = _validate_handover_record(record_path)
    if not ok:
        return GateResult(False, f"handover record invalid: {reason}", True, False)
    return GateResult(True, "production handover gate passed", True, True)
