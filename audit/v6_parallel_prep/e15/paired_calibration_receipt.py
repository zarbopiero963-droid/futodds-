"""E15 synthetic chapter: per-fold paired calibration support, not selection."""
import argparse
from datetime import datetime, timezone
from fractions import Fraction
from hashlib import sha256
import json


def _sha(data):
    return sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _utc(value):
    if not isinstance(value, str) or "T" not in value:
        raise ValueError("explicit timezone required")
    dt = datetime.fromisoformat(value)
    if dt.utcoffset() is None:
        raise ValueError("explicit timezone required")
    return dt.astimezone(timezone.utc)


def compare(folds, baseline, candidate):
    """Report support of each binary reliability bin, on an exact paired cohort.

    Protocol folds are (fit labels through, calibration starts, calibration
    labels through, evaluation starts, evaluation ends), in ISO datetimes.
    Forecast rows are (fold_index, league, market, match, cutoff, p, outcome),
    with p a string rational number. An outcome is a post-hoc scoring label,
    not an input feature. Timestamp claims are only synthetically checked.
    """
    parsed = []
    if not isinstance(folds, (tuple, list)) or not 1 <= len(folds) <= 64:
        raise ValueError("fold count outside limits")
    for fold in folds:
        if not isinstance(fold, (tuple, list)) or len(fold) != 5:
            raise ValueError("invalid fold schema")
        f = tuple(map(_utc, fold))
        if not f[0] < f[1] <= f[2] < f[3] < f[4] or (parsed and f[3] < parsed[-1][4]):
            raise ValueError("overlapping or inverted chronological windows")
        parsed.append(f)

    def index(rows):
        if not isinstance(rows, (tuple, list)) or not 1 <= len(rows) <= 2000:
            raise ValueError("forecast count outside limits")
        result = {}
        seen = set()
        for row in rows:
            if not isinstance(row, (tuple, list)) or len(row) != 7:
                raise ValueError("invalid forecast schema")
            fold, league, market, match, instant, p, y = row
            if type(fold) is not int or not 0 <= fold < len(parsed):
                raise ValueError("unknown fold")
            if any(not isinstance(s, str) or not s for s in (league, market, match)):
                raise ValueError("invalid cohort key")
            when = _utc(instant)
            if not parsed[fold][3] <= when < parsed[fold][4]:
                raise ValueError("cutoff outside forecast window")
            identity = (league, market, match)
            if identity in seen:
                raise ValueError("repeated match stratum")
            seen.add(identity)
            if not isinstance(p, str) or not 1 <= len(p) <= 32 or type(y) is not int or y not in (0, 1):
                raise ValueError("invalid probability/outcome")
            try:
                probability = Fraction(p)
            except (ValueError, ZeroDivisionError) as e:
                raise ValueError("invalid probability") from e
            if not 0 <= probability <= 1:
                raise ValueError("probability out of range")
            result[(fold, *identity, when.isoformat())] = probability, y
        return result

    base, cand = index(baseline), index(candidate)
    if set(base) != set(cand) or any(base[k][1] != cand[k][1] for k in base):
        raise ValueError("paired cohort or scoring labels differ")
    if {key[0] for key in base} != set(range(len(parsed))):
        raise ValueError("empty forecast fold")
    groups = {}
    for key in sorted(base):
        counts = groups.setdefault(key[:3], [[[] for _ in range(4)] for _ in range(2)])
        for ix, model in enumerate((base, cand)):
            p, y = model[key]
            counts[ix][min(3, int(p * 4))].append((p, y))

    def reliability(bins):
        output = []
        for items in bins:
            if items:
                n = len(items)
                predicted = sum(p for p, _ in items) / n
                observed = Fraction(sum(y for _, y in items), n)
                output.append({"n": n, "mean_p": str(predicted), "event_rate": str(observed),
                               "absolute_gap": str(abs(predicted - observed))})
            else:
                output.append({"n": 0, "mean_p": None, "event_rate": None, "absolute_gap": None})
        return output

    return {
        "scope": "SYNTHETIC_OFFLINE_ONLY", "promotion": False,
        "bin_edges": ["0", "1/4", "1/2", "3/4", "1"], "right_edge_last_inclusive": True,
        "protocol_sha256": _sha([tuple(v.isoformat() for v in f) for f in parsed]),
        "cohort_sha256": _sha(sorted(base)),
        "prediction_sha256": {
            name: _sha([(key, str(model[key][0]), model[key][1]) for key in sorted(model)])
            for name, model in (("baseline", base), ("candidate", cand))
        },
        "strata": [{"fold": k[0], "league": k[1], "market": k[2],
                    "baseline": reliability(v[0]), "candidate": reliability(v[1])}
                   for k, v in sorted(groups.items())],
    }


def demo_fixture():
    def at(day):
        return f"2026-01-{day:02d}T00:00:00Z"
    folds = [tuple(at(i) for i in (1, 2, 3, 4, 5)), tuple(at(i) for i in (2, 3, 5, 6, 7))]
    baseline = [(0, "fixture", "event", "a", at(4), "1/4", 0),
                (0, "fixture", "event", "b", at(4), "1/2", 1),
                (1, "fixture", "event", "c", at(6), "1", 1)]
    candidate = [(*r[:5], p, r[6]) for r, p in zip(baseline, ["1/4", "3/4", "3/4"])]
    return folds, baseline, candidate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", required=True)
    parser.parse_args()
    print(json.dumps(compare(*demo_fixture()), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
