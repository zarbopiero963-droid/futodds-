"""Private PL-10 form and mean identities on dated historical cohorts, no forecasts."""
import argparse
from collections import defaultdict
from datetime import date
from decimal import Decimal, localcontext
from fractions import Fraction
import hashlib
from itertools import groupby
import json
from math import isfinite
from pathlib import Path

import pyarrow.parquet as pq

from futodds.science.descriptive import sample_mean
from futodds.science.ratings import rolling_form, time_decay_weighted_mean
from futodds.science.shrinkage import shrink_toward_prior


def decay_reference(history, cutoff):
    with localcontext() as ctx:
        ctx.prec = 49
        weights = [(Decimal(2).ln() * Decimal((t - cutoff).days) / 7).exp()
                   for t, _ in history]
        return float(sum(w * score for w, (_, score) in zip(weights, history)) / sum(weights))


def checks(rows):
    histories = defaultdict(list)
    venue = defaultdict(list)
    observed = []
    for day, group in groupby(rows, key=lambda x: x[0]):
        today = list(group)
        for _, h, a, hg, ag in today:
            for team, side in ((h, "H"), (a, "A")):
                all_prev, side_prev = histories[team], venue[team, side]
                if all_prev:
                    values = [g for _, g in all_prev]
                    ages = [(day - t).days for t, _ in all_prev]
                    actual = [time_decay_weighted_mean(values, ages, 7)]
                    expected = [decay_reference(all_prev, day)]
                    for window in (3, 5, 10):
                        tail = values[-window:]
                        actual.append(rolling_form(values, window=window))
                        expected.append(float(Fraction(sum(tail), len(tail))))
                    recent = values[-10:]
                    x = float(Fraction(sum(recent), len(recent)))
                    actual.append(float(shrink_toward_prior(x, len(recent), 1.25, 5)))
                    expected.append(float((Fraction(x) * len(recent) + Fraction("1.25") * 5)
                                          / (len(recent) + 5)))
                    if side_prev:
                        tail = [g for _, g in side_prev[-5:]]
                        actual.append(rolling_form([g for _, g in side_prev], window=5))
                        expected.append(float(Fraction(sum(tail), len(tail))))
                    observed.append((day, actual, expected))
        for _, h, a, hg, ag in today:
            histories[h].append((day, hg))
            histories[a].append((day, ag))
            venue[h, "H"].append((day, hg))
            venue[a, "A"].append((day, ag))
    return observed


def finite_max_error(rows):
    errors = []
    for _, actual, expected in rows:
        for a, b in zip(actual, expected, strict=True):
            delta = abs(a - b)
            if not all(map(isfinite, (a, b, delta))):
                raise ValueError("nonfinite form evidence")
            errors.append(delta)
    if not errors:
        raise ValueError("no form evidence")
    return max(errors)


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
        t, h, a, x, y = (r[name] for name in ("source_file_date", "home", "away", "home_goals", "away_goals"))
        if type(x) is not int or type(y) is not int or min(x, y) < 0:
            continue
        key = date.fromisoformat(str(t)), h, a
        if not h or not a or h == a or key in seen:
            raise ValueError("fixture identity failed")
        seen.add(key)
        rows.append((*key, x, y))
    rows.sort()
    if not rows:
        raise ValueError("empty cohort")
    real = checks(rows)
    before = rows[len(rows) // 2][0]
    changed = checks([(t,h,a,x+10,y+11) if t >= before else (t,h,a,x,y) for t,h,a,x,y in rows])
    old_prefix = [x for x in real if x[0] <= before]
    new_prefix = [x for x in changed if x[0] <= before]
    max_error = finite_max_error(real)
    all_goals = [g for r in rows for g in r[3:]]
    average_error = abs(sample_mean(all_goals) - float(Fraction(sum(all_goals), len(all_goals))))
    if (max_error > 2e-14 or not isfinite(average_error) or average_error > 1e-14
            or old_prefix != new_prefix or len(real) <= len(old_prefix)):
        raise ValueError("scoped mathematical or prefix test failed")
    return {"scope":"RETROSPECTIVE_SOURCE_DATE_IDENTITIES_NOT_PROVIDER_ASOF",
            "competition":"Serie A","fixtures":len(rows),"appearances":len(all_goals),
            "teams":len({team for row in rows for team in row[1:3]}),
            "prefix_appearances":len(old_prefix),"history_eligible":len(real),
            "home_away_eligible":sum(len(a)==6 for _, a, _ in real),
            "form_errors_max_abs":max_error,"league_average_error_abs":average_error,
            "original_forecasts":0,"forecast_models_trained":0}


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parquet",type=Path,required=True)
    p.add_argument("--sha256",required=True)
    a=p.parse_args()
    print(json.dumps(run(a.parquet,a.sha256),sort_keys=True,separators=(",",":"),allow_nan=False))
