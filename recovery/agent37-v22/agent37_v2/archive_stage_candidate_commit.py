"""One guarded append from staging into a private, non-authoritative QA catalog.

This cannot elect a writer, repoint MASTER, authorize cutover or relaunch staging.
The caller supplies separately pinned record transports and a previously issued
claim. Treat successful outcomes as candidate-only evidence.
"""
from pathlib import Path

from .archive_append_intent import ArchiveAppendIntent
from .archive_claimed_service import _receipt
from .archive_day_cycle import _check_private
from .archive_master_checkpoint import BASELINE_COUNT, digest, inspect_checkpoint
from .archive_stage_promotion import prepare_staged_catalog_entry
from .archive_writer_claim import _sha, verify_live_claim
from .drive_v2_cas import PinnedRecordCAS, Snapshot
from .legacy_handoff_gate import LegacyPauseGuard
from .state import canonical, lock, require


def append_first_staged_candidate(*, root, scratch, cas, claim_cas, baseline, legacy_guard,
                                  profile_sha, claim_receipt_sha, staged_receipt, staged_sha,
                                  reader, source, previous, pins):
    """Prepare full staged restore, then CAS once against a pinned QA baseline.

    Always use the same local root on retry. An intent in that root is only
    observed after an ambiguous write; it never permits another PUT.
    """
    root, scratch = Path(root), Path(scratch)
    _check_private(root)
    _check_private(scratch)
    require(root != scratch and root not in scratch.parents and scratch not in root.parents,
            "STAGE_QA_SCRATCH")
    require(type(legacy_guard) is LegacyPauseGuard and isinstance(cas, PinnedRecordCAS)
            and isinstance(claim_cas, PinnedRecordCAS) and cas is not claim_cas
            and type(baseline) is Snapshot and _sha(staged_sha), "STAGE_QA_BINDING")
    # Use an independently pinned, expressly non-authoritative catalog. The
    # CAS implementation checks ID, parent and title on every remote snapshot.
    require(cas._file == baseline.record_id
            and cas._title.startswith("FUTODDS_QA_STAGE_CANDIDATE_")
            and claim_cas._title.startswith("FUTODDS_QA_STAGE_CLAIM_")
            and cas._folder == claim_cas._folder
            and cas._folder != pins["destination"], "STAGE_QA_CATALOG_ONLY")
    with lock(root / "stage-candidate.lock"):
        doc, claimed = _receipt(root, claim_receipt_sha, profile_sha)
        require(doc["catalog"] == baseline.record_id and claimed.record_id == claim_cas._file,
                "STAGE_QA_CLAIM_BINDING")
        legacy_guard.check()
        legacy_ids = {record.record_id for record in legacy_guard._observed}
        require(not legacy_ids.intersection({baseline.record_id, claimed.record_id, cas._folder}),
                "STAGE_QA_LEGACY_ALIAS")
        seed = inspect_checkpoint(baseline.body, checkpoint_sha=digest(baseline.body), **pins)
        require(seed["master_pass"] == BASELINE_COUNT and source.get("name") == seed["next_file"],
                "STAGE_QA_FIRST_ONLY")

        def check(actual):
            legacy_guard.check()
            require(_receipt(root, claim_receipt_sha, profile_sha) == (doc, claimed)
                    and actual.record_id == baseline.record_id, "STAGE_QA_CLAIM_BINDING")
            verify_live_claim(claim_cas, pinned=claimed, catalog=actual, profile_sha=profile_sha,
                              claim_sha=doc["claim_sha256"])

        actual = cas.snapshot()
        check(actual)
        # Bind the durable intent to baseline, the staged receipt and its
        # exact inventory source. Refuse alternate inputs in the same lane.
        from .state import read, save
        identity = digest(canonical({"baseline": digest(baseline.body), "etag": baseline.etag,
                                     "catalog": baseline.record_id, "receipt": staged_sha,
                                     "source": source, "claim": claim_receipt_sha}))
        identity_path = root / "stage-candidate-binding.json"
        require(not identity_path.is_symlink() and (not identity_path.exists() or identity_path.is_file()),
                "STAGE_QA_IDENTITY")
        intent_path = root / "stage-candidate-intent.json"
        require(not intent_path.is_symlink() and (not intent_path.exists() or intent_path.is_file()),
                "STAGE_QA_IDENTITY")
        if identity_path.exists():
            require(read(identity_path) == {"binding": identity}, "STAGE_QA_IDENTITY")
        else:
            require(not intent_path.exists(), "STAGE_QA_IDENTITY")
            save(identity_path, {"binding": identity})
        intent = ArchiveAppendIntent(intent_path, cas)
        if intent_path.exists():
            outcome = intent.recover()
        else:
            require(actual == baseline, "STAGE_QA_SEED_CHANGED")
            prepared = prepare_staged_catalog_entry(
                snapshot=baseline, reader=reader, workspace=scratch, receipt_path=staged_receipt,
                receipt_sha=staged_sha, source=source, previous=previous, pins=pins,
                epoch=doc["epoch"], writer=doc["writer"])

            def before_write():
                current = cas.snapshot()
                check(current)
                require(current == baseline, "STAGE_QA_SEED_CHANGED")

            outcome = intent.commit_one(baseline, prepared["candidate"], before_replace=before_write)
        if outcome != "APPEND_OBSERVED":
            return {"status": outcome, "authoritative_master": False}
        final = cas.snapshot()
        observed_intent = read(intent_path)
        require(observed_intent["after"] == digest(final.body)
                and observed_intent["committed_etag"] == final.etag, "STAGE_QA_READBACK")
        check(final)
        assert_result = inspect_checkpoint(final.body, checkpoint_sha=digest(final.body), **pins)
        require(assert_result["master_pass"] == BASELINE_COUNT + 1
                and assert_result["records"][-1]["source"] == source, "STAGE_QA_READBACK")
        return {"status": "STAGE_QA_APPEND_OBSERVED", "authoritative_master": False,
                "candidate_count": BASELINE_COUNT + 1, "candidate_sha256": digest(final.body)}
