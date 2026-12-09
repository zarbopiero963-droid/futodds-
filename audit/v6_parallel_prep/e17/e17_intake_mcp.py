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
    return {"name": TOOL, "description": "Retrieve one private PRE-MATCH card with optional archived descriptive evidence; never a forecast.",
            "inputSchema": {"type": "object", "additionalProperties": False,
                            "required": ["source_ordinal"],
                            "properties": {"source_ordinal": {"type": "integer", "minimum": 0,
                                                               "maximum": _MAX_ORDINAL}}},
            "annotations": {"readOnlyHint": True, "destructiveHint": False,
                            "idempotentHint": True, "openWorldHint": False}}


class Intake:
    def __init__(self, directory, source_sha256, lookup, *, quality=None, observations=None):
        if not isinstance(source_sha256, str) or not _SHA.fullmatch(source_sha256):
            raise ReplayError("valid source SHA required")
        self.directory = Path(directory)
        self.source = source_sha256
        self.read = lookup
        self.quality = quality
        self.observations = observations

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
        details = {}
        try:
            if self.quality is not None:
                quality = self.quality(ordinal)
                if quality is not None:
                    if (quality["source_sha256"] != self.source or quality["source_ordinal"] != ordinal
                            or quality["scope"] != "NORMALIZED_PREMATCH_ONLY__ORIGINAL_NOT_COMPARED"
                            or not _SHA.fullmatch(quality["quality_block_sha256"])):
                        raise ValueError("unbound quality row")
                    # Always bounded: 576 column names could exceed one stdio reply.
                    details["completeness"] = {"scope": quality["scope"], "columns": quality["columns"],
                                               "block_sha256": quality["quality_block_sha256"],
                                               "counts": {k: len(v) for k,v in quality["quality"].items()}}
                else:
                    details["completeness"] = None
            if self.observations is not None:
                observation = self.observations(ordinal)
                if observation is not None:
                    if (observation["source_sha256"] != self.source or observation["row_ordinal"] != ordinal
                            or observation["intake_block_sha256"] != row["block_sha256"]
                            or observation["scope"] != "DESCRIPTIVE_PL10_ROW_ONLY_UNAUTHENTICATED_OUTCOME"
                            or observation["provider_authenticated"] is not False
                            or observation["predictive"] is not False):
                        raise ValueError("unbound descriptive row")
                    details["archived_evidence"] = observation
                else:
                    details["archived_evidence"] = None
        except (OSError, sqlite3.Error, ValueError, OverflowError, TypeError, KeyError):
            raise ReplayError("descriptive evidence unavailable or failed integrity check") from None
        return {"status": "INTAKE_WITH_DESCRIPTIVE_EVIDENCE" if any(v is not None for v in details.values())
                else "INTAKE_ONLY", "card": row, **details}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private-directory", type=Path, required=True)
    parser.add_argument("--source-sha256", required=True)
    parser.add_argument("--quality-directory", type=Path)
    parser.add_argument("--observations-directory", type=Path)
    parser.add_argument("--observations-version-sha256")
    args = parser.parse_args()
    try:
        # Fixed optional dependency, installed from the reviewed E20 source, not a client input.
        from e20_pl10_intake import lookup
        quality = observations = None
        if args.quality_directory is not None:
            from e20_pl10_quality_cards import lookup as quality_lookup
            quality = lambda ordinal: quality_lookup(args.quality_directory, args.source_sha256, ordinal)
        if args.observations_directory is not None or args.observations_version_sha256 is not None:
            if args.observations_directory is None or not _SHA.fullmatch(args.observations_version_sha256 or ""):
                raise ReplayError("archived evidence requires directory and pinned recipe")
            from e20_pl10_row_evidence import lookup as observations_lookup
            observations = lambda ordinal: observations_lookup(args.observations_directory, args.source_sha256,
                                                               ordinal, args.observations_version_sha256)
        intake = Intake(args.private_directory, args.source_sha256, lookup, quality=quality, observations=observations)
    except (ImportError, ReplayError):
        parser.exit(2, "pinned E20 intake reader unavailable or invalid configuration\n")
    serve(sys.stdin.buffer, sys.stdout.buffer, intake, tool_description=description,
          server_name="futodds-e17-private-intake")


if __name__ == "__main__":
    main()
