"""One guarded append from staging into a private, non-authoritative QA catalog.

This cannot elect a writer, repoint MASTER, authorize cutover or relaunch staging.
The caller supplies separately pinned record transports and a previously issued
claim. Treat successful outcomes as candidate-only evidence.
"""
from pathlib import Path

from .archive_append_intent import ArchiveAppendIntent
from .archive_claimed_service import _receipt
from .archive_day_cycle import _check_private
from .archive_master_checkpoint import (BASELINE_COUNT, TOTAL, digest, inspect_checkpoint,
                                        validate_inventory)
from .archive_stage_promotion import (_pinned_staged_receipt, _require_contiguous_cross,
                                      prepare_staged_catalog_entry)
from .archive_writer_claim import _sha, verify_live_claim
from .drive_v2_cas import PinnedRecordCAS, Snapshot
from .legacy_handoff_gate import LegacyPauseGuard
from .master_transition import _mapping
from .qa_archive_commit_runner import verify_worker_receipt
from .state import canonical, lock, matches, read, require, save
from .transport import identifier


def append_first_staged_candidate(*, root, scratch, cas, claim_cas, baseline, legacy_guard,
                                  profile_sha, claim_receipt_sha, staged_receipt, staged_sha,
                                  reader, source, previous, pins):
    """Prepare full staged restore, then CAS once against a pinned QA baseline.

    Always use the same local root on retry. An intent in that root is only
    observed after an ambiguous write; it never permits another PUT.
    """
    return _append_staged_candidate(
        root=root, scratch=scratch, cas=cas, claim_cas=claim_cas, baseline=baseline,
        legacy_guard=legacy_guard, profile_sha=profile_sha, claim_receipt_sha=claim_receipt_sha,
        staged_receipt=staged_receipt, staged_sha=staged_sha, reader=reader,
        source=source, previous=previous, pins=pins, continuation=None)


def append_next_staged_candidate(*, root, scratch, cas, claim_cas, baseline, legacy_guard,
                                 profile_sha, claim_receipt_sha, staged_receipt, staged_sha,
                                 reader, source, previous, pins, previous_source,
                                 previous_receipt, previous_receipt_sha, originals_folder):
    """Advance the same QA catalog exactly one day using staged bytes only.

    The preceding append must already have been observed in the same private
    workspace, with the full catalog SHA/ETag matching the supplied baseline.
    The input receipt and its predecessor are separately pinned by the caller.
    This never starts a worker or grants access to the authoritative MASTER.
    """
    require(_sha(previous_receipt_sha) and previous_receipt_sha != staged_sha,
            "STAGE_QA_PREVIOUS_RECEIPT_PIN")
    continuation = (previous_source, previous_receipt, previous_receipt_sha,
                    identifier(originals_folder))
    return _append_staged_candidate(
        root=root, scratch=scratch, cas=cas, claim_cas=claim_cas, baseline=baseline,
        legacy_guard=legacy_guard, profile_sha=profile_sha, claim_receipt_sha=claim_receipt_sha,
        staged_receipt=staged_receipt, staged_sha=staged_sha, reader=reader,
        source=source, previous=previous, pins=pins, continuation=continuation)


def _paths(root, count):
    suffix = "" if count == BASELINE_COUNT else f"-{count + 1:03d}"
    return root / f"stage-candidate-binding{suffix}.json", root / f"stage-candidate-intent{suffix}.json"


def _observed_at(path, snapshot):
    require(not path.is_symlink() and path.is_file() and 0 < path.stat().st_size <= 8192,
            "STAGE_QA_PREVIOUS_UNOBSERVED")
    persisted = read(path)
    require(type(persisted) is dict and persisted.get("state") == "OBSERVED"
            and persisted.get("record") == snapshot.record_id
            and persisted.get("after") == digest(snapshot.body)
            and persisted.get("committed_etag") == snapshot.etag,
            "STAGE_QA_PREVIOUS_UNOBSERVED")


def _pin_next(root, baseline, seed, source, previous, pins, continuation, remote_folders):
    prev_source, _, _, originals = continuation
    count = seed["master_pass"]
    require(BASELINE_COUNT < count < TOTAL and originals not in remote_folders,
            "STAGE_QA_NEXT_ONLY")
    inventory = validate_inventory(pins["inventory_raw"], pins["inventory_sha"])
    last = seed["records"][-1]
    require(source == inventory[count] and prev_source == inventory[count - 1]
            and prev_source == last["source"] and previous == last["manifest"],
            "STAGE_QA_PREDECESSOR_OR_SOURCE")
    _, prior_intent = _paths(root, count - 1)
    _observed_at(prior_intent, baseline)
    return last


