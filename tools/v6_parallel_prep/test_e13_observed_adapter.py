from copy import deepcopy
from hashlib import sha256
import json
import unittest

from e13_observed_adapter import admit


class TestCaptureAdmission(unittest.TestCase):
    def setUp(self):
        self.manifest = {"schema": "e13-capture-manifest-v1", "source_namespace": "feed",
                         "canonical_namespace": "canon", "fixtures": []}
        self.capture = {"schema": "e13-capture-slice-v1", "source_namespace": "feed", "rows": []}
        rows = self.capture["rows"]
        for i, stage in enumerate(("fit", "calibration", "holdout"), start=1):
            ident = dict(fixture=f"f{i}", home="h", away="a", competition="l", season="s")
            canon = dict(fixture=f"fixture-{i}", home="home", away="away",
                         competition="league", season="season")
            kickoff = f"2025-01-0{i}T12:00:00Z"
            cutoff = f"2025-01-0{i}T11:00:00Z"
            self.manifest["fixtures"].append(
                dict(source=ident, canonical=canon, kickoff=kickoff, cutoff=cutoff, stage=stage,
                     context_ordinal=len(rows), final_ordinal=None if i == 3 else len(rows) + 1))
            rows.append(dict(type="context", identity=deepcopy(ident), kickoff=kickoff,
                             observed_at=f"2025-01-0{i}T10:59:59Z"))
            if i != 3:
                rows.append(dict(type="final", identity=deepcopy(ident),
                                 observed_at=f"2025-01-0{i}T14:00:00Z",
                                 status="FINAL_REGULATION", home_goals=2, away_goals=1))

    def run_admission(self, *, manifest=None, captures=None, manifest_pin=None, capture_pin=None):
        manifest = json.dumps(self.manifest).encode() if manifest is None else manifest
        captures = json.dumps(self.capture).encode() if captures is None else captures
        return admit(manifest, captures, manifest_sha256=manifest_pin or sha256(manifest).hexdigest(),
                     capture_sha256=capture_pin or sha256(captures).hexdigest(), league="league")

    def test_derives_donor_scores_and_score_free_target(self):
        out = self.run_admission()
        self.assertEqual([(r.stage, r.key, r.hg, r.ag) for r in out.donors],
                         [("fit", "fixture-1", 2, 1), ("calibration", "fixture-2", 2, 1)])
        self.assertEqual(out.donors[0].available, "2025-01-01T14:00:00+00:00")
        self.assertEqual(out.targets[0].key, "fixture-3")
        self.assertFalse(hasattr(out.targets[0], "hg"))
        self.assertEqual(len(out.donor_sha256), 64)

    def test_manifest_and_capture_raw_pins_are_independent(self):
        for pins in ({"manifest_pin": "0"*64}, {"capture_pin": "0"*64}):
            with self.subTest(pins=pins), self.assertRaisesRegex(ValueError, "raw pin"):
                self.run_admission(**pins)

    def test_unreferenced_or_referenced_holdout_outcome_is_rejected(self):
        last = self.manifest["fixtures"][-1]
        self.capture["rows"].append(dict(type="final", identity=last["source"],
                                         observed_at="2025-01-03T14:00:00Z",
                                         status="FINAL_REGULATION", home_goals=1, away_goals=0))
        with self.assertRaisesRegex(ValueError, "unreferenced"):
            self.run_admission()
        last["final_ordinal"] = 5
        with self.assertRaisesRegex(ValueError, "holdout cannot"):
            self.run_admission()

    def test_context_time_or_donor_publication_boundary_is_rejected(self):
        for ordinal, time in ((4, "2025-01-03T11:00:00Z"), (1, "2025-01-01T12:00:00Z"),
                              (3, "2025-01-03T11:00:00Z")):
            with self.subTest(ordinal=ordinal):
                row = self.capture["rows"][ordinal]
                previous = row["observed_at"]
                row["observed_at"] = time
                with self.assertRaises(ValueError):
                    self.run_admission()
                row["observed_at"] = previous

    def test_context_or_result_cannot_be_reassociated(self):
        first, second = self.manifest["fixtures"][:2]
        for field in ("context_ordinal", "final_ordinal"):
            with self.subTest(field=field):
                first[field], second[field] = second[field], first[field]
                with self.assertRaisesRegex(ValueError, "identity mismatch"):
                    self.run_admission()
                first[field], second[field] = second[field], first[field]

    def test_duplicate_keys_or_inconsistent_team_crosswalk_are_rejected(self):
        raw = json.dumps(self.manifest).encode()
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            self.run_admission(manifest=b'{"schema":"earlier",' + raw[1:])
        self.manifest["fixtures"][-1]["canonical"]["home"] = "different-team"
        with self.assertRaisesRegex(ValueError, "inconsistent"):
            self.run_admission()

    def test_boolean_goal_and_extra_metadata_are_rejected(self):
        self.capture["rows"][1]["home_goals"] = True
        with self.assertRaisesRegex(ValueError, "regulation donor result"):
            self.run_admission()
        self.capture["rows"][1]["home_goals"] = 2
        self.capture["rows"][-1]["score"] = 3
        with self.assertRaisesRegex(ValueError, "record shape"):
            self.run_admission()

    def test_submicrosecond_kickoffs_cannot_alias_even_with_matching_raw_pins(self):
        self.manifest["fixtures"][0]["kickoff"] = "2025-01-01T12:00:00.123456100Z"
        self.capture["rows"][0]["kickoff"] = "2025-01-01T12:00:00.123456999Z"
        with self.assertRaisesRegex(ValueError, "at most six fractional digits"):
            self.run_admission()

    def test_equal_microsecond_kickoff_across_utc_offsets_is_accepted(self):
        self.manifest["fixtures"][0]["kickoff"] = "2025-01-01T12:00:00.123456Z"
        self.capture["rows"][0]["kickoff"] = "2025-01-01T13:00:00.123456+01:00"
        out = self.run_admission()
        self.assertEqual(out.donors[0].kickoff, "2025-01-01T12:00:00.123456+00:00")
