"""Private 4096-row MatchPilot detail assets; exact ordinal and PL-10 hash anchor."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import struct
import time,resource
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from build_detail import GROUPS,SHA,ROWS,checksum,ftmask,raw,usable

BLOCK=4096
MAX_COMPRESSED=1024**2
MAX_EXPANDED=3*1024**2
MAX_TOTAL=25_000_000

def canon(obj):
    return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def chunks(f,names):
    pending=[];size=0
    for b in f.iter_batches(columns=names,batch_size=BLOCK,use_threads=False):
        pos=0
        while pos<b.num_rows:
            n=min(BLOCK-size,b.num_rows-pos)
            pending.append(b.slice(pos,n));pos+=n;size+=n
            if size==BLOCK:
                yield pa.Table.from_batches(pending).combine_chunks().to_batches()[0]
                pending=[];size=0
    if pending:
        yield pa.Table.from_batches(pending).combine_chunks().to_batches()[0]

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--pl10",type=Path,required=True)
    a.add_argument("--out",type=Path,required=True)
    s=a.parse_args();begin=time.perf_counter()
    if s.out.stat().st_mode&0o077:raise ValueError("private output required")
    if checksum(s.pl10)!=SHA: raise ValueError("PL-10 pin mismatch")
    pa.set_cpu_count(1);pa.set_io_thread_count(1)
    f=pq.ParquetFile(s.pl10)
    if f.metadata.num_rows!=ROWS:raise ValueError("PL-10 row count mismatch")
    names=list(dict.fromkeys(["status",*(key for _,fields,_ in GROUPS.values() for key in fields)]))
    if not set(names)<=set(f.schema_arrow.names):raise ValueError("source schema mismatch")
    groups={g:dict(kind=(kind if kind=='i16' else 'DICT_U16_F64_BITS_SHUFFLED'),scope=scope,fields=[dict(key=k,label=v) for k,v in fs.items()])
            for g,(kind,fs,scope) in GROUPS.items()}
    head=dict(schema="MATCHPILOT_PL10_BLOCK_V2",source_sha256=SHA,source_kind="PREMATCH_CSV_DERIVED_PL10",
              source_rows=ROWS,ordinal="PHYSICAL_ZERO_BASED_MATCHES_PREPARED",layout="COLUMN_MAJOR_LITTLE_ENDIAN",
              groups=groups)
    order=list(GROUPS); blocks=[]; total=0; start=0;any_counts={g:0 for g in GROUPS}
    for b in chunks(f,names):
        ix=len(blocks);n=b.num_rows; valid_ft=ftmask(b)
        meta=canon(head|dict(start=start,block_rows=n,order=order))
        pieces=[struct.pack("<4sII",b"MPB2",len(meta),n),meta]
        for g,(kind,fields,scope) in GROUPS.items():
            covered=np.zeros(n,dtype=bool)
            for key in fields:
                v=raw(b,key);m=usable(v,kind,g)
                if kind=="i16":
                    m &= valid_ft
                    if key.startswith("ht_"):
                        ft=raw(b,key[3:]);m &= usable(ft,kind,g)&(v<=ft)
                    x=np.where(m,v,-32768).astype("<i2")
                else:
                    # Dictionary entries preserve the original IEEE-754 bits (including signed zero).
                    bits=v[m].astype("<f8",copy=False).view("<u8")
                    table,inverse=np.unique(bits,return_inverse=True)
                    idx=np.zeros(n,dtype="<u2");idx[m]=inverse+1
                    pieces.append(struct.pack("<H",len(table)))
                    pieces.append(table.astype("<u8",copy=False).view(np.uint8).reshape((-1,8)).T.tobytes())
                    x=idx.view(np.uint8).reshape((-1,2)).T
                covered |= m;pieces.append(x.tobytes())
            any_counts[g]+=int(covered.sum())
        expanded=b"".join(pieces)
        zipped=gzip.compress(expanded,compresslevel=6,mtime=0)
        if len(expanded)>MAX_EXPANDED or len(zipped)>MAX_COMPRESSED or total+len(zipped)>MAX_TOTAL:
            raise ValueError("blocks exceed bounded asset budget")
        filename=f"detail-{ix:04d}.bin.gz"
        with (s.out/filename).open("xb") as file:file.write(zipped)
        blocks.append(dict(file=filename,rows=n,start=start,sha256=sha256(zipped).hexdigest(),
                           gzip_bytes=len(zipped),expanded_bytes=len(expanded)))
        total+=len(zipped);start+=n
    if start!=ROWS or checksum(s.pl10)!=SHA:raise ValueError("source changed or row count drift")
    index=dict(schema="MATCHPILOT_PL10_BLOCK_INDEX_V1",source_sha256=SHA,
               source_rows=ROWS,max_block_rows=BLOCK,blocks=blocks)
    encoded=canon(index)
    with (s.out/"index.json").open("xb") as file:file.write(encoded)
    print(json.dumps(dict(index_sha256=sha256(encoded).hexdigest(),index_bytes=len(encoded),gzip_total=total,
                          blocks=len(blocks),max_gzip=max(b["gzip_bytes"] for b in blocks),
                          max_expanded=max(b["expanded_bytes"] for b in blocks),rows_with_any=any_counts,
                          elapsed_s=time.perf_counter()-begin,rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024),
                     sort_keys=True))
if __name__=="__main__":main()
