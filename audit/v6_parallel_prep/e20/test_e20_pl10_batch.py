from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from e20_pl10_batch import approved_months,bounded_batch

def fake(modes):
    modes=iter(modes)
    def call(a,**kw):
        m=a[-1]; mode=next(modes)
        if mode=="TIMEOUT":
            raise subprocess.TimeoutExpired(a,kw["timeout"])
        r={"day":m,"mode":mode,"run_key":"test","result":{"source_kind":"PREMATCH_CSV_DERIVED_PL10",
           "pins":{"source_kind":"PREMATCH_CSV_DERIVED_PL10","source_month":m},"formulas":{"1":{"state":"VERIFIED_REAL_ARITHMETIC"}}}}
        return subprocess.CompletedProcess(a,0,json.dumps(r).encode(),b"")
    return call

class BatchTests(unittest.TestCase):
    def test_inventory(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"manifest.json"
            m={"schema":"FUTODDS_PL10_REBUILD_PLAN/v1","mode":"APPLY","uses_futodds_api":False,
               "writes_official_master":False,"source":"authorized PL-9 FEATURE_STORE","verdict":"PASS",
               "source_rows":5,"source_parts":[{"name":"feature_store_2026-02_part000.parquet","rows":3},
                                               {"name":"feature_store_2026-01_part000.parquet","rows":2}]}
            b=json.dumps(m).encode();f.write_bytes(b);h=sha256(b).hexdigest()
            self.assertEqual(approved_months(f,h),["2026-01","2026-02"])
            f.write_bytes(b+b" ")
            with self.assertRaises(ValueError):approved_months(f,h)
    def test_cache_does_not_consume_new_month_slots(self):
        months=["2026-01","2026-02","2026-03","2026-04"]
        got=list(bounded_batch(["python"],months,2,240,110,call=fake(["REUSED","EXECUTED","EXECUTED"]),clock=lambda:0))
        self.assertEqual([x["mode"] for x in got],["REUSED","EXECUTED","EXECUTED"])
    def test_timeout_stops_without_promoting(self):
        got=list(bounded_batch(["python"],["2026-01","2026-02"],2,240,110,call=fake(["TIMEOUT"]),clock=lambda:0))
        self.assertEqual(got,[{"month":"2026-01","mode":"TIMEOUT"}])
        self.assertEqual(list(bounded_batch(["python"],["2026-01"],2,10,110,call=fake([]),clock=lambda:0)),[])
if __name__=="__main__":
    unittest.main()
