from datetime import datetime, timedelta
from pathlib import Path
import json
import tempfile
import unittest
import pyarrow as pa
import pyarrow.parquet as pq

from e20_live_completeness import audit, classify, file_digest


class LiveAuditTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.raw = self.root / "source.parquet"
        self.snap = self.root / "mirror.parquet"
        now = datetime(2026,1,1)
        self.captures = [now,now,now+timedelta(seconds=179),None]
        self.data = {"id":[10,20,30,40],"event_id":[1,1,1,2],"captured_at":self.captures,
                     "stats":[None,"{}",'{"x":0}',"null"],"timer_tm":[0,1,2,None]}
        pq.write_table(pa.table(self.data),self.raw)

    def test_exact_and_clock_are_distinct(self):
        self.write_normalized()
        result=self.run_audit()
        self.assertEqual(result["compared_cells"],20)
        counts=result["source_field_counts"]
        self.assertEqual(counts["timer_tm"]["numeric_zero"],1)
        self.assertEqual(counts["stats"]["null"],1)
        self.assertEqual(counts["stats"]["empty_json_object"],1)
        self.assertEqual(counts["stats"]["nonempty_json_object"],1)
        self.assertEqual(counts["stats"]["json_null"],1)
        self.assertEqual(result["comparison_counts"]["stats"],{"same":4})
        self.assertEqual(result["temporal"]["duplicate_clock_observations"],1)
        self.assertEqual(result["temporal"]["distinct_consecutive_clock_deltas"],{"over_120_to_300s":1})
        self.assertIsNone(result["temporal"]["missing_snapshot_count"])

    def test_changed_mirror_value_not_confused_with_original_null(self):
        self.write_normalized(stats=[None,"{}","", "null"],timer_tm=[None,1,2,0])
        result=self.run_audit()
        self.assertEqual(result["comparison_counts"]["stats"],{"same":3,"available_to_missing":1})
        self.assertEqual(result["comparison_counts"]["timer_tm"],
                         {"same":2,"available_to_missing":1,"missing_to_available":1})

    def test_provenance_must_be_contiguous_and_pinned(self):
        self.write_normalized(source_row_index=[0,2,1,3])
        with self.assertRaisesRegex(ValueError,"positional"):
            self.run_audit()
        with self.assertRaisesRegex(ValueError,"digest mismatch"):
            audit(self.raw,self.snap,"0"*64,file_digest(self.snap))

    def test_classification_numeric_zero_and_anomalies(self):
        self.assertEqual(classify(False),"nonempty_other")
        self.assertEqual(classify("0", True),"json_numeric_zero")
        self.assertEqual(classify(float("nan")),"nonfinite")
        self.assertEqual(classify("NaN",True),"invalid_json")
        self.assertEqual(classify("{",True),"invalid_json")

    def test_partition_pin_and_nonmatching_batch_boundaries(self):
        manifest, data = self.write_parts()
        report = audit(self.raw,manifest,file_digest(self.raw),file_digest(manifest),
                       batch_size=2,partitioned=True)
        self.assertEqual(report["compared_cells"],20)
        self.assertEqual(report["comparison_counts"]["id"],{"same":4})
        self.assertEqual(report["mirror_part_sha256"],[m["sha256"] for m in data["parts"]])

    def test_partition_reordered_or_modified_fails(self):
        manifest, data = self.write_parts()
        data["parts"].reverse()
        manifest.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError,"ordering"):
            audit(self.raw,manifest,file_digest(self.raw),file_digest(manifest),partitioned=True)
        manifest, data = self.write_parts()
        part=self.root / data["parts"][0]["name"]
        with part.open("ab") as f:
            f.write(b"x")
        with self.assertRaisesRegex(ValueError,"pin"):
            audit(self.raw,manifest,file_digest(self.raw),file_digest(manifest),partitioned=True)

    def write_parts(self):
        data = {"logical_product":"match_snapshots__source.parquet","partitioned":True,
                "ordering":"exact source order preserved","logical_rows":4,"parts":[]}
        table = pa.table(self.data|{"source_row_index":list(range(4)),"source_file":["source.parquet"]*4})
        for i,start,length in ((1,0,1),(2,1,3)):
            file = self.root / f"match_snapshots__source.part-{i:04d}.parquet"
            pq.write_table(table.slice(start,length),file)
            data["parts"].append(dict(name=file.name,sha256=file_digest(file),bytes=file.stat().st_size,
                                      rows=length,source_row_range=[start,start+length-1]))
        manifest = self.root / "parts.json"
        manifest.write_text(json.dumps(data))
        return manifest,data

    def write_normalized(self, **overrides):
        data = self.data|{"source_row_index":list(range(4)),"source_file":["source.parquet"]*4}|overrides
        pq.write_table(pa.table(data),self.snap)

    def run_audit(self):
        return audit(self.raw,self.snap,file_digest(self.raw),file_digest(self.snap),batch_size=2)


if __name__=="__main__":
    unittest.main()
