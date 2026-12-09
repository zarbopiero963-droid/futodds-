"""Private, retrospective scoped-venue arithmetic; not provider PIT or identity proof."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, localcontext
import hashlib
from itertools import groupby
import json
from math import isclose, isfinite
import os
from pathlib import Path
import re
import sqlite3
import stat
from time import perf_counter

import pyarrow.parquet as pq

from futodds.science.ratings import rolling_form


LIMIT = 800
COLUMNS = ("country","competition","season","source_file_date","kickoff","home","away",
           "status","home_goals","away_goals","match_entity_id","entity_confidence","entity_class")
SCOPE = "RETROSPECTIVE_SAME_SEASON_LABELS_HOME_AWAY_POSITIONAL_NOT_PROVIDER_PIT"


def load(path,pin):
    if not re.fullmatch(r"[a-f0-9]{64}",pin):
        raise ValueError("expected full input pin")
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    with os.fdopen(fd,"rb") as f:
        def identity():
            st=os.fstat(f.fileno())
            if not stat.S_ISREG(st.st_mode) or not 0<st.st_size<=256*1024*1024:
                raise ValueError("invalid bounded source")
            return st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns
        old=identity()
        if hashlib.file_digest(f,"sha256").hexdigest()!=pin:
            raise ValueError("source digest mismatch")
        f.seek(0)
        pf=pq.ParquetFile(f)
        if pf.metadata.num_rows>600000 or not set(COLUMNS)<=set(pf.schema_arrow.names):
            raise ValueError("unexpected projection schema or size")
        counts=Counter()
        possible=[]
        ordinal=0
        for batch in pf.iter_batches(columns=list(COLUMNS),batch_size=8192,use_threads=False):
            for r in batch.to_pylist():
                key=r["match_entity_id"]
                if key:
                    counts[key]+=1
                if (r["country"],r["competition"])==("Italy","Serie A"):
                    possible.append((ordinal,r))
                    if len(possible)>LIMIT:
                        raise ValueError("candidate cohort too large for bounded oracle")
                ordinal+=1
        if identity()!=old or pf.metadata.num_rows!=ordinal:
            raise ValueError("source changed or incomplete projection")
    ready=[]
    for i,r in possible:
        if (r["status"],r["entity_confidence"],r["entity_class"])!=("FT","CERTAIN","SINGLETON"):
            continue
        if not r["match_entity_id"] or counts[r["match_entity_id"]]!=1:
            continue
        h,a=r["home"],r["away"]
        if not all(isinstance(s,str) and s.strip() for s in (h,a,r["season"])) or h==a:
            continue
        hg,ag=r["home_goals"],r["away_goals"]
        if any(type(n) is not int or not 0<=n<=30 for n in (hg,ag)):
            continue
        kickoff=r["kickoff"]
        if kickoff is None or kickoff.utcoffset() is None:
            continue
        try:
            day=date.fromisoformat(r["source_file_date"]).toordinal()
        except (ValueError,TypeError):
            continue
        ready.append((day,i,kickoff.isoformat(),r["season"],h,a,hg,ag))
    ready.sort()
    if not ready:
        raise ValueError("no scoped cohort")
    return ready


def oracle(donors, day):
    with localcontext() as c:
        c.prec=62
        mass=[Decimal(2)**(Decimal(other-day)/7) for _, other, _ in donors]
        return float(sum(w*v for w,(_,_,v) in zip(mass,donors,strict=True))/sum(mass))


def check(rows):
    by=defaultdict(list)
    role=defaultdict(list)
    compares=Counter()
    saves={}
    detected=Counter()
    maxerr=0.0
    with sqlite3.connect(":memory:") as qa:
        qa.execute("CREATE TABLE history(day INTEGER, ord INTEGER PRIMARY KEY, kick TEXT, season TEXT,"
                   " h TEXT, a TEXT, gh INTEGER, ga INTEGER)")
        qa.executemany("INSERT INTO history VALUES(?,?,?,?,?,?,?,?)",rows)
        for day, incoming in groupby(rows,lambda row:row[0]):
            today=list(incoming)
            for _,ordinal,kick,season,h,a,hg,ag in today:
                for side,team in (("H",h),("A",a)):
                    for id,window,split in [(52,3,False),(53,5,False),(54,10,False),
                                            (55 if side=="H" else 56,5,True)]:
                        past=role[season,team,side] if split else by[season,team]
                        cohort=[(db,src,points) for db,src,timestamp,points in past if timestamp<kick]
                        where=("h=?" if side=="H" else "a=?") if split else "(h=? OR a=?)"
                        donors=qa.execute(
                            "SELECT ord,day,CASE WHEN h=? THEN gh ELSE ga END FROM history "
                            "WHERE season=? AND day<? AND kick<? AND "+where+
                            " ORDER BY day DESC,ord ASC LIMIT ?",
                            [team,season,day,kick,*([team] if split else [team,team]),window]).fetchall()
                        if not cohort or not donors:
                            if cohort or donors:
                                raise ValueError("selection availability mismatch")
                            continue
                        expectation=oracle(donors,day)
                        values=[v for _,_,v in cohort]
                        ages=[day-db for db,_,_ in cohort]
                        actual=rolling_form(values,ages=ages,half_life=7,window=window)
                        if not isfinite(actual) or not isclose(actual,expectation,rel_tol=4e-14,abs_tol=2e-15):
                            raise ValueError(f"scoped arithmetic mismatch ID {id}")
                        selected=sorted(cohort,key=lambda x:(-x[0],x[1]))[:window]
                        if [(src,db,v) for db,src,v in selected]!=donors:
                            raise ValueError(f"independent donor ordering mismatch ID {id}")
                        if split:
                            wrong=[(db,src,p) for db,src,ts,p in by[season,team] if ts<kick]
                            unfiltered=rolling_form([p for _,_,p in wrong],ages=[day-db for db,_,_ in wrong],
                                                    half_life=7,window=window)
                            detected[id]+=not isclose(unfiltered,expectation,rel_tol=4e-14,abs_tol=2e-15)
                        maxerr=max(maxerr,abs(actual-expectation))
                        compares[id]+=1
                        saves[day,ordinal,side,id]=actual
            for _,ordinal,kick,season,h,a,hg,ag in today:
                for side,team,score in (("H",h,hg),("A",a,ag)):
                    record=(day,ordinal,kick,score)
                    by[season,team].append(record)
                    role[season,team,side].append(record)
    if set(compares)!={52,53,54,55,56} or not detected[55] or not detected[56]:
        raise ValueError("required reference coverage and discriminatory venue controls absent")
    return compares,detected,maxerr,saves


def run(path,pin):
    start=perf_counter()
    rows=load(path,pin)
    compares,detected,err,baseline=check(rows)
    frontier=rows[len(rows)//2][0]
    changed=[(*r[:6],r[6]+10,r[7]+11) if r[0]>=frontier else r for r in rows]
    _,_,_,after=check(changed)
    past={k:v for k,v in baseline.items() if k[0]<=frontier}
    if not past or {k:v for k,v in after.items() if k[0]<=frontier}!=past:
        raise ValueError("retrospective future perturbation changed frozen scope")
    return {"scope":SCOPE,"source_sha256":pin,"fixtures":len(rows),
            "checks_per_id":compares,"outside_tolerance":0,"max_abs_error":err,
            "wrong_venue_source_detected":detected,"future_perturbation_unchanged":len(past),
            "formula_certified":0,"forecast":0,"provider_pit":0,"seconds":perf_counter()-start}


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--parquet",type=Path,required=True)
    p.add_argument("--sha256",required=True)
    a=p.parse_args()
    print(json.dumps(run(a.parquet,a.sha256),sort_keys=True,allow_nan=False))
