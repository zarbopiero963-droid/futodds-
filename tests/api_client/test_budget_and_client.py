import json
import os

import httpx
import pytest

from futodds.api_client.budget import ApiBudget, BudgetExhausted
from futodds.api_client.client import API_KEY_ENV, ApiConfigError, FutoddsApiClient


def test_budget_records_and_redacts_secrets(tmp_path, monkeypatch):
    path = tmp_path / "ledger.json"
    budget = ApiBudget(path, budget=5)
    assert budget.remaining() == 5
    budget.record(
        method="GET",
        url="https://csv.futodds.com/rest/v1/games",
        status_code=200,
        ok=True,
        consumed=1,
        metadata={"api_key": "SHOULD_NEVER_BE_STORED", "Authorization": "Bearer SECRET"},
    )
    data = json.loads(path.read_text())
    assert data["used"] == 1
    assert data["remaining"] == 4
    dumped = path.read_text()
    assert "SHOULD_NEVER_BE_STORED" not in dumped
    assert "Bearer SECRET" not in dumped
    assert "<redacted>" in dumped
    assert "api_key" not in dumped.lower() or "<redacted>" in dumped


def test_budget_exhaustion(tmp_path):
    budget = ApiBudget(tmp_path / "ledger.json", budget=2)
    budget.record(method="GET", url="https://example.test/a", status_code=200, ok=True)
    budget.record(method="GET", url="https://example.test/b", status_code=200, ok=True)
    with pytest.raises(BudgetExhausted):
        budget.reserve(1)
    with pytest.raises(BudgetExhausted):
        budget.record(method="GET", url="https://example.test/c", status_code=200, ok=True)


def test_client_requires_env_key_and_counts_mocked_calls(tmp_path, monkeypatch):
    monkeypatch.delenv(API_KEY_ENV, raising=False)
    client = FutoddsApiClient(budget=ApiBudget(tmp_path / "ledger.json", budget=3))
    with pytest.raises(ApiConfigError):
        client.get("/games")

    monkeypatch.setenv(API_KEY_ENV, "test-key-not-for-github")

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer test-key-not-for-github"
        return httpx.Response(200, json={"ok": True})

    transport = httpx.MockTransport(handler)
    client = FutoddsApiClient(
        budget=ApiBudget(tmp_path / "ledger.json", budget=3),
        base_url="https://csv.futodds.com/rest/v1",
        transport=transport,
    )
    response = client.get("/games")
    assert response.status_code == 200
    assert client.remaining() == 2
    ledger = (tmp_path / "ledger.json").read_text()
    assert "test-key-not-for-github" not in ledger
