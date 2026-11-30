"""Minimal Futodds Premium API client.

The API key is read ONLY from the FUTODDS_API_KEY environment variable.
It is never written to the ledger, to logs of this module, or to Git.
No purchase or live betting call is implemented.
"""

from __future__ import annotations

import os
from typing import Any
from urllib.parse import urlparse

import httpx

from futodds.api_client.budget import ApiBudget, BudgetExhausted, default_ledger_path

API_KEY_ENV = "FUTODDS_API_KEY"
DEFAULT_BASE_URL = "https://csv.futodds.com/rest/v1"


class ApiConfigError(RuntimeError):
    """Missing or invalid client configuration."""


class FutoddsApiClient:
    def __init__(
        self,
        *,
        budget: ApiBudget | None = None,
        base_url: str | None = None,
        timeout: float = 30.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.budget = budget or ApiBudget(default_ledger_path())
        env_base = os.environ.get("FUTODDS_API_BASE_URL")
        self.base_url = (base_url or env_base or DEFAULT_BASE_URL).rstrip("/")
        self.timeout = timeout
        self._transport = transport

    def _key(self) -> str:
        key = os.environ.get(API_KEY_ENV, "")
        if not key or not key.strip():
            raise ApiConfigError(
                f"{API_KEY_ENV} is not set. The key must be provided via the "
                "environment (or the credential vault exported to that variable). "
                "It must never be committed or written to Drive / GitHub."
            )
        return key.strip()

    def _headers(self) -> dict[str, str]:
        # Header is assembled at call time and not stored on the instance.
        return {
            "Authorization": f"Bearer {self._key()}",
            "Accept": "application/json, text/csv, */*",
        }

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
        """Perform an HTTP request and record it against the 100-request budget.

        Even failed network responses consume budget if they were sent
        (``consume`` defaults to 1). Set consume=0 only for tests that
        never leave the machine.
        """
        # Resolve the key first so a missing credential does not consume budget.
        headers = self._headers()
        url = path if path.startswith("http") else f"{self.base_url}/{path.lstrip('/')}"
        # Never put the key in the URL
        parsed = urlparse(url)
        if parsed.query and "api_key" in parsed.query.lower():
            raise ApiConfigError("Refusing to send the API key in the query string")
        if consume:
            self.budget.reserve(consume)

        try:
            with httpx.Client(timeout=self.timeout, transport=self._transport) as client:
                response = client.request(method, url, params=params, headers=headers)
            status = response.status_code
            ok = response.is_success
        except Exception as exc:  # noqa: BLE001 — record then re-raise
            self.budget.record(
                method=method,
                url=url,
                status_code=None,
                ok=False,
                consumed=consume,
                metadata={"error_type": type(exc).__name__},
            )
            raise

        self.budget.record(
            method=method,
            url=url,
            status_code=status,
            ok=ok,
            consumed=consume,
            metadata={"reason": response.reason_phrase},
        )
        return response

    def get(self, path: str, **kwargs: Any) -> httpx.Response:
        return self.request("GET", path, **kwargs)
