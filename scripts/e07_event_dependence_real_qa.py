"""Private PL-10 in-sample diagnostic; emit only aggregate evidence."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path

import pyarrow.parquet as pq

from futodds.science.event_dependence_qa import binary_joint_predictive, triple_intersection_bounds


def run(path: Path, expected_sha: str) -> dict:
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected_sha:
            raise ValueError("PL-10 SHA-256 mismatch.")
        stream.seek(0)
        rows = pq.ParquetFile(stream).read(columns=[
            "source_file_date", "home", "away", "country", "competition", "home_goals", "away_goals",
        ]).to_pylist()
    eligible = [
        r for r in rows if (r["country"], r["competition"]) == ("Italy", "Serie A")
        and type(r["home_goals"]) is int and type(r["away_goals"]) is int
        and min(r["home_goals"], r["away_goals"]) >= 0
    ]
    n = len(eligible)
    keys = {(r["source_file_date"], r["home"], r["away"]) for r in eligible}
    if not n or len(keys) != n or any(not all(k) for k in keys):
        raise ValueError("Missing or repeated source-day/fixture labels.")
    flags = [(r["home_goals"] > r["away_goals"], min(r["home_goals"], r["away_goals"]) > 0,
              r["away_goals"] == 1) for r in eligible]
    counts = [sum((a, b) == (bool(i // 2), bool(i % 2)) for a, b, _ in flags) for i in range(4)]
    marginal = [Fraction(sum(row[i] for row in flags), n) for i in range(3)]
    pairwise = [Fraction(sum(row[i] and row[j] for row in flags), n)
                for i, j in ((0, 1), (0, 2), (1, 2))]
    empirical = Fraction(sum(all(row) for row in flags), n)
    lower, upper = triple_intersection_bounds(marginal, pairwise)
    posterior = binary_joint_predictive(counts)
    if sum(posterior) != 1 or not lower <= empirical <= upper:
        raise ValueError("Real-data diagnostic failed.")
    return {"eligible_rows": n, "cells": counts, "joint": list(map(str, posterior)),
            "bounds": [str(lower), str(upper)], "empirical_intersection": str(empirical), "passed": True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parquet", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    arg = parser.parse_args()
    print(json.dumps(run(arg.parquet, arg.sha256), sort_keys=True, separators=(",", ":")))
