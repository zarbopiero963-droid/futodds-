"""Deterministic 511-slot mathematical-family batch planner.

Standard mathematical families are packed into compact batches of 5–12
slots. Probabilistic engines and the 44 UNRESOLVED slots use smaller
focused batches. The planner never invents names or formulas for
UNRESOLVED slots.
"""

from __future__ import annotations

import csv
import math
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterable

FAMILY_ORDER = {
    "MATH_CALCULATION": 0,
    "INDICATOR": 1,
    "PROBABILISTIC_ENGINE": 2,
    "SCIENTIFIC_COMPONENT": 3,
}

# Conservative structured-response token budgets (no Python, no datasets).
TOKEN_BUDGETS: dict[str, dict[str, int]] = {
    "standard_batch": {"input": 2500, "output": 3000, "reasoning": 0},
    "engine_batch": {"input": 2800, "output": 3500, "reasoning": 800},
    "scientific_batch": {"input": 2800, "output": 3500, "reasoning": 800},
    "unresolved_batch": {"input": 3000, "output": 4000, "reasoning": 1500},
    "divergence_arbitration": {"input": 3500, "output": 3500, "reasoning": 2500},
}

# Extra reasoning tokens billed only when a model lists internal_reasoning.
REASONING_TOKENS_BY_TIER = {0: 0, 1: 800, 2: 1500, 3: 2500}

STANDARD_MAX = 10
ENGINE_MAX = 5
SCIENTIFIC_MAX = 6
UNRESOLVED_MAX = 3
MIN_PREFERRED = 5


@dataclass(frozen=True)
class BatchingProfile:
    """Packing and token-budget profile. Defaults keep the economic-plan tests stable."""

    name: str
    standard_max: int
    engine_max: int
    scientific_max: int
    unresolved_max: int
    token_budgets: dict[str, dict[str, int]]


PROFILE_ECONOMIC = BatchingProfile(
    name="economic_plan",
    standard_max=STANDARD_MAX,
    engine_max=ENGINE_MAX,
    scientific_max=SCIENTIFIC_MAX,
    unresolved_max=UNRESOLVED_MAX,
    token_budgets={k: dict(v) for k, v in TOKEN_BUDGETS.items()},
)

# Owner-authorized production profile (t447u): smaller batches, deeper output.
PROFILE_PRODUCTION_DEEP = BatchingProfile(
    name="production_deep",
    standard_max=5,
    engine_max=3,
    scientific_max=3,
    unresolved_max=2,
    token_budgets={
        "standard_batch": {"input": 4000, "output": 7500, "reasoning": 0, "max_tokens": 8000},
        "engine_batch": {"input": 4500, "output": 8000, "reasoning": 0, "max_tokens": 8500},
        "scientific_batch": {"input": 4500, "output": 8000, "reasoning": 0, "max_tokens": 8500},
        "unresolved_batch": {"input": 5000, "output": 8000, "reasoning": 0, "max_tokens": 8500},
        "divergence_arbitration": {"input": 5000, "output": 8000, "reasoning": 2500, "max_tokens": 8500},
    },
)

DEFAULT_PROFILE = PROFILE_ECONOMIC

NONTRIVIAL_CATEGORIES = {
    "Calendario, giocatori e arbitri",
    "Analisi matematica delle quote",
    "Ensemble, Monte Carlo e copule",
    "Machine Learning",
    "Markov e pressione live",
    "Modelli bayesiani e previsione temporale",
    "Money Management e matematica del rischio",
    "Probabilità dei mercati calcistici",
    "Original 37",
    "PRE-MATCH I38–I67",
    "LIVE I68–I97",
    "18 probabilistic families",
    "12 advanced analytical systems",
    "Quantitative Research",
    "Odds Pricing",
    "Statistical Physics",
    "Scientific Discovery",
    "Advanced Artificial Intelligence",
}


@dataclass(frozen=True)
class Slot:
    slot_id: str
    family: str
    name: str
    category: str
    technical_status: str
    unresolved_reason: str
    certification_state: str

    @property
    def is_unresolved(self) -> bool:
        return self.technical_status == "UNRESOLVED"

    @property
    def is_nontrivial(self) -> bool:
        if self.is_unresolved:
            return True
        if self.family in {"PROBABILISTIC_ENGINE", "SCIENTIFIC_COMPONENT", "INDICATOR"}:
            return True
        return self.category in NONTRIVIAL_CATEGORIES


@dataclass(frozen=True)
class Batch:
    batch_id: str
    kind: str
    family: str
    category: str
    slots: tuple[Slot, ...]
    token_budget: dict[str, int] = field(default_factory=dict)

    @property
    def slot_ids(self) -> tuple[str, ...]:
        return tuple(slot.slot_id for slot in self.slots)

    @property
    def size(self) -> int:
        return len(self.slots)

    @property
    def contains_unresolved(self) -> bool:
        return any(slot.is_unresolved for slot in self.slots)

    @property
    def is_nontrivial(self) -> bool:
        return any(slot.is_nontrivial for slot in self.slots)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        return payload


