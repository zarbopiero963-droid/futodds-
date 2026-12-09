import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from datetime import datetime,timezone

import pyarrow as pa
import pyarrow.parquet as pq

import e08_id21_id22_shared_replay as shared


def row(k,h,a,**overrides):
    data={"country":"Italy","competition":"Serie A","season":"2024/25",
          "kickoff":datetime(2025,1,1,tzinfo=timezone.utc),"match_entity_id":k,"entity_confidence":"CERTAIN",
          "is_tbc":False,"is_primary":True,"is_eval_eligible":True,"status":"FT","home_goals":h,"away_goals":a}
    return {**data,**overrides}


class SharedReplayTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(dir=Path(__file__).parent)
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.source=self.root/"fixture.parquet"
        pq.write_table(pa.Table.from_pylist([row("good1",2,1),row("good2",0,2),
                                            row("dupe",1,1),row("dupe",1,1,is_primary=False)]),self.source)
        self.pin=hashlib.sha256(self.source.read_bytes()).hexdigest()
        self.receipt=self.root/"private.json"

    def test_exactly_one_shared_scan_and_zero_on_verified_reuse(self):
        fresh=shared.run(self.source,self.pin,self.receipt)
        self.assertEqual(fresh["archive_io_this_run"],
                         {"archive_file_opens":1,"archive_full_read_calls":1,"shared_parquet_scans":1,
                          "archive_bytes_read":self.source.stat().st_size})
        self.assertEqual(self.receipt.stat().st_mode&0o777,0o600)
        self.assertEqual(fresh["summary"]["admitted_rows"],2)
        self.assertEqual(fresh["summary"]["ID21"]["status"],"PASS")
        self.assertEqual(fresh["summary"]["ID22"]["status"],"PASS")
        data=self.receipt.read_bytes()
        self.assertNotIn(b"good1",data)
        self.assertEqual(len(json.loads(data)["receipts"]),1)
        with patch.object(shared,"_archive_once",side_effect=AssertionError("archive unexpectedly reopened")):
            saved=shared.run(self.root/"missing",self.pin,self.receipt,reuse_sha256=fresh["receipt_sha256"])
        self.assertEqual(saved["archive_io_this_run"],
                         {"archive_file_opens":0,"archive_full_read_calls":0,"shared_parquet_scans":0,"archive_bytes_read":0})
        self.assertEqual(saved["summary"],fresh["summary"])

    def test_no_silent_overwrite_or_cross_scope_reuse(self):
        fresh=shared.run(self.source,self.pin,self.receipt)
        with self.assertRaises(ValueError):
            shared.run(self.source,self.pin,self.receipt)
        with self.assertRaises(ValueError):
            shared.run(self.source,self.pin,self.receipt,reuse_sha256="0"*64)
        with self.assertRaises(ValueError):
            shared.run(self.source,self.pin,self.receipt,reuse_sha256=fresh["receipt_sha256"],chunk_size=200)
        with self.assertRaises(ValueError):
            shared.run(self.source,"0"*64,self.receipt,reuse_sha256=fresh["receipt_sha256"])

    def test_public_receipt_permission_and_bad_archive_pin_fail_closed(self):
        path=self.root/"bad.json"
        with self.assertRaises(ValueError):
            shared.run(self.source,"0"*64,path)
        self.assertFalse(path.exists())
        public=self.root/"public"
        public.mkdir(mode=0o755)
        with self.assertRaises(ValueError):
            shared.run(self.source,self.pin,public/"receipt.json")
