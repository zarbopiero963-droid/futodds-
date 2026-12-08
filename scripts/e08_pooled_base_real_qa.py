"""Private in-sample venue totals; no forecasts or calibration validation."""
import argparse
import hashlib
import json
import math
from pathlib import Path

import pyarrow.parquet as pq

from futodds.science.ratings import expected_goals, fit_attack_defence


def audit(path, sha256):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != sha256:
            raise ValueError("PL-10 SHA-256 mismatch")
        stream.seek(0)
        data = pq.ParquetFile(stream).read(columns=[
            "country", "competition", "source_file_date", "home", "away", "home_goals", "away_goals",
        ]).to_pylist()
    rows, seen = [], set()
    for r in data:
        if (r["country"], r["competition"]) != ("Italy", "Serie A"):
            continue
        x, y = r["home_goals"], r["away_goals"]
        if type(x) is not int or type(y) is not int or min(x, y) < 0:
            continue
        key = (r["source_file_date"], r["home"], r["away"])
        if not all(key) or key in seen:
            raise ValueError("invalid or duplicate fixture")
        seen.add(key)
        rows.append((*key[1:], x, y))
    if not rows:
        raise ValueError("no qualified fixture")
    h, a, hg, ag = zip(*rows, strict=True)
    observed = [sum(hg), sum(ag)]
    diagnostic = {}
    for mode in (False, True):
        fit = fit_attack_defence(h, a, hg, ag, max_iter=500, tol=1e-10, fit_league_base=mode)
        if not fit.converged:
            raise ValueError("fit failed to converge on the nominated data")
        predictions = [expected_goals(fit.attack[H], fit.defence[A], fit.attack[A], fit.defence[H],
                                      fit.home_advantage, base_rate=fit.base_rate)
                       for H, A in zip(h, a, strict=True)]
        residual = [math.fsum(t)-y for t,y in zip(zip(*predictions, strict=True), observed, strict=True)]
        if mode and not all(math.isfinite(x) and abs(x) < 1e-7 for x in residual):
            raise ValueError("weighted venue total identity failed")
        diagnostic["opt_in" if mode else "legacy"] = {"home_residual":round(residual[0],9),
            "away_residual":round(residual[1],9),"iterations":fit.iterations}
    return {"scope":"IN_SAMPLE_TOTAL_IDENTITY_NOT_PREDICTION","rows":len(rows),
            "teams":len(set(h)|set(a)),"result":diagnostic}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parquet", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    args = parser.parse_args()
    print(json.dumps(audit(args.parquet,args.sha256),sort_keys=True,separators=(",",":")))
