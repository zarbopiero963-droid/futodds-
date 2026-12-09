from dataclasses import replace
from datetime import datetime, timedelta, timezone
import unittest

from e13_cpu_timing import benchmark_history, PHASES
from e13_history_model import train
from test_e13_history_model import fixture

class CPUTimingTest(unittest.TestCase):
    def setUp(self):
        self.rows=fixture()
        self.arguments={"league":"synthetic","lineage":{"source_sha256":"a"*64,"manifest_sha256":"b"*64}}

    def test_scientific_receipt_equal_to_plain_path(self):
        plain=train(self.rows,**self.arguments)
        model,timing=benchmark_history(self.rows,**self.arguments)
        self.assertEqual(model,plain)
        self.assertEqual(timing["rows_fit"],64)
        self.assertEqual(timing["rows_holdout"],25)
        self.assertGreater(timing["process_lifetime_peak_rss_kib"],0)
        self.assertFalse(timing["includes_import_or_data_load"])
        for name in PHASES:
            self.assertEqual(timing["phase_ns"][name]["status"],"EXECUTED")
            self.assertGreaterEqual(timing["phase_ns"][name]["wall_ns"],0)
        self.assertGreaterEqual(timing["total_wall_ns"],
                                sum(timing["phase_ns"][k]["wall_ns"] for k in PHASES))
        for name in ("calibration_fit","hyperparameter_search"):
            self.assertEqual(timing["phase_ns"][name]["status"],"NOT_RUN")
            self.assertNotIn("wall_ns",timing["phase_ns"][name])

    def test_holdout_labels_change_only_evaluation_not_model(self):
        changed=[replace(r,hg=(55 if r.hg+r.ag<3 else 0),ag=0) if r.stage=="holdout"
                 else r for r in self.rows]
        before,_=benchmark_history(self.rows,**self.arguments)
        after,_=benchmark_history(changed,**self.arguments)
        self.assertEqual(before["model_sha256"],after["model_sha256"])
        self.assertEqual(before["frozen_receipt"],after["frozen_receipt"])
        self.assertNotEqual(before["holdout"]["scores"],after["holdout"]["scores"])

    def test_crossed_stage_split_refused_without_timing_receipt(self):
        later=datetime.fromisoformat(self.rows[75].cutoff).astimezone(
            timezone(timedelta(hours=2))).isoformat()
        altered=[replace(r,available=later) if idx==74 else r for idx,r in enumerate(self.rows)]
        with self.assertRaisesRegex(ValueError,"crosses chronological split"):
            benchmark_history(altered,**self.arguments)

if __name__=="__main__":
    unittest.main()
