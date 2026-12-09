from hashlib import file_digest
from pathlib import Path
import sqlite3
import tempfile
import unittest

import pyarrow as pa
import pyarrow.parquet as pq

from e20_pl10_quality_cards import BLOCK,index,lookup

class QualityCards(unittest.TestCase):
    def test_resume_exact_pointer_zero_null_and_float_rules(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"test.parquet"; q=Path(td)/"private"
            pq.write_table(pa.table({"odds_ft_home":[0.0,None,float("inf"),float("nan")]+[2.0]*(BLOCK-3),
                                     "label":["   ","ok","yes","no"]+[""]*(BLOCK-3),
                                     "boolean":[False]*(BLOCK+1)}),p,row_group_size=317)
            with p.open('rb') as f: h=file_digest(f,'sha256').hexdigest()
            with self.assertRaises(ValueError): index(p,q,'b'*64)
            self.assertEqual(index(p,q,h,1)['indexed_rows'],BLOCK)
            a=lookup(q,h,0)['quality']; self.assertEqual(a['zero'],['odds_ft_home'])
            self.assertEqual(a['domain_anomaly'],['odds_ft_home'])
            self.assertEqual(a['blank_text'],['label'])
            self.assertEqual(lookup(q,h,1)['quality']['null'],['odds_ft_home'])
            self.assertEqual(lookup(q,h,2)['quality']['infinite'],['odds_ft_home'])
            self.assertEqual(lookup(q,h,3)['quality']['nan'],['odds_ft_home'])
            self.assertIsNone(lookup(q,h,BLOCK))
            self.assertEqual(index(p,q,h)['indexed_rows'],BLOCK+1)
            self.assertEqual(index(p,q,h)['new'],0)
            self.assertEqual(lookup(q,h,BLOCK)['quality']['blank_text'],['label'])
            with self.assertRaises(ValueError): lookup(q,'b'*64,0)
            with sqlite3.connect(q/'quality.sqlite') as db:
                with self.assertRaises(sqlite3.IntegrityError):
                    db.execute('UPDATE blocks SET rows=0')
