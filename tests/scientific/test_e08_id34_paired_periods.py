import math
import unittest
from fractions import Fraction

import numpy as np
import pytest
from futodds.science import timing


def learned(first,second):
    est=timing.period_goal_ratio_model([first],[second],prior_ht_share=.5,prior_strength=4)
    return {k:est[k] for k in ("ht_share","second_half_share")}


class PairedPeriodIntegrationTests(unittest.TestCase):
    @pytest.mark.hard
    def test_explicit_pair_keeps_rare_rate_when_first_share_rounds_to_one(self):
        pair=learned(2**60,0)
        self.assertEqual(pair["ht_share"],1.0)
        self.assertGreater(pair["second_half_share"],0)
        lam=2**59
        rates=timing.period_lambdas(lam,0,**pair)
        self.assertEqual(rates["lambda_2h_home"],lam*pair["second_half_share"])
        self.assertGreater(rates["lambda_2h_home"],0)
        with self.assertRaises(timing.ScienceBatch2Error):
            timing.period_lambdas(lam,0,ht_share=pair["ht_share"])

    @pytest.mark.fast
    def test_true_endpoint_pair_and_legacy_scalar_are_distinct(self):
        self.assertEqual(timing.period_lambdas(4,2,ht_share=.25)["lambda_2h_home"],3)
        self.assertEqual(timing.period_lambdas(4,2,ht_share=1,second_half_share=0)["lambda_2h_home"],0)
        for h,a in ((0.,0.),(.3,.4),(1.,.001),(-.1,1.),(True,0.),
                    (.3,float("nan")),(.3,float("inf"))):
            with self.assertRaises(timing.ScienceBatch2Error):
                timing.period_lambdas(4,2,ht_share=h,second_half_share=a)

    @pytest.mark.hard
    def test_ht_and_second_half_actual_kernels_receive_both_shares(self):
        h_first=learned(0,2**60)
        h_late=learned(2**60,0)
        lam=2**59
        ht=timing.ht_score_matrix(lam,0,**h_first,max_goals=2)
        sh=timing.second_half_score_matrix(lam,0,**h_late,max_goals=2)
        model=timing.second_half_goal_model(lam,0,**h_late,max_goals=2)
        self.assertEqual(h_first["second_half_share"],1.0)
        self.assertGreater(h_first["ht_share"],0)
        self.assertAlmostEqual(ht.matrix[1,0]/ht.matrix[0,0],lam*h_first["ht_share"])
        self.assertAlmostEqual(sh.matrix[1,0]/sh.matrix[0,0],lam*h_late["second_half_share"])
        np.testing.assert_array_equal(sh.matrix,model["score_matrix"].matrix)
        self.assertAlmostEqual(model["home_pmf"][1]/model["home_pmf"][0],lam*h_late["second_half_share"])

    @pytest.mark.hard
    def test_rare_second_half_survives_ht_ft_joint_and_shifted_transition(self):
        pair=learned(2**60,0)
        late_rate=2*pair["second_half_share"]
        joint,_=timing.ht_ft_joint_matrix(2,0,**pair,max_ht_goals=2,max_ft_goals=2)
        shifted=timing.ht_to_ft_transition(2,1,2,0,**pair,max_added=2)
        self.assertGreater(joint[0,1],0)
        self.assertGreater(shifted.matrix[3,1],0)
        self.assertTrue(math.isclose(joint[0,1]/joint[0,0],late_rate,rel_tol=3e-15,abs_tol=0))
        self.assertTrue(math.isclose(shifted.matrix[3,1]/shifted.matrix[2,1],late_rate,rel_tol=3e-15,abs_tol=0))

    @pytest.mark.hard
    def test_non_endpoint_pair_preserves_separate_input_even_if_legacy_complement_differs(self):
        pair=learned(10**16,0)
        self.assertLess(pair["ht_share"],1.0)
        self.assertNotEqual(pair["second_half_share"],1.0-pair["ht_share"])
        got=timing.period_lambdas(2,1,**pair)
        self.assertEqual(got["second_half_share"],pair["second_half_share"])
        self.assertEqual(got["lambda_2h_home"],2*pair["second_half_share"])

    @pytest.mark.hard
    def test_exact_fallback_keeps_smallest_representable_share_both_directions(self):
        q=math.ulp(0.0)
        first=timing.period_goal_ratio_model([q],[2.0],prior_ht_share=.5,prior_strength=q)
        second=timing.period_goal_ratio_model([2.0],[q],prior_ht_share=.5,prior_strength=q)
        self.assertEqual((first["ht_share"],first["second_half_share"]),(q,1.0))
        self.assertEqual((second["ht_share"],second["second_half_share"]),(1.0,q))
        self.assertNotEqual(timing.period_lambdas(4,4,ht_share=q,second_half_share=1.)["lambda_ht_home"],0)

    @pytest.mark.hard
    def test_exact_fallback_still_rounds_genuinely_unrepresentable_share_to_zero(self):
        q=math.ulp(0.0)
        for early,late,key in ((0.,4.,"ht_share"),(4.,0.,"second_half_share")):
            got=timing.period_goal_ratio_model([early],[late],prior_ht_share=.5,prior_strength=q)
            self.assertEqual(got[key],0.)

    @pytest.mark.fast
    def test_pairwise_missing_not_zero_and_invalid_counts_rejected(self):
        got = timing.period_goal_ratio_model([3, np.nan, 40], [1, 50, np.nan],
                                             prior_ht_share=.25, prior_strength=4)
        self.assertEqual((got["n_matches"], got["ht_goals"], got["second_half_goals"]), (1, 3, 1))
        self.assertEqual((got["ht_share"], got["second_half_share"]), (.5, .5))
        for early, late in (([1], []), ([-1], [1]), ([np.inf], [1])):
            with self.assertRaises(timing.ScienceBatch2Error):
                timing.period_goal_ratio_model(early, late)

    @pytest.mark.hard
    def test_independent_rational_scale_stress_for_both_periods(self):
        # Binary-scaled counts & strength give a wide domain without adding
        # input approximation to the independent Fraction reference.
        for exponent in (-900, -450, 0, 450, 900):
            for left, right in ((1, 13), (13, 1), (0, 13), (13, 0)):
                with self.subTest(exponent=exponent, left=left, right=right):
                    scale = math.ldexp(1.0, exponent)
                    got = timing.period_goal_ratio_model([left*scale], [right*scale],
                                                         prior_ht_share=.25, prior_strength=4*scale)
                    expected = (Fraction(left+1, left+right+4), Fraction(right+3, left+right+4))
                    for key, value in zip(("ht_share", "second_half_share"), expected):
                        self.assertTrue(math.isclose(got[key], float(value), rel_tol=5e-16, abs_tol=0))
