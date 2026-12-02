#!/usr/bin/env python3
"""Fail-closed CLI for rebuilding PL-10 from PL-9 FEATURE_STORE."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from futodds.benchmark.pl10_rebuild import PL10RebuildError, rebuild_pl10


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--feature-store", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--apply", action="store_true", help="Create a new output directory; default is dry-run")
    parser.add_argument("--expected-parts", type=int, default=25)
    parser.add_argument("--expected-rows", type=int, default=272119)
    parser.add_argument("--plan", type=Path, help="Optional path for the machine-readable plan")
    args = parser.parse_args(argv)
    try:
        result = rebuild_pl10(
            args.feature_store,
            args.output_dir,
            apply=args.apply,
            expected_parts=args.expected_parts,
            expected_rows=args.expected_rows,
        )
    except PL10RebuildError as exc:
        print(json.dumps({"verdict": "BLOCKED", "error": str(exc)}, indent=2), file=sys.stderr)
        return 2
    payload = json.dumps(result, indent=2, sort_keys=True, default=str) + "\n"
    if args.plan:
        args.plan.parent.mkdir(parents=True, exist_ok=True)
        args.plan.write_text(payload, encoding="utf-8")
    print(payload, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
