from dataclasses import replace
from datetime import datetime, timedelta, timezone
import random
import unittest

from e13_history_model import Match, train


def fixture():
    rng = random.Random(13)
    zero = datetime(2026,1,1,tzinfo=timezone.utc)
    result = []
    for i in range(120):
        offset = i + (4 if i>=75 else 0) + (4 if i>=95 else 0)
        kick = zero + timedelta(days=offset)
        # Two alternating clubs and deterministically opposing scoring regimes.
        h,a = ("A","B") if i%2 else ("B","A")
        fits_low = i < 38
        hg = rng.choice([0,1,1,2,3] if fits_low else [0,2,3,4,5])
        ag = rng.choice([0,0,1,2,2] if fits_low else [0,1,2,3,3])
        result.append(Match(str(i),h,a,"fit" if i<75 else "calibration" if i<95 else "holdout",
                            kick.isoformat(),(kick-timedelta(minutes=1)).isoformat(),
                            (kick+timedelta(days=1)).isoformat(),"CALLER_ATTESTED",hg,ag,"synthetic"))
    return result


class ModelTest(unittest.TestCase):
    def setUp(self):
        self.rows=fixture()

    def run_model(self, rows=None, **kw):
        lineage=kw.pop("lineage", {"source_sha256":"a"*64,"manifest_sha256":"b"*64})
        return train(self.rows if rows is None else rows, league="synthetic", lineage=lineage, **kw)

    def test_exact_bucket_fit_oracle(self):
        out=self.run_model()
        from fractions import Fraction as F
        self.assertEqual(out["fit_rows"],64)
        self.assertEqual(out["holdout"]["rows"],25)
        self.assertGreaterEqual(sum(n>0 for n in out["model"]["bucket_fit_counts"].values()),2)
        self.assertFalse(out["promotion"])
        self.assertNotEqual(out["holdout"]["baseline"],out["holdout"]["scores"])
        eligible = self.rows[11:75]  # 10 arrived history rows + one result a day too recent
        self.assertEqual(F(out["model"]["baseline"]),
                         F(1+sum(r.hg+r.ag>=3 for r in eligible),66))
        self.assertEqual(sum(out["model"]["bucket_fit_counts"].values()),64)
        # In this one-match-per-day two-club fixture, the two teams'
        # latest-five scoring means sum to the latest-five total mean.
        buckets={k:[] for k in ("low","middle","high")}
        for i in range(11,75):
            totals=[r.hg+r.ag for r in self.rows[:i-1]]
            v=(F(sum(totals[-5:]),5)+F(sum(totals),len(totals)))/2
            group="low" if v<F(23,10) else "high" if v>=F(14,5) else "middle"
            buckets[group].append(self.rows[i].hg+self.rows[i].ag>=3)
        prior=F(out["model"]["baseline"])
        for name, labels in buckets.items():
            self.assertEqual(out["model"]["bucket_fit_counts"][name],len(labels))
            self.assertEqual(F(out["model"]["buckets"][name]),(sum(labels)+8*prior)/(len(labels)+8))

    def test_holdout_mutation_preserves_predictions(self):
        out=self.run_model()
        changed=[replace(r,hg=0,ag=0) if r.stage=="holdout" and r.hg+r.ag>=3 else
                 replace(r,hg=3,ag=0) if r.stage=="holdout" else r for r in self.rows]
        other=self.run_model(changed)
        self.assertEqual(out["holdout"]["prediction_sha256"],other["holdout"]["prediction_sha256"])
        self.assertEqual(out["model_sha256"],other["model_sha256"])
        self.assertNotEqual(out["holdout"]["scores"],other["holdout"]["scores"])

    def test_shuffle_invariance_and_research_gate(self):
        out=self.run_model()
        ordered=self.rows[::-1]
        self.assertEqual(out,self.run_model(ordered))
        ordered[0]=replace(ordered[0],availability="ESTIMATED_OFFLINE")
        with self.assertRaisesRegex(ValueError,"opt-in"):
            self.run_model(ordered)
        self.assertEqual(self.run_model(ordered,research_estimated=True)["scope"],"ESTIMATED_OFFLINE")

    def test_single_class_holdout_does_not_change_fit_or_forecast(self):
        from math import isfinite
        out=self.run_model()
        only_zero=[replace(r,hg=0,ag=0) if r.stage=="holdout" else r for r in self.rows]
        other=self.run_model(only_zero)
        self.assertEqual(other["holdout"]["label_support"],"SINGLE_CLASS")
        self.assertTrue(all(isfinite(v) for v in other["holdout"]["scores"].values()))
        self.assertEqual(out["holdout"]["prediction_sha256"],other["holdout"]["prediction_sha256"])
        self.assertEqual(out["model_sha256"],other["model_sha256"])
        self.assertFalse(other["promotion"])

    def test_reject_mixed_donors_in_each_stage_and_verify_lineage(self):
        from e13_training_receipt import digest
        for i in (0,75,95):
            with self.subTest(stage=self.rows[i].stage),self.assertRaisesRegex(ValueError,"competition"):
                self.run_model(self.rows[:i]+[replace(self.rows[i],league="other")]+self.rows[i+1:])
        before=self.run_model()
        after=self.run_model(lineage={"source_sha256":"c"*64,"manifest_sha256":"b"*64})
        self.assertEqual(before["model_sha256"],after["model_sha256"])
        self.assertEqual(digest(before["lineage"]),before["lineage_receipt_sha256"])
        self.assertNotEqual(before["lineage_receipt_sha256"],after["lineage_receipt_sha256"])
        with self.assertRaisesRegex(ValueError,"lineage"):
            self.run_model(lineage={"source_sha256":"invalid","manifest_sha256":"b"*64})

    def test_reject_cross_split_duplicate_and_naive(self):
        for i, patch in ((74,{"available":self.rows[75].cutoff}),
                         (5,{"key":self.rows[4].key}), (4,{"kickoff":"2026-01-05T00:00:00"}),
                         (5,{"hg":True}), (5,{"availability":"UNKNOWN"})):
            with self.subTest(patch=patch),self.assertRaises(ValueError):
                self.run_model(self.rows[:i]+[replace(self.rows[i],**patch)]+self.rows[i+1:])


if __name__ == "__main__":
    unittest.main()
