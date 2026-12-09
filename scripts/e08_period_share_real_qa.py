"""Private empirical period-count check, not a time-qualified prediction."""
import argparse
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path

import pyarrow.parquet as pq

from futodds.science.timing import period_goal_ratio_model


def audit(path, sha256):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != sha256:
            raise ValueError("PL-10 SHA-256 mismatch")
        stream.seek(0)
        data = pq.ParquetFile(stream).read(columns=[
            "country","competition","source_file_date","home","away",
            "home_goals","away_goals","ht_home_goals","ht_away_goals",
        ]).to_pylist()
    early,late,keys,missing,inconsistent=[],[],set(),0,0
    for r in data:
        if (r["country"],r["competition"])!=("Italy","Serie A"):
            continue
        x,y,h,a=(r[k] for k in ("home_goals","away_goals","ht_home_goals","ht_away_goals"))
        if any(type(n) is not int for n in (x,y,h,a)):
            missing+=1
            continue
        if min(x,y,h,a)<0 or h>x or a>y:
            inconsistent+=1
            continue
        key=(r["source_file_date"],r["home"],r["away"])
        if not all(key) or key in keys:
            raise ValueError("fixture identity failed")
        keys.add(key)
        early.append(h+a); late.append(x+y-h-a)
    if not early:
        raise ValueError("no qualified HT-FT scores")
    got=period_goal_ratio_model(early,late,prior_ht_share=.5,prior_strength=4)
    posterior=Fraction(sum(early)+2,sum(early)+sum(late)+4)
    if (got["n_matches"] != len(early)
            or not math.isclose(got["ht_share"],float(posterior),rel_tol=0,abs_tol=2e-15)
            or not math.isclose(got["second_half_share"],float(1-posterior),rel_tol=0,abs_tol=2e-15)):
        raise ValueError("period totals mismatch")
    return {"scope":"EMPIRICAL_PERIOD_COUNTS_NOT_FORECAST","rows":len(early),"missing":missing,
            "inconsistent":inconsistent,"first_half_goals":sum(early),"second_half_goals":sum(late),
            "smoothed_first_half_share":str(posterior)}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parquet",required=True,type=Path)
    parser.add_argument("--sha256",required=True)
    arg=parser.parse_args()
    print(json.dumps(audit(arg.parquet,arg.sha256),sort_keys=True,separators=(",",":")))
