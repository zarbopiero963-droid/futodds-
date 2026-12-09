import unittest
from unittest.mock import patch

from e08_id20_empirical_totals import admitted,compare_totals,markets


def row(key, **overrides):
    data={"country":"Italy","competition":"Serie A","match_entity_id":key,"entity_confidence":"CERTAIN",
          "is_tbc":False,"is_primary":True,"is_eval_eligible":True,"status":"FT","home_goals":0,"away_goals":1}
    data.update(overrides)
    return data


class ID20Tests(unittest.TestCase):
    def test_outside_records_do_not_enter_same_total_as_inside(self):
        # Both 3–0 (outside) and 2–1 (inside) total to three. ID20's
        # nonrenormalized grid must not place the former in the visible bin.
        r=compare_totals([(3,0),(2,1),(0,0)],2)
        self.assertEqual((r["expected_bin_checks"],r["discrepant_bins"],r["outside_grid"]),(5,0,1))
        self.assertTrue(r["tail_plus_bins_reconciles"])

    def test_all_tail_and_zero_bins_distinct(self):
        r=compare_totals([(1,2),(2,1)],0)
        self.assertEqual((r["expected_bin_checks"],r["in_grid"],r["outside_grid"]),(1,0,2))
        self.assertTrue(r["tail_plus_bins_reconciles"])

    def test_wrong_renormalization_is_detected(self):
        actual=markets.ScoreMatrix.goal_count_distribution
        def wrong(engine):return {k:v/(1-engine.tail_mass) for k,v in actual(engine).items()}
        with patch.object(markets.ScoreMatrix,"goal_count_distribution",wrong):
            result=compare_totals([(3,0),(2,1),(0,0)],2)
        self.assertEqual(result["discrepant_bins"],2)
        self.assertFalse(result["tail_plus_bins_reconciles"])

    def test_provisional_guard_blocks_disputed_duplicates_vs_other_cohorts(self):
        scores,blocked=admitted([row("good"),row("dupe"),row("dupe"),
                                row("uncertain",entity_confidence="PROBABLE"),
                                row("nogoal",away_goals=True),row("notfinal",status="AET"),
                                row("out",competition="Serie B")])
        self.assertEqual(scores,[(0,1)])
        self.assertEqual(blocked,{"DUPLICATE_LOCAL_IDENTITY":2,"UNRESOLVED_LOCAL_IDENTITY":1,
                                 "INVALID_FINAL_GOALS":1,"NOT_PRIMARY_ELIGIBLE_FINAL":1})
        with self.assertRaises(ValueError):
            compare_totals([(False,0)],0)
