from concurrent.futures import ThreadPoolExecutor
import math
import unittest

from e16_holdout_admission import AdmissionError, KEYS, demo, registration_digest
from e16_paired_freeze import _bytes, forecast_identity, freeze


def sample():
    comparison = demo()
    reg = comparison["registration"]
    pair = reg["cohort"][0]
    second = pair | {"match_ref": "SYNTHETIC-002", "kickoff_utc": "2025-01-04T15:00:00Z",
                     "cutoff_utc": "2025-01-04T14:59:00Z"}
    reg["cohort"].append(second)
    for role in ("candidate", "baseline"):
        comparison[role].append(comparison[role][0] | second | {"available_utc": second["cutoff_utc"]})
    labels = [r | {"outcome": outcome, "label_available_utc": r["kickoff_utc"].replace("T15:", "T18:")}
              for r, outcome in zip((pair, second), ("HOME", "AWAY"))]
    custody = {"scope": "SYNTHETIC_OFFLINE_ONLY", "status": "SEALED_NEVER_OPENED",
               "source_sha256": "f" * 64, "labels_sha256": registration_digest(labels),
               "registered_utc": "2025-01-01T21:59:00Z",
               "release_not_before_utc": "2025-01-05T00:00:00Z"}
    fits = {}
    probs = {}
    for role, k in (("candidate", "candidate_artifact_sha256"),
                    ("baseline", "baseline_method_sha256")):
        fits[role] = {"source_sha256": "d" * 64, "artifact_sha256": reg[k],
                      "fit_data_max_utc": reg["selection_complete_utc"],
                      "fit_complete_utc": reg["selection_complete_utc"]}
        probs[role] = [{key: value for key, value in r.items() if key in KEYS} |
                       {"probabilities": v, "committed_utc": r["cutoff_utc"]} for r, v in zip(
                           reg["cohort"],
                           (["1/2", "1/4", "1/4"], ["1/4", "1/4", "1/2"]) if role == "candidate"
                           else (["1/3", "1/3", "1/3"],) * 2)]
    receipt = {"comparison": comparison, "fit": fits, "probabilities": probs, "custody": custody,
               "predictions_sealed_utc": "2025-01-04T15:00:00Z"}
    release = {"labels": labels, "released_utc": "2025-01-05T00:00:00Z", "source_sha256": "f" * 64}
    return receipt, release


def independent_fixture_pins(r):
    # Synthetic stand-in for an independent immutable receipt store. Caller
    # supplies these digests separately from the benchmark packet.
    expected = {}
    for role, forecasts in r["probabilities"].items():
        by_identity = {forecast_identity(row): row for row in r["comparison"][role]}
        expected[role] = {}
        for row in forecasts:
            key = forecast_identity(row)
            expected[role][key] = registration_digest({"row": row, "role": role,
                  "declaration": by_identity[key], "fit": r["fit"][role]})
    return expected


def bind(r, *, override=None):
    pins = dict(expected_freeze_sha256=registration_digest(r),
                expected_registration_sha256=registration_digest(r["comparison"]["registration"]),
                expected_custody_sha256=registration_digest(r["custody"]),
                expected_forecast_commitments=independent_fixture_pins(r))
    return freeze(_bytes(r), **(pins | (override or {})))


