import hashlib
import json
import uuid

import pytest

from futodds.parquet_master.consolidation import (
    ConsolidationPlanError,
    build_dry_run_plan,
    make_successor_run_id,
)

NOW = "2026-12-01T00:00:00Z"
H = "a" * 64


def artifact(day, n):
    return {
        "logical_name": f"product-{n:02d}",
        "physical_name": f"{day}-{n:02d}.parquet",
        "drive_file_id": f"id-{day}-{n}",
        "drive_url": f"https://drive.google.com/file/d/id-{day}-{n}/view",
        "logical_path": f"LOSSLESS/{day}",
        "size_bytes": 100 + n,
        "sha256": f"{n:064x}",
        "rows": 10 + n,
        "schema_version": "1",
        "schema": {"x": {"type": "int64", "nullable": False}},
        "provenance": {"source": "fixture"},
        "role": "official-product",
        "dependencies": [],
        "verification_status": "VERIFIED",
    }


def snapshot():
    return {
        "previous_run_id": "codex:previous",
        "successor_run_id": f"successor:grok:{uuid.UUID(int=1)}",
        "official_checkpoint_sha256": H,
        "official_sqlite_sha256": H,
        "official_manifest_set_sha256": H,
        "timestamps": {
            "payload_time": NOW,
            "drive_modified_time": NOW,
            "commit_time": NOW,
        },
        "days": {
            "2025-09-16": {
                "source_tier": "isolated-recertification",
                "artifacts": [artifact("2025-09-16", 1)],
            },
            "2025-09-17": {
                "source_tier": "official",
                "artifacts": [artifact("2025-09-17", i) for i in range(1, 17)],
            },
            "2025-09-18": {
                "source_tier": "NORMALIZED+LOSSLESS",
                "artifacts": [artifact("2025-09-18", 1)],
            },
        },
    }


def test_dry_run_is_deterministic_and_independent_hash_oracle():
    first = build_dry_run_plan(snapshot(), as_of_utc=NOW)
    second = build_dry_run_plan(snapshot(), as_of_utc=NOW)
    assert first == second and first["verdict"] == "PASS"
    claimed = first.pop("plan_sha256")
    encoded = json.dumps(
        first, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode()
    assert claimed == hashlib.sha256(encoded).hexdigest()


def test_presence_without_verified_evidence_is_blocked():
    data = snapshot()
    data["days"]["2025-09-16"]["artifacts"][0]["verification_status"] = "DECLARED_ONLY"
    plan = build_dry_run_plan(data, as_of_utc=NOW)
    assert plan["verdict"] == "BLOCKED"
    assert plan["mutations"] == []


def test_requires_exactly_sixteen_products_for_september_17():
    data = snapshot()
    data["days"]["2025-09-17"]["artifacts"].pop()
    errors = build_dry_run_plan(data, as_of_utc=NOW)["errors"]
    assert "expected-16-artifacts" in " ".join(errors)


@pytest.mark.parametrize("field", ["schema", "sha256", "drive_file_id", "rows"])
def test_incomplete_artifact_blocks(field):
    data = snapshot()
    del data["days"]["2025-09-18"]["artifacts"][0][field]
    assert build_dry_run_plan(data, as_of_utc=NOW)["verdict"] == "BLOCKED"


def test_clock_skew_is_fail_closed():
    data = snapshot()
    data["timestamps"]["drive_modified_time"] = "2026-11-30T23:00:00Z"
    plan = build_dry_run_plan(data, as_of_utc=NOW, clock_skew_tolerance_seconds=300)
    assert "clock-skew:drive_modified_time" in plan["errors"]


def test_successor_is_unique_nonempty_and_linked():
    run_id = make_successor_run_id("grok-vps", nonce=uuid.UUID(int=2))
    assert run_id == "successor:grok-vps:00000000-0000-0000-0000-000000000002"
    data = snapshot()
    data["successor_run_id"] = ""
    with pytest.raises(ConsolidationPlanError):
        build_dry_run_plan(data, as_of_utc=NOW)


def test_dry_run_never_enables_apply_or_official_writes():
    plan = build_dry_run_plan(snapshot(), as_of_utc=NOW)
    assert plan["mode"] == "dry-run"
    assert plan["official_writes"] is False
    assert plan["apply_enabled"] is False
