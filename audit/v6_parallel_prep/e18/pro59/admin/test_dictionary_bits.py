"""Vectorized independent v1→v2 bit equality for every retained cell."""
from pathlib import Path
from hashlib import sha256
import struct
import gzip
import json
import sys
import numpy as np
old,new=map(Path,sys.argv[1:])
def load(path):
    body=path.read_bytes()
    plain=gzip.decompress(body)
    magic,size,rows=struct.unpack_from("<4sII",plain)
    return magic,rows,json.loads(plain[12:12+size]),plain[12+size:],sha256(body).hexdigest()

index=json.loads((new/"index.json").read_bytes());n=nq=0
for b in index["blocks"]:
    m0,r0,h0,base,_=load(old/b["file"])
    m1,r1,h1,cmp,sh=load(new/b["file"])
    assert (m0,m1)==(b"MPB1",b"MPB2")
    assert r0==r1==b["rows"] and h0["start"]==h1["start"]==b["start"] and sh==b["sha256"]
    assert h0["source_sha256"]==h1["source_sha256"]==index["source_sha256"]
    assert h0["order"]==h1["order"]
    i=j=0
    for g in h0["order"]:
        assert h0["groups"][g]["fields"]==h1["groups"][g]["fields"]
        for _ in h0["groups"][g]["fields"]:
            if g=="recorded":
                size=r0*2
                assert base[i:i+size]==cmp[j:j+size]
                i+=size;j+=size
            else:
                size=r0*8
                u=struct.unpack_from("<H",cmp,j)[0];j+=2
                table=np.frombuffer(cmp[j:j+u*8],dtype="u1").reshape(8,u).T.copy().view("<u8").ravel()
                j+=u*8
                codes=np.frombuffer(cmp[j:j+r0*2],dtype="u1").reshape(2,r0)
                c=codes[0].astype("<u2")|(codes[1].astype("<u2")<<8);j+=2*r0
                bits=np.frombuffer(base[i:i+size],dtype="<u8");i+=size
                valid=np.isfinite(bits.view("<f8"))
                assert np.array_equal(c>0,valid) and np.all(c<=u)
                assert np.array_equal(table[c[valid]-1],bits[valid])
                nq+=int(valid.sum())
            n+=r0
    assert (i,j)==(len(base),len(cmp))
print(json.dumps(dict(cells_equal_or_missing=n,exact_retained_float_payloads=nq,blocks=len(index["blocks"]))))
