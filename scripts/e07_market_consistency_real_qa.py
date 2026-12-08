"""Real, retrospective goal-outcome diagnostic, not market or OOS validation."""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path

import pyarrow.parquet as pq

from futodds.science.market_consistency_qa import Mass, composite_fair_odds, union_consistency


def run(path, expected_sha):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected_sha:
            raise ValueError("PL-10 SHA-256 mismatch")
        stream.seek(0)
        rows = pq.ParquetFile(stream).read(columns=[
            "country", "competition", "source_file_date", "home", "away", "home_goals", "away_goals",
        ]).to_pylist()
    flags, labels = [], set()
    for r in rows:
        if (r["country"], r["competition"]) != ("Italy", "Serie A"):
            continue
        x, y = r["home_goals"], r["away_goals"]
        if type(x) is not int or type(y) is not int or min(x, y) < 0:
            continue
        key = tuple(r[k] for k in ("source_file_date", "home", "away"))
        if not all(key) or key in labels:
            raise ValueError("missing/duplicate fixture label")
        labels.add(key)
        flags.append((x > y, x+y >= 3))
    if not flags:
        raise ValueError("real outcome sample empty")
    counts = Counter(flags)
    masses = tuple(Mass(str(i), counts[(bool(i&2), bool(i&1))]) for i in range(4))
    a, b = frozenset({"2", "3"}), frozenset({"1", "3"})
    n = len(flags)
    union = sum(h or o for h, o in flags)
    joint = sum(h and o for h, o in flags)
    if not union or not joint:
        raise ValueError("real outcome sample lacks positive joint/union")
    claim = Fraction(union, n)
    if union_consistency(masses, a=a, b=b, claimed_union=claim) != 0:
        raise ValueError("union diagnostic mismatch")
    if composite_fair_odds(masses, event=frozenset({"3"})) != Fraction(n, joint):
        raise ValueError("joint reciprocal diagnostic mismatch")
    return {"series":"Serie A", "rows":n, "union_count":union, "joint_count":joint,
            "diagnostic":"EMPIRICAL_IN_SAMPLE_NOT_FORECAST", "passed":True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parquet", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    arg = parser.parse_args()
    print(json.dumps(run(arg.parquet, arg.sha256), sort_keys=True, separators=(",", ":")))
