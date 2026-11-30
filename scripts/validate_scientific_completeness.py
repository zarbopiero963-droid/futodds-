#!/usr/bin/env python3
"""Permanent completeness validator for docs/science/ (all 511 cards).

Exit code 0 only when every slot has a complete card and no blockers exist.
Certification of any incomplete or unidentified slot is refused.
This script never calls OpenRouter and never reads API keys.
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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--science-root",
        default=str(ROOT / "docs" / "science" / "openrouter_lab"),
        help="Path to the docs/science tree",
    )
    parser.add_argument(
        "--catalog-csv",
        default=str(ROOT / "tests" / "fixtures" / "SCIENTIFIC_TRACEABILITY.csv"),
        help="511-slot SCIENTIFIC_TRACEABILITY.csv",
    )
    parser.add_argument("--json-out", default="", help="Optional path to write the report JSON")
    args = parser.parse_args(argv)

    report = validate_from_paths(args.science_root, args.catalog_csv)
    payload = report.to_dict()
    text = json.dumps(payload, indent=2, ensure_ascii=False)
    if args.json_out:
        Path(args.json_out).write_text(text + "\n", encoding="utf-8")
    print(text)
    if not report.certification_allowed:
        print(
            f"\nCERTIFICATION BLOCKED: {report.blocker_count} blocker(s), "
            f"{report.cards_found}/{report.expected_slots} complete cards.",
            file=sys.stderr,
        )
        return 2
    print("\nCERTIFICATION GATE: PASS (all 511 cards complete, no blockers).", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
