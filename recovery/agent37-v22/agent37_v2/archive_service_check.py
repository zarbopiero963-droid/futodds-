"""Connect a pinned service profile to its exact Drive records, without writes."""
import argparse
from contextlib import ExitStack
import json
from pathlib import Path

import httpx

from .archive_claimed_service import _receipt
from .archive_drive_split import archive_drive_split
from .archive_master_checkpoint import TOTAL, digest, inspect_checkpoint
from .archive_service_profile import bind_profile
from .archive_writer_claim import verify_live_claim
from .drive_v2_cas import PinnedRecordCAS
from .legacy_handoff_gate import LegacyPauseGuard
from .master_transition import _mapping
from .state import Stop, require


def inspect_service(profile, profile_sha, receipt_sha, *, transport=None, token_transport=None):
    """Observe claim, catalog and frozen historical controls; does not launch."""
    bound = bind_profile(profile,profile_sha)
    pre, d, pins = (bound[key] for key in ("preflight","proposal","pins"))
    receipt, claim_pin = _receipt(Path(pre["workspace"]),receipt_sha,profile_sha)
    require((receipt["control"],receipt["catalog"]) == (d["claim"]["id"],d["catalog"]["id"]),
            "ARCHIVE_SERVICE_PROFILE_CLAIM_ALIAS")
    legacy = pre["drive"]["records"]

    with ExitStack() as stack:
        reader, _, writer = stack.enter_context(archive_drive_split(
            read_grant=pre["reader_grant"],write_grant=pre["writer_grant"],
            originals_folder=pre["drive"]["origins"]["folder"],legacy_folder=d["predecessor"]["folder"],
            destination=pins["destination"],transport=transport,token_transport=token_transport))

        def record(file_id, folder, title, auth):
            handle = PinnedRecordCAS(file_id=file_id,folder_id=folder,title=title,
                                     access_token=auth,transport=transport)
            stack.callback(handle.close)
            return handle

        refs = {role:record(legacy[role]["id"],legacy[role]["parent"],pre["titles"][role],
                            reader.token_supplier) for role in ("checkpoint","lock")}
        guard = LegacyPauseGuard(refs["checkpoint"].snapshot,refs["lock"].snapshot,
                                checkpoint_sha=pins["baseline_sha"],lock_sha=legacy["lock"]["sha256"],
                                expected_etags=tuple(d["legacy_etags"]))
        handles = {key:record(d[key]["id"],pins["destination"],d[key]["title"],writer)
                   for key in ("catalog","claim")}
        snapshot = handles["catalog"].snapshot()
        verify_live_claim(handles["claim"],pinned=claim_pin,catalog=snapshot,profile_sha=profile_sha,
                          claim_sha=receipt["claim_sha256"])
        data = _mapping(snapshot.body)
        require((data.get("epoch"),data.get("writer")) == (receipt["epoch"],receipt["writer"]),
                "ARCHIVE_SERVICE_CATALOG_CLAIM_MISMATCH")
        observed = inspect_checkpoint(snapshot.body,checkpoint_sha=digest(snapshot.body),**pins)
        guard.check()
        require(handles["catalog"].snapshot()==snapshot,"ARCHIVE_SERVICE_CATALOG_CHANGED")
    return {"status":"SERVICE_RECORDS_OBSERVED_NO_AUTHORITY","catalog_candidate_count":observed["master_pass"],
            "inventory_count":TOTAL,"next_file":observed["next_file"],"legacy_writer_excluded":False,
            "production_started":False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile",required=True)
    parser.add_argument("--sha256",required=True)
    parser.add_argument("--receipt-sha256",required=True)
    args = parser.parse_args()
    try:
        checked = inspect_service(args.profile,args.sha256,args.receipt_sha256)
    except (Stop,httpx.HTTPError,OSError,ValueError,TypeError,KeyError) as fault:
        print(json.dumps({"status":"SERVICE_RECORD_CHECK_REFUSED",
                          "reason":fault.code if isinstance(fault,Stop) else type(fault).__name__}))
        return 2
    print(json.dumps(checked,sort_keys=True))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
