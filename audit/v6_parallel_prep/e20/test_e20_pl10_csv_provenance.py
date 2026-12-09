import unittest

import pyarrow as pa

from e20_pl10_csv_provenance import _derived, classify, convert

class ProvenanceTests(unittest.TestCase):
    def test_absence_blanks_and_zero_are_disjoint(self):
        parse = convert(pa.int64())
        self.assertEqual(classify("", False, None, parse), "source_column_absent_norm_null")
        self.assertEqual(classify("", True, None, parse), "source_empty_norm_null")
        self.assertEqual(classify("0", True, 0, parse), "semantic_equal")
        self.assertEqual(classify("0", True, None, parse), "source_nonempty_norm_null")

    def test_semantics_and_unknown_conversion_are_distinct(self):
        self.assertEqual(classify("1.020",True,1.02,convert(pa.float64())), "semantic_equal")
        self.assertEqual(classify("no",True,False,convert(pa.bool_())), "semantic_equal")
        self.assertEqual(classify(" field ",True,"field",str), "value_difference_or_undeclared_transform")
        self.assertEqual(classify("not documented",True,1,convert(pa.int64())), "nonempty_unparsed_unclassified")

    def test_documented_derived_checks_do_not_invent_data(self):
        self.assertEqual(_derived("ht_home_goals", {"ht_score":0}, ["0 - 2"], 0),
                         "declared_transform_equal")
        self.assertEqual(_derived("ht_away_goals", {"ht_score":0}, ["unknown"], None),
                         "declared_transform_expected_null")
        self.assertEqual(_derived("ht_away_goals", {"ht_score":0}, ["unknown"], 2),
                         "value_difference_or_undeclared_transform")
        self.assertEqual(_derived("is_tbc", {"home":0,"away":1}, ["Team A"," tbc "], True),
                         "declared_transform_equal")
