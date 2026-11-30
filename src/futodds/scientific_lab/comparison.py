"""Compare theoretical consultant drafts to existing Python implementations (read-only)."""

from __future__ import annotations

import ast
import csv
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any


# Name / keyword heuristics from the 136 IMPLEMENTED slots onto science modules.
NAME_TO_MODULE = {
    "poisson": "futodds.science.distributions",
    "dixon-coles": "futodds.science.distributions",
    "dixon coles": "futodds.science.distributions",
    "bivariate poisson": "futodds.science.distributions",
    "negative binomial": "futodds.science.distributions",
    "gamma-poisson": "futodds.science.distributions",
    "skellam": "futodds.science.distributions",
    "zero-inflated": "futodds.science.distributions",
    "elo": "futodds.science.ratings",
    "attack": "futodds.science.ratings",
    "defence": "futodds.science.ratings",
    "defense": "futodds.science.ratings",
    "team strength": "futodds.science.ratings",
    "form": "futodds.science.ratings",
    "xpts": "futodds.science.engines_prematch",
    "kelly": "futodds.science.engines_prematch",
    "score matrix": "futodds.science.engines_prematch",
    "correct score": "futodds.science.engines_prematch",
    "shrinkage": "futodds.science.shrinkage",
    "bayesian": "futodds.science.shrinkage",
    "platt": "futodds.science.calibration",
    "isotonic": "futodds.science.calibration",
    "temperature": "futodds.science.calibration",
    "calibration": "futodds.science.calibration",
    "brier": "futodds.science.scoring",
    "crps": "futodds.science.scoring",
    "log loss": "futodds.science.scoring",
    "ece": "futodds.science.scoring",
    "reliability": "futodds.science.scoring",
    "overround": "futodds.science.scoring",
    "devig": "futodds.science.scoring",
    "implied": "futodds.science.scoring",
    "confidence interval": "futodds.science.scoring",
    "bootstrap": "futodds.science.scoring",
    "pace": "futodds.science.indicators_prematch",
    "draw risk": "futodds.science.indicators_prematch",
    "momentum": "futodds.science.indicators_prematch",
    "entropy": "futodds.science.indicators_core",
    "coefficient of variation": "futodds.science.indicators_core",
}


@dataclass
class ComparisonItem:
    slot_id: str
    name: str
    status: str
    module: str | None
    symbols: list[str]
    notes: str


def _functions_in_module(path: Path) -> list[str]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, SyntaxError):
        return []
    return [node.name for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]


def module_to_path(repo_root: Path, module: str) -> Path | None:
    rel = Path(*module.split("."))
    candidate = repo_root / "src" / f"{rel}.py"
    return candidate if candidate.exists() else None


def suggest_module(name: str) -> str | None:
    key = (name or "").strip().lower()
    if not key:
        return None
    for needle, module in NAME_TO_MODULE.items():
        if needle in key:
            return module
    return None


def compare_slots(slots, cards_by_id: dict[str, dict[str, Any]], repo_root: Path) -> list[ComparisonItem]:
    items: list[ComparisonItem] = []
    for slot in slots:
        card = cards_by_id.get(slot.slot_id) or {}
        implemented = slot.technical_status == "IMPLEMENTED"
        module = suggest_module(slot.name or card.get("formula_name") or "")
        symbols: list[str] = []
        notes = []
        if not implemented:
            items.append(
                ComparisonItem(
                    slot_id=slot.slot_id,
                    name=slot.name,
                    status="no_existing_implementation",
                    module=None,
                    symbols=[],
                    notes="No IMPLEMENTED Python symbol is recorded for this slot; theoretical draft only.",
                )
            )
            continue
        path = module_to_path(repo_root, module) if module else None
        if path:
            symbols = _functions_in_module(path)
        equation = (card.get("equation") or "")
        if module and equation:
            notes.append(
                f"Existing implementation lives in `{module}`. Compare the theoretical equation with the "
                f"Python symbols {', '.join(symbols[:8]) or '(module unreadable)'}."
            )
            # Lightweight discrepancy heuristics (documentation, not certification).
            eq = equation.lower()
            if "dixon" in (slot.name or "").lower() and "rho" not in eq and "\\rho" not in eq and "tau" not in eq:
                notes.append("Possible gap: Dixon-Coles correction (τ/ρ) not obviously present in the theoretical equation text.")
            if "poisson" in (slot.name or "").lower() and "e^" not in eq and "exp" not in eq and "\\lambda" not in eq and "lambda" not in eq:
                notes.append("Possible gap: Poisson λ / exponential term not obviously present in the drafted equation.")
            if "kelly" in (slot.name or "").lower() and "b" not in eq.lower() and "odds" not in eq.lower():
                notes.append("Review Kelly stake definition against engines_prematch.kelly_fraction.")
            status = "implemented_and_drafted"
        elif module:
            notes.append(f"Mapped to `{module}` but the theoretical equation is still empty.")
            status = "implemented_missing_draft"
        else:
            notes.append("IMPLEMENTED in the catalog, but no automatic module mapping was found; manual review required.")
            status = "implemented_unmapped"
        items.append(
            ComparisonItem(
                slot_id=slot.slot_id,
                name=slot.name,
                status=status,
                module=module,
                symbols=symbols,
                notes=" ".join(notes),
            )
        )
    return items


def write_comparison_markdown(path: Path, items: list[ComparisonItem]) -> None:
    implemented = [i for i in items if i.status.startswith("implemented")]
    drafted = [i for i in implemented if i.status == "implemented_and_drafted"]
    gaps = [i for i in implemented if i.status != "implemented_and_drafted"]
    flagged = [i for i in drafted if "Possible gap" in i.notes or "Review Kelly" in i.notes]
    lines = [
        "# OpenRouter theoretical drafts vs existing Python implementations",
        "",
        "This is a **documentation comparison**, not a scientific certification. ",
        "Existing code was read read-only from the FUTODDS science package. ",
        "No slot is marked `SCIENTIFICALLY_VALIDATED` on the basis of this comparison.",
        "",
        f"- Implemented slots considered: {len(implemented)}",
        f"- Implemented slots with a theoretical draft and a module mapping: {len(drafted)}",
        f"- Implemented slots still unmapped or missing a draft: {len(gaps)}",
        f"- Heuristic discrepancy flags (manual review required): {len(flagged)}",
        "",
        "## Heuristic flags",
        "",
    ]
    if not flagged:
        lines.append("_No automatic flags at this time. Manual review of key formulas (Poisson, Dixon-Coles, Elo, Kelly, calibration) is still required._")
        lines.append("")
    for item in flagged:
        lines += [f"### {item.slot_id} — {item.name}", "", f"- Module: `{item.module}`", f"- Notes: {item.notes}", ""]
    lines += ["## Implemented slots without an automatic mapping", ""]
    for item in gaps[:80]:
        lines.append(f"- `{item.slot_id}` {item.name}: {item.notes}")
    lines.append("")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
