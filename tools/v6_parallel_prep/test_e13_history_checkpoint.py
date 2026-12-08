from dataclasses import replace
from hashlib import sha256
import copy
import json
import unittest
from unittest.mock import patch

from e13_history_model import train
from e13_history_checkpoint import freeze, restore
from e13_training_receipt import digest
from test_e13_history_model import fixture

LINEAGE={"source_sha256":"a"*64,"manifest_sha256":"b"*64}
CODE="c"*64


class CheckpointTest(unittest.TestCase):
    def setUp(self):
        self.rows=fixture()
        self.report=train(self.rows,league="synthetic",lineage=LINEAGE,research_estimated=True)
        self.raw=freeze(self.report,self.rows,lineage=LINEAGE,code_sha=CODE)
        self.pin=sha256(self.raw).hexdigest()

    def load(self, raw=None, rows=None, pin=None, **kw):
        return restore(self.raw if raw is None else raw,self.rows if rows is None else rows,
                       expected_sha=self.pin if pin is None else pin,
                       lineage=kw.get("lineage",LINEAGE),code_sha=kw.get("code_sha",CODE))

    def test_roundtrip_no_fit_and_label_flip(self):
        rows=[replace(r,hg=9,ag=0) if r.stage=="holdout" else r for r in self.rows]
        with patch("e13_history_model.train",side_effect=AssertionError("unexpected fit")):
            out=self.load(rows=list(reversed(rows)))
        self.assertEqual(out["forecast_sha256"],self.report["holdout"]["prediction_sha256"])
        self.assertEqual(out["forecast_count"],25)
        self.assertFalse(out["promotion"])

    def test_tamper_no_pin_and_invalid_nested_rehashed(self):
        body=json.loads(self.raw)
        body["model"]["unexpected_override"]=True
        replacement=json.dumps(body).encode()
        with self.assertRaisesRegex(ValueError,"SHA"):
            self.load(raw=replacement)
        with self.assertRaisesRegex(ValueError,"fields"):
            self.load(raw=replacement,pin=sha256(replacement).hexdigest())

    def test_frozen_donor_and_target_identity(self):
        for i,change in ((0,{"hg":8}),(0,{"available":"2026-01-03T01:00:00Z"}),
                         (119,{"key":"changed"}),(119,{"home":"other"})):
            with self.subTest(change=change),self.assertRaisesRegex(ValueError,"frozen"):
                self.load(rows=self.rows[:i]+[replace(self.rows[i],**change)]+self.rows[i+1:])

    def test_donor_rebinding_with_same_model_and_forecasts_rejected(self):
        newrows=[replace(self.rows[0],available="2026-01-02T00:00:01Z")]+self.rows[1:]
        changed=train(newrows,league="synthetic",lineage=LINEAGE,research_estimated=True)
        self.assertEqual(self.report["model_sha256"],changed["model_sha256"])
        self.assertEqual(self.report["holdout"]["prediction_sha256"],
                         changed["holdout"]["prediction_sha256"])
        self.assertNotEqual(self.report["frozen_receipt_sha256"],changed["frozen_receipt_sha256"])
        with self.assertRaisesRegex(ValueError,"frozen donor"):
            freeze(self.report,newrows,lineage=LINEAGE,code_sha=CODE)

    def test_self_consistent_foreign_custody_and_scope_rejected(self):
        for changed in ({"league":"foreign"},{"model_sha256":"a"*64},{"scope":"WRONG"}):
            report=copy.deepcopy(self.report)
            report["lineage"].update(changed)
            report["lineage_receipt_sha256"]=digest(report["lineage"])
            with self.subTest(changed=changed),self.assertRaisesRegex(ValueError,"foreign"):
                freeze(report,self.rows,lineage=LINEAGE,code_sha=CODE)
        report=copy.deepcopy(self.report)
        report["frozen_receipt"]["production"]=True
        report["frozen_receipt_sha256"]=digest(report["frozen_receipt"])
        with self.assertRaisesRegex(ValueError,"scope"):
            freeze(report,self.rows,lineage=LINEAGE,code_sha=CODE)

    def test_rehashed_modified_envelope_rejected(self):
        body=json.loads(self.raw)
        body["donor_sha256"]="f"*64
        raw=json.dumps(body).encode()
        with self.assertRaisesRegex(ValueError,"envelope"):
            self.load(raw=raw,pin=sha256(raw).hexdigest())

    def test_lineage_and_duplicate_json_fields(self):
        with self.assertRaisesRegex(ValueError,"pins"):
            self.load(lineage={**LINEAGE,"source_sha256":"d"*64})
        with self.assertRaisesRegex(ValueError,"pins"):
            self.load(code_sha="d"*64)
        raw=b'{"model":{},"model":{}}'
        with self.assertRaisesRegex(ValueError,"invalid checkpoint JSON"):
            self.load(raw=raw,pin=sha256(raw).hexdigest())


if __name__ == "__main__":
    unittest.main()
