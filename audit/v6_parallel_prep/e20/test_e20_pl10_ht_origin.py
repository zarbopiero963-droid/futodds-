import unittest

from e20_pl10_ht_origin import HYPHEN, category, independent_pair


class HTOriginTests(unittest.TestCase):
    def test_strict_shape_accepts_legitimate_zero(self):
        for raw,expected in [("0-0",(0,0)),("  12 - 3 ",(12,3)),("٠-٢",(0,2))]:
            self.assertEqual(independent_pair(raw),expected)
            self.assertTrue(HYPHEN.fullmatch(raw))
            self.assertEqual(category(raw),"ORIGINAL_CANONICAL_PARSEABLE")

    def test_missing_and_malformed_are_not_neglectfully_filled(self):
        for raw,kind in [("","ORIGINAL_EMPTY"),(" ","ORIGINAL_WHITESPACE_ONLY"),
                         (" - ","ORIGINAL_DASH_SENTINEL"),("0-","ORIGINAL_SINGLE_TOKEN_OR_SIGN"),
                         ("-2","ORIGINAL_SINGLE_TOKEN_OR_SIGN"),("-2--1","ORIGINAL_MULTIPLE_DASHES"),
                         ("2 - 1 - 4","ORIGINAL_MULTIPLE_DASHES"),
                         ("2 x 1","ORIGINAL_ALTERNATE_SEPARATOR_CANDIDATE"),
                         ("²-1","ORIGINAL_OTHER_MALFORMED")]:
            self.assertIsNone(independent_pair(raw))
            self.assertFalse(HYPHEN.fullmatch(raw))
            self.assertEqual(category(raw),kind)
