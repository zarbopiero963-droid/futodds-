from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest

from futodds.scientific_lab.batching import plan_from_csv
from futodds.scientific_lab.budget import BudgetConfigurationError, BudgetExceededError, BudgetGuard
from futodds.scientific_lab.cache import ResponseCache
from futodds.scientific_lab.catalog import CatalogError, OpenRouterCatalog, raw_price_to_usd_per_1m
from futodds.scientific_lab.client import API_KEY_ENV, MissingAPIKeyError, OpenRouterLabClient, redact_secrets
from futodds.scientific_lab.completeness import validate_science_tree
from futodds.scientific_lab.consensus import (
    REGISTRY_FIELDS,
    ConsultantOpinion,
    compare_opinions,
    empty_registry_row,
    validate_registry_row,
)
from futodds.scientific_lab.documentation import (
    ConsultationRecord,
    ScienceTree,
    render_card_markdown,
    seed_card_row,
)
from futodds.scientific_lab.economics import EconomicPlanner
from futodds.scientific_lab.prompts import SYSTEM_PROMPT, build_messages

pytestmark = pytest.mark.fast

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


def test_live_catalog_prices_are_verbatim(catalog):
    assert len(catalog.models) == 470
    qwen = catalog.get("qwen/qwen3.7-flash")
    assert qwen.prompt_raw == "0.00000003"
    assert qwen.completion_raw == "0.00000013"
    assert qwen.prompt_usd_per_1m == Decimal("0.03")
    assert qwen.completion_usd_per_1m == Decimal("0.13")
    assert qwen.prompt_caching_supported is True
    r1 = catalog.get("deepseek/deepseek-r1-0528")
    assert r1.prompt_raw == "0.0000005"
    assert r1.completion_raw == "0.00000218"
    assert r1.prompt_usd_per_1m == Decimal("0.5")
    assert r1.completion_usd_per_1m == Decimal("2.18")
    free = catalog.get("nvidia/nemotron-3-ultra-550b-a55b:free")
    assert free.is_free
    assert free.prompt_usd_per_1m == Decimal("0")
    haiku = catalog.get("anthropic/claude-haiku-5.5")
    assert haiku.prompt_raw == "0.0000001"
    assert haiku.completion_raw == "0.0000005"
    # raw * 1e6 conversion helper
    assert raw_price_to_usd_per_1m("0.00000003") == Decimal("0.03")


def test_routing_table_uses_only_live_ids(catalog, routing):
    assert routing.tier0_primary.model_id == "nvidia/nemotron-3-ultra-550b-a55b:free"
    assert routing.tier1_primary.model_id == "qwen/qwen3.7-flash"
    assert routing.tier2_primary.model_id == "anthropic/claude-haiku-5.5"
    assert routing.tier3_primary.model_id == "deepseek/deepseek-r1-0528"
    # Tier 2 must be a different provider family from Tier 1.
    assert routing.tier2_primary.provider != routing.tier1_primary.provider
    for model in routing.all_selected():
        assert model.model_id in catalog.pricing
        assert catalog.get(model.model_id).prompt_raw == model.prompt_raw
    with pytest.raises(CatalogError):
        catalog.get("this-model-does-not-exist/anywhere")


def test_batch_plan_covers_all_511_slots_once(batch_plan):
    ids = batch_plan.all_slot_ids()
    assert batch_plan.slot_count == 511
    assert len(ids) == 511
    assert len(set(ids)) == 511
    counts = batch_plan.coverage_counts()
    assert counts["family_MATH_CALCULATION"] == 327
    assert counts["family_INDICATOR"] == 97
    assert counts["family_PROBABILISTIC_ENGINE"] == 30
    assert counts["family_SCIENTIFIC_COMPONENT"] == 57
    assert counts["status_UNRESOLVED"] == 44
    assert counts["status_IMPLEMENTED"] == 136
    assert counts["status_CATALOGUED"] == 331
    unresolved = [b for b in batch_plan.batches if b.contains_unresolved]
    assert all(b.kind == "unresolved_batch" for b in unresolved)
    assert all(b.size <= 3 for b in unresolved)
    assert sum(b.size for b in unresolved) == 44
    assert all(b.size <= 5 for b in batch_plan.batches_of_kind("engine_batch"))
    assert all(b.size <= 6 for b in batch_plan.batches_of_kind("scientific_batch"))
    assert all(5 <= b.size <= 12 or b.size < 5 for b in batch_plan.batches_of_kind("standard_batch"))


