"""Persistent ledger for the 100 free Futodds Premium API requests.

The ledger never stores the API key. It is safe to keep next to the
project as long as no secrets are added to the event log.
"""

from __future__ import annotations

import json
import os
import math
import tempfile
from contextlib import contextmanager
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


class BudgetThrottled(RuntimeError):
    """The local request slot is occupied or not yet available."""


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
        if (any(type(data[k]) is not int or data[k] < 0 for k in ("used", "remaining", "budget"))
                or data["budget"] != self.budget
                or data["used"] + data["remaining"] != data["budget"]
                or not isinstance(data["events"], list)):
            raise BudgetError("Ledger budget, counters or events do not match configuration.")
        return data

    @contextmanager
    def request_gate(self):
        """One process at a time for the same private Linux ledger."""
        try:
            import fcntl
        except ImportError as exc:
            raise BudgetError("Native ledger requires Linux file locking.") from exc
        self.path.parent.mkdir(parents=True, exist_ok=True)
        guard = self.path.with_name(self.path.name + ".request")
        fd = os.open(guard, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
        try:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise BudgetThrottled("Another request holds the local ledger.") from exc
            yield
        finally:
            os.close(fd)

    def save(self, data: dict[str, Any]) -> None:
        data = _redact(data)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        path = None
        try:
            with tempfile.NamedTemporaryFile(
                dir=self.path.parent, prefix=".api-budget-", mode="w", encoding="utf-8", delete=False,
            ) as fh:
                path = Path(fh.name)
                json.dump(data, fh, indent=2, ensure_ascii=False)
                fh.write("\n")
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(path, self.path)
            fd = os.open(self.path.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
        finally:
            if path is not None:
                path.unlink(missing_ok=True)

    def charge_request(self, *, method: str, url: str, now: float, count: int) -> int:
        """Charge before network admission; call only while holding request_gate."""
        if type(count) is not int or count < 0 or not math.isfinite(now):
            raise BudgetError("Invalid request admission.")
        data = self.load()
        if any(not isinstance(event, dict) for event in data["events"]):
            raise BudgetError("Invalid request event.")
        if any(event.get("request_state") == "CHARGED" for event in data["events"]):
            raise BudgetThrottled("An unresolved charge requires reconciliation before admission.")
        available_at = data.get("available_at_unix", 0)
        if type(available_at) not in (int, float) or not math.isfinite(available_at):
            raise BudgetError("Invalid rate limit state.")
        if data["remaining"] < count:
            raise BudgetExhausted("No request allowance remains.")
        if now < available_at:
            raise BudgetThrottled("The persisted request cooldown is active.")
        data["remaining"] -= count
        data["used"] += count
        data["updated_at_utc"] = _utc_now()
        data["available_at_unix"] = now + 1
        data["events"].append({
            "at_utc": data["updated_at_utc"], "method": method, "url": url,
            "status_code": None, "ok": False, "consumed": count, "request_state": "CHARGED",
        })
        self.save(data)
        return len(data["events"]) - 1

    def finish_request(self, index: int, *, status_code: int | None, ok: bool, not_before: float) -> None:
        """Record result while holding request_gate, without charging again."""
        data = self.load()
        event = data["events"][index]
        if event.get("request_state") != "CHARGED" or not math.isfinite(not_before):
            raise BudgetError("Request completion is invalid.")
        event.update({"request_state": "FINISHED", "ok": ok, "status_code": status_code})
        data["available_at_unix"] = max(data["available_at_unix"], not_before)
        data["updated_at_utc"] = _utc_now()
        self.save(data)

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
        with self.request_gate():
            if type(consumed) is not int or consumed < 0:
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
