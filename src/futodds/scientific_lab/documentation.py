"""Permanent Master Scientific Documentation architecture.

A single Master Scientific Formula Registry is the source of truth.
Human-readable Markdown+LaTeX cards and machine-readable JSON cards are
projections of that registry, never a second competing registry.

Layout (permanent GitHub directory, to be merged into docs/science/):

  docs/science/formulas/
  docs/science/indicators/
  docs/science/probabilistic_engines/
  docs/science/advanced_components/
  docs/science/references/
  docs/science/derivations/
  docs/science/verification/
  docs/science/openrouter_consultations/
  docs/science/unresolved/
  docs/science/versions/
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

from futodds.scientific_lab.batching import Slot
from futodds.scientific_lab.client import redact_secrets
from futodds.scientific_lab.consensus import REGISTRY_EXTENDED_FIELDS, REGISTRY_FIELDS, empty_registry_row

def consultation_filename(consultation_id: str) -> str:
    """Map the stable scientific identifier to a bounded, portable filename.

    The ID itself (including colons, alphabetic case, and provider metadata)
    lives in the JSON record and stays unchanged in registries and card links.
    """
    digest = hashlib.sha256(consultation_id.encode("utf-8")).hexdigest()
    return f"consultation-{digest}.json"


SCIENCE_SUBDIRS: tuple[str, ...] = (
    "formulas",
    "indicators",
    "probabilistic_engines",
    "advanced_components",
    "references",
    "derivations",
    "verification",
    "openrouter_consultations",
    "unresolved",
    "versions",
)

FAMILY_DIR = {
    "MATH_CALCULATION": "formulas",
    "INDICATOR": "indicators",
    "PROBABILISTIC_ENGINE": "probabilistic_engines",
    "SCIENTIFIC_COMPONENT": "advanced_components",
}

REGISTRY_FILENAME = "OPENROUTER_LAB_REGISTRY.json"  # never shadow the official MASTER_SCIENTIFIC_FORMULA_REGISTRY.*
INDEX_FILENAME = "README.md"


def family_directory(family: str) -> str:
    if family not in FAMILY_DIR:
        raise ValueError(f"unknown family: {family}")
    return FAMILY_DIR[family]


def card_stem(slot: Slot) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", (slot.name or slot.slot_id).strip().lower()).strip("-")
    return f"{slot.slot_id}_{slug}" if slug and slug != slot.slot_id.lower() else str(slot.slot_id)


@dataclass
class ConsultationRecord:
    """Full traceability of one consultant exchange (no secrets)."""

    consultation_id: str
    batch_id: str
    slot_ids: list[str]
    model_id: str
    model_name: str
    consulted_at_utc: str
    consulted_at_europe_rome: str
    prompt: list[dict[str, Any]]
    raw_response: Any
    tokens: dict[str, int]
    actual_cost_usd: str
    cache_fingerprint: str
    alternative_formulas: list[Any] = field(default_factory=list)
    divergences: list[Any] = field(default_factory=list)
    scientific_resolution_rationale: str = ""
    grok_corrections: list[str] = field(default_factory=list)
    dry_run: bool = True

    def to_sanitized_dict(self, extra_secret: str | None = None) -> dict[str, Any]:
        payload = asdict(self)
        text = json.dumps(payload, ensure_ascii=False)
        text = redact_secrets(text, extra_secret)
        return json.loads(text)


@dataclass
class ScientificVersion:
    """Non-destructive scientific version record."""

    slot_id: str
    version_id: str
    previous_version: str | None
    new_version: str
    rationale: str
    evidence: list[str]
    source: str
    comparative_results: str
    impact: str
    commit_sha: str | None
    recorded_at_utc: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class ScienceTree:
    """Creates and locates the permanent docs/science/ tree."""

    def __init__(self, root: str | Path) -> None:
        self.root = Path(root)
        self.science = self.root if self.root.name == "science" else self.root / "science"

    def initialize(self) -> Path:
        self.science.mkdir(parents=True, exist_ok=True)
        for name in SCIENCE_SUBDIRS:
            (self.science / name).mkdir(parents=True, exist_ok=True)
        registry = self.science / REGISTRY_FILENAME
        if not registry.exists():
            registry.write_text(
                json.dumps(
                    {
                        "title": "FUTODDS Master Scientific Formula Registry",
                        "single_source_of_truth": True,
                        "note": "Cards under family directories are projections of this registry, not a second registry.",
                        "rows": [],
                        "updated_at_utc": datetime.now(timezone.utc).isoformat(),
                    },
                    indent=2,
                    ensure_ascii=False,
                )
                + "\n",
                encoding="utf-8",
            )
        return self.science

    def card_paths(self, slot: Slot) -> dict[str, Path]:
        directory = self.science / family_directory(slot.family)
        stem = card_stem(slot)
        paths = {
            "markdown": directory / f"{stem}.md",
            "json": directory / f"{stem}.json",
        }
        if slot.is_unresolved:
            paths["unresolved_markdown"] = self.science / "unresolved" / f"{stem}.md"
            paths["unresolved_json"] = self.science / "unresolved" / f"{stem}.json"
        return paths

    def consultation_path(self, consultation_id: str) -> Path:
        return self.science / "openrouter_consultations" / consultation_filename(consultation_id)

    def version_path(self, slot_id: str, version_id: str) -> Path:
        return self.science / "versions" / f"{slot_id}_{version_id}.json"

    def write_consultation(self, record: ConsultationRecord, extra_secret: str | None = None) -> Path:
        self.initialize()
        path = self.consultation_path(record.consultation_id)
        payload = record.to_sanitized_dict(extra_secret)
        # Hard guarantee: never persist an API key.
        dumped = redact_secrets(json.dumps(payload, indent=2, ensure_ascii=False), extra_secret)
        path.write_text(dumped + "\n", encoding="utf-8")
        return path

    def write_version(self, version: ScientificVersion) -> Path:
        self.initialize()
        path = self.version_path(version.slot_id, version.version_id)
        path.write_text(json.dumps(version.to_dict(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return path

    def write_card(self, slot: Slot, row: Mapping[str, Any], *, markdown: str) -> dict[str, Path]:
        self.initialize()
        paths = self.card_paths(slot)
        for key, path in paths.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            if key.endswith("json") or key == "json":
                path.write_text(json.dumps(dict(row), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            else:
                path.write_text(markdown, encoding="utf-8")
        return paths


def render_card_markdown(slot: Slot, row: Mapping[str, Any]) -> str:
    title = slot.name or f"UNRESOLVED slot {slot.slot_id}"
    equation = row.get("equation") or "_not yet drafted_"
    sources = row.get("verified_scientific_sources") or []
    status = row.get("certification_state") or "NOT_SCIENTIFICALLY_VALIDATED"
    lines = [
        f"# {slot.slot_id} — {title}",
        "",
        f"- Family: `{slot.family}`",
        f"- Category: {slot.category}",
        f"- Technical status: `{slot.technical_status}`",
        f"- Certification: `{status}`",
        "",
        "## Equation",
        "",
        "$$",
        str(equation),
        "$$",
        "",
        "## Variables",
        "",
        json.dumps(row.get("variables") or [], ensure_ascii=False, indent=2),
        "",
        "## Sources",
        "",
        json.dumps(sources, ensure_ascii=False, indent=2),
        "",
        "## Registry fields",
        "",
        "This card is a projection of the single Master Scientific Formula Registry.",
        "It is not an independent registry.",
        "",
    ]
    if slot.is_unresolved:
        lines.extend(
            [
                "## UNRESOLVED",
                "",
                slot.unresolved_reason or "No recoverable name or formula on the original source.",
                "",
                "This slot cannot be certified until it is identified from a documentary source.",
                "",
            ]
        )
    return "\n".join(lines) + "\n"


def seed_card_row(slot: Slot) -> dict[str, Any]:
    row = empty_registry_row(slot.slot_id, slot.name)
    row["certification_state"] = "NOT_SCIENTIFICALLY_VALIDATED"
    if slot.is_unresolved:
        row["formula_class"] = "STILL_UNRESOLVED"
        row["scientific_resolution"] = (
            "UNIDENTIFIED. Do not invent a formula. " + (slot.unresolved_reason or "")
        ).strip()
    return row


# Re-export field lists so the validator and docs share one schema.
REQUIRED_CARD_FIELDS = tuple(REGISTRY_FIELDS) + ("formula_class", "consensus_is_not_proof")
