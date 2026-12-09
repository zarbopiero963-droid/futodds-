"""Private empirical score projection, no predicted or time-qualified rates."""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

from futodds.science.markets import ScoreMatrix


def audit(path, sha256):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != sha256:
            raise ValueError("PL-10 SHA-256 mismatch")
        stream.seek(0)
        data = pq.ParquetFile(stream).read(columns=[
            "country", "competition", "source_file_date", "home", "away", "home_goals", "away_goals",
        ]).to_pylist()
    scores, keys = [], set()
    for r in data:
        if (r["country"], r["competition"]) != ("Italy", "Serie A"):
            continue
        x,y = r["home_goals"],r["away_goals"]
        if type(x) is not int or type(y) is not int or min(x,y) < 0:
            continue
        key = (r["source_file_date"],r["home"],r["away"])
        if not all(key) or key in keys:
            raise ValueError("fixture identity failed")
        keys.add(key)
        scores.append((x,y))
    if not scores:
        raise ValueError("empty fixture cohort")
    inside = [(h,a) for h,a in scores if max(h,a)<=4]
    n = len(scores)
    cells = Counter(inside)
    matrix = np.array([[float(Fraction(cells[h,a],n)) for a in range(5)] for h in range(5)])
    clipped_tail = Fraction(n-len(inside),n)
    engine = ScoreMatrix(matrix,tail_mass=float(clipped_tail),renormalized=False)
    projection = engine.correct_score()
    if not math.isclose(sum(projection.values()),1,rel_tol=0,abs_tol=1e-14):
        raise ValueError("score and tail mass do not reconcile")
    for h in range(5):
        for a in range(5):
            if projection[f"{h}-{a}"] != float(Fraction(cells[h,a],n)):
                raise ValueError("raw exact-score aggregation mismatch")
    for name,rates,coords in (("total",engine.goal_count_distribution(),[h+a for h,a in inside]),
                             ("difference",engine.goal_difference_distribution(),[h-a for h,a in inside])):
        for k,actual in rates.items():
            if not math.isclose(actual,float(Fraction(coords.count(k),n)), rel_tol=0,abs_tol=1e-14):
                raise ValueError(f"{name} aggregation mismatch")
    return {"scope":"EMPIRICAL_SCORE_PROJECTIONS_NOT_FORECAST","rows":n,
            "grid_limit":4,"covered_rows":len(inside),"tail_rows":n-len(inside),"passed":True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parquet", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    arg = parser.parse_args()
    print(json.dumps(audit(arg.parquet,arg.sha256),sort_keys=True,separators=(",",":")))