@dataclass(frozen=True)
class BatchPlan:
    batches: tuple[Batch, ...]
    source_csv: str
    slot_count: int

    def all_slot_ids(self) -> list[str]:
        ids: list[str] = []
        for batch in self.batches:
            ids.extend(batch.slot_ids)
        return ids

    def batches_of_kind(self, kind: str) -> list[Batch]:
        return [batch for batch in self.batches if batch.kind == kind]

    def coverage_counts(self) -> dict[str, int]:
        by_family: dict[str, int] = {}
        by_status: dict[str, int] = {}
        for batch in self.batches:
            for slot in batch.slots:
                by_family[slot.family] = by_family.get(slot.family, 0) + 1
                by_status[slot.technical_status] = by_status.get(slot.technical_status, 0) + 1
        return {
            "batches": len(self.batches),
            "slots": self.slot_count,
            **{f"family_{key}": value for key, value in sorted(by_family.items())},
            **{f"status_{key}": value for key, value in sorted(by_status.items())},
        }


_SLOT_TOKEN_RE = re.compile(r"\d+|\D+")


def slot_sort_key(slot_id: str) -> tuple:
    parts: list[tuple[int, int | str]] = []
    for part in _SLOT_TOKEN_RE.findall(slot_id):
        if part.isdigit():
            parts.append((0, int(part)))
        else:
            parts.append((1, part))
    return tuple(parts)


def load_slots(csv_path: str | Path) -> list[Slot]:
    path = Path(csv_path)
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
    if not rows:
        raise ValueError(f"empty slot catalog: {path}")
    slots = [
        Slot(
            slot_id=row["slot_id"].strip(),
            family=row["family"].strip(),
            name=(row.get("name") or "").strip(),
            category=row["category"].strip(),
            technical_status=row["technical_status"].strip(),
            unresolved_reason=(row.get("unresolved_reason") or "").strip(),
            certification_state=(row.get("certification_state") or "").strip(),
        )
        for row in rows
    ]
    slots.sort(key=lambda s: (FAMILY_ORDER.get(s.family, 99), s.category, slot_sort_key(s.slot_id)))
    return slots


def _even_chunk_sizes(n: int, max_size: int) -> list[int]:
    if n <= 0:
        return []
    if n <= max_size:
        return [n]
    n_chunks = int(math.ceil(n / max_size))
    base, rem = divmod(n, n_chunks)
    return [base + (1 if i < rem else 0) for i in range(n_chunks)]


def _chunk(items: list[Slot], max_size: int) -> list[list[Slot]]:
    sizes = _even_chunk_sizes(len(items), max_size)
    chunks: list[list[Slot]] = []
    index = 0
    for size in sizes:
        chunks.append(items[index : index + size])
        index += size
    return chunks


def _kind_and_max(family: str, unresolved: bool, profile: BatchingProfile | None = None) -> tuple[str, int]:
    profile = profile or DEFAULT_PROFILE
    if unresolved:
        return "unresolved_batch", profile.unresolved_max
    if family == "PROBABILISTIC_ENGINE":
        return "engine_batch", profile.engine_max
    if family == "SCIENTIFIC_COMPONENT":
        return "scientific_batch", profile.scientific_max
    return "standard_batch", profile.standard_max


def _slug(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower()).strip("-")
    return slug[:48] or "category"


def plan_batches(
    slots: Iterable[Slot],
    *,
    source_csv: str = "",
    profile: BatchingProfile | None = None,
) -> BatchPlan:
    profile = profile or DEFAULT_PROFILE
    materialised = list(slots)
    groups: dict[tuple[str, str, bool], list[Slot]] = {}
    for slot in materialised:
        key = (slot.family, slot.category, slot.is_unresolved)
        groups.setdefault(key, []).append(slot)

    batches: list[Batch] = []
    grouped_keys = sorted(
        groups,
        key=lambda key: (FAMILY_ORDER.get(key[0], 99), key[1], 0 if not key[2] else 1),
    )
    counters: dict[str, int] = {}
    for family, category, unresolved in grouped_keys:
        kind, max_size = _kind_and_max(family, unresolved, profile)
        members = groups[(family, category, unresolved)]
        members.sort(key=lambda s: slot_sort_key(s.slot_id))
        for chunk in _chunk(members, max_size):
            counters[kind] = counters.get(kind, 0) + 1
            batch_id = f"{kind}:{_slug(family)}:{_slug(category)}:{counters[kind]:03d}"
            batches.append(
                Batch(
                    batch_id=batch_id,
                    kind=kind,
                    family=family,
                    category=category,
                    slots=tuple(chunk),
                    token_budget=dict(profile.token_budgets[kind]),
                )
            )
    return BatchPlan(batches=tuple(batches), source_csv=source_csv, slot_count=len(materialised))


def plan_from_csv(csv_path: str | Path, *, profile: BatchingProfile | None = None) -> BatchPlan:
    path = Path(csv_path)
    return plan_batches(load_slots(path), source_csv=str(path), profile=profile)
