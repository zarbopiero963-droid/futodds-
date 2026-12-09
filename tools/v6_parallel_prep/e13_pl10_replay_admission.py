"""Read-only PL10 diagnostic; its FT rows are not observed outcome events."""
from collections import Counter
from datetime import datetime, timezone
from hashlib import file_digest

COLUMNS = ("match_entity_id", "entity_confidence", "kickoff", "is_tbc",
           "is_primary", "is_history_eligible", "is_eval_eligible", "status",
           "home_goals", "away_goals")


def audit(rows):
    """Report PL10's structural capacity; emit no scores, labels or fixtures.

    In this source schema a kickoff is not an observation clock; CERTAIN
    describes an internal match cluster, not a provider identity attestation.
    The report cannot award authentic replay/training/evaluation admission.
    """
    counts = Counter(total=0)
    identities = Counter()
    earliest = latest = None
    earliest_count = latest_count = 0
    for row in rows:
        counts["total"] += 1
        kickoff = row["kickoff"]
        if isinstance(kickoff, datetime) and kickoff.utcoffset() is not None:
            kick = kickoff.astimezone(timezone.utc)
            if earliest is None or kick < earliest:
                earliest, earliest_count = kick, 1
            elif kick == earliest:
                earliest_count += 1
            if latest is None or kick > latest:
                latest, latest_count = kick, 1
            elif kick == latest:
                latest_count += 1
        else:
            counts["missing_kickoff"] += 1
        if not (row["is_primary"] is True and row["is_history_eligible"] is True
                and row["is_eval_eligible"] is True and row["status"] == "FT"
                and all(type(g) is int and 0 <= g <= 100 for g in
                        (row["home_goals"], row["away_goals"]))):
            continue
        counts["structural_ft"] += 1
        counts["local_" + (row["entity_confidence"].lower() if
               row["entity_confidence"] in ("CERTAIN", "PROBABLE", "UNRESOLVED")
               else "unknown")] += 1
        if (row["entity_confidence"] == "CERTAIN" and row["is_tbc"] is False
                and isinstance(kickoff, datetime) and kickoff.utcoffset() is not None
                and type(row["match_entity_id"]) is str and row["match_entity_id"].strip()):
            identities[row["match_entity_id"]] += 1
    return {"scope": "PL10_STRUCTURAL_ONLY",
            "source_counts": dict(sorted(counts.items())),
            "provisional_unique_candidates": sum(n == 1 for n in identities.values()),
            "provisional_duplicate_rows": sum(n for n in identities.values() if n > 1),
            "earliest_kickoff": earliest.isoformat() if earliest is not None else None,
            "earliest_ties": earliest_count,
            "latest_kickoff": latest.isoformat() if latest is not None else None,
            "latest_ties": latest_count,
            "authentic_outcomes_admitted": 0, "first_pronosticable": None,
            "blockers": ["NO_ATTESTED_CANONICAL_IDENTITY", "NO_OBSERVED_CONTEXT_CLOCK",
                         "NO_OBSERVED_REGULATION_OUTCOME_CLOCK"],
            "pit_certified": False, "promotion": False}


def audit_parquet(path, *, expected_sha256):
    """Read pinned local candidate bytes; no signup, network, or warehouse I/O."""
    import pyarrow.parquet as pq

    with open(path, "rb") as file:
        observed = file_digest(file, "sha256").hexdigest()
        if observed != expected_sha256:
            raise ValueError("PL10 candidate SHA-256 mismatch")
        file.seek(0)
        source = pq.ParquetFile(file)
        rows = (row for batch in source.iter_batches(batch_size=8192, columns=COLUMNS)
                for row in batch.to_pylist())
        report = audit(rows)
        file.seek(0)
        if file_digest(file, "sha256").hexdigest() != observed:
            raise ValueError("PL10 candidate changed during audit")
    return {**report, "artifact_sha256": observed}
