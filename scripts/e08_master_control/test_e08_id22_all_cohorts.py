import unittest
from unittest.mock import patch

import numpy as np

from e08_id22_all_cohorts import audit_exact_cells,base


class ID22Tests(unittest.TestCase):
    def test_ordered_cells_both_access_modes_and_tail(self):
        r=audit_exact_cells([(0,2),(0,2),(2,0),(3,2),(5,5),(0,0)],2)
        self.assertEqual((r["bulk_ordered_cells"],r["in_grid_point_queries"]),(9,9))
        self.assertEqual((r["in_grid_rows"],r["outside_grid_rows"],r["distinct_observed_in_grid_pairs"]),(4,2,3))
        self.assertEqual(r["tail_failures"],0)
        self.assertEqual(r["out_of_grid_placeholder_queries"],2)
        self.assertEqual(r["out_of_grid_placeholder_failures"],0)

    def test_home_away_swap_is_caught_even_with_preserved_mass(self):
        actual=base.markets.ScoreMatrix.correct_score
        def wrong(engine,h=None,a=None):
            if h is None:
                out=actual(engine)
                return {("-".join(reversed(k.split("-"))) if "-" in k else k):v for k,v in out.items()}
            return actual(engine,a,h)
        with patch.object(base.markets.ScoreMatrix,"correct_score",wrong):
            r=audit_exact_cells([(0,2),(0,2),(2,0),(0,0)],2)
        self.assertEqual((r["bulk_discrepant_cells"],r["in_grid_point_failures"]),(2,2))
        self.assertEqual(r["mass_reconciliation_failures"],0)

    def test_wrong_tail_and_false_placeholder_detected(self):
        actual=base.markets.ScoreMatrix.correct_score
        def wrong(engine,h=None,a=None):
            if h is None:
                return dict(actual(engine),other=0.)
            out=actual(engine,h,a)
            return dict(out,in_grid=True)
        with patch.object(base.markets.ScoreMatrix,"correct_score",wrong):
            r=audit_exact_cells([(0,0),(2,1)],0)
        self.assertEqual(r["tail_failures"],1)
        self.assertEqual(r["mass_reconciliation_failures"],1)
        self.assertEqual(r["out_of_grid_placeholder_failures"],2)

    def test_zero_cells_and_conditional_other_not_confused(self):
        r=audit_exact_cells([(1,2),(2,1)],0)
        self.assertEqual((r["in_grid_rows"],r["outside_grid_rows"],r["tail_failures"]),(0,2,0))
        candidate=base.markets.ScoreMatrix(np.array([[.4]]),tail_mass=.6,renormalized=True)
        self.assertEqual(candidate.correct_score(),{"0-0":1.0,"other":0.0})
        with self.assertRaises(base.markets.MarketError):
            candidate.correct_score(0)
        with self.assertRaises(base.markets.MarketError):
            candidate.correct_score(True,0)
        with self.assertRaises(ValueError):
            audit_exact_cells([(1.5,0)],2)
