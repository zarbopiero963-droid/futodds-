"""Reconcile a GitHub readback summary without executing issue/comment content."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import re

ISSUES={1,2,3,4,5,6,7,8,26,31,35,44,58,59}
QUEUE=(43,45,47,49,50,51,52,53,54,46,48,55,56,57)
INFRA={16,37}
HEX=re.compile(r"[a-f0-9]{40}")
def read(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size>500_000:
        raise ValueError("invalid input snapshot")
    return json.loads(path.read_bytes())
def review(snapshot,slots,active):
    if active not in QUEUE:raise ValueError("active PR out of approved queue")
    seen=set()
    work={}
    for p in snapshot["pull_requests"]:
        n=p["number"]
        if type(n) is not int or n in seen or not isinstance(p["sha"],str) or not HEX.fullmatch(p["sha"]):
            raise ValueError("ambiguous PR snapshot")
        seen.add(n)
        if p["state"]=="open":work[n]=p
    issue={x["number"]:x for x in snapshot["issues"]}
    if len(issue)!=len(snapshot["issues"]):raise ValueError("ambiguous issue snapshot")
    registered={int(x["primary_pr"]) for x in slots}
    counts=Counter(x["slot_id"] for x in slots)
    if len(slots)!=511 or len(counts)!=511 or any(v!=1 for v in counts.values()) or not registered<=set(QUEUE):
        raise ValueError("bad component coverage")
    return {"roadmap_pending_pr_count":len(set(QUEUE)&work.keys()),
      "infra_open_pr_count":len(INFRA&work.keys()),"open_pr_count":len(work),
      "open_drafts":sum(p.get("draft") is True for p in work.values()),
      "original_issue_backlinks":sum(issue.get(n,{}).get("linked_to_60") is True for n in ISSUES),
      "unplanned_open_prs":sorted(work.keys()-set(QUEUE)-INFRA),
      "unlinked_issue_numbers":sorted(n for n,v in issue.items() if n!=60 and v["state"]=="open" and not v["linked_to_60"]),
      "active_pr":active,"active_sha":work.get(active,{}).get("sha"),"unique_components":len(counts),
      "science_certification_inferred":False}
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--github-readback",type=Path,required=True)
    a.add_argument("--slots",type=Path,required=True)
    a.add_argument("--active",type=int,required=True)
    x=a.parse_args()
    with x.slots.open(encoding="utf-8",newline="") as f:slots=list(csv.DictReader(f))
    out=review(read(x.github_readback),slots,x.active)
    print(json.dumps(out,sort_keys=True))
    return 0 if out["active_sha"] and not out["unplanned_open_prs"] and not out["unlinked_issue_numbers"] and out["original_issue_backlinks"]==14 else 2
if __name__=="__main__":
    raise SystemExit(main())