def _verify_predecessor(reader, scratch, pin, continuation, source, pins):
    prev_source, receipt_path, receipt_sha, originals = continuation
    receipt = _pinned_staged_receipt(receipt_path, receipt_sha, prev_source)
    require(receipt.get("manifest") == pin["manifest"] and receipt["integrity"] == pin["integrity"],
            "STAGE_QA_PREVIOUS_RECEIPT_BINDING")
    for item in (prev_source, source):
        meta = reader._metadata(item["drive_id"])
        require(meta.get("folder") == originals and meta.get("name") == item["name"] and matches(meta, item),
                "STAGE_QA_ORIGINAL_DRIFT")
    manifest = _mapping(verify_worker_receipt(reader, qa_folder=pins["destination"],
                                             expected_source=prev_source, receipt=receipt, workspace=scratch))
    require(manifest.get("previous") == pin["previous"], "STAGE_QA_PREVIOUS_MANIFEST_BINDING")
    _require_contiguous_cross(manifest)


def _append_staged_candidate(*, root, scratch, cas, claim_cas, baseline, legacy_guard,
                             profile_sha, claim_receipt_sha, staged_receipt, staged_sha,
                             reader, source, previous, pins, continuation):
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
        count = seed["master_pass"]
        if continuation is None:
            require(count == BASELINE_COUNT and source.get("name") == seed["next_file"],
                    "STAGE_QA_FIRST_ONLY")
        else:
            prev_pin = _pin_next(root, baseline, seed, source, previous, pins, continuation,
                                 {cas._folder, pins["destination"], baseline.record_id, claimed.record_id})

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
        binding = {"baseline": digest(baseline.body), "etag": baseline.etag,
                   "catalog": baseline.record_id, "receipt": staged_sha,
                   "source": source, "claim": claim_receipt_sha}
        if continuation is not None:
            prev_source, _, prev_receipt_sha, originals = continuation
            binding.update(predecessor_source=prev_source, predecessor=previous,
                           predecessor_receipt=prev_receipt_sha, originals=originals)
        identity = digest(canonical(binding))
        identity_path, intent_path = _paths(root, count)
        require(not identity_path.is_symlink() and (not identity_path.exists() or identity_path.is_file()),
                "STAGE_QA_IDENTITY")
        require(not intent_path.is_symlink() and (not intent_path.exists() or intent_path.is_file()),
                "STAGE_QA_IDENTITY")
        if identity_path.exists():
            require(read(identity_path) == {"binding": identity}, "STAGE_QA_IDENTITY")
        else:
            require(not intent_path.exists(), "STAGE_QA_IDENTITY")
            save(identity_path, {"binding": identity})
        intent = ArchiveAppendIntent(intent_path, cas)
        if intent_path.exists():
            if continuation is not None:
                saved = read(intent_path)
                require(type(saved) is dict and saved.get("record") == baseline.record_id
                        and saved.get("before") == digest(baseline.body) and saved.get("etag") == baseline.etag
                        and _sha(saved.get("after")) and saved.get("state") in {"OBSERVED", "PENDING"},
                        "STAGE_QA_BAD_INTENT")
            if continuation is not None and saved.get("state") == "OBSERVED":
                _observed_at(intent_path, actual)
                outcome = "APPEND_OBSERVED"
            else:
                outcome = intent.recover()
        else:
            require(actual == baseline, "STAGE_QA_SEED_CHANGED")
            if continuation is not None:
                _verify_predecessor(reader, scratch, prev_pin, continuation, source, pins)
            prepared = prepare_staged_catalog_entry(
                snapshot=baseline, reader=reader, workspace=scratch, receipt_path=staged_receipt,
                receipt_sha=staged_sha, source=source, previous=previous, pins=pins,
                epoch=doc["epoch"], writer=doc["writer"],
                contiguous_cross=continuation is not None)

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
        require(assert_result["master_pass"] == count + 1
                and assert_result["records"][-1]["source"] == source, "STAGE_QA_READBACK")
        return {"status": "STAGE_QA_APPEND_OBSERVED", "authoritative_master": False,
                "candidate_count": count + 1, "candidate_sha256": digest(final.body)}
