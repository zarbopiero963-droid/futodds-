"""Private, read-only PL10 projection, preserving physical ordinal and valid numerical values."""
import argparse
from collections import Counter
import gzip
from hashlib import file_digest
import json
from pathlib import Path
import re
import struct
import time
import resource
import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

ROWS=272119
SHA="220cacece6a590d0b39e01d222a892aad09b71dba462dcbf7fb9127d1b88ebea"
REC=(("home_goals","Gol casa"),("away_goals","Gol ospite"),("ht_home_goals","Gol casa primo tempo"),
     ("ht_away_goals","Gol ospite primo tempo"),("corners_home","Corner casa"),("corners_away","Corner ospite"),
     ("yellow_cards_home","Gialli casa"),("yellow_cards_away","Gialli ospite"),
     ("red_cards_home","Rossi casa"),("red_cards_away","Rossi ospite"))
QUOTES={
 "odds_ft_home":"1X2 finale · 1","odds_ft_draw":"1X2 finale · X","odds_ft_away":"1X2 finale · 2",
 "odds_ht_home":"1X2 intervallo · 1","odds_ht_draw":"1X2 intervallo · X","odds_ht_away":"1X2 intervallo · 2",
 "odds_btts_yes":"Entrambe segnano · Sì","odds_btts_no":"Entrambe segnano · No",
 "odds_dnb_home":"Rimborso in caso di pareggio · Casa","odds_dnb_away":"Rimborso in caso di pareggio · Ospite",
 "odds_dc_home_draw":"Doppia chance · 1X","odds_dc_home_away":"Doppia chance · 12","odds_dc_draw_away":"Doppia chance · X2",
}
for side,it in (("over","Over"),("under","Under")):
    for line in ("0.5","1.5","2.5","3.5","4.5"):
        QUOTES[f"odds_{side}_{line}"]=f"{it} {line} · partita"
    for line in ("0.5","1.5"):
        for half,hlabel in (("1h","primo tempo"),("2h","secondo tempo")):
            QUOTES[f"odds_{side}_{line}_{half}"]=f"{it} {line} · {hlabel}"
        for team,tlabel in (("home","casa"),("away","ospite")):
            QUOTES[f"odds_{team}_goals_{side}_{line}"]=f"{it} {line} · gol {tlabel}"
for half,hlabel in (("1h","primo tempo"),("2h","secondo tempo")):
    for key,label in (("yes","Sì"),("no","No")):
        QUOTES[f"odds_btts_{half}_{key}"]=f"Entrambe segnano · {hlabel} · {label}"
AVG={}
for team,s in (("home","Casa"),("away","Ospite")):
    for k,l in (("goals_scored_ft_avg","media gol segnati"),("goals_conceded_ft_avg","media gol subiti"),
                ("goals_scored_ht_avg","media gol segnati 1º tempo"),("goals_conceded_ht_avg","media gol subiti 1º tempo"),
                ("xg_avg","media xG"),("corners_ft_avg","media corner")):
        AVG[team+"_"+k]=f"{s} · {l}"
    for k,l in (("shots_for_avg","media tiri"),("shots_on_for_avg","media tiri in porta"),
                ("possession_for_avg","possesso medio (valore fonte)"),("attacks_for_avg","media attacchi"),
                ("dangerous_attacks_for_avg","media attacchi pericolosi"),("offsides_for_avg","media fuorigioco"),
                ("xg_against_avg","media xG concessi")):
        AVG[f"extra_{team}_{k}"]=f"{s} · {l}"
AVG["match_combined_xg_avg"]="Media xG combinata (fonte)"
GROUPS={
 "recorded":("i16",dict(REC),"ARCHIVED_RECORDED_FT_STATUS_ONLY_NOT_PROVIDER_ATTESTED"),
 "quotes":("f64",QUOTES,"ARCHIVED_DECIMAL_ODDS_NO_PIT_NO_LIVE_PRICE"),
 "averages":("f64",AVG,"ARCHIVED_HISTORY_AVERAGES_NO_PIT_NOT_THIS_MATCH_STAT"),
}