class FreezeTests(unittest.TestCase):
    def test_matched_synthetic_scores_not_certification(self):
        r, release = sample()
        score_once = bind(r)
        # Caller mutation cannot rewrite the already-frozen receipt bytes.
        r["probabilities"]["candidate"][0]["probabilities"] = ["1/4", "1/4", "1/2"]
        result = score_once(_bytes(release))
        self.assertEqual(result["matched_pairs"], 2)
        self.assertAlmostEqual(result["metrics"]["candidate"]["brier"], 3/8)
        self.assertAlmostEqual(result["metrics"]["candidate"]["log_loss"], math.log(2))
        self.assertAlmostEqual(result["metrics"]["baseline"]["brier"], 2/3)
        self.assertAlmostEqual(result["metrics"]["baseline"]["log_loss"], math.log(3))
        self.assertFalse(result["oos_certified"])
        self.assertFalse(result["promotion_authorized"])

    def test_opened_inputs_and_reused_window_fail_even_with_matching_pins(self):
        r, _ = sample()
        r["custody"]["status"] = "ALREADY_OPENED"
        with self.assertRaisesRegex(AdmissionError, "opened"):
            bind(r)
        r, _ = sample()
        r["comparison"]["registration"]["holdout_start_utc"] = "2024-11-24T00:00:00Z"
        r["comparison"]["registration"].update(frozen_utc="2024-11-20T00:00:00Z",
                                                selection_complete_utc="2024-11-20T00:00:00Z")
        r["custody"]["registered_utc"] = "2024-11-19T00:00:00Z"
        for row in r["comparison"]["candidate"]:
            row["fit_data_max_utc"] = "2024-11-19T00:00:00Z"
        for fit in r["fit"].values():
            fit.update(fit_data_max_utc="2024-11-19T00:00:00Z", fit_complete_utc="2024-11-19T00:00:00Z")
        with self.assertRaisesRegex(AdmissionError, "Nov 01"):
            bind(r)

    def test_both_fits_and_data_sources_must_predate_freeze(self):
        for role in ("baseline", "candidate"):
            r, _ = sample()
            r["fit"][role]["fit_complete_utc"] = "2025-01-03T00:00:00Z"
            with self.assertRaisesRegex(AdmissionError, "before frozen selection"):
                bind(r)
        r, _ = sample()
        r["fit"]["baseline"]["source_sha256"] = r["custody"]["source_sha256"]
        with self.assertRaisesRegex(AdmissionError, "sealed label source"):
            bind(r)
        r, _ = sample()
        r["comparison"]["baseline"][0]["available_utc"] = "2025-01-03T15:00:00Z"
        with self.assertRaisesRegex(AdmissionError, "shared cutoff"):
            bind(r)
        r, _ = sample()
        r["predictions_sealed_utc"] = "2025-01-03T15:00:00Z"
        with self.assertRaisesRegex(AdmissionError, "after aggregate packet seal"):
            bind(r)

    def test_separate_expected_pins_detect_mutated_configuration(self):
        r, _ = sample()
        pin = registration_digest(r)
        r["probabilities"]["candidate"][0]["probabilities"] = ["1/4","1/2","1/4"]
        with self.assertRaisesRegex(AdmissionError, "freeze pin"):
            bind(r, override={"expected_freeze_sha256": pin})
        with self.assertRaisesRegex(AdmissionError, "custody pin"):
            bind(r, override={"expected_custody_sha256": "a" * 64})

    def test_each_commitment_precedes_cutoff_and_cannot_be_resealed(self):
        r, release = sample()
        first_label_clock = release["labels"][0]["label_available_utc"]
        self.assertLess(first_label_clock, r["predictions_sealed_utc"])
        self.assertEqual(bind(r)(_bytes(release))["matched_pairs"], 2)
        for when in ("2025-01-03T14:59:01Z", first_label_clock):
            r, _ = sample()
            r["probabilities"]["candidate"][0]["committed_utc"] = when
            with self.subTest(when=when), self.assertRaisesRegex(AdmissionError, "after shared cutoff"):
                bind(r)
        r, _ = sample()
        old = independent_fixture_pins(r)
        r["probabilities"]["baseline"][0]["probabilities"] = ["1/2", "1/4", "1/4"]
        with self.assertRaisesRegex(AdmissionError, "independent forecast commitment"):
            bind(r, override={"expected_forecast_commitments": old})

    def test_window_duration_means_elapsed_utc_not_calendar_year_difference(self):
        r, _ = sample()
        r["comparison"]["registration"]["holdout_end_utc"] = "2026-01-04T00:00:00Z"
        r["custody"]["release_not_before_utc"] = "2026-01-04T00:00:00Z"
        with self.assertRaisesRegex(AdmissionError, "366 UTC days"):
            bind(r)
        # 366 days is allowed by duration, but the prior-use embargo is independent.
        r["comparison"]["registration"]["holdout_end_utc"] = "2026-01-03T00:00:00Z"
        with self.assertRaisesRegex(AdmissionError, "Nov 01"):
            bind(r)

    def test_bad_release_consumed_and_cannot_reopen(self):
        r, release = sample()
        score = bind(r)
        premature = release | {"released_utc": "2025-01-04T23:59:59Z"}
        with self.assertRaisesRegex(AdmissionError, "premature"):
            score(_bytes(premature))
        with self.assertRaisesRegex(AdmissionError, "already used"):
            score(_bytes(release))
        bad_source = release | {"source_sha256": "e" * 64}
        with self.assertRaisesRegex(AdmissionError, "source mismatch"):
            bind(r)(_bytes(bad_source))

    def test_actual_label_release_digest_publication_and_support(self):
        for offset, field, value, error in (
                (0, "outcome", "DRAW", "digest mismatch"),
                (0, "label_available_utc", "2025-01-03T14:59:00Z", "unavailable"),
                (1, "outcome", "HOME", "at least two")):
            r, rel = sample()
            rel["labels"][offset][field] = value
            if error != "digest mismatch":
                r["custody"]["labels_sha256"] = registration_digest(rel["labels"])
            with self.subTest(field=field), self.assertRaisesRegex(AdmissionError, error):
                bind(r)(_bytes(rel))

    def test_one_release_under_two_concurrent_attempts(self):
        r, release = sample()
        score = bind(r)
        def run(_):
            try:
                return score(_bytes(release))["matched_pairs"]
            except AdmissionError:
                return 0
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sorted(pool.map(run, range(2))), [0, 2])

    def test_incomplete_or_improper_probabilities_do_not_freeze(self):
        r, _ = sample()
        r["probabilities"]["baseline"].pop()
        with self.assertRaisesRegex(AdmissionError, "incomplete prediction"):
            bind(r)
        r, _ = sample()
        r["probabilities"]["baseline"][0]["probabilities"] = ["1/4","1/4","1/4"]
        with self.assertRaisesRegex(AdmissionError, "sum exactly"):
            bind(r)


    def test_resealed_candidate_cannot_replace_independent_registration(self):
        r, _ = sample()
        old_registration = registration_digest(r["comparison"]["registration"])
        substitute = "a" * 64
        r["comparison"]["registration"]["candidate_artifact_sha256"] = substitute
        r["fit"]["candidate"]["artifact_sha256"] = substitute
        for row in r["comparison"]["candidate"]:
            row["artifact_sha256"] = substitute
        # The packet and candidate now agree internally, but not with the
        # original independent registration.
        with self.assertRaisesRegex(AdmissionError, "registration pin mismatch"):
            bind(r, override={"expected_registration_sha256": old_registration})

    def test_resealed_fit_source_cannot_replace_original_forecast_commitments(self):
        r, _ = sample()
        before = independent_fixture_pins(r)
        r["fit"]["baseline"]["source_sha256"] = "9" * 64
        with self.assertRaisesRegex(AdmissionError, "independent forecast commitment"):
            bind(r, override={"expected_forecast_commitments": before})


if __name__ == "__main__":
    unittest.main()
