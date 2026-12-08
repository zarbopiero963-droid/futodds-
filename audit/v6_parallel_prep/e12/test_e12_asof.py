import hashlib
import json
import unittest

from e12_asof import JoinContractError, MAX_BYTES, MAX_ROWS, SCHEMA, join_as_of

ARG = dict(entity="SYNTHETIC-TEAM-1", feature="rating", cutoff_utc="2025-01-03T10:00:00Z",
           kickoff_utc="2025-01-03T11:00:00Z")


def row(value, *, event="2025-01-02T10:00:00Z", publication="2025-01-02T10:01:00Z",
        quality="VERIFIED", feature="rating"):
    return dict(entity=ARG["entity"], feature=feature, event_utc=event,
                available_utc=publication, quality=quality, value=value)


def materialize(rows):
    data = json.dumps({"schema": SCHEMA, "rows": rows}).encode("utf-8")
    return data, hashlib.sha256(data).hexdigest()


def joined(rows, **kwargs):
    return join_as_of(*materialize(rows), **(ARG | kwargs))


class TestAsOf(unittest.TestCase):
    def test_latest_eligible_event_and_then_revision(self):
        older_late = row(9, event="2025-01-01T10:00:00Z", publication=ARG["cutoff_utc"])
        revised = row(3, publication="2025-01-02T11:00:00Z")
        candidates = [row(1), older_late, revised, row(5, feature="other")]
        self.assertEqual(joined(candidates)["selection"]["value"], 3)
        self.assertEqual(joined(candidates[::-1])["selection"]["value"], 3)

    def test_equal_cutoff_inclusive_and_pre_match_exclusive(self):
        boundary = row(7, event=ARG["cutoff_utc"], publication=ARG["cutoff_utc"])
        self.assertEqual(joined([boundary])["selection"]["value"], 7)
        with self.assertRaises(JoinContractError):
            joined([], kickoff_utc=ARG["cutoff_utc"])

    def test_future_perturbation_against_hand_ranking(self):
        near = row(3, event="2025-01-03T09:00:00Z", publication="2025-01-03T09:59:59Z")
        late_revision = row(9, event=near["event_utc"], publication="2025-01-03T10:00:01Z")
        future_event = row(11, event="2025-01-03T11:01:00Z", publication="2025-01-03T11:02:00Z")
        expected = {"value": 3, "event_utc": near["event_utc"], "available_utc": near["available_utc"]}
        baseline = joined([row(1), near, late_revision, future_event])
        changed = joined([future_event | {"value": -999}, near, late_revision | {"value": 500}, row(1)])
        self.assertEqual(baseline["selection"], expected)
        self.assertEqual(changed["selection"], expected)
        self.assertNotEqual(baseline["manifest_sha256"], changed["manifest_sha256"])

    def test_inferred_and_unknown_do_not_create_feature(self):
        inputs = [row(99, quality="INFERRED"), row(10, quality="UNKNOWN", publication=None)]
        result = joined(inputs)
        self.assertEqual(result["asof_status"], "MISSING_VERIFIED_ASOF")
        self.assertIsNone(result["selection"])
        self.assertEqual(joined(inputs + [row(0)])["selection"]["value"], 0)

    def test_digest_covers_exact_bytes(self):
        data, digest = materialize([])
        self.assertEqual(join_as_of(data, digest, **ARG)["manifest_sha256"], digest)
        with self.assertRaisesRegex(JoinContractError, "digest mismatch"):
            join_as_of(data + b"\n", digest, **ARG)

    def test_ambiguous_revision_fails_closed_even_when_values_match(self):
        with self.assertRaisesRegex(JoinContractError, "ambiguous"):
            joined([row(2), row(2)])
        equivalent_fractional = row(3, publication="2025-01-02T10:01:00.0Z")
        with self.assertRaisesRegex(JoinContractError, "ambiguous"):
            joined([row(2), equivalent_fractional])

    def test_invalid_times_and_values(self):
        for bad in (row(1, publication="2025-01-01T10:00:00Z"),
                    row(2, quality="UNKNOWN"), row(3, publication=None),
                    row(4, event="2025-02-31T10:00:00Z"),
                    row(True), row(float("inf"))):
            with self.subTest(bad=bad), self.assertRaises(JoinContractError):
                joined([bad])

    def test_bounded_and_no_real_entity(self):
        with self.assertRaises(JoinContractError):
            joined([], entity="TEAM-1")
        with self.assertRaisesRegex(JoinContractError, "row limit"):
            joined([None] * (MAX_ROWS + 1))
        with self.assertRaisesRegex(JoinContractError, "byte limit"):
            join_as_of(b" " * (MAX_BYTES + 1), "a" * 64, **ARG)

    def test_duplicate_json_key_is_not_normalized_away(self):
        raw = b'{"schema":"futodds.e12.availability.draft1","rows":[],"rows":[]}'
        with self.assertRaisesRegex(JoinContractError, "duplicate JSON field"):
            join_as_of(raw, hashlib.sha256(raw).hexdigest(), **ARG)


if __name__ == "__main__":
    unittest.main()