def test_budget_guard_refuses_to_exceed_cap(tmp_path):
    guard = BudgetGuard(tmp_path / "ledger.json", max_spend_usd="5.00")
    reservation = guard.reserve("4.80", model_id="qwen/qwen3.7-flash", purpose="test")
    guard.commit(reservation, "4.80")
    with pytest.raises(BudgetExceededError) as exc:
        guard.reserve("0.21", model_id="qwen/qwen3.7-flash", purpose="overflow")
    assert exc.value.cap == Decimal("5.00")
    snap = guard.snapshot()
    assert snap["spent_usd"] == Decimal("4.80")
    assert snap["reserved_usd"] == Decimal("0")
    assert snap["available_usd"] == Decimal("0.20")
    # Automatic cap raise is refused.
    with pytest.raises(BudgetConfigurationError):
        BudgetGuard(tmp_path / "ledger.json", max_spend_usd="9.00")


def test_cache_and_dry_run_client_make_zero_network_calls(tmp_path, routing):
    cache = ResponseCache(tmp_path / "cache")
    guard = BudgetGuard(tmp_path / "ledger.json", max_spend_usd="5.00")
    calls = {"n": 0}

    def transport(url, headers, data, timeout):
        calls["n"] += 1
        raise AssertionError("transport must not be called in dry-run")

    client = OpenRouterLabClient(budget=guard, cache=cache, dry_run=True, transport=transport)
    messages = [{"role": "user", "content": "Poisson pmf for lambda=1.5"}]
    first = client.complete(
        model=routing.tier1_primary,
        messages=messages,
        input_tokens=2500,
        output_tokens=3000,
        purpose="unit-dry-run",
        execute_paid=False,
    )
    assert first.dry_run is True
    assert first.paid is False
    assert first.cached is False
    assert first.actual_usd == Decimal("0")
    assert client.network_calls == 0
    assert calls["n"] == 0
    # Populate cache as if a previous approved call had stored a reply.
    cache.put(
        model_id=routing.tier1_primary.model_id,
        messages=messages,
        response={"id": "cached"},
        tokens={"input": 10, "output": 10, "reasoning": 0},
        cost_usd="0.00000100",
    )
    second = client.complete(
        model=routing.tier1_primary,
        messages=messages,
        input_tokens=2500,
        output_tokens=3000,
        purpose="unit-cache",
        execute_paid=False,
    )
    assert second.cached is True
    assert second.actual_usd == Decimal("0")
    assert second.paid is False
    assert calls["n"] == 0
    assert guard.snapshot()["spent_usd"] == Decimal("0")


def test_paid_gate_requires_env_key_and_never_logs_it(tmp_path, routing, monkeypatch):
    cache = ResponseCache(tmp_path / "cache")
    guard = BudgetGuard(tmp_path / "ledger.json", max_spend_usd="5.00")
    client = OpenRouterLabClient(budget=guard, cache=cache, dry_run=False)
    monkeypatch.delenv(API_KEY_ENV, raising=False)
    with pytest.raises(MissingAPIKeyError):
        client.complete(
            model=routing.tier1_primary,
            messages=[{"role": "user", "content": "x"}],
            input_tokens=100,
            output_tokens=100,
            purpose="no-key",
            execute_paid=True,
            dry_run=False,
        )
    secret = "sk-or-v1-UNITTESTSECRETVALUE_9f3a2b1c0d"
    assert "[REDACTED_SECRET]" in redact_secrets(f"Authorization: Bearer {secret}", secret)
    assert secret not in redact_secrets(f"Authorization: Bearer {secret}", secret)


