"""Fail-closed spending cap for the OpenRouter scientific lab.

The guard persists a JSON ledger, reserves a worst-case USD cost before any
paid call, commits the exact actual cost afterwards, and hard-refuses any
reservation that would exceed ``max_spend_usd``. There is no automatic
override and no silent bump of the cap.
"""

from __future__ import annotations

import json
import os
import tempfile
import threading
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import ROUND_HALF_UP, ROUND_UP, Decimal
from pathlib import Path
from typing import Any, Iterator
from uuid import uuid4

try:
    import fcntl
except ImportError:  # pragma: no cover - non-POSIX fallback
    fcntl = None  # type: ignore[assignment]


DEFAULT_MAX_SPEND_USD = Decimal("5.00")
MONEY_QUANTUM = Decimal("0.00000001")  # 1e-8 USD
CAP_QUANTUM = Decimal("0.01")


class BudgetExceededError(RuntimeError):
    """Raised when a reservation would breach the hard spending cap."""

    def __init__(self, message: str, *, requested: Decimal, available: Decimal, cap: Decimal) -> None:
        super().__init__(message)
        self.requested = requested
        self.available = available
        self.cap = cap


class BudgetConfigurationError(ValueError):
    """Invalid cap or ledger configuration."""


def _to_money(value: Decimal | int | float | str, *, rounding=ROUND_UP) -> Decimal:
    amount = value if isinstance(value, Decimal) else Decimal(str(value))
    if amount < 0:
        raise BudgetConfigurationError("USD amounts must be non-negative")
    return amount.quantize(MONEY_QUANTUM, rounding=rounding)


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class Reservation:
    reservation_id: str
    worst_case_usd: Decimal
    model_id: str
    purpose: str


