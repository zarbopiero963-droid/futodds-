import hashlib
import json
import unittest

from e13_point_in_time import SCHEMA, preflight


class TestE13PointInTime(unittest.TestCase):
    def setUp(self):
        self.shared = dict(schema=SCHEMA, mode="observed",
                           source_namespace="test.feed:v1", canonical_namespace="test.canonical:v1")
        self.fixture = dict(source_id="source:1", fixture="event:1", home="team:1",
                            away="team:2", competition="league:1", season="season:1",
                            kickoff="2025-01-02T18:00:00Z", cutoff="2025-01-02T17:59:00Z")
        self.data = dict(self.shared, fixtures=[self.fixture])
        self.rows = [
            dict(capture_id="receipt:feature", fixture="event:1", field="form",
                 source_sha256="b"*64, source_ordinal=10, basis="authenticated_capture",
                 observed_at="2025-01-02T17:58:59Z"),
            dict(capture_id="receipt:result", fixture="event:1", field="final_result",
                 source_sha256="b"*64, source_ordinal=11, basis="authenticated_capture",
                 observed_at="2025-01-02T20:01:00Z"),
        ]

    def call(self, **kw):
        raw = json.dumps(self.data).encode()
        digest = hashlib.sha256(raw).hexdigest()
        evidence = json.dumps(dict(self.shared, dataset_sha256=digest, observations=self.rows)).encode()
        opts = dict(dataset_sha256=digest, receipt_sha256=hashlib.sha256(evidence).hexdigest(),
                    source_namespace="test.feed:v1", canonical_namespace="test.canonical:v1",
                    required_features=("form",))
        return preflight(raw, evidence, **(opts | kw))

    def test_hash_bound_structure_only(self):
        self.assertEqual(self.call().decision, "OBSERVED_STRUCTURE_VERIFIED")

    def test_bad_evidence_pin(self):
        with self.assertRaisesRegex(ValueError, "SHA mismatch"):
            self.call(receipt_sha256="a"*64)

    def test_equal_utc_cutoff_rejected(self):
        self.rows[0]["observed_at"] = "2025-01-02T18:59:00+01:00"
        with self.assertRaisesRegex(ValueError, "outside permitted"):
            self.call()

    def test_naive_timestamp_rejected(self):
        self.rows[1]["observed_at"] = "2025-01-02T20:00:00"
        with self.assertRaisesRegex(ValueError, "invalid timestamp"):
            self.call()

    def test_missing_result_rejected(self):
        self.rows.pop()
        with self.assertRaisesRegex(ValueError, "required observation missing"):
            self.call()

    def test_crosswalk_collision_rejected(self):
        self.data["fixtures"].append(dict(self.fixture, source_id="source:2"))
        with self.assertRaisesRegex(ValueError, "ambiguous fixture"):
            self.call()

    def test_swap_mode_and_namespace_rejected(self):
        with self.assertRaisesRegex(ValueError, "namespace mismatch"):
            self.call(canonical_namespace="unknown")
        self.rows[0]["basis"] = "explicit_proxy"
        with self.assertRaisesRegex(ValueError, "basis"):
            self.call()

    def test_replay_modes_never_observed(self):
        for mode, basis in [("estimated_replay", "explicit_proxy"), ("synthetic", "fixture")]:
            with self.subTest(mode=mode):
                self.shared["mode"] = self.data["mode"] = mode
                for row in self.rows:
                    row["basis"] = basis
                self.assertEqual(self.call(mode=mode).decision, "RESEARCH_ONLY")

    def test_reject_duplicate_capture(self):
        self.rows[1]["capture_id"] = self.rows[0]["capture_id"]
        with self.assertRaisesRegex(ValueError, "duplicate observation"):
            self.call()
