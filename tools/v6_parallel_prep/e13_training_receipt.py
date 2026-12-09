"""E13 synthetic CPU reference: per-league chronological training receipts."""
import argparse
from datetime import datetime, timedelta, timezone
from fractions import Fraction
from hashlib import sha256
import json
import re

STAGES = ("fit", "calibration", "holdout")
CONFIG = {"model": "beta_bernoulli_reference_v1", "prior_success": 1,
          "prior_failure": 1, "calibration_prior_weight": 2}


def digest(obj):
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return sha256(raw.encode("utf-8")).hexdigest()


def utc(value):
    if not isinstance(value, str) or "T" not in value:
        raise ValueError("explicit timezone-aware timestamp required")
    dt = datetime.fromisoformat(value)
    if dt.utcoffset() is None:
        raise ValueError("timestamps must have timezone")
    return dt.astimezone(timezone.utc)



# Only the evidence/custody paths require this canonical, lossless subset.
# datetime.fromisoformat accepts longer fractions and silently discards digits.
_EVIDENCE_CLOCK = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"(?:\.[0-9]{1,6})?(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])"
)


def evidence_utc(value):
    """Parse UTC without rounding evidence clocks or accepting offset aliases."""
    if type(value) is not str or _EVIDENCE_CLOCK.fullmatch(value) is None:
        raise ValueError("evidence timestamp requires explicit timezone and at most six fractional digits")
    try:
        return utc(value)
    except OverflowError as exc:
        raise ValueError("evidence timestamp outside the UTC range") from exc


def train(rows):
    """Run isolated fit/calibration/holdout of a reference binary event.

    Each row's cutoff is its forecast time, not the label's arrival time.
    The input mapping declares explicit membership; these guardrails validate
    chronological separation and label availability, not point-in-time proof.
    """
    if not isinstance(rows, (tuple, list)) or not 1 <= len(rows) <= 2000:
        raise ValueError("bounded nonempty fixture required")
    teams = {}
    seen = set()
    for source in rows:
        if not isinstance(source, dict) or set(source) != {
            "league", "match", "stage", "cutoff", "label_available", "label"
        }:
            raise ValueError("unexpected row schema")
        league, match, stage, label = (source[k] for k in ("league", "match", "stage", "label"))
        if any(not isinstance(s, str) or not s for s in (league, match)):
            raise ValueError("invalid identifiers")
        if match in seen:
            raise ValueError("duplicate match across splits or leagues")
        seen.add(match)
        if stage not in STAGES or type(label) is not int or label not in (0, 1):
            raise ValueError("invalid split or binary label")
        cutoff, arrived = utc(source["cutoff"]), utc(source["label_available"])
        if arrived <= cutoff:
            raise ValueError("outcome must arrive strictly after its own cutoff")
        normalized = dict(source, cutoff=cutoff.isoformat(), label_available=arrived.isoformat())
        teams.setdefault(league, {key: [] for key in STAGES})[stage].append(normalized)
    receipts = {}
    for league, splits in sorted(teams.items()):
        for members in splits.values():
            if not members:
                raise ValueError("all three stages required for each league")
            members.sort(key=lambda r: (r["cutoff"], r["match"]))
        for before, after in zip(STAGES, STAGES[1:]):
            if max(r["label_available"] for r in splits[before]) >= splits[after][0]["cutoff"]:
                raise ValueError("prior-stage outcome unavailable at stage boundary")
        fit, cal, hold = (splits[key] for key in STAGES)
        estimate = Fraction(sum(row["label"] for row in fit) + 1, len(fit) + 2)
        calibrated = (sum(row["label"] for row in cal) + 2 * estimate) / (len(cal) + 2)
        score = sum(((calibrated - row["label"]) ** 2 for row in hold), Fraction(0)) / len(hold)
        stages = {k: {"rows": len(v), "sha256": digest(v), "first_cutoff": v[0]["cutoff"],
                      "last_label_available": max(r["label_available"] for r in v)}
                  for k, v in splits.items()}
        fit_receipt = {"league": league, "config_sha256": digest(CONFIG),
                       "fit_sha256": stages["fit"]["sha256"], "base": str(estimate)}
        fit_sha = digest(fit_receipt)
        model = {**fit_receipt, "fit_artifact_sha256": fit_sha,
                 "calibration_sha256": stages["calibration"]["sha256"],
                 "calibrated": str(calibrated)}
        receipts[league] = {"stages": stages, "model": model, "model_sha256": digest(model),
                            "holdout_brier": str(score)}
    return {"scope": "SYNTHETIC_OFFLINE_ONLY", "promotion": False, "backend": "CPU",
            "config": dict(CONFIG), "receipts": receipts}


def example():
    return [
        {"league": league, "match": f"{league}-{n}", "stage": STAGES[n // 2],
         "cutoff": (datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(days=n)).isoformat(),
         "label_available": (datetime(2026, 1, 1, tzinfo=timezone.utc) +
                             timedelta(days=n, hours=2)).isoformat(), "label": label}
        for league, labels in (("fixture-a", (1, 1, 0, 1, 0, 1)),
                               ("fixture-b", (0, 0, 1, 0, 1, 1)))
        for n, label in enumerate(labels)
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", required=True,
                        help="run only the packaged synthetic dataset")
    parser.parse_args()
    print(json.dumps(train(example()), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
