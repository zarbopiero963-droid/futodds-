from __future__ import annotations

import json
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from decimal import Decimal
from pathlib import Path

import pytest

from futodds.scientific_lab.budget import BudgetExceededError, BudgetGuard
from futodds.scientific_lab.cache import ResponseCache
from futodds.scientific_lab.client import API_KEY_ENV, OpenRouterLabClient, redact_secrets
from futodds.scientific_lab.completeness import validate_science_tree
from futodds.scientific_lab.economics import EconomicPlanner

pytestmark = pytest.mark.hard

FAKE_KEY = "sk-or-v1-HARDTEST_FAKE_KEY_DO_NOT_STORE_abcdef0123456789"


def test_hard_cap_cannot_be_breached_under_concurrent_reservations(tmp_path):
    ledger = tmp_path / "ledger.json"
    BudgetGuard(ledger, max_spend_usd="5.00")  # create the ledger before the race
    # 50 workers each try to reserve $0.20 against a $5.00 cap → at most 25 succeed.
    workers = 50
    amount = Decimal("0.20")
    successes: list[str] = []
    refusals: list[str] = []
    lock = threading.Lock()

    def attempt(idx: int) -> str:
        guard = BudgetGuard(ledger, max_spend_usd="5.00")
        try:
            reservation = guard.reserve(amount, model_id="qwen/qwen3.7-flash", purpose=f"c{idx}")
            guard.commit(reservation, amount)
            return "ok"
        except BudgetExceededError:
            return "refuse"

    with ThreadPoolExecutor(max_workers=16) as pool:
        futures = [pool.submit(attempt, i) for i in range(workers)]
        for fut in as_completed(futures):
            result = fut.result()
            with lock:
                (successes if result == "ok" else refusals).append(result)

    # Re-open after all writers have finished.
    final = BudgetGuard(ledger, max_spend_usd="5.00").snapshot()
    assert len(successes) == 25
    assert len(refusals) == 25
    assert final["spent_usd"] == Decimal("5.00")
    assert final["reserved_usd"] == Decimal("0")
    assert final["available_usd"] == Decimal("0")
    # A further reservation must still be refused.
    with pytest.raises(BudgetExceededError):
        BudgetGuard(ledger, max_spend_usd="5.00").reserve("0.00000001", model_id="x", purpose="after")


def test_cache_prevents_duplicate_spend_on_repeated_paid_calls(tmp_path, routing, monkeypatch):
    monkeypatch.setenv(API_KEY_ENV, FAKE_KEY)
    cache = ResponseCache(tmp_path / "cache")
    guard = BudgetGuard(tmp_path / "ledger.json", max_spend_usd="5.00")
    transport_calls = {"n": 0}

    def transport(url, headers, data, timeout):
        transport_calls["n"] += 1
        # The transport sees only redacted headers from the client wrapper
        # when used as a hook? Client passes _safe_headers only to the hook.
        header_blob = json.dumps(headers)
        assert FAKE_KEY not in header_blob
        body = {
            "id": "fake-completion",
            "model": routing.tier1_primary.model_id,
            "choices": [{"message": {"role": "assistant", "content": "{\"ok\": true}"}}],
            "usage": {"prompt_tokens": 100, "completion_tokens": 80, "reasoning_tokens": 0},
        }
        return 200, json.dumps(body).encode("utf-8")

    client = OpenRouterLabClient(budget=guard, cache=cache, dry_run=False, transport=transport)
    messages = [{"role": "user", "content": "family batch: Poisson, Dixon-Coles"}]
    first = client.complete(
        model=routing.tier1_primary,
        messages=messages,
        input_tokens=2500,
        output_tokens=3000,
        purpose="hard-paid-once",
        execute_paid=True,
        dry_run=False,
    )
    assert first.paid is True
    assert first.cached is False
    assert first.actual_usd > Decimal("0")
    spent_after_first = guard.snapshot()["spent_usd"]
    assert spent_after_first == first.actual_usd
    assert transport_calls["n"] == 1
    assert client.paid_calls == 1

    second = client.complete(
        model=routing.tier1_primary,
        messages=messages,
        input_tokens=2500,
        output_tokens=3000,
        purpose="hard-paid-repeat",
        execute_paid=True,
        dry_run=False,
    )
    assert second.cached is True
    assert second.paid is False
    assert second.actual_usd == Decimal("0")
    assert guard.snapshot()["spent_usd"] == spent_after_first
    assert transport_calls["n"] == 1  # no second network call
    assert client.paid_calls == 1

    # Secret must not appear in ledger or cache artefacts.
    ledger_text = (tmp_path / "ledger.json").read_text(encoding="utf-8")
    assert FAKE_KEY not in ledger_text
    assert cache.contains_secret(FAKE_KEY) == []


