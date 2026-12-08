"""QA receipt chain with real catalog parser, journals and byte restore; simulated Drive."""
import base64
from datetime import date, timedelta
from io import BytesIO
import os
from unittest.mock import Mock, patch
from zipfile import ZipFile

import pytest

from agent37_v2 import archive_stage_candidate_commit as append
from agent37_v2 import science
from agent37_v2.archive_master_checkpoint import SCHEMA, digest
from agent37_v2.archive_stage_queue import _MARKS
from agent37_v2.drive_v2_cas import PinnedRecordCAS, Snapshot
from agent37_v2.drive_v3 import DriveV3Reads
from agent37_v2.legacy_handoff_gate import LegacyPauseGuard
from agent37_v2.state import Stop, canonical, save
from agent37_v2.worker import VERSION, source_entry

pytestmark = pytest.mark.skipif(os.name != "posix", reason="POSIX private receipt")


@pytest.fixture
def lane(tmp_path):
    root, scratch, staged = (tmp_path / x for x in ("state", "scratch", "staged"))
    for d in (root, scratch, staged):
        d.mkdir(mode=0o700)
    cas, control = Mock(spec=PinnedRecordCAS), Mock(spec=PinnedRecordCAS)
    cas._file, cas._folder, cas._title = "qa-catalog", "qa-catalog-folder", "FUTODDS_QA_STAGE_CANDIDATE_Test"
    control._file, control._folder, control._title = "qa-claim", cas._folder, "FUTODDS_QA_STAGE_CLAIM_Test"
    profile_sha, claim_sha, writer = "a" * 64, "b" * 64, "qa-writer"
    guard = object.__new__(LegacyPauseGuard)
    guard._observed = (Snapshot("legacy", '"legacy"', b"history"), Snapshot("lock", '"lock"', b"lock"))
    local_claim = root / "archive-writer-claim.json"
    save(local_claim, {"version": "ARCHIVE_CLAIM_RECEIPT_V1", "profile_sha256": profile_sha,
                      "claim_sha256": claim_sha, "control": control._file, "catalog": cas._file,
                      "etag": '"issued"', "workspace": str(root), "epoch": 1, "writer": writer})
    control.snapshot.return_value = Snapshot(control._file, '"issued"', canonical({
        "schema": "ARCHIVE_WRITER_CLAIM_V1", "catalog_id": cas._file, "profile_sha256": profile_sha,
        "state": "CLAIMED", "claim_sha256": claim_sha}))

    payloads = [f"synthetic Parquet fixture byte sequence {i}".encode() for i in range(437)]
    rows = [{"name": str(date(2025, 9, 16) + timedelta(days=i)) + ".parquet",
             "file_id": f"original-{i}", "size": len(buf), "expected_sha256": digest(buf)}
            for i, buf in enumerate(payloads)]
    inventory = canonical({"files": rows})
    baseline = canonical({"checkpoint_version": "MASTER_UNIFIED_V2", "master_pass_files": 13,
        "total_files": 437, "last_master_pass": rows[12]["name"], "next_file": rows[13]["name"],
        "state_sqlite_sha256": "c" * 64, "last_manifest_drive_id": "historical-anchor"})
    dw2 = {"kind": "DW2_DIRECTORY", "official_snapshot_manifest": {
        "path": "/private/pinned-predecessor.json", "sha256": "d" * 64, "size": 1}}
    destination, originals = "staging-archive-folder", "originals-folder"
    pins = {"baseline_sha": digest(baseline), "inventory_raw": inventory,
            "inventory_sha": digest(inventory), "destination": destination,
            "predecessor_sha": digest(canonical(dw2))}
    body = canonical({"checkpoint_version": SCHEMA, "baseline": base64.b64encode(baseline).decode(),
        "baseline_sha256": pins["baseline_sha"], "inventory_sha256": pins["inventory_sha"],
        "destination": destination, "epoch": 1, "writer": writer, "commits": [],
        "predecessor_sha256": pins["predecessor_sha"]})
    initial = Snapshot(cas._file, '"seed"', body)
    cas.snapshot.return_value = initial
    updates = []

    def replace(expected, candidate):
        assert expected == cas.snapshot.return_value
        updates.append(candidate)
        cas.snapshot.return_value = Snapshot(cas._file, f'"update-{len(updates)}"', candidate)

    cas.replace.side_effect = replace
    reader = Mock(spec=DriveV3Reads)
    reader.allowed = {destination, originals}
    objects = {}
    readbacks = []

    def add(remote, folder, name, data):
        objects[remote] = ({"folder": folder, "name": name, "size": len(data), "sha256": digest(data)}, data)
        return {"drive_id": remote, "size": len(data), "sha256": digest(data)}

    def download(remote, path, size):
        readbacks.append(remote)
        _, data = objects[remote]
        assert len(data) == size
        path.write_bytes(data)

    reader._metadata.side_effect = lambda remote: objects[remote][0]
    reader.download.side_effect = download

    def stage(i, previous, *, cross=None, manifest_id=None):
        data = payloads[i]
        source = source_entry(rows[i])
        add(source["drive_id"], originals, source["name"], data)
        archive = BytesIO()
        with ZipFile(archive, "w") as z:
            z.writestr(source["name"], data)
        packed = archive.getvalue()
        part = add(f"segment-{i}", destination, f"segment-{i}.bin", packed)
        flags = {n: True for n in _MARKS}
        manifest = {"schema": VERSION, "source": source, "destination": destination,
            "previous": previous, "members": [{"name": source["name"], "size": len(data), "sha256": digest(data)}],
            "archive": {"size": len(packed), "sha256": digest(packed),
                        "segments": [{**part, "index": 0, "offset": 0}]},
            "integrity": flags,
            "gates": {"intra": {"status": "MASTER_PASS_INTRA", "gates": dict.fromkeys(science.INTRA, True)},
                      "specialized": dict.fromkeys(science.SPECIAL, True),
                      "cross": {"CROSS_FILE_RECONSTRUCTION_PASS": True} if cross is None else cross}}
        reference = add(manifest_id or f"manifest-{i}", destination, f"manifest-{i}.json", canonical(manifest))
        receipt = {"source": source, "status": "VERIFIED", "manifest": reference, "integrity": flags}
        path = staged / f"receipt-{i}.json"
        save(path, receipt)
        return source, reference, path, digest(path.read_bytes())

    common = dict(root=root, scratch=scratch, cas=cas, claim_cas=control, legacy_guard=guard,
                  profile_sha=profile_sha, claim_receipt_sha=digest(local_claim.read_bytes()),
                  reader=reader, pins=pins)

    def inputs(snapshot, current, previous):
        return {**common, "baseline": snapshot, "source": current[0], "previous": previous,
                "staged_receipt": current[2], "staged_sha": current[3]}

    def successor(snapshot, current, previous):
        return {**inputs(snapshot, current, previous[1]), "previous_source": previous[0],
                "previous_receipt": previous[2], "previous_receipt_sha": previous[3],
                "originals_folder": originals}

    with patch.object(LegacyPauseGuard, "check", return_value=True):
        first = stage(13, dw2)
        assert append.append_first_staged_candidate(**inputs(initial, first, dw2))["candidate_count"] == 14
        second = stage(14, first[1])
        yield successor(cas.snapshot.return_value, second, first), second, stage, successor, objects, readbacks


