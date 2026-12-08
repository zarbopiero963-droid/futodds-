"""Synthetic-only tests for Agent37 DR prepare/plan."""
from copy import deepcopy
from contextlib import ExitStack, redirect_stdout
import io
import json
from pathlib import Path
import tarfile
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from disaster_recovery import (
    BASELINE, DRStop, LOCK_SHA256, WORKER_COMMIT, SnapshotBackup, _bounded, _plan_reader,
    _source_pins, annotate_fallback, canonical, demo_fixture, demo_plan, digest, main, prepare, reconstruct, triage_pending,
)


class RecoveryPlanTests(unittest.TestCase):
    def fixture(self):
        raw, files, index, backup, manifests = demo_fixture()
        args = dict(inventory_raw=raw, files=files, index=index,
                    seed_pin=index["receipts"][0]["sha256"], expected_last_day=index["receipts"][-1]["day"],
                    expected_profile_sha=index["queue_profile_sha256"], backup_days=set(backup),
                    expected_tip_receipt_sha=index["receipts"][-1]["sha256"],
                    expected_tip_manifest_sha=json.loads(backup[index["receipts"][-1]["day"]])["manifest"]["sha256"],
                    receipt_reader=lambda day, pin: backup[day],
                    manifest_reader=lambda source, receipt: manifests[receipt["manifest"]["drive_id"]],
                    proof="SYNTHETIC_OFFLINE_NO_DRIVE")
        return args, backup, manifests

    def test_candidate_exact_binding_and_no_state_change(self):
        result = demo_plan()
        self.assertEqual(result["first_without_validated_evidence"], "2025-10-01.parquet")
        self.assertEqual(result["staging_prefix_validated"], 2)
        wrapper = result["cursor_candidate"]
        self.assertEqual(wrapper["payload"]["next"], BASELINE + 2)
        self.assertEqual(wrapper["sha256"], digest(canonical(wrapper["payload"])))
        for key in ("exclusive_writer_proven", "safe_to_start", "master_written", "cursor_written",
                    "full_media_reread", "unpublished_proven"):
            self.assertFalse(result[key])

    def test_refuses_missing_extra_and_sparse_receipt_sets(self):
        args, _, _ = self.fixture()
        for bad in (set(), {"2025-09-29"}, {"2025-09-29", "2025-09-30", "2025-10-01"}):
            with self.subTest(bad=bad), self.assertRaisesRegex(DRStop, "DR_GAP_EXTRA_OR_REORDERED_RECEIPT"):
                reconstruct(**(args | {"backup_days": bad}))
        # A known frontier cannot downshift to the last surviving backup day.
        args["index"]["receipts"].pop()
        with self.assertRaisesRegex(DRStop, "DR_SEED_OR_KNOWN_COVERAGE_MISMATCH"):
            reconstruct(**args)

    def test_refuses_stale_or_incorrect_tip_pins(self):
        args, _, _ = self.fixture()
        for key, code in (("expected_tip_receipt_sha", "DR_STALE_OR_WRONG_RECEIPT_TIP"),
                          ("expected_tip_manifest_sha", "DR_STALE_OR_WRONG_MANIFEST_TIP")):
            with self.subTest(key=key), self.assertRaisesRegex(DRStop, code):
                reconstruct(**(args | {key: digest(b"different trusted tip")}))
        with self.assertRaisesRegex(DRStop, "DR_SEED_OR_KNOWN_COVERAGE_MISMATCH"):
            reconstruct(**(args | {"expected_last_day": "2025-10-01"}))

    def test_receipt_requires_original_hash_and_gate_flags(self):
        args, backup, _ = self.fixture()
        last = args["expected_last_day"]
        receipt = json.loads(backup[last])
        receipt["certified_at"] += 1
        backup[last] = canonical(receipt)
        with self.assertRaisesRegex(DRStop, "DR_RECEIPT_PIN_MISMATCH"):
            reconstruct(**args)
        receipt["integrity"]["DRIVE_RESTORE_PASS"] = False
        backup[last] = canonical(receipt)
        args["index"]["receipts"][1]["sha256"] = digest(backup[last])
        args["expected_tip_receipt_sha"] = digest(backup[last])
        with self.assertRaisesRegex(DRStop, "DR_RECEIPT_GATES"):
            reconstruct(**args)

    def test_manifest_previous_identity_and_remote_object_alias(self):
        args, backup, manifests = self.fixture()
        last = json.loads(backup[args["expected_last_day"]])
        old = manifests[last["manifest"]["drive_id"]]
        manifests[last["manifest"]["drive_id"]] = ({"previous": {}}, old[1])
        with self.assertRaisesRegex(DRStop, "DR_STAGING_CHAIN_MISMATCH"):
            reconstruct(**args)
        manifests[last["manifest"]["drive_id"]] = (old[0], ["synthetic-part-0"])
        with self.assertRaisesRegex(DRStop, "DR_DUPLICATE_OR_ALIASED_PART"):
            reconstruct(**args)

    def test_profile_relocation_seed_and_inventory_drift_fail(self):
        args, _, _ = self.fixture()
        for key, value, reason in (("expected_profile_sha", digest(b"changed"), "DR_INDEX_BINDING"),
                                    ("seed_pin", digest(b"changed"), "DR_SEED_OR_KNOWN_COVERAGE_MISMATCH"),
                                    ("inventory_raw", b"changed", "DR_INDEX_BINDING")):
            with self.subTest(key=key), self.assertRaisesRegex(DRStop, reason):
                reconstruct(**(args | {key: value}))

    def test_source_data_changed_even_under_reissued_pin_is_rejected(self):
        args, backup, _ = self.fixture()
        day = args["expected_last_day"]
        record = deepcopy(json.loads(backup[day]))
        record["source"]["sha256"] = digest(b"other")
        backup[day] = canonical(record)
        args["index"]["receipts"][1]["sha256"] = digest(backup[day])
        args["expected_tip_receipt_sha"] = digest(backup[day])
        with self.assertRaisesRegex(DRStop, "DR_RECEIPT_GATES"):
            reconstruct(**args)

    def test_plan_reader_rejects_part_folder_or_hash_drift(self):
        source = {"drive_id": "original", "name": "day.parquet"}
        part = {"drive_id":"part", "name":"slice", "size":8,
                "sha256":digest(b"synthetic-part"), "index":0, "offset":0}
        raw = canonical({"source": source, "destination":"qa",
                         "archive":{"sha256":digest(b"fake-archive"), "size":8, "segments":[part]}})
        receipt = {"manifest":{"sha256":digest(raw), "size":len(raw)}}

        class Reader:
            def __init__(self):
                self.metadata = {"original":{"folder":"orig"}, "part":part | {"folder":"qa"}}

            def _metadata(self, name):
                return self.metadata[name]

        remote = Reader()
        reader = _plan_reader(remote, "qa", "orig", Path("/unused"), lambda *a, **k: raw)
        self.assertEqual(reader(source, receipt)[1], ["part"])
        for attr, value in (("folder", "orig"), ("sha256", digest(b"other")), ("size", 9)):
            before = remote.metadata["part"]
            remote.metadata["part"] = before | {attr: value}
            with self.subTest(attr=attr), self.assertRaisesRegex(DRStop, "DR_PART_METADATA_DRIFT"):
                reader(source, receipt)
            remote.metadata["part"] = before

    def _tar_fixture(self):
        inv, files, index, receipts, _ = demo_fixture()
        profile = {"schema": "FUTODDS_FIRST_ARCHIVE_STAGE_V1", "originals": index["originals"],
                   "destination": index["destination"], "prior": {"kind": "DW2_DIRECTORY", "synthetic": True}}
        profile_raw = canonical(profile)
        index["queue_profile_sha256"] = digest(profile_raw)
        parts = {"profile.json": profile_raw, "queue-inventory.json": inv}
        manifests = {}
        previous = profile["prior"]
        for item in index["receipts"]:
            day = item["day"]
            receipt = json.loads(receipts[day])
            manifest = {"previous": previous}
            raw = canonical(manifest)
            receipt["manifest"].update(sha256=digest(raw), size=len(raw))
            previous = receipt["manifest"]
            receipts[day] = canonical(receipt)
            item["sha256"] = digest(receipts[day])
            manifests[previous["drive_id"]] = (manifest, [])
            parts[day + "/receipt.json"] = receipts[day]
            parts[day + "/evidence/manifest.readback.json"] = raw
        opts = dict(inventory_raw=inv, files=files, index=index,
                    seed_pin=index["receipts"][0]["sha256"], expected_last_day=index["receipts"][-1]["day"],
                    expected_profile_sha=index["queue_profile_sha256"], backup_days=set(receipts),
                    expected_tip_receipt_sha=index["receipts"][-1]["sha256"],
                    expected_tip_manifest_sha=previous["sha256"],
                    receipt_reader=lambda day, pin: receipts[day],
                    manifest_reader=lambda source, receipt: manifests[receipt["manifest"]["drive_id"]],
                    proof="SYNTHETIC_OFFLINE_NO_DRIVE")
        plan = reconstruct(**opts)
        cursor = canonical(plan["cursor_candidate"])
        parts["staged-queue-cursor.json"] = cursor
        desc = {"schema":"FUTODDS_STAGED_DR_SNAPSHOT_V1", "deployed_commit":WORKER_COMMIT,
                "official_master_written":False, "last_sealed_source":opts["expected_last_day"] + ".parquet",
                "profile_sha256":digest(profile_raw), "inventory_sha256":digest(inv),
                "seed_receipt_sha256":opts["seed_pin"], "cursor_sha256":digest(cursor),
                "next_source":plan["first_without_validated_evidence"],
                "next_inventory_index":plan["cursor_candidate"]["payload"]["next"],
                "sealed_staging_days":len(receipts),
                "journal_verified_sha256":{day:digest(b"synthetic-journal") for day in receipts},
                "files":{path:{"size":len(raw), "sha256":digest(raw)} for path,raw in parts.items()}}
        parts["snapshot-index.json"] = canonical(desc)
        stream = io.BytesIO()
        with tarfile.open(fileobj=stream, mode="w") as archive:
            for path, raw in parts.items():
                member = tarfile.TarInfo(path)
                member.size = len(raw)
                archive.addfile(member, io.BytesIO(raw))
        blob = stream.getvalue()
        args = SimpleNamespace(snapshot_sha=digest(blob), expected_profile_sha=digest(profile_raw),
                               inventory_sha=digest(inv), seed_receipt_sha=opts["seed_pin"],
                               expected_cursor_sha=digest(cursor), known_through=opts["expected_last_day"])
        return blob, args, plan

    def test_exact_exporter_tar_and_rebuilt_cursor_match_without_extraction(self):
        blob, args, plan = self._tar_fixture()
        with ExitStack() as stack:
            snapshot = SnapshotBackup(io.BytesIO(blob), args, stack)
            snapshot.accept_candidate(plan)
            self.assertEqual(len(snapshot.days()), 2)
            altered = plan | {"first_without_validated_evidence":"2025-11-02.parquet"}
            with self.assertRaisesRegex(DRStop, "DR_SNAPSHOT_CURSOR_CONTRADICTS_REBUILT_PLAN"):
                snapshot.accept_candidate(altered)

    def test_damaged_newest_rejected_and_fallback_cannot_silently_run(self):
        blob, args, plan = self._tar_fixture()
        with ExitStack() as stack, self.assertRaisesRegex(DRStop, "DR_SNAPSHOT_ARTIFACT_PIN"):
            SnapshotBackup(io.BytesIO(blob + b"damage"), args, stack)
        marked = annotate_fallback(plan, selected_day="2025-09-30", latest_day="2025-10-01",
                                   rejected_snapshot_sha=digest(b"newer-sealed-snapshot"))
        self.assertEqual(marked["status"], "DR_FALLBACK_REVIEW_ONLY_NOT_MASTER")
        self.assertTrue(marked["possible_unbound_tail"])
        self.assertFalse(marked["safe_to_start"])
        with self.assertRaisesRegex(DRStop, "DR_FALLBACK_REQUIRES_NEWER_REJECTED_SNAPSHOT"):
            annotate_fallback(plan, selected_day="2025-09-30", latest_day="2025-09-29",
                              rejected_snapshot_sha=digest(b"older-snapshot"))

    def test_partial_or_local_unbacked_tail_never_advances_prefix(self):
        plan = demo_plan()
        self.assertEqual(plan["missing_tail"], "UNATTESTED_TAIL_UNKNOWN_KEEP_QUEUE_STOPPED")
        self.assertEqual(plan["cursor_candidate"]["payload"]["next"], BASELINE + 2)
        self.assertFalse(plan["safe_to_start"])

    def test_lost_receipt_pending_manifest_can_be_matched_but_not_committed(self):
        previous = {"drive_id":"last-backed-manifest"}
        source = {"drive_id":"expected-original", "name":"2025-10-01.parquet"}
        manifest = {"source":source, "previous":previous, "destination":"qa"}
        raw = canonical(manifest)
        pending = {"drive_id":"unattested-tail-manifest", "size":len(raw), "sha256":digest(raw),
                   "source_day":"2025-10-01"}

        class Reader:
            def _metadata(self, name):
                return {"folder":"qa", "size":len(raw), "sha256":digest(raw)}

            def download(self, *args):
                pass

        with patch("disaster_recovery._bounded", return_value=raw):
            result = triage_pending(remote=Reader(), destination="qa", expected_source=source,
                                    previous_ref=previous, pending=pending, scratch=Path("/unused"),
                                    verifier=lambda doc: None)
            self.assertEqual(result["status"], "DR_PENDING_MANIFEST_MATCHED_QUARANTINE")
            for key in ("original_receipt_present", "new_attestation_issued",
                        "archive_media_verified_now", "safe_to_start"):
                self.assertFalse(result[key])
            with self.assertRaisesRegex(DRStop, "DR_PENDING_PREDECESSOR_OR_SCOPE"):
                triage_pending(remote=Reader(), destination="qa", expected_source=source,
                               previous_ref={"drive_id":"other-predecessor"}, pending=pending,
                               scratch=Path("/unused"), verifier=lambda doc: None)

    def test_installer_rejects_existing_output_before_git_or_wheel_access(self):
        with patch("disaster_recovery._command") as command:
            with self.assertRaisesRegex(DRStop, "DR_NEW_INSTALL_PREFIX_REQUIRED"):
                prepare(Path("/not-looked-up"), Path("/unused"), Path("/unknown"),
                        digest(b"wheel"), Path("/dev"))
            command.assert_not_called()

    def test_source_pins_allow_only_regular_empty_package_markers(self):
        with tempfile.TemporaryDirectory() as work:
            lib = Path(work)
            marker = lib / "__init__.py"
            marker.touch()
            self.assertEqual(_source_pins(lib), {"__init__.py": digest(b"")})
            with self.assertRaisesRegex(DRStop, "DR_UNSAFE_INPUT"):
                _bounded(marker, 1024)
            marker.unlink()
            marker.symlink_to("/dev/null")
            with self.assertRaisesRegex(DRStop, "DR_UNSAFE_INSTALLED_SOURCE"):
                _source_pins(lib)

    def test_bounded_input_rejects_device(self):
        with self.assertRaisesRegex(DRStop, "DR_UNSAFE_INPUT"):
            _bounded(Path("/dev/null"), 1024)

    def test_cli_writes_only_plan_output(self):
        with redirect_stdout(io.StringIO()) as out, patch("disaster_recovery.prepare") as installer:
            self.assertEqual(main(["demo"]), 0)
            installer.assert_not_called()
        result = json.loads(out.getvalue())
        self.assertEqual(result["proof"], "SYNTHETIC_OFFLINE_NO_DRIVE")
        self.assertFalse(result["cursor_written"])
        self.assertEqual(result["worker_commit"], WORKER_COMMIT)
        self.assertEqual(len(LOCK_SHA256), 64)


if __name__ == "__main__":
    unittest.main()
