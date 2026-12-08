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


def test_external_network_is_disabled_by_default(tmp_path, monkeypatch):
    monkeypatch.setenv(API_KEY_ENV, "synthetic-token")
    budget = ApiBudget(tmp_path / "ledger.json")
    client = FutoddsApiClient(budget=budget)
    with pytest.raises(ApiConfigError, match="disabled"):
        client.get("matches-ended-result")
    assert not budget.path.exists()


@pytest.mark.parametrize("method,path,params", [
    ("POST", "games", {}),
    ("GET", "https://example.test/games", {}),
    ("GET", "games", {"api_key": "do-not-send"}),
])
def test_unqualified_requests_do_not_charge(tmp_path, monkeypatch, method, path, params):
    monkeypatch.setenv(API_KEY_ENV, "synthetic-token")
    budget = ApiBudget(tmp_path / "ledger.json")
    transport = httpx.MockTransport(lambda req: pytest.fail("unexpected send"))
    client = FutoddsApiClient(budget=budget, transport=transport)
    with pytest.raises(ApiConfigError):
        client.request(method, path, params=params)
    assert not budget.path.exists()


def test_charge_survives_transport_error_and_no_automatic_retry(tmp_path, monkeypatch):
    monkeypatch.setenv(API_KEY_ENV, "synthetic-token")
    budget = ApiBudget(tmp_path / "ledger.json", budget=2)
    dispatched = []
    def handler(req):
        dispatched.append(str(req.url))
        assert budget.remaining() == 1
        assert budget.load()["events"][-1]["request_state"] == "CHARGED"
        raise httpx.ReadTimeout("fixture timeout")
    client = FutoddsApiClient(budget=budget, transport=httpx.MockTransport(handler), clock=lambda: 10.0)
    with pytest.raises(httpx.ReadTimeout):
        client.get("games")
    assert len(dispatched) == 1
    assert budget.load()["events"][-1]["request_state"] == "FINISHED"
    assert budget.remaining() == 1


def test_429_cooldown_survives_client_reconstruction(tmp_path, monkeypatch):
    from futodds.api_client.budget import BudgetThrottled
    monkeypatch.setenv(API_KEY_ENV, "synthetic-token")
    path = tmp_path / "ledger.json"
    epoch = [100.0]
    requests = []
    def handler(req):
        requests.append(req)
        return httpx.Response(429, headers={"Retry-After": "17"}) if len(requests) == 1 else httpx.Response(200)
    def client():
        return FutoddsApiClient(budget=ApiBudget(path, budget=3), transport=httpx.MockTransport(handler),
                               clock=lambda: epoch[0])
    assert client().get("games").status_code == 429
    epoch[0] = 116.9
    with pytest.raises(BudgetThrottled):
        client().get("games")
    assert len(requests) == 1 and client().remaining() == 2
    epoch[0] = 117
    assert client().get("games").status_code == 200
    assert client().remaining() == 1


def test_simultaneous_client_cannot_double_send_last_unit(tmp_path, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event
    from futodds.api_client.budget import BudgetThrottled
    monkeypatch.setenv(API_KEY_ENV, "synthetic-token")
    path = tmp_path / "ledger.json"
    started, release = Event(), Event()
    def handler(req):
        started.set()
        assert release.wait(5)
        return httpx.Response(200)
    def client(handler):
        return FutoddsApiClient(budget=ApiBudget(path, budget=1), transport=httpx.MockTransport(handler))
    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(client(handler).get, "games")
        try:
            assert started.wait(5)
            with pytest.raises(BudgetThrottled):
                client(lambda req: pytest.fail("unexpected second send")).get("games")
        finally:
            release.set()
        assert future.result(timeout=5).status_code == 200
    assert ApiBudget(path, budget=1).remaining() == 0


def test_abandoned_charge_is_not_refunded(tmp_path):
    path = tmp_path / "ledger.json"
    budget = ApiBudget(path, budget=1)
    with budget.request_gate():
        budget.charge_request(method="GET", url="https://example.test/games", now=10.0, count=1)
    restarted = ApiBudget(path, budget=1)
    assert restarted.remaining() == 0
    assert restarted.load()["events"][0]["request_state"] == "CHARGED"


def test_unresolved_charge_blocks_new_request_after_cooldown(tmp_path, monkeypatch):
    from futodds.api_client.budget import BudgetThrottled

    monkeypatch.setenv(API_KEY_ENV, "synthetic-token")
    path = tmp_path / "ledger.json"
    initial = ApiBudget(path, budget=3)
    with initial.request_gate():
        initial.charge_request(method="GET", url="https://example.test/games", now=10.0, count=1)
    mock = httpx.MockTransport(lambda req: pytest.fail("unresolved charge must block dispatch"))
    restarted = FutoddsApiClient(budget=ApiBudget(path, budget=3), transport=mock, clock=lambda: 600.0)
    with pytest.raises(BudgetThrottled, match="unresolved charge"):
        restarted.get("matches-ended-result")
    assert restarted.remaining() == 2
