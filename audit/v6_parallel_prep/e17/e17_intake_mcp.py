"""Private, read-only local MCP lookup for a pinned E20 PL10 intake ledger."""
import argparse
from pathlib import Path
import re
import sqlite3
import sys

from e17_replay import ReplayError, serve

TOOL = "futodds_prematch_intake_lookup"
_SHA = re.compile(r"[a-f0-9]{64}")
_MAX_ORDINAL = 2**53 - 1
_KEYS = {"scope", "source_sha256", "source_ordinal", "scheduled_utc",
         "opaque_provisional_fixture", "opaque_source_locator", "block_sha256",
         "flags", "canonical_fixture_verified", "predictive_availability_attested"}


def description():
    return {"name": TOOL, "description": "Retrieve one private PRE-MATCH intake card, not a forecast.",
            "inputSchema": {"type": "object", "additionalProperties": False,
                            "required": ["source_ordinal"],
                            "properties": {"source_ordinal": {"type": "integer", "minimum": 0,
                                                               "maximum": _MAX_ORDINAL}}},
            "annotations": {"readOnlyHint": True, "destructiveHint": False,
                            "idempotentHint": True, "openWorldHint": False}}


class Intake:
    def __init__(self, directory, source_sha256, lookup):
        if not isinstance(source_sha256, str) or not _SHA.fullmatch(source_sha256):
            raise ReplayError("valid source SHA required")
        self.directory = Path(directory)
        self.source = source_sha256
        self.read = lookup

    def lookup(self, query):
        if (type(query) is not dict or set(query) != {"source_ordinal"}
                or type(query["source_ordinal"]) is not int
                or not 0 <= query["source_ordinal"] <= _MAX_ORDINAL):
            raise ReplayError("invalid intake lookup")
        ordinal = query["source_ordinal"]
        try:
            row = self.read(self.directory, self.source, ordinal)
        except (OSError, sqlite3.Error, ValueError, OverflowError):
            raise ReplayError("intake unavailable or failed integrity check") from None
        if row is None:
            return {"status": "NOT_FOUND", "card": None}
        if (type(row) is not dict or set(row) != _KEYS or row["source_sha256"] != self.source
                or row["source_ordinal"] != ordinal or row["canonical_fixture_verified"] is not False
                or row["predictive_availability_attested"] is not False):
            raise ReplayError("unqualified intake contract")
        return {"status": "INTAKE_ONLY", "card": row}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private-directory", type=Path, required=True)
    parser.add_argument("--source-sha256", required=True)
    args = parser.parse_args()
    try:
        # Fixed optional dependency, installed from the reviewed E20 source, not a client input.
        from e20_pl10_intake import lookup
        intake = Intake(args.private_directory, args.source_sha256, lookup)
    except (ImportError, ReplayError):
        parser.exit(2, "pinned E20 intake reader unavailable or invalid configuration\n")
    serve(sys.stdin.buffer, sys.stdout.buffer, intake, tool_description=description,
          server_name="futodds-e17-private-intake")


if __name__ == "__main__":
    main()