class BudgetGuard:
    """Process- and thread-safe hard cap with a durable JSON ledger."""

    def __init__(
        self,
        ledger_path: str | Path,
        *,
        max_spend_usd: Decimal | int | float | str = DEFAULT_MAX_SPEND_USD,
    ) -> None:
        cap = _to_money(max_spend_usd, rounding=ROUND_HALF_UP)
        # Display cap is cent-quantized but the authoritative cap is the
        # exact configured value (default 5.00).
        if cap <= 0:
            raise BudgetConfigurationError("max_spend_usd must be positive")
        self.ledger_path = Path(ledger_path)
        self.max_spend_usd = cap
        self._thread_lock = threading.RLock()
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_ledger()

    def _ensure_ledger(self) -> None:
        if not self.ledger_path.exists():
            self._atomic_write(
                {
                    "max_spend_usd": format(self.max_spend_usd, "f"),
                    "spent_usd": "0",
                    "reserved_usd": "0",
                    "currency": "USD",
                    "entries": [],
                    "created_at": _utc_now(),
                    "updated_at": _utc_now(),
                }
            )
            return
        # If a ledger already exists, never silently raise its cap.
        with self._locked_ledger() as payload:
            existing_cap = _to_money(payload["max_spend_usd"], rounding=ROUND_HALF_UP)
            if self.max_spend_usd > existing_cap:
                raise BudgetConfigurationError(
                    "refusing to raise an existing ledger cap automatically "
                    f"({existing_cap} -> {self.max_spend_usd})"
                )
            # A tighter cap on a new guard is allowed (more conservative)
            # but is stored so subsequent opens see the tighter value.
            if self.max_spend_usd < existing_cap:
                spent = _to_money(payload["spent_usd"], rounding=ROUND_HALF_UP)
                reserved = _to_money(payload["reserved_usd"], rounding=ROUND_HALF_UP)
                if spent + reserved > self.max_spend_usd:
                    raise BudgetExceededError(
                        "existing ledger commitments already exceed the tighter cap",
                        requested=self.max_spend_usd,
                        available=Decimal("0"),
                        cap=self.max_spend_usd,
                    )
                payload["max_spend_usd"] = format(self.max_spend_usd, "f")
                payload["updated_at"] = _utc_now()

    def snapshot(self) -> dict[str, Decimal]:
        with self._locked_ledger() as payload:
            spent = _to_money(payload["spent_usd"], rounding=ROUND_HALF_UP)
            reserved = _to_money(payload["reserved_usd"], rounding=ROUND_HALF_UP)
            cap = _to_money(payload["max_spend_usd"], rounding=ROUND_HALF_UP)
            return {
                "max_spend_usd": cap,
                "spent_usd": spent,
                "reserved_usd": reserved,
                "available_usd": cap - spent - reserved,
            }

    def available_usd(self) -> Decimal:
        return self.snapshot()["available_usd"]

    def reserve(
        self,
        worst_case_usd: Decimal | int | float | str,
        *,
        model_id: str,
        purpose: str,
        metadata: dict[str, Any] | None = None,
    ) -> Reservation:
        amount = _to_money(worst_case_usd, rounding=ROUND_UP)
        if amount == 0:
            # Zero-cost reservations (free models / dry-run) do not occupy the cap
            # but are still journaled for auditability.
            reservation_id = uuid4().hex
            with self._locked_ledger() as payload:
                payload["entries"].append(
                    {
                        "type": "reserve",
                        "reservation_id": reservation_id,
                        "usd": "0",
                        "model_id": model_id,
                        "purpose": purpose,
                        "metadata": metadata or {},
                        "at": _utc_now(),
                    }
                )
                payload["updated_at"] = _utc_now()
            return Reservation(reservation_id, Decimal("0"), model_id, purpose)

        reservation_id = uuid4().hex
        with self._locked_ledger() as payload:
            cap = _to_money(payload["max_spend_usd"], rounding=ROUND_HALF_UP)
            spent = _to_money(payload["spent_usd"], rounding=ROUND_HALF_UP)
            reserved = _to_money(payload["reserved_usd"], rounding=ROUND_HALF_UP)
            available = cap - spent - reserved
            if amount > available:
                payload["entries"].append(
                    {
                        "type": "refuse",
                        "reservation_id": reservation_id,
                        "usd": format(amount, "f"),
                        "available_usd": format(available, "f"),
                        "model_id": model_id,
                        "purpose": purpose,
                        "metadata": metadata or {},
                        "at": _utc_now(),
                    }
                )
                payload["updated_at"] = _utc_now()
                raise BudgetExceededError(
                    f"hard cap would be exceeded: requested {amount} USD, "
                    f"available {available} USD, cap {cap} USD; no automatic override",
                    requested=amount,
                    available=available,
                    cap=cap,
                )
            payload["reserved_usd"] = format(reserved + amount, "f")
            payload["entries"].append(
                {
                    "type": "reserve",
                    "reservation_id": reservation_id,
                    "usd": format(amount, "f"),
                    "model_id": model_id,
                    "purpose": purpose,
                    "metadata": metadata or {},
                    "at": _utc_now(),
                }
            )
            payload["updated_at"] = _utc_now()
        return Reservation(reservation_id, amount, model_id, purpose)

    def commit(
        self,
        reservation: Reservation,
        actual_usd: Decimal | int | float | str,
        *,
        tokens: dict[str, int] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> Decimal:
        actual = _to_money(actual_usd, rounding=ROUND_UP)
        if actual > reservation.worst_case_usd:
            # Fail closed: actual usage above the reserved worst case is a
            # programming error. We still charge the reserved amount into
            # spent (already reserved) and refuse to hide the overflow.
            raise BudgetExceededError(
                "actual cost exceeded the pre-call worst-case reservation; "
                "refusing to silently enlarge the reservation",
                requested=actual,
                available=reservation.worst_case_usd,
                cap=self.max_spend_usd,
            )
        with self._locked_ledger() as payload:
            reserved = _to_money(payload["reserved_usd"], rounding=ROUND_HALF_UP)
            spent = _to_money(payload["spent_usd"], rounding=ROUND_HALF_UP)
            if reserved < reservation.worst_case_usd:
                raise BudgetConfigurationError(
                    "ledger reserved_usd is smaller than the reservation being committed"
                )
            payload["reserved_usd"] = format(reserved - reservation.worst_case_usd, "f")
            payload["spent_usd"] = format(spent + actual, "f")
            payload["entries"].append(
                {
                    "type": "commit",
                    "reservation_id": reservation.reservation_id,
                    "reserved_usd": format(reservation.worst_case_usd, "f"),
                    "actual_usd": format(actual, "f"),
                    "released_usd": format(reservation.worst_case_usd - actual, "f"),
                    "model_id": reservation.model_id,
                    "purpose": reservation.purpose,
                    "tokens": tokens or {},
                    "metadata": metadata or {},
                    "at": _utc_now(),
                }
            )
            payload["updated_at"] = _utc_now()
        return actual

    def release(self, reservation: Reservation, *, reason: str = "cancelled") -> None:
        with self._locked_ledger() as payload:
            reserved = _to_money(payload["reserved_usd"], rounding=ROUND_HALF_UP)
            if reserved < reservation.worst_case_usd:
                raise BudgetConfigurationError(
                    "ledger reserved_usd is smaller than the reservation being released"
                )
            payload["reserved_usd"] = format(reserved - reservation.worst_case_usd, "f")
            payload["entries"].append(
                {
                    "type": "release",
                    "reservation_id": reservation.reservation_id,
                    "usd": format(reservation.worst_case_usd, "f"),
                    "reason": reason,
                    "model_id": reservation.model_id,
                    "purpose": reservation.purpose,
                    "at": _utc_now(),
                }
            )
            payload["updated_at"] = _utc_now()

    def assert_can_afford(self, worst_case_usd: Decimal | int | float | str) -> None:
        amount = _to_money(worst_case_usd, rounding=ROUND_UP)
        snap = self.snapshot()
        if amount > snap["available_usd"]:
            raise BudgetExceededError(
                f"hard cap would be exceeded: requested {amount} USD, "
                f"available {snap['available_usd']} USD, cap {snap['max_spend_usd']} USD",
                requested=amount,
                available=snap["available_usd"],
                cap=snap["max_spend_usd"],
            )

    def load_raw(self) -> dict[str, Any]:
        with self._locked_ledger(write=False) as payload:
            return json.loads(json.dumps(payload))

    def _atomic_write(self, payload: dict[str, Any]) -> None:
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(
            prefix=".ledger.",
            suffix=".tmp",
            dir=str(self.ledger_path.parent),
        )
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(payload, handle, indent=2, sort_keys=False)
                handle.write("\n")
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(tmp_name, self.ledger_path)
        except Exception:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise

    @contextmanager
    def _locked_ledger(self, write: bool = True) -> Iterator[dict[str, Any]]:
        with self._thread_lock:
            self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
            self.ledger_path.touch(exist_ok=True)
            with open(self.ledger_path, "r+", encoding="utf-8") as handle:
                if fcntl is not None:
                    fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
                try:
                    raw = handle.read()
                    payload = json.loads(raw) if raw.strip() else {
                        "max_spend_usd": format(self.max_spend_usd, "f"),
                        "spent_usd": "0",
                        "reserved_usd": "0",
                        "currency": "USD",
                        "entries": [],
                        "created_at": _utc_now(),
                        "updated_at": _utc_now(),
                    }
                    yield payload
                    if write:
                        handle.seek(0)
                        handle.truncate()
                        json.dump(payload, handle, indent=2, sort_keys=False)
                        handle.write("\n")
                        handle.flush()
                        os.fsync(handle.fileno())
                finally:
                    if fcntl is not None:
                        fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
