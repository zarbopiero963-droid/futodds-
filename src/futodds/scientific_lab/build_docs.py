"""Build the 511 scientific cards, registry, and divergence report from consultations."""

from __future__ import annotations

import json
import re
from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any

from futodds.scientific_lab.batching import Slot
from futodds.scientific_lab.consensus import ConsultantOpinion, compare_opinions, empty_registry_row
from futodds.scientific_lab.documentation import (
    REGISTRY_FILENAME,
    ScienceTree,
    render_card_markdown,
    seed_card_row,
)
from futodds.scientific_lab.parsing import parse_slot_payloads

DOI_RE = re.compile(r"10\.\d{4,9}/[-._;()/:A-Z0-9]+", re.IGNORECASE)


def load_consultations(science: ScienceTree) -> list[dict[str, Any]]:
    folder = science.science / "openrouter_consultations"
    if not folder.exists() and science.science.name == "openrouter_lab":
        folder = science.science.parent / "openrouter_consultations"
    rows: list[dict[str, Any]] = []
    if not folder.exists():
        return rows
    for path in sorted(folder.glob("*.json")):
        if path.name == "README.md":
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        raw = payload.get("raw_response") or {}
        text = raw.get("assistant_text") or ""
        parsed = parse_slot_payloads(text)
        if not parsed and isinstance(raw.get("parsed_slots"), list):
            parsed = [row for row in raw["parsed_slots"] if isinstance(row, dict)]
        payload["_parsed_slots"] = parsed
        payload["_path"] = str(path)
        rows.append(payload)
    return sorted(rows, key=lambda row: f"{row.get('consultation_id') or Path(row['_path']).stem}.json")


