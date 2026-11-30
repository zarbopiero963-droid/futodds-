#!/usr/bin/env python3
"""Build 511 scientific cards, the registry, divergences, and the implementation comparison."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from futodds.scientific_lab.batching import PROFILE_PRODUCTION_DEEP, load_slots
from futodds.scientific_lab.build_docs import build_registry_and_cards
from futodds.scientific_lab.comparison import compare_slots, write_comparison_markdown
from futodds.scientific_lab.documentation import ScienceTree

CSV = ROOT / "tests" / "fixtures" / "SCIENTIFIC_TRACEABILITY.csv"
# Official cards + MASTER registry live in docs/science/. Lab drafts go in openrouter_lab/.
SCIENCE = ROOT / "docs" / "science" / "openrouter_lab"
REPO = ROOT  # compare against the science package in this checkout (rebase on 8b166fbc)



def main() -> int:
    slots = load_slots(CSV)
    tree = ScienceTree(SCIENCE)
    tree.initialize()
    result = build_registry_and_cards(tree, slots)
    cards = {row["slot_id"]: row for row in result["registry"]["rows"]}
    items = compare_slots(slots, cards, REPO)
    write_comparison_markdown(SCIENCE / "verification" / "OPENROUTER_VS_EXISTING_HEURISTIC_COMPARISON.md", items)
    # The curated comparison against main 8b166fbc is maintained at
    # docs/science/OPENROUTER_VS_EXISTING_COMPARISON.md and is not overwritten here.
    coverage = result["coverage"]
    print(json.dumps({
        "consultations": result["consultations"],
        "documented": coverage["documented"],
        "missing": coverage["missing"],
        "unresolved_kept": coverage["unresolved_kept"],
        "by_family": dict(coverage["by_family"]),
        "by_model": dict(coverage["by_model"]),
        "divergences": len(result["divergences"]),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
