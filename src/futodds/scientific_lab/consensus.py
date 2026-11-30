"""Multi-AI consensus, divergence detection, escalation, and registry schema.

Consensus among consultants is never treated as a mathematical proof.
Grok remains responsible for independent verification, implementation,
HARD/REAL DATA tests, and scientific certification.
"""

from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import asdict, dataclass, field
from typing import Any, Iterable, Mapping, Sequence

# Master Scientific Formula Registry fields required by mandate t444u §8.
REGISTRY_FIELDS: tuple[str, ...] = (
    "slot_id",
    "formula_name",
    "equation",
    "verified_scientific_sources",
    "consulted_models",
    "model_versions",
    "original_responses",
    "divergences",
    "scientific_resolution",
    "python_implementation",
    "test_evidence",
    "certification_state",
    "tokens_consumed",
    "cost_usd",
)

# Extended fields used by the lab (still persisted in the registry).
REGISTRY_EXTENDED_FIELDS: tuple[str, ...] = (
    "variables",
    "hypotheses",
    "applicability_conditions",
    "numerical_examples",
    "formula_class",
    "independent_reference",
    "consensus_is_not_proof",
    "cache_fingerprints",
)

FORMULA_CLASSES = (
    "STANDARD_SCIENTIFIC",
    "VENDOR_DOCUMENTED_ORIGINAL",
    "PROPRIETARY_OURS",
    "INTERPRETATION_ONLY",
    "STILL_UNRESOLVED",
)

_WS_RE = re.compile(r"\s+")
_PUNCT_RE = re.compile(r"[\u00a0,;]+")


_LATEX_MACROS = (
    ("\\lambda", "lambda"),
    ("\\mu", "mu"),
    ("\\sigma", "sigma"),
    ("\\sum", "sum"),
    ("\\int", "int"),
    ("\\frac", "frac"),
    ("\\left", ""),
    ("\\right", ""),
)


def normalize_equation(text: str | None) -> str:
    if not text:
        return ""
    value = unicodedata.normalize("NFKC", text).strip().lower()
    translations = {
        "·": "*",
        "×": "*",
        "−": "-",
        "–": "-",
        "—": "-",
        "λ": "lambda",
        "μ": "mu",
        "σ": "sigma",
        "∑": "sum",
        "∫": "int",
    }
    for src, dst in translations.items():
        value = value.replace(src, dst)
    for src, dst in _LATEX_MACROS:
        value = value.replace(src, dst)
    value = _PUNCT_RE.sub("", value)
    value = _WS_RE.sub("", value)
    return value


def normalize_name_set(values: Iterable[str] | None) -> set[str]:
    if not values:
        return set()
    return {normalize_equation(str(item)) for item in values if str(item).strip()}


@dataclass
class ConsultantOpinion:
    """Structured consultant response for one slot (or a batch item)."""

    model_id: str
    slot_id: str
    equation: str = ""
    variables: list[str] = field(default_factory=list)
    hypotheses: list[str] = field(default_factory=list)
    methodology: str = ""
    sources: list[str] = field(default_factory=list)
    numerical_examples: list[dict[str, Any]] = field(default_factory=list)
    applicability: str = ""
    formula_class: str = "INTERPRETATION_ONLY"
    confidence: float | None = None
    raw_response_ref: str = ""
    warnings: list[str] = field(default_factory=list)


@dataclass
class Divergence:
    slot_id: str
    field: str
    values: dict[str, Any]
    severity: str  # "minor" | "major"


@dataclass
class ConsensusResult:
    slot_id: str
    agreed: bool
    equation_consensus: str | None
    divergences: list[Divergence]
    escalate_to_tier: int | None
    opinions: list[ConsultantOpinion]
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "slot_id": self.slot_id,
            "agreed": self.agreed,
            "equation_consensus": self.equation_consensus,
            "divergences": [asdict(item) for item in self.divergences],
            "escalate_to_tier": self.escalate_to_tier,
            "opinions": [asdict(item) for item in self.opinions],
            "notes": list(self.notes),
            "consensus_is_not_proof": True,
        }


