import hashlib
import json
from pathlib import Path
import tempfile
import sqlite3
import subprocess
import sys
import unittest

import pyarrow as pa
import pyarrow.parquet as pq

from e20_pl10_row_evidence import digest, lookup

CLI = Path(__file__).with_name("e20_pl10_row_evidence.py")


class RowEvidence(unittest.TestCase):
    def test_owner_only_append_replay_and_strict_ordinal_link(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            out = base / "out"
            out.mkdir(mode=0o700)
            source = base / "src.parquet"
            pq.write_table(pa.table({"status": ["FT","CANCELLED","FT","FT"],
                                     "home_goals": [1,3,2,None], "away_goals": [0,1,1,4]}),source)
            pin = hashlib.sha256(source.read_bytes()).hexdigest()
            intake = base / "intake.sqlite"
            intake.touch(mode=0o600)
            with sqlite3.connect(intake) as db:
                db.executescript("create table sources(id,sha,total);create table blocks(source,n,rows,sha);"
                                 "create table cards(source,block,ordinal,clock,fixture,locator,flags);")
                records = [(2,"2025-01-01","dup","yyy",2),(1,"2025-01-01","dup","xxx",2),
                           (3,"2025-01-02","foo","zzz",0)]
                records.sort(key=lambda i:(i[1],i[0]))
                db.execute("insert into sources values('key',?,4)",(pin,))
                db.execute("insert into blocks values('key',0,3,?)",(digest(records),))
                db.executemany("insert into cards values('key',0,?,?,?,?,?)",records)
            cmd=[sys.executable,"-B",str(CLI),"--parquet",str(source),"--intake",str(intake),
                 "--directory",str(out),"--source-sha256",pin,"--block","0"]
            first=json.loads(subprocess.check_output(cmd))
            self.assertEqual((first["inserted"],first["ambiguous_intake_rows"],first["checks"]), (3,2,5))
            self.assertEqual(first["forecasts"],0)
            ver=first["version_sha256"]
            self.assertIsNone(lookup(out,pin,0,ver))
            self.assertEqual(lookup(out,pin,1,ver)["state"],"UNAVAILABLE_ARCHIVED_STATUS_NOT_FT")
            self.assertEqual(lookup(out,pin,2,ver)["archived_score"],[2,1])
            self.assertEqual(lookup(out,pin,2,ver)["descriptive"]["total_goals"],3)
            self.assertEqual(lookup(out,pin,3,ver)["state"],"UNAVAILABLE_INVALID_ARCHIVED_SCORE")
            data=(out/"row-evidence.sqlite").read_bytes()
            again=json.loads(subprocess.check_output(cmd))
            self.assertEqual((again["inserted"],again["reused"]), (0,3))
            self.assertEqual((out/"row-evidence.sqlite").read_bytes(),data)
            with sqlite3.connect(out/"row-evidence.sqlite") as db:
                with self.assertRaises(sqlite3.IntegrityError):
                    db.execute("delete from rows")
            cmd[cmd.index(pin)]="0"*64
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,2)
            self.assertEqual((out/"row-evidence.sqlite").read_bytes(),data)


if __name__ == "__main__":
    unittest.main()
