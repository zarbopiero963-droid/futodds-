import copy
import unittest

from e17_contract import RecordContractError, SCHEMA, validate_prematch_record


def fixture(**changes):
    return dict(dict(schema=SCHEMA, match_id="synthetic-1", mode="PRE_MATCH",
                     market="1X2_FT", kickoff_utc="2025-01-02T00:00:00Z",
                     cutoff_utc="2025-01-01T22:00:00Z",
                     as_of_utc="2025-01-01T23:00:00Z",
                     latest_feature_available_utc="2025-01-01T21:59:59.999999Z",
                     model_sha256="b" * 64, dataset_sha256="a" * 64,
                     engine_version="0.1.0", status="TECHNICAL",
                     reason=None, probabilities=dict(home=.5, draw=.25, away=.25),
                     training="NOT_TRAINED", validation="NOT_VALIDATED",
                     money="NO_REAL_MONEY"), **changes)


class ContractTests(unittest.TestCase):
    def assert_rejection(self, **fields):
        with self.assertRaises(RecordContractError):
            validate_prematch_record(fixture(**fields))

    def test_technical_fixture_is_not_mutated(self):
        record = fixture()
        frozen = copy.deepcopy(record)
        self.assertIsNone(validate_prematch_record(record))
        self.assertEqual(record, frozen)

    def test_btts_partition(self):
        validate_prematch_record(fixture(market="BTTS", probabilities={"yes": .55, "no": .45}))

    def test_missing_is_explicit(self):
        validate_prematch_record(fixture(status="MISSING", reason="MISSING_SOURCE",
            probabilities=None, dataset_sha256=None, model_sha256=None,
            latest_feature_available_utc=None))

    def test_missing_never_serves_probs(self):
        self.assert_rejection(status="MISSING", reason="MISSING_SOURCE")
        self.assert_rejection(status="MISSING", reason=None, probabilities=None)
        self.assert_rejection(probabilities=None)

    def test_reject_live_and_claims(self):
        for fields in ({"mode": "LIVE"}, {"validation": "VALIDATED"},
                       {"training": "TRAINED"}, {"in_play": False},
                       {"money": "LIVE"}, {"status": "VALIDATED"}):
            with self.subTest(fields=fields):
                self.assert_rejection(**fields)

    def test_reject_future_available_and_bad_cutoff(self):
        for fields in (
            {"latest_feature_available_utc": "2025-01-01T22:00:00.000001Z"},
            {"cutoff_utc": "2025-01-01T23:00:00.000001Z"},
            {"as_of_utc": "2025-01-02T00:00:00Z"},
            {"kickoff_utc": "2025-01-02T00:00:00"},
            {"kickoff_utc": "2025-02-29T00:00:00Z"},
            {"latest_feature_available_utc": None},
        ):
            with self.subTest(fields=fields):
                self.assert_rejection(**fields)

    def test_sha_mandatory_and_exact(self):
        for v in (None, "0" * 64, "a" * 63, "A" * 64, "g" * 64):
            with self.subTest(value=v):
                self.assert_rejection(dataset_sha256=v)
                self.assert_rejection(model_sha256=v)

    def test_bad_markets_and_partitions(self):
        self.assert_rejection(market="DOUBLE_CHANCE")
        for p in ({"away": .5, "home": .5}, {"home": True, "draw": 0, "away": 0},
                  {"home": float("nan"), "draw": 0, "away": 0},
                  {"home": float("inf"), "draw": 0, "away": 0},
                  {"home": 10**400, "draw": 0, "away": 0},
                  {"home": .55, "draw": .25, "away": .25},
                  {"home": -1e-12, "draw": .5, "away": .5}):
            with self.subTest(p=p):
                self.assert_rejection(probabilities=p)

    def test_fixture_record_and_version_required(self):
        for fields in ({"match_id": ""}, {"match_id": "white space"},
                       {"engine_version": "master"}, {"reason": "MISSING_MODEL"}):
            with self.subTest(fields=fields):
                self.assert_rejection(**fields)
