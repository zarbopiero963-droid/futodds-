from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import unittest
from urllib.request import build_opener, ProxyHandler, Request
from urllib.error import HTTPError

import pyarrow as pa
import pyarrow.parquet as pq

from pro59_backend import Archive


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.directory=Path(t.name)
        self.source=self.directory/"pl10.parquet"
        def utc(text):
            return datetime.fromisoformat(text).replace(tzinfo=timezone.utc)
        pq.write_table(pa.table({
            "kickoff":pa.array([utc("2025-11-02T00:00:00"),utc("2025-11-01T22:59:59"),
                                utc("2025-11-01T23:00:00"),utc("2025-11-01T23:00:00"),None],
                               type=pa.timestamp("us",tz="UTC")),
            "home":["Duplicate","First","Tied a","Tied b",None],
            "away":["A","B","C","D",None],"country":["X","Y","X","X",None],
            "competition":["One","Two","One","One",None],"season":["2025"]*5,
            "match_entity_id":["same","id-2","same","id-4",None],
            "entity_confidence":["CERTAIN"]*5,"entity_class":["SINGLETON"]*5,
        }),self.source)
        self.sha=sha256(self.source.read_bytes()).hexdigest()

    def test_calendar_rome_ties_scope(self):
        a=Archive(self.source,self.sha)
        self.assertEqual((a.meta["first_date"],a.meta["last_date"],a.meta["unscheduled_rows"]),
                         ("2025-11-01","2025-11-02",1))
        self.assertEqual(a.month({"month":"2025-11"})["days"],
                         [{"date":"2025-11-01","total":1},{"date":"2025-11-02","total":3}])
        self.assertEqual([x["row_id"] for x in a.matches({"date":"2025-11-02"})["rows"]],["2","3","0"])
        self.assertEqual(a.matches({"date":"2025-11-02","hour_from":"0","hour_to":"0"})["total"],2)
        self.assertEqual(a.matches({"date":"2025-11-02","q":"TIED A","country":"X"})["total"],1)
        self.assertEqual(a.detail("2")["identity_state"],"AMBIGUOUS_PROVISIONAL")
        self.assertEqual(a.detail("2","form")["status"],"UNAVAILABLE_UNQUALIFIED_ANCHOR")
        with self.assertRaises(ValueError):
            Archive(self.source,"0"*64)

    def test_scoped_history_without_same_timestamp_or_ambiguous_names(self):
        def utc(text):
            return datetime.fromisoformat(text).replace(tzinfo=timezone.utc)
        path=self.directory/"history.parquet"
        pq.write_table(pa.table({
            "kickoff":pa.array([utc("2025-11-02T00:00:00"),utc("2025-11-01T22:00:00"),
                                utc("2025-11-02T00:00:00"),utc("2025-11-01T21:00:00"),
                                utc("2025-11-01T20:00:00"),utc("2025-11-01T20:00:00"),
                                utc("2025-11-01T19:00:00")],type=pa.timestamp("us",tz="UTC")),
            "home":["Alpha","Beta","Alpha","Alpha","Alpha","Alpha","Gamma"],
            "away":["Beta","Alpha","Beta","Beta","Beta","Beta","Alpha"],
            "country":["X"]*7,"competition":["One","One","One","Other","One","One","One"],
            "season":["2025"]*7,
            "match_entity_id":["anchor","valid","same-time","other","duplicate","duplicate","form"],
            "entity_confidence":["CERTAIN"]*7,"entity_class":["SINGLETON"]*7,
        }),path)
        a=Archive(path,sha256(path.read_bytes()).hexdigest())
        h=a.detail("0","h2h")
        self.assertEqual(h["status"],"SCOPED_ARCHIVE_LABEL_MATCH")
        self.assertFalse(h["canonical_identity"])
        self.assertEqual([x["row_id"] for x in h["rows"]],["1"])
        self.assertEqual([x["row_id"] for x in a.detail("0","form")["rows"]],["1","6"])

    def test_actual_http_and_rebinding_block(self):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            port=sock.getsockname()[1]
        child=subprocess.Popen([sys.executable,"-B",str(Path(__file__).with_name("pro59_backend.py")),
             "--pl10",str(self.source),"--sha256",self.sha,"--port",str(port)],
            text=True,stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            self.assertIn("ready",child.stdout.readline())
            opener=build_opener(ProxyHandler({}))
            base=f"http://127.0.0.1:{port}"
            self.assertEqual(json.load(opener.open(base+"/api/meta",timeout=3))["total_rows"],5)
            self.assertEqual(json.load(opener.open(base+"/api/matches/2/h2h",timeout=3))["rows"],[])
            for url,headers,code in (("/api/meta",{"Host":f"evil.example:{port}"},403),
                                     ("/api/meta",{"Origin":"https://evil.example"},403),
                                     ("/api/meta",{"Sec-Fetch-Site":"cross-site"},403),
                                     ("/api/matches?date=x",{},400),
                                     ("/api/matches?date=a&date=b",{},400),
                                     ("/api/matches/9999",{},404),
                                     ("/../private.sqlite",{},404)):
                with self.assertRaises(HTTPError) as got:
                    opener.open(Request(base+url,headers=headers),timeout=3)
                self.assertEqual(got.exception.code,code)
        finally:
            child.terminate()
            child.communicate(timeout=3)


if __name__=="__main__":
    unittest.main()
