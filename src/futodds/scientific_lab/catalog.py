"""Live OpenRouter model catalog parser and dynamic 4-tier selector.

Every model ID and every price in a RoutingTable is copied verbatim from
the public catalog JSON. This module never fabricates an ID or a price.
If a preferred model is absent, a documented fallback rule selects the
next eligible model that is actually present in the supplied catalog.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from decimal import Decimal
from pathlib import Path
from typing import Any, Iterable, Mapping

# OpenRouter documents pricing as USD per token (string floats).
TOKENS_PER_MILLION = Decimal("1000000")

# Preferred IDs, in descending preference. Used only when present in the
# live catalog — never invented if missing.
TIER0_PREFERRED = (
    "nvidia/nemotron-3-ultra-550b-a55b:free",
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
    "google/gemma-4-31b-it:free",
    "google/gemma-4-26b-a4b-it:free",
    "baidu/ernie-5.5-flash-preview:free",
    "nvidia/nemotron-3.5-lightning:free",
    "google/gemma-4-31b-it:free",
)

TIER1_PREFERRED = (
    "qwen/qwen3.7-flash",
    "z-ai/glm-5.3-flash",
    "deepseek/deepseek-v4-flash",
    "openai/gpt-oss-120b",
    "openai/gpt-5-nano",
    "google/gemini-2.5-flash-lite",
)

TIER2_PREFERRED = (
    "anthropic/claude-haiku-5.5",
    "google/gemini-2.5-flash",
    "deepseek/deepseek-v3.2",
    "openai/gpt-5-mini",
    "mistralai/mistral-small-2603",
    "x-ai/grok-4.20",
)

TIER3_PREFERRED = (
    "deepseek/deepseek-r1-0528",
    "google/gemini-2.5-pro",
    "anthropic/claude-sonnet-5.5",
    "x-ai/grok-4.7",
    "qwen/qwen3.7-max",
    "anthropic/claude-opus-4.8",
)

MAJOR_FAMILIES = (
    "openai",
    "google",
    "anthropic",
    "deepseek",
    "qwen",
    "x-ai",
    "mistralai",
)

NON_TEXT_ID_MARKERS = (
    "lyria",
    "sora",
    "veo",
    "imagen",
    "dall-e",
    "gpt-image",
    "gpt-5-image",
    "gpt-5.4-image",
    "gpt-audio",
    "whisper",
    "tts",
    "embedding",
    "embed-",
    "/embed",
    "moderation",
)

# Router sentinels in the catalog use large negative per-token prices.
SENTINEL_PRICE_THRESHOLD = Decimal("0")


class CatalogError(RuntimeError):
    """The catalog is missing, empty, or a required lookup failed."""


def raw_price_to_usd_per_1m(raw: str | None) -> Decimal | None:
    """Convert a catalog per-token USD string to USD per 1M tokens."""
    if raw is None or raw == "":
        return None
    value = Decimal(str(raw))
    return value * TOKENS_PER_MILLION


def provider_family(model_id: str) -> str:
    mid = model_id[1:] if model_id.startswith("~") else model_id
    return mid.split("/", 1)[0]


def _is_textish(record: Mapping[str, Any]) -> bool:
    mid = str(record.get("id") or "").lower()
    if any(marker in mid for marker in NON_TEXT_ID_MARKERS):
        return False
    architecture = record.get("architecture") or {}
    outputs = architecture.get("output_modalities") or []
    if outputs and "text" not in outputs:
        return False
    return True


@dataclass(frozen=True)
class ModelPricing:
    """Exact catalog prices plus derived USD-per-1M figures."""

    model_id: str
    name: str
    context_length: int | None
    prompt_raw: str
    completion_raw: str
    internal_reasoning_raw: str | None
    input_cache_read_raw: str | None
    input_cache_write_raw: str | None
    prompt_usd_per_1m: Decimal
    completion_usd_per_1m: Decimal
    internal_reasoning_usd_per_1m: Decimal | None
    input_cache_read_usd_per_1m: Decimal | None
    input_cache_write_usd_per_1m: Decimal | None
    prompt_caching_supported: bool
    is_free: bool
    is_batch: bool
    is_alias: bool
    provider: str
    reasoning_metadata: dict[str, Any] | None
    supports_reasoning_parameter: bool
    pricing_overrides: list[Any] = field(default_factory=list)

    def estimate_cost_usd(
        self,
        input_tokens: int,
        output_tokens: int,
        reasoning_tokens: int = 0,
        cached_input_tokens: int = 0,
    ) -> Decimal:
        """Point estimate using base (non-override) prices.

        Cached input tokens, when provided, are billed at the cache-read
        rate when the catalog lists one; otherwise they are billed at the
        prompt rate. Remaining input tokens use the prompt rate.
        Reasoning tokens are billed only when the catalog lists
        ``internal_reasoning``; otherwise they are treated as already
        included in the completion budget (not double-counted).
        """
        if input_tokens < 0 or output_tokens < 0 or reasoning_tokens < 0:
            raise ValueError("token counts must be non-negative")
        cached = min(max(cached_input_tokens, 0), input_tokens)
        uncached = input_tokens - cached
        cost = Decimal(uncached) * self.prompt_usd_per_1m / TOKENS_PER_MILLION
        if cached:
            cache_rate = (
                self.input_cache_read_usd_per_1m
                if self.input_cache_read_usd_per_1m is not None
                else self.prompt_usd_per_1m
            )
            cost += Decimal(cached) * cache_rate / TOKENS_PER_MILLION
        cost += Decimal(output_tokens) * self.completion_usd_per_1m / TOKENS_PER_MILLION
        if reasoning_tokens and self.internal_reasoning_usd_per_1m is not None:
            cost += (
                Decimal(reasoning_tokens)
                * self.internal_reasoning_usd_per_1m
                / TOKENS_PER_MILLION
            )
        return cost

    def to_public_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        for key, value in list(payload.items()):
            if isinstance(value, Decimal):
                payload[key] = format(value, "f")
            elif value is None:
                continue
        return payload


@dataclass(frozen=True)
class RoutingTable:
    """Smart 4-tier dynamic routing built exclusively from live catalog rows."""

    tier0_primary: ModelPricing
    tier0_alternates: tuple[ModelPricing, ...]
    tier1_primary: ModelPricing
    tier1_alternates: tuple[ModelPricing, ...]
    tier2_primary: ModelPricing
    tier2_alternates: tuple[ModelPricing, ...]
    tier3_primary: ModelPricing
    tier3_alternates: tuple[ModelPricing, ...]
    catalog_sha256: str | None = None
    selection_notes: tuple[str, ...] = ()

    def model_for_tier(self, tier: int) -> ModelPricing:
        mapping = {
            0: self.tier0_primary,
            1: self.tier1_primary,
            2: self.tier2_primary,
            3: self.tier3_primary,
        }
        if tier not in mapping:
            raise ValueError(f"unknown tier: {tier}")
        return mapping[tier]

    def all_selected(self) -> list[ModelPricing]:
        seen: set[str] = set()
        ordered: list[ModelPricing] = []
        groups = (
            (self.tier0_primary, *self.tier0_alternates),
            (self.tier1_primary, *self.tier1_alternates),
            (self.tier2_primary, *self.tier2_alternates),
            (self.tier3_primary, *self.tier3_alternates),
        )
        for group in groups:
            for model in group:
                if model.model_id not in seen:
                    seen.add(model.model_id)
                    ordered.append(model)
        return ordered


class OpenRouterCatalog:
    """Parser for the public ``GET /api/v1/models`` JSON document."""

    def __init__(self, document: Mapping[str, Any], *, sha256: str | None = None) -> None:
        if not isinstance(document, Mapping) or "data" not in document:
            raise CatalogError("catalog JSON must be an object with a 'data' array")
        rows = document["data"]
        if not isinstance(rows, list) or not rows:
            raise CatalogError("catalog 'data' array is empty")
        self._document = document
        self.sha256 = sha256
        self.models: dict[str, dict[str, Any]] = {}
        self.pricing: dict[str, ModelPricing] = {}
        for row in rows:
            if not isinstance(row, Mapping) or "id" not in row:
                continue
            mid = str(row["id"])
            self.models[mid] = dict(row)
            try:
                self.pricing[mid] = self._parse_pricing(row)
            except (KeyError, ValueError, ArithmeticError):
                continue

    @classmethod
    def from_json_path(cls, path: str | Path) -> "OpenRouterCatalog":
        import hashlib
        import json

        payload = Path(path).read_bytes()
        digest = hashlib.sha256(payload).hexdigest()
        return cls(json.loads(payload.decode("utf-8")), sha256=digest)

    def _parse_pricing(self, row: Mapping[str, Any]) -> ModelPricing:
        mid = str(row["id"])
        pricing = row.get("pricing") or {}
        prompt_raw = str(pricing.get("prompt", "0"))
        completion_raw = str(pricing.get("completion", "0"))
        ir_raw = pricing.get("internal_reasoning")
        cache_read_raw = pricing.get("input_cache_read")
        cache_write_raw = pricing.get("input_cache_write")
        prompt_1m = raw_price_to_usd_per_1m(prompt_raw)
        completion_1m = raw_price_to_usd_per_1m(completion_raw)
        if prompt_1m is None or completion_1m is None:
            raise ValueError(f"missing base prices for {mid}")
        ir_1m = raw_price_to_usd_per_1m(str(ir_raw) if ir_raw is not None else None)
        cache_read_1m = raw_price_to_usd_per_1m(
            str(cache_read_raw) if cache_read_raw is not None else None
        )
        cache_write_1m = raw_price_to_usd_per_1m(
            str(cache_write_raw) if cache_write_raw is not None else None
        )
        is_free = mid.endswith(":free") or (
            prompt_1m == 0 and completion_1m == 0 and (ir_1m is None or ir_1m == 0)
        )
        reasoning = row.get("reasoning")
        supported = row.get("supported_parameters") or []
        return ModelPricing(
            model_id=mid,
            name=str(row.get("name") or mid),
            context_length=row.get("context_length"),
            prompt_raw=prompt_raw,
            completion_raw=completion_raw,
            internal_reasoning_raw=str(ir_raw) if ir_raw is not None else None,
            input_cache_read_raw=str(cache_read_raw) if cache_read_raw is not None else None,
            input_cache_write_raw=str(cache_write_raw) if cache_write_raw is not None else None,
            prompt_usd_per_1m=prompt_1m,
            completion_usd_per_1m=completion_1m,
            internal_reasoning_usd_per_1m=ir_1m,
            input_cache_read_usd_per_1m=cache_read_1m,
            input_cache_write_usd_per_1m=cache_write_1m,
            prompt_caching_supported=cache_read_raw is not None or cache_write_raw is not None,
            is_free=is_free,
            is_batch=":batch" in mid,
            is_alias=mid.startswith("~") or bool(row.get("alias_target")),
            provider=provider_family(mid),
            reasoning_metadata=dict(reasoning) if isinstance(reasoning, dict) else None,
            supports_reasoning_parameter="reasoning" in supported or bool(reasoning),
            pricing_overrides=list(pricing.get("overrides") or []),
        )

    def get(self, model_id: str) -> ModelPricing:
        if model_id not in self.pricing:
            raise CatalogError(f"model id not present in live catalog: {model_id}")
        return self.pricing[model_id]

    def iter_text_models(
        self,
        *,
        include_batch: bool = False,
        include_alias: bool = False,
        include_routers: bool = False,
    ) -> Iterable[ModelPricing]:
        for mid, row in self.models.items():
            pricing = self.pricing.get(mid)
            if pricing is None:
                continue
            if not _is_textish(row):
                continue
            if pricing.is_batch and not include_batch:
                continue
            if pricing.is_alias and not include_alias:
                continue
            if not include_routers and pricing.prompt_usd_per_1m < SENTINEL_PRICE_THRESHOLD:
                continue
            yield pricing

    def family_rows(self, provider: str, **kwargs: Any) -> list[ModelPricing]:
        prefix = provider if provider.endswith("/") else provider + "/"
        return [
            model
            for model in self.iter_text_models(**kwargs)
            if model.model_id.startswith(prefix)
        ]

    def free_models(self) -> list[ModelPricing]:
        return [
            model
            for model in self.iter_text_models()
            if model.is_free and (model.model_id.endswith(":free") or model.model_id == "openrouter/free")
        ]

    def select_routing_table(self) -> RoutingTable:
        """Build the 4-tier table from preferred IDs present in this catalog."""
        notes: list[str] = []
        tier0_primary, tier0_alts, n0 = self._select_tier0(notes)
        tier1_primary, tier1_alts, n1 = self._select_paid_tier(
            preferred=TIER1_PREFERRED,
            notes=notes,
            tier_name="Tier 1",
            exclude_ids={tier0_primary.model_id},
            exclude_providers=set(),
            fallback="cheapest_reasoning",
        )
        notes.extend(n0)
        notes.extend(n1)
        exclude_providers = {tier1_primary.provider}
        tier2_primary, tier2_alts, n2 = self._select_paid_tier(
            preferred=TIER2_PREFERRED,
            notes=notes,
            tier_name="Tier 2",
            exclude_ids={tier0_primary.model_id, tier1_primary.model_id},
            exclude_providers=exclude_providers,
            fallback="cheapest_reasoning_other_family",
        )
        notes.extend(n2)
        tier3_primary, tier3_alts, n3 = self._select_paid_tier(
            preferred=TIER3_PREFERRED,
            notes=notes,
            tier_name="Tier 3",
            exclude_ids={
                tier0_primary.model_id,
                tier1_primary.model_id,
                tier2_primary.model_id,
            },
            exclude_providers=set(),
            fallback="frontier_reasoner",
        )
        notes.extend(n3)
        return RoutingTable(
            tier0_primary=tier0_primary,
            tier0_alternates=tuple(tier0_alts),
            tier1_primary=tier1_primary,
            tier1_alternates=tuple(tier1_alts),
            tier2_primary=tier2_primary,
            tier2_alternates=tuple(tier2_alts),
            tier3_primary=tier3_primary,
            tier3_alternates=tuple(tier3_alts),
            catalog_sha256=self.sha256,
            selection_notes=tuple(notes),
        )

    def _present(self, model_id: str) -> ModelPricing | None:
        pricing = self.pricing.get(model_id)
        if pricing is None:
            return None
        row = self.models.get(model_id)
        if row is None or not _is_textish(row):
            return None
        if pricing.is_alias or pricing.is_batch:
            return None
        if pricing.prompt_usd_per_1m < SENTINEL_PRICE_THRESHOLD:
            return None
        return pricing

    def _select_tier0(
        self, notes: list[str]
    ) -> tuple[ModelPricing, list[ModelPricing], list[str]]:
        local_notes: list[str] = []
        selected: list[ModelPricing] = []
        seen: set[str] = set()
        for mid in TIER0_PREFERRED:
            model = self._present(mid)
            if model is None or not model.is_free:
                if mid not in self.pricing:
                    local_notes.append(f"Tier 0 preferred id absent from catalog (skipped): {mid}")
                continue
            if mid == "openrouter/free":
                local_notes.append("Skipping openrouter/free as primary: non-deterministic router.")
                continue
            if mid in seen:
                continue
            seen.add(mid)
            selected.append(model)
        if not selected:
            # Fallback: any :free reasoning-capable text model except the random router.
            candidates = [
                model
                for model in self.free_models()
                if model.model_id.endswith(":free")
                and model.model_id != "openrouter/free"
                and (model.context_length or 0) >= 32_000
            ]
            candidates.sort(
                key=lambda m: (
                    0 if m.supports_reasoning_parameter else 1,
                    -(m.context_length or 0),
                    m.model_id,
                )
            )
            if not candidates:
                raise CatalogError("no free :free text model present in the live catalog")
            selected = candidates[:5]
            local_notes.append(
                f"Tier 0 fell back to live :free models; primary={selected[0].model_id}"
            )
        else:
            local_notes.append(f"Tier 0 primary selected from preferred list: {selected[0].model_id}")
        return selected[0], selected[1:], local_notes

    def _select_paid_tier(
        self,
        *,
        preferred: tuple[str, ...],
        notes: list[str],
        tier_name: str,
        exclude_ids: set[str],
        exclude_providers: set[str],
        fallback: str,
    ) -> tuple[ModelPricing, list[ModelPricing], list[str]]:
        local_notes: list[str] = []
        selected: list[ModelPricing] = []
        for mid in preferred:
            model = self._present(mid)
            if model is None:
                if mid not in self.pricing:
                    local_notes.append(f"{tier_name} preferred id absent from catalog (skipped): {mid}")
                continue
            if model.is_free:
                continue
            if mid in exclude_ids:
                continue
            if model.provider in exclude_providers:
                local_notes.append(
                    f"{tier_name} skipped {mid}: provider {model.provider} already used by a lower tier."
                )
                continue
            selected.append(model)
        if not selected:
            selected = self._fallback_paid(
                fallback=fallback,
                exclude_ids=exclude_ids,
                exclude_providers=exclude_providers,
            )
            if not selected:
                raise CatalogError(f"unable to select any live model for {tier_name}")
            local_notes.append(
                f"{tier_name} fell back via rule '{fallback}'; primary={selected[0].model_id}"
            )
        else:
            local_notes.append(f"{tier_name} primary selected from preferred list: {selected[0].model_id}")
        return selected[0], selected[1:], local_notes

    def _fallback_paid(
        self,
        *,
        fallback: str,
        exclude_ids: set[str],
        exclude_providers: set[str],
    ) -> list[ModelPricing]:
        candidates: list[ModelPricing] = []
        for model in self.iter_text_models():
            if model.is_free or model.model_id in exclude_ids:
                continue
            if model.provider in exclude_providers:
                continue
            if (model.context_length or 0) < 32_000:
                continue
            if not model.supports_reasoning_parameter:
                continue
            if model.prompt_usd_per_1m <= 0:
                continue
            candidates.append(model)

        def unit_cost(model: ModelPricing) -> Decimal:
            # Representative 2k-in / 2k-out cost for ranking only.
            return model.estimate_cost_usd(2000, 2000, 0)

        if fallback == "frontier_reasoner":
            needles = ("r1", "sonnet", "opus", "pro", "grok-4", "max", "reasoning")
            frontier = [
                model
                for model in candidates
                if any(needle in model.model_id.lower() for needle in needles)
            ]
            pool = frontier or candidates
            pool.sort(key=lambda m: (unit_cost(m), m.model_id))
            return pool[:5]
        candidates.sort(key=lambda m: (unit_cost(m), m.model_id))
        return candidates[:5]
