from datetime import datetime
import hashlib
from pathlib import Path
import tempfile
import unittest

import pyarrow as pa
import pyarrow.parquet as pq

from e59_census import numeric_key, payload_class, scan


class CensusTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root=Path(d.name)

    def store(self,name,rows):
        p=self.root/name
        pq.write_table(pa.Table.from_pylist(rows),p)
        return {"path":str(p),"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}

    def config(self,offset=0):
        row={"id":1,"event_id":123,"captured_at":datetime(2025,9,29),"home_name":"PRIVATE-HOME",
             "away_name":"PRIVATE-AWAY","league_name":"PRIVATE-LEAGUE","league_cc":"AA",
             "bf_odds":'{"event_id":"720"}',"opta_data":"{}","scores":"{}","stats":"{}"}
        return {"prematch":self.store("tmp-pl10.parquet",[{"id_betfair":720},{"id_betfair":123}]),"days":[
            {"source_name":"day.parquet","source":self.store("day.parquet",[row]),
            "mirrors":[self.store("mirror.parquet",[row|{"source_file":"day.parquet","source_row_index":offset}])]}]}

    def test_numeric_overlap_not_reconciliation(self):
        r=scan(self.config())
        self.assertEqual(r["raw_live_key_numeric_overlap_with_pl10_betfair_id"],1)
        self.assertEqual(r["nested_book_key_numeric_overlap_with_pl10_betfair_id"],1)
        self.assertEqual(r["nested_book_keys_in_both_with_one_row_one_live_id"],1)
        self.assertEqual(r["reconciliations_admitted"],0)
        self.assertNotIn("PRIVATE-HOME",str(r))

    def test_fails_closed_on_bad_index(self):
        with self.assertRaisesRegex(ValueError,"provenance"):
            scan(self.config(offset=1))

    def test_missing_and_numeric_identifiers(self):
        self.assertIsNone(numeric_key(True))
        self.assertIsNone(numeric_key("0001"))
        self.assertEqual(payload_class(None),"null")
        self.assertEqual(payload_class("{}"),"empty_object")
        self.assertEqual(payload_class("{"),"invalid_json")

if __name__=="__main__":
    unittest.main()
