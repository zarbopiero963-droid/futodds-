"""Read-only FUTODDS historical API client, disabled for external calls by default."""

from __future__ import annotations

import math
import os
import re
import time
from email.utils import parsedate_to_datetime
from typing import Any, Callable

import httpx

from futodds.api_client.budget import ApiBudget, default_ledger_path

API_KEY_ENV = "FUTODDS_API_KEY"
DEFAULT_BASE_URL = "https://csv.futodds.com/functions/v1"
NETWORK_ROUTES = frozenset({"matches-ended-result"})
_SECRET_QUERY_KEYS = frozenset({"key", "apikey", "futoddsapikey", "token", "authorization", "password", "secret", "accesstoken", "bearer"})


class ApiConfigError(RuntimeError):
    """Missing or invalid client configuration."""


def _retry_after_seconds(value: str | None, now: float) -> float:
    if value:
        try:
            number = float(value)
        except ValueError:
            try:
                date = parsedate_to_datetime(value)
                if date.tzinfo is None:
                    return 60
                number = date.timestamp() - now
            except (TypeError, ValueError, OverflowError):
                return 60
        if math.isfinite(number) and math.isfinite(now + number):
            return max(1.0, number)
    return 60


class FutoddsApiClient:
    def __init__(
        self,
        *,
        budget: ApiBudget | None = None,
        base_url: str | None = None,
        timeout: float = 30.0,
        transport: httpx.MockTransport | None = None,
        allow_network: bool = False,
        clock: Callable[[], float] = time.time,
    ) -> None:
        self.budget = budget or ApiBudget(default_ledger_path())
        env_base = os.environ.get("FUTODDS_API_BASE_URL")
        self.base_url = (base_url or env_base or DEFAULT_BASE_URL).rstrip("/")
        self.timeout = timeout
        self._transport = transport
        self._allow_network = allow_network
        self._clock = clock

    def _headers(self) -> dict[str, str]:
        key = os.environ.get(API_KEY_ENV, "").strip()
        if not key:
            raise ApiConfigError(f"{API_KEY_ENV} is not set.")
        return {"Authorization": f"Bearer {key}", "Accept": "application/json, text/csv"}

    def remaining(self) -> int:
        return self.budget.remaining()

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        consume: int = 1,
    ) -> httpx.Response:
        mock = isinstance(self._transport, httpx.MockTransport)
        route = path.removeprefix("/")
        if method.upper() != "GET" or re.fullmatch(r"[a-z0-9][a-z0-9-]*", route) is None:
            raise ApiConfigError("Only a relative read-only endpoint name is allowed.")
        if type(consume) is not int or consume not in ((0, 1) if mock else (1,)):
            raise ApiConfigError("Uncharged requests are restricted to local fixtures.")
        if params and any(re.sub(r"[^a-z0-9]", "", str(key).lower()) in _SECRET_QUERY_KEYS for key in params):
            raise ApiConfigError("Secret query fields are not supported.")
        if not mock and (
            self._transport is not None or self._allow_network is not True
            or self.base_url != DEFAULT_BASE_URL or route not in NETWORK_ROUTES
            or not self.budget.path.is_file()
        ):
            raise ApiConfigError("External historical REST is disabled or not explicitly configured.")
        headers = self._headers()
        if params:
            values = httpx.QueryParams(params).multi_items()
            token = headers["Authorization"].removeprefix("Bearer ")
            if any(token in val for _, val in values):
                raise ApiConfigError("Credential values are not accepted as query inputs.")
        url = f"{self.base_url}/{route}"
        with self.budget.request_gate():
            idx = self.budget.charge_request(method="GET", url=url, now=self._clock(), count=consume)
            try:
                with httpx.Client(timeout=self.timeout, transport=self._transport,
                                  follow_redirects=False, trust_env=False) as client:
                    result = client.get(url, params=params, headers=headers)
            except Exception:
                self.budget.finish_request(idx, status_code=None, ok=False, not_before=self._clock() + 1)
                raise
            now = self._clock()
            delay = _retry_after_seconds(result.headers.get("Retry-After"), now) if result.status_code == 429 else 1
            self.budget.finish_request(idx, status_code=result.status_code, ok=result.is_success,
                                       not_before=now + delay)
            return result

    def get(self, path: str, **kwargs: Any) -> httpx.Response:
        return self.request("GET", path, **kwargs)