def checksum(p):
    if p.is_symlink() or not p.is_file(): raise ValueError("regular file required")
    with p.open("rb") as f:return file_digest(f,"sha256").hexdigest()
def ftmask(batch):
    return pc.fill_null(pc.equal(batch.column(batch.schema.get_field_index("status")),"FT"),False).to_numpy(zero_copy_only=False)
def raw(batch,key):
    return batch.column(batch.schema.get_field_index(key)).to_numpy(zero_copy_only=False).astype("<f8",copy=False)
def usable(values,kind,group):
    mask=np.isfinite(values)
    if kind=="i16":
        return mask&(values>=0)&(values<=32767)&(values==np.trunc(values))
    return mask & ((values>1) if group=="quotes" else (values>=0))
def encode(f,p,group):
    kind,fields,scope=GROUPS[group]
    head=dict(schema="MATCHPILOT_PL10_DETAIL_V1",source_sha256=SHA,source_kind="PREMATCH_CSV_DERIVED_PL10",
              source_rows=ROWS,ordinal="PHYSICAL_ZERO_BASED_MATCHES_PREPARED",layout="COLUMN_MAJOR_LITTLE_ENDIAN",
              kind=kind,group=group,scope=scope,fields=[dict(key=k,label=v) for k,v in fields.items()])
    b=json.dumps(head,ensure_ascii=False,separators=(",",":"),sort_keys=True).encode()
    if not set(fields)<=set(f.schema_arrow.names):raise ValueError("required PL-10 fields absent")
    counts={}; any_value=np.zeros(ROWS,dtype=bool); offset=0
    with p.open("xb") as target, gzip.GzipFile(filename="",fileobj=target,mode="wb",mtime=0,compresslevel=6) as out:
        out.write(struct.pack("<4sII",b"MPD1",len(b),ROWS));out.write(b)
        for key in fields:
            needed=[key]
            if group=="recorded":
                needed.append("status")
                if key.startswith("ht_"):
                    counterpart=key[3:]
                    needed.append(counterpart)
            c=0;offset=0
            for batch in f.iter_batches(columns=needed,batch_size=8192,use_threads=False):
                values=raw(batch,key);m=usable(values,kind,group)
                if group=="recorded":
                    m &= ftmask(batch)
                    if key.startswith("ht_"):
                        ft=raw(batch,counterpart)
                        m &= usable(ft,kind,group)&(values<=ft)
                    encoded=np.where(m,values,-32768).astype("<i2")
                else:
                    encoded=np.where(m,values,np.nan).astype("<f8",copy=False)
                out.write(encoded.tobytes())
                c+=int(m.sum()); any_value[offset:offset+len(values)]|=m;offset+=len(values)
            if offset!=ROWS:raise ValueError("physical ordinal count drift")
            counts[key]=c
    factor=2 if kind=="i16" else 8
    return dict(group=group,scope=scope,sha256=checksum(p),gzip_bytes=p.stat().st_size,
                decompressed_bytes=12+len(b)+ROWS*len(fields)*factor,fields=len(fields),
                rows_with_any=int(any_value.sum()),counts=counts)

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--pl10",type=Path,required=True)
    a.add_argument("--out",type=Path,required=True)
    s=a.parse_args();begin=time.perf_counter()
    if s.out.stat().st_mode&0o077:raise ValueError("output must be owner-only")
    if checksum(s.pl10)!=SHA: raise ValueError("unexpected PL-10 SHA-256")
    pa.set_cpu_count(1);pa.set_io_thread_count(1)
    f=pq.ParquetFile(s.pl10)
    if f.metadata.num_rows!=ROWS:raise ValueError("unexpected row count")
    g=[encode(f,s.out/(k+".bin.gz"),k) for k in GROUPS]
    if checksum(s.pl10)!=SHA:raise ValueError("PL-10 changed during scan; outputs not verified")
    print(json.dumps(dict(source_sha256=SHA,rows=ROWS,groups=g,elapsed_s=time.perf_counter()-begin,
                          rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024),sort_keys=True))
if __name__=="__main__":main()
