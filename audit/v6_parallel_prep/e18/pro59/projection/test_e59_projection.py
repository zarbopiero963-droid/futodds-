from datetime import datetime
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import pyarrow as pa
import pyarrow.parquet as pq

from e59_projection import archived_details, audit, frames, levels, semantic_runner


class ProjectionTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.source=self.root/"day.parquet"
        self.snap=self.root/"restored.parquet"
        self.odds=self.root/"odds.parquet"
        self.names=["Synthetic Home","Synthetic Away"]
        self.row=dict(id=5,event_id=24,captured_at=datetime(2026,1,1),
                      time_status="1",timer_tm=0,home_name=self.names[0],away_name=self.names[1],
                      scores='{"1":{"home":"0","away":"0"}}',ht_score=None,stats='{"corners":["0","1"]}')
        runners=[dict(id=str(n),name=name,status="ACTIVE",odds={"back":[dict(price=2,size=5)],"lay":[]})
                 for n,name in enumerate([*self.names,"The Draw"])]
        self.payload=dict(markets=[dict(id="market",type="MATCH_ODDS",status="OPEN",runners=runners)])
        self.rows=[]

    @staticmethod
    def digest(p):
        return hashlib.sha256(p.read_bytes()).hexdigest()

    def write(self, odds_tweak=None):
        self.row["bf_odds"]=json.dumps(self.payload)
        restored=self.row|dict(source_file=self.source.name,source_row_index=0)
        pq.write_table(pa.Table.from_pylist([self.row]),self.source)
        pq.write_table(pa.Table.from_pylist([restored]),self.snap)
        for (mi,ri,side,ix), item in levels(self.row["bf_odds"]):
            fields=("market_id","market_type","market_status","runner_id","runner_name","runner_status","price","size")
            self.rows.append(dict(source_file=self.source.name,source_row_index=0,snapshot_id=5,event_id=24,
                                  market_index=mi,runner_index=ri,side=side,level_index=ix,**dict(zip(fields,item))))
        if odds_tweak:
            self.rows[0].update(odds_tweak)
        pq.write_table(pa.Table.from_pylist(self.rows),self.odds)

    def verify(self, **kw):
        return audit(self.source,self.snap,self.odds,*(self.digest(f) for f in (self.source,self.snap,self.odds)),24,**kw)

    def test_complete_back_is_not_lay_or_executed(self):
        self.write()
        obj=self.verify()
        self.assertEqual(obj["distinct_archived_frames"],1)
        self.assertEqual(obj["market_coverage"]["MATCH_ODDS"]["back_complete_frames"],1)
        self.assertFalse(obj["market_coverage"]["MATCH_ODDS"].get("lay_complete_frames"))
        self.assertFalse(obj["size_currency_and_fill_semantics_attested"])
        self.assertFalse(obj["source_clock_timezone_attested"])
        rendered=json.dumps(obj)
        self.assertNotIn("Synthetic Home",rendered)
        self.assertNotIn("Synthetic Away",rendered)

    def test_private_export_has_no_outcome_and_never_overwrites(self):
        self.write()
        target=self.root/"private.json"
        self.verify(private_frames=target)
        frame=json.loads(target.read_text())["frames"][0]
        self.assertEqual(frame["ordinal"],0)
        self.assertEqual(frame["elapsed_us"],0)
        self.assertEqual(frame["capture_as_archived"],"2026-01-01T00:00:00.000000")
        self.assertEqual(target.stat().st_mode & 0o777,0o600)
        self.assertEqual(len(frame["levels"]),3)
        self.assertNotIn("score",frame)
        before=self.digest(target)
        with self.assertRaises(FileExistsError):
            self.verify(private_frames=target)
        self.assertEqual(self.digest(target),before)

    def test_archived_details_preserve_zeros_without_inferred_side_or_final(self):
        periods,stats=archived_details(
            dict(scores='{"2":{"home":"0","away":"1"},"FT":{"home":"7","away":"4"}}',
                 stats='{"corners":["0","1"],"goals":["9","9"],"xg":["nan","0"]}'))
        self.assertEqual(periods,[dict(source_period="2",home=0,away=1)])
        self.assertEqual(stats,[dict(name="corners",values_as_archived=["0","1"],side_order_attested=False)])
        self.assertEqual(archived_details(dict(scores='{"2":{"home":"0","home":"1","away":"0"}}',stats=None)),([],[]))

    def test_mismatch_and_bounds(self):
        self.write(dict(price=3.0))
        with self.assertRaisesRegex(ValueError,"differs"):
            self.verify()
        with self.assertRaisesRegex(ValueError,"bound"):
            self.verify(max_selected_levels=2)
        with self.assertRaisesRegex(ValueError,"pin"):
            audit(self.source,self.snap,self.odds,"a"*64,"b"*64,"c"*64,24)

    def test_rejects_tied_clock_instead_of_interpolating(self):
        r=self.row|dict(source_row_index=0)
        with self.assertRaisesRegex(ValueError,"tied"):
            list(frames([r,r|dict(source_row_index=1)],{}))

    def test_ambiguous_names_have_no_semantics(self):
        self.assertIsNone(semantic_runner("MATCH_ODDS","Draw","same","same"))
        self.assertIsNone(semantic_runner("OVER_UNDER_25","Under 3.5 Goals","x","y"))
        self.assertEqual(semantic_runner("BOTH_TEAMS_TO_SCORE"," Yes ","x","y"),"YES")


if __name__=="__main__":
    unittest.main()
