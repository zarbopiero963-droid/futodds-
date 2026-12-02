import hashlib
import json
import uuid

import pytest

from futodds.parquet_master.consolidation_cli import main as consolidation_cli_main
from futodds.parquet_master.consolidation_persistent import PersistentIsolatedBackend
from futodds.parquet_master.consolidation_transaction import (
    InMemoryTransactionalBackend,
    IsolatedConsolidationTransaction,
    TransactionConflict,
)

from futodds.parquet_master.consolidation import (
    AppendOnlyJournal,
    ConsolidationPlanError,
    authorize_apply,
    build_dry_run_plan,
    build_self_contained_manifests,
    compare_manifest_sqlite_checkpoint,
    make_successor_run_id,
    validate_plan,
    verify_schema_compatibility,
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
        "layout": {"format": "parquet", "partitioning": ["day"]},
        "semantics": {"grain": "one-row-per-fixture", "units": {}},
        "provenance": {"source": "fixture"},
        "role": "official-product",
        "dependencies": [],
        "verification_status": "VERIFIED",
        "verification_evidence": {
            "reference_reachable": True,
            "remote_readback": True,
            "sha256_verified": f"{n:064x}",
            "size_bytes_verified": 100 + n,
            "rows_verified": 10 + n,
            "verified_at_utc": NOW,
            "method": "isolated-fixture-independent-readback",
        },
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


def test_missing_provenance_tier_is_blocked_at_plan_creation():
    data = snapshot()
    data["days"]["2025-09-16"]["source_tier"] = ""
    plan = build_dry_run_plan(data, as_of_utc=NOW)
    assert plan["verdict"] == "BLOCKED"
    assert "2025-09-16:missing-source-tier" in plan["errors"]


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


@pytest.mark.parametrize(
    ("field", "value", "expected_error"),
    [
        ("size_bytes", "100", "invalid:size_bytes"),
        ("size_bytes", 0, "invalid:size_bytes"),
        ("rows", -1, "invalid:rows"),
        ("drive_url", "https://drive.google.com/file/d/wrong/view", "invalid:drive_url"),
        ("schema", {}, "invalid:schema"),
        ("layout", {}, "invalid:layout"),
        ("semantics", {}, "invalid:semantics"),
        ("provenance", {}, "invalid:provenance"),
        ("dependencies", ["product-a", "product-a"], "invalid:dependencies"),
    ],
)
def test_artifact_metadata_must_be_semantically_valid(
    field, value, expected_error
):
    data = snapshot()
    data["days"]["2025-09-16"]["artifacts"][0][field] = value
    plan = build_dry_run_plan(data, as_of_utc=NOW)
    assert plan["verdict"] == "BLOCKED"
    assert any(expected_error in error for error in plan["errors"])


def test_decimal_scale_cannot_exceed_precision():
    data = snapshot()
    data["days"]["2025-09-16"]["artifacts"][0]["schema"]["price"] = {
        "type": "decimal128", "nullable": False, "precision": 4, "scale": 5,
    }
    plan = build_dry_run_plan(data, as_of_utc=NOW)
    assert plan["verdict"] == "BLOCKED"
    assert any("missing-decimal-precision" in error for error in plan["errors"])


@pytest.mark.parametrize(
    ("field", "value", "expected_error"),
    [
        ("reference_reachable", False, "reference-unreachable"),
        ("remote_readback", False, "remote-readback-not-verified"),
        ("sha256_verified", "f" * 64, "verified-sha256-mismatch"),
        ("size_bytes_verified", 999, "verified-size-mismatch"),
        ("rows_verified", 999, "verified-rows-mismatch"),
        ("verified_at_utc", "not-utc", "verification_evidence.verified_at_utc"),
        ("method", "", "verification-method-missing"),
    ],
)
def test_declared_verified_requires_matching_readback_evidence(
    field, value, expected_error
):
    data = snapshot()
    evidence = data["days"]["2025-09-16"]["artifacts"][0][
        "verification_evidence"
    ]
    evidence[field] = value
    plan = build_dry_run_plan(data, as_of_utc=NOW)
    assert plan["verdict"] == "BLOCKED"
    assert any(expected_error in error for error in plan["errors"])


def test_stale_readback_evidence_is_clock_skew_blocked():
    data = snapshot()
    data["days"]["2025-09-16"]["artifacts"][0]["verification_evidence"][
        "verified_at_utc"
    ] = "2026-11-30T00:00:00Z"
    plan = build_dry_run_plan(data, as_of_utc=NOW)
    assert plan["verdict"] == "BLOCKED"
    assert (
        "clock-skew:2025-09-16:product-01:verification_evidence"
        in plan["errors"]
    )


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


def test_validate_plan_detects_tamper_and_changed_preconditions():
    plan = build_dry_run_plan(snapshot(), as_of_utc=NOW)
    assert validate_plan(plan, current_preconditions=plan["preconditions"])["verdict"] == "PASS"
    tampered = dict(plan)
    tampered["mutations"] = ["unexpected-write"]
    assert "plan-hash-mismatch" in validate_plan(tampered)["errors"]
    changed = dict(plan["preconditions"])
    changed["official_sqlite_sha256"] = "b" * 64
    assert "current-preconditions-changed" in validate_plan(
        plan, current_preconditions=changed
    )["errors"]


@pytest.mark.parametrize(
    ("mutation", "expected_error"),
    [
        (lambda p: p["actual"]["days"][0]["artifacts"][0].update(
            verification_status="DECLARED_ONLY"
        ), "not-verified"),
        (lambda p: p["actual"]["days"][1]["artifacts"].pop(),
         "expected-16-artifacts"),
        (lambda p: p["actual"]["days"].reverse(), "actual-day-sequence-mismatch"),
        (lambda p: p["actual"]["timestamps"].update(
            drive_modified_time="2026-11-30T00:00:00Z"
        ), "clock-skew:drive_modified_time"),
        (lambda p: p.update(mutations=["atomic-promote-staged-state"]),
         "unexpected-mutation-plan"),
    ],
)
def test_rehashed_forged_plan_cannot_bypass_semantic_validation(
    mutation, expected_error
):
    forged = build_dry_run_plan(snapshot(), as_of_utc=NOW)
    mutation(forged)
    forged.pop("plan_sha256")
    forged["plan_sha256"] = hashlib.sha256(
        json.dumps(
            forged, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        ).encode()
    ).hexdigest()
    result = validate_plan(forged, current_preconditions=forged["preconditions"])
    assert result["verdict"] == "BLOCKED"
    assert any(expected_error in error for error in result["errors"])
    assert authorize_apply(
        forged,
        current_preconditions=forged["preconditions"],
        explicit_authorization=True,
        authorised_vps=True,
        pr16_approved=True,
        valid_lock=True,
        fencing_token=99,
    )["verdict"] == "BLOCKED"


def test_apply_is_disabled_until_every_gate_and_fence_match():
    plan = build_dry_run_plan(snapshot(), as_of_utc=NOW)
    blocked = authorize_apply(plan, current_preconditions=plan["preconditions"])
    assert blocked["verdict"] == "BLOCKED"
    assert blocked["apply_performed"] is False
    ready = authorize_apply(
        plan,
        current_preconditions=plan["preconditions"],
        explicit_authorization=True,
        authorised_vps=True,
        pr16_approved=True,
        valid_lock=True,
        fencing_token=7,
    )
    assert ready["verdict"] == "PASS"
    assert ready["apply_performed"] is False


def test_journal_hash_chain_idempotent_retry_and_conflict():
    plan = build_dry_run_plan(snapshot(), as_of_utc=NOW)
    journal = AppendOnlyJournal()
    kwargs = {
        "event_id": "stage-1",
        "event_type": "STAGE",
        "payload": {"day": "2025-09-16"},
        "timestamp_utc": NOW,
        "plan_sha256": plan["plan_sha256"],
        "precondition_hash": plan["precondition_hash"],
        "fencing_token": 7,
    }
    first = journal.append(**kwargs)
    assert journal.append(**kwargs) == first
    assert len(journal.entries) == 1
    assert journal.verify()["verdict"] == "PASS"
    with pytest.raises(ConsolidationPlanError, match="conflicting retry"):
        journal.append(**{**kwargs, "payload": {"day": "2025-09-17"}})


def test_journal_rejects_tamper_reorder_and_stale_fence():
    plan = build_dry_run_plan(snapshot(), as_of_utc=NOW)
    journal = AppendOnlyJournal()
    entry = journal.append(
        event_id="stage-1",
        event_type="STAGE",
        payload={"day": "2025-09-16"},
        timestamp_utc=NOW,
        plan_sha256=plan["plan_sha256"],
        precondition_hash=plan["precondition_hash"],
        fencing_token=9,
    )
    tampered = dict(entry)
    tampered["payload"] = {"day": "2025-09-18"}
    with pytest.raises(ConsolidationPlanError, match="hash mismatch"):
        AppendOnlyJournal([tampered])
    with pytest.raises(ConsolidationPlanError, match="fencing token"):
        AppendOnlyJournal().append(
            event_id="bad",
            event_type="STAGE",
            payload={},
            timestamp_utc=NOW,
            plan_sha256=plan["plan_sha256"],
            precondition_hash=plan["precondition_hash"],
            fencing_token=0,
        )


def test_schema_contract_checks_nullability_precision_layout_and_semantics():
    data = snapshot()
    data["days"]["2025-09-18"]["artifacts"][0]["schema"]["x"].pop("nullable")
    assert build_dry_run_plan(data, as_of_utc=NOW)["verdict"] == "BLOCKED"
    data = snapshot()
    data["days"]["2025-09-18"]["artifacts"][0]["schema"]["price"] = {
        "type": "decimal128", "nullable": False
    }
    errors = build_dry_run_plan(data, as_of_utc=NOW)["errors"]
    assert any("missing-decimal-precision" in error for error in errors)


def test_cross_day_schema_incompatibility_blocks_rebuild():
    plan = build_dry_run_plan(snapshot(), as_of_utc=NOW)
    incompatible = json.loads(json.dumps(plan))
    incompatible["actual"]["days"][2]["artifacts"][0]["schema"]["x"]["type"] = "string"
    unsigned = dict(incompatible)
    unsigned.pop("plan_sha256")
    incompatible["plan_sha256"] = hashlib.sha256(
        json.dumps(unsigned, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    ).hexdigest()
    result = verify_schema_compatibility(incompatible)
    assert result["verdict"] == "BLOCKED"
    assert any("schema-incompatible:product-01" in error for error in result["errors"])


def test_manifest_and_artifact_commits_are_deterministic_and_self_contained():
    plan = build_dry_run_plan(snapshot(), as_of_utc=NOW)
    first = build_self_contained_manifests(plan)
    second = build_self_contained_manifests(plan)
    assert first == second and first["verdict"] == "PASS"
    assert len(first["manifests"]) == 3
    assert len(first["artifact_commits"]) == 18
    artifact = first["manifests"][0]["artifacts"][0]
    for field in (
        "drive_file_id", "drive_url", "logical_path", "size_bytes", "sha256",
        "rows", "schema_version", "schema", "layout", "semantics",
        "provenance", "role", "dependencies", "verification_status",
        "verification_evidence",
    ):
        assert field in artifact


def test_three_way_reconciliation_detects_missing_changed_and_checkpoint_order():
    plan = build_dry_run_plan(snapshot(), as_of_utc=NOW)
    rebuilt = build_self_contained_manifests(plan)
    commits = list(rebuilt["artifact_commits"])
    days = ["2025-09-16", "2025-09-17", "2025-09-18"]
    assert compare_manifest_sqlite_checkpoint(
        rebuilt, sqlite_artifact_commits=commits, checkpoint_days=days
    )["verdict"] == "PASS"
    broken = [dict(item) for item in commits[1:]]
    broken[0]["day"] = "changed"
    result = compare_manifest_sqlite_checkpoint(
        rebuilt,
        sqlite_artifact_commits=broken,
        checkpoint_days=list(reversed(days)),
    )
    assert result["verdict"] == "BLOCKED"
    assert any(error.startswith("sqlite-missing:") for error in result["errors"])
    assert "checkpoint-day-sequence-mismatch" in result["errors"]


def transaction_fixture():
    plan = build_dry_run_plan(snapshot(), as_of_utc=NOW)
    backend = InMemoryTransactionalBackend(
        {"status": "BEFORE", "records": ["preserved"]}, etag=11
    )
    transaction = IsolatedConsolidationTransaction(
        plan=plan, backend=backend, fencing_token=23, timestamp_utc=NOW
    )
    return plan, backend, transaction


def test_isolated_transaction_stage_commit_double_run_and_rollback():
    plan, backend, tx = transaction_fixture()
    before = backend.read_state()
    stage = tx.stage(current_preconditions=plan["preconditions"])
    assert stage["before_etag"] == "11"
    assert tx.stage(current_preconditions=plan["preconditions"]) == stage
    assert tx.recover() == {"status": "STAGED", "next_action": "commit"}
    assert tx.commit()["status"] == "COMMITTED"
    assert tx.commit()["status"] == "ALREADY_COMMITTED"
    assert backend.read_state().value["status"] == "CONSOLIDATED"
    assert tx.recover()["status"] == "COMMITTED"
    assert tx.rollback()["status"] == "ROLLED_BACK"
    assert tx.rollback()["status"] == "ALREADY_ROLLED_BACK"
    restored = backend.read_state().value
    assert restored["records"] == before.value["records"]
    assert restored["fencing_token"] == 23
    assert tx.recover()["status"] == "ROLLED_BACK"


def test_transaction_recovery_after_interruption_between_stage_and_commit():
    plan, backend, tx = transaction_fixture()
    tx.stage(current_preconditions=plan["preconditions"])
    resumed = IsolatedConsolidationTransaction(
        plan=plan, backend=backend, fencing_token=23, timestamp_utc=NOW
    )
    assert resumed.recover() == {"status": "STAGED", "next_action": "commit"}
    assert resumed.commit()["status"] == "COMMITTED"


def test_transaction_cas_conflict_and_stale_fence_fail_closed():
    plan, backend, tx = transaction_fixture()
    tx.stage(current_preconditions=plan["preconditions"])
    backend.cas_state(
        expected_etag="11", fencing_token=30, value={"status": "FOREIGN"}
    )
    with pytest.raises(TransactionConflict, match="CAS precondition"):
        tx.commit()
    with pytest.raises(TransactionConflict, match="stale fencing"):
        backend.cas_state(
            expected_etag=backend.read_state().etag,
            fencing_token=22,
            value={"status": "STALE"},
        )


def test_transaction_refuses_official_backend_and_changed_preconditions():
    with pytest.raises(ConsolidationPlanError, match="refuses official"):
        InMemoryTransactionalBackend({}, official=True)
    plan, _, tx = transaction_fixture()
    changed = dict(plan["preconditions"])
    changed["official_checkpoint_sha256"] = "b" * 64
    with pytest.raises(TransactionConflict, match="stage refused"):
        tx.stage(current_preconditions=changed)


def test_persistent_backend_survives_fresh_process_shape(tmp_path):
    plan = build_dry_run_plan(snapshot(), as_of_utc=NOW)
    root = tmp_path / "isolated"
    backend = PersistentIsolatedBackend(
        root, create=True, initial_state={"status": "BEFORE", "records": ["kept"]}
    )
    tx = IsolatedConsolidationTransaction(
        plan=plan, backend=backend, fencing_token=41, timestamp_utc=NOW
    )
    tx.stage(current_preconditions=plan["preconditions"])
    reopened = PersistentIsolatedBackend(root)
    resumed = IsolatedConsolidationTransaction(
        plan=plan, backend=reopened, fencing_token=41, timestamp_utc=NOW
    )
    assert resumed.recover() == {"status": "STAGED", "next_action": "commit"}
    assert resumed.commit()["status"] == "COMMITTED"
    reopened_again = PersistentIsolatedBackend(root)
    final = IsolatedConsolidationTransaction(
        plan=plan, backend=reopened_again, fencing_token=41, timestamp_utc=NOW
    )
    assert final.recover()["status"] == "COMMITTED"
    assert final.rollback()["status"] == "ROLLED_BACK"
    assert reopened_again.read_state().value["records"] == ["kept"]


def test_persistent_backend_refuses_unmarked_nonempty_and_official(tmp_path):
    unsafe = tmp_path / "unsafe"
    unsafe.mkdir()
    (unsafe / "existing.txt").write_text("do not touch", encoding="utf-8")
    with pytest.raises(TransactionConflict, match="non-empty unmarked"):
        PersistentIsolatedBackend(unsafe, create=True, initial_state={})
    with pytest.raises(ConsolidationPlanError, match="refuses official"):
        PersistentIsolatedBackend(tmp_path / "official", create=True, official=True)


def test_persistent_backend_cas_conflict_create_only_and_partial_journal(tmp_path):
    root = tmp_path / "isolated"
    backend = PersistentIsolatedBackend(root, create=True, initial_state={"status": "A"})
    backend.create_only("receipt.json", {"value": 1})
    assert backend.create_only("receipt.json", {"value": 1}) == {"value": 1}
    with pytest.raises(TransactionConflict, match="create-only conflict"):
        backend.create_only("receipt.json", {"value": 2})
    with pytest.raises(TransactionConflict, match="CAS mismatch"):
        backend.cas_state(expected_etag="999", fencing_token=1, value={"status": "B"})
    backend.journal_path.write_bytes(b'{"sequence":1}')
    with pytest.raises(TransactionConflict, match="partial journal"):
        backend.read_journal()


def write_json(path, value):
    path.write_text(json.dumps(value), encoding="utf-8")
    return str(path)


def test_cli_dry_run_validate_apply_recover_and_rollback(tmp_path, capsys):
    data = snapshot()
    snapshot_path = write_json(tmp_path / "snapshot.json", data)
    plan_path = tmp_path / "plan.json"
    assert consolidation_cli_main([
        "dry-run", "--snapshot", snapshot_path, "--as-of-utc", NOW,
        "--output", str(plan_path),
    ]) == 0
    plan = json.loads(plan_path.read_text())
    preconditions_path = write_json(
        tmp_path / "preconditions.json", plan["preconditions"]
    )
    assert consolidation_cli_main([
        "validate-plan", "--plan", str(plan_path),
        "--current-preconditions", preconditions_path,
    ]) == 0
    initial_path = write_json(
        tmp_path / "initial.json", {"status": "BEFORE", "records": ["kept"]}
    )
    workspace = tmp_path / "workspace"
    assert consolidation_cli_main([
        "init-isolated", "--workspace", str(workspace),
        "--initial-state", initial_path,
    ]) == 0
    common = [
        "--plan", str(plan_path), "--workspace", str(workspace),
        "--fencing-token", "51", "--timestamp-utc", NOW,
    ]
    assert consolidation_cli_main([
        "apply", *common, "--current-preconditions", preconditions_path,
    ]) == 3
    assert PersistentIsolatedBackend(workspace).read_state().value["status"] == "BEFORE"
    assert consolidation_cli_main([
        "apply", *common, "--current-preconditions", preconditions_path,
        "--authorize-apply", "--authorized-vps", "--pr16-approved", "--valid-lock",
    ]) == 0
    assert consolidation_cli_main(["recover", *common]) == 0
    assert consolidation_cli_main(["rollback", *common]) == 3
    assert consolidation_cli_main([
        "rollback", *common, "--authorize-rollback",
    ]) == 0
    assert PersistentIsolatedBackend(workspace).read_state().value["records"] == ["kept"]
    assert "official_writes" in capsys.readouterr().out


def test_cli_refuses_overwrite_and_invalid_plan(tmp_path):
    output = tmp_path / "existing.json"
    output.write_text("preserve", encoding="utf-8")
    assert consolidation_cli_main([
        "dry-run", "--snapshot", write_json(tmp_path / "snapshot.json", snapshot()),
        "--as-of-utc", NOW, "--output", str(output),
    ]) == 4
    assert output.read_text() == "preserve"
    invalid = write_json(tmp_path / "invalid.json", {"verdict": "PASS"})
    assert consolidation_cli_main([
        "validate-plan", "--plan", invalid,
    ]) == 2