# Numeric relative tolerance for comparing consultant numerical examples.
NUMERICAL_RTOL = 1e-6
NUMERICAL_ATOL = 1e-9


def _numbers_close(left: Any, right: Any) -> bool:
    try:
        a = float(left)
        b = float(right)
    except (TypeError, ValueError):
        return str(left).strip() == str(right).strip()
    return abs(a - b) <= max(NUMERICAL_ATOL, NUMERICAL_RTOL * max(abs(a), abs(b)))


def compare_opinions(
    opinions: Sequence[ConsultantOpinion],
    *,
    current_highest_tier: int = 1,
    unresolved: bool = False,
) -> ConsensusResult:
    if not opinions:
        raise ValueError("compare_opinions requires at least one opinion")
    slot_id = opinions[0].slot_id
    if any(item.slot_id != slot_id for item in opinions):
        raise ValueError("opinions refer to mixed slot ids")

    divergences: list[Divergence] = []
    notes = [
        "Multi-AI consensus is not a mathematical proof and does not by itself "
        "confer SCIENTIFICALLY_VALIDATED status."
    ]

    eq_map = {item.model_id: normalize_equation(item.equation) for item in opinions}
    unique_eq = {value for value in eq_map.values() if value}
    if len(unique_eq) > 1:
        divergences.append(
            Divergence(slot_id=slot_id, field="equation", values=eq_map, severity="major")
        )
    elif not unique_eq:
        divergences.append(
            Divergence(slot_id=slot_id, field="equation", values=eq_map, severity="major")
        )
        notes.append("No consultant provided a usable equation.")

    var_map = {item.model_id: sorted(normalize_name_set(item.variables)) for item in opinions}
    if len({tuple(values) for values in var_map.values()}) > 1:
        # Variable-name differences are major only when the symmetric
        # difference is large; otherwise minor terminology drift.
        sets = [set(values) for values in var_map.values()]
        union = set.union(*sets) if sets else set()
        inter = set.intersection(*sets) if sets else set()
        severity = "major" if union - inter and (not inter or len(union - inter) > 2) else "minor"
        divergences.append(
            Divergence(slot_id=slot_id, field="variables", values=var_map, severity=severity)
        )

    source_map = {item.model_id: sorted(normalize_name_set(item.sources)) for item in opinions}
    if len({tuple(values) for values in source_map.values()}) > 1:
        divergences.append(
            Divergence(slot_id=slot_id, field="sources", values=source_map, severity="minor")
        )

    class_map = {item.model_id: item.formula_class for item in opinions}
    if len(set(class_map.values())) > 1:
        divergences.append(
            Divergence(slot_id=slot_id, field="formula_class", values=class_map, severity="major")
        )

    # Numerical example comparison (first numeric field named 'value' or 'result').
    def example_signature(item: ConsultantOpinion) -> tuple:
        sig = []
        for example in item.numerical_examples:
            if not isinstance(example, Mapping):
                continue
            key = tuple(sorted((str(k), str(v)) for k, v in example.items() if k not in {"notes"}))
            sig.append(key)
        return tuple(sig)

    if len({example_signature(item) for item in opinions}) > 1:
        # Try a softer numeric compare on 'result' / 'value' / 'p' fields.
        numeric_mismatch = False
        collected: dict[str, list[Any]] = {}
        for item in opinions:
            for example in item.numerical_examples:
                if not isinstance(example, Mapping):
                    continue
                for key in ("result", "value", "p", "probability", "expected"):
                    if key in example:
                        collected.setdefault(key, []).append((item.model_id, example[key]))
        for key, pairs in collected.items():
            values = [val for _, val in pairs]
            if values and not all(_numbers_close(values[0], other) for other in values[1:]):
                numeric_mismatch = True
                divergences.append(
                    Divergence(
                        slot_id=slot_id,
                        field=f"numerical_examples.{key}",
                        values={model: val for model, val in pairs},
                        severity="major",
                    )
                )
        if not collected:
            numeric_mismatch = True
            divergences.append(
                Divergence(
                    slot_id=slot_id,
                    field="numerical_examples",
                    values={item.model_id: item.numerical_examples for item in opinions},
                    severity="minor",
                )
            )
        if numeric_mismatch:
            notes.append("Numerical examples differ across consultants.")

    major = [item for item in divergences if item.severity == "major"]
    agreed = not major and bool(unique_eq) and len(unique_eq) == 1
    equation_consensus = next(iter(unique_eq)) if len(unique_eq) == 1 else None

    escalate_to_tier = None
    if unresolved:
        # UNRESOLVED slots always go through the premium arbiter; the lab
        # must not invent a Futodds formula.
        escalate_to_tier = 3
        notes.append(
            "UNRESOLVED slot: escalate to Tier 3. Do not invent or attribute "
            "a proprietary Futodds formula without documentary proof."
        )
    elif major:
        escalate_to_tier = min(3, max(current_highest_tier + 1, 2))
        notes.append("Major divergence detected; escalate one tier (max Tier 3).")
    elif divergences and current_highest_tier < 2:
        escalate_to_tier = 2
        notes.append("Minor divergence on a single-tier consult; obtain a second opinion.")

    return ConsensusResult(
        slot_id=slot_id,
        agreed=agreed,
        equation_consensus=equation_consensus,
        divergences=divergences,
        escalate_to_tier=escalate_to_tier,
        opinions=list(opinions),
        notes=notes,
    )


