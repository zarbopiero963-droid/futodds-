"""Aggregate completed reviewed scopes, not calculations or duplicate receipts."""
import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re

def utc(v):
    x=datetime.fromisoformat(v)
    if x.tzinfo is None:raise ValueError("timezone-aware time required")
    return x.astimezone(timezone.utc)

def progress(events, as_of, current_candidate):
    if not re.fullmatch(r"[a-f0-9]{40}",current_candidate):
        raise ValueError("exact current candidate SHA required")
    latest={}; last_hour=set(); applied=set()
    for e in events:
        if e["status"]!="CERTIFIED_FOR_REVIEWED_SCOPE" or e["outcome"]!="COMPLETE_FOR_REVIEWED_SCOPE":
            continue
        stamp=utc(e["approved_utc"])
        if stamp>as_of:raise ValueError("completion occurs after report time")
        i=e["id"];scope=e["scope"]
        k=(i, scope, e["candidate_sha"],e["bundle_sha256"])
        if k in applied: continue
        applied.add(k)
        if stamp>=as_of-timedelta(hours=1):
            last_hour.add(i)
        key=(i,scope)
        if key not in latest or stamp>latest[key][0]:
            latest[key]=(stamp,e)
    return {"as_of_utc":as_of.isoformat(), "current_candidate":current_candidate,
            "unique_ids_certified_in_trailing_hour":len(last_hour),
            "trailing_window_seconds":3600,
            "unique_ids_for_exact_candidate":len({k[0] for k,(_,e) in latest.items()
                                                    if e["candidate_sha"]==current_candidate}),
            "different_candidate_revalidation_required":sorted({k[0] for k,(_,e) in latest.items()
                                                    if e["candidate_sha"]!=current_candidate}),
            "previous_certifications_preserved":len(latest),
            "note":"Observed trailing window, not a sustained rate or forecast"}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events",type=Path,required=True)
    parser.add_argument("--candidate",required=True)
    parser.add_argument("--as-of")
    a=parser.parse_args()
    events=[json.loads(line) for line in a.events.read_text(encoding="utf-8").splitlines() if line.strip()]
    print(json.dumps(progress(events,utc(a.as_of) if a.as_of else datetime.now(timezone.utc),
                              a.candidate),sort_keys=True))
if __name__=="__main__":
    main()
