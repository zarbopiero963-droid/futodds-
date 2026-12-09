import unittest

import pyarrow as pa

from e20_pl10_coverage import scan_batches


class PL10CoverageTests(unittest.TestCase):
    def test_numeric_zero_null_nan_infinity_and_domain_are_specific(self):
        batch = pa.record_batch({"odds_ft_home": [None, float("nan"), 0., 1., float("inf"), 1.5],
                                 "home_goals": [0, -1, 0, 1, None, 2],
                                 "prob_away": [0., 100., 101., -1., 1., 2.],
                                 "text": ["", " ", None, "good", "other", "0"]})
        r = scan_batches([batch.slice(0, 3), batch.slice(3)], batch.schema)
        self.assertEqual(r, scan_batches([batch], batch.schema))
        self.assertEqual(r["field_totals"],
                         dict(null=3, nan=1, infinite=1, zero=4, blank_text=2, domain_anomaly=5))
        self.assertEqual(r["rows_by_category"],
                         dict(null=3, nan=1, infinite=1, zero=2, blank_text=2,
                              domain_anomaly=3, any_nonzero_category=5))
        self.assertEqual(r["origin"], "UNCLASSIFIED_ORIGINAL_NOT_COMPARED")
        self.assertEqual(r["original_lossless_comparison"], "NOT_RUN")
        self.assertNotIn("good", str(r))

    def test_untargeted_numeric_has_no_assumed_units(self):
        batch = pa.record_batch({"model_output": [-1., 0., 1234.]})
        r = scan_batches([batch], batch.schema)
        self.assertEqual(r["field_totals"]["zero"], 1)
        self.assertEqual(r["field_totals"]["domain_anomaly"], 0)
        self.assertEqual(r["rows_by_category"]["any_nonzero_category"], 0)

    def test_duplicate_schema_rejected(self):
        schema = pa.schema([("x", pa.int64()), ("x", pa.int64())])
        with self.assertRaises(ValueError):
            scan_batches([], schema)
