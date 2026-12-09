from dataclasses import fields, replace
import unittest
from unittest.mock import patch

import e13_sealed_forecast as sealed
from e13_history_model import train
from test_e13_history_model import fixture


class TestSealedForecast(unittest.TestCase):
    def setUp(self):
        rows = fixture()
        self.donors = [r for r in rows if r.stage != "holdout"]
        self.scored = [r for r in rows if r.stage == "holdout"]
        self.targets = [sealed.ForecastTarget(r.key, r.home, r.away, r.league, r.kickoff, r.cutoff)
                        for r in self.scored]
        self.baseline = train(rows, league="synthetic", lineage={
            "source_sha256": "a"*64, "manifest_sha256": "b"*64,
        })
        frozen = self.baseline["frozen_receipt"]
        self.pins = {"expected_donor_sha256": frozen["donor_sha256"],
                     "expected_target_sha256": frozen["target_sha256"]}

    def run_forecast(self, donors=None, targets=None):
        return sealed.forecast_only(self.donors if donors is None else donors,
                                    self.targets if targets is None else targets,
                                    league="synthetic", **self.pins)

    def test_outcome_free_and_legacy_forecast_hash_match(self):
        with patch.object(sealed, "_labelled", wraps=sealed._labelled) as labels:
            out = self.run_forecast()
            labels.assert_called_once()
            self.assertTrue(all(r.stage == "fit" for *_, r in labels.call_args.args[1]))
        self.assertEqual(len(out["forecasts"]), 25)
        self.assertEqual(out["forecast_sha256"], self.baseline["holdout"]["prediction_sha256"])
        self.assertEqual(out["model_sha256"], self.baseline["model_sha256"])
        self.assertFalse(out["promotion"])
        self.assertEqual({field.name for field in fields(sealed.ForecastTarget)},
                         {"key", "home", "away", "league", "kickoff", "cutoff"})
        self.assertEqual(out, self.run_forecast(self.donors[::-1], self.targets[::-1]))

    def test_scores_and_same_shape_substitutes_are_refused(self):
        with self.assertRaisesRegex(ValueError, "score-free"):
            self.run_forecast(targets=self.scored)
        with self.assertRaisesRegex(ValueError, "only fitting"):
            self.run_forecast(donors=self.donors + self.scored)
        with self.assertRaisesRegex(ValueError, "split pin mismatch"):
            self.run_forecast(targets=[replace(self.targets[0], key="other")] + self.targets[1:])
        with self.assertRaisesRegex(ValueError, "split pin mismatch"):
            self.run_forecast(donors=[replace(self.donors[0], hg=99)] + self.donors[1:])
        with self.assertRaisesRegex(ValueError, "external split pins"):
            sealed.forecast_only(self.donors, self.targets, league="synthetic",
                                 expected_donor_sha256="bad",
                                 expected_target_sha256=self.pins["expected_target_sha256"])

    def test_chronological_cutoff_provenance_and_collision_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "chronological split"):
            self.run_forecast(donors=self.donors[:-1] + [
                replace(self.donors[-1], available=self.targets[0].cutoff),
            ])
        with self.assertRaisesRegex(ValueError, "claimed availability"):
            self.run_forecast(donors=[replace(self.donors[0], availability="ESTIMATED_OFFLINE")]
                              + self.donors[1:])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.run_forecast(targets=[replace(self.targets[0], key=self.donors[0].key)]
                              + self.targets[1:])
        with self.assertRaisesRegex(ValueError, "competition"):
            self.run_forecast(targets=[replace(self.targets[0], league="another")] + self.targets[1:])

    def test_submicrosecond_target_and_donor_are_rejected_before_fitting(self):
        target = replace(self.targets[0], kickoff=self.targets[0].kickoff.replace("+00:00", ".000000001Z"))
        donor = replace(self.donors[0], available=self.donors[0].available.replace("+00:00", ".000000001Z"))
        for options in ({"targets": [target] + self.targets[1:]},
                        {"donors": [donor] + self.donors[1:]}):
            with self.subTest(field=next(iter(options))), patch.object(sealed, "_fit_partition") as fit:
                with self.assertRaisesRegex(ValueError, "at most six fractional digits"):
                    self.run_forecast(**options)
                fit.assert_not_called()
