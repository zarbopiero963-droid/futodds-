"""Synthetic reference checks only: no matches, model fit or PIT evidence."""
from fractions import Fraction
import math
import unittest

from futodds.science import indicators_prematch as indicators


class IndicatorOracle(unittest.TestCase):
    def test_pace_exact_ratio_and_alias(self):
        for numerator, denominator in ((3,2),(0,7),(9,14),(7,7)):
            with self.subTest(numerator=numerator, denominator=denominator):
                expected = float(Fraction(numerator, denominator))
                self.assertEqual(indicators.pace_index(numerator,denominator),expected)
                self.assertEqual(indicators.match_openness_index(numerator,denominator),expected)

    def test_pace_undefined(self):
        for values in ((4,0),(4,-2),(4,1e-14),(float("nan"),4),(4,float("inf"))):
            with self.subTest(values=values):
                self.assertTrue(math.isnan(indicators.pace_index(*values)))

    def test_attack_defence_mismatch_manual_signed_oracle(self):
        inputs = [Fraction(7,4),Fraction(3,4),Fraction(5,4),Fraction(1,2)]
        base = indicators.attack_defence_mismatch(*inputs)
        self.assertEqual(base, .25)
        self.assertEqual(indicators.attack_defence_mismatch(*inputs[2:],*inputs[:2]),-.25)
        self.assertEqual(indicators.attack_defence_mismatch(*(v+2 for v in inputs)),base)
        self.assertTrue(math.isnan(indicators.attack_defence_mismatch(None,1,1,1)))


if __name__ == "__main__":
    unittest.main()