def opinions_by_slot(consultations: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    by_slot: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for consultation in consultations:
        model = consultation.get("model_id") or ""
        parsed = consultation.get("_parsed_slots") or []
        for row in parsed:
            slot_id = str(row.get("slot_id") or "").strip()
            if not slot_id:
                continue
            by_slot[slot_id].append(
                {
                    "model_id": model,
                    "consultation_id": consultation.get("consultation_id"),
                    "consulted_at_europe_rome": consultation.get("consulted_at_europe_rome"),
                    "cost_usd": consultation.get("actual_cost_usd"),
                    "tokens": consultation.get("tokens") or {},
                    "card": row,
                }
            )
    return by_slot


def _sources(card: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    for source in card.get("sources") or []:
        if isinstance(source, str):
            match = DOI_RE.search(source)
            out.append({"title": source, "doi": match.group(0) if match else "", "status": "pending_verification"})
            continue
        if not isinstance(source, dict):
            continue
        doi = str(source.get("doi") or "")
        match = DOI_RE.search(doi) if doi else DOI_RE.search(json.dumps(source, ensure_ascii=False))
        item = dict(source)
        item["doi"] = match.group(0) if match else (doi or "")
        item["doi_format_valid"] = bool(match)
        item["status"] = "format_valid_pending_bibliographic_verification" if match else "pending_verification_no_doi"
        out.append(item)
    return out


def _opinion(model_id: str, slot_id: str, card: dict[str, Any]) -> ConsultantOpinion:
    variables = []
    for item in card.get("variables") or []:
        if isinstance(item, dict):
            variables.append(str(item.get("name") or item))
        else:
            variables.append(str(item))
    examples = []
    for item in card.get("numeric_examples") or []:
        if isinstance(item, dict):
            examples.append(item)
    return ConsultantOpinion(
        model_id=model_id,
        slot_id=slot_id,
        equation=str(card.get("equation_latex") or card.get("equation") or ""),
        variables=variables,
        hypotheses=[str(x) for x in (card.get("statistical_assumptions") or [])],
        sources=[
            (str(s.get("doi") or s.get("title") or s) if isinstance(s, dict) else str(s))
            for s in (card.get("sources") or [])
            if s is not None
        ],
        numerical_examples=examples,
        formula_class=str(card.get("formula_class") or "INTERPRETATION_ONLY"),
        raw_response_ref="",
    )


def build_registry_and_cards(science: ScienceTree, slots: list[Slot]) -> dict[str, Any]:
    consultations = load_consultations(science)
    by_slot = opinions_by_slot(consultations)
    rows: list[dict[str, Any]] = []
    divergence_report: list[dict[str, Any]] = []
    coverage = {"documented": 0, "partial": 0, "missing": 0, "unresolved_kept": 0, "by_family": defaultdict(int), "by_model": defaultdict(int)}

    for slot in slots:
        opinions = by_slot.get(slot.slot_id) or by_slot.get(str(slot.slot_id)) or []
        row = seed_card_row(slot)
        row["certification_state"] = "NOT_SCIENTIFICALLY_VALIDATED"
        row["consensus_is_not_proof"] = True
        if not opinions:
            row["scientific_resolution"] = (
                "No parsed theoretical consultation is available for this slot yet."
            )
            coverage["missing"] += 1
            if slot.is_unresolved:
                coverage["unresolved_kept"] += 1
            science.write_card(slot, row, markdown=render_enriched_markdown(slot, row, opinions, None))
            rows.append(row)
            continue

        coverage["documented"] += 1
        coverage["by_family"][slot.family] += 1
        for op in opinions:
            coverage["by_model"][op["model_id"]] += 1

        # Prefer a later / reasoner draft as the display equation, but keep all alternatives.
        prefer = {"anthropic/claude-sonnet-5.5": 4, "deepseek/deepseek-r1-0528": 3, "anthropic/claude-haiku-5.5": 2, "openai/gpt-5-mini": 2, "google/gemini-2.5-flash": 2, "qwen/qwen3.7-flash": 1}
        ranked = sorted(opinions, key=lambda item: prefer.get(item["model_id"], 0), reverse=True)
        primary = ranked[0]["card"]
        row["formula_name"] = primary.get("formula_name") or slot.name
        row["equation"] = primary.get("equation_latex") or primary.get("equation")
        row["variables"] = primary.get("variables")
        row["hypotheses"] = primary.get("statistical_assumptions")
        row["applicability_conditions"] = primary.get("applicability_conditions")
        row["verified_scientific_sources"] = _sources(primary)
        # Merge sources from all models
        merged_sources = []
        seen_doi = set()
        for op in opinions:
            for source in _sources(op["card"]):
                doi = (source.get("doi") or source.get("title") or "").lower()
                if doi and doi in seen_doi:
                    continue
                seen_doi.add(doi)
                merged_sources.append(source)
        row["verified_scientific_sources"] = merged_sources
        row["consulted_models"] = [op["model_id"] for op in opinions]
        row["model_versions"] = [op["model_id"] for op in opinions]
        row["original_responses"] = [op["consultation_id"] for op in opinions]
        row["cache_fingerprints"] = []
        row["python_implementation"] = None
        row["test_evidence"] = None
        tokens = {"input": 0, "output": 0, "reasoning": 0}
        cost = Decimal("0")
        for op in opinions:
            for key in tokens:
                tokens[key] += int((op.get("tokens") or {}).get(key) or 0)
            try:
                cost += Decimal(str(op.get("cost_usd") or "0"))
            except Exception:
                pass
        row["tokens_consumed"] = tokens
        row["cost_usd"] = format(cost, "f")

        comparison = None
        if len(opinions) >= 2:
            comparison = compare_opinions(
                [_opinion(op["model_id"], slot.slot_id, op["card"]) for op in opinions],
                current_highest_tier=2,
                unresolved=slot.is_unresolved,
            )
            row["divergences"] = [
                {"field": d.field, "severity": d.severity, "values": d.values} for d in comparison.divergences
            ]
            row["scientific_resolution"] = " ".join(comparison.notes)
            if comparison.divergences:
                divergence_report.append(
                    {
                        "slot_id": slot.slot_id,
                        "name": slot.name,
                        "family": slot.family,
                        "agreed": comparison.agreed,
                        "escalate_to_tier": comparison.escalate_to_tier,
                        "divergences": row["divergences"],
                        "models": row["consulted_models"],
                    }
                )
        else:
            row["divergences"] = []
            row["scientific_resolution"] = (
                "Single-model theoretical draft only; awaiting or lacking a second opinion. "
                "Not a scientific certification."
            )

        # Honesty rules
        if slot.is_unresolved:
            coverage["unresolved_kept"] += 1
            # Do not promote UNRESOLVED to a certified / invented formula.
            if (primary.get("formula_class") or "") != "STILL_UNRESOLVED" and not (primary.get("formula_name") and slot.name):
                row["formula_class"] = "STILL_UNRESOLVED"
            else:
                row["formula_class"] = primary.get("formula_class") or "STILL_UNRESOLVED"
            if row["formula_class"] != "STILL_UNRESOLVED":
                # Keep the vendor-documentation claim only as interpretation unless documentary.
                if row["formula_class"] not in {"VENDOR_DOCUMENTED_ORIGINAL", "STANDARD_SCIENTIFIC"}:
                    row["formula_class"] = "INTERPRETATION_ONLY"
            row["certification_state"] = "NOT_SCIENTIFICALLY_VALIDATED"
            row["scientific_resolution"] = (
                "UNRESOLVED slot: kept explicitly unidentified unless a cited documentary source "
                "identifies the original formula. " + (row.get("scientific_resolution") or "")
            ).strip()
        else:
            row["formula_class"] = primary.get("formula_class") or "INTERPRETATION_ONLY"

        # Extra theory fields stored alongside the registry row
        row["derivation_latex"] = primary.get("derivation_latex")
        row["theoretical_algorithm_steps"] = primary.get("theoretical_algorithm_steps")
        row["numeric_examples"] = primary.get("numeric_examples")
        row["limitations"] = primary.get("limitations")
        row["variants"] = primary.get("variants")
        row["prematch_live_applicability"] = primary.get("prematch_live_applicability")
        row["alternative_formulas"] = [
            {"model_id": op["model_id"], "equation_latex": (op["card"] or {}).get("equation_latex"), "formula_name": (op["card"] or {}).get("formula_name")}
            for op in opinions[1:]
        ]

        science.write_card(slot, row, markdown=render_enriched_markdown(slot, row, opinions, comparison))
        rows.append(row)

    registry = {
        "title": "FUTODDS Master Scientific Formula Registry",
        "single_source_of_truth": True,
        "certification_note": "Theoretical multi-AI documentation is NOT SCIENTIFICALLY_VALIDATED. Independent verification and OOS testing remain mandatory.",
        "updated_at_utc": datetime.now(timezone.utc).isoformat(),
        "coverage": {
            "documented": coverage["documented"],
            "missing": coverage["missing"],
            "unresolved_kept": coverage["unresolved_kept"],
            "by_family": dict(coverage["by_family"]),
            "by_model": dict(coverage["by_model"]),
        },
        "rows": rows,
    }
    science.initialize()
    (science.science / REGISTRY_FILENAME).write_text(
        json.dumps(registry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    # CSV projection
    import csv

    csv_path = science.science / "OPENROUTER_LAB_DRAFT_INDEX.csv"  # name must not match official *REGISTRY*.csv checks
    fieldnames = [
        "slot_id",
        "formula_name",
        "family",
        "formula_class",
        "certification_state",
        "consulted_models",
        "equation",
        "cost_usd",
        "scientific_resolution",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for slot, row in zip(slots, rows):
            writer.writerow(
                {
                    "slot_id": row.get("slot_id"),
                    "formula_name": row.get("formula_name") or slot.name,
                    "family": slot.family,
                    "formula_class": row.get("formula_class"),
                    "certification_state": row.get("certification_state"),
                    "consulted_models": "|".join(row.get("consulted_models") or []),
                    "equation": (row.get("equation") or "")[:500],
                    "cost_usd": row.get("cost_usd"),
                    "scientific_resolution": (row.get("scientific_resolution") or "")[:400],
                }
            )
    (science.science / "verification" / "DIVERGENCES.json").write_text(
        json.dumps({"count": len(divergence_report), "items": divergence_report}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return {"registry": registry, "divergences": divergence_report, "coverage": coverage, "consultations": len(consultations)}


def render_enriched_markdown(slot: Slot, row: dict[str, Any], opinions: list[dict[str, Any]], comparison: Any) -> str:
    title = row.get("formula_name") or slot.name or f"Slot {slot.slot_id}"
    lines = [
        f"# {slot.slot_id} — {title}",
        "",
        f"- Family: `{slot.family}`",
        f"- Category: {slot.category}",
        f"- Technical status: `{slot.technical_status}`",
        f"- Formula class: `{row.get('formula_class')}`",
        f"- Certification: `{row.get('certification_state')}`  ",
        "  **Theoretical documentation only — not a scientific certification.**",
        f"- Consulted models: {', '.join(f'`{m}`' for m in (row.get('consulted_models') or [])) or '_none yet_'}",
        "",
        "## Equation",
        "",
        "$$",
        str(row.get("equation") or "_not yet drafted_"),
        "$$",
        "",
    ]
    if row.get("derivation_latex"):
        lines += ["## Derivation", "", str(row["derivation_latex"]), ""]
    if row.get("variables"):
        lines += ["## Variables", "", "```json", json.dumps(row["variables"], indent=2, ensure_ascii=False), "```", ""]
    if row.get("theoretical_algorithm_steps"):
        lines += ["## Theoretical algorithm", ""]
        for step in row["theoretical_algorithm_steps"]:
            lines.append(f"- {step}")
        lines.append("")
    if row.get("numeric_examples"):
        lines += ["## Numeric examples", "", "```json", json.dumps(row["numeric_examples"], indent=2, ensure_ascii=False), "```", ""]
    if row.get("verified_scientific_sources"):
        lines += ["## Sources (pending bibliographic verification unless independently checked)", ""]
        for source in row["verified_scientific_sources"]:
            lines.append(f"- {json.dumps(source, ensure_ascii=False)}")
        lines.append("")
    if row.get("alternative_formulas"):
        lines += ["## Alternative formulas from other models", "", "```json", json.dumps(row["alternative_formulas"], indent=2, ensure_ascii=False), "```", ""]
    if row.get("divergences"):
        lines += ["## Divergences", "", "```json", json.dumps(row["divergences"], indent=2, ensure_ascii=False), "```", ""]
    lines += [
        "## Scientific resolution",
        "",
        str(row.get("scientific_resolution") or ""),
        "",
        "This card is a projection of the single Master Scientific Formula Registry.",
        "Multi-AI consensus is not a mathematical proof.",
        "",
    ]
    if slot.is_unresolved:
        lines += [
            "## UNRESOLVED",
            "",
            slot.unresolved_reason or "No recoverable name or formula on the original source.",
            "",
            "This slot remains explicitly UNRESOLVED until identified from a documentary source. No invented Futodds formula is attributed here.",
            "",
        ]
    return "\n".join(lines) + "\n"
