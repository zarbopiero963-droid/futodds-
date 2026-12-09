"""E15 synthetic chapter: per-fold paired calibration support, not selection."""
import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
from fractions import Fraction
from hashlib import sha256
import hmac
import json
import re


def _sha(data):
    return sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


_TIMESTAMP = re.compile(
    r"(?P<whole>[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2})"
    r"(?:\.(?P<fraction>[0-9]{1,9}))?(?P<offset>Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])"
)


@dataclass(frozen=True, order=True)
class _Instant:
    utc: datetime
    remainder_ns: int

    def isoformat(self):
        if not self.remainder_ns:
            return self.utc.isoformat()
        return (self.utc.isoformat(timespec="microseconds")[:-6]
                + f"{self.remainder_ns:03d}+00:00")


def _utc(value):
    match = _TIMESTAMP.fullmatch(value) if isinstance(value, str) else None
    if match is None:
        raise ValueError("timestamp requires an explicit timezone and at most nine fractional digits")
    fraction = (match["fraction"] or "").ljust(9, "0")
    dt = datetime.fromisoformat(f"{match['whole']}.{fraction[:6]}{match['offset']}")
    return _Instant(dt.astimezone(timezone.utc), int(fraction[6:]))


def compare(folds, baseline, candidate, *, expected_frozen_forecast_sha256=None):
    """Report support of each binary reliability bin, on an exact paired cohort.

    Protocol folds are (fit labels through, calibration starts, calibration
    labels through, evaluation starts, evaluation ends), as timezone-qualified
    ISO datetimes with up to nine fractional digits and a minute-granular offset.
    Forecast rows are (fold_index, league, market, match, cutoff, p, outcome),
    with p a string rational number. An outcome is a post-hoc scoring label,
    not an input feature. Timestamp claims are only synthetically checked.
    An optional independently retained forecast commitment is checked before
    scoring; it includes normalised protocol, paired cohort, and both forecasts,
    but no outcomes. This is not an authenticated sealed holdout protocol.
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
    keys = sorted(base)
    protocol_sha = _sha([tuple(v.isoformat() for v in f) for f in parsed])
    cohort_sha = _sha(keys)
    roles = (("baseline", base), ("candidate", cand))
    frozen_sha = _sha({
        "schema": "futodds.e15.synthetic_frozen_forecast.v1",
        "protocol_sha256": protocol_sha,
        "cohort_sha256": cohort_sha,
        "forecast": {name: [(key, str(model[key][0])) for key in keys]
                     for name, model in roles},
    })
    if expected_frozen_forecast_sha256 is not None:
        pin = expected_frozen_forecast_sha256
        if type(pin) is not str or re.fullmatch(r"[a-f0-9]{64}", pin) is None:
            raise ValueError("invalid expected frozen forecast digest")
        if not hmac.compare_digest(frozen_sha, pin):
            raise ValueError("frozen forecast digest mismatch")
    groups = {}
    for key in keys:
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
        "protocol_sha256": protocol_sha,
        "cohort_sha256": cohort_sha,
        "frozen_forecast_sha256": frozen_sha,
        "scoring_labels_sha256": _sha([(key, base[key][1]) for key in keys]),
        "frozen_forecast_pin": "MATCHED" if expected_frozen_forecast_sha256 is not None else "NOT_SUPPLIED",
        # Backwards compatibility: these older fields still bind scored rows
        # (forecast and outcome), not the separate pre-scoring commitment.
        "prediction_sha256": {
            name: _sha([(key, str(model[key][0]), model[key][1]) for key in sorted(model)])
            for name, model in roles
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
