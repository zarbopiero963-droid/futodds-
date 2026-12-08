"""Hash-pinned aggregate QA from private historical Serie A scores; not forecasts."""
import argparse
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, localcontext
from fractions import Fraction
import hashlib
from itertools import groupby
import json
from math import isfinite
from pathlib import Path

import pyarrow.parquet as pq

from futodds.science.strength_models import goal_momentum, h2h_model, momentum_model, weighted_h2h


def ewma_reference(values):
    w = Fraction(1, 3)
    return float((1-w)**(len(values)-1)*values[0]
                 + w*sum((1-w)**i*v for i,v in enumerate(reversed(values[1:]))))


def run(path, expected_sha):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected_sha:
            raise ValueError("PL-10 SHA-256 mismatch")
        stream.seek(0)
        data = pq.ParquetFile(stream).read(columns=[
            "country", "competition", "source_file_date", "home", "away", "home_goals", "away_goals",
        ]).to_pylist()
    rows, seen = [], set()
    for r in data:
        if (r["country"], r["competition"]) != ("Italy", "Serie A"):
            continue
        x,y = r["home_goals"],r["away_goals"]
        if type(x) is not int or type(y) is not int or min(x,y) < 0:
            continue
        h,a = r["home"],r["away"]
        key = date.fromisoformat(str(r["source_file_date"])),h,a
        if not h or not a or h == a or key in seen:
            raise ValueError("fixture identity failed")
        seen.add(key)
        rows.append((*key,x,y))
    rows.sort()
    history, teams = defaultdict(list), defaultdict(list)
    checked = Counter()
    max_error = 0.0

    def assert_pair(a,b):
        nonlocal max_error
        err=abs(float(a)-float(b))
        if not isfinite(err) or err>2e-14:
            raise ValueError("identity outside tolerance")
        max_error=max(max_error,err)

    for t, group in groupby(rows, key=lambda x:x[0]):
        today=list(group)
        for _,h,a,hg,ag in today:
            if old:=history[h,a]:
                y,ages=zip(*((outcome,(t-d).days) for d,outcome in old))
                counts=Counter(y)
                observed=h2h_model(*(counts[i] for i in range(3)))
                for i,value in enumerate(observed):
                    assert_pair(value,Fraction(counts[i]+1,len(old)+3))
                actual=weighted_h2h(y,ages,half_life=365)
                with localcontext() as ctx:
                    ctx.prec=55
                    terms=[Decimal(1)]*3
                    for y0,age in zip(y,ages,strict=True):
                        terms[y0]+=Decimal(2)**(-Decimal(age)/365)
                    for v,e in zip(actual,terms,strict=True):
                        assert_pair(v,e/sum(terms))
                checked["prior_h2h"]+=1
            for team in (h,a):
                if old:=teams[team]:
                    g,p=zip(*old)
                    assert_pair(goal_momentum(g),ewma_reference(g))
                    assert_pair(momentum_model(p),ewma_reference(p))
                    checked["prior_momentum"]+=1
        for _,h,a,hg,ag in today:
            outcome=0 if hg>ag else 1 if hg==ag else 2
            history[h,a].append((t,outcome))
            teams[h].append((hg,3 if outcome==0 else 1 if outcome==1 else 0))
            teams[a].append((ag,3 if outcome==2 else 1 if outcome==1 else 0))
    if not rows or not all(checked[k] for k in ("prior_h2h","prior_momentum")):
        raise ValueError("required observations not exercised")
    return {"scope":"RETROSPECTIVE_SOURCE_DAY_57_60_NOT_PROVIDER_ASOF",
            "competition":"Serie A","fixtures":len(rows),"teams":len(teams),
            "pairs_oriented":len(history),**checked,"max_abs_error":max_error,
            "original_forecasts":0,"forecast_models_trained":0}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parquet",type=Path,required=True)
    p.add_argument("--sha256",required=True)
    a=p.parse_args()
    print(json.dumps(run(a.parquet,a.sha256),sort_keys=True,separators=(",",":"),allow_nan=False))
