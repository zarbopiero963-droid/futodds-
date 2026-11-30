"""Exact cost estimator and the three official budget simulations.

Simulations (owner mandate t445u):
  * $1 — model testing and formula quality verification
  * $3 — massive mathematical research of all 511 slots with economical models
  * $5 — maximum theoretical coverage with selective premium reviews and
    multi-AI consensus on complex, ambiguous, and UNRESOLVED slots

Every model ID and price is taken from a live OpenRouter catalog snapshot.
Estimates assume theory-only consultant prompts (equations, variables,
methodologies, sources/DOIs, applicability, numeric examples). No Python
code, tests, datasets, or training tokens are sent to OpenRouter.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from decimal import ROUND_HALF_UP, ROUND_UP, Decimal
from typing import Any, Iterable

from futodds.scientific_lab.batching import (
    REASONING_TOKENS_BY_TIER,
    Batch,
    BatchPlan,
)
from futodds.scientific_lab.catalog import ModelPricing, OpenRouterCatalog, RoutingTable

DEFAULT_CAPS = {
    "sim_1usd": Decimal("1.00"),
    "sim_3usd": Decimal("3.00"),
    "sim_5usd": Decimal("5.00"),
}

MONEY = Decimal("0.00000001")
CENTS = Decimal("0.01")


def _q(value: Decimal) -> Decimal:
    return value.quantize(MONEY, rounding=ROUND_UP)


def _cents(value: Decimal) -> Decimal:
    return value.quantize(CENTS, rounding=ROUND_HALF_UP)


def tokens_for(batch: Batch, model: ModelPricing, *, tier: int, token_multiplier: int = 1) -> tuple[int, int, int]:
    budget = dict(batch.token_budget)
    inp = int(budget.get("input", 2500)) * token_multiplier
    out = int(budget.get("output", 3000)) * token_multiplier
    # Bill reasoning tokens only when the live catalog lists internal_reasoning.
    planned_reason = int(budget.get("reasoning", 0)) * token_multiplier
    if model.internal_reasoning_usd_per_1m is None:
        reason = 0
    else:
        reason = max(planned_reason, REASONING_TOKENS_BY_TIER.get(tier, 0) * token_multiplier)
    return inp, out, reason


def batch_cost(
    batch: Batch,
    model: ModelPricing,
    *,
    tier: int,
    token_multiplier: int = 1,
) -> tuple[Decimal, dict[str, int]]:
    inp, out, reason = tokens_for(batch, model, tier=tier, token_multiplier=token_multiplier)
    cost = _q(model.estimate_cost_usd(inp, out, reason))
    return cost, {"input": inp, "output": out, "reasoning": reason}


@dataclass
class PlannedRequest:
    batch_id: str
    kind: str
    slot_count: int
    slot_ids: tuple[str, ...]
    tier: int
    model_id: str
    role: str
    tokens: dict[str, int]
    cost_usd: Decimal

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["cost_usd"] = format(self.cost_usd, "f")
        payload["slot_ids"] = list(self.slot_ids)
        return payload


@dataclass
class BudgetSimulation:
    name: str
    title: str
    cap_usd: Decimal
    description: str
    requests: list[PlannedRequest] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    @property
    def request_count(self) -> int:
        return len(self.requests)

    @property
    def slot_ids(self) -> set[str]:
        ids: set[str] = set()
        for item in self.requests:
            ids.update(item.slot_ids)
        return ids

    @property
    def estimated_usd(self) -> Decimal:
        return _q(sum((item.cost_usd for item in self.requests), Decimal("0")))

    @property
    def headroom_usd(self) -> Decimal:
        return _q(self.cap_usd - self.estimated_usd)

    @property
    def fits_cap(self) -> bool:
        return self.estimated_usd <= self.cap_usd

    @property
    def tokens_total(self) -> dict[str, int]:
        totals = {"input": 0, "output": 0, "reasoning": 0}
        for item in self.requests:
            for key in totals:
                totals[key] += int(item.tokens.get(key, 0))
        return totals

    def requests_by_tier(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for item in self.requests:
            key = f"tier{item.tier}"
            counts[key] = counts.get(key, 0) + 1
        return counts

    def cost_by_tier(self) -> dict[str, str]:
        costs: dict[str, Decimal] = {}
        for item in self.requests:
            key = f"tier{item.tier}"
            costs[key] = costs.get(key, Decimal("0")) + item.cost_usd
        return {key: format(_q(value), "f") for key, value in sorted(costs.items())}

    def cost_by_model(self) -> dict[str, str]:
        costs: dict[str, Decimal] = {}
        for item in self.requests:
            costs[item.model_id] = costs.get(item.model_id, Decimal("0")) + item.cost_usd
        return {key: format(_q(value), "f") for key, value in sorted(costs.items())}

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "title": self.title,
            "cap_usd": format(self.cap_usd, "f"),
            "estimated_usd": format(self.estimated_usd, "f"),
            "estimated_usd_rounded": format(_cents(self.estimated_usd), "f"),
            "headroom_usd": format(self.headroom_usd, "f"),
            "fits_cap": self.fits_cap,
            "request_count": self.request_count,
            "unique_slots_covered": len(self.slot_ids),
            "covers_all_511": len(self.slot_ids) == 511,
            "requests_by_tier": self.requests_by_tier(),
            "cost_by_tier": self.cost_by_tier(),
            "cost_by_model": self.cost_by_model(),
            "tokens_total": self.tokens_total,
            "description": self.description,
            "notes": list(self.notes),
            "requests": [item.to_dict() for item in self.requests],
        }


def _add(
    simulation: BudgetSimulation,
    batch: Batch,
    model: ModelPricing,
    *,
    tier: int,
    role: str,
    token_multiplier: int = 1,
) -> PlannedRequest:
    cost, tokens = batch_cost(batch, model, tier=tier, token_multiplier=token_multiplier)
    request = PlannedRequest(
        batch_id=batch.batch_id,
        kind=batch.kind,
        slot_count=batch.size,
        slot_ids=batch.slot_ids,
        tier=tier,
        model_id=model.model_id,
        role=role,
        tokens=tokens,
        cost_usd=cost,
    )
    simulation.requests.append(request)
    return request


class EconomicPlanner:
    def __init__(self, catalog: OpenRouterCatalog, plan: BatchPlan, routing: RoutingTable | None = None) -> None:
        self.catalog = catalog
        self.plan = plan
        self.routing = routing or catalog.select_routing_table()
        self.t0 = self.routing.tier0_primary
        self.t1 = self.routing.tier1_primary
        self.t2 = self.routing.tier2_primary
        self.t3 = self.routing.tier3_primary
        # Selective premium arbiter for the $5 simulation: prefer Claude
        # Sonnet 5.5 when present, otherwise the first non-primary Tier 3 alt.
        self.premium = self._pick_premium()

    def _pick_premium(self) -> ModelPricing:
        preferred = (
            "anthropic/claude-sonnet-5.5",
            "google/gemini-2.5-pro",
            "x-ai/grok-4.7",
        )
        for mid in preferred:
            try:
                model = self.catalog.get(mid)
            except Exception:
                continue
            if model.is_alias or model.is_batch or model.is_free:
                continue
            return model
        alts = [m for m in self.routing.tier3_alternates if m.model_id != self.t3.model_id]
        if alts:
            return alts[0]
        return self.t3

    def simulation_1usd(self) -> BudgetSimulation:
        sim = BudgetSimulation(
            name="sim_1usd",
            title="$1 max — model testing and formula quality verification",
            cap_usd=DEFAULT_CAPS["sim_1usd"],
            description=(
                "Under a $1.00 hard cap, draft the theoretical cards of all 511 "
                "slots with the Tier 1 economical workhorse, reuse the permanent "
                "cache, and spend a small paid quality-verification sample on "
                "Tier 2 (independent family) and Tier 3 (reasoner) covering every "
                "mathematical family plus a focused UNRESOLVED subset. Free Tier 0 "
                "models may be tried first at $0 but are not relied upon for the "
                "budgeted total. Scope is theory only: no Python, tests, datasets, "
                "or training via OpenRouter."
            ),
        )
        # Official budgeted first pass: all 78 batches on Tier 1 (covers 511).
        for batch in self.plan.batches:
            _add(sim, batch, self.t1, tier=1, role="first_pass_theory_draft")
        # Quality verification sample on Tier 2: one batch per kind, preferring
        # diverse families (all engine + a few standard + scientific).
        t2_sample = self._quality_sample(max_standard=4, max_engine=3, max_scientific=3, max_unresolved=0)
        for batch in t2_sample:
            _add(sim, batch, self.t2, tier=2, role="quality_verification_second_opinion")
        # Tier 3 quality sample: 5 UNRESOLVED batches + 2 complex engine/scientific.
        t3_unresolved = [b for b in self.plan.batches if b.contains_unresolved][:5]
        t3_complex = [b for b in self.plan.batches if b.kind in {"engine_batch", "scientific_batch"}][:2]
        seen = set()
        for batch in t3_unresolved + t3_complex:
            if batch.batch_id in seen:
                continue
            seen.add(batch.batch_id)
            _add(sim, batch, self.t3, tier=3, role="quality_verification_premium_sample")
        sim.notes.extend(
            [
                "Free Tier 0 may be attempted first for the same prompts (cost $0) "
                f"using {self.t0.model_id}; paid Tier 1 is the budgeted fallback "
                "because free endpoints have rate limits and are not guaranteed.",
                "This $1 simulation already covers theoretical drafting of all 511 "
                "slots on the economical workhorse, plus a cross-family quality sample.",
                "UNIT/HARD/REAL DATA tests, Python implementations, and predictive "
                "certification remain Grok's responsibility and are not billed here.",
            ]
        )
        return sim

    def simulation_3usd(self) -> BudgetSimulation:
        sim = BudgetSimulation(
            name="sim_3usd",
            title="$3 max — massive mathematical research of all 511 slots with economical models",
            cap_usd=DEFAULT_CAPS["sim_3usd"],
            description=(
                "Under a $3.00 hard cap, run a complete economical research pass "
                "over all 511 slots: Tier 1 first draft of every family batch, "
                "Tier 2 independent second opinion on every non-trivial batch, "
                "and Tier 3 (DeepSeek R1 class) arbitration on all 44 UNRESOLVED "
                "slots plus an assumed 20% major-divergence escalation among other "
                "non-trivial batches. Premium frontier models are not used. Scope "
                "is theory only."
            ),
        )
        non_unresolved_nontrivial: list[Batch] = []
        for batch in self.plan.batches:
            _add(sim, batch, self.t1, tier=1, role="first_pass_theory_draft")
            if batch.is_nontrivial:
                _add(sim, batch, self.t2, tier=2, role="independent_second_opinion")
                if batch.contains_unresolved:
                    _add(sim, batch, self.t3, tier=3, role="unresolved_arbiter")
                else:
                    non_unresolved_nontrivial.append(batch)
        # Deterministic 20% divergence escalation (every 5th batch, plus first).
        escalated = [b for i, b in enumerate(non_unresolved_nontrivial) if i % 5 == 0]
        for batch in escalated:
            _add(sim, batch, self.t3, tier=3, role="divergence_escalation")
        sim.notes.extend(
            [
                f"Assumed divergence escalation: {len(escalated)} of "
                f"{len(non_unresolved_nontrivial)} non-unresolved non-trivial "
                "batches (deterministic 20% sample, every 5th batch).",
                "Multi-AI consensus is evidence, not a mathematical proof, and "
                "does not by itself confer SCIENTIFICALLY_VALIDATED status.",
                "If actual divergences exceed the 20% assumption, unused $3 "
                "headroom can absorb additional Tier 3 calls; the BudgetGuard "
                "will hard-refuse anything beyond the cap.",
            ]
        )
        return sim

    def simulation_5usd(self, *, token_multiplier: int = 1) -> BudgetSimulation:
        title = "$5 max — maximum theoretical coverage with selective premium reviews and multi-AI consensus"
        if token_multiplier != 1:
            title += f" (token budget ×{token_multiplier} sensitivity)"
        sim = BudgetSimulation(
            name="sim_5usd" if token_multiplier == 1 else f"sim_5usd_x{token_multiplier}",
            title=title,
            cap_usd=DEFAULT_CAPS["sim_5usd"],
            description=(
                "Under the $5.00 experimental hard cap, maximise theoretical "
                "coverage of all 511 slots: economical Tier 1 drafts everywhere, "
                "Tier 2 consensus on every non-trivial batch, Tier 3 reasoner on "
                "all 44 UNRESOLVED slots and a 25% divergence set, plus selective "
                "premium reviews (Claude Sonnet 5.5 class when present in the "
                "live catalog) on UNRESOLVED, probabilistic engines, advanced "
                "scientific components, and a small standard-complex subset. "
                "Scope is theory only."
            ),
        )
        standard_nontrivial: list[Batch] = []
        other_nontrivial: list[Batch] = []
        for batch in self.plan.batches:
            _add(sim, batch, self.t1, tier=1, role="first_pass_theory_draft", token_multiplier=token_multiplier)
            if batch.is_nontrivial:
                _add(sim, batch, self.t2, tier=2, role="independent_second_opinion", token_multiplier=token_multiplier)
                if batch.contains_unresolved or batch.kind in {"engine_batch", "scientific_batch"}:
                    other_nontrivial.append(batch)
                else:
                    standard_nontrivial.append(batch)
        # Tier 3 reasoner: all UNRESOLVED + 25% of remaining non-trivial.
        remaining = [b for b in self.plan.batches if b.is_nontrivial and not b.contains_unresolved]
        divergences = [b for i, b in enumerate(remaining) if i % 4 == 0]
        for batch in self.plan.batches:
            if batch.contains_unresolved:
                _add(sim, batch, self.t3, tier=3, role="unresolved_arbiter", token_multiplier=token_multiplier)
        for batch in divergences:
            _add(sim, batch, self.t3, tier=3, role="divergence_escalation", token_multiplier=token_multiplier)
        # Selective premium reviews: all unresolved + engines + scientific +
        # 10% of standard non-trivial (every 10th).
        premium_standard = [b for i, b in enumerate(standard_nontrivial) if i % 10 == 0]
        premium_batches = [
            b for b in self.plan.batches if b.contains_unresolved or b.kind in {"engine_batch", "scientific_batch"}
        ] + premium_standard
        seen: set[str] = set()
        for batch in premium_batches:
            if batch.batch_id in seen:
                continue
            seen.add(batch.batch_id)
            _add(
                sim,
                batch,
                self.premium,
                tier=3,
                role="selective_premium_review",
                token_multiplier=token_multiplier,
            )
        sim.notes.extend(
            [
                f"Premium reviewer model (live catalog): {self.premium.model_id}.",
                f"Premium reviews: {len(seen)} batches (all UNRESOLVED, all "
                f"engine and scientific, plus {len(premium_standard)} standard "
                "non-trivial).",
                f"Divergence set: {len(divergences)} of {len(remaining)} "
                "non-unresolved non-trivial batches (deterministic 25%).",
                "A 2× token-budget sensitivity is reported separately; the "
                "BudgetGuard still hard-stops at $5.00 with no automatic override.",
                "Consensus is not a mathematical proof.",
            ]
        )
        return sim

    def _quality_sample(
        self,
        *,
        max_standard: int,
        max_engine: int,
        max_scientific: int,
        max_unresolved: int,
    ) -> list[Batch]:
        selected: list[Batch] = []
        counts = {"standard_batch": 0, "engine_batch": 0, "scientific_batch": 0, "unresolved_batch": 0}
        limits = {
            "standard_batch": max_standard,
            "engine_batch": max_engine,
            "scientific_batch": max_scientific,
            "unresolved_batch": max_unresolved,
        }
        # Diversify by category: take the first batch of each category up to caps.
        seen_categories: set[tuple[str, str]] = set()
        for batch in self.plan.batches:
            if counts[batch.kind] >= limits[batch.kind]:
                continue
            key = (batch.kind, batch.category)
            if key in seen_categories:
                continue
            seen_categories.add(key)
            selected.append(batch)
            counts[batch.kind] += 1
        return selected

    def all_simulations(self) -> dict[str, BudgetSimulation]:
        return {
            "sim_1usd": self.simulation_1usd(),
            "sim_3usd": self.simulation_3usd(),
            "sim_5usd": self.simulation_5usd(token_multiplier=1),
            "sim_5usd_x2_sensitivity": self.simulation_5usd(token_multiplier=2),
        }

    def unit_cost_table(self, models: Iterable[ModelPricing], *, input_tokens: int, output_tokens: int, reasoning_tokens: int = 0) -> list[dict[str, Any]]:
        rows = []
        for model in models:
            reason = reasoning_tokens if model.internal_reasoning_usd_per_1m is not None else 0
            cost = _q(model.estimate_cost_usd(input_tokens, output_tokens, reason))
            rows.append(
                {
                    "model_id": model.model_id,
                    "name": model.name,
                    "prompt_usd_per_1m": format(model.prompt_usd_per_1m, "f"),
                    "completion_usd_per_1m": format(model.completion_usd_per_1m, "f"),
                    "internal_reasoning_usd_per_1m": (
                        format(model.internal_reasoning_usd_per_1m, "f")
                        if model.internal_reasoning_usd_per_1m is not None
                        else None
                    ),
                    "input_tokens": input_tokens,
                    "output_tokens": output_tokens,
                    "reasoning_tokens": reason,
                    "cost_usd": format(cost, "f"),
                }
            )
        return rows