def test_two_successors_reuse_archives_once_and_reject_old_replay(lane):
    args, second, stage, successor, _, readbacks = lane
    result = append.append_next_staged_candidate(**args)
    assert result["candidate_count"] == 15 and not result["authoritative_master"]
    assert readbacks == ["manifest-13", "segment-13", "manifest-13", "manifest-14", "segment-14"]
    assert append.append_next_staged_candidate(**args) == result
    assert len(readbacks) == 5
    cas = args["cas"]
    third = stage(15, second[1])
    assert append.append_next_staged_candidate(**successor(cas.snapshot.return_value, third, second))["candidate_count"] == 16
    assert readbacks[-3:] == ["manifest-14", "manifest-15", "segment-15"]
    with pytest.raises(Stop):
        append.append_next_staged_candidate(**args)
    assert cas.replace.call_count == 3


@pytest.mark.parametrize("kind,error", [
    ("wrong_previous", "STAGE_QA_PREDECESSOR_OR_SOURCE"),
    ("foreign_source", "STAGE_QA_PREDECESSOR_OR_SOURCE"),
    ("skip_day", "STAGE_QA_PREDECESSOR_OR_SOURCE"),
    ("replayed_source", "STAGE_QA_PREDECESSOR_OR_SOURCE"),
    ("wrong_predecessor_receipt_pin", "ARCHIVE_SERVICE_PROFILE_PIN"),
    ("wrong_predecessor_manifest_bytes", "QA_STAGE_MANIFEST_BYTES_MISMATCH"),
    ("wrong_original_folder", "STAGE_QA_ORIGINAL_DRIFT"),
    ("previous_observation_missing", "STAGE_QA_PREVIOUS_UNOBSERVED"),
    ("bad_cross", "STAGED_CATALOG_CROSS_FILE_REQUIRED"),
    ("bad_current_chain", "ARCHIVE_APPEND_PREDECESSOR"),
    ("bad_current_receipt_pin", "ARCHIVE_SERVICE_PROFILE_PIN"),
    ("bad_current_archive", "DRIVE_SEGMENT_MISMATCH"),
    ("duplicate_manifest_id", "QA_STAGE_MANIFEST_METADATA_MISMATCH"),
    ("legacy_claim_drift", "ARCHIVE_WRITER_CLAIM_LOST"),
])
def test_successor_rejects_bad_inputs_before_cas(lane, kind, error):
    args, _, stage, _, objects, _ = lane
    if kind == "wrong_previous":
        args["previous"] = {**args["previous"], "sha256": "0"*64}
    elif kind == "foreign_source":
        args["source"] = {**args["source"], "drive_id": "foreign"}
    elif kind == "skip_day":
        args["source"] = stage(15, args["previous"])[0]
    elif kind == "replayed_source":
        args["source"] = args["previous_source"]
    elif kind == "wrong_predecessor_receipt_pin":
        args["previous_receipt_sha"] = "0"*64
    elif kind == "wrong_predecessor_manifest_bytes":
        meta, data = objects["manifest-13"]
        objects["manifest-13"] = (meta, data[:-1] + b"\0")
    elif kind == "wrong_original_folder":
        objects["original-14"][0]["folder"] = "other-allowed-folder"
    elif kind == "previous_observation_missing":
        (args["root"] / "stage-candidate-intent.json").unlink()
    elif kind in {"bad_cross", "bad_current_chain"}:
        alternate = stage(14, args["previous"] if kind == "bad_cross" else {},
                          cross={"applicability": "FIRST_ORIGINAL_IN_INVENTORY"} if kind == "bad_cross" else None)
        args["staged_receipt"], args["staged_sha"] = alternate[2], alternate[3]
    elif kind == "duplicate_manifest_id":
        alternate = stage(14, args["previous"], manifest_id="manifest-13")
        args["staged_receipt"], args["staged_sha"] = alternate[2], alternate[3]
    elif kind == "bad_current_receipt_pin":
        args["staged_sha"] = "0"*64
    elif kind == "bad_current_archive":
        meta, data = objects["segment-14"]
        objects["segment-14"] = (meta, b"\0" * len(data))
    elif kind == "legacy_claim_drift":
        claim = args["claim_cas"].snapshot.return_value
        args["claim_cas"].snapshot.side_effect = [claim, Snapshot(claim.record_id, '"new"', claim.body)]
    with pytest.raises(Stop, match=error):
        append.append_next_staged_candidate(**args)
    assert args["cas"].replace.call_count == 1
    assert not (args["root"] / "stage-candidate-intent-015.json").exists()


