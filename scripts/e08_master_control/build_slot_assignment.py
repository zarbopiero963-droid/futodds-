"""Reproduce the 511-row routing register. Routing is not certification."""
import argparse
from collections import Counter
import csv
import io
from pathlib import Path
import subprocess

PIN="1bf69fc3cc6ac306c6d7e86df875cb4d6bdde18a"
TREE="798dfbd75cbbd79d5fe9dac02d6e0d313e8e78aa"
LEGACY={18:56,19:50,20:47,21:47,22:50,23:56,24:45,25:45,26:45,27:45,28:47,29:47,30:47,31:49,
        32:49,33:47,34:50,35:50,36:50,37:51,38:53,39:54,40:53}
HEADER=("slot_id","family","source_issue","legacy_plan_id","primary_pr","assignment_basis","certification_for_master60")

def read(path,repo):
    raw=subprocess.check_output(["git","-C",str(repo),"show",PIN+":"+path])
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline="")))

def route(rows,e08):
    keys=[x["slot_id"] for x in rows]
    if len(keys)!=511 or len(set(keys))!=511:
        raise ValueError("authoritative catalogue must have 511 distinct slots")
    expected={*(str(x) for x in range(1,328)),*(f"I{x:02d}" for x in range(1,98)),
              *(f"PB{x:02d}" for x in range(1,19)),*(f"AN{x:02d}" for x in range(1,13)),
              *(f"QR{x:02d}" for x in range(1,16)),*(f"OP{x:02d}" for x in range(1,13)),
              *(f"SP{x:02d}" for x in range(1,11)),*(f"AI{x:02d}" for x in range(1,11)),
              *(f"SD{x:02d}" for x in range(1,11))}
    if set(keys)!=expected or len(e08)!=135 or len(set(e08))!=135 or not set(e08)<=expected:
        raise ValueError("unexpected slot universe or E08 scope")
    verified_scope=set(e08)
    for x in rows:
        k=x["slot_id"]
        legacy=x["implementation_roadmap_id"]
        if k in verified_scope:
            pr,rule=43,"E08_SCOPE_AT_PIN"
        elif x["family"]=="INDICATOR":
            pr,rule=45,"E09_INDICATOR_SCOPE_REVIEW"
        else:
            pr,rule=LEGACY[int(legacy.removeprefix("RM-PR-"))],"PROVISIONAL_LEGACY_TO_V6"
        # Routing does not import unqualified previous PASS labels as final gates.
        yield (k,x["family"],x["source_issue"],legacy,pr,rule,"NO_FINAL_CLAIM_FROM_ROUTING")

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("repo",type=Path);a.add_argument("output",type=Path);b=a.parse_args()
    tree=subprocess.check_output(["git","-C",str(b.repo),"rev-parse","--verify",PIN+"^{tree}"],text=True).strip()
    if tree!=TREE:raise ValueError("unexpected catalogue evidence tree")
    rows=read("docs/SCIENTIFIC_TRACEABILITY.csv",b.repo)
    e08=[x["id"] for x in read("docs/v6-prematch-evidence/E08_ID_GATE_INDEX_cd2fad5.csv",b.repo)]
    slots=list(route(rows,e08))
    with b.output.open("x",newline="",encoding="utf-8") as out:
        w=csv.writer(out,lineterminator="\n");w.writerow(HEADER);w.writerows(slots)
    print("mapped=",len(slots),"E08=",sum(v[4]==43 for v in slots),"by_primary_pr=",dict(sorted(Counter(v[4] for v in slots).items())))
if __name__=="__main__":main()
