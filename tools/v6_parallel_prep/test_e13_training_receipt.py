import contextlib
import io
import json
import random
import sys
import unittest
from unittest.mock import patch

from e13_training_receipt import digest, example, main, train


class E13Test(unittest.TestCase):
    def test_exact_oracle_and_cpu(self):
        report = train(example())
        a, b = (report["receipts"][name] for name in ("fixture-a", "fixture-b"))
        self.assertEqual((a["model"]["base"], b["model"]["base"]), ("3/4", "1/4"))
        self.assertEqual((a["model"]["calibrated"], b["model"]["calibrated"]), ("5/8", "3/8"))
        self.assertEqual((a["holdout_brier"], b["holdout_brier"]), ("17/64", "25/64"))
        self.assertEqual(digest(a["model"]), a["model_sha256"])
        self.assertFalse(report["promotion"])

    def test_holdout_tamper_cannot_change_model(self):
        raw = example()
        baseline = train(raw)["receipts"]
        raw[4]["label"] = 1 - raw[4]["label"]
        after = train(raw)["receipts"]
        self.assertEqual(baseline["fixture-a"]["model_sha256"], after["fixture-a"]["model_sha256"])
        self.assertNotEqual(baseline["fixture-a"]["stages"]["holdout"], after["fixture-a"]["stages"]["holdout"])
        self.assertNotEqual(baseline["fixture-a"]["holdout_brier"], after["fixture-a"]["holdout_brier"])
        self.assertEqual(baseline["fixture-b"], after["fixture-b"])

    def test_calibration_tamper_cannot_change_fit(self):
        raw = example()
        baseline = train(raw)["receipts"]["fixture-a"]
        raw[2]["label"] = 1 - raw[2]["label"]
        after = train(raw)["receipts"]["fixture-a"]
        self.assertEqual(baseline["model"]["fit_artifact_sha256"], after["model"]["fit_artifact_sha256"])
        self.assertNotEqual(baseline["model_sha256"], after["model_sha256"])

    def test_shuffled_digest_is_stable(self):
        original = example()
        shuffled = original[:]
        random.Random(13).shuffle(shuffled)
        self.assertEqual(train(original), train(shuffled))

    def test_reject_ambiguous_time_and_split(self):
        for index, key, value in (
            (1, "label_available", "2026-01-03T00:00:00+00:00"),
            (3, "label_available", "2026-01-05T00:00:00+00:00"),
            (0, "cutoff", "2026-01-01T10:00:00"),
            (1, "match", "fixture-a-0"), (1, "label", True), (1, "stage", "random"),
        ):
            raw = example()
            raw[index][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                train(raw)

    def test_cli(self):
        out = io.StringIO()
        with patch.object(sys, "argv", ["e13_training_receipt", "--demo"]), contextlib.redirect_stdout(out):
            main()
        self.assertEqual(json.loads(out.getvalue()), train(example()))


if __name__ == "__main__":
    unittest.main()
