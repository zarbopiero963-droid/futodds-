"""OpenRouter HTTP client for scientific consultant calls.

Default mode is dry-run. A real paid call requires all of:
``dry_run=False``, ``execute_paid=True``, a present ``OPENROUTER_API_KEY``
environment variable, a successful budget reservation, and a cache miss.
The API key is read from the environment only, never persisted, and never
logged. This module must not be imported by FUTODDS runtime prediction
code.
"""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from decimal import ROUND_UP, Decimal
from typing import Any, Callable, Mapping
from urllib.parse import urlparse

from futodds.scientific_lab.budget import BudgetExceededError, BudgetGuard
from futodds.scientific_lab.cache import ResponseCache, request_fingerprint
from futodds.scientific_lab.catalog import ModelPricing

DEFAULT_API_URL = "https://openrouter.ai/api/v1/chat/completions"
API_KEY_ENV = "OPENROUTER_API_KEY"
# Matches typical OpenRouter secret prefixes without capturing values in docs.
_SECRET_SHAPE = re.compile(r"\b(sk-or-v1-|sk-or-|sk-ant-|sk-proj-|sk-)[A-Za-z0-9._-]{8,}\b")


class LabSafetyError(RuntimeError):
    """Raised when a paid or network call is refused by a safety gate."""


class MissingAPIKeyError(LabSafetyError):
    pass


def redact_secrets(text: str, extra: str | None = None) -> str:
    """Strip API-key shaped tokens from a string (never log secrets)."""
    if not text:
        return text
    redacted = _SECRET_SHAPE.sub("[REDACTED_SECRET]", text)
    if extra:
        if extra in redacted:
            redacted = redacted.replace(extra, "[REDACTED_SECRET]")
        # Also hide truncated forms that might leak from logs.
        if len(extra) >= 12 and extra[:12] in redacted:
            redacted = redacted.replace(extra[:12], "[REDACTED_SECRET]")
    return redacted


def _extract_api_cost(usage: Mapping[str, Any], payload: Mapping[str, Any]) -> Decimal | None:
    """Return provider-reported USD cost if present, else None."""
    candidates = [
        usage.get("cost"),
        usage.get("total_cost"),
        (usage.get("cost_details") or {}).get("upstream") if isinstance(usage.get("cost_details"), dict) else None,
        payload.get("cost"),
    ]
    for raw in candidates:
        if raw is None or raw == "":
            continue
        try:
            value = Decimal(str(raw))
        except Exception:
            continue
        if value < 0:
            continue
        return value.quantize(Decimal("0.00000001"), rounding=ROUND_UP)
    return None


def _safe_headers(headers: Mapping[str, str], extra_secret: str | None = None) -> dict[str, str]:
    visible: dict[str, str] = {}
    for key, value in headers.items():
        if key.lower() in {"authorization", "x-api-key", "api-key"}:
            visible[key] = "[REDACTED_SECRET]"
        else:
            visible[key] = redact_secrets(value, extra_secret)
    return visible


@dataclass
class LabCallResult:
    dry_run: bool
    cached: bool
    paid: bool
    model_id: str
    fingerprint: str
    messages: list[dict[str, Any]]
    response: dict[str, Any] | None
    tokens: dict[str, int]
    reserved_usd: Decimal
    actual_usd: Decimal
    notes: list[str] = field(default_factory=list)

    def to_public_dict(self) -> dict[str, Any]:
        return {
            "dry_run": self.dry_run,
            "cached": self.cached,
            "paid": self.paid,
            "model_id": self.model_id,
            "fingerprint": self.fingerprint,
            "tokens": dict(self.tokens),
            "reserved_usd": format(self.reserved_usd, "f"),
            "actual_usd": format(self.actual_usd, "f"),
            "notes": list(self.notes),
            "response": self.response,
        }


Transport = Callable[[str, dict[str, str], bytes, int], tuple[int, bytes]]


