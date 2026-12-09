"""Synthetic end-to-end admission to durable forecast-only receipt."""
from datetime import timedelta
from hashlib import sha256
import json
import tempfile
import unittest

from e13_forecast_receipt import publish, reopen
from e13_forecast_scoring import LABELS_SCHEMA, MARKET, SCHEMA, score
from e13_history_model import train
from e13_observed_adapter import admit
from e13_sealed_forecast import forecast_only
from e13_training_receipt import digest, utc
from test_e13_history_model import fixture


class TestAdmissionToReceipt(unittest.TestCase):
    def test_pinned_slices_to_forecast_receipt_without_holdout_outcomes(self):
        manifest = {"schema": "e13-capture-manifest-v1", "source_namespace": "fixture",
                    "canonical_namespace": "synthetic", "fixtures": []}
        capture = {"schema": "e13-capture-slice-v1", "source_namespace": "fixture", "rows": []}
        for match in fixture():
            xi = {"fixture": match.key, "home": match.home, "away": match.away,
                  "competition": match.league, "season": "2026"}
            source = {field: "source-" + key for field, key in xi.items()}
            rows = capture["rows"]
            item = {"source": source, "canonical": xi, "kickoff": match.kickoff,
                    "cutoff": match.cutoff, "stage": match.stage, "context_ordinal": len(rows),
                    "final_ordinal": None}
            rows.append({"type": "context", "identity": source, "kickoff": match.kickoff,
                         "observed_at": (utc(match.cutoff) - timedelta(seconds=1)).isoformat()})
            if match.stage != "holdout":
                item["final_ordinal"] = len(rows)
                rows.append({"type": "final", "identity": source, "observed_at": match.available,
                             "status": "FINAL_REGULATION", "home_goals": match.hg,
                             "away_goals": match.ag})
            manifest["fixtures"].append(item)
        self.assertEqual(len(capture["rows"]), 215)
        source_files = [json.dumps(x, sort_keys=True).encode() for x in (manifest, capture)]
        pins = dict(zip(("manifest_sha256", "capture_sha256"),
                        [sha256(raw).hexdigest() for raw in source_files], strict=True))
        admitted = admit(*source_files, league="synthetic", **pins)
        # Synthetic custodian computes the label commitment before producing
        # any forecast receipt. The forecasting stages receive no outcomes.
        records = []
        for match in fixture():
            if match.stage == "holdout":
                records.append({"match": match.key, "kickoff": match.kickoff, "cutoff": match.cutoff,
                                "observed_at": match.available, "status": "FINAL_REGULATION",
                                "home_goals": match.hg, "away_goals": match.ag})
        payload = {"schema": LABELS_SCHEMA, "market": MARKET, "target_sha256": admitted.target_sha256,
                   "rows": sorted(records, key=lambda row: row["match"])}
        committed_labels_sha = digest(payload)
        split = {"expected_donor_sha256": admitted.donor_sha256,
                 "expected_target_sha256": admitted.target_sha256}
        result = forecast_only(admitted.donors, admitted.targets, league="synthetic", **split)
        self.assertEqual(len(result["forecasts"]), 25)
        self.assertEqual(result["forecast_sha256"],
                         "ca0007a58d83efb6e62532e36bb86c451992ff16396a25a4645eb0fd5d24aacd")
        # Independent expected value for this deterministic synthetic fixture.
        approved_model = "07b5d945536864295f262969ec420cd6f74981e894155a10abe595cc52757e51"
        with tempfile.TemporaryDirectory() as directory:
            receipt = publish(directory, result)
            reloaded = reopen(directory, expected_receipt_sha256=receipt, **split)
            packet = json.dumps({"schema": SCHEMA, "market": MARKET, "target_sha256": admitted.target_sha256,
                                 "forecast_receipt_sha256": receipt, "rows": records}).encode()
            aggregate = score(directory, targets=admitted.targets, expected_receipt_sha256=receipt,
                              expected_outcomes_sha256=sha256(packet).hexdigest(),
                              expected_model_sha256=approved_model,
                              expected_labels_sha256=committed_labels_sha,
                              read_outcomes=lambda cap: packet[:cap], **split)
        self.assertEqual(reloaded["forecast_sha256"], result["forecast_sha256"])
        self.assertFalse(reloaded["promotion"])
        legacy = train(fixture(), league="synthetic", lineage={
            "source_sha256": "a" * 64, "manifest_sha256": "b" * 64,
        })
        self.assertEqual(aggregate["count"], 25)
        self.assertEqual(aggregate["model_sha256"], approved_model)
        self.assertEqual(legacy["model_sha256"], approved_model)
        self.assertAlmostEqual(aggregate["brier"], legacy["holdout"]["scores"]["brier"], places=14)
        self.assertAlmostEqual(aggregate["log_loss"], legacy["holdout"]["scores"]["log_loss"], places=14)
        self.assertFalse(aggregate["promotion"])
