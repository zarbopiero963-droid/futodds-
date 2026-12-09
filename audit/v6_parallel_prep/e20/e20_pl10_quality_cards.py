"""Private normalized PL10 row-quality sidecar; no inference about raw-source cause."""
import argparse
from contextlib import closing
from hashlib import file_digest, sha256
import json
from pathlib import Path
import re
import sqlite3
import zlib

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

from e20_pl10_coverage import FIELDS, ODDS, NONNEG_INT, PERCENT, _rule, _valid

BLOCK = 1024
HEX = re.compile(r"[a-f0-9]{64}")
SCOPE = "NORMALIZED_PREMATCH_ONLY__ORIGINAL_NOT_COMPARED"
ROLES = (*FIELDS,)
SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (
  singleton INTEGER PRIMARY KEY CHECK(singleton=1), body TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS blocks (
  n INTEGER PRIMARY KEY, rows INTEGER NOT NULL, sha TEXT NOT NULL, data BLOB NOT NULL);
CREATE TRIGGER IF NOT EXISTS blocks_no_update BEFORE UPDATE ON blocks BEGIN
  SELECT RAISE(ABORT,'immutable quality block'); END;
CREATE TRIGGER IF NOT EXISTS blocks_no_delete BEFORE DELETE ON blocks BEGIN
  SELECT RAISE(ABORT,'immutable quality block'); END;
CREATE TRIGGER IF NOT EXISTS meta_no_update BEFORE UPDATE ON meta BEGIN
  SELECT RAISE(ABORT,'immutable quality metadata'); END;
CREATE TRIGGER IF NOT EXISTS meta_no_delete BEFORE DELETE ON meta BEGIN
  SELECT RAISE(ABORT,'immutable quality metadata'); END;
"""

def _hash(f):
    f.seek(0)
    return file_digest(f,"sha256").hexdigest()

def _desc(source, names, count):
    definition = {k: sorted(v) for k,v in (("ODDS",ODDS),("NONNEG_INT",NONNEG_INT),("PERCENT",PERCENT))}
    rule_sha = sha256(Path(__file__).with_name("e20_pl10_coverage.py").read_bytes()).hexdigest()
    code_sha = sha256(Path(__file__).read_bytes()).hexdigest()
    return dict(schema=1, source=source, names=names, rows=count, block=BLOCK,
                roles=ROLES, definitions=definition, scope=SCOPE, rule_sha=rule_sha, code_sha=code_sha)

def _db(directory, write):
    p=Path(directory)
    if write:
        p.mkdir(mode=0o700,parents=True,exist_ok=True)
    if p.is_symlink() or not p.is_dir() or p.stat().st_mode & 0o077:
        raise ValueError("private owner-only directory required")
    target=p/"quality.sqlite"
    if write and not target.exists():
        # Create with private permissions before SQLite opens it.
        try:
            target.touch(mode=0o600,exist_ok=False)
        except FileExistsError:
            pass
    if target.is_symlink() or not target.is_file() or target.stat().st_mode & 0o077:
        raise ValueError("private owner-only ledger required")
    return sqlite3.connect(target.resolve().as_uri()+("?mode=rw" if write else "?mode=ro"),uri=True)

def _encode(batch, names):
    n=batch.num_rows
    bits=np.zeros((n,len(ROLES),(len(names)+7)//8),dtype=np.uint8)
    role={name:i for i,name in enumerate(ROLES)}
    for j,(name,values) in enumerate(zip(names,batch.columns,strict=True)):
        t=values.type
        masks={"null":pc.is_null(values)}
        if name in ODDS | NONNEG_INT | PERCENT:
            masks["domain_anomaly"]=_rule(name, values, n)
        if pa.types.is_floating(t):
            masks.update(nan=_valid(pc.is_nan(values)), infinite=_valid(pc.is_inf(values)))
        if pa.types.is_floating(t) or pa.types.is_integer(t) or pa.types.is_decimal(t):
            masks["zero"]=_valid(pc.equal(values,0))
        if pa.types.is_string(t) or pa.types.is_large_string(t):
            masks["blank_text"]=_valid(pc.equal(pc.utf8_trim_whitespace(values),""))
        for k,m in masks.items():
            bits[:,role[k],j//8] |= m.to_numpy(zero_copy_only=False).astype(np.uint8) << (j%8)
    return zlib.compress(bits.tobytes(), level=4)

def _check(i, n, pin, data, desc):
    row_count=min(BLOCK,desc["rows"]-i*BLOCK)
    size=row_count*len(ROLES)*((len(desc["names"])+7)//8)
    if n != row_count or n <= 0 or sha256(data).hexdigest()!=pin:
        raise ValueError("quality block corrupted")
    dec=zlib.decompressobj()
    raw=dec.decompress(data,size+1)
    if len(raw)!=size or not dec.eof or dec.unused_data or dec.unconsumed_tail:
        raise ValueError("quality block size mismatch")
    return raw

def index(path, directory, source_sha, max_new=None):
    if not HEX.fullmatch(source_sha) or (max_new is not None and not 1<=max_new<=1_000_000):
        raise ValueError("expected exact source SHA-256 and positive block limit")
    new=reuse=0
    with path.open("rb") as f, closing(_db(directory,True)) as db:
        if _hash(f)!=source_sha:
            raise ValueError("source SHA mismatch")
        f.seek(0)
        pf=pq.ParquetFile(f)
        names=pf.schema_arrow.names
        if not names or len(set(names))!=len(names):
            raise ValueError("missing or duplicate fields")
        desc=json.loads(json.dumps(_desc(source_sha,names,pf.metadata.num_rows)))
        body=json.dumps(desc,sort_keys=True)
        db.executescript(SCHEMA)
        with db:
            db.execute("INSERT OR IGNORE INTO meta VALUES (1,?)",(body,))
            if db.execute("SELECT body FROM meta WHERE singleton=1").fetchone()!=(body,):
                raise ValueError("quality provenance changed; use a distinct ledger")
        for i,b in enumerate(pf.iter_batches(batch_size=BLOCK,use_threads=False)):
            old=db.execute("SELECT rows,sha,data FROM blocks WHERE n=?",(i,)).fetchone()
            if old:
                _check(i,*old,desc)
                reuse+=1
                continue
            if max_new is not None and new>=max_new:
                break
            data=_encode(b,names)
            pin=sha256(data).hexdigest()
            _check(i,b.num_rows,pin,data,desc)
            with db:
                db.execute("INSERT OR IGNORE INTO blocks VALUES (?,?,?,?)",(i,b.num_rows,pin,data))
                if db.execute("SELECT rows,sha,data FROM blocks WHERE n=?",(i,)).fetchone()!=(b.num_rows,pin,data):
                    raise ValueError("quality block conflict")
            new+=1
        if _hash(f)!=source_sha:
            raise ValueError("source changed during scan; discard this QC output")
        rows,n=db.execute("SELECT coalesce(sum(rows),0),count(*) FROM blocks").fetchone()
    return dict(scope=SCOPE,source_sha256=source_sha,indexed_rows=rows,source_rows=desc["rows"],
                source_columns=len(names),blocks=n,new=new,reused=reuse)

def lookup(directory, source_sha, ordinal):
    if not isinstance(source_sha,str) or not HEX.fullmatch(source_sha) or type(ordinal) is not int or ordinal<0:
        raise ValueError("invalid row pointer")
    with closing(_db(directory,False)) as db:
        meta=db.execute("SELECT body FROM meta WHERE singleton=1").fetchone()
        if not meta:
            raise ValueError("missing quality metadata")
        desc=json.loads(meta[0])
        if desc!=json.loads(json.dumps(_desc(source_sha,desc["names"],desc["rows"]))):
            raise ValueError("wrong quality source or recipe")
        i,pos=divmod(ordinal,BLOCK)
        item=db.execute("SELECT rows,sha,data FROM blocks WHERE n=?",(i,)).fetchone()
        if not item or ordinal>=desc["rows"]:
            return None
        raw=_check(i,*item,desc)
        width=(len(desc["names"])+7)//8
        data=np.frombuffer(raw,dtype=np.uint8).reshape((item[0],len(ROLES),width))
        bits=np.unpackbits(data[pos],axis=-1,bitorder="little")
        qualities={k:[name for j,name in enumerate(desc["names"]) if bits[r,j]]
                   for r,k in enumerate(ROLES)}
        return {"source_sha256":source_sha,"source_ordinal":ordinal,"scope":SCOPE,
                "columns":len(desc["names"]),"quality":qualities,"quality_block_sha256":item[1]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--private-directory",type=Path,required=True)
    p.add_argument("--source-sha256",required=True)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument("--parquet",type=Path)
    group.add_argument("--ordinal",type=int)
    p.add_argument("--max-new-blocks",type=int)
    a=p.parse_args()
    if a.ordinal is not None and a.max_new_blocks is not None:
        p.error("block limit only applies to indexing")
    try:
        result=(lookup(a.private_directory,a.source_sha256,a.ordinal) if a.parquet is None
                else index(a.parquet,a.private_directory,a.source_sha256,a.max_new_blocks))
    except (OSError,ValueError,TypeError,KeyError,OverflowError,sqlite3.Error,zlib.error):
        p.exit(2,"row-quality index unavailable or invalid\n")
    print(json.dumps(result,sort_keys=True))

if __name__=="__main__":
    main()
