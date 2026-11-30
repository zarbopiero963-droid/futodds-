#!/usr/bin/env python3
"""Permanent documentation-completeness validator for the OpenRouter lab cards.

Exit code 0 only when every official 511-slot catalog entry has a complete
draft card and no blockers exist. This is **not** a scientific certification.
Certification of any incomplete or unidentified slot is refused.
This script never calls OpenRouter and never reads API keys.

The slot list is taken from the official catalog on main
(``src/futodds/science/data/catalog_511.json``), cross-checked against
``docs/science/MASTER_SCIENTIFIC_FORMULA_REGISTRY.csv`` and
``docs/catalog_511_status.json``. A test-fixture CSV may still be passed
explicitly for isolated unit tests.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from futodds.scientific_lab.completeness import validate_from_paths
from futodds.scientific_lab.link_audit import audit_links


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--science-root",
        default=str(ROOT / "docs" / "science" / "openrouter_lab"),
        help="Path to the docs/science tree",
    )
    parser.add_argument(
        "--catalog-csv",
        default=str(ROOT / "src" / "futodds" / "science" / "data" / "catalog_511.json"),
        help="Official 511-slot catalog (catalog_511.json, official registry CSV, catalog_511_status.json, or a test fixture)",
    )
    parser.add_argument("--json-out", default="", help="Optional path to write the report JSON")
    args = parser.parse_args(argv)

    report = validate_from_paths(args.science_root, args.catalog_csv)
    payload = report.to_dict()
    # When validating the lab tree in this repository, also check catalog/card/
    # consultation/spend links against the official 511-slot catalog.
    science_root = Path(args.science_root).resolve()
    if (science_root / "formulas").is_dir() and (ROOT / "docs" / "catalog_511_status.json").is_file():
        payload["link_audit"] = audit_links(ROOT)
        if not payload["link_audit"].get("ok"):
            # Link failures are documentation blockers, not a scientific certificate.
            payload["documentation_complete"] = False
            payload["ok"] = False
    text = json.dumps(payload, indent=2, ensure_ascii=False)
    if args.json_out:
        Path(args.json_out).write_text(text + "\n", encoding="utf-8")
    print(text)
    documentation_complete = report.documentation_complete and payload.get("link_audit", {}).get("ok", True)
    if not documentation_complete:
        print(
            f"\nDOCUMENTATION COMPLETENESS BLOCKED: {report.blocker_count} blocker(s), "
            f"{report.cards_found}/{report.expected_slots} complete cards. "
            "This is not a scientific certification.",
            file=sys.stderr,
        )
        return 2
    print(
        "\nDOCUMENTATION COMPLETENESS PASS "
        f"({report.cards_found}/{report.expected_slots} complete cards, no blockers). "
        "This is not a scientific certification.",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
