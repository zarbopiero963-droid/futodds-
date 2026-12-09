from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
import json
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from e13_forecast_receipt import NAME, publish
import e13_forecast_scoring as scoring
from e13_history_model import frozen_fingerprints
from e13_sealed_forecast import ForecastTarget
from e13_training_receipt import digest, utc

CUTOFF = "2026-01-01T10:00:00+00:00"
ROWS = (("a", CUTOFF, "1/4"), ("b", CUTOFF, "1/2"))
KICKOFF = "2026-01-01T12:00:00Z"
TARGETS = tuple(ForecastTarget(key, f"home-{key}", f"away-{key}", "test", KICKOFF, CUTOFF)
                for key in ("a", "b"))


def target_pin(targets=TARGETS):
    return frozen_fingerprints([], [(utc(t.cutoff), utc(t.kickoff), t) for t in targets])["target_sha256"]



def forecast(rows=ROWS, excluded=0, targets=TARGETS):
    return {"scope": "CALLER_ATTESTED_FORECAST_ONLY", "promotion": False, "forecasts": rows,
            "model_sha256": "a" * 64, "forecast_sha256": digest(rows), "donor_sha256": "b" * 64,
            "target_sha256": target_pin(targets), "excluded_insufficient_history": excluded}


def outcome(key, home, away):
    return dict(match=key, cutoff=CUTOFF, kickoff=KICKOFF,
                observed_at="2026-01-01T14:00:00Z", status="FINAL_REGULATION",
                home_goals=home, away_goals=away)


def artifact(receipt_pin, rows=None, targets=TARGETS):
    rows = [outcome("a", 1, 0), outcome("b", 2, 1)] if rows is None else rows
    return dict(schema=scoring.SCHEMA, market=scoring.MARKET, target_sha256=target_pin(targets),
                forecast_receipt_sha256=receipt_pin, rows=rows)


def label_pin(rows, targets=TARGETS):
    # This fixture makes the precommit without a receipt SHA.
    return digest({"schema": "e13-regulation-labels-v1", "market": "REGULATION_OVER_2_5",
                   "target_sha256": target_pin(targets), "rows": sorted(rows, key=lambda r: r["match"])})


class ScoreReceiptTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.directory = folder.name
        self.labels = label_pin([outcome("a", 1, 0), outcome("b", 2, 1)])
        self.pin = publish(self.directory, forecast())
        self.packet = artifact(self.pin)

    def call(self, raw=None, **options):
        raw = json.dumps(self.packet).encode() if raw is None else raw
        defaults = dict(expected_receipt_sha256=self.pin, expected_donor_sha256="b" * 64,
                        expected_target_sha256=target_pin(), expected_model_sha256="a" * 64,
                        expected_outcomes_sha256=sha256(raw).hexdigest(),
                        expected_labels_sha256=self.labels, targets=TARGETS, read_outcomes=lambda limit: raw[:limit])
        return scoring.score(self.directory, **(defaults | options))

    def test_actual_disk_reopen_precedes_opening_outcomes(self):
        raw = json.dumps(self.packet).encode()
        with tempfile.TemporaryDirectory() as outcome_dir:
            path = Path(outcome_dir) / "outcomes.json"
            path.write_bytes(raw)
            visited = []
            real_reopen = scoring.reopen

            def check_receipt(*args, **kwargs):
                result = real_reopen(*args, **kwargs)
                visited.append("verified")
                return result

            def read_outcomes(limit):
                self.assertEqual(limit, scoring.MAX_OUTCOME_BYTES + 1)
                self.assertEqual(visited, ["verified"])
                visited.append("outcomes")
                with path.open("rb") as stream:
                    return stream.read(limit)

            with patch.object(scoring, "reopen", side_effect=check_receipt):
                out = self.call(raw, read_outcomes=read_outcomes)
        self.assertEqual(visited, ["verified", "outcomes"])
        self.assertEqual(out["count"], 2)
        self.assertAlmostEqual(out["brier"], (0.25**2 + 0.5**2) / 2)
        self.assertAlmostEqual(out["log_loss"], (-math.log(0.75) - math.log(0.5)) / 2)
        self.assertEqual(set(out), {"scope", "promotion", "market", "count", "brier",
                                   "log_loss", "model_sha256", "receipt_sha256", "outcomes_sha256", "labels_sha256"})
        self.assertEqual(out["model_sha256"], "a" * 64)
        self.assertEqual(out["labels_sha256"], self.labels)
        self.assertFalse(out["promotion"])

    def test_pins_tampering_empty_or_partial_receipt_fail_before_label_reader(self):
        def forbidden(*args):
            self.fail("outcome reader ran before receipt passed")

        for bad in (dict(expected_receipt_sha256="0" * 64), dict(expected_donor_sha256="0" * 64),
                    dict(expected_target_sha256="0" * 64), dict(expected_labels_sha256="not-a-sha")):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.call(read_outcomes=forbidden, **bad)
        path = Path(self.directory) / NAME
        path.write_bytes(path.read_bytes() + b"\n")
        with self.assertRaisesRegex(ValueError, "external receipt digest"):
            self.call(read_outcomes=forbidden)
        for rows in (ROWS, ()):
            with self.subTest(rows=rows), tempfile.TemporaryDirectory() as directory:
                pin = publish(directory, forecast(rows, excluded=1))
                with self.assertRaisesRegex(ValueError, "complete nonempty"):
                    scoring.score(directory, expected_receipt_sha256=pin, expected_donor_sha256="b" * 64,
                                  expected_target_sha256=target_pin(), expected_model_sha256="a" * 64,
                                  expected_outcomes_sha256="d" * 64,
                                  expected_labels_sha256=self.labels, targets=TARGETS,
                                  read_outcomes=forbidden)

    def test_new_valid_receipt_with_unapproved_model_does_not_open_outcomes(self):
        def forbidden(*args):
            self.fail("outcome reader ran before independent model approval")
        with tempfile.TemporaryDirectory() as directory:
            substituted = forecast() | {"model_sha256": "e" * 64}
            pin = publish(directory, substituted)
            raw = json.dumps(artifact(pin)).encode()
            with self.assertRaisesRegex(ValueError, "approved model digest mismatch"):
                scoring.score(directory, expected_receipt_sha256=pin, expected_donor_sha256="b" * 64,
                              expected_target_sha256=target_pin(), expected_model_sha256="a" * 64,
                              expected_outcomes_sha256=sha256(raw).hexdigest(),
                              expected_labels_sha256=self.labels, targets=TARGETS,
                              read_outcomes=forbidden)
        with self.assertRaisesRegex(ValueError, "externally supplied SHA-256"):
            self.call(expected_model_sha256="not-a-sha", read_outcomes=forbidden)

    def test_wrong_outcome_hash_scope_or_receipt_link(self):
        with self.assertRaisesRegex(ValueError, "outcome bytes"):
            self.call(expected_outcomes_sha256="0" * 64)
        for field in ("market", "target_sha256", "forecast_receipt_sha256"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "cohort"):
                raw = json.dumps(self.packet | {field: "different"}).encode()
                self.call(raw)

    def test_invalid_cohort_clocks_types_and_regulation(self):
        row = self.packet["rows"][0]
        for field, value in [("match", "b"), ("match", "other"), ("cutoff", "2026-01-01T09:00:00Z"),
                             ("kickoff", CUTOFF), ("kickoff", "2026-01-01T13:00:00Z"), ("observed_at", "2026-01-01T12:00:00Z"),
                             ("home_goals", True), ("away_goals", -1), ("status", "EXTRA_TIME")]:
            raw = deepcopy(self.packet)
            raw["rows"][0][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                self.call(json.dumps(raw).encode())
        self.assertEqual(row["match"], "a")
        with self.assertRaisesRegex(ValueError, "size differs"):
            self.call(json.dumps(artifact(self.pin, [row])).encode())
        with self.assertRaisesRegex(ValueError, "duplicate outcome field"):
            self.call(b'{"schema":"replaced",' + json.dumps(self.packet).encode()[1:])

    def test_probabilities_are_not_clipped_or_rounded_away_near_one(self):
        m = 10**40
        with tempfile.TemporaryDirectory() as directory:
            targets = TARGETS[:1]
            pin = publish(directory, forecast((("a", CUTOFF, f"{m - 1}/{m}"),), targets=targets))
            rows = [outcome("a", 2, 1)]
            raw = json.dumps(artifact(pin, rows, targets=targets)).encode()
            out = scoring.score(directory, expected_receipt_sha256=pin, expected_donor_sha256="b" * 64,
                                expected_target_sha256=target_pin(targets), expected_model_sha256="a" * 64,
                                expected_outcomes_sha256=sha256(raw).hexdigest(),
                                expected_labels_sha256=label_pin(rows, targets),
                                targets=targets, read_outcomes=lambda limit: raw)
            self.assertAlmostEqual(out["log_loss"] / 1e-40, 1.0, places=14)
            self.assertAlmostEqual(out["brier"] / 1e-80, 1.0, places=14)

    def test_changed_kickoff_in_targets_rejected_before_opening_outcomes(self):
        def forbidden(*args):
            self.fail("outcome reader ran before target pin passed")
        changed = (replace(TARGETS[0], kickoff="2026-01-01T13:00:00Z"), TARGETS[1])
        with self.assertRaisesRegex(ValueError, "target identities or kickoff"):
            self.call(targets=changed, read_outcomes=forbidden)

    def test_rehashed_wrapper_cannot_replace_the_precommitted_labels(self):
        changed = deepcopy(self.packet)
        changed["rows"][0]["home_goals"] = 4
        raw = json.dumps(changed).encode()
        with self.assertRaisesRegex(ValueError, "precommitted label payload"):
            self.call(raw, expected_outcomes_sha256=sha256(raw).hexdigest())
        reordered = self.packet | {"rows": list(reversed(self.packet["rows"]))}
        first, second = self.call(), self.call(json.dumps(reordered).encode())
        self.assertNotEqual(first["outcomes_sha256"], second["outcomes_sha256"])
        self.assertEqual(first["labels_sha256"], second["labels_sha256"])
        self.assertEqual(first["brier"], second["brier"])

    def test_submicrosecond_target_cannot_reuse_pin_or_open_outcomes(self):
        # The previous parser treated this as exactly the whole-second kickoff;
        # pin and receipt intentionally remain from the whole-second cohort.
        targets = (replace(TARGETS[0], kickoff="2026-01-01T12:00:00.000000999Z"), TARGETS[1])
        def forbidden(*args):
            self.fail("outcome reader ran for unsupported target precision")
        with self.assertRaisesRegex(ValueError, "at most six fractional digits"):
            self.call(targets=targets, read_outcomes=forbidden)

    def test_submicrosecond_outcome_rejected_even_with_matching_byte_and_label_pins(self):
        rows = deepcopy(self.packet["rows"])
        rows[0]["kickoff"] = "2026-01-01T12:00:00.000000001Z"
        raw = json.dumps(artifact(self.pin, rows)).encode()
        with self.assertRaisesRegex(ValueError, "at most six fractional digits"):
            self.call(raw, expected_labels_sha256=label_pin(rows))

    def test_six_digit_outcome_and_target_kickoffs_match_across_offsets(self):
        kickoff = "2026-01-01T12:00:00.123456Z"
        targets = (replace(TARGETS[0], kickoff=kickoff), TARGETS[1])
        rows = deepcopy(self.packet["rows"])
        rows[0]["kickoff"] = "2026-01-01T13:00:00.123456+01:00"
        with tempfile.TemporaryDirectory() as directory:
            pin = publish(directory, forecast(targets=targets))
            raw = json.dumps(artifact(pin, rows, targets)).encode()
            out = scoring.score(directory, expected_receipt_sha256=pin,
                                expected_donor_sha256="b" * 64,
                                expected_target_sha256=target_pin(targets),
                                expected_model_sha256="a" * 64,
                                expected_outcomes_sha256=sha256(raw).hexdigest(),
                                expected_labels_sha256=label_pin(rows, targets),
                                targets=targets, read_outcomes=lambda limit: raw[:limit])
        self.assertEqual(out["count"], 2)
        self.assertFalse(out["promotion"])
