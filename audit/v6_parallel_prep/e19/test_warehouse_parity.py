"""Offline standalone synthetic fixtures; no real source payloads."""
from copy import deepcopy
from hashlib import sha256
import unittest

from warehouse_parity import ParityError, VERSION, canonical, compare


SYNTHETIC_DATE = "2026-01-15"


def fixture():
    keys = [
        {"namespace": "SYNTHETIC_FUTODDS_FIXTURE", "match_ref": "SYNTHETIC-01", "ordinal": 1, "captured_utc": f"{SYNTHETIC_DATE}T12:00:{second:02d}Z",
         "market": market, "selection": selection, "line": line, "side": side, "level": level}
        for second in (0, 5, 10)
        for market, selection, line, side, level in (("MATCH_ODDS", "HOME", None, "BACK", 1),
                                                     ("MATCH_ODDS", "HOME", None, "BACK", 2),
                                                     ("OVER_UNDER", "OVER", "2.5", "LAY", 1))
    ]
    rows = [dict(key, arrived_utc=f"{SYNTHETIC_DATE}T12:00:{int(key['captured_utc'][17:19])+2:02d}Z",
                 payload={"price": 2.0, "metadata": {"size": None, "path": ["first", "second"]}})
            for key in keys]
    common = {"schema": VERSION, "scope": "SYNTHETIC_OFFLINE_ONLY", "dataset_date": SYNTHETIC_DATE}
    manifest = dict(common, expected_levels=keys, max_delay_seconds=4,
                    dataset_sealed_utc=f"{SYNTHETIC_DATE}T12:00:15Z",
                    required_payload_paths=[
                        {"path": ["price"], "type": "number_or_null"},
                        {"path": ["metadata"], "type": "object"},
                        {"path": ["metadata", "size"], "type": "number_or_null"},
                        {"path": ["metadata", "path"], "type": "array"},
                    ])
    return (manifest, dict(common, channel="API_PROJECTED", rows=rows),
            dict(common, channel="EXISTING_WAREHOUSE_PROJECTED", rows=deepcopy(rows)))


def invoke(manifest, api, existing, *, pin=None):
    raw = canonical(manifest)
    return compare(canonical(api), canonical(existing), expected_manifest=raw,
                   expected_sha256=pin or sha256(raw).hexdigest())


