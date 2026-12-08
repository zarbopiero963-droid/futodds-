"""Offline contract tests for the pinned, public-safe status projection."""
import csv
import importlib.util
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch

_SCRIPT = Path(__file__).parents[2] / "scripts" / "v6_public_status_projection.py"
_spec = importlib.util.spec_from_file_location("public_v6_projection", _SCRIPT)
p = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p)


class PublicStatusProjection(unittest.TestCase):
    def setUp(self):
        self.ids = [str(x) for x in range(1, 508)] + ["I82", "I83", "QR06", "SP02"]
        self.rows = [{**{k: "" for k in p.FIELDS}, "slot_id": i, "scope": "PRE_ONLY",
                      "roadmap_implementation": "RM-PR-20", "roadmap_validation": "RM-PR-39",
                      "operational": "NOT_ATTESTED_PREMATCH_OPERATION", "code": "YES",
                      "software_unit": "YES", "software_hard": "NO",
                      "software_integration": "NOT_APPLICABLE", "real_data_exercised": "NO",
                      "math_evidence": "YES_INDEPENDENT", "predictive_oos_certified": "NO",
                      "unresolved_reason": "SENTINEL_NEVER_EMIT"}
                     for i in self.ids]
        self.plans = [{"id": i, "remaining_phases": ["E08"]} for i in self.ids]
        for row, rule in zip(self.rows, self.plans, strict=True):
            if row["slot_id"] in p.QUARANTINE_IDS:
                row["scope"] = "LIVE_DEFERRED_HISTORICAL_ONLY"
                row["operational"] = "DEFERRED_LIVE"
                rule["scope_discrepancy"] = "SENTINEL_NEVER_EMIT"
        self.oracles = b'@check("QR06")\n@check("SP02")\n'

    def inputs(self):
        out = io.StringIO(newline="")
        w = csv.DictWriter(out, fieldnames=sorted(p.FIELDS | {"unresolved_reason"}))
        w.writeheader()
        w.writerows(self.rows)
        return {
            "stages": out.getvalue().encode(),
            "crosswalk": json.dumps({"schema": "futodds-v6-execution-dependency-crosswalk-v1",
                                     "audit_main": p.MAIN, "counts": {"unique_ids": 511},
                                     "components": self.plans}).encode(),
            "formula_registry": json.dumps({"schema": "futodds-v6-independent-formula-registry-v1",
                                           "entries": [{"id": "1"}]}).encode(),
            "lab_oracles": self.oracles,
        }

    def build(self, mutate=None):
        inputs = self.inputs()
        pins = {k: (commit, path, p.git_blob(inputs[k]))
                for k, (commit, path, _) in p.SOURCES.items()}
        if mutate is not None:
            inputs["stages"] += mutate
        with patch.object(p, "SOURCES", pins):
            return p.build(**inputs)

    def test_selectors_counts_and_no_promotion(self):
        full = self.build()
        self.assertEqual(full["catalog_rows"], 511)
        self.assertEqual(full, self.build())
        self.assertNotIn("SENTINEL_NEVER_EMIT", json.dumps(full))
        lab = p.select(full, "qr-sp")
        self.assertEqual([x["id"] for x in lab["rows"]], ["QR06", "SP02"])
        qr = lab["rows"][0]
        self.assertEqual(qr["math_links"][0]["meaning"], "SYNTHETIC_REFERENCE_ONLY")
        self.assertEqual(qr["implementation"], "IMPLEMENTED_RECORDED")
        self.assertEqual(qr["test_evidence"]["software_hard"], "NOT_RECORDED")
        self.assertEqual(qr["test_evidence"]["software_integration"], "NOT_APPLICABLE")
        self.assertEqual(qr["predictive_evidence"]["predictive_training"], "UNKNOWN")
        self.assertEqual(qr["predictive_evidence"]["oos_certification_source_status"], "NOT_ATTESTED")
        self.assertEqual(qr["full_scientific_certification"], "NOT_ATTESTED_BY_THIS_PROJECTION")
        self.assertEqual(qr["git_integration"], "UNKNOWN_PER_ID_NOT_ESTABLISHED_BY_SOURCES")
        held = p.select(full, "quarantine")
        self.assertEqual([r["id"] for r in held["rows"]], ["I82", "I83"])
        self.assertTrue(all(r["invocation"] == "QUARANTINED_BOTH_PENDING_SCOPE_AND_PIT"
                            and r["declared_data_scope"] == "LIVE_DEFERRED_HISTORICAL_ONLY" for r in held["rows"]))

    def test_wrong_blob_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "pinned Git blob"):
            self.build(mutate=b"\n")

    def test_duplicate_and_misaligned_sources_fail_closed(self):
        self.rows[1]["slot_id"] = "1"
        with self.assertRaisesRegex(ValueError, "duplicate ID"):
            self.build()
        self.rows[1]["slot_id"] = "2"
        self.plans[1]["id"] = "999"
        with self.assertRaisesRegex(ValueError, "reconcile"):
            self.build()

    def test_missing_quarantine_evidence_fails_closed(self):
        next(x for x in self.plans if x["id"] == "I83").pop("scope_discrepancy")
        with self.assertRaisesRegex(ValueError, "quarantine"):
            self.build()

    def test_unknown_status_not_silently_mapped(self):
        self.rows[0]["predictive_oos_certified"] = "YES"
        with self.assertRaisesRegex(ValueError, "unrecognized pinned status"):
            self.build()

    def test_registry_link_not_certification_and_orphan_fails(self):
        self.assertEqual(self.build()["rows"][0]["math_links"][0]["meaning"], "REFERENCE_ONLY")
        self.oracles += b'@check("SD99")\n'
        with self.assertRaisesRegex(ValueError, "reconcile"):
            self.build()


if __name__ == "__main__":
    unittest.main()