def test_three_budget_simulations_cover_511_and_fit_caps(catalog, batch_plan, routing):
    planner = EconomicPlanner(catalog, batch_plan, routing)
    sims = planner.all_simulations()
    assert sims["sim_1usd"].fits_cap and sims["sim_1usd"].estimated_usd <= Decimal("1.00")
    assert sims["sim_3usd"].fits_cap and sims["sim_3usd"].estimated_usd <= Decimal("3.00")
    assert sims["sim_5usd"].fits_cap and sims["sim_5usd"].estimated_usd <= Decimal("5.00")
    assert sims["sim_5usd_x2_sensitivity"].fits_cap
    assert sims["sim_5usd_x2_sensitivity"].estimated_usd <= Decimal("5.00")
    for sim in sims.values():
        assert len(sim.slot_ids) == 511
        assert sim.covers_all_511 if hasattr(sim, "covers_all_511") else True
        assert sim.request_count > 0
    # Exact expected totals from the live snapshot (locked by SHA in the plan).
    assert sims["sim_1usd"].estimated_usd == Decimal("0.12608700")
    assert sims["sim_3usd"].estimated_usd == Decimal("0.39947700")
    assert sims["sim_5usd"].estimated_usd == Decimal("1.94085700")
    assert sims["sim_5usd_x2_sensitivity"].estimated_usd == Decimal("3.88171400")


def test_registry_schema_and_consensus_escalation():
    row = empty_registry_row("1", "Poisson")
    assert validate_registry_row(row) == []
    for field in REGISTRY_FIELDS:
        assert field in row
    agree = compare_opinions(
        [
            ConsultantOpinion(model_id="a", slot_id="1", equation="P(X=k)=e^{-\\lambda}\\lambda^k/k!", variables=["k", "lambda"]),
            ConsultantOpinion(model_id="b", slot_id="1", equation="P(X=k) = e^{-λ} λ^k / k!", variables=["k", "lambda"]),
        ],
        current_highest_tier=1,
    )
    assert agree.agreed is True
    assert agree.escalate_to_tier is None
    diverge = compare_opinions(
        [
            ConsultantOpinion(model_id="a", slot_id="1", equation="poisson", variables=["k"]),
            ConsultantOpinion(model_id="b", slot_id="1", equation="binomial", variables=["n", "p"]),
        ],
        current_highest_tier=1,
    )
    assert diverge.agreed is False
    assert diverge.escalate_to_tier == 2
    unresolved = compare_opinions(
        [ConsultantOpinion(model_id="a", slot_id="108", equation="", formula_class="STILL_UNRESOLVED")],
        unresolved=True,
    )
    assert unresolved.escalate_to_tier == 3
    assert any("not a mathematical proof" in note.lower() for note in agree.notes)


def test_theory_prompts_forbid_python_and_datasets(batch_plan):
    assert "must NOT" in SYSTEM_PROMPT or "must not" in SYSTEM_PROMPT.lower()
    assert "Python" in SYSTEM_PROMPT
    batch = batch_plan.batches[0]
    messages = build_messages(batch, research_goal="theory draft")
    blob = " ".join(m["content"] for m in messages)
    assert "no Python" in blob or "NOT" in blob
    assert "datasets" in blob.lower() or "dataset" in SYSTEM_PROMPT.lower()


def test_completeness_validator_blocks_incomplete_and_unidentified(tmp_path, batch_plan):
    tree = ScienceTree(tmp_path / "science")
    tree.initialize()
    slots = list(batch_plan.batches[0].slots)[:2] + [
        slot for batch in batch_plan.batches if batch.contains_unresolved for slot in batch.slots
    ][:1]
    # Write only the first slot as a complete uncertified card.
    slot = slots[0]
    row = seed_card_row(slot)
    tree.write_card(slot, row, markdown=render_card_markdown(slot, row))
    report = validate_science_tree(tree.science, slots)
    assert report.certification_allowed is False
    assert report.documentation_complete is False
    assert report.to_dict()["scientific_certification_claimed"] is False
    assert report.cards_found == 1
    assert any(issue.code == "missing_card" for issue in report.blockers)
    # Certifying an UNRESOLVED slot is a blocker even if a card exists.
    unresolved = slots[-1]
    bad = seed_card_row(unresolved)
    bad["certification_state"] = "SCIENTIFICALLY_VALIDATED"
    bad["equation"] = "invented"
    bad["verified_scientific_sources"] = [{"doi": "10.1234/example"}]
    bad["scientific_resolution"] = "guess"
    tree.write_card(unresolved, bad, markdown=render_card_markdown(unresolved, bad))
    report2 = validate_science_tree(tree.science, [unresolved])
    assert any(issue.code == "unidentified_certified" for issue in report2.blockers)


