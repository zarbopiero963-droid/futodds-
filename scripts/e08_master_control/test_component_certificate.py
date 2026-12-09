import unittest
from evaluate_component_certificate import GATES,evaluate

class ComponentGate(unittest.TestCase):
    def setUp(self):
        self.profile={"id":"20","kind":"ISOLATED_DETERMINISTIC","contract_sha256":"a"*64}
        self.pin={"id":"20","candidate_sha":"b"*40,"dependency_fingerprint":"c"*64}
        self.args={"profile":self.profile,"candidate":"b"*40,"fingerprint":"c"*64,
                   "reviewer_ids":["second-reviewer"]}
        self.all=[]
        for g in GATES:
            item={**self.pin,"gate":g,"producer_id":"author"}
            if g in ("TRAINING","CALIBRATION","OOS"):
                item.update(status="NOT_APPLICABLE",reason="finite deterministic projection",
                            contract_sha256="a"*64)
            else:
                item.update(status="PASS",proof_scope="CLOSED_GATE",artifact_sha256="d"*64,test_or_audit=g)
            self.all.append(item)

    def test_isolated_certification_does_not_wait_for_other_ids(self):
        receipt=evaluate(**self.args,evidence=self.all,review=None)
        self.assertEqual(receipt["open_gates"],["INDEPENDENT_GATE_REVIEW"])
        review={**self.pin,"reviewer_id":"second-reviewer","decision":"APPROVED",
                "bundle_sha256":receipt["bundle_sha256"],"approval_artifact_sha256":"a"*64}
        self.assertEqual(evaluate(**self.args,evidence=self.all,review=review)["outcome"],
                         "COMPLETE_FOR_REVIEWED_SCOPE")
        with self.assertRaisesRegex(ValueError,"does not cover"):
            evaluate(**self.args,evidence=self.all[:-1],review=review)

    def test_partial_and_stale_fail_closed(self):
        item=next(x for x in self.all if x["gate"]=="REAL_DATA")
        with self.assertRaisesRegex(ValueError,"partial"):
            evaluate(**self.args,evidence=[{**item,"proof_scope":"ARITHMETIC_ONLY"}],review=None)
        with self.assertRaisesRegex(ValueError,"identity differs"):
            evaluate(**self.args,evidence=[{**item,"candidate_sha":"e"*40}],review=None)

    def test_predictive_does_not_inherit_training_na(self):
        self.profile["kind"]="PREDICTIVE"
        with self.assertRaisesRegex(ValueError,"applicable"):
            evaluate(**self.args,evidence=self.all,review=None)

    def test_self_review_rejected(self):
        one=evaluate(**self.args,evidence=self.all,review=None)
        review={**self.pin,"reviewer_id":"author","decision":"APPROVED",
                "bundle_sha256":one["bundle_sha256"],"approval_artifact_sha256":"a"*64}
        with self.assertRaisesRegex(ValueError,"independent"):
            evaluate(**{**self.args,"reviewer_ids":["author"]},evidence=self.all,review=review)

    def test_artifact_presence_and_digest(self):
        import hashlib
        from pathlib import Path
        import tempfile
        from evaluate_component_certificate import check_artifact
        with tempfile.TemporaryDirectory() as work:
            root=Path(work).resolve()
            data=b"independent-record"
            h=hashlib.sha256(data).hexdigest()
            with self.assertRaisesRegex(ValueError,"missing"):
                check_artifact(root,h)
            (root/h).write_bytes(data)
            check_artifact(root,h)
            (root/h).write_bytes(b"edited")
            with self.assertRaisesRegex(ValueError,"changed"):
                check_artifact(root,h)