class ParityTests(unittest.TestCase):
    def test_equal_hash_ignores_only_outer_order_and_arrival_within_budget(self):
        manifest, api, existing = fixture()
        existing["rows"].reverse()
        existing["rows"][-1]["arrived_utc"] = f"{SYNTHETIC_DATE}T12:00:04Z"
        outcome = invoke(manifest, api, existing)
        self.assertEqual(outcome["status"], "SYNTHETIC_PARITY")
        self.assertEqual(outcome["expected_levels"], 9)
        self.assertEqual(outcome["api_content_sha256"], outcome["warehouse_content_sha256"])
        self.assertFalse(outcome["authenticated_provider"])
        self.assertFalse(outcome["production_write"])

    def test_missing_nested_value_not_equal_to_explicit_null(self):
        manifest, api, existing = fixture()
        api["rows"][0]["payload"]["metadata"]["not_required"] = None
        out = invoke(manifest, api, existing)
        self.assertEqual((out["status"], out["missing_members"], out["type_mismatches"]), ("MISMATCH", 1, 0))

    def test_null_price_admitted_but_absent_price_refused(self):
        manifest, api, existing = fixture()
        api["rows"][0]["payload"]["price"] = existing["rows"][0]["payload"]["price"] = None
        self.assertEqual(invoke(manifest, api, existing)["status"], "SYNTHETIC_PARITY")
        del existing["rows"][0]["payload"]["price"]
        with self.assertRaisesRegex(ParityError, "missing required payload member"):
            invoke(manifest, api, existing)

    def test_int_vs_float_bool_vs_int_and_array_order_preserved(self):
        manifest, api, existing = fixture()
        api["rows"][0]["payload"]["metadata"]["flag"] = 1
        existing["rows"][0]["payload"]["metadata"]["flag"] = True
        existing["rows"][0]["payload"]["price"] = 2
        existing["rows"][0]["payload"]["metadata"]["path"].reverse()
        out = invoke(manifest, api, existing)
        self.assertEqual((out["status"], out["type_mismatches"], out["value_mismatches"]), ("MISMATCH", 2, 2))

    def test_three_selections_share_capture_side_and_level_without_collision(self):
        manifest, api, existing = fixture()
        scheduled = deepcopy(manifest["expected_levels"][0])
        base = deepcopy(api["rows"][0])
        for offset, selection in enumerate(("DRAW", "AWAY"), start=1):
            manifest["expected_levels"].append(dict(scheduled, selection=selection))
            next_row = dict(deepcopy(base), selection=selection)
            next_row["payload"]["price"] = float(offset + 2)
            api["rows"].append(next_row)
            existing["rows"].append(deepcopy(next_row))
        out = invoke(manifest, api, existing)
        self.assertEqual((out["status"], out["expected_levels"]), ("SYNTHETIC_PARITY", 11))
        for packet in (api, existing):
            packet["rows"] = packet["rows"][:-1]
        with self.assertRaisesRegex(ParityError, "missing/gapped"):
            invoke(manifest, api, existing)

    def test_line_independently_partitions_over_under_and_rejects_bad_types(self):
        manifest, api, existing = fixture()
        entry = dict(deepcopy(manifest["expected_levels"][2]), line="3.5")
        manifest["expected_levels"].append(entry)
        for packet in (api, existing):
            packet["rows"].append(dict(deepcopy(packet["rows"][2]), line="3.5"))
        self.assertEqual(invoke(manifest, api, existing)["expected_levels"], 10)
        for line in (None, 3.5, "03.5", "3.50"):
            api["rows"][-1]["line"] = line
            with self.subTest(line=line), self.assertRaisesRegex(ParityError, "canonical goal line"):
                invoke(manifest, api, existing)
        api["rows"][-1]["line"] = "3.5"
        api["rows"][0]["line"] = "0.0"
        with self.assertRaisesRegex(ParityError, "unlined"):
            invoke(manifest, api, existing)

    def test_required_object_or_leaf_mutually_absent_is_not_parity(self):
        for field in ("metadata", "size", "path"):
            manifest, api, existing = fixture()
            for packet in (api, existing):
                target = packet["rows"][0]["payload"]
                if field != "metadata":
                    target = target["metadata"]
                del target[field]
            with self.subTest(field=field), self.assertRaisesRegex(ParityError, "missing required"):
                invoke(manifest, api, existing)

    def test_independent_typed_schema_is_pinned_and_invalid_contracts_refused(self):
        manifest, api, existing = fixture()
        pin = sha256(canonical(manifest)).hexdigest()
        manifest["required_payload_paths"].pop()
        with self.assertRaisesRegex(ParityError, "manifest SHA"):
            invoke(manifest, api, existing, pin=pin)
        manifest["required_payload_paths"][1]["type"] = "null"
        with self.assertRaisesRegex(ParityError, "conflicting required"):
            invoke(manifest, api, existing)
        manifest, api, existing = fixture()
        api["rows"][0]["payload"]["metadata"]["size"] = True
        with self.assertRaisesRegex(ParityError, "incorrect type"):
            invoke(manifest, api, existing)

    def test_matched_but_gapped_both_sources_fail_independent_schedule(self):
        manifest, api, existing = fixture()
        # Missing the same capture from both sources never implies parity.
        for stream in (api, existing):
            stream["rows"] = stream["rows"][:3] + stream["rows"][6:]
        with self.assertRaisesRegex(ParityError, "missing/gapped"):
            invoke(manifest, api, existing)

    def test_same_count_wrong_level_duplicate_and_dates_refused(self):
        for action,msg in (("wrong-level","unexpected scheduled"), ("wrong-ordinal","unexpected scheduled"),
                           ("wrong-namespace","identity"), ("duplicate","duplicate price level"),
                           ("other-date","outside pinned")):
            with self.subTest(action=action):
                manifest, api, existing = fixture()
                if action == "wrong-level":
                    api["rows"][0]["level"] = 100
                elif action == "wrong-ordinal":
                    api["rows"][0]["ordinal"] = 2
                elif action == "wrong-namespace":
                    api["rows"][0]["namespace"] = "FOREIGN"
                elif action == "duplicate":
                    api["rows"][0] = deepcopy(api["rows"][1])
                else:
                    api["rows"][0]["captured_utc"] = "2026-01-16T12:00:00Z"
                with self.assertRaisesRegex(ParityError, msg):
                    invoke(manifest, api, existing)

    def test_late_early_and_global_seal_are_independent_gates(self):
        for index,sec in ((0,5),(3,4),(8,16)):
            manifest, api, existing = fixture()
            manifest["max_delay_seconds"] = 8 if index==8 else 4
            api["rows"][index]["arrived_utc"] = f"{SYNTHETIC_DATE}T12:00:{sec:02d}Z"
            with self.subTest(index=index),self.assertRaisesRegex(ParityError,"late, early"):
                invoke(manifest, api, existing)

    def test_untrusted_or_rehashed_wrong_manifest_does_not_override_original_pin(self):
        manifest, api, existing=fixture()
        pin=sha256(canonical(manifest)).hexdigest()
        manifest["expected_levels"].pop()
        api["rows"].pop()
        existing["rows"].pop()
        with self.assertRaisesRegex(ParityError, "manifest SHA"):
            invoke(manifest, api, existing, pin=pin)

    def test_noncanonical_repeated_keys_and_nonfinite_decode_rejected(self):
        manifest, api, existing=fixture()
        raw=canonical(manifest)
        pin=sha256(raw).hexdigest()
        for bad in (b'{"schema":"X","schema":"Y"}', b'{"a":NaN}', b'{"a":1e400}',
                    canonical(api)+b"\n"):
            with self.subTest(bad=bad[:20]),self.assertRaisesRegex(ParityError,"JSON evidence"):
                compare(bad,canonical(existing),expected_manifest=raw,expected_sha256=pin)

    def test_reject_unsafe_staged_scopes_and_unbounded_exact_integer(self):
        manifest, api, existing=fixture()
        api["scope"] = "REAL"
        with self.assertRaisesRegex(ParityError, "scope mismatch"):
            invoke(manifest, api, existing)
        api["scope"] = "SYNTHETIC_OFFLINE_ONLY"
        api["rows"][0]["payload"]["metadata"]["size"] = 2**53
        with self.assertRaisesRegex(ParityError, "integer outside"):
            invoke(manifest, api, existing)


if __name__ == "__main__":
    unittest.main()