def empty_registry_row(slot_id: str, formula_name: str = "") -> dict[str, Any]:
    row = {field_name: None for field_name in REGISTRY_FIELDS}
    row.update({field_name: None for field_name in REGISTRY_EXTENDED_FIELDS})
    row["slot_id"] = slot_id
    row["formula_name"] = formula_name
    row["verified_scientific_sources"] = []
    row["consulted_models"] = []
    row["model_versions"] = []
    row["original_responses"] = []
    row["divergences"] = []
    row["tokens_consumed"] = {"input": 0, "output": 0, "reasoning": 0}
    row["cost_usd"] = "0"
    row["cache_fingerprints"] = []
    row["consensus_is_not_proof"] = True
    row["certification_state"] = "NOT_SCIENTIFICALLY_VALIDATED"
    return row


def validate_registry_row(row: Mapping[str, Any]) -> list[str]:
    missing = [name for name in REGISTRY_FIELDS if name not in row]
    return [f"missing required registry field: {name}" for name in missing]


# JSON schema (informational, used by docs and tests).
REGISTRY_JSON_SCHEMA: dict[str, Any] = {
    "title": "MasterScientificFormulaRegistryRow",
    "type": "object",
    "required": list(REGISTRY_FIELDS),
    "properties": {
        "slot_id": {"type": "string"},
        "formula_name": {"type": "string"},
        "equation": {"type": ["string", "null"]},
        "verified_scientific_sources": {
            "type": "array",
            "items": {"type": "object"},
            "description": "Verified publications / DOIs, never unsourced model claims.",
        },
        "consulted_models": {"type": "array", "items": {"type": "string"}},
        "model_versions": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Exact OpenRouter model IDs.",
        },
        "original_responses": {
            "type": "array",
            "description": "Cache fingerprints or stored verbatim replies (no API keys).",
        },
        "divergences": {"type": "array"},
        "scientific_resolution": {"type": ["string", "object", "null"]},
        "python_implementation": {
            "type": ["string", "null"],
            "description": "Path to Grok-owned implementation; never required to call OpenRouter.",
        },
        "test_evidence": {"type": ["string", "array", "object", "null"]},
        "certification_state": {"type": "string"},
        "tokens_consumed": {"type": "object"},
        "cost_usd": {"type": "string"},
        "consensus_is_not_proof": {"type": "boolean", "const": True},
    },
}


def dump_schema() -> str:
    return json.dumps(REGISTRY_JSON_SCHEMA, indent=2, ensure_ascii=False)