@pytest.mark.parametrize("sent", [False, True])
def test_ambiguous_successor_only_observes_after_restart(lane, sent):
    args, _, _, _, _, readbacks = lane
    cas = args["cas"]
    replace = cas.replace.side_effect
    def lost(expected, candidate):
        if sent:
            replace(expected, candidate)
        raise Stop("CAS_OUTCOME_UNKNOWN")
    cas.replace.side_effect = lost
    with pytest.raises(Stop, match="CAS_OUTCOME_UNKNOWN"):
        append.append_next_staged_candidate(**args)
    seen = list(readbacks)
    expected = "STAGE_QA_APPEND_OBSERVED" if sent else "APPEND_HOLD_ABSENT"
    assert append.append_next_staged_candidate(**args)["status"] == expected
    assert append.append_next_staged_candidate(**args)["status"] == expected
    assert seen == readbacks
    assert cas.replace.call_count == 2


def test_same_body_with_different_etag_cannot_rebind_observed_successor(lane):
    args, _, _, _, _, _ = lane
    append.append_next_staged_candidate(**args)
    cas = args["cas"]
    observed = cas.snapshot.return_value
    cas.snapshot.return_value = Snapshot(observed.record_id, '"alien"', observed.body)
    with pytest.raises(Stop, match="STAGE_QA_PREVIOUS_UNOBSERVED"):
        append.append_next_staged_candidate(**args)
    assert cas.replace.call_count == 2
