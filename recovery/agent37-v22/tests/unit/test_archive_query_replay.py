import hashlib
from pathlib import Path
import random
import zipfile

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from scipy.stats import nbinom

from agent37_v2.archive import segment_plan
from agent37_v2.archive_query import extract_verified_products, iter_fixture_rows, iter_match_rows
from agent37_v2.archive_replay import replay_halftime
from agent37_v2.state import Stop


def _entry(name,b):
    return {"name":name,"size":len(b),"sha256":hashlib.sha256(b).hexdigest()}


class Remote:
    def __init__(self, chunks):
        self.chunks, self.reads = chunks, []
        self.corrupt = False

    def download(self,key,path,maximum):
        self.reads.append(key)
        b = self.chunks[key]
        if self.corrupt:
            b = bytes([b[0]^1])+b[1:]
        assert len(b)<=maximum
        path.write_bytes(b)


def _fixture(tmp_path):
    raw = random.Random(12).randbytes(384_000)
    ordinary = [("raw/input.parquet",raw),("warehouse/normalized/quotes.parquet",b"quotes"*100),
                ("warehouse/normalized/matches.parquet",b"match snapshots"*100)]
    with zipfile.ZipFile(tmp_path/"whole.zip","w",zipfile.ZIP_DEFLATED) as z:
        for name,value in ordinary:
            z.writestr(name,value)
    zipbytes=(tmp_path/"whole.zip").read_bytes()
    pieces, chunks = segment_plan(tmp_path/"whole.zip",16*1024), {}
    for part in pieces:
        name=part["drive_id"]=f"item-{part['index']}"
        start=part["offset"]
        chunks[name]=zipbytes[start:start+part["size"]]
    description=_entry("whole.zip",zipbytes)|{"segments":pieces}
    return Remote(chunks),description,[_entry(n,b) for n,b in ordinary]


def test_selective_product_reads_only_required_segments(tmp_path):
    remote,description,members=_fixture(tmp_path)
    output=tmp_path/"verified"
    report=extract_verified_products(remote,description,members,("warehouse/normalized/matches.parquet","warehouse/normalized/quotes.parquet"),
                                      scratch=tmp_path,output=output)
    assert report["verified_products"]==2
    assert report["downloaded_bytes"]<description["size"]
    assert not report["global_zip_sha_verified"] and "item-0" not in remote.reads
    assert (output/"warehouse/normalized/matches.parquet").read_bytes()==b"match snapshots"*100
    assert not (output/"raw").exists()


@pytest.mark.parametrize("problem", ["segment","member","raw","budget","chain","hidden"])
def test_query_refuses_bad_source_or_scope_without_publication(tmp_path,problem):
    remote,description,members=_fixture(tmp_path)
    names=("warehouse/normalized/matches.parquet",)
    limits={}
    if problem=="segment":
        remote.corrupt=True
    if problem=="member":
        members[-1]["sha256"]="a"*64
    if problem=="raw":
        names=("raw/input.parquet",)
    if problem=="hidden":
        names=("warehouse/normalized/.unpartitioned/quotes.parquet",)
    if problem=="budget":
        limits["max_media"]=10
    if problem=="chain":
        description["segments"][1]["offset"]+=1
    with pytest.raises(Stop):
        extract_verified_products(remote,description,members,names,scratch=tmp_path,
                                  output=tmp_path/"verified",**limits)
    assert not (tmp_path/"verified").exists()
    if problem in {"raw","budget","chain","hidden"}:
        assert not remote.reads


def test_stream_match_and_filter_fixture_projection(tmp_path):
    p=tmp_path/"fixtures.parquet"
    pq.write_table(pa.table({"event_id":[1,2],"home_id":[8,6],"away_id":[9,8],
                            "home_name":["H","R"],"away_name":["A","H"],"league_id":[3,4],
                            "league_name":["L3","L4"],"source_time_unix":[1765638000,1765724400]}),p)
    assert [r["event_id"] for r in iter_fixture_rows(p,team_id=8,league_id=3)]==[1]
    assert [r["event_id"] for r in iter_fixture_rows(p,kickoff_date="2025-12-13")]==[1]
    assert [row for b in iter_match_rows(p,2,columns=("away_id",)) for row in b.to_pylist()]==[{"away_id":8}]


@pytest.mark.parametrize("h,a", [(0,0),(2,1),(5,0)])
def test_halftime_replay_matches_independent_nb_and_keeps_tail(h,a):
    k=np.arange(80)
    x,y=nbinom.pmf(k,h+.5,.5),nbinom.pmf(k,a+.5,.5)
    score=(h+k[:,None])-(a+k[None,:])
    weights=x[:,None]*y[None,:]
    ref={"home":weights[score>0].sum(),"draw":weights[score==0].sum(),"away":weights[score<0].sum()}
    got=replay_halftime(h,a)
    assert {key:float(value) for key,value in got["one_x_two"].items()}==pytest.approx(ref,rel=0,abs=3e-15)
    assert float(got["tail_mass"])>0
    if (h,a)==(5,0):
        assert got["mode_score"]==(9,0)


def test_fixture_rejects_boolean_event_identity(tmp_path):
    p=tmp_path/"fixtures.parquet"
    pq.write_table(pa.table({"event_id":[True],"home_id":[8],"away_id":[9],
                            "home_name":["H"],"away_name":["R"],"league_id":[3],
                            "league_name":["L3"],"source_time_unix":[1765638000]}),p)
    with pytest.raises(Stop,match="QUERY_BAD_FIXTURE_SCHEMA"):
        list(iter_fixture_rows(p,event_id=1))
