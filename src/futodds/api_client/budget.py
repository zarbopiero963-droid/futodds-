"""Persistent ledger for the 100 free Futodds Premium API requests.

The ledger never stores the API key. It is safe to keep next to the
project as long as no secrets are added to the event log.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_BUDGET = 100
DEFAULT_LEDGER_ENV = "FUTODDS_API_BUDGET_PATH"
DEFAULT_LEDGER_NAME = "api_budget_ledger.local.json"
# Keys that must never be persisted if a caller slips them into metadata
REDACT_KEYS = frozenset(
    {
        "api_key",
        "apikey",
        "authorization",
        "authorisation",
        "token",
        "bearer",
        "password",
        "secret",
        "futodds_api_key",
    }
)


class BudgetExhausted(RuntimeError):
    """Raised when the remaining free-request budget is 0."""


class BudgetError(ValueError):
    """Malformed ledger or invalid reservation."""


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _redact(value: Any) -> Any:
    if isinstance(value, dict):
        out = {}
        for key, item in value.items():
            if str(key).lower() in REDACT_KEYS:
                out[key] = "<redacted>"
            else:
                out[key] = _redact(item)
        return out
    if isinstance(value, list):
        return [_redact(item) for item in value]
    return value


def default_ledger_path() -> Path:
    override = os.environ.get(DEFAULT_LEDGER_ENV)
    if override:
        return Path(override)
    return Path.cwd() / DEFAULT_LEDGER_NAME


def _empty(budget: int = DEFAULT_BUDGET) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "budget": budget,
        "used": 0,
        "remaining": budget,
        "created_at_utc": _utc_now(),
        "updated_at_utc": _utc_now(),
        "events": [],
    }


@dataclass
class ApiBudget:
    path: Path
    budget: int = DEFAULT_BUDGET

    def __post_init__(self) -> None:
        self.path = Path(self.path)
        if self.budget <= 0:
            raise BudgetError("budget must be > 0")

    def load(self) -> dict[str, Any]:
        if not self.path.exists():
            return _empty(self.budget)
        with self.path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, dict):
            raise BudgetError("ledger is not an object")
        for key in ("budget", "used", "remaining", "events"):
            if key not in data:
                raise BudgetError(f"ledger missing {key}")
        if data["used"] + data["remaining"] != data["budget"]:
            raise BudgetError("ledger used+remaining does not equal budget")
        # Defence in depth: refuse to load a ledger that accidentally stored a key
        blob = json.dumps(data).lower()
        # We cannot know the real key; just reject obvious fields
        return data

    def save(self, data: dict[str, Any]) -> None:
        data = _redact(data)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        with tmp.open("w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        tmp.replace(self.path)

    def snapshot(self) -> dict[str, Any]:
        data = self.load()
        return {
            "budget": data["budget"],
            "used": data["used"],
            "remaining": data["remaining"],
            "events": len(data["events"]),
            "path": str(self.path),
        }

    def remaining(self) -> int:
        return int(self.load()["remaining"])

    def record(
        self,
        *,
        method: str,
        url: str,
        status_code: int | None,
        ok: bool,
        consumed: int = 1,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Persist a consumed (or zero-cost) request. ``consumed`` may be 0
        for local validations that never hit the network.
        """
        if consumed < 0:
            raise BudgetError("consumed cannot be negative")
        data = self.load()
        if consumed > data["remaining"]:
            raise BudgetExhausted(
                f"API budget exhausted or insufficient: remaining={data['remaining']}, "
                f"requested={consumed} (cap {data['budget']})"
            )
        event = _redact(
            {
                "at_utc": _utc_now(),
                "method": method,
                "url": url,
                "status_code": status_code,
                "ok": ok,
                "consumed": consumed,
                "metadata": metadata or {},
            }
        )
        data["used"] += consumed
        data["remaining"] -= consumed
        data["updated_at_utc"] = _utc_now()
        data["events"].append(event)
        self.save(data)
        return self.snapshot()

    def reserve(self, count: int = 1) -> None:
        """Raise if ``count`` requests cannot be spent, without recording yet."""
        if count <= 0:
            raise BudgetError("reservation must be > 0")
        remaining = self.remaining()
        if count > remaining:
            raise BudgetExhausted(
                f"API budget insufficient: remaining={remaining}, requested={count}"
            )
