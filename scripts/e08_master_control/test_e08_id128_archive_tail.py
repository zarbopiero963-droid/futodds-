"""Protect exact archive tail validation from unordered float comparisons."""
import math
import unittest

from e08_id1_2_8_archival import compare_tail


class ArchiveTailTests(unittest.TestCase):
    def test_valid_small_tail_and_exact_zero_are_retained(self):
        self.assertEqual(compare_tail(0.0,0.0),(1,0.0))
        n,error=compare_tail(1e-11,1.00001e-11)
        self.assertEqual(n,1)
        self.assertLess(error,4e-15)

    def test_both_small_and_regular_inputs_reject_invalid_numbers(self):
        for expected in (0.0, 1e-12, 0.1):
            for actual in (math.nan, math.inf, -math.inf, -1e-8, 1.001):
                with self.subTest(expected=expected,actual=actual), self.assertRaisesRegex(ValueError,"unqualified"):
                    compare_tail(actual,expected)
        with self.assertRaisesRegex(ValueError,"unqualified"):
            compare_tail(0.0,math.nan)

    def test_tolerance_is_checked_on_both_branches(self):
        for expected,actual in ((1e-10,1.01e-10),(1e-8,1.00001e-8)):
            with self.subTest(expected=expected), self.assertRaisesRegex(ValueError,"mismatch"):
                compare_tail(actual,expected)


if __name__=="__main__":
    unittest.main()
