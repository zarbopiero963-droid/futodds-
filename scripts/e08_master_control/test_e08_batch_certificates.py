import os
from pathlib import Path
import tempfile
import unittest
from e08_batch_certificates import group_eval,persist
from evaluate_component_certificate import GATES

C="a"*40
F="b"*64
H="c"*64

def one(i,missing=()):
    job={"profile":{"id":i,"kind":"ISOLATED_DETERMINISTIC","contract_sha256":H},
         "candidate":C,"fingerprint":F}
    ev=[]
    for g in GATES:
        if g in missing:continue
        row={"id":i,"candidate_sha":C,"dependency_fingerprint":F,"gate":g,"producer_id":"run"}
        if g in ("TRAINING","OOS","CALIBRATION"):
            row.update(status="NOT_APPLICABLE",reason="isolated arithmetic",contract_sha256=H)
        else:
            row.update(status="PASS",proof_scope="CLOSED_GATE",artifact_sha256=H,test_or_audit="named")
        ev.append(row)
    return {**job,"evidence":ev}

def review(out,ids):
    return {"candidate_sha":C,"reviewer_id":"independent","decision":"APPROVED",
            "approved_bundles":[{k:out[i][k] for k in ("bundle_sha256","id","dependency_fingerprint")} for i in ids]}

class Batch(unittest.TestCase):
    def test_batch_commits_only_closed_individuals_once(self):
        rows=[one("20"),one("21"),one("22",{"REAL_DATA"})]
        unreviewed=group_eval(rows,C,["independent"])
        seen=[]
        checked=group_eval(rows,C,["independent"],review(unreviewed,["20","21"]),"e"*64,seen.extend)
        self.assertEqual(len(seen),2)
        self.assertEqual(checked["22"]["outcome"],"OPEN")
        with tempfile.TemporaryDirectory() as d:
            base=Path(d)
            self.assertEqual(persist(base,checked),2)
            self.assertEqual(persist(base,checked),0)

    def test_fail_closed_stale_bundle_mixed_candidate_open_gate(self):
        rows=[one("20"),one("21",{"REAL_DATA"})]
        before=group_eval(rows,C,["independent"])
        with self.assertRaisesRegex(ValueError,"open scientific"):
            group_eval(rows,C,["independent"],review(before,["21"]),"e"*64)
        a=review(before,["20"])
        a["approved_bundles"][0]["bundle_sha256"]="f"*64
        with self.assertRaisesRegex(ValueError,"different"):
            group_eval(rows,C,["independent"],a,"e"*64)
        with self.assertRaisesRegex(ValueError,"mixed"):
            group_eval([rows[0],{**rows[1],"candidate":"f"*40}],C,["independent"])