class OpenRouterLabClient:
    """Fail-closed consultant client (dry-run by default)."""

    def __init__(
        self,
        *,
        budget: BudgetGuard,
        cache: ResponseCache,
        api_url: str = DEFAULT_API_URL,
        dry_run: bool = True,
        transport: Transport | None = None,
        timeout_s: int = 180,
        app_title: str = "FUTODDS Scientific Lab",
    ) -> None:
        self.budget = budget
        self.cache = cache
        self.api_url = api_url
        self.dry_run = dry_run
        self.transport = transport
        self.timeout_s = timeout_s
        self.app_title = app_title
        self.network_calls = 0
        self.paid_calls = 0

    def _api_key(self) -> str | None:
        # Environment only — never read from files, vaults, or git.
        value = os.environ.get(API_KEY_ENV)
        if value is None:
            return None
        value = value.strip()
        return value or None

    def complete(
        self,
        *,
        model: ModelPricing,
        messages: list[dict[str, Any]],
        input_tokens: int,
        output_tokens: int,
        reasoning_tokens: int = 0,
        purpose: str,
        execute_paid: bool = False,
        extra: dict[str, Any] | None = None,
        dry_run: bool | None = None,
    ) -> LabCallResult:
        is_dry = self.dry_run if dry_run is None else dry_run
        extra = extra or {}
        notes: list[str] = []
        hit = self.cache.get(model_id=model.model_id, messages=messages, extra=extra)
        fingerprint = request_fingerprint(model_id=model.model_id, messages=messages, extra=extra)

        if hit is not None:
            notes.append("cache hit: identical query reused, zero additional spend")
            return LabCallResult(
                dry_run=is_dry,
                cached=True,
                paid=False,
                model_id=model.model_id,
                fingerprint=hit.fingerprint,
                messages=messages,
                response=hit.payload.get("response"),
                tokens=dict(hit.payload.get("tokens") or {}),
                reserved_usd=Decimal("0"),
                actual_usd=Decimal("0"),
                notes=notes,
            )

        worst = model.estimate_cost_usd(input_tokens, output_tokens, reasoning_tokens)
        worst = worst.quantize(Decimal("0.00000001"), rounding=ROUND_UP)
        tokens = {
            "input": int(input_tokens),
            "output": int(output_tokens),
            "reasoning": int(reasoning_tokens),
        }

        if is_dry or not execute_paid:
            notes.append(
                "dry-run or execute_paid=False: zero network calls, zero paid API usage; "
                "cost below is a reservation-style estimate only"
            )
            # Dry-run does not reserve budget (no commitment) but will refuse
            # to *plan* a call that could not later be afforded.
            if worst > 0:
                self.budget.assert_can_afford(worst)
            planned_response = {
                "id": "dry-run",
                "model": model.model_id,
                "choices": [],
                "usage": tokens,
                "dry_run": True,
            }
            return LabCallResult(
                dry_run=True,
                cached=False,
                paid=False,
                model_id=model.model_id,
                fingerprint=fingerprint,
                messages=messages,
                response=planned_response,
                tokens=tokens,
                reserved_usd=worst,
                actual_usd=Decimal("0"),
                notes=notes,
            )

        # Paid path — still fail-closed.
        key = self._api_key()
        if not key:
            raise MissingAPIKeyError(
                f"{API_KEY_ENV} is not set in the environment; refusing paid call"
            )
        reservation = self.budget.reserve(
            worst,
            model_id=model.model_id,
            purpose=purpose,
            metadata={"tokens": tokens, "dry_run": False},
        )
        committed = False
        try:
            body = {
                "model": model.model_id,
                "messages": messages,
            }
            if extra:
                # Never accept an api_key override in the body.
                body.update({k: v for k, v in extra.items() if k.lower() not in {"api_key", "authorization"}})
            payload = self._post_json_with_retries(body, api_key=key)
            usage = payload.get("usage") or {}
            actual_in = int(usage.get("prompt_tokens") or input_tokens)
            actual_out = int(usage.get("completion_tokens") or output_tokens)
            details = usage.get("completion_tokens_details") or {}
            actual_reason = int(
                usage.get("reasoning_tokens")
                or details.get("reasoning_tokens")
                or 0
            )
            actual_tokens = {"input": actual_in, "output": actual_out, "reasoning": actual_reason}
            estimated = model.estimate_cost_usd(actual_in, actual_out, actual_reason).quantize(
                Decimal("0.00000001"), rounding=ROUND_UP
            )
            api_cost = _extract_api_cost(usage, payload)
            if api_cost is not None:
                actual_cost = api_cost
                cost_note = "cost taken from OpenRouter usage.cost"
                # Fail-closed: if the provider cost exceeds the estimate, take the higher one.
                if estimated > actual_cost:
                    actual_cost = estimated
                    cost_note = "cost = max(OpenRouter usage.cost, live-price estimate)"
            else:
                actual_cost = estimated
                cost_note = "cost estimated from live catalog prices (no provider cost field)"
            if actual_cost > reservation.worst_case_usd:
                self.budget.commit(reservation, reservation.worst_case_usd, tokens=actual_tokens)
                committed = True
                raise BudgetExceededError(
                    "provider usage exceeded the pre-call worst-case reservation",
                    requested=actual_cost,
                    available=reservation.worst_case_usd,
                    cap=self.budget.max_spend_usd,
                )
            self.budget.commit(reservation, actual_cost, tokens=actual_tokens)
            committed = True
            self.cache.put(
                model_id=model.model_id,
                messages=messages,
                response=payload,
                extra=extra,
                tokens=actual_tokens,
                cost_usd=format(actual_cost, "f"),
            )
            self.paid_calls += 1
            return LabCallResult(
                dry_run=False,
                cached=False,
                paid=True,
                model_id=model.model_id,
                fingerprint=fingerprint,
                messages=messages,
                response=payload,
                tokens=actual_tokens,
                reserved_usd=reservation.worst_case_usd,
                actual_usd=actual_cost,
                notes=["paid call committed to ledger and cache", cost_note],
            )
        except Exception:
            if not committed:
                try:
                    self.budget.release(reservation, reason="call_failed_or_refused")
                except Exception:
                    pass
            raise

    def _post_json_with_retries(self, body: dict[str, Any], *, api_key: str, attempts: int = 5) -> dict[str, Any]:
        import time

        last_error: Exception | None = None
        for attempt in range(1, attempts + 1):
            try:
                status, raw = self._post_json(body, api_key=api_key)
                payload = json.loads(raw.decode("utf-8"))
                if isinstance(payload, dict) and payload.get("error"):
                    message = redact_secrets(str(payload.get("error")), api_key)
                    raise LabSafetyError(f"OpenRouter error payload: {message}")
                return payload
            except LabSafetyError as exc:
                last_error = exc
                text = str(exc)
                retryable = any(code in text for code in (" HTTP 429", " HTTP 502", " HTTP 503", " HTTP 529", " HTTP 500"))
                if not retryable or attempt == attempts:
                    raise
                time.sleep(min(2 ** attempt, 20))
            except (TimeoutError, urllib.error.URLError) as exc:
                last_error = exc
                if attempt == attempts:
                    raise LabSafetyError(redact_secrets(f"OpenRouter transport error: {exc}", api_key)) from None
                time.sleep(min(2 ** attempt, 20))
        raise LabSafetyError(redact_secrets(f"OpenRouter retries exhausted: {last_error}", api_key))

    def _post_json(self, body: dict[str, Any], *, api_key: str) -> tuple[int, bytes]:
        data = json.dumps(body).encode("utf-8")
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/zarbopiero963-droid/futodds-",
            "X-Title": self.app_title,
        }
        # Defence: never allow a non-OpenRouter host unless it is a test transport.
        host = urlparse(self.api_url).hostname or ""
        if self.transport is None and host not in {"openrouter.ai", "api.openrouter.ai"}:
            raise LabSafetyError(f"refusing to send a paid call to unexpected host: {host}")
        self.network_calls += 1
        if self.transport is not None:
            return self.transport(self.api_url, _safe_headers(headers, api_key), data, self.timeout_s)
        request = urllib.request.Request(self.api_url, data=data, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=self.timeout_s) as response:
                return int(response.status), response.read()
        except urllib.error.HTTPError as exc:
            raw = exc.read() if exc.fp else b""
            raise LabSafetyError(
                redact_secrets(f"OpenRouter HTTP {exc.code}: {raw[:200]!r}", api_key)
            ) from None
