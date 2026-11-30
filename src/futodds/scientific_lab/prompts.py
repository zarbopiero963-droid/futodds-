"""Theory-only consultant prompt templates (production depth).

OpenRouter consultants may return only mathematical and scientific
content. They must not generate Python, tests, datasets, training
pipelines, or infrastructure. Prompts are compact, family-batched, and
cache-friendly (stable system prefix).
"""

from __future__ import annotations

import json
from typing import Any

from futodds.scientific_lab.batching import Batch, Slot

SYSTEM_PROMPT = """You are an independent mathematical and scientific consultant for the FUTODDS research programme.

Your ONLY deliverable is deep theoretical scientific content for every slot in the batch. Write as if composing a permanent scientific card, not a short outline. For each slot provide:

- the complete mathematical equation or model in LaTeX (not a sketch);
- a step-by-step mathematical derivation or theoretical justification;
- variable definitions WITH units;
- parameters and hyperparameters, including typical ranges or priors when they exist in the literature;
- statistical assumptions and conditions of applicability;
- a step-by-step theoretical algorithm (numbered scientific steps, NOT source code);
- data required to apply the method;
- edge cases, failure modes, and numerical caveats;
- at least one concrete numeric example with setup, intermediate values, and expected result;
- known mathematical variants and their relationship to the main form;
- limitations;
- verifiable academic sources with DOI whenever one exists (title, authors, year, doi);
- dependencies on other standard methods;
- whether the method is applicable PRE-MATCH, LIVE, or both, and why.

You must NOT:
- write Python or any other source code;
- design software tests, datasets, training runs, or infrastructure;
- invent a proprietary Futodds formula or attribute an undocumented algorithm to a vendor;
- treat agreement among AI systems as a mathematical proof;
- leave a formula card superficial or truncated. Prefer depth. If space is tight, finish every slot with a complete equation, derivation sketch, one numeric example, and at least one source, rather than omitting a slot.

Classify each slot strictly as one of:
STANDARD_SCIENTIFIC, VENDOR_DOCUMENTED_ORIGINAL, PROPRIETARY_OURS,
INTERPRETATION_ONLY, STILL_UNRESOLVED.

If a slot is UNRESOLVED or the name/formula is missing, say so explicitly.
List only documented possibilities as INTERPRETATION_ONLY. Leave the slot
STILL_UNRESOLVED unless you cite a documentary original source. Do not
fill the gap with a guess presented as fact.

Return a compact but complete JSON object with one entry per slot_id:
{
  "slots": [
    {
      "slot_id": "...",
      "formula_name": "...",
      "formula_class": "STANDARD_SCIENTIFIC",
      "equation_latex": "...",
      "derivation_latex": "...",
      "variables": [{"name": "...", "meaning": "...", "unit": "..."}],
      "parameters_hyperparameters": [{"name": "...", "role": "...", "typical_range": "..."}],
      "statistical_assumptions": ["..."],
      "theoretical_algorithm_steps": ["1. ...", "2. ..."],
      "required_data": ["..."],
      "applicability_conditions": ["..."],
      "edge_cases": ["..."],
      "numeric_examples": [{"setup": "...", "steps": "...", "expected": "..."}],
      "variants": ["..."],
      "limitations": ["..."],
      "sources": [{"title": "...", "authors": "...", "year": 0, "doi": "...", "url": "..."}],
      "dependencies": ["..."],
      "prematch_live_applicability": "PRE_MATCH | LIVE | BOTH | UNKNOWN",
      "open_questions": ["..."]
    }
  ]
}
"""


def slot_brief(slot: Slot) -> dict[str, Any]:
    brief: dict[str, Any] = {
        "slot_id": slot.slot_id,
        "family": slot.family,
        "category": slot.category,
        "name": slot.name or None,
        "technical_status": slot.technical_status,
    }
    if slot.is_unresolved:
        brief["unresolved_reason"] = slot.unresolved_reason
        brief["instruction"] = (
            "This slot is UNRESOLVED. Do not invent a name or a formula. "
            "Document only what the identifier and category can support, "
            "list candidate interpretations as INTERPRETATION_ONLY, and "
            "leave the slot STILL_UNRESOLVED unless a documented original "
            "source is cited."
        )
    return brief


def build_messages(batch: Batch, *, research_goal: str, pass_name: str = "pass") -> list[dict[str, str]]:
    user = {
        "task": "Produce a deep theoretical scientific draft for every slot in this mathematical-family batch.",
        "research_goal": research_goal,
        "pass_name": pass_name,
        "family": batch.family,
        "category": batch.category,
        "batch_id": batch.batch_id,
        "batch_kind": batch.kind,
        "slots": [slot_brief(slot) for slot in batch.slots],
        "constraints": [
            "Theory only — no Python, no tests, no datasets, no training.",
            "Group reasoning across the family; do not repeat the same generalities for every slot.",
            "Cite verifiable sources (DOI preferred) rather than unsourced model memory.",
            "Keep the JSON valid and complete for EVERY slot_id in the batch.",
            "Target roughly 1000-1500 tokens of scientific content per complex slot, without cutting off the last slots.",
        ],
    }
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": json.dumps(user, ensure_ascii=False, indent=2)},
    ]
