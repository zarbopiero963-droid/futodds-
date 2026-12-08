"""Private PL-10 venue-rate identity check. Emits aggregate evidence only."""
import argparse
from collections import defaultdict
from fractions import Fraction
import hashlib
import json
from math import isfinite
from pathlib import Path

import pyarrow.parquet as pq

from futodds.science.ratings import home_away_split_strengths


def run(path, expected_sha):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected_sha:
            raise ValueError("PL-10 SHA-256 mismatch")
        stream.seek(0)
        rows = pq.ParquetFile(stream).read(columns=[
            "country", "competition", "source_file_date", "home", "away", "home_goals", "away_goals",
        ]).to_pylist()
    names, fixtures = set(), []
    for row in rows:
        if (row["country"], row["competition"]) != ("Italy", "Serie A"):
            continue
        hg, ag = row["home_goals"], row["away_goals"]
        if type(hg) is not int or type(ag) is not int or min(hg, ag) < 0:
            continue
        key = (row["source_file_date"], row["home"], row["away"])
        if not all(key) or key in names:
            raise ValueError("unqualified fixture labels")
        names.add(key)
        fixtures.append((*key[1:], hg, ag))
    if not fixtures:
        raise ValueError("empty real data")
    h, a, hg, ag = zip(*fixtures, strict=True)
    observed = home_away_split_strengths(h, a, hg, ag, shrink=0)
    teams = set(h) | set(a)
    if teams != set(h) or teams != set(a):
        raise ValueError("fixture cohort does not support all venue splits")
    max_error = 0.0
    for field, role, goal in (("home_attack",0,2),("home_defence",0,3),
                              ("away_attack",1,3),("away_defence",1,2)):
        by_team = defaultdict(list)
        for row in fixtures:
            by_team[row[role]].append(row[goal])
        means = {k: Fraction(sum(v), len(v)) for k, v in by_team.items()}
        group = sum(means.values()) / len(means)
        if not group:
            raise ValueError("zero aggregate mean")
        for team in teams:
            value = observed[field][team]
            if not isfinite(value):
                raise ValueError("nonfinite venue rate")
            max_error = max(max_error, abs(value-float(means[team]/group)))
    if max_error > 2e-14:
        raise ValueError("venue-rate mismatch")
    return {"series":"Serie A","rows":len(fixtures),"teams":len(teams),"passed":True,
            "max_abs_error":max_error,"scope":"RETROSPECTIVE_RATE_IDENTITY_NOT_FIT_VALIDATION"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parquet", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.parquet, args.sha256), separators=(",", ":"), sort_keys=True))
