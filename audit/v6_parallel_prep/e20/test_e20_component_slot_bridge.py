"""Synthetic contract tests for E20 pointer application only."""
from copy import deepcopy
from hashlib import sha256
import json
import unittest

from e20_component_slot_bridge import (BridgeError, DIRECT, PACKET, PREDICT, SCHEMA,
                                        PROJECTION_SOURCE_KEYS, SLOTS, TEST, reconcile)


class ComponentSlots(unittest.TestCase):
    def setUp(self):
        template = {**{k: "NOT_RECORDED" for k in DIRECT},
                    "test_evidence": {k: "NOT_RECORDED" for k in TEST},
                    "predictive_evidence": {k: "UNKNOWN" for k in PREDICT}}
        self.proj = {"schema": SCHEMA, "catalog_rows": 511,
                     "rows": [dict(deepcopy(template), id=str(i)) for i in range(1, 512)]}
        self.proj["rows"][0]["test_evidence"]["software_hard"] = "NOT_APPLICABLE"
        self.entries = []
        self.commit, self.tree = "a" * 40, "b" * 40

    def go(self, *, packet_mutator=lambda p: None, bogus_pin=False, sources=None):
        a = json.dumps(self.proj).encode()
        digest = sha256(a).hexdigest()
        packet = {"schema": PACKET, "candidate_commit": self.commit, "candidate_tree": self.tree,
                  "projection_sha256": digest, "entries": self.entries}
        packet_mutator(packet)
        b = json.dumps(packet).encode()
        return reconcile(a, b, expected_commit=self.commit, expected_tree=self.tree,
                         expected_projection_sha256="1" * 64 if bogus_pin else digest,
                         expected_packet_sha256=sha256(b).hexdigest(), expected_projection_sources=sources)

    def row(self, status="NOT_RECORDED", slot="implementation", ident="1"):
        return {"id": ident, "slot": slot, "projected_status": status, "evidence_sha256": "c" * 64}

    def test_missing_and_inapplicable_distinct(self):
        out = self.go()
        self.assertEqual(len(out["rows"]), 511)
        self.assertEqual(out["counts"], {"MISSING": 511 * len(SLOTS) - 1, "DRIFT": 0, "POINTER_ONLY": 0,
                                         "PROJECTION_NOT_APPLICABLE": 1})
        self.assertFalse(out["release_authorized"])

    def test_pin_matches_but_not_certification(self):
        self.entries.append(self.row())
        result = self.go()
        self.assertEqual(result["counts"]["POINTER_ONLY"], 1)
        self.assertEqual(result["candidate_review"], "OPEN_NOT_INDEPENDENTLY_ATTESTED")
        self.assertFalse(result["release_authorized"])
        self.assertRegex(result["packet_sha256"], r"^[0-9a-f]{64}$")
        self.assertEqual(result["input_binding"], "CALLER_PINS_MATCHED_NOT_SOURCE_AUTHENTICATION")
        self.assertEqual(result["projection_source_binding"], "CALLER_SOURCE_PINS_NOT_SUPPLIED")

    def test_external_source_metadata_pins(self):
        source = {key: {"commit": "d" * 40, "path": key, "git_blob_sha1": "e" * 40}
                  for key in PROJECTION_SOURCE_KEYS}
        self.proj["sources"] = deepcopy(source)
        self.assertEqual(self.go(sources=source)["projection_source_binding"],
                         "CALLER_SOURCE_PINS_MATCHED_METADATA_ONLY")
        self.proj["sources"]["stages"]["git_blob_sha1"] = "f" * 40
        with self.assertRaisesRegex(BridgeError, "source metadata drift"):
            self.go(sources=source)
        with self.assertRaisesRegex(BridgeError, "expected projection source pins"):
            self.go(sources={"stages": source["stages"]})

    def test_status_drift_and_synthetic_applies_to_na(self):
        self.entries.extend([self.row(status="TEST_RECORDED"), self.row(slot="software_hard")])
        self.assertEqual(self.go()["counts"]["DRIFT"], 2)

    def test_duplicate_or_orphan_is_invalid(self):
        for entries in [[self.row(), self.row()], [self.row(ident="I00")],
                        [self.row(slot="unknown_slot")]]:
            with self.subTest(entries=entries), self.assertRaises(BridgeError):
                self.entries = entries
                self.go()

    def test_candidate_exact_sha_drift(self):
        for field in ("candidate_commit", "candidate_tree", "projection_sha256"):
            with self.subTest(field=field), self.assertRaises(BridgeError):
                self.go(packet_mutator=lambda p: p.update({field: "f" * len(p[field])}))

    def test_digest_mutation(self):
        with self.assertRaises(BridgeError):
            self.go(bogus_pin=True)

    def test_subset_and_duplicate_ids_rejected(self):
        self.proj["selector"] = "qr-sp"
        with self.assertRaises(BridgeError):
            self.go()
        del self.proj["selector"]
        self.proj["rows"][-1]["id"] = "1"
        with self.assertRaises(BridgeError):
            self.go()

    def test_duplicate_json_keys(self):
        raw = b'{"a":1,"a":2}'
        with self.assertRaises(BridgeError):
            reconcile(raw, raw, expected_commit=self.commit, expected_tree=self.tree,
                      expected_projection_sha256=sha256(raw).hexdigest(),
                      expected_packet_sha256=sha256(raw).hexdigest())

    def test_no_unknown_evidence_state_disclosure(self):
        self.entries.append(self.row(status="unsafe proof detail"))
        result = self.go()
        self.assertEqual(result["counts"]["DRIFT"], 1)
        self.assertNotIn("unsafe proof detail", repr(result))
