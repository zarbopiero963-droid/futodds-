import contextlib
import io
import json
import sys
import unittest
from unittest.mock import patch

from paired_calibration_receipt import compare, demo_fixture, main


class PairTests(unittest.TestCase):
    def setUp(self):
        self.f, self.a, self.b = demo_fixture()

    def alter(self, row, ix, value):
        record = list(self.b[row])
        record[ix] = value
        self.b[row] = tuple(record)

    def test_exact_bins_and_empty(self):
        report = compare(self.f, self.a, self.b)
        self.assertFalse(report["promotion"])
        group = report["strata"][0]
        self.assertEqual(group["baseline"][0],
                         {"n": 0, "mean_p": None, "event_rate": None, "absolute_gap": None})
        self.assertEqual(group["baseline"][1]["absolute_gap"], "1/4")
        self.assertEqual(group["baseline"][2]["absolute_gap"], "1/2")
        self.assertEqual(group["candidate"][3]["absolute_gap"], "1/4")
        self.assertEqual(report["strata"][1]["baseline"][3]["mean_p"], "1")

    def test_reorder_and_timezone_equivalence(self):
        original = compare(self.f, self.a, self.b)
        self.alter(0, 4, "2026-01-03T19:00:00-05:00")
        self.assertEqual(original, compare(self.f, self.a[::-1], self.b[::-1]))

    def test_nanosecond_cutoff_identity_and_timezone_equivalence(self):
        row = self.a[0]
        self.a[0] = (*row[:4], "2026-01-04T00:00:00.123456001Z", *row[5:])
        self.alter(0, 4, "2026-01-03T19:00:00.123456001-05:00")
        receipt = compare(self.f, self.a, self.b)
        self.alter(0, 4, "2026-01-04T00:00:00.123456002Z")
        with self.assertRaisesRegex(ValueError, "paired cohort"):
            compare(self.f, self.a, self.b)
        self.a[0] = (*row[:4], "2026-01-04T00:00:00.123456002Z", *row[5:])
        changed = compare(self.f, self.a, self.b)
        self.assertNotEqual(changed["cohort_sha256"], receipt["cohort_sha256"])
        self.assertNotEqual(changed["frozen_forecast_sha256"],
                            receipt["frozen_forecast_sha256"])

    def test_nanosecond_fold_half_open_boundaries(self):
        day = "2026-01-04T00:00:00."
        at = lambda tick: f"{day}{tick:09d}Z"
        folds = [(*self.f[0][:2], at(1), at(2), at(4))]
        original = self.a[0]
        def record(tick):
            return [(*original[:4], at(tick), *original[5:])]
        for tick in (2, 3):
            with self.subTest(tick=tick):
                compare(folds, record(tick), record(tick))
        for tick in (1, 4):
            with self.subTest(tick=tick), self.assertRaisesRegex(ValueError, "outside"):
                compare(folds, record(tick), record(tick))

    def test_reject_finer_than_nanosecond_timestamp(self):
        self.alter(0, 4, "2026-01-04T00:00:00.0000000001Z")
        with self.assertRaisesRegex(ValueError, "nine fractional digits"):
            compare(self.f, self.a, self.b)

    def test_reject_cohort_drift(self):
        for ix, value in ((1, "extra-league"), (2, "other-market"), (3, "different-match"), (6, 1),
                          (4, "2026-01-04T00:00:01Z")):
            with self.subTest(ix=ix, value=value), self.assertRaisesRegex(ValueError, "paired cohort"):
                self.f, self.a, self.b = demo_fixture()
                self.alter(0, ix, value)
                compare(self.f, self.a, self.b)

    def test_reject_cutoff_and_fold(self):
        self.alter(0, 4, "2026-01-05T00:00:00Z")
        with self.assertRaisesRegex(ValueError, "outside"):
            compare(self.f, self.a, self.b)
        first = list(self.f[0])
        first[2] = first[3]
        with self.assertRaisesRegex(ValueError, "windows"):
            compare([first, self.f[1]], self.a, self.a)
        with self.assertRaisesRegex(ValueError, "empty forecast fold"):
            compare(self.f, self.a[:2], self.a[:2])

    def test_frozen_forecast_pin_survives_label_change_only(self):
        first = compare(self.f, self.a, self.b)
        flip = lambda records: [(*r[:6], 1 - r[6]) for r in records]
        pin = first["frozen_forecast_sha256"]
        perturbed = compare(self.f, flip(self.a), flip(self.b), expected_frozen_forecast_sha256=pin)
        self.assertEqual(first["frozen_forecast_pin"], "NOT_SUPPLIED")
        self.assertEqual(perturbed["frozen_forecast_pin"], "MATCHED")
        self.assertEqual(pin, perturbed["frozen_forecast_sha256"])
        self.assertNotEqual(first["scoring_labels_sha256"], perturbed["scoring_labels_sha256"])
        self.assertNotEqual(first["prediction_sha256"], perturbed["prediction_sha256"])
        self.assertNotEqual(first["strata"], perturbed["strata"])

    def test_frozen_forecast_pin_rejects_probability_and_protocol_changes(self):
        pin = compare(self.f, self.a, self.b)["frozen_forecast_sha256"]
        amended = list(self.f[0])
        amended[0] = "2025-12-31T23:59:59Z"
        cases = [
            ([amended, self.f[1]], self.a, self.b),
            (self.f, [(*self.a[0][:5], "1/8", self.a[0][-1]), *self.a[1:]], self.b),
        ]
        for folds, baseline, candidate in cases:
            with self.assertRaisesRegex(ValueError, "frozen forecast digest mismatch"):
                compare(folds, baseline, candidate, expected_frozen_forecast_sha256=pin)
        with self.assertRaisesRegex(ValueError, "invalid expected frozen forecast digest"):
            compare(self.f, self.a, self.b, expected_frozen_forecast_sha256="not-a-digest")

    def test_cli(self):
        out = io.StringIO()
        with patch.object(sys, "argv", ["paired_calibration_receipt", "--demo"]), contextlib.redirect_stdout(out):
            main()
        self.assertEqual(json.loads(out.getvalue()), compare(self.f, self.a, self.b))


if __name__ == "__main__":
    unittest.main()
