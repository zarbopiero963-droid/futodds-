"""Synthetic-only tests for the offline E18 adapter."""
import copy
import unittest

from e17_contract import SCHEMA
from e18_view import DashboardContractError, build_replay_card


def fixture():
    return {
        "source": "SYNTHETIC_FIXTURE",
        "observed_at_utc": "2025-01-02T00:00:00Z",
        "record": {
            "schema": SCHEMA,
            "match_id": "SYNTHETIC-EXAMPLE-001",
            "mode": "PRE_MATCH",
            "market": "1X2_FT",
            "kickoff_utc": "2025-01-01T14:00:00Z",
            "cutoff_utc": "2025-01-01T13:56:00Z",
            "as_of_utc": "2025-01-01T13:57:00Z",
            "latest_feature_available_utc": "2025-01-01T13:55:00Z",
            "dataset_sha256": "a" * 64,
            "model_sha256": "b" * 64,
            "engine_version": "0.1.0",
            "status": "TECHNICAL",
            "reason": None,
            "probabilities": {"away": 0.3, "home": 0.5, "draw": 0.2},
            "training": "NOT_TRAINED",
            "validation": "NOT_VALIDATED",
            "money": "NO_REAL_MONEY",
        },
    }


class DashboardViewTests(unittest.TestCase):
    def test_surface_and_redaction(self):
        card = build_replay_card(fixture())
        self.assertEqual(card["source"], "SYNTHETIC_FIXTURE")
        self.assertEqual(card["dataset_sha256"], "a" * 64)
        self.assertEqual(card["model_sha256"], "b" * 64)
        self.assertEqual(card["display_mode"], "PRE_MATCH_REPLAY")
        self.assertEqual(card["validation"], "NOT_VALIDATED")
        self.assertEqual(card["training"], "NOT_TRAINED")
        self.assertEqual(card["observed_at_utc"], "2025-01-02T00:00:00Z")
        self.assertEqual(card["forecast_as_of_utc"], "2025-01-01T13:57:00Z")
        self.assertNotIn("match_id", card)
        self.assertNotIn("SYNTHETIC-EXAMPLE-001", str(card))

    def test_deterministic_order_and_independent_result(self):
        payload = fixture()
        frozen = copy.deepcopy(payload)
        first = build_replay_card(payload)
        self.assertEqual(first, build_replay_card(payload))
        self.assertEqual(payload, frozen)
        self.assertEqual([o["key"] for o in first["outcomes"]], ["home", "draw", "away"])
        first["outcomes"][0]["probability"] = 1
        self.assertEqual(payload, frozen)

    def test_btts_order(self):
        payload = fixture()
        payload["record"].update(market="BTTS", probabilities={"no": 0.6, "yes": 0.4})
        self.assertEqual([o["key"] for o in build_replay_card(payload)["outcomes"]], ["yes", "no"])

    def test_missing_is_not_zero_probability(self):
        payload = fixture()
        payload["record"].update(
            status="MISSING", reason="MISSING_SOURCE", probabilities=None,
            dataset_sha256=None, latest_feature_available_utc=None,
        )
        card = build_replay_card(payload)
        self.assertEqual(card["availability"], "MISSING")
        self.assertEqual(card["missing_reason"], "MISSING_SOURCE")
        self.assertIsNone(card["outcomes"])
        self.assertIsNone(card["dataset_sha256"])
        self.assertIsNone(card["latest_feature_available_utc"])

    def test_private_unknown_fields_are_rejected_without_echo(self):
        for section in ("envelope", "record", "outcomes"):
            payload = fixture()
            target = (payload if section == "envelope" else payload["record"]
                      if section == "record" else payload["record"]["probabilities"])
            target["synthetic_secret_key"] = "synthetic-secret-value"
            with self.subTest(section=section):
                with self.assertRaises(DashboardContractError) as cm:
                    build_replay_card(payload)
                self.assertNotIn("synthetic-secret", str(cm.exception))
                self.assertNotIn("synthetic_secret_key", str(cm.exception))

    def test_observation_gate(self):
        for value in ("2025-01-01T13:56:59.999999Z", "2025-01-02", "2025-02-30T00:00:00Z"):
            payload = fixture()
            payload["observed_at_utc"] = value
            with self.subTest(value=value), self.assertRaises(DashboardContractError):
                build_replay_card(payload)
        payload = fixture()
        payload["observed_at_utc"] = "2025-01-01T13:57:00.0Z"
        self.assertEqual(build_replay_card(payload)["observed_at_utc"], "2025-01-01T13:57:00Z")

    def test_live_certified_and_untrusted_source_fail_closed(self):
        for key, value in (("mode", "LIVE"), ("validation", "CERTIFIED"),
                           ("source", "PRIVATE_DRIVE"), ("match_id", "not-a-fixture"), ("source", ["SYNTHETIC_FIXTURE"])):
            payload = fixture()
            target = payload if key == "source" else payload["record"]
            target[key] = value
            with self.subTest(key=key), self.assertRaises(DashboardContractError):
                build_replay_card(payload)

    def test_preserves_distinct_temporal_provenance(self):
        payload = fixture()
        payload["record"].update(
            kickoff_utc="2025-01-01T14:00:00.0Z",
            cutoff_utc="2025-01-01T13:56:00.000000Z",
            latest_feature_available_utc="2025-01-01T13:55:59.999999Z",
        )
        card = build_replay_card(payload)
        self.assertEqual(card["schema"], "futodds.e18.replay-card.draft2")
        self.assertEqual(card["kickoff_utc"], "2025-01-01T14:00:00Z")
        self.assertEqual(card["forecast_cutoff_utc"], "2025-01-01T13:56:00Z")
        self.assertEqual(card["latest_feature_available_utc"], "2025-01-01T13:55:59.999999Z")
        self.assertEqual(card["validation"], "NOT_VALIDATED")

    def test_rejects_feature_after_cutoff_even_before_forecast(self):
        payload = fixture()
        payload["record"]["latest_feature_available_utc"] = "2025-01-01T13:56:00.000001Z"
        with self.assertRaises(DashboardContractError):
            build_replay_card(payload)

    def test_invalid_provenance(self):
        payload = fixture()
        payload["record"]["model_sha256"] = "0" * 64
        with self.assertRaises(DashboardContractError):
            build_replay_card(payload)


if __name__ == "__main__":
    unittest.main()
