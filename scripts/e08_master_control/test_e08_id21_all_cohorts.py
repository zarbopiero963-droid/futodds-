import unittest
from unittest.mock import patch

from e08_id21_all_cohorts import audit_differences,base


class ID21Tests(unittest.TestCase):
    def test_signed_counts_and_duplicate_differential_outside_grid(self):
        # 3–2 and 2–1 are both +1 but the former is in the excluded tail.
        r=audit_differences([(3,2),(2,1),(1,2),(0,0)],2)
        self.assertEqual(r["expected_bin_checks"],5)
        self.assertEqual(r["in_grid_signed_row_counts"],{"negative":1,"zero":1,"positive":1})
        self.assertEqual((r["in_grid"],r["outside_grid"],r["discrepant_bins"]),(3,1,0))
        self.assertTrue(r["tail_plus_bins_reconciles"])

    def test_wrong_sign_detected_even_though_mass_is_preserved(self):
        actual=base.markets.ScoreMatrix.goal_difference_distribution
        def wrong(engine):return {-k:v for k,v in actual(engine).items()}
        with patch.object(base.markets.ScoreMatrix,"goal_difference_distribution",wrong):
            result=audit_differences([(2,1),(2,0),(0,0),(1,1)],2)
        self.assertEqual(result["discrepant_bins"],4)
        self.assertTrue(result["tail_plus_bins_reconciles"])

    def test_wrong_renormalization_and_all_tail(self):
        r=audit_differences([(1,2),(2,1)],0)
        self.assertEqual((r["in_grid"],r["outside_grid"]),(0,2))
        self.assertTrue(r["tail_plus_bins_reconciles"])
        actual=base.markets.ScoreMatrix.goal_difference_distribution
        def wrong(engine):return {k:v/(1-engine.tail_mass) for k,v in actual(engine).items()}
        with patch.object(base.markets.ScoreMatrix,"goal_difference_distribution",wrong):
            r=audit_differences([(2,1),(7,6),(1,2)],2)
        self.assertEqual(r["discrepant_bins"],2)
        self.assertFalse(r["tail_plus_bins_reconciles"])

    def test_domain_rejects_bad_scores_and_grid(self):
        for scores,limit in (([],2), ([(False,1)],2), ([(0,-1)],2), ([(0,1.0)],2), ([(0,0)],17)):
            with self.assertRaises(ValueError):
                audit_differences(scores,limit)
