"""Durable, SHA-checked normalized shards, not a final LOSSLESS verdict."""
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import tempfile

import pyarrow.parquet as pq

from .read_profile import PRODUCT_MAX_ROWS, open_parquet, serial_batches


def digest(path):
    with path.open("rb") as stream:
        return sha256_file(stream)


def sha256_file(stream):
    h=sha256()
    for block in iter(lambda:stream.read(1<<20),b""):
        h.update(block)
    return h.hexdigest()


def sync_directory(path):
    if os.name!="nt":
        fd=os.open(path,os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


def atomic_json(path,value):
    raw=json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")
    fd,draft=tempfile.mkstemp(prefix=".checkpoint-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(draft,path)
        sync_directory(path.parent)
    finally:
        Path(draft).unlink(missing_ok=True)


class NormalizedCheckpoint:
    def __init__(self,root,identity,schemas):
        self.root=Path(root)
        if self.root.is_symlink():
            raise ValueError("Unsafe normalization checkpoint root")
        self.root.mkdir(parents=True,exist_ok=True)
        self.path=self.root/"progress.json"
        self.schemas=schemas
        self.identity=identity
        self.receipts=[]
        if self.path.is_symlink():
            raise ValueError("Unsafe normalization checkpoint manifest")
        if self.path.exists():
            prior=json.loads(self.path.read_bytes())
            if prior["identity"]!=identity:
                raise ValueError("Normalization checkpoint identity changed")
            self.receipts=prior["receipts"]
            self._verify()
        self.current=self.root/"incomplete"
        if self.current.is_symlink():
            raise ValueError("Unsafe incomplete shard")
        if self.current.exists():
            shutil.rmtree(self.current)
        # A crash after a shard rename but before the manifest commit leaves an
        # uncommitted shard. It is not present in the verified prefix.
        uncommitted=self.root/self._name(len(self.receipts))
        if uncommitted.is_symlink():
            raise ValueError("Unsafe uncommitted shard")
        if uncommitted.exists():
            shutil.rmtree(uncommitted)
        self.current.mkdir()

    @staticmethod
    def _name(index):
        return f"shard-{index:06d}"

    @property
    def offset(self):
        return self.receipts[-1]["end"] if self.receipts else 0

    @property
    def counters(self):
        return self.receipts[-1]["counters"] if self.receipts else {}

    def _stats(self,where):
        if where.is_symlink() or not where.is_dir():
            raise ValueError("Missing or unsafe normalization shard")
        if {f.name for f in where.iterdir()}!=set(self.schemas):
            raise ValueError("Normalization shard has unexpected products")
        products={}
        for name,schema in sorted(self.schemas.items()):
            path=where/name
            if path.is_symlink() or not path.is_file():
                raise ValueError("Unsafe normalization product")
            pf=open_parquet(path)
            if not pf.schema_arrow.equals(schema,check_metadata=True):
                raise ValueError("Normalization product schema changed")
            products[name]={"size":path.stat().st_size,"rows":pf.metadata.num_rows,"sha256":digest(path)}
        return products

    def _verify(self):
        last=0
        for i,item in enumerate(self.receipts):
            if (item["start"]!=last or type(item["end"]) is not int
                    or not last<item["end"]<=self.identity["rows"]):
                raise ValueError("Invalid normalization checkpoint sequence")
            products=self._stats(self.root/self._name(i))
            if products!=item["products"] or products[self.identity["raw_product"]]["rows"]!=item["end"]-last:
                raise ValueError("Normalization shard integrity failed")
            last=item["end"]

    def commit(self,end,counters):
        if type(end) is not int or not self.offset<end<=self.identity["rows"]:
            raise ValueError("Invalid normalization checkpoint end")
        products=self._stats(self.current)
        if products[self.identity["raw_product"]]["rows"]!=end-self.offset:
            raise ValueError("Normalization raw product row count diverged")
        for path in self.current.iterdir():
            with path.open("rb") as source:
                os.fsync(source.fileno())
        sync_directory(self.current)
        sealed=self.root/self._name(len(self.receipts))
        os.replace(self.current,sealed)
        sync_directory(self.root)
        staged=[*self.receipts,{"start":self.offset,"end":end,"products":products,"counters":counters}]
        atomic_json(self.path,{"identity":self.identity,"receipts":staged})
        self.receipts=staged
        self.current.mkdir()

    def assemble(self,destination):
        self._verify()
        if self.offset!=self.identity["rows"]:
            raise ValueError("Cannot assemble incomplete normalization")
        counts={}
        for name,schema in self.schemas.items():
            total=0
            with pq.ParquetWriter(destination/name,schema,compression="zstd") as writer:
                for i,item in enumerate(self.receipts):
                    pf=open_parquet(self.root/self._name(i)/name)
                    for batch in serial_batches(pf,max_rows=PRODUCT_MAX_ROWS):
                        writer.write_batch(batch)
                        total+=batch.num_rows
            if total!=sum(x["products"][name]["rows"] for x in self.receipts):
                raise ValueError("Normalization assembly row count diverged")
            counts[name]=total
        return counts