def test_consultation_record_redacts_secrets(tmp_path):
    tree = ScienceTree(tmp_path / "science")
    secret = "sk-or-v1-LEAKME_PLEASE_123456789"
    record = ConsultationRecord(
        consultation_id="c1",
        batch_id="b1",
        slot_ids=["1"],
        model_id="qwen/qwen3.7-flash",
        model_name="Qwen",
        consulted_at_utc="2026-11-30T15:51:04+00:00",
        consulted_at_europe_rome="2026-11-30T16:51:04+01:00",
        prompt=[{"role": "user", "content": f"do not store {secret}"}],
        raw_response={"text": secret},
        tokens={"input": 1, "output": 1, "reasoning": 0},
        actual_cost_usd="0",
        cache_fingerprint="abc",
    )
    path = tree.write_consultation(record, extra_secret=secret)
    text = path.read_text(encoding="utf-8")
    assert secret not in text
    assert "sk-or-v1-LEAKME" not in text


REPO_ROOT = Path(__file__).resolve().parents[2]


def test_official_catalog_is_the_511_slot_source_not_the_fixture():
    from futodds.scientific_lab.batching import load_official_catalog, load_slots

    official = REPO_ROOT / "src" / "futodds" / "science" / "data" / "catalog_511.json"
    fixture = FIXTURES / "SCIENTIFIC_TRACEABILITY.csv"
    assert official.is_file()
    slots = load_official_catalog(REPO_ROOT)
    via_json = load_slots(official)
    via_status = load_slots(REPO_ROOT / "docs" / "catalog_511_status.json")
    via_registry = load_slots(REPO_ROOT / "docs" / "science" / "MASTER_SCIENTIFIC_FORMULA_REGISTRY.csv")
    assert [s.slot_id for s in slots] == [s.slot_id for s in via_json] == [s.slot_id for s in via_status] == [s.slot_id for s in via_registry]
    assert len(slots) == 511
    counts = {}
    for slot in slots:
        counts[slot.technical_status] = counts.get(slot.technical_status, 0) + 1
    # Batch 3 (t460u) moves CATALOGUED slots to IMPLEMENTED progressively;
    # the loader must agree with the official catalog counts, the 44
    # UNRESOLVED never change and IMPLEMENTED + CATALOGUED stays 467.
    import json as _json

    official_counts = _json.loads(official.read_text(encoding="utf-8"))["counts"]["by_status"]
    assert counts == official_counts
    assert counts["UNRESOLVED"] == 44
    assert counts["IMPLEMENTED"] + counts.get("CATALOGUED", 0) == 467
    assert counts["IMPLEMENTED"] >= 273
    fixture_slots = load_slots(fixture)
    assert len(fixture_slots) == 511
    # The fixture remains usable for isolated planner tests, but the validator
    # default and official loader must not depend on it as the catalog of record.
    assert official.resolve() != fixture.resolve()


def test_documentation_completeness_is_not_scientific_certification(tmp_path, batch_plan):
    from futodds.scientific_lab.completeness import CompletenessReport

    empty = CompletenessReport(expected_slots=511, cards_found=511, blockers=[], warnings=[])
    assert empty.ok is True
    assert empty.documentation_complete is True
    assert empty.certification_allowed is False
    payload = empty.to_dict()
    assert payload["documentation_complete"] is True
    assert payload["scientific_certification_claimed"] is False
    assert payload["certification_allowed"] is False

    validator = (REPO_ROOT / "scripts" / "validate_scientific_completeness.py").read_text(encoding="utf-8")
    assert "DOCUMENTATION COMPLETENESS PASS" in validator
    assert "CERTIFICATION GATE: PASS" not in validator
    assert "This is not a scientific certification" in validator
    assert "src/futodds/science/data/catalog_511.json" in validator
    assert "tests/fixtures/SCIENTIFIC_TRACEABILITY.csv" not in validator.split("default=")[1][:500]
