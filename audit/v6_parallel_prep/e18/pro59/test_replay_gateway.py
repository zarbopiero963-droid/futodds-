"""Synthetic gate tests; real archived frames are never checked in."""
import json
from hashlib import sha256
from pathlib import Path
import tempfile
import unittest
from replay_gateway import ReplayGateway, automatic_frames

class GatewayTests(unittest.TestCase):
    def make(self,p):
        p.write_text(json.dumps({"schema":"e59.private-archived-frames.v1","frames":[
            {"ordinal":i,"elapsed_us":i*1000000,"capture_as_archived":"12:00:00",
             "levels":[{"market":"MATCH_ODDS","selection":"HOME","side":"BACK","price":str(i+2),"level_ordinal":0}],
             "future_outcome":"value not part of the frame"} for i in range(3)]}))
        p.chmod(0o600)
        return ReplayGateway(p,sha256(p.read_bytes()).hexdigest())

    def test_blind_same_cursor_filters_future_and_marks_rewind(self):
        with tempfile.TemporaryDirectory() as t:
            g=self.make(Path(t)/"frames.json")
            q={"match":"historical-qa","mode":"blind","action":"start"}
            initial=g.query(q); token=initial["session"]; frames=[initial["frame"]]
            self.assertNotIn("max_position",initial["navigation"])
            self.assertNotIn("future_outcome",initial["frame"])
            self.assertEqual(frames[0]["markets"][0]["runners"][0]["back"],2)
            with self.assertRaises(ValueError):
                g.query(dict(q,session=token,action="seek",position="2"))
            with self.assertRaises(ValueError):
                g.query(dict(q,session=token,action="next",mode="full"))
            for _ in range(2): frames.append(g.query(dict(q,session=token,action="next"))["frame"])
            self.assertEqual(frames,list(automatic_frames(g.frames)))
            r=g.query(dict(q,session=token,action="prev"))
            self.assertTrue(r["navigation"]["retrospective"])
            self.assertFalse(r["settlement_available"])

    def test_fail_closed_on_drift(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"frames.json";self.make(p)
            with self.assertRaises(ValueError): ReplayGateway(p,"a"*64)
