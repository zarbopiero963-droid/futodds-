"""Adapter to the pinned MASTER gates, operating on isolated files."""
from pathlib import Path

from .state import guard, require

INTRA = (
    "READ_PASS", "PRESERVATION_PASS", "ROUNDTRIP_PASS", "TRACEABILITY_PASS",
    "NESTED_COMPLETE_PASS", "QUERY_PASS", "TEMPORAL_PASS", "PARTITION_SIZE_PASS",
    "ANTI_LEAKAGE_PASS",
)
SPECIAL = ("BACK_LAY_ODDS_PASS", "OPTA_ITEMS_PASS", "PRESSURE_PASS",
           "TIME_WINDOWS_PASS", "DYNAMIC_FIELDS_PASS")


def logical(normalized, prefix, source):
    parts = sorted(normalized.glob(f"{prefix}__{source.stem}.part-*.parquet"))
    single = normalized / f"{prefix}__{source.name}"
    require(bool(parts) != single.is_file(), "GATE_PRODUCT_MISSING_OR_AMBIGUOUS")
    return parts or [single]


def normalize(source, root):
    from futodds.parquet_master import ingest, partition

    guard(root, source.stat().st_size)
    warehouse = root / "warehouse"
    report = ingest.ingest(source, warehouse, root / "local_checkpoints", force=True)
    require(report.get("normalization_status") == "NORMALIZATION_COMPLETE", "INGEST_INCOMPLETE")
    for item in sorted((warehouse / "normalized").glob("*.parquet")):
        guard(root, item.stat().st_size * 2)
        partition.partition_if_needed(item)
    return {"audit": report.get("audit_status"), "schema": report.get("schema_fingerprint")}


def certify(source, root, previous_source=None, previous_norm=None, first=False):
    from futodds.parquet_master import gates as checks, nested_verify, read_profile
    from . import science_checkpoint
    from . import state

    guard(root)
    norm = root / "warehouse" / "normalized"
    matches = logical(norm, "match_snapshots", source)
    nested = logical(norm, "nested_fields", source)
    residual = logical(norm, "residual_payloads", source)
    products = [item for item in sorted(norm.iterdir()) if item.is_file()]
    implementation = [Path(module.__file__) for module in
                      (checks, nested_verify, read_profile, science_checkpoint, state)] + [Path(__file__)]
    with science_checkpoint.ScienceCheckpoint(root / "science-checkpoint.json", source,
                                               products, implementation) as checkpoint:
        gates = checkpoint.stage("INTRA", lambda: checks.run_intra_file_gates(
            source, matches, nested, residual, checkpoint=checkpoint))
        coverage = checkpoint.stage("SPECIALIZED", lambda: checks.specialized_coverage(
            source, norm, source.stem))
    if previous_source is not None:
        previous_source = Path(previous_source)
        require(previous_source.name < source.name, "PREDECESSOR_ORDER")
        cross = checks.run_cross_file_gate(previous_source, logical(Path(previous_norm), "match_snapshots",
                                   previous_source), source, matches)
        if cross["cross_file"]["shared_event_ids"] == 0:
            cross["applicability"] = "NO_SHARED_EVENTS"
    else:
        require(first, "CHRONOLOGICAL_PREDECESSOR_MISSING")
        cross = {"applicability": "FIRST_ORIGINAL_IN_INVENTORY"}
    return {"intra": gates, "specialized": coverage, "cross": cross}


def check(gates):
    intra, special, cross = gates["intra"], gates["specialized"], gates["cross"]
    require(intra.get("status") == "MASTER_PASS_INTRA"
            and all(intra.get("gates", {}).get(key) is True for key in INTRA)
            and all(special.get(key) is True for key in SPECIAL), "SCIENTIFIC_GATE_FAILED")
    require(cross.get("CROSS_FILE_RECONSTRUCTION_PASS") is True
            or cross.get("applicability") == "FIRST_ORIGINAL_IN_INVENTORY"
            or (cross.get("applicability") == "NO_SHARED_EVENTS"
                and cross.get("cross_file", {}).get("shared_event_ids") == 0),
            "CROSS_FILE_GATE_FAILED")
