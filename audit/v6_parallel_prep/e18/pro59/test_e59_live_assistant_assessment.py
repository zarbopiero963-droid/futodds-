import hashlib
import unittest

from e59_live_assistant_assessment import ApprovedQualification, _bytes, assess, load_projection


def digest(b):return hashlib.sha256(b).hexdigest()


def frame(i,t,stats=None,levels=None):
    return {"ordinal":i,"elapsed_us":t,"capture_as_archived":"UNATTESTED",
            "source_timer_raw":999,"observed_score_periods":[{"source_period":"1","home":0,"away":0}],
            "observed_stats":stats or [],"levels":levels or []}


def tape(rows,clock="SOURCE_LOCAL_UNATTESTED"):
    raw=_bytes({"schema":"e59.private-archived-frames.v1","clock_status":clock,"interpolation":False,
                "source_sha256":"a"*64,"snapshot_sha256":"b"*64,"odds_sha256":"c"*64,"frames":rows})
    return load_projection(raw,digest(raw))


class AssistantAssessmentTests(unittest.TestCase):
    def test_future_changes_do_not_change_any_prefix_output(self):
        rows=[frame(0,0),frame(1,70_000_000),frame(2,150_000_000)]
        at=70_000_000
        expected=assess(tape(rows),at)
        altered=dict(rows[2],observed_score_periods=[{"source_period":"2","home":5,"away":3}])
        self.assertEqual(expected,assess(tape([*rows[:2],altered]),at))
        self.assertEqual(expected["observations"]["elapsed_us"],0)
        self.assertIsNone(expected["probability"])
        self.assertFalse(expected["pit_certified"])
        self.assertEqual(assess(tape(rows),0)["blockers"],["NO_VISIBLE_FRAME"])

    def test_alert_dedup_never_infers_stat_sides_or_match_outcome(self):
        stats=[{"name":"xg","values_as_archived":["1","2"],"side_order_attested":False}]
        q={"market":"MATCH_ODDS","selection":"HOME","side":"back",
           "level_ordinal":0,"price":"2.00","size_raw":"3"}
        rows=[frame(0,0,stats),frame(1,70_000_000,stats,[q]),frame(2,150_000_000,stats,[q])]
        p=tape(rows)
        self.assertEqual([x["kind"] for x in assess(p,1)["alerts"]],["NO_MAPPED_ARCHIVE_QUOTES"])
        self.assertEqual([x["kind"] for x in assess(p,71_000_000)["alerts"]],
                         ["ARCHIVE_MARKET_COVERAGE_CHANGED","LONG_ARCHIVE_INTERVAL"])
        later=assess(p,151_000_000)
        self.assertEqual(later["alerts"],[])
        self.assertEqual(later["observations"]["statistics_names_present"],["xg"])
        self.assertFalse(later["observations"]["statistics_side_order_attested"])
        self.assertNotIn("source_timer_raw",str(later))
        self.assertNotIn("outcome",str(later))

    def test_artifact_requires_strict_cutoff_bound_frame_prefix_and_trusted_model(self):
        rows=[frame(0,0)]
        p=tape(rows,"INDEPENDENT_CLOCK_ATTESTED")
        e=assess(p,1)["evidence"]
        cutoff="2026-01-02T00:02:00Z"
        model="d"*64
        contract="e"*64
        clock_pin="f"*64
        key="fixture-verified"
        doc={"schema":"e59.qualification.v1","scope":"REPLAY_ONLY","source_sha256":e["source_sha256"],
             "clock_attestation_sha256":clock_pin,"frame_sha256":e["current_frame_sha256"],
             "prefix_sha256":e["prefix_sha256"],"model_sha256":model,"feature_contract_sha256":contract,
             "cutoff_utc":cutoff,"latest_feature_observed_utc":"2026-01-02T00:01:00Z",
             "artifact_available_utc":"2026-01-02T00:01:20Z",
             "fit_latest_label_utc":"2026-01-01T23:59:00Z","independent_validation":"PASS",
             "fixture_key":key,"market":"MATCH_ODDS","selection":"HOME","probability":"0.51"}
        def go(data,p=p,model=model):
            raw=_bytes(data)
            return assess(p,1,qualification_raw=raw,
                          approved=ApprovedQualification(digest(raw),model,contract,clock_pin,key),
                          attested_cursor_utc=cutoff,trusted_fixture_key=key)
        self.assertEqual(go(doc)["probability"]["value_exact"],"0.51")
        for bad in (dict(doc,frame_sha256="0"*64),dict(doc,prefix_sha256="0"*64),
                    dict(doc,artifact_available_utc=cutoff),dict(doc,fixture_key="other"),
                    dict(doc,probability="1.001"),dict(doc,independent_validation="NOT_RUN")):
            self.assertIsNone(go(bad)["probability"])
        self.assertIsNone(go(doc,model="1"*64)["probability"])
        self.assertIsNone(go(doc,p=tape(rows))["probability"])

    def test_duplicate_clock_and_bad_source_pin_rejected(self):
        with self.assertRaises(ValueError):
            tape([frame(0,0),frame(1,0)])
        with self.assertRaises(ValueError):
            load_projection(b"{}", "0"*64)