def test_dry_run_makes_zero_network_calls_even_if_urlopen_is_patched(tmp_path, routing, monkeypatch):
    import urllib.request

    def boom(*args, **kwargs):
        raise AssertionError("urllib.request.urlopen must not be called in dry-run")

    monkeypatch.setattr(urllib.request, "urlopen", boom)
    monkeypatch.setenv(API_KEY_ENV, FAKE_KEY)
    cache = ResponseCache(tmp_path / "cache")
    guard = BudgetGuard(tmp_path / "ledger.json", max_spend_usd="5.00")
    client = OpenRouterLabClient(budget=guard, cache=cache, dry_run=True, transport=None)
    result = client.complete(
        model=routing.tier1_primary,
        messages=[{"role": "user", "content": "draft equations only"}],
        input_tokens=2500,
        output_tokens=3000,
        purpose="hard-dry-run",
        execute_paid=True,  # even if the paid flag is set, dry_run wins
    )
    assert result.dry_run is True
    assert result.paid is False
    assert result.actual_usd == Decimal("0")
    assert client.network_calls == 0
    assert client.paid_calls == 0
    assert guard.snapshot()["spent_usd"] == Decimal("0")


def test_zero_secret_leakage_in_logs_and_artifacts(tmp_path, routing, monkeypatch):
    monkeypatch.setenv(API_KEY_ENV, FAKE_KEY)
    cache = ResponseCache(tmp_path / "cache")
    guard = BudgetGuard(tmp_path / "ledger.json", max_spend_usd="5.00")

    def transport(url, headers, data, timeout):
        body = {
            "id": "fake",
            "choices": [{"message": {"content": "equation only"}}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 10},
        }
        return 200, json.dumps(body).encode("utf-8")

    client = OpenRouterLabClient(budget=guard, cache=cache, dry_run=False, transport=transport)
    client.complete(
        model=routing.tier1_primary,
        messages=[{"role": "user", "content": "no secrets in the prompt"}],
        input_tokens=100,
        output_tokens=100,
        purpose="hard-secret-scan",
        execute_paid=True,
        dry_run=False,
    )
    leaked: list[str] = []
    for path in tmp_path.rglob("*"):
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if FAKE_KEY in text:
            leaked.append(str(path))
        # redaction helper must also work on the file contents
        assert FAKE_KEY not in redact_secrets(text, FAKE_KEY)
    assert leaked == []


def test_all_511_slots_are_in_the_batch_plan_and_all_budget_sims(catalog, batch_plan, routing):
    ids = batch_plan.all_slot_ids()
    assert len(ids) == len(set(ids)) == 511
    planner = EconomicPlanner(catalog, batch_plan, routing)
    for sim in planner.all_simulations().values():
        assert len(sim.slot_ids) == 511
        assert sim.slot_ids == set(ids)
        assert sim.fits_cap is True


def test_completeness_validator_scans_all_511_and_blocks_empty_tree(tmp_path, batch_plan):
    science = tmp_path / "science"
    science.mkdir()
    slots = [slot for batch in batch_plan.batches for slot in batch.slots]
    assert len(slots) == 511
    report = validate_science_tree(science, slots)
    assert report.expected_slots == 511
    assert report.cards_found == 0
    assert report.certification_allowed is False
    assert report.blocker_count >= 511
    missing = {issue.slot_id for issue in report.blockers if issue.code == "missing_card"}
    assert missing == {slot.slot_id for slot in slots}


def test_unparseable_budget_ledger_is_not_reset(tmp_path):
    from futodds.scientific_lab.budget import BudgetConfigurationError

    ledger = tmp_path / "ledger.json"
    previous = b'{"spent_usd":'
    ledger.write_bytes(previous)
    with pytest.raises(BudgetConfigurationError, match="invalid budget ledger"):
        BudgetGuard(ledger)
    assert ledger.read_bytes() == previous
