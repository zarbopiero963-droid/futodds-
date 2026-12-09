import unittest
from datetime import datetime,timezone
from fractions import Fraction
from unittest.mock import patch

from e08_id34_period_ratio import compare_periods,qualify_periods,timing


def row(key, **overrides):
    data={"country":"Italy","competition":"Serie A","season":"2024/25",
          "kickoff":datetime(2025,1,1,tzinfo=timezone.utc),"match_entity_id":key,
          "entity_confidence":"CERTAIN","is_tbc":False,"is_primary":True,
          "is_eval_eligible":True,"status":"FT","home_goals":2,"away_goals":1,
          "ht_score":"1 - 0","ht_home_goals":1,"ht_away_goals":0}
    data.update(overrides)
    return data


class ID34Tests(unittest.TestCase):
    def test_exact_independent_both_shares_and_integer_accounting(self):
        r=compare_periods([(3,2,2,0),(0,0,0,0),(0,3,0,1)])
        self.assertEqual((r["first_half_goals"],r["second_half_goals"]),(3,5))
        self.assertEqual((r["rational_share_checks"],r["integer_accounting_checks"]),(2,3))
        self.assertEqual((r["rational_share_failures"],r["integer_accounting_failures"]),(0,0))
        got=timing.period_goal_ratio_model([2,0,1],[3,0,2],prior_ht_share=.5,prior_strength=4)
        self.assertAlmostEqual(got["ht_share"],float(Fraction(5,12)))
        self.assertAlmostEqual(got["second_half_share"],float(Fraction(7,12)))

    def test_empty_and_zero_are_distinct_and_pseudo_count_is_visible(self):
        r=compare_periods([(0,0,0,0)],prior_share=Fraction(1,8),prior_strength=Fraction(3))
        self.assertEqual(r["rational_share_failures"],0)
        with self.assertRaises(ValueError):
            compare_periods([])
        with self.assertRaises(ValueError):
            compare_periods([(0,0,0,1)])

    def test_source_null_sentinel_noncanonical_and_per_team_ft_mismatch(self):
        rows=[row("pass"),row("empty",ht_score=None,ht_home_goals=None,ht_away_goals=None),
              row("dash",ht_score="-",ht_home_goals=None,ht_away_goals=None),
              row("format",ht_score="1 x 0",ht_home_goals=None,ht_away_goals=None),
              row("lost",ht_home_goals=None,ht_away_goals=None),
              row("invalid",ht_score="3-0",ht_home_goals=3),
              row("shape",ht_score="0-1"),
              row("nonft",status="AET")]
        result,old,blocked,total,_=qualify_periods(rows)
        self.assertEqual((sum(map(len,result.values())),total),(1,8))
        self.assertEqual(old,{"NOT_PRIMARY_ELIGIBLE_FINAL":1})
        self.assertEqual(blocked,{"NO_HT_SOURCE_VALUE":1,"HT_SOURCE_DASH_SENTINEL":1,
                                  "HT_SOURCE_NONCANONICAL":1,"HT_RAW_TYPED_MISMATCH":2,
                                  "HT_EXCEEDS_FT_BY_TEAM":1})

    def test_swapping_period_shares_is_detected_even_if_sum_is_preserved(self):
        native=timing.period_goal_ratio_model
        def wrong(*a,**kw):
            r=native(*a,**kw)
            return dict(r,ht_share=r["second_half_share"],second_half_share=r["ht_share"])
        with patch.object(timing,"period_goal_ratio_model",wrong):
            r=compare_periods([(3,2,2,0),(0,3,0,0)])
        self.assertEqual(r["rational_share_failures"],2)
        self.assertEqual(r["complement_failures"],0)
